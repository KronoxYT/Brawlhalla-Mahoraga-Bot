import cv2
import numpy as np
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt

class GameViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(640, 480)
        self.image_label.setStyleSheet("background-color: #1a1a2e; border: 2px solid #16213e;")
        layout.addWidget(self.image_label)

        info_layout = QVBoxLayout()
        self.status_label = QLabel("Estado: Esperando...")
        self.status_label.setStyleSheet("color: #e94560; font-weight: bold;")
        self.fps_label = QLabel("FPS: 0")
        self.fps_label.setStyleSheet("color: #0f3460;")
        info_layout.addWidget(self.status_label)
        info_layout.addWidget(self.fps_label)
        layout.addLayout(info_layout)

    def update_frame(self, frame: np.ndarray):
        if frame is None:
            return
        if len(frame.shape) == 3:
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            q_img = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        else:
            h, w = frame.shape
            q_img = QImage(frame.data, w, h, w, QImage.Format_Grayscale8)
        pixmap = QPixmap.fromImage(q_img)
        scaled = pixmap.scaled(
            self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)

    def update_state_info(self, state: dict):
        if state:
            p1_dmg = state.get("player1_damage", 0)
            p2_dmg = state.get("player2_damage", 0)
            p1_stocks = state.get("player1_stocks", 3)
            p2_stocks = state.get("player2_stocks", 3)
            self.status_label.setText(
                f"Jugador: {p1_dmg}% ({p1_stocks} vidas) | "
                f"Bot: {p2_dmg}% ({p2_stocks} vidas)"
            )

    def update_fps(self, fps: float):
        self.fps_label.setText(f"FPS: {fps:.1f}")

    def set_status(self, status: str):
        self.status_label.setText(f"Estado: {status}")
