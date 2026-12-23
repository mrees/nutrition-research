#!/bin/bash
# Start the SoloNutrition Sources editor at http://127.0.0.1:5050 (this Mac only).
# Edits are saved straight to sources.db in this folder.
cd "$(dirname "$0")"
# Install Flask for this user if it is missing
python3 -c "import flask" 2>/dev/null || python3 -m pip install --user -q flask
echo "Open http://127.0.0.1:5050 in your browser. Press Ctrl+C to stop."
python3 sources_app.py
