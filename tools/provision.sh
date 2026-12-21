#!/usr/bin/env bash
# Run as a process. Only the explicit host-tools mode changes system packages.
set -euo pipefail
tools=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $# != 1 ]]; then
    echo "Usage: $0 --host-tools | /absolute/new-directory" >&2
    exit 2
fi
if [[ $1 == --host-tools ]]; then
    sudo apt-get update
    sudo apt-get install -y --no-upgrade build-essential cmake device-tree-compiler \
        git ninja-build python3.12-venv libmagic1t64 ca-certificates
    exit
fi
if [[ $1 != /* || -e $1 || -L $1 ]]; then
    echo "Supply a new absolute directory. Existing environments are never updated." >&2
    exit 2
fi
mkdir -m 700 -- "$1"
home=$(cd "$1" && pwd -P)
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV WEST_CONFIG_LOCAL
export WEST_CONFIG_GLOBAL=/dev/null WEST_CONFIG_SYSTEM=/dev/null
export ZEPHYR_BASE="$home/workspace/zephyr" ZEPHYR_TOOLCHAIN_VARIANT=host
revision=$(<"$tools/zephyr-revision")
/usr/bin/python3.12 -m venv "$home/venv"
source "$home/venv/bin/activate"
git init -q "$ZEPHYR_BASE"
git -C "$ZEPHYR_BASE" fetch --depth=1 https://github.com/zephyrproject-rtos/zephyr.git "$revision"
git -C "$ZEPHYR_BASE" checkout -q --detach FETCH_HEAD
test "$(git -C "$ZEPHYR_BASE" rev-parse HEAD)" = "$revision"
python -m pip --isolated install --no-cache-dir -c "$tools/constraints.txt" \
    -r "$ZEPHYR_BASE/scripts/requirements-base.txt"
python -m pip --isolated check
cd "$ZEPHYR_BASE"
west init -l "$ZEPHYR_BASE"
west update --narrow --fetch-opt=--depth=1
printf 'source %q\nexport ZEPHYR_BASE=%q ZEPHYR_TOOLCHAIN_VARIANT=host\n' \
    "$home/venv/bin/activate" "$ZEPHYR_BASE" > "$home/activate.sh"
echo "Ready. Source the new activate.sh to use this workspace."
