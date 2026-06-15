import json
import os
import time
import numpy as np
from typing import Dict, List, Optional
from config import config

class SessionRecorder:
    def __init__(self):
        self.sessions_dir = os.path.join(config.data_dir, "sessions")
        os.makedirs(self.sessions_dir, exist_ok=True)
        self.current_session = None
        self.is_recording = False
        self.frame_data = []
        self.session_metadata = {}

    def start_session(self, mode: str = "match"):
        self.current_session = {
            "id": int(time.time()),
            "start_time": time.time(),
            "mode": mode,
            "frames": [],
            "actions": [],
            "rewards": [],
            "states": [],
            "results": [],
        }
        self.is_recording = True
        self.frame_data = []

    def record_frame(self, state: Dict, action: int, reward: float):
        if not self.is_recording:
            return
        frame_record = {
            "timestamp": time.time(),
            "player_damage": state.get("player1_damage", 0),
            "enemy_damage": state.get("player2_damage", 0),
            "player_stocks": state.get("player1_stocks", 3),
            "enemy_stocks": state.get("player2_stocks", 3),
            "distance": state.get("distance", 0),
            "relative_pos": state.get("relative_pos", "unknown"),
        }
        self.current_session["frames"].append(frame_record)
        self.current_session["actions"].append(action)
        self.current_session["rewards"].append(reward)

    def record_match_result(self, won: bool, final_state: Dict):
        if self.current_session is None:
            return
        result = {
            "won": won,
            "final_player_damage": final_state.get("player1_damage", 0),
            "final_enemy_damage": final_state.get("player2_damage", 0),
            "final_player_stocks": final_state.get("player1_stocks", 0),
            "final_enemy_stocks": final_state.get("player2_stocks", 0),
            "timestamp": time.time(),
        }
        self.current_session["results"].append(result)

    def end_session(self) -> Optional[str]:
        if self.current_session is None:
            return None
        self.current_session["end_time"] = time.time()
        self.current_session["duration"] = (
            self.current_session["end_time"] - self.current_session["start_time"]
        )
        self.current_session["total_frames"] = len(self.current_session["frames"])
        self.current_session["total_reward"] = sum(self.current_session["rewards"])
        self.current_session["wins"] = sum(
            1 for r in self.current_session["results"] if r["won"]
        )
        self.current_session["total_matches"] = len(self.current_session["results"])
        filepath = self._save_session()
        self.is_recording = False
        self.current_session = None
        return filepath

    def _save_session(self) -> str:
        filename = f"session_{self.current_session['id']}.json"
        filepath = os.path.join(self.sessions_dir, filename)
        serializable = {
            k: v for k, v in self.current_session.items()
            if k != "frames" or len(v) < 10000
        }
        with open(filepath, "w") as f:
            json.dump(serializable, f, indent=2)
        return filepath

    def get_session_stats(self) -> Dict:
        if self.current_session is None:
            return {}
        return {
            "session_id": self.current_session["id"],
            "duration": time.time() - self.current_session["start_time"],
            "total_frames": len(self.current_session["frames"]),
            "total_reward": sum(self.current_session["rewards"]),
            "is_recording": self.is_recording,
        }

    def list_sessions(self) -> List[str]:
        return [
            f for f in os.listdir(self.sessions_dir)
            if f.startswith("session_") and f.endswith(".json")
        ]

    def load_session(self, filename: str) -> Optional[Dict]:
        filepath = os.path.join(self.sessions_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                return json.load(f)
        return None
