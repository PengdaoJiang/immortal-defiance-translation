#!/bin/sh
# Read-only process-local precheck. Invoke before the direct-script Python launch.
# Existing __pycache__ files are retained; no file is created/deleted here.
set -eu
if [ "$#" -ne 1 ]; then
    printf '%s\n' 'usage: reject_legacy_pyc.sh EXACT_REPOSITORY_ROOT' >&2
    exit 2
fi
repo=$1
if ! legacy=$(find "$repo/scripts" -name '*.pyc' ! -path '*/__pycache__/*' -print -quit); then
    printf '%s\n' 'Cannot establish absence of project legacy bytecode; do not launch.' >&2
    exit 2
fi
if [ -n "$legacy" ]; then
    printf 'Legacy project bytecode must be inspected before launch: %s\n' "$legacy" >&2
    exit 1
fi
