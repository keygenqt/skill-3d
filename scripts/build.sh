#!/bin/bash

source "$(dirname "$0")/common.sh"

setup_root

print_pretty "Build grid cube" "info"
uv run elements/cube.py || { print_pretty "Build failed" "error"; exit 1; }
print_pretty "Done: output/grid_cube.step" "success"
