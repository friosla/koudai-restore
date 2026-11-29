#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build
python3 server/local_server.py >build/local-server.log 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true' EXIT
trap 'exit 130' INT TERM
i=0
until grep -q '^Listening on ' build/local-server.log; do
    if ! kill -0 "$server_pid" 2>/dev/null || [ "$i" -ge 60 ]; then cat build/local-server.log >&2; exit 1; fi
    i=$((i+1))
    sleep 0.1
done
export RMS_HOME="${RMS_HOME:-$PWD/build/rms-local}"
if [ "$#" -gt 0 ]; then
    tools/emulator/run.sh capture "$PWD/build/kdjl_local.jar" "$@"
else
    tools/emulator/run.sh gui "$PWD/build/kdjl_local.jar"
fi
