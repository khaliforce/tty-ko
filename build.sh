#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
source versions
(( EUID != 0 )) || { echo 'Build as your login user.' >&2; exit 1; }
mkdir -p "$HOME/.local/opt/tty-ko"
out=$(mktemp -d "$HOME/.local/opt/tty-ko/build.XXXXXXXX")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fetch() {
  git init -q "$work/$1"
  cd "$work/$1"
  git fetch -q --depth=1 "$2" "$3"
  git checkout -q --detach FETCH_HEAD
  test "$(git rev-parse HEAD)" = "$3"
}
fetch fbterm https://salsa.debian.org/debian/fbterm.git "$FB_BASE"
git apply --index "$root/patches/fbterm.patch"
test "$(git write-tree)" = "$FB_TREE"
while read -r p; do patch -p1 --fuzz=0 < "debian/patches/$p"; done < debian/patches/series
autoreconf -fi
./configure --enable-gpm
make -j"$(nproc)"
make check
c++ -fno-rtti -Isrc/lib "$root/tests/tty.cpp" src/lib/libshell.a -lutil -o "$work/tty-test"
"$work/tty-test"
install -m 755 src/fbterm "$out/fbterm"
tic -x -o "$out/terminfo" terminfo/fbterm
install -m 644 doc/fbterm.1 "$out/fbterm.1"
fetch uim https://github.com/khaliforce/uim.git "$UIM_BASE"
git submodule update --init --recursive --depth 1
git apply --index "$root/patches/uim.patch"
test "$(git write-tree)" = "$UIM_TREE"
prefix=$out/uim
"$root/scripts/uim.sh" "$prefix" "$UIM_COMMIT"
cd "$root"
sha256sum "$out/fbterm" "$out/fbterm.1" "$out/terminfo/f/fbterm" "$prefix/bin/uim-fep" > "$out/checksums"
ln -sfnT "$out" "$HOME/.local/opt/tty-ko/candidate"
echo "Checks passed. Candidate: $out"
