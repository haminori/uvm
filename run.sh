#!/usr/bin/env sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$root/src"
export PYTHONDONTWRITEBYTECODE=1

case "${1:-}" in
    test)
        python3 -m unittest discover -s "$root/tests" -v
        ;;
    "")
        python3 -m uvm.assembler "$root/examples/spec_test.csv" \
            "$root/program.bin" --test
        ;;
    *)
        python3 -m uvm.assembler "$@"
        ;;
esac
