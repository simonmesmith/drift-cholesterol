#!/usr/bin/env bash
# Optional native renderer for Linux. Requires the Embree 4 runtime and matching headers.
set -eu
cd "$(dirname "$0")"
inc=()
if [[ -n "${EMBREE_INCLUDE_DIR:-}" ]]; then inc+=("-I$EMBREE_INCLUDE_DIR"); fi
if [[ -n "${EMBREE_LIBRARY_DIR:-}" ]]; then inc+=("-L$EMBREE_LIBRARY_DIR" "-Wl,-rpath,$EMBREE_LIBRARY_DIR"); fi
# Use the chosen Python environment's headers, pybind11 and extension suffix.
read -ra pyflags <<< "$(python3 -m pybind11 --includes)"
suffix="$(python3 -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')"
"${CXX:-c++}" -O3 -fPIC -ffast-math -march=native -fopenmp -std=c++17 -fvisibility=hidden \
    -shared "${inc[@]}" "${pyflags[@]}" optics.cpp -Wl,-l:libembree4.so.4 -o "optics$suffix"
