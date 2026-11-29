#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "${1:-}" in
    --capture) shift; exec tools/emulator/run.sh capture ../随手口袋.jar captures/screens/original "$@" ;;
    '') exec tools/emulator/run.sh gui ../随手口袋.jar ;;
    *) echo 'Usage: work/run_original.sh [--capture [keycode or wait=milliseconds ...]]' >&2; exit 2 ;;
esac
