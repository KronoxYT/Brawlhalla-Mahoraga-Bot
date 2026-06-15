import numpy as np
import random
from typing import List, Tuple, Optional
from collections import deque

class ReplayMemory:
    def __init__(self, max_size: int = 100000):
        self.max_size = max_size
        self.memory = deque(maxlen=max_size)
        self.priorities = deque(maxlen=max_size)
        self.alpha = 0.6
        self.beta = 0.4
        self.beta_increment = 0.0001

    def add(self, state: np.ndarray, action: int, reward: float,
            next_state: np.ndarray, done: bool):
        experience = (state, action, reward, next_state, done)
        self.memory.append(experience)
        max_priority = max(self.priorities) if self.priorities else 1.0
        self.priorities.append(max_priority)

    def sample(self, batch_size: int) -> Tuple:
        if len(self.memory) < batch_size:
            batch_size = len(self.memory)
        priorities = np.array(self.priorities)
        probabilities = priorities ** self.alpha
        probabilities /= probabilities.sum()
        indices = np.random.choice(len(self.memory), batch_size, p=probabilities, replace=False)
        samples = [self.memory[idx] for idx in indices]
        self.beta = min(1.0, self.beta + self.beta_increment)
        weights = (len(self.memory) * probabilities[indices]) ** (-self.beta)
        weights /= weights.max()
        states = np.array([s[0] for s in samples])
        actions = np.array([s[1] for s in samples])
        rewards = np.array([s[2] for s in samples])
        next_states = np.array([s[3] for s in samples])
        dones = np.array([s[4] for s in samples])
        return states, actions, rewards, next_states, dones, indices, weights

    def update_priorities(self, indices: np.ndarray, td_errors: np.ndarray):
        for idx, td_error in zip(indices, td_errors):
            self.priorities[idx] = abs(td_error) + 1e-6

    def __len__(self):
        return len(self.memory)

    def clear(self):
        self.memory.clear()
        self.priorities.clear()

    def save(self, filepath: str):
        import pickle
        data = {
            "memory": list(self.memory),
            "priorities": list(self.priorities),
        }
        with open(filepath, "wb") as f:
            pickle.dump(data, f)

    def load(self, filepath: str):
        import pickle
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        self.memory = deque(data["memory"], maxlen=self.max_size)
        self.priorities = deque(data["priorities"], maxlen=self.max_size)
