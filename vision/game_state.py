import cv2
import numpy as np
from typing import Dict

class GameStateDetector:
    def __init__(self):
        self.prev_frame = None
        self.stable_count = 0

    def detect(self, frame: np.ndarray, hud_info: Dict) -> str:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (320, 180))
        h, w = gray.shape
        top = gray[:h//3, :]
        mid = gray[h//3:2*h//3, :]
        bot = gray[2*h//3:, :]

        mid_mean = mid.mean()
        top_mean = top.mean()

        text_pixels = np.sum(top > 200)
        text_ratio = text_pixels / top.size

        if self.prev_frame is not None:
            diff = np.mean(np.abs(gray.astype(float) - self.prev_frame.astype(float)))
        else:
            diff = 0
        self.prev_frame = gray

        if text_ratio > 0.15:
            return "menu"
        if diff < 0.3:
            self.stable_count += 1
        else:
            self.stable_count = 0
        if self.stable_count > 30:
            return "menu"
        stocks = hud_info.get("player1_stocks", 0) + hud_info.get("player2_stocks", 0)
        if stocks > 0:
            return "fighting"
        if diff > 2.0:
            return "fighting"
        return "menu"
