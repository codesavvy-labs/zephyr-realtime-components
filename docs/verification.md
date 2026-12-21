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

[GitHub Actions](../.github/workflows/zephyr-ci.yml) creates independent Ubuntu jobs on pushes, pull requests and manual runs. Each provisions a new workspace and invokes the same verifier for one application. Verification logs are uploaded even on test failure and retained for 14 days. For failures before verification starts, use the Actions step output. Local checks cannot establish hosted runner behavior or hardware timing guarantees.
