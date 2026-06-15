#!/bin/bash
# Script para ejecutar el Bot de Brawlhalla - Mahoraga
cd "$(dirname "$0")"
source venv/bin/activate

# Force X11 backend for Qt (more compatible)
export QT_QPA_PLATFORM=xcb
export QT_QPA_PLATFORM_PLUGIN_PATH="$(pwd)/venv/lib/python3.14/site-packages/PyQt5/Qt5/plugins/platforms"

python main.py
