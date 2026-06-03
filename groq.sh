#!/bin/bash
# groq-cli launcher — activates venv and runs cli.py

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"

if [ -d "$VENV_DIR" ]; then
    source "$VENV_DIR/bin/activate" || {
        echo "Failed to activate virtual environment."
        exit 1
    }
fi

python "$SCRIPT_DIR/cli.py" "$@"
