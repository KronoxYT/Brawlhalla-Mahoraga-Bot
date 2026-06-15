from PyQt5.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
from collections import deque

class LearningChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.reward_history = deque(maxlen=500)
        self.winrate_history = deque(maxlen=100)
        self.difficulty_history = deque(maxlen=100)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.figure = Figure(figsize=(10, 6), facecolor="#1a1a2e")
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        self.ax1 = self.figure.add_subplot(211)
        self.ax2 = self.figure.add_subplot(212)
        self._style_axes()

    def _style_axes(self):
        for ax in [self.ax1, self.ax2]:
            ax.set_facecolor("#16213e")
            ax.tick_params(colors="white")
            ax.xaxis.label.set_color("white")
            ax.yaxis.label.set_color("white")
            ax.title.set_color("white")
            for spine in ax.spines.values():
                spine.set_color("#0f3460")

    def update_reward_chart(self, reward: float):
        self.reward_history.append(reward)
        self.ax1.clear()
        self._style_axes()
        if self.reward_history:
            rewards = list(self.reward_history)
            self.ax1.plot(rewards, color="#e94560", linewidth=1)
            if len(rewards) > 10:
                window = min(20, len(rewards))
                moving_avg = np.convolve(rewards, np.ones(window)/window, mode='valid')
                self.ax1.plot(range(window-1, len(rewards)), moving_avg, color="#0f3460", linewidth=2)
        self.ax1.set_title("Recompensa por Episodio", fontsize=10)
        self.ax1.set_ylabel("Recompensa")
        self.canvas.draw()

    def update_winrate_chart(self, winrate: float):
        self.winrate_history.append(winrate)
        self.ax2.clear()
        self._style_axes()
        if self.winrate_history:
            winrates = list(self.winrate_history)
            self.ax2.plot(winrates, color="#4CAF50", linewidth=2)
            self.ax2.axhline(y=0.5, color="white", linestyle="--", alpha=0.3)
        self.ax2.set_title("Win Rate", fontsize=10)
        self.ax2.set_ylabel("Win Rate")
        self.ax2.set_ylim(0, 1)
        self.canvas.draw()

    def update_difficulty_chart(self, level: float):
        self.difficulty_history.append(level)
        self.ax2.clear()
        self._style_axes()
        if self.difficulty_history:
            levels = list(self.difficulty_history)
            self.ax2.plot(levels, color="#FFD700", linewidth=2, marker='o', markersize=2)
        self.ax2.set_title("Nivel de Dificultad", fontsize=10)
        self.ax2.set_ylabel("Nivel")
        self.ax2.set_ylim(0.5, 4.5)
        self.canvas.draw()

    def clear_charts(self):
        self.reward_history.clear()
        self.winrate_history.clear()
        self.difficulty_history.clear()
        self.ax1.clear()
        self.ax2.clear()
        self._style_axes()
        self.canvas.draw()
