#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker run --rm -v "$PWD:/repo:ro" debian:13 bash -ec '
    apt-get update -qq
    apt-get install --no-install-recommends -y sudo
    useradd -m tester
    echo "tester ALL=(ALL:ALL) NOPASSWD:ALL" >/etc/sudoers.d/tester
    cd /repo
    cp /home/tester/.profile /tmp/profile.before
    sudo -Hu tester ./install.sh
    cmp /tmp/profile.before /home/tester/.profile
    test -x /home/tester/.local/bin/tty-ko
    test ! -e /usr/bin/fbterm
    test ! -e /home/tester/.config/tty-ko/program
    test ! -e /home/tester/.config/tty-ko/version
    sudo -Hu tester ./check.sh
    program=/home/tester/.local/bin/fbterm
    original=$(stat -c %i "$program")
    sudo -Hu tester ./install.sh --candidate
    test "$(stat -c %i "$program")" != "$original"
    sudo -Hu tester ./uninstall.sh
    test "$(stat -c %i "$program")" = "$original"
    /usr/sbin/getcap "$program" | grep -F cap_sys_tty_config=ep
    if sudo -Hu tester /home/tester/.local/bin/tty-ko </dev/null; then exit 1; fi
    sudo -Hu tester ./uninstall.sh
    cmp /tmp/profile.before /home/tester/.profile
    test ! -e /home/tester/.local/bin/tty-ko
    test ! -e "$program"
    test ! -e /home/tester/.terminfo/f/fbterm
    test ! -e /home/tester/.local/share/man/man1/fbterm.1
    sudo -Hu tester cp /bin/true "$program"
    sudo -Hu tester touch /home/tester/.terminfo/f/fbterm
    cat >> /home/tester/.profile << "PROFILE"

# BEGIN tty-ko
if [ -r "$HOME/.config/tty-ko/login.sh" ]; then
    . "$HOME/.config/tty-ko/login.sh"
fi
# END tty-ko
PROFILE
    cp /home/tester/.profile /tmp/previous
    sudo -Hu tester touch /home/tester/.config/tty-ko/login.sh
    sudo -Hu tester cp /bin/true /home/tester/.local/bin/tty-ko
    sudo -Hu tester ./install.sh --candidate
    cmp /tmp/profile.before /home/tester/.profile
    test ! -e /home/tester/.config/tty-ko/login.sh
    sudo -Hu tester ./uninstall.sh
    test -f /home/tester/.config/tty-ko/login.sh
    cmp /bin/true /home/tester/.local/bin/tty-ko
    cmp /bin/true "$program"
    test -f /home/tester/.terminfo/f/fbterm
    test ! -s /home/tester/.terminfo/f/fbterm
    cmp /tmp/previous /home/tester/.profile
    echo "Clean install, checks and rollback passed."
'
