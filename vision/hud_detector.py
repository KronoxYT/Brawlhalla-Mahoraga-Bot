import cv2
import numpy as np
from typing import Tuple, Optional, Dict
from config import config
from core.game_constants import DamageColors

class HUDDetector:
    def __init__(self):
        self.hud_region = config.vision.hud_region
        self.damage_region = config.vision.damage_region

    def detect_damage(self, frame: np.ndarray) -> Tuple[int, int]:
        damage1 = self._extract_damage_number(frame, player=1)
        damage2 = self._extract_damage_number(frame, player=2)
        return (damage1, damage2)

    def _extract_damage_number(self, frame: np.ndarray, player: int) -> int:
        x, y, w, h = self.damage_region
        offset = 0 if player == 1 else w // 2
        region = frame[y:y+h, x+offset:x+offset+w//2]
        if region.size == 0:
            return 0
        hsv = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
        avg_hue = np.mean(hsv[:, :, 0])
        avg_sat = np.mean(hsv[:, :, 1])
        avg_val = np.mean(hsv[:, :, 2])
        if avg_val > 200 and avg_sat < 50:
            return 0
        elif avg_val > 180 and avg_hue < 30:
            return 50
        elif avg_hue < 25:
            return 100
        elif avg_hue < 15:
            return 150
        elif avg_sat > 100:
            return 200
        return 0

    def detect_stocks(self, frame: np.ndarray) -> Tuple[int, int]:
        stocks1 = self._count_stock_icons(frame, player=1)
        stocks2 = self._count_stock_icons(frame, player=2)
        return (stocks1, stocks2)

    def _count_stock_icons(self, frame: np.ndarray, player: int) -> int:
        x, y, w, h = self.hud_region
        offset = 0 if player == 1 else w // 2
        region = frame[y:y+h, x+offset:x+offset+w//2]
        if region.size == 0:
            return 3
        gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        stock_icons = [c for c in contours if 200 < cv2.contourArea(c) < 2000]
        return min(len(stock_icons), 3)

    def detect_color_category(self, damage: int) -> str:
        for category, range_info in DamageColors.RANGES.items():
            if range_info["min"] <= damage < range_info["max"]:
                return category
        return "black"

    def detect_game_state(self, frame: np.ndarray) -> str:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        top_region = gray[0:h//4, :]
        _, thresh = cv2.threshold(top_region, 200, 255, cv2.THRESH_BINARY)
        white_pixels = np.sum(thresh > 0)
        total_pixels = thresh.size
        white_ratio = white_pixels / total_pixels
        if white_ratio > 0.3:
            return "match_start"
        return "fighting"

    def get_hud_info(self, frame: np.ndarray) -> Dict:
        damage = self.detect_damage(frame)
        stocks = self.detect_stocks(frame)
        return {
            "player1_damage": damage[0],
            "player2_damage": damage[1],
            "player1_stocks": stocks[0],
            "player2_stocks": stocks[1],
            "player1_color": self.detect_color_category(damage[0]),
            "player2_color": self.detect_color_category(damage[1]),
        }
