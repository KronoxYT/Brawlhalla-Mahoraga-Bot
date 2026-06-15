import numpy as np
import random
from typing import Dict
from core.game_constants import Actions

class BasicBehavior:
    def __init__(self):
        self.last_action = Actions.NOTHING
        self.timer = 0
        self.strategy = "approach"

    def get_action(self, state: Dict, difficulty: Dict) -> Actions:
        self.timer += 1
        p1_pos = state.get("player1_pos", (0, 0))
        p2_pos = state.get("player2_pos", (0, 0))
        distance = state.get("distance", 0)
        p1_dmg = state.get("player1_damage", 0)
        p2_dmg = state.get("player2_damage", 0)
        p1_stocks = state.get("player1_stocks", 3)
        p2_stocks = state.get("player2_stocks", 3)

        reaction = difficulty.get("reaction_delay", 0.5)
        combo = difficulty.get("combo_probability", 0.1)
        dodge = difficulty.get("dodge_probability", 0.1)

        if p1_pos == (0, 0) or p2_pos == (0, 0):
            return self._idle_action()

        if p2_dmg > 150 and distance < 200:
            return self._finish_attack()

        if p1_dmg > 150:
            return self._defensive_action(distance, dodge)

        if distance < 100:
            return self._close_combat_action(combo)
        elif distance < 300:
            return self._mid_range_action(combo, dodge)
        else:
            return self._long_range_action()

    def _idle_action(self) -> Actions:
        if self.timer % 10 == 0:
            return random.choice([Actions.LEFT, Actions.RIGHT, Actions.JUMP, Actions.NOTHING])
        return Actions.NOTHING

    def _close_combat_action(self, combo_prob: float) -> Actions:
        r = random.random()
        if r < combo_prob:
            combo = random.choice([
                [Actions.LEFT_LIGHT, Actions.LEFT_LIGHT],
                [Actions.RIGHT_LIGHT, Actions.RIGHT_HEAVY],
                [Actions.UP_LIGHT, Actions.UP_HEAVY],
                [Actions.DOWN_LIGHT, Actions.DOWN_HEAVY],
            ])
            return combo[0]
        return random.choice([
            Actions.LEFT_LIGHT, Actions.RIGHT_LIGHT,
            Actions.LEFT_HEAVY, Actions.RIGHT_HEAVY,
            Actions.UP_LIGHT, Actions.DOWN_LIGHT,
        ])

    def _mid_range_action(self, combo_prob: float, dodge_prob: float) -> Actions:
        r = random.random()
        if r < dodge_prob:
            return random.choice([
                Actions.DODGE_LEFT, Actions.DODGE_RIGHT,
                Actions.DODGE_UP,
            ])
        return random.choice([
            Actions.LEFT, Actions.RIGHT, Actions.JUMP,
            Actions.LEFT_LIGHT, Actions.RIGHT_LIGHT,
            Actions.UP_LIGHT,
        ])

    def _long_range_action(self) -> Actions:
        return random.choice([
            Actions.RIGHT, Actions.LEFT, Actions.JUMP,
            Actions.RIGHT_LIGHT, Actions.LEFT_LIGHT,
        ])

    def _finish_attack(self) -> Actions:
        return random.choice([
            Actions.RIGHT_HEAVY, Actions.LEFT_HEAVY,
            Actions.UP_HEAVY, Actions.DOWN_HEAVY,
        ])

    def _defensive_action(self, distance: float, dodge_prob: float) -> Actions:
        r = random.random()
        if r < dodge_prob:
            return random.choice([Actions.DODGE, Actions.DODGE_UP, Actions.DODGE_LEFT, Actions.DODGE_RIGHT])
        if distance < 200:
            return random.choice([Actions.DODGE, Actions.JUMP, Actions.LEFT, Actions.RIGHT])
        return random.choice([Actions.JUMP, Actions.LEFT, Actions.RIGHT])

    def get_character_select_action(self) -> Actions:
        return random.choice([
            Actions.LEFT, Actions.RIGHT, Actions.UP, Actions.DOWN,
            Actions.LIGHT_ATTACK, Actions.HEAVY_ATTACK,
        ])

    def reset(self):
        self.last_action = Actions.NOTHING
        self.timer = 0
