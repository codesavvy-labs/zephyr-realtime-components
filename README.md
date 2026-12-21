# Zephyr real-time components

[![Zephyr native simulation on main](https://github.com/codesavvy-labs/zephyr-realtime-components/actions/workflows/zephyr-ci.yml/badge.svg?branch=main)](https://github.com/codesavvy-labs/zephyr-realtime-components/actions/workflows/zephyr-ci.yml)

This project explores how to specify and test concurrency behavior in C++17 on Zephyr RTOS. Two runnable applications demonstrate how a bounded queue responds to overload and how readers can share a consistent snapshot while a writer updates it.

**Both applications passed native simulation locally and on GitHub-hosted runners.** All 32 requirements in the [preliminary Phase 1 specifications](specs/phase1/README.md) remain proposed and unverified. The reusable components have yet to be built. The applications build independently and expose no shared library API.

## What runs today

| Application | Design | What the tests observe |
|---|---|---|
| [Temperature producer–consumer](apps/producer-consumer/README.md) | A periodic producer sends values through an eight-entry Zephyr message queue. A consumer computes a five-reading moving average. | FIFO order, cadence, latency, dropped readings under overload and complete queue drainage. |
| [Sensor reader–writer](apps/reader-writer/README.md) | Three readers use shared access. A writer updates several fields under exclusive access. C++ guards release the lock when their scope ends. | Reader overlap, worker progress, snapshot consistency and detection of partial updates when guards are disabled. |

Zephyr supplies scheduling, synchronization and simulated time. C++17 provides fixed-size data types, compile-time checks and scoped resource management. Each application owns its CMake project, Kconfig options, source, headers and tests under `apps/`. The [architecture guide](docs/architecture.md) explains the thread and data flows.

## Quick start

Use a Git checkout on 64-bit Ubuntu 24.04 or WSL Ubuntu. The reference build uses Python 3.12, Zephyr 4.5.99 at the [pinned revision](tools/zephyr-revision), the host compiler and `native_sim/native/64`.

From the repository root, choose the [existing workspace instructions](docs/verification.md) or provision a new environment. The first command below uses sudo to install system packages. Skip it on a prepared host. The workspace path must be new.

```bash
./tools/provision.sh --host-tools
./tools/provision.sh "$HOME/zephyr-native"
source "$HOME/zephyr-native/activate.sh"
./tools/verify.py both
```

To run just one suite, use `./tools/verify.py producer-consumer` or `./tools/verify.py reader-writer`.

To build and run a default image manually, choose either application directory in the subshell.

```bash
(
  cd apps/producer-consumer
  out=$(mktemp -d)
  west build -b native_sim/native/64 -d "$out/build" .
  "$out/build/zephyr/zephyr.exe"
)
```

## Verification and evidence

On December 21, 2026, [GitHub Actions run #1](https://github.com/codesavvy-labs/zephyr-realtime-components/actions/runs/50867681604) passed on `main` at `7ecf811`. Both Ubuntu 24.04 jobs provisioned fresh environments independently. See the [verification record](docs/verification.md#initial-hosted-run) for test results and artifact review.

The local baseline at `bcd9413` passed independent and combined runs. The producer suite passed five host C++ cases and three Python tests, including ten additional simulator runs per configuration. The reader default image and both integration tests passed. The negative control deliberately bypasses synchronization. The harness requires simulator exit 1 **and** evidence of inconsistent reads and overlapping writer access.

The verifier in `tools/` creates temporary application trees from tracked files and writes filtered logs under `verification-logs/run-*/`. The [GitHub Actions workflow](.github/workflows/zephyr-ci.yml) defines separate Ubuntu jobs for each application on pushes, pull requests and manual dispatch. Each job provisions its own environment and runs the same verifier.

Native simulation exercises particular schedules. It cannot establish hardware deadlines, starvation bounds or behavior on multiple physical cores. See [technical debt](docs/technical_debt.md) for validation gaps.

## Development direction

Phase 1 describes observable behavior before any reusable code is extracted. For example, a queue specification should make it possible to decide which item is lost when capacity is reached and how a caller can tell. The goal is to connect each requirement to an automated check and a reproducible evidence record.

The [roadmap](docs/roadmap.md) identifies bounded queues, multiple-reader/single-writer exchange and periodic execution as the first specification candidates. The [verification matrix](specs/phase1/verification_matrix.md) maps the proposals to future checks.

## License

This project is licensed under the [Apache License, Version 2.0](LICENSE). See [provenance](docs/provenance.md) for application history and external dependency considerations.
