import json
import os
import time
from typing import Dict, List, Optional
from collections import defaultdict
from config import config

class PatternDB:
    def __init__(self):
        self.db_dir = os.path.join(config.data_dir, "patterns")
        os.makedirs(self.db_dir, exist_ok=True)
        self.patterns_file = os.path.join(self.db_dir, "player_patterns.json")
        self.patterns = self._load_patterns()

    def _load_patterns(self) -> Dict:
        if os.path.exists(self.patterns_file):
            with open(self.patterns_file, "r") as f:
                return json.load(f)
        return {
            "habit_frequency": {},
            "counter_strategies": {},
            "match_history": [],
            "adaptation_log": [],
        }

    def save_patterns(self):
        with open(self.patterns_file, "w") as f:
            json.dump(self.patterns, f, indent=2)

    def record_pattern(self, pattern_name: str, frequency: float, context: Dict):
        if pattern_name not in self.patterns["habit_frequency"]:
            self.patterns["habit_frequency"][pattern_name] = {
                "count": 0,
                "avg_frequency": 0.0,
                "first_seen": time.time(),
                "last_seen": time.time(),
                "contexts": [],
            }
        entry = self.patterns["habit_frequency"][pattern_name]
        entry["count"] += 1
        entry["avg_frequency"] = (
            entry["avg_frequency"] * (entry["count"] - 1) + frequency
        ) / entry["count"]
        entry["last_seen"] = time.time()
        if len(entry["contexts"]) < 10:
            entry["contexts"].append(context)

    def record_counter_strategy(self, pattern: str, counter: str, effectiveness: float):
        key = f"{pattern}_vs_{counter}"
        if key not in self.patterns["counter_strategies"]:
            self.patterns["counter_strategies"][key] = {
                "uses": 0,
                "successes": 0,
                "avg_effectiveness": 0.0,
            }
        entry = self.patterns["counter_strategies"][key]
        entry["uses"] += 1
        if effectiveness > 0.5:
            entry["successes"] += 1
        entry["avg_effectiveness"] = (
            entry["avg_effectiveness"] * (entry["uses"] - 1) + effectiveness
        ) / entry["uses"]

    def record_match(self, result: Dict):
        self.patterns["match_history"].append({
            "timestamp": time.time(),
            "won": result.get("won", False),
            "difficulty": result.get("difficulty", 1),
            "patterns_used": result.get("patterns_used", []),
        })
        if len(self.patterns["match_history"]) > 1000:
            self.patterns["match_history"] = self.patterns["match_history"][-500:]

    def record_adaptation(self, from_level: int, to_level: int, reason: str):
        self.patterns["adaptation_log"].append({
            "timestamp": time.time(),
            "from_level": from_level,
            "to_level": to_level,
            "reason": reason,
        })

    def get_frequent_patterns(self, min_count: int = 3) -> List[Dict]:
        frequent = []
        for name, data in self.patterns["habit_frequency"].items():
            if data["count"] >= min_count:
                frequent.append({
                    "name": name,
                    "count": data["count"],
                    "avg_frequency": data["avg_frequency"],
                })
        return sorted(frequent, key=lambda x: x["count"], reverse=True)

    def get_best_counter(self, pattern: str) -> Optional[str]:
        best_counter = None
        best_effectiveness = 0.0
        for key, data in self.patterns["counter_strategies"].items():
            if key.startswith(f"{pattern}_vs_"):
                counter = key.replace(f"{pattern}_vs_", "")
                if data["avg_effectiveness"] > best_effectiveness and data["uses"] >= 3:
                    best_effectiveness = data["avg_effectiveness"]
                    best_counter = counter
        return best_counter

    def get_win_rate(self, last_n: int = 50) -> float:
        history = self.patterns["match_history"][-last_n:]
        if not history:
            return 0.5
        wins = sum(1 for m in history if m["won"])
        return wins / len(history)

    def get_adaptation_history(self) -> List[Dict]:
        return self.patterns["adaptation_log"]

    def clear_old_data(self, days: int = 30):
        cutoff = time.time() - (days * 86400)
        self.patterns["match_history"] = [
            m for m in self.patterns["match_history"]
            if m["timestamp"] > cutoff
        ]
        self.patterns["adaptation_log"] = [
            a for a in self.patterns["adaptation_log"]
            if a["timestamp"] > cutoff
        ]
