import cv2
import numpy as np
from typing import Tuple, Optional, List
from config import config

class PlayerDetector:
    def __init__(self):
        self.player1_lower = np.array(config.vision.player_color_ranges["player1"]["lower"])
        self.player1_upper = np.array(config.vision.player_color_ranges["player1"]["upper"])
        self.player2_lower = np.array(config.vision.player_color_ranges["player2"]["lower"])
        self.player2_upper = np.array(config.vision.player_color_ranges["player2"]["upper"])
        self.min_contour_area = config.vision.min_contour_area
        self.motion_threshold = config.vision.motion_threshold
        self.prev_gray = None
        self.last_positions = (None, None)

    def detect_players(self, frame: np.ndarray) -> Tuple[Optional[Tuple[int, int]], Optional[Tuple[int, int]]]:
        player1_pos = self._detect_by_color(frame, self.player1_lower, self.player1_upper)
        player2_pos = self._detect_by_color(frame, self.player2_lower, self.player2_upper)
        missing_both = player1_pos is None and player2_pos is None
        missing_one = player1_pos is None or player2_pos is None
        if missing_both or missing_one:
            motion_pos = self._detect_by_motion(frame)
            if motion_pos:
                mid_x = frame.shape[1] // 2
                left_motion = [p for p in motion_pos if p[0] < mid_x]
                right_motion = [p for p in motion_pos if p[0] >= mid_x]
                if player1_pos is None and left_motion:
                    player1_pos = left_motion[0]
                if player2_pos is None and right_motion:
                    player2_pos = right_motion[0]
                if player1_pos is None and player2_pos is None and motion_pos:
                    player1_pos = motion_pos[0]
                    player2_pos = motion_pos[1] if len(motion_pos) > 1 else motion_pos[0]
        if player1_pos is None and player2_pos is not None:
            player1_pos = self._estimate_other_position(player2_pos, frame.shape)
        elif player2_pos is None and player1_pos is not None:
            player2_pos = self._estimate_other_position(player1_pos, frame.shape)
        self.last_positions = (player1_pos, player2_pos)
        return player1_pos, player2_pos

    def _detect_by_color(self, frame: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> Optional[Tuple[int, int]]:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, lower, upper)
        mask = cv2.erode(mask, None, iterations=1)
        mask = cv2.dilate(mask, None, iterations=1)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None
        largest_contour = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest_contour) < self.min_contour_area:
            return None
        M = cv2.moments(largest_contour)
        if M["m00"] == 0:
            return None
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
        return (cx, cy)

    def _detect_by_motion(self, frame: np.ndarray) -> List[Tuple[int, int]]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        if self.prev_gray is None:
            self.prev_gray = gray
            return []
        diff = cv2.absdiff(self.prev_gray, gray)
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        thresh = cv2.erode(thresh, None, iterations=1)
        thresh = cv2.dilate(thresh, None, iterations=2)
        motion_ratio = np.sum(thresh > 0) / thresh.size
        self.prev_gray = gray
        if motion_ratio < self.motion_threshold:
            return []
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        positions = []
        for c in contours:
            area = cv2.contourArea(c)
            if area < self.min_contour_area:
                continue
            M = cv2.moments(c)
            if M["m00"] == 0:
                continue
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
            positions.append((cx, cy))
            if len(positions) >= 2:
                break
        return positions

    def _estimate_other_position(self, known_pos: Tuple[int, int], frame_shape: Tuple) -> Tuple[int, int]:
        h, w = frame_shape[:2]
        mid_x = w // 2
        if known_pos[0] < mid_x:
            estimate_x = w - known_pos[0] - 100
        else:
            estimate_x = known_pos[0] - 200
        estimate_y = known_pos[1]
        return (int(estimate_x), int(estimate_y))

    def detect_character_state(self, frame: np.ndarray, player_pos: Tuple[int, int]) -> str:
        x, y = player_pos
        h, w = frame.shape[:2]
        region_size = 40
        x1 = max(0, x - region_size)
        y1 = max(0, y - region_size)
        x2 = min(w, x + region_size)
        y2 = min(h, y + region_size)
        region = frame[y1:y2, x1:x2]
        if region.size == 0:
            return "unknown"
        hsv_region = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
        brightness = np.mean(hsv_region[:, :, 2])
        if brightness > 200:
            return "attacking"
        elif brightness < 50:
            return "dodging"
        return "idle"

    def detect_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def detect_relative_position(self, player1: Tuple[int, int], player2: Tuple[int, int]) -> str:
        if player1[0] < player2[0]:
            return "left_of_opponent"
        elif player1[0] > player2[0]:
            return "right_of_opponent"
        return "aligned"

    def detect_vertical_state(self, pos: Tuple[int, int], frame_height: int) -> str:
        y_ratio = pos[1] / frame_height
        if y_ratio < 0.3:
            return "airborne_high"
        elif y_ratio < 0.6:
            return "airborne_mid"
        elif y_ratio < 0.8:
            return "grounded"
        else:
            return "low"
