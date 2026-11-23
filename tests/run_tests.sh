#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

west build -b native_sim/native/64 -d build . -- -DCONF_FILE=prj.conf -DEXTRA_CONF_FILE=
west build -b native_sim/native/64 -d build-overload . -- \
    -DCONF_FILE=prj.conf -DEXTRA_CONF_FILE=overload.conf

"${CXX:-c++}" -std=c++17 -Wall -Wextra -Werror -Iinclude \
    tests/test_moving_average.cpp -o build/test_moving_average
build/test_moving_average

python -m unittest discover -s tests -v
