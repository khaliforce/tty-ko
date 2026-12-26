#!/bin/bash
# Run in a fresh, pinned uim tree, with submodules initialized.
set -euo pipefail
prefix=$1
commit=$2
meson setup build --prefix="$prefix" --libdir=lib --auto-features=disabled \
  -Demacs=enabled -Dfep=enabled -Dlibvterm=enabled -Dlibedit=enabled -Dtests=disabled -Dc_link_args="-Wl,-rpath,$prefix/lib"
meson compile -C build -j "$(nproc)"
meson install -C build --no-rebuild
echo "$commit" > "$prefix/BUILD_COMMIT"
ulimit -Sn 1024
timeout 120 python3 "$(dirname "$0")/../tests/fep.py" "$prefix/bin/uim-fep"
