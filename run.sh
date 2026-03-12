#!/bin/bash
# One-Step Catch Claw - Quick Launcher Script
# This script provides quick access to the OpenClaw deployment tool

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEPLOY_SCRIPT="$SCRIPT_DIR/deploy.py"

# Check if Python is available
if command -v python3 &> /dev/null; then
    PYTHON_EXEC="python3"
elif command -v python &> /dev/null; then
    PYTHON_EXEC="python"
else
    echo "Error: Python not found. Please install Python 3.8+"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_EXEC -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
REQUIRED_VERSION="3.8"

echo "One-Step Catch Claw - OpenClaw Deployment Tool"
echo "=============================================="
echo ""

# Run the deployment script
exec $PYTHON_EXEC "$DEPLOY_SCRIPT" "$@"
