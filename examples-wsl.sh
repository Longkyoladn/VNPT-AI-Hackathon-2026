#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Linux ]] || { echo "Run this script in WSL Linux."; exit 1; }
export VNPT_LINUX_VENV="$HOME/.venvs/vnpt-track2-py313"
export PYTHONUTF8=1 LITELLM_LOCAL_MODEL_COST_MAP=True
envdir="$VNPT_LINUX_VENV"
lock=harness/requirements.lock
digest=$(sha256sum "$lock" | cut -d' ' -f1)
if [[ ! -x "$envdir/bin/harbor" || ! -f "$envdir/.vnpt-lock" || "$(cat "$envdir/.vnpt-lock")" != "$digest" ]]; then
    if command -v uv >/dev/null; then
        if [[ ! -x "$envdir/bin/python" ]]; then
            uv venv --python 3.13 "$envdir"
        fi
        uv pip install --python "$envdir/bin/python" -r "$lock"
    else
        py=python3
        if command -v python3.13 >/dev/null; then py=python3.13; fi
        "$py" -c 'import sys; assert sys.version_info >= (3, 12)' || {
            echo "WSL needs uv or Python 3.12+ with venv."; exit 1;
        }
        if [[ ! -x "$envdir/bin/python" ]]; then "$py" -m venv "$envdir"; fi
        "$envdir/bin/python" -m pip install -r "$lock"
    fi
    printf '%s\n' "$digest" > "$envdir/.vnpt-lock"
fi
export PATH="$envdir/bin:$PATH"
exec "$envdir/bin/python" examples.py "$@"
