import os
import numpy as np
from typing import Optional, Tuple
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
import gymnasium as gym
from gymnasium import spaces
import torch
import torch.nn as nn
from config import config

class BrawlhallaFeaturesExtractor(BaseFeaturesExtractor):
    def __init__(self, observation_space: spaces.Box, features_dim: int = 256):
        super().__init__(observation_space, features_dim)
        self.cnn = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=8, stride=4),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2),
            nn.ReLU(),
            nn.Conv2d(64, 64, kernel_size=3, stride=1),
            nn.ReLU(),
            nn.Flatten(),
        )
        with torch.no_grad():
            n_flatten = self.cnn(
                torch.as_tensor(observation_space.sample()[np.newaxis]).float()
            ).shape[1]
        self.linear = nn.Sequential(
            nn.Linear(n_flatten, features_dim),
            nn.ReLU(),
        )

    def forward(self, observations: torch.Tensor) -> torch.Tensor:
        return self.linear(self.cnn(observations))

class BrawlhallaEnv(gym.Env):
    def __init__(self, n_actions=26):
        super().__init__()
        self.n_actions = n_actions
        self.observation_space = spaces.Box(
            low=0, high=255, shape=(3, 160, 210), dtype=np.uint8
        )
        self.action_space = spaces.Discrete(n_actions)

    def reset(self, seed=None, options=None):
        obs = np.zeros((3, 160, 210), dtype=np.uint8)
        return obs, {}

    def step(self, action):
        obs = np.zeros((3, 160, 210), dtype=np.uint8)
        reward = 0.0
        terminated = False
        truncated = False
        info = {}
        return obs, reward, terminated, truncated, info

class TrainingCallback(BaseCallback):
    def __init__(self, save_freq: int = 10000, save_path: str = "models"):
        super().__init__()
        self.save_freq = save_freq
        self.save_path = save_path

    def _on_step(self) -> bool:
        if self.n_calls % self.save_freq == 0:
            model_path = os.path.join(self.save_path, f"model_step_{self.n_calls}")
            self.model.save(model_path)
        return True

class RLAgent:
    def __init__(self, n_actions: int = 26, state_shape: Tuple = (3, 160, 210)):
        self.n_actions = n_actions
        self.state_shape = state_shape
        self.model = None
        self.env = BrawlhallaEnv(n_actions)
        self._build_model()

    def _build_model(self):
        policy_kwargs = dict(
            features_extractor_class=BrawlhallaFeaturesExtractor,
            features_extractor_kwargs=dict(features_dim=256),
        )
        self.model = PPO(
            "CnnPolicy",
            self.env,
            learning_rate=config.ai.learning_rate,
            n_steps=config.ai.n_steps,
            batch_size=config.ai.batch_size,
            n_epochs=config.ai.n_epochs,
            gamma=config.ai.gamma,
            gae_lambda=config.ai.gae_lambda,
            clip_range=config.ai.clip_range,
            ent_coef=config.ai.ent_coef,
            vf_coef=config.ai.vf_coef,
            max_grad_norm=config.ai.max_grad_norm,
            verbose=1,
            device="cuda" if self._check_cuda() else "cpu",
            policy_kwargs=policy_kwargs,
        )

    def _check_cuda(self) -> bool:
        try:
            return torch.cuda.is_available()
        except Exception:
            return False

    def predict(self, observation: np.ndarray, deterministic: bool = True) -> int:
        if self.model is None:
            return np.random.randint(0, self.n_actions)
        try:
            obs = observation.astype(np.uint8)
            if obs.ndim == 3:
                if obs.shape[0] != 3:
                    obs = np.transpose(obs, (2, 0, 1))
            obs = obs[np.newaxis]
            action, _ = self.model.predict(obs, deterministic=deterministic)
            return int(action[0])
        except Exception:
            return np.random.randint(0, self.n_actions)

    def train(self, total_timesteps: int = None):
        if total_timesteps is None:
            total_timesteps = config.ai.total_timesteps
        callback = TrainingCallback(
            save_freq=config.ai.save_freq,
            save_path=config.ai.model_dir
        )
        self.model.learn(
            total_timesteps=total_timesteps,
            callback=callback,
            progress_bar=True,
        )

    def save(self, path: str):
        if self.model is not None:
            self.model.save(path)

    def load(self, path: str):
        if os.path.exists(path):
            self.model = PPO.load(path)
            return True
        return False

    def set_randomness(self, exploration_rate: float):
        self.exploration_rate = exploration_rate

    def get_exploration_action(self, observation: np.ndarray) -> int:
        if np.random.random() < getattr(self, 'exploration_rate', 0.1):
            return np.random.randint(0, self.n_actions)
        return self.predict(observation)
