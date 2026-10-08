#!/bin/bash
# Quick setup script for FOREST MCP
# RNA secondary structure analysis and probe design toolkit

set -e
cd "$(dirname "$0")"

echo "Setting up FOREST MCP..."

# Create conda/mamba environment with Python 3.10
(command -v mamba >/dev/null 2>&1 && mamba create -p ./env python=3.10 -y) || \
(command -v conda >/dev/null 2>&1 && conda create -p ./env python=3.10 -y) || \
(echo "Warning: Neither mamba nor conda found, creating venv instead" && python3 -m venv ./env)

# Install MCP dependencies
./env/bin/pip install fastmcp loguru pytest --ignore-installed

echo "Setup complete for FOREST MCP!"
echo "To activate: conda activate ./env"
