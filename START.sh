#!/bin/sh
# Start from any working directory; quotes preserve spaces in project paths.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ -x "$ROOT/.venv/bin/python" ]; then
    exec "$ROOT/.venv/bin/python" -u "$ROOT/start.py" "$@"
fi
exec python3 -u "$ROOT/start.py" "$@"
