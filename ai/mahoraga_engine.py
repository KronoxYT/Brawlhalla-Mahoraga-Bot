import numpy as np
from typing import Dict, Optional
from ai.rl_agent import RLAgent
from ai.pattern_analyzer import PatternAnalyzer
from ai.difficulty import DifficultyManager
from ai.reward import RewardCalculator
from ai.basic_behavior import BasicBehavior
from core.game_constants import Actions

class MahoragaEngine:
    def __init__(self):
        self.rl_agent = RLAgent()
        self.pattern_analyzer = PatternAnalyzer()
        self.difficulty_manager = DifficultyManager()
        self.reward_calculator = RewardCalculator()
        self.basic_behavior = BasicBehavior()
        self.counter_strategies = {}
        self.adaptation_level = 0
        self.match_count = 0
        self.is_training = False
        self.exploration_rate = 0.3

    def initialize(self, model_path: Optional[str] = None):
        if model_path:
            self.rl_agent.load(model_path)

    def calculate_reward(self, state: Dict, action: Actions) -> float:
        return self.reward_calculator.calculate(state, action, False)

    def reset_reward(self):
        self.reward_calculator.reset()

    def get_action(self, state: Dict) -> Actions:
        game_state = state.get("game_state", "menu")
        difficulty = self.difficulty_manager.get_current_config()
        level = self.difficulty_manager.get_level()
        if game_state != "fighting":
            return self.basic_behavior.get_character_select_action()
        if self.is_training:
            return self._get_training_action(state)
        return self._get_match_action(state, level, difficulty)

    def _get_training_action(self, state: Dict) -> Actions:
        observation = state.get("observation")
        if observation is None:
            return self.basic_behavior.get_action(state, {"reaction_delay": 0.1, "combo_probability": 0.3, "dodge_probability": 0.3})
        if np.random.random() < self.exploration_rate:
            return Actions(np.random.randint(0, 26))
        try:
            action_idx = self.rl_agent.predict(observation, deterministic=False)
            return Actions(action_idx)
        except Exception:
            return self.basic_behavior.get_action(state, {"reaction_delay": 0.1, "combo_probability": 0.3, "dodge_probability": 0.3})

    def _get_match_action(self, state: Dict, level: int, difficulty: Dict) -> Actions:
        observation = state.get("observation")
        if level <= 2:
            return self.basic_behavior.get_action(state, difficulty)
        basic_action = self.basic_behavior.get_action(state, difficulty)
        if observation is None:
            return basic_action
        try:
            action_idx = self.rl_agent.predict(observation, deterministic=True)
            rl_action = Actions(action_idx)
        except Exception:
            return basic_action
        if level == 3:
            chosen = rl_action if np.random.random() < 0.5 else basic_action
        else:
            chosen = self._apply_counter_strategy(rl_action, state)
        return chosen

    def _apply_counter_strategy(self, base_action: Actions, state: Dict) -> Actions:
        if not self.counter_strategies:
            return base_action
        habits = self.pattern_analyzer.get_player_habits()
        if habits.get("prefers_close_range", False) and state.get("distance", 0) < 150:
            return Actions.JUMP if np.random.random() < 0.3 else base_action
        if habits.get("prefers_far_range", False) and state.get("distance", 0) > 400:
            return Actions.RIGHT_LIGHT if np.random.random() < 0.3 else base_action
        if self.counter_strategies.get("expect_counter_attack", False) and np.random.random() < 0.4:
            return Actions.DODGE
        return base_action

    def process_match_result(self, won: bool, final_state: Dict):
        self.match_count += 1
        self.difficulty_manager.record_match(won)
        self.counter_strategies = self.pattern_analyzer.get_counter_strategy(
            self.pattern_analyzer.get_player_habits()
        )
        self._adjust_exploration()
        self.pattern_analyzer.reset()

    def _adjust_exploration(self):
        if self.match_count < 10:
            self.exploration_rate = 0.3
        elif self.match_count < 50:
            self.exploration_rate = 0.15
        else:
            self.exploration_rate = 0.05

    def start_training_mode(self):
        self.is_training = True
        self.exploration_rate = 0.5

    def stop_training_mode(self):
        self.is_training = False
        self._adjust_exploration()

    def get_stats(self) -> Dict:
        return {
            "match_count": self.match_count,
            "difficulty": self.difficulty_manager.get_stats(),
            "adaptation_level": self.adaptation_level,
            "exploration_rate": self.exploration_rate,
            "is_training": self.is_training,
            "counter_strategies": len(self.counter_strategies),
            "patterns_detected": len(self.pattern_analyzer.patterns),
        }

    def save(self, path: str):
        self.rl_agent.save(path)
        import json
        s = {
            "match_count": self.match_count,
            "adaptation_level": self.adaptation_level,
            "counter_strategies": self.counter_strategies,
            "difficulty_level": self.difficulty_manager.get_level(),
            "pattern_state": self.pattern_analyzer.save_state(),
        }
        with open(f"{path}_mahoraga_state.json", "w") as f:
            json.dump(s, f)

    def load(self, path: str):
        self.rl_agent.load(path)
        import json
        try:
            with open(f"{path}_mahoraga_state.json", "r") as f:
                s = json.load(f)
            self.match_count = s.get("match_count", 0)
            self.adaptation_level = s.get("adaptation_level", 0)
            self.counter_strategies = s.get("counter_strategies", {})
            self.difficulty_manager.set_level(s.get("difficulty_level", 1))
            self.pattern_analyzer.load_state(s.get("pattern_state", {}))
        except FileNotFoundError:
            pass
