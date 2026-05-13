#!/bin/bash
# Double-click in Finder to start the app (macOS). Opens Terminal and runs the server.
cd "$(dirname "$0")" || exit 1
if [[ ! -x venv/bin/python ]]; then
  echo "Missing venv/bin/python — create a venv and: pip install -r requirements.txt"
  read -r -p "Press Enter to close..."
  exit 1
fi
exec venv/bin/python run_server.py
