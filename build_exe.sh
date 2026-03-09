#!/bin/bash
pip install -r requirements.txt
pyinstaller --onefile --noconsole --name Textify \
            --add-data "ui:ui" \
            --add-data "utils:utils" \
            --collect-all qtawesome \
            main.py
echo "Build complete. Check the dist/ directory."
