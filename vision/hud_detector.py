import cv2
import numpy as np
from typing import Tuple, Dict
from config import config
from core.game_constants import DamageColors

class HUDDetector:
    def __init__(self):
        h, w = config.game.resolution[1], config.game.resolution[0]
        p1_dmg_x = int(w * 0.02)
        p1_dmg_y = int(h * 0.88)
        p1_dmg_w = int(w * 0.06)
        p1_dmg_h = int(h * 0.035)
        p2_dmg_x = int(w * 0.92)
        p2_dmg_y = int(h * 0.88)
        p2_dmg_w = int(w * 0.06)
        p2_dmg_h = int(h * 0.035)
        self.p1_damage_region = (p1_dmg_x, p1_dmg_y, p1_dmg_w, p1_dmg_h)
        self.p2_damage_region = (p2_dmg_x, p2_dmg_y, p2_dmg_w, p2_dmg_h)
        stock_w = int(w * 0.04)
        stock_h = int(h * 0.02)
        self.p1_stock_region = (int(w * 0.01), int(h * 0.86), stock_w, stock_h)
        self.p2_stock_region = (int(w * 0.95), int(h * 0.86), stock_w, stock_h)

    def detect_damage(self, frame: np.ndarray) -> Tuple[int, int]:
        d1 = self._read_damage(frame, self.p1_damage_region)
        d2 = self._read_damage(frame, self.p2_damage_region)
        return (d1, d2)

    def _read_damage(self, frame: np.ndarray, region: Tuple[int, int, int, int]) -> int:
        x, y, w, h = region
        roi = frame[y:y+h, x:x+w]
        if roi.size == 0:
            return 0
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
        white = np.sum(thresh > 0)
        total = thresh.size
        ratio = white / total if total > 0 else 0
        if ratio < 0.05:
            return 0
        inv = 255 - thresh
        coords = cv2.findNonZero(inv)
        if coords is None:
            return 0
        x_vals = coords[:, 0, 0]
        text_width = int(x_vals.max()) - int(x_vals.min()) + 1
        return self._estimate_damage_from_width(text_width, w)

    def _estimate_damage_from_width(self, text_width: int, region_width: int) -> int:
        ratio = text_width / region_width if region_width > 0 else 0
        if ratio < 0.2:
            return 0
        elif ratio < 0.35:
            return 30
        elif ratio < 0.45:
            return 60
        elif ratio < 0.55:
            return 100
        elif ratio < 0.65:
            return 140
        elif ratio < 0.75:
            return 180
        elif ratio < 0.85:
            return 220
        else:
            return 250

    def detect_stocks(self, frame: np.ndarray) -> Tuple[int, int]:
        s1 = self._count_stock_icons(frame, self.p1_stock_region)
        s2 = self._count_stock_icons(frame, self.p2_stock_region)
        return (s1, s2)

    def _count_stock_icons(self, frame: np.ndarray, region: Tuple[int, int, int, int]) -> int:
        x, y, w, h = region
        roi = frame[y:y+h, x:x+w]
        if roi.size == 0:
            return 3
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        stock_icons = [c for c in contours if 50 < cv2.contourArea(c) < 2000]
        return min(len(stock_icons), 3)

    def detect_color_category(self, damage: int) -> str:
        for cat, rng in DamageColors.RANGES.items():
            if rng["min"] <= damage <= rng["max"]:
                return cat
        return "black"

    def detect_game_state(self, frame: np.ndarray) -> str:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        top = gray[0:h//4, :]
        _, thresh = cv2.threshold(top, 200, 255, cv2.THRESH_BINARY)
        white = np.sum(thresh > 0) / thresh.size
        return "match_start" if white > 0.3 else "fighting"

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
