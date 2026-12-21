# Native simulation on Ubuntu 24.04

Use Bash on 64-bit Ubuntu or WSL Ubuntu with a Linux filesystem and an executable temporary directory. Run these examples from the repository root. The target is `native_sim/native/64` with the host GCC/G++ toolchain and C++17. No cross SDK is needed.

## Reuse an existing workspace

For the reference layout, activate the existing environment in your current shell.

```bash
source ~/projects/zephyr-venv/bin/activate
export ZEPHYR_BASE=~/projects/zephyrproject/zephyr
export ZEPHYR_TOOLCHAIN_VARIANT=host
```

## Provision a separate workspace

Git, CA certificates, Python 3.12 with venv, build-essential, CMake, Ninja, device-tree-compiler and libmagic are required. On a fresh host, explicitly install the Ubuntu packages with `./tools/provision.sh --host-tools`. This uses sudo and changes system packages. Skip that command on a configured machine.

Choose a **new** absolute directory outside this checkout with an existing parent. Allow space for the active west projects and network access to GitHub, manifest sources and PyPI.

```bash
./tools/provision.sh "$HOME/zephyr-native"
source "$HOME/zephyr-native/activate.sh"
```

Provisioning refuses existing paths, including partial installs. Use a fresh path for another installation. Source the generated activation file for subsequent sessions. The script creates an isolated venv and shallow workspace from [the specified Zephyr commit](../tools/zephyr-revision) (4.5.99). West uses that commit's active manifest revisions.

The installer reads Zephyr's `scripts/requirements-base.txt`. [Constraints](../tools/constraints.txt) pin its Linux Python 3.12 dependency closure to the verified environment, including west. This upstream base includes some utilities beyond the simulator's immediate needs. Twister, full board tooling, coverage, documentation and unrelated development packages are outside the selected requirements. Review the closure with each baseline change. Ubuntu packages, runner image updates, bootstrap pip, isolated build dependencies and package file hashes are not locked.

## Verify

```bash
./tools/verify.py producer-consumer
./tools/verify.py reader-writer
./tools/verify.py both
```

Omitting the argument selects both. The executable can also be called by absolute path from another directory. It checks host tools, Python, constraints, pip consistency and workspace revisions. Each application runs in its own fresh temporary directory copied from current Git-tracked files, including working edits. Stage new files before verification. The temporary copies are removed on exit. Existing build directories stay untouched.

The producer script builds default and overload images and runs the host cases, integration checks and repeated runs. Reader verification builds and runs the default image, then invokes the Python suite. The suite expects exit 1 from the synchronization-disabled simulator and checks its diagnostics. The suite itself must exit 0. Combined mode reports each application and returns nonzero on failure.

For a manual default build, change into either application directory and use a new output directory.

```bash
out=$(mktemp -d)
west build -b native_sim/native/64 -d "$out/build" .
"$out/build/zephyr/zephyr.exe"
```

## Evidence and CI

The runner prints its repository-relative `verification-logs/run-*/` directory. Inspect `summary.log` and each application log for commands, timings and exit status. Logs filter local paths and common credential markers. Review them before sharing. The test harnesses capture some simulator output internally.

[GitHub Actions](../.github/workflows/zephyr-ci.yml) creates independent Ubuntu jobs on pushes, pull requests and manual runs. Each provisions a new workspace and invokes the same verifier for one application. The workflow attempts to upload verification logs even after test failure and requests 14 days of retention. For failures before verification starts, use the Actions step output.

## Initial hosted run

[Zephyr native simulation #1](https://github.com/codesavvy-labs/zephyr-realtime-components/actions/runs/50867681604) succeeded on December 21, 2026. Workflow `zephyr-ci.yml` ran on `main` at commit `7ecf811baa8d6b941d2489f1d5f11c0aaa597e7b`. The full workflow took **5 min 35 s**. Each GitHub-hosted Ubuntu 24.04 job provisioned its own fresh environment and verified one application.

| Job | Results from the retained verification logs |
|---|---|
| Producer–consumer | Five host C++ unit cases passed. The default, overload and stress integration tests passed. Application verification took 64.647 seconds and exited 0. |
| Reader–writer | The default native simulator build and execution passed. Both the synchronized test and the unsynchronized negative control passed. All orchestration commands exited 0. |

The default synchronized reader–writer run recorded 30 reads, 9 writes, zero inconsistent reads and zero exclusion violations. At most 3 readers held access concurrently. The longest observed writer acquisition took 20,000 µs of simulated time.

The negative control runs separately. It intentionally disables synchronization. The test requires simulator exit 1, inconsistent reads and exclusion violations. Detecting those faults makes the test pass, so the enclosing test command exits 0.

Both application artifacts were retained and inspected. The review found sanitized workspace paths and no apparent credentials or sensitive information. Filtering remains heuristic. Review future logs before distribution.

Workflow and verification durations measure elapsed host time. The simulated acquisition time describes one workload and schedule. It establishes no worst-case bound or physical hardware guarantee. These results cover the two example applications. All 32 [proposed component requirements](../specs/phase1/verification_matrix.md) remain unverified.
