import cv2
import numpy as np
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.screen_capture import ScreenCapture
from vision.preprocessor import ImagePreprocessor
from vision.player_detector import PlayerDetector
from vision.hud_detector import HUDDetector

print("=== Diagnóstico del Bot ===")
print("Capturando pantalla...")

sc = ScreenCapture()
frame = sc.capture()
print(f"Pantalla capturada: {frame.shape}")

cv2.imwrite("/tmp/bot_capture.png", frame)
print("Guardado: /tmp/bot_capture.png")

preprocessor = ImagePreprocessor()
processed = preprocessor.preprocess(frame)
cv2.imwrite("/tmp/bot_processed.png", (processed * 255).astype(np.uint8))
print("Guardado: /tmp/bot_processed.png")

detector = PlayerDetector()
p1, p2 = detector.detect_players(frame)
print(f"\nJugador 1 detectado: {p1}")
print(f"Jugador 2 detectado: {p2}")

hud = HUDDetector()
hud_info = hud.get_hud_info(frame)
print(f"\nHUD Info:")
print(f"  Vida P1: {hud_info['player1_damage']}%")
print(f"  Vida P2: {hud_info['player2_damage']}%")
print(f"  Stocks P1: {hud_info['player1_stocks']}")
print(f"  Stocks P2: {hud_info['player2_stocks']}")

hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
print(f"\nColores HSV promedio (parte superior):")
top_region = hsv[0:hsv.shape[0]//4, :]
print(f"  Hue: {np.mean(top_region[:,:,0]):.1f}")
print(f"  Sat: {np.mean(top_region[:,:,1]):.1f}")
print(f"  Val: {np.mean(top_region[:,:,2]):.1f}")

print(f"\nTamaño de pantalla: {frame.shape[1]}x{frame.shape[0]}")

# Detectar regiones con colores llamativos
mask_red = cv2.inRange(hsv, np.array([0, 100, 100]), np.array([10, 255, 255]))
mask_blue = cv2.inRange(hsv, np.array([100, 100, 100]), np.array([130, 255, 255]))
mask_yellow = cv2.inRange(hsv, np.array([20, 100, 100]), np.array([35, 255, 255]))
mask_white = cv2.inRange(hsv, np.array([0, 0, 200]), np.array([180, 30, 255]))

print(f"\nDetección de colores:")
print(f"  Rojo: {np.sum(mask_red > 0)} px")
print(f"  Azul: {np.sum(mask_blue > 0)} px")
print(f"  Amarillo: {np.sum(mask_yellow > 0)} px")
print(f"  Blanco: {np.sum(mask_white > 0)} px")

print("\n=== Fin diagnóstico ===")
