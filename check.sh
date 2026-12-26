#!/bin/bash
set -eu
cd "$(dirname "$0")"
dir=$HOME/.config/tty-ko
source versions
program=$(cat "$dir/program")
test -x "$program"
test "$(cat "$dir/version")" = "$(dpkg-query -W -f='${Version}' fbterm)"
test "$(cat "$dir/current/uim/BUILD_COMMIT")" = "$UIM_COMMIT"
sha256sum -c "$dir/current/checksums"
cmp "$dir/current/fbterm" "$program"
/usr/sbin/getcap "$program" | grep -F cap_sys_tty_config=ep
infocmp fbterm >/dev/null
fc-match 'Noto Sans Mono CJK KR'
(ulimit -Sn 1024; timeout 30 python3 tests/fep.py "$dir/current/uim/bin/uim-fep")
test -x "$HOME/.local/bin/tty-ko"
cmp config/tty-ko "$HOME/.local/bin/tty-ko"
echo 'Software checks passed.'
[ -r /dev/fb0 ] && [ -w /dev/fb0 ] || echo 'Warning: /dev/fb0 missing or inaccessible.'
[ -S /dev/gpmctl ] || echo 'Warning: gpm socket missing.'
echo 'Run tty-ko manually from a local console.'
case $(locale charmap) in UTF-8) ;; *) echo 'Warning: use a UTF-8 locale.';; esac
