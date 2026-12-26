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
    sudo -Hu tester ./check.sh
    if sudo -Hu tester /home/tester/.local/bin/tty-ko </dev/null; then exit 1; fi
    sudo -Hu tester ./uninstall.sh
    cmp /tmp/profile.before /home/tester/.profile
    test ! -e /home/tester/.local/bin/tty-ko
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
    cmp /tmp/previous /home/tester/.profile
    echo "Clean install, checks and rollback passed."
'
