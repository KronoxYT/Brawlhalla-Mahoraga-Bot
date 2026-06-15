import cv2
import numpy as np
from typing import Tuple
from config import config

class ImagePreprocessor:
    def __init__(self):
        self.target_size = (210, 160)
        self.gaussian_kernel = config.vision.gaussian_kernel

    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        processed = self._resize(frame)
        processed = self._denoise(processed)
        processed = self._normalize(processed)
        return processed

    def _resize(self, frame: np.ndarray) -> np.ndarray:
        return cv2.resize(frame, self.target_size, interpolation=cv2.INTER_AREA)

    def _denoise(self, frame: np.ndarray) -> np.ndarray:
        return cv2.GaussianBlur(frame, (self.gaussian_kernel, self.gaussian_kernel), 0)

    def _normalize(self, frame: np.ndarray) -> np.ndarray:
        return frame.astype(np.float32) / 255.0

    def extract_region(self, frame: np.ndarray, region: Tuple[int, int, int, int]) -> np.ndarray:
        x, y, w, h = region
        return frame[y:y+h, x:x+w]

    def to_grayscale(self, frame: np.ndarray) -> np.ndarray:
        if len(frame.shape) == 3:
            return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return frame

    def apply_mask(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        return cv2.bitwise_and(frame, frame, mask=mask)

    def color_mask(self, frame: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> np.ndarray:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        return cv2.inRange(hsv, lower, upper)

    def stack_frames(self, frames: list, stack_size: int = 3) -> np.ndarray:
        if len(frames) < stack_size:
            frames = [frames[0]] * (stack_size - len(frames)) + frames
        else:
            frames = frames[-stack_size:]
        stacked = np.stack(frames, axis=-1)
        stacked = np.transpose(stacked, (2, 0, 1))
        return stacked
