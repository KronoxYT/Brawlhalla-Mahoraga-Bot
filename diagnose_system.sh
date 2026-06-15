#!/bin/bash
# =============================================================
# Script de diagnóstico para Bot Brawlhalla en Ubuntu/Linux
# Ejecuta: chmod +x diagnose_system.sh && ./diagnose_system.sh
# Pega el output completo de vuelta a Claude
# =============================================================

OUTPUT_FILE="diagnostico_resultado.txt"
echo "" > $OUTPUT_FILE

log() {
    echo "$1" | tee -a $OUTPUT_FILE
}

log "=============================================="
log "  DIAGNÓSTICO BOT BRAWLHALLA - $(date)"
log "=============================================="

# --- Sistema ---
log ""
log "=== SISTEMA ==="
log "OS: $(lsb_release -d 2>/dev/null | cut -f2 || cat /etc/os-release | grep PRETTY_NAME | cut -d= -f2)"
log "Kernel: $(uname -r)"
log "Arch: $(uname -m)"
log "RAM: $(free -h | awk '/^Mem:/{print $2}') total, $(free -h | awk '/^Mem:/{print $7}') disponible"
log "CPU: $(grep 'model name' /proc/cpuinfo | head -1 | cut -d: -f2 | xargs)"
log "GPU: $(lspci | grep -i 'vga\|3d\|display' 2>/dev/null || echo 'No detectada')"

# --- Sesión gráfica ---
log ""
log "=== SESIÓN GRÁFICA ==="
log "XDG_SESSION_TYPE: ${XDG_SESSION_TYPE:-no definido}"
log "DISPLAY: ${DISPLAY:-no definido}"
log "WAYLAND_DISPLAY: ${WAYLAND_DISPLAY:-no definido}"
log "XDG_CURRENT_DESKTOP: ${XDG_CURRENT_DESKTOP:-no definido}"
log "DBUS_SESSION_BUS_ADDRESS: ${DBUS_SESSION_BUS_ADDRESS:-no definido}"

# --- Python ---
log ""
log "=== PYTHON ==="
for py in python3 python3.10 python3.11 python3.12 python3.13 python3.14; do
    if command -v $py &>/dev/null; then
        log "$py: $($py --version 2>&1) -> $(which $py)"
    fi
done

# --- Entorno virtual ---
log ""
log "=== ENTORNO VIRTUAL ==="
if [ -d "venv" ]; then
    log "venv/ existe: SI"
    log "Python en venv: $(venv/bin/python --version 2>&1)"
    log "Pip en venv: $(venv/bin/pip --version 2>&1)"
    
    log ""
    log "--- Paquetes instalados en venv ---"
    venv/bin/pip list 2>&1 | tee -a $OUTPUT_FILE
else
    log "venv/ existe: NO"
    log "Python activo: $(python3 --version 2>&1)"
    log ""
    log "--- Paquetes instalados (sistema) ---"
    pip3 list 2>/dev/null | tee -a $OUTPUT_FILE || pip list 2>/dev/null | tee -a $OUTPUT_FILE
fi

# --- Dependencias críticas una a una ---
log ""
log "=== VERIFICACIÓN DE IMPORTS PYTHON ==="
PYTHON_BIN=$([ -d "venv" ] && echo "venv/bin/python" || echo "python3")

$PYTHON_BIN -c "import cv2; print('cv2: OK -', cv2.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import numpy; print('numpy: OK -', numpy.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import torch; print('torch: OK -', torch.__version__, '| CUDA:', torch.cuda.is_available())" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import stable_baselines3; print('stable_baselines3: OK -', stable_baselines3.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import gymnasium; print('gymnasium: OK -', gymnasium.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import PyQt5; from PyQt5.QtWidgets import QApplication; print('PyQt5: OK')" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import mss; print('mss: OK -', mss.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import pynput; print('pynput: OK')" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import matplotlib; print('matplotlib: OK -', matplotlib.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import pandas; print('pandas: OK -', pandas.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import sklearn; print('sklearn: OK -', sklearn.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import PIL; print('Pillow: OK -', PIL.__version__)" 2>&1 | tee -a $OUTPUT_FILE
$PYTHON_BIN -c "import pytesseract; print('pytesseract: OK')" 2>&1 | tee -a $OUTPUT_FILE

# --- Test de imports del propio proyecto ---
log ""
log "=== TEST DE IMPORTS DEL PROYECTO ==="
$PYTHON_BIN -c "
import sys, os
sys.path.insert(0, os.getcwd())
errores = []

modulos = [
    ('config', 'config'),
    ('core.game_constants', 'Actions, Keys, GameStates'),
    ('core.input_controller', 'InputController'),
    ('core.screen_capture', 'ScreenCapture'),
    ('vision.preprocessor', 'ImagePreprocessor'),
    ('vision.player_detector', 'PlayerDetector'),
    ('vision.hud_detector', 'HUDDetector'),
    ('vision.game_state', 'GameStateDetector'),
    ('vision.state_extractor', 'StateExtractor'),
    ('ai.reward', 'RewardCalculator'),
    ('ai.replay_memory', 'ReplayMemory'),
    ('ai.pattern_analyzer', 'PatternAnalyzer'),
    ('ai.difficulty', 'DifficultyManager'),
    ('ai.basic_behavior', 'BasicBehavior'),
    ('ai.rl_agent', 'RLAgent'),
    ('ai.mahoraga_engine', 'MahoragaEngine'),
    ('data.session_recorder', 'SessionRecorder'),
    ('data.model_manager', 'ModelManager'),
    ('data.pattern_db', 'PatternDB'),
]

for mod, items in modulos:
    try:
        m = __import__(mod, fromlist=[items])
        print(f'  OK: {mod}')
    except Exception as e:
        print(f'  ERROR: {mod} -> {e}')
        errores.append((mod, str(e)))

print(f'')
print(f'Total errores: {len(errores)}')
" 2>&1 | tee -a $OUTPUT_FILE

# --- Test específico de shapes RL ---
log ""
log "=== TEST SHAPES RL (observation space) ==="
$PYTHON_BIN -c "
import sys, os, numpy as np
sys.path.insert(0, os.getcwd())
try:
    from vision.preprocessor import ImagePreprocessor
    p = ImagePreprocessor()
    fake = np.zeros((720, 1280, 3), dtype=np.uint8)
    out = p.preprocess(fake)
    print(f'Preprocessor output shape: {out.shape} dtype: {out.dtype}')
    print(f'  Esperado por RLAgent: (160, 210, 3) o similar')
    
    # Simular _prepare_observation
    obs = (out * 255).astype(np.uint8)
    obs_t = np.transpose(obs, (2, 0, 1))
    print(f'Observation shape tras transpose(2,0,1): {obs_t.shape}')
    print(f'  RLAgent espera observation_space: (3, 160, 210)')
    if obs_t.shape == (3, 160, 210):
        print('  Shape CORRECTO')
    else:
        print(f'  Shape INCORRECTO - hay mismatch!')
except Exception as e:
    print(f'ERROR: {e}')
    import traceback; traceback.print_exc()
" 2>&1 | tee -a $OUTPUT_FILE

# --- Test captura de pantalla ---
log ""
log "=== TEST CAPTURA DE PANTALLA ==="
$PYTHON_BIN -c "
import sys, os
sys.path.insert(0, os.getcwd())
try:
    from core.screen_capture import ScreenCapture
    sc = ScreenCapture()
    print(f'Método de captura: {sc.get_method()}')
    print(f'Resolución: {sc.resolution}')
    import time
    t0 = time.time()
    frame = sc.capture()
    elapsed = time.time() - t0
    print(f'Frame shape: {frame.shape}')
    print(f'Tiempo de captura: {elapsed*1000:.1f}ms')
    import cv2
    cv2.imwrite('/tmp/test_capture.png', frame)
    print('Frame guardado en /tmp/test_capture.png')
except Exception as e:
    print(f'ERROR: {e}')
    import traceback; traceback.print_exc()
" 2>&1 | tee -a $OUTPUT_FILE

# --- Herramientas del sistema ---
log ""
log "=== HERRAMIENTAS DEL SISTEMA ==="
for tool in xdotool tesseract ffmpeg wmctrl xwininfo xrandr; do
    if command -v $tool &>/dev/null; then
        log "$tool: $(which $tool) - $($tool --version 2>&1 | head -1)"
    else
        log "$tool: NO INSTALADO"
    fi
done

# --- CUDA / GPU ---
log ""
log "=== CUDA / GPU ==="
if command -v nvidia-smi &>/dev/null; then
    nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free --format=csv,noheader 2>&1 | tee -a $OUTPUT_FILE
else
    log "nvidia-smi: no disponible"
fi

$PYTHON_BIN -c "
import torch
print(f'PyTorch CUDA disponible: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'  Dispositivo: {torch.cuda.get_device_name(0)}')
    print(f'  Versión CUDA: {torch.version.cuda}')
" 2>&1 | tee -a $OUTPUT_FILE

# --- Permisos de input ---
log ""
log "=== PERMISOS DE INPUT (pynput) ==="
log "Grupos del usuario: $(groups)"
log "¿Miembro de 'input'?: $(groups | grep -o 'input' || echo 'NO - puede causar problemas con pynput')"
if [ -e /dev/uinput ]; then
    log "/dev/uinput permisos: $(ls -la /dev/uinput)"
else
    log "/dev/uinput: no existe"
fi

# --- Estructura del proyecto ---
log ""
log "=== ESTRUCTURA DEL PROYECTO ==="
find . -name "*.py" | grep -v __pycache__ | grep -v venv | sort 2>&1 | tee -a $OUTPUT_FILE

log ""
log "=============================================="
log "  DIAGNÓSTICO COMPLETO"
log "  Resultado guardado en: $OUTPUT_FILE"
log "=============================================="
echo ""
echo ">>> Pega el contenido de '$OUTPUT_FILE' de vuelta a Claude <<<"
