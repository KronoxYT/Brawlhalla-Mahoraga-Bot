import time
import random
from typing import List, Optional
from pynput.keyboard import Key, KeyCode, Controller, Listener
from config import config
from core.game_constants import Actions, Keys

class InputController:
    def __init__(self):
        self.keyboard = Controller()
        self.active_keys = set()
        self.enabled = True
        self._key_map = {
            "left": Key.left,
            "right": Key.right,
            "up": Key.up,
            "down": Key.down,
            "space": Key.space,
            "shift": Key.shift,
            "z": KeyCode.from_char("z"),
            "x": KeyCode.from_char("x"),
            "c": KeyCode.from_char("c"),
        }

    def press_key(self, key_name: str):
        if not self.enabled:
            return
        key = self._key_map.get(key_name)
        if key and key_name not in self.active_keys:
            self.keyboard.press(key)
            self.active_keys.add(key_name)

    def release_key(self, key_name: str):
        key = self._key_map.get(key_name)
        if key and key_name in self.active_keys:
            self.keyboard.release(key)
            self.active_keys.discard(key_name)

    def release_all(self):
        for key_name in list(self.active_keys):
            self.release_key(key_name)

    def execute_action(self, action: Actions, duration: float = 0.05):
        keys = Keys.ACTION_MAP.get(action, [])
        for key in keys:
            self.press_key(key)
        time.sleep(duration)
        for key in keys:
            self.release_key(key)

    def execute_action_sequence(self, actions: List[Actions], delay: float = 0.05):
        for action in actions:
            self.execute_action(action, duration=delay)

    def hold_action(self, action: Actions):
        keys = Keys.ACTION_MAP.get(action, [])
        for key in keys:
            self.press_key(key)

    def release_action(self, action: Actions):
        keys = Keys.ACTION_MAP.get(action, [])
        for key in keys:
            self.release_key(key)

    def random_delay(self, base_delay: float = 0.05, variance: float = 0.02):
        delay = base_delay + random.uniform(-variance, variance)
        time.sleep(max(0, delay))

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False
        self.release_all()

    def is_key_pressed(self, key_name: str) -> bool:
        return key_name in self.active_keys

    def __del__(self):
        self.release_all()
