#!/bin/bash
set -eu
cd "$(dirname "$0")"
dir=$HOME/.config/tty-ko
source versions
program=$HOME/.local/bin/fbterm
test -x "$program"
test "$(stat -c %u:%g:%a "$program")" = "0:$(id -g):750"
test "$(cat "$dir/current/uim/BUILD_COMMIT")" = "$UIM_COMMIT"
sha256sum -c "$dir/current/checksums"
cmp "$dir/current/fbterm" "$program"
/usr/sbin/getcap "$program" | grep -F cap_sys_tty_config=ep
cmp "$dir/current/terminfo/f/fbterm" "$HOME/.terminfo/f/fbterm"
cmp "$dir/current/fbterm.1" "$HOME/.local/share/man/man1/fbterm.1"
test "$(tput -T fbterm colors)" = 256
test "$(tput -T fbterm setaf 214)" = $'\033[38;5;214m'
test "$(tput -T fbterm setrgbb 12 34 56)" = $'\033[48;2;12;34;56m'
for key in kf{1..12} kcuu1 kcud1 kcub1 kcuf1; do
    test "$(tput -T fbterm "$key")" = "$(tput -T linux "$key")"
done
fc-match 'Noto Sans Mono CJK KR'
for term in linux fbterm; do
    (ulimit -Sn 1024; timeout 120 python3 tests/fep.py "$dir/current/uim/bin/uim-fep" "$term")
done
test -x "$HOME/.local/bin/tty-ko"
cmp config/tty-ko "$HOME/.local/bin/tty-ko"
echo 'Software checks passed.'
[ -r /dev/fb0 ] && [ -w /dev/fb0 ] || echo 'Warning: /dev/fb0 missing or inaccessible.'
[ -S /dev/gpmctl ] || echo 'Warning: gpm socket missing.'
echo 'Run tty-ko manually from a local console.'
case $(locale charmap) in UTF-8) ;; *) echo 'Warning: use a UTF-8 locale.';; esac
