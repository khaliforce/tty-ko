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
    sudo -Hu tester ./check.sh
    sudo -Hu tester ./uninstall.sh
    cmp /tmp/profile.before /home/tester/.profile
    echo "Clean install, checks and rollback passed."
'
