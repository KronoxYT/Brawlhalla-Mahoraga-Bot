from enum import Enum, IntEnum
from typing import Dict, List

class Actions(IntEnum):
    NOTHING = 0
    LEFT = 1
    RIGHT = 2
    UP = 3
    DOWN = 4
    JUMP = 5
    DODGE = 6
    LIGHT_ATTACK = 7
    HEAVY_ATTACK = 8
    THROW = 9
    PICKUP = 10
    LEFT_LIGHT = 11
    RIGHT_LIGHT = 12
    LEFT_HEAVY = 13
    RIGHT_HEAVY = 14
    UP_LIGHT = 15
    DOWN_LIGHT = 16
    UP_HEAVY = 17
    DOWN_HEAVY = 18
    DODGE_LEFT = 19
    DODGE_RIGHT = 20
    DODGE_UP = 21
    DODGE_DOWN = 22
    FAST_FALL = 23
    GC_LIGHT = 24
    GC_HEAVY = 25

class Keys:
    LEFT = "left"
    RIGHT = "right"
    UP = "up"
    DOWN = "down"
    JUMP = "space"
    DODGE = "shift"
    LIGHT = "z"
    HEAVY = "x"
    THROW = "c"
    PICKUP = "down"

    ACTION_MAP: Dict[Actions, List[str]] = {
        Actions.NOTHING: [],
        Actions.LEFT: ["left"],
        Actions.RIGHT: ["right"],
        Actions.UP: ["up"],
        Actions.DOWN: ["down"],
        Actions.JUMP: ["space"],
        Actions.DODGE: ["shift"],
        Actions.LIGHT_ATTACK: ["z"],
        Actions.HEAVY_ATTACK: ["x"],
        Actions.THROW: ["c"],
        Actions.PICKUP: ["down"],
        Actions.LEFT_LIGHT: ["left", "z"],
        Actions.RIGHT_LIGHT: ["right", "z"],
        Actions.LEFT_HEAVY: ["left", "x"],
        Actions.RIGHT_HEAVY: ["right", "x"],
        Actions.UP_LIGHT: ["up", "z"],
        Actions.DOWN_LIGHT: ["down", "z"],
        Actions.UP_HEAVY: ["up", "x"],
        Actions.DOWN_HEAVY: ["down", "x"],
        Actions.DODGE_LEFT: ["shift", "left"],
        Actions.DODGE_RIGHT: ["shift", "right"],
        Actions.DODGE_UP: ["shift", "up"],
        Actions.DODGE_DOWN: ["shift", "down"],
        Actions.FAST_FALL: ["down"],
        Actions.GC_LIGHT: ["shift", "z"],
        Actions.GC_HEAVY: ["shift", "x"],
    }

class DamageColors:
    WHITE = (255, 255, 255)
    YELLOW = (255, 255, 0)
    ORANGE = (255, 165, 0)
    RED = (255, 0, 0)
    BLACK = (0, 0, 0)

    RANGES = {
        "white": {"min": 0, "max": 50},
        "yellow": {"min": 50, "max": 100},
        "orange": {"min": 100, "max": 150},
        "red": {"min": 150, "max": 300},
        "black": {"min": 300, "max": 700},
    }

class GameStates(Enum):
    MENU = "menu"
    CHARACTER_SELECT = "character_select"
    MATCH_START = "match_start"
    FIGHTING = "fighting"
    KO = "ko"
    MATCH_END = "match_end"
    PAUSED = "paused"

class Weapons:
    UNARMED = "unarmed"
    SWORD = "sword"
    HAMMER = "hammer"
    BLASTERS = "blasters"
    SPEAR = "spear"
    KATARS = "katars"
    LANCE = "lance"
    AXE = "axe"
    BOW = "bow"
    GAUNTLETS = "gauntlets"
    SCYTHE = "scythe"
    CANNON = "cannon"
    ORB = "orb"
    BATTLEBOOTS = "battleboots"
    GREATSWORD = "greatsword"
    CHAKRAM = "chakram"

WEAPON_LIST = [
    Weapons.UNARMED, Weapons.SWORD, Weapons.HAMMER, Weapons.BLASTERS,
    Weapons.SPEAR, Weapons.KATARS, Weapons.LANCE, Weapons.AXE,
    Weapons.BOW, Weapons.GAUNTLETS, Weapons.SCYTHE, Weapons.CANNON,
    Weapons.ORB, Weapons.BATTLEBOOTS, Weapons.GREATSWORD, Weapons.CHAKRAM,
]

STAGE_LAYOUTS = {
    "basic": {"platforms": [(640, 400)], "size": (1280, 720)},
    "advanced": {"platforms": [(320, 400), (640, 300), (960, 400)], "size": (1280, 720)},
}
