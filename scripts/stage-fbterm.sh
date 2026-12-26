#!/bin/sh
# Run as root inside the caller's empty staging directory. Read the binary on stdin.
set -eu
umask 077
mkdir private
cd private
test "$(stat -c %u:%a .)" = 0:700
trap 'rm -f fbterm; cd ..; rmdir private' EXIT
cat >fbterm
chown "0:$1" fbterm
chmod 0750 fbterm
/usr/sbin/setcap cap_sys_tty_config=ep fbterm
mv -T fbterm ../fbterm
