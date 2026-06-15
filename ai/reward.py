import numpy as np
from typing import Dict
from core.game_constants import Actions

class RewardCalculator:
    def __init__(self):
        self.prev_state = None
        self.combo_counter = 0
        self.last_damage_dealt = 0
        self.last_damage_received = 0

    def calculate(self, state: Dict, action: Actions, done: bool) -> float:
        reward = 0.0
        if self.prev_state is not None:
            reward += self._damage_reward(state)
            reward += self._ko_reward(state, done)
            reward += self._position_reward(state)
            reward += self._time_penalty()
            reward += self._combo_reward(state)
            reward += self._attack_penalty(action)
            reward += self._survival_reward(state, done)
        self.prev_state = state.copy()
        return reward

    def _damage_reward(self, state: Dict) -> float:
        damage_dealt = state["player2_damage"] - self.prev_state["player2_damage"]
        damage_received = state["player1_damage"] - self.prev_state["player1_damage"]
        reward = 0.0
        if damage_dealt > 0:
            reward += damage_dealt * 0.1
            self.combo_counter += 1
        if damage_received > 0:
            reward -= damage_received * 0.15
            self.combo_counter = 0
        return reward

    def _ko_reward(self, state: Dict, done: bool) -> float:
        if state["player2_stocks"] < self.prev_state["player2_stocks"]:
            self.combo_counter = 0
            return 5.0
        if state["player1_stocks"] < self.prev_state["player1_stocks"]:
            self.combo_counter = 0
            return -5.0
        return 0.0

    def _position_reward(self, state: Dict) -> float:
        reward = 0.0
        distance = state.get("distance", 0)
        my_damage = state["player1_damage"]
        enemy_damage = state["player2_damage"]
        if enemy_damage > 150:
            if distance < 200:
                reward += 0.2
            elif distance > 400:
                reward -= 0.1
        elif my_damage > 150:
            if distance > 300:
                reward += 0.1
            elif distance < 150:
                reward -= 0.2
        else:
            if 100 < distance < 300:
                reward += 0.05
        return reward

    def _time_penalty(self) -> float:
        return -0.01

    def _combo_reward(self, state: Dict) -> float:
        if self.combo_counter > 2:
            return 0.3 * self.combo_counter
        return 0.0

    def _attack_penalty(self, action: Actions) -> float:
        if action in [Actions.LIGHT_ATTACK, Actions.HEAVY_ATTACK,
                      Actions.LEFT_LIGHT, Actions.RIGHT_LIGHT,
                      Actions.LEFT_HEAVY, Actions.RIGHT_HEAVY]:
            return -0.02
        return 0.0

    def _survival_reward(self, state: Dict, done: bool) -> float:
        if done and state["player1_stocks"] > 0:
            return 3.0
        elif done and state["player1_stocks"] <= 0:
            return -3.0
        return 0.0

    def reset(self):
        self.prev_state = None
        self.combo_counter = 0
        self.last_damage_dealt = 0
        self.last_damage_received = 0
