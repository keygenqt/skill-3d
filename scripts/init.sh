#!/bin/bash

source "$(dirname "$0")/common.sh"

setup_root

# Ensure uv is installed
if ! command -v uv &> /dev/null; then
  print_pretty "uv not found, installing" "info"
  curl -LsSf https://astral.sh/uv/install.sh | sh || { print_pretty "uv install failed" "error"; exit 1; }
  export PATH="$HOME/.local/bin:$PATH"
fi

# Sync dependencies and create .venv
print_pretty "Sync dependencies" "info"
uv sync || { print_pretty "Sync failed" "error"; exit 1; }

print_pretty "Init done" "success"
