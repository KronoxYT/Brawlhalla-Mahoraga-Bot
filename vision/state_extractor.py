"""
state_extractor.py — Extrae el estado del juego desde un frame BGR.

Correcciones:
  - Imports faltantes (Dict, Optional)
  - _prepare_observation devuelve uint8 CHW consistente con BrawlhallaEnv
  - Manejo seguro cuando player_pos es None
"""

import numpy as np
import cv2
from typing import Dict, Optional, Tuple

from config import config
from vision.preprocessor import ImagePreprocessor
from vision.player_detector import PlayerDetector
from vision.hud_detector import HUDDetector


class StateExtractor:
    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.player_detector = PlayerDetector()
        self.hud_detector = HUDDetector()
        self.frame_stack_size = 3
        self.frame_buffer = []

    def extract_state(self, frame: np.ndarray) -> Dict:
        # --- preprocesado visual ---
        processed = self.preprocessor.preprocess(frame)  # float32 HWC (160,210,3)

        # --- detección de jugadores ---
        player1_pos, player2_pos = self.player_detector.detect_players(frame)

        # --- HUD ---
        hud_info = self.hud_detector.get_hud_info(frame)

        state: Dict = {
            "frame": processed,
            "player1_pos": player1_pos or (0, 0),
            "player2_pos": player2_pos or (0, 0),
            "player1_damage": hud_info["player1_damage"],
            "player2_damage": hud_info["player2_damage"],
            "player1_stocks": hud_info["player1_stocks"],
            "player2_stocks": hud_info["player2_stocks"],
            "player1_color": hud_info["player1_color"],
            "player2_color": hud_info["player2_color"],
        }

        if player1_pos is not None and player2_pos is not None:
            state["distance"] = self.player_detector.detect_distance(
                player1_pos, player2_pos
            )
            state["relative_pos"] = self.player_detector.detect_relative_position(
                player1_pos, player2_pos
            )
            state["player1_vertical"] = self.player_detector.detect_vertical_state(
                player1_pos, frame.shape[0]
            )
            state["player2_vertical"] = self.player_detector.detect_vertical_state(
                player2_pos, frame.shape[0]
            )
        else:
            state["distance"] = 0.0
            state["relative_pos"] = "unknown"
            state["player1_vertical"] = "unknown"
            state["player2_vertical"] = "unknown"

        # --- buffer de frames para stack ---
        self.frame_buffer.append(processed)
        if len(self.frame_buffer) > self.frame_stack_size:
            self.frame_buffer.pop(0)

        state["observation"] = self._prepare_observation(processed)
        state["hud"] = hud_info
        return state

    def _prepare_observation(self, frame: np.ndarray) -> np.ndarray:
        """
        Convierte frame float32 HWC (160,210,3) → uint8 CHW (3,160,210).
        Coincide exactamente con BrawlhallaEnv.observation_space.
        """
        obs = (frame * 255).astype(np.uint8)   # HWC float32 → HWC uint8
        obs = np.transpose(obs, (2, 0, 1))      # HWC → CHW  (3,160,210)
        return np.ascontiguousarray(obs)

    def get_observation(self, state: Dict) -> np.ndarray:
        return state["observation"]

    def get_feature_vector(self, state: Dict) -> np.ndarray:
        h, w = 160, 210
        features = [
            state["player1_pos"][0] / w,
            state["player1_pos"][1] / h,
            state["player2_pos"][0] / w,
            state["player2_pos"][1] / h,
            state["player1_damage"] / 300.0,
            state["player2_damage"] / 300.0,
            state["player1_stocks"] / 3.0,
            state["player2_stocks"] / 3.0,
            state.get("distance", 0.0) / 1000.0,
        ]
        return np.array(features, dtype=np.float32)

    def is_match_active(self, state: Dict) -> bool:
        if state["player1_stocks"] > 0 and state["player2_stocks"] > 0:
            return True
        if len(self.frame_buffer) >= 2:
            prev = self.frame_buffer[-2]
            curr = self.frame_buffer[-1]
            diff = np.mean(np.abs(curr - prev))
            if diff > 0.01:
                return True
        return False

    def get_winner(self, state: Dict) -> Optional[int]:
        p1 = state.get("player1_stocks", 0)
        p2 = state.get("player2_stocks", 0)
        if p1 <= 0 and p2 <= 0:
            return None
        if p1 <= 0:
            return 2
        if p2 <= 0:
            return 1
        return None

    def reset(self):
        self.frame_buffer.clear()
