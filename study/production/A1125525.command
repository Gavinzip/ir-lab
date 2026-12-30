#!/bin/zsh
set -eu
cd "${0:A:h}"
if [[ -d ../../code/study && ! -d code/study ]]; then cd ../..; fi
export PATH="$HOME/.local/bin:$PATH"
export PYTHONPATH=code
exec uv run --with-requirements requirements.txt python -B -m study.launch
