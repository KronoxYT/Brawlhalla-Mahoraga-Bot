import numpy as np
import cv2
import subprocess
import os
import time
import sys
from typing import Optional, Tuple
from config import config

WAYLAND_HELPER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "vision", "wayland_capture.py"
)
CAPTURE_PATH = "/tmp/bot_screen.png"

class ScreenCapture:
    def __init__(self):
        self.resolution = None
        self.capture_method = self._detect_method()
        self._setup_resolution()

    def _detect_method(self) -> str:
        session_type = os.environ.get("XDG_SESSION_TYPE", "")
        if session_type == "wayland":
            if os.path.exists(WAYLAND_HELPER):
                return "wayland_portal"
            return "wayland_fallback"
        return "mss"

    def _setup_resolution(self):
        if self.capture_method == "mss":
            import mss
            self.sct = mss.mss()
            if config.capture.auto_resolution:
                monitor = self.sct.monitors[1]
                self.resolution = (monitor["width"], monitor["height"])
            else:
                self.resolution = config.capture.fixed_resolution
        else:
            self.resolution = (1920, 1080)

    def capture(self) -> np.ndarray:
        if self.capture_method == "mss":
            return self._capture_mss()
        elif self.capture_method == "wayland_portal":
            return self._capture_wayland()
        else:
            return self._capture_fallback()

    def _capture_mss(self) -> np.ndarray:
        monitor = self.sct.monitors[1]
        screenshot = self.sct.grab(monitor)
        frame = np.array(screenshot)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
        return frame

    def _capture_wayland(self) -> np.ndarray:
        try:
            python_bin = self._find_system_python()
            result = subprocess.run(
                [python_bin, WAYLAND_HELPER],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0 and os.path.exists(CAPTURE_PATH):
                frame = cv2.imread(CAPTURE_PATH)
                if frame is not None:
                    self.resolution = (frame.shape[1], frame.shape[0])
                    return frame
        except (subprocess.TimeoutExpired, Exception):
            pass
        return np.zeros((self.resolution[1], self.resolution[0], 3), dtype=np.uint8)

    def _capture_fallback(self) -> np.ndarray:
        return np.zeros((self.resolution[1], self.resolution[0], 3), dtype=np.uint8)

    def _find_system_python(self) -> str:
        for path in ["/usr/bin/python3", "/usr/bin/python3.12", "/usr/bin/python3.11"]:
            if os.path.exists(path):
                return path
        return "python3"

    def capture_region(self, x: int, y: int, w: int, h: int) -> np.ndarray:
        frame = self.capture()
        return frame[y:y+h, x:x+w]

    def find_window(self, window_title: str = "Brawlhalla") -> Optional[Tuple[int, int, int, int]]:
        try:
            result = subprocess.run(
                ["xdotool", "search", "--name", window_title],
                capture_output=True, text=True
            )
            if result.stdout.strip():
                window_id = result.stdout.strip().split("\n")[0]
                geom_result = subprocess.run(
                    ["xdotool", "getwindowgeometry", window_id],
                    capture_output=True, text=True
                )
                parts = geom_result.stdout.strip().split()
                if len(parts) >= 4:
                    x, y = map(int, parts[1].split(","))
                    w, h = map(int, parts[3].split("x"))
                    self.resolution = (w, h)
                    return (x, y, w, h)
        except Exception:
            pass
        return None

    def set_capture_area(self, x: int, y: int, w: int, h: int):
        self.resolution = (w, h)

    def get_fps(self) -> float:
        if self.capture_method == "wayland_portal":
            return 5.0
        return config.capture.target_fps

    def get_method(self) -> str:
        return self.capture_method
