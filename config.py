import os
from dataclasses import dataclass, field
from typing import Tuple

@dataclass
class CaptureConfig:
    target_fps: int = 30
    auto_resolution: bool = True
    fixed_resolution: Tuple[int, int] = (1280, 720)
    capture_region: Tuple[int, int, int, int] = (0, 0, 0, 0)

@dataclass
class GameConfig:
    resolution: Tuple[int, int] = (1280, 720)
    window_title: str = "Brawlhalla"
    key_bindings: dict = field(default_factory=lambda: {
        "left": "left",
        "right": "right",
        "up": "up",
        "down": "down",
        "jump": "space",
        "dodge": "shift",
        "light_attack": "z",
        "heavy_attack": "x",
        "throw": "c",
        "pickup": "down",
    })

@dataclass
class AIConfig:
    algorithm: str = "PPO"
    learning_rate: float = 3e-4
    n_steps: int = 2048
    batch_size: int = 64
    n_epochs: int = 10
    gamma: float = 0.99
    gae_lambda: float = 0.95
    clip_range: float = 0.2
    ent_coef: float = 0.01
    vf_coef: float = 0.5
    max_grad_norm: float = 0.5
    total_timesteps: int = 1_000_000
    save_freq: int = 10_000
    model_dir: str = "models"

@dataclass
class VisionConfig:
    player_color_ranges: dict = field(default_factory=lambda: {
        "player1": {"lower": [0, 30, 30], "upper": [20, 255, 255]},
        "player2": {"lower": [100, 30, 30], "upper": [140, 255, 255]},
    })
    hud_region: Tuple[int, int, int, int] = (0, 0, 400, 100)
    damage_region: Tuple[int, int, int, int] = (0, 80, 400, 120)
    min_contour_area: int = 200
    gaussian_kernel: int = 5
    motion_threshold: float = 0.005

@dataclass
class DifficultyConfig:
    levels: dict = field(default_factory=lambda: {
        1: {"name": "Fácil", "reaction_delay": 0.5, "combo_probability": 0.1, "dodge_probability": 0.1},
        2: {"name": "Medio", "reaction_delay": 0.3, "combo_probability": 0.3, "dodge_probability": 0.3},
        3: {"name": "Avanzado", "reaction_delay": 0.1, "combo_probability": 0.6, "dodge_probability": 0.6},
        4: {"name": "Mahoraga", "reaction_delay": 0.05, "combo_probability": 0.9, "dodge_probability": 0.9},
    })
    initial_level: int = 1
    win_threshold: float = 0.6
    lose_threshold: float = 0.3
    adaptation_window: int = 10

@dataclass
class GUIConfig:
    theme: str = "dark"
    window_size: Tuple[int, int] = (1200, 800)
    chart_update_interval: int = 1000
    stats_display_interval: int = 500

@dataclass
class Config:
    capture: CaptureConfig = field(default_factory=CaptureConfig)
    game: GameConfig = field(default_factory=GameConfig)
    ai: AIConfig = field(default_factory=AIConfig)
    vision: VisionConfig = field(default_factory=VisionConfig)
    difficulty: DifficultyConfig = field(default_factory=DifficultyConfig)
    gui: GUIConfig = field(default_factory=GUIConfig)
    base_dir: str = os.path.dirname(os.path.abspath(__file__))
    data_dir: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    models_dir: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
    logs_dir: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")

config = Config()

os.makedirs(config.data_dir, exist_ok=True)
os.makedirs(config.models_dir, exist_ok=True)
os.makedirs(config.logs_dir, exist_ok=True)
