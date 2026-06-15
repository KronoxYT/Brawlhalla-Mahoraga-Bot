from typing import Dict, List
from config import config

class DifficultyManager:
    def __init__(self):
        self.levels = config.difficulty.levels
        self.current_level = config.difficulty.initial_level
        self.win_threshold = config.difficulty.win_threshold
        self.lose_threshold = config.difficulty.lose_threshold
        self.adaptation_window = config.difficulty.adaptation_window
        self.match_results = []
        self.wins = 0
        self.losses = 0

    def record_match(self, won: bool):
        self.match_results.append(won)
        if len(self.match_results) > self.adaptation_window:
            removed = self.match_results.pop(0)
            if removed:
                self.wins -= 1
            else:
                self.losses -= 1
        if won:
            self.wins += 1
        else:
            self.losses += 1
        self._adapt_difficulty()

    def _adapt_difficulty(self):
        total = self.wins + self.losses
        if total < 3:
            return
        win_rate = self.wins / total
        if win_rate > self.win_threshold and self.current_level < 4:
            self.current_level += 1
            self._reset_counters()
        elif win_rate < self.lose_threshold and self.current_level > 1:
            self.current_level -= 1
            self._reset_counters()

    def _reset_counters(self):
        self.match_results.clear()
        self.wins = 0
        self.losses = 0

    def get_current_config(self) -> Dict:
        return self.levels[self.current_level]

    def get_reaction_delay(self) -> float:
        return self.levels[self.current_level]["reaction_delay"]

    def get_combo_probability(self) -> float:
        return self.levels[self.current_level]["combo_probability"]

    def get_dodge_probability(self) -> float:
        return self.levels[self.current_level]["dodge_probability"]

    def get_level_name(self) -> str:
        return self.levels[self.current_level]["name"]

    def get_level(self) -> int:
        return self.current_level

    def set_level(self, level: int):
        if 1 <= level <= 4:
            self.current_level = level
            self._reset_counters()

    def get_stats(self) -> Dict:
        total = self.wins + self.losses
        return {
            "current_level": self.current_level,
            "level_name": self.get_level_name(),
            "wins": self.wins,
            "losses": self.losses,
            "win_rate": self.wins / total if total > 0 else 0.5,
            "total_matches": total,
        }

    def force_difficulty(self, level: int):
        self.current_level = level
        self._reset_counters()
