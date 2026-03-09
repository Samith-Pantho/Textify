#!/bin/bash
pip install -r requirements.txt
pyinstaller --onefile --noconsole --name Textify \
            --add-data "ui:ui" \
            --add-data "utils:utils" \
            main.py
echo "Build complete. Check the dist/ directory."
