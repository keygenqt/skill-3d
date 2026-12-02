#!/bin/bash

source "$(dirname "$0")/common.sh"

setup_root

print_pretty "Build block" "info"
uv run elements/block.py || { print_pretty "Build failed" "error"; exit 1; }
uv run elements/lid.py || { print_pretty "Build failed" "error"; exit 1; }
print_pretty "Done: output/block.step, output/lid.step" "success"
