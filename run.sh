#!/bin/bash
# Script para ejecutar el Bot de Brawlhalla - Mahoraga
cd "$(dirname "$0")"
source venv/bin/activate

# Force X11 backend for Qt (more compatible)
export QT_QPA_PLATFORM=xcb
PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
export QT_QPA_PLATFORM_PLUGIN_PATH="$(pwd)/venv/lib/python${PY_VER}/site-packages/PyQt5/Qt5/plugins/platforms"

python main.py
