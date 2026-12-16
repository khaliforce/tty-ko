#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
files=(packages.txt)
case $(dpkg --print-architecture) in amd64|i386) files+=(packages-x86.txt);; esac
sudo apt-get update
xargs -a <(cat "${files[@]}") sudo apt-get install -y --no-install-recommends
