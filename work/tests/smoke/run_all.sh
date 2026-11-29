#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
export PYTHONDONTWRITEBYTECODE=1
if [ "$#" -eq 0 ]; then
    if python3 -c 'import pytest' 2>/dev/null; then
        python3 -m pytest -p no:cacheprovider work/tests -q
    else
        uv run --offline --no-project --with pytest==8.4.2 --python 3.14 -m pytest -p no:cacheprovider work/tests -q
    fi
fi
exec python3 work/tests/smoke/smoke.py "$@"
