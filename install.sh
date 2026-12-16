#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
(( EUID != 0 )) || { echo 'Run as the login user, without sudo.' >&2; exit 1; }
case ${1:-install} in
  install) ./dependencies.sh; ./build.sh ;;
  --candidate) ;;
  *) echo 'Usage: ./install.sh [--candidate]' >&2; exit 2 ;;
esac
python3 scripts/manage.py install
