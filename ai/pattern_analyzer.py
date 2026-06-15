"""
pattern_analyzer.py — Analiza patrones de comportamiento del jugador humano.

Correcciones:
  - Importación faltante de Optional
  - Type hint corregido en record_frame
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, deque
from core.game_constants import Actions


class PatternAnalyzer:
    def __init__(self, window_size: int = 50):
        self.window_size = window_size
        self.action_history: deque = deque(maxlen=window_size)
        self.damage_history: deque = deque(maxlen=window_size)
        self.position_history: deque = deque(maxlen=window_size)
        self.patterns: Dict[str, int] = defaultdict(int)
        self.habits: Dict = {}
        self.last_player_action: Optional[Actions] = None
        self.consecutive_actions: Dict[Actions, int] = defaultdict(int)

    def record_frame(self, state: Dict, player_action: Optional[Actions] = None):
        self.action_history.append({
            "player_damage": state.get("player1_damage", 0),
            "enemy_damage": state.get("player2_damage", 0),
            "distance": state.get("distance", 0),
            "relative_pos": state.get("relative_pos", "unknown"),
            "player_action": player_action,
        })
        self.position_history.append({
            "player_pos": state.get("player1_pos", (0, 0)),
            "enemy_pos": state.get("player2_pos", (0, 0)),
        })
        if player_action is not None:
            self._analyze_action_pattern(player_action)
            self._analyze_position_pattern(state)
            self._analyze_timing_pattern()

    def _analyze_action_pattern(self, action: Actions):
        if self.last_player_action is not None:
            pattern_key = f"{self.last_player_action.name}_{action.name}"
            self.patterns[pattern_key] += 1
        self.last_player_action = action
        self.consecutive_actions[action] += 1
        for other_action in Actions:
            if other_action != action:
                self.consecutive_actions[other_action] = 0

    def _analyze_position_pattern(self, state: Dict):
        relative = state.get("relative_pos", "unknown")
        if relative == "left_of_opponent":
            self.patterns["approach_from_left"] += 1
        elif relative == "right_of_opponent":
            self.patterns["approach_from_right"] += 1

    def _analyze_timing_pattern(self):
        if len(self.action_history) < 2:
            return
        recent = list(self.action_history)[-5:]
        damage_diffs = [
            recent[i]["player_damage"] - recent[i - 1]["player_damage"]
            for i in range(1, len(recent))
        ]
        if any(d > 0 for d in damage_diffs):
            self.patterns["aggressive_after_hit"] += 1
        if any(d < 0 for d in damage_diffs):
            self.patterns["retreat_after_hit"] += 1

    def get_player_habits(self) -> Dict:
        habits: Dict = {}
        total_actions = sum(self.consecutive_actions.values())
        if total_actions > 0:
            for action, count in self.consecutive_actions.items():
                habits[f"action_{action.name}"] = count / total_actions

        total_patterns = sum(self.patterns.values())
        if total_patterns > 0:
            for pattern, count in self.patterns.items():
                habits[f"pattern_{pattern}"] = count / total_patterns

        if len(self.position_history) >= 10:
            recent_pos = list(self.position_history)[-10:]
            distances = []
            for p in recent_pos:
                pp = p["player_pos"]
                ep = p["enemy_pos"]
                if pp != (0, 0) and ep != (0, 0):
                    d = np.sqrt((pp[0] - ep[0]) ** 2 + (pp[1] - ep[1]) ** 2)
                    distances.append(d)
            if distances:
                avg_distance = float(np.mean(distances))
                habits["avg_engage_distance"] = avg_distance
                habits["prefers_close_range"] = avg_distance < 200
                habits["prefers_mid_range"] = 200 <= avg_distance < 400
                habits["prefers_far_range"] = avg_distance >= 400
        return habits

    def get_counter_strategy(self, habits: Dict) -> Dict:
        strategy: Dict = {}
        if habits.get("prefers_close_range", False):
            strategy["keep_distance"] = True
            strategy["use_projectiles"] = True
        if habits.get("prefers_far_range", False):
            strategy["aggressive_approach"] = True
            strategy["use_gaps"] = True
        for action_name, freq in habits.items():
            if action_name.startswith("action_") and freq > 0.3:
                action_type = action_name.replace("action_", "")
                strategy[f"counter_{action_type}"] = True
        if habits.get("pattern_aggressive_after_hit", 0) > 0.5:
            strategy["expect_counter_attack"] = True
        if habits.get("pattern_retreat_after_hit", 0) > 0.5:
            strategy["chase_after_hit"] = True
        return strategy

    def get_most_common_patterns(self, top_n: int = 5) -> List[Tuple[str, int]]:
        sorted_patterns = sorted(
            self.patterns.items(), key=lambda x: x[1], reverse=True
        )
        return sorted_patterns[:top_n]

    def reset(self):
        self.action_history.clear()
        self.damage_history.clear()
        self.position_history.clear()
        self.patterns.clear()
        self.habits.clear()
        self.last_player_action = None
        self.consecutive_actions.clear()

    def save_state(self) -> Dict:
        return {
            "patterns": dict(self.patterns),
            "habits": self.habits,
            "consecutive_actions": {
                k.name: v for k, v in self.consecutive_actions.items()
            },
        }

    def load_state(self, state: Dict):
        self.patterns = defaultdict(int, state.get("patterns", {}))
        self.habits = state.get("habits", {})
        raw_ca = state.get("consecutive_actions", {})
        self.consecutive_actions = defaultdict(int)
        for k, v in raw_ca.items():
            try:
                self.consecutive_actions[Actions[k]] = v
            except KeyError:
                pass
