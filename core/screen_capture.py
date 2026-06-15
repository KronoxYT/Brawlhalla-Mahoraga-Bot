"""
screen_capture.py — Captura de pantalla optimizada para Ubuntu 26 / Wayland.

Estrategia de captura (en orden de velocidad):
  1. mss   → X11 (XWayland)  ~5-15ms  ← preferido
  2. pyscreenshot + PIL       ~20-40ms
  3. xwd / import subprocess  ~50ms
  4. negro (fallback seguro)

El problema original era lanzar un subprocess D-Bus por cada frame (~772ms).
Ahora se mantiene una sola instancia de mss y se reutiliza entre frames.
"""

import numpy as np
import cv2
import os
import time
import subprocess
from typing import Optional, Tuple
from config import config


class ScreenCapture:
    def __init__(self):
        self.resolution: Tuple[int, int] = (1920, 1080)
        self._sct = None
        self._monitor = None
        self.capture_method = self._init_capture()

    # ------------------------------------------------------------------
    # Inicialización
    # ------------------------------------------------------------------

    def _init_capture(self) -> str:
        """Elige e inicializa el mejor método disponible."""
        # mss funciona sobre XWayland (DISPLAY=:0) que Ubuntu 26 provee
        if os.environ.get("DISPLAY"):
            try:
                import mss
                self._sct = mss.mss()
                self._monitor = self._sct.monitors[1]
                self.resolution = (
                    self._monitor["width"],
                    self._monitor["height"],
                )
                # Captura de prueba para validar
                raw = self._sct.grab(self._monitor)
                _ = np.frombuffer(raw.bgra, dtype=np.uint8)
                return "mss"
            except Exception as e:
                print(f"[ScreenCapture] mss falló: {e}")

        # Fallback: pyscreenshot
        try:
            import pyscreenshot as ImageGrab
            img = ImageGrab.grab()
            self.resolution = img.size
            return "pyscreenshot"
        except Exception as e:
            print(f"[ScreenCapture] pyscreenshot falló: {e}")

        print("[ScreenCapture] Usando fallback negro. Captura no funcional.")
        return "black"

    # ------------------------------------------------------------------
    # Captura principal
    # ------------------------------------------------------------------

    def capture(self) -> np.ndarray:
        if self.capture_method == "mss":
            return self._capture_mss()
        elif self.capture_method == "pyscreenshot":
            return self._capture_pyscreenshot()
        return self._black_frame()

    def _capture_mss(self) -> np.ndarray:
        try:
            raw = self._sct.grab(self._monitor)
            # mss devuelve BGRA — convertimos a BGR
            frame = np.frombuffer(raw.bgra, dtype=np.uint8).reshape(
                raw.height, raw.width, 4
            )
            return frame[:, :, :3].copy()  # BGR, sin canal alpha
        except Exception as e:
            print(f"[ScreenCapture] Error mss: {e}")
            # Reintentar reconexión
            try:
                import mss
                self._sct = mss.mss()
                self._monitor = self._sct.monitors[1]
            except Exception:
                pass
            return self._black_frame()

    def _capture_pyscreenshot(self) -> np.ndarray:
        try:
            import pyscreenshot as ImageGrab
            from PIL import Image
            img = ImageGrab.grab()
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            return frame
        except Exception as e:
            print(f"[ScreenCapture] Error pyscreenshot: {e}")
            return self._black_frame()

    def _black_frame(self) -> np.ndarray:
        h, w = self.resolution[1], self.resolution[0]
        return np.zeros((h, w, 3), dtype=np.uint8)

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------

    def capture_region(self, x: int, y: int, w: int, h: int) -> np.ndarray:
        frame = self.capture()
        fh, fw = frame.shape[:2]
        x1 = max(0, x)
        y1 = max(0, y)
        x2 = min(fw, x + w)
        y2 = min(fh, y + h)
        return frame[y1:y2, x1:x2]

    def find_window(self, window_title: str = "Brawlhalla") -> Optional[Tuple[int, int, int, int]]:
        """Busca la ventana del juego con xdotool (disponible en el sistema)."""
        try:
            result = subprocess.run(
                ["xdotool", "search", "--name", window_title],
                capture_output=True, text=True, timeout=2
            )
            if result.stdout.strip():
                wid = result.stdout.strip().split("\n")[0]
                geom = subprocess.run(
                    ["xdotool", "getwindowgeometry", wid],
                    capture_output=True, text=True, timeout=2
                )
                # Formato: "  Position: X,Y\n  Geometry: WxH"
                lines = geom.stdout.strip().split("\n")
                pos_line = next((l for l in lines if "Position" in l), None)
                geo_line = next((l for l in lines if "Geometry" in l), None)
                if pos_line and geo_line:
                    x, y = map(int, pos_line.split(":")[1].strip().split(","))
                    w, h = map(int, geo_line.split(":")[1].strip().split("x"))
                    self.resolution = (w, h)
                    return (x, y, w, h)
        except Exception:
            pass
        return None

    def benchmark(self, n: int = 10) -> float:
        """Mide el tiempo promedio de captura en ms."""
        t0 = time.perf_counter()
        for _ in range(n):
            self.capture()
        return (time.perf_counter() - t0) / n * 1000

    def set_capture_area(self, x: int, y: int, w: int, h: int):
        if self.capture_method == "mss" and self._sct:
            self._monitor = {"top": y, "left": x, "width": w, "height": h}
        self.resolution = (w, h)

    def get_fps(self) -> float:
        return config.capture.target_fps

    def get_method(self) -> str:
        return self.capture_method

    def __del__(self):
        if self._sct:
            try:
                self._sct.close()
            except Exception:
                pass
