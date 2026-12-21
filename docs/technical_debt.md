# Technical debt

These items remain open. **High** marks gaps that limit confidence in a baseline or a hardware claim. **Medium** marks improvements to repeatability, diagnostics or operational resilience. **Low** marks an optional tooling improvement. Priorities indicate relative impact within the affected use case.

| Priority | Open item | Current impact | Recommended next step |
|---|---|---|---|
| High | Fresh environment provisioning | Local runs used an existing workspace. Missing packages or unavailable versions may surface on a clean host. | Provision an empty Ubuntu 24.04 environment and run both suites before relying on bootstrap instructions. |
| High | GitHub-hosted CI | Local YAML checks cannot verify action downloads, runner permissions, time budgets or artifact delivery. | Run both hosted jobs when authorized and inspect logs and artifacts for successful and failing runs. |
| High | Dirty Zephyr module working trees | Revision checks can pass with locally modified workspace files. | Check the Zephyr and active module worktrees for tracked changes and relevant untracked files, then flag or reject drift. |
| High | Source identity in evidence | The verifier copies working files, but logs do not record the source commit or dirty status. | Record the repository SHA and staged, unstaged and untracked status with each run. Record a digest of the files copied for verification. |
| Medium | Python dependency hash locking | Version constraints do not authenticate downloaded package files against a recorded digest. | Evaluate a reviewed hash lock for supported Python and platform combinations and validate clean installation. |
| Medium | Orchestration subprocess timeouts | Some test subprocesses have limits and CI has step limits. A top-level local build or default simulator can still hang. | Add bounded command execution, process-tree cleanup and timeout diagnostics while preserving existing test limits. |
| High | Pattern-based log sanitization | Unrecognized credentials or paths can survive filtering, while broad matches may hide diagnostics. | Prefer allowlisted fields, exercise filters with synthetic sensitive data and review artifacts before wider distribution. |
| Low | Optional ccache version | Reference hosts have 4.9.1. Zephyr discovery reported a 4.12 minimum and the observed build commands invoked compilers directly. Cache acceleration is unverified. | Decide whether to explicitly disable caching or validate a compatible version against fresh builds. |
| High | Native simulation coverage | One simulated CPU and a 100 Hz tick in the baseline limit conclusions about parallelism and timing resolution. | Document target assumptions per test and extend scheduler and platform coverage where relevant. |
| High | Physical timing and concurrency | No board measurements establish interrupt effects, priority inversion costs, multicore behavior or deadline margins. | Instrument representative boards and measure under load before making hardware claims. |
| Medium | Schedule-sensitive integration checks | Producer cadence and latency limits, overlapping readers, observed writer wait and bypass detection depend on scheduling. | Characterize repeated runs under varied loads and add controlled interleavings where needed. Investigate failures before changing thresholds. |

See [verification](verification.md) for current commands and [architecture](architecture.md) for the underlying assumptions.
