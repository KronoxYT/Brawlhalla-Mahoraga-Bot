import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QStatusBar, QAction, QMenuBar, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from .game_viewer import GameViewer
from .stats_panel import StatsPanel
from .learning_chart import LearningChart
from .controls import ControlPanel

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Bot Brawlhalla - Mahoraga")
        self.setMinimumSize(1200, 800)
        self._setup_ui()
        self._setup_menu()
        self._setup_status_bar()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        splitter = QSplitter(Qt.Horizontal)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.game_viewer = GameViewer()
        left_layout.addWidget(self.game_viewer)
        self.stats_panel = StatsPanel()
        left_layout.addWidget(self.stats_panel)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        self.control_panel = ControlPanel()
        right_layout.addWidget(self.control_panel)
        self.learning_chart = LearningChart()
        right_layout.addWidget(self.learning_chart)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([700, 500])
        main_layout.addWidget(splitter)

    def _setup_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("Archivo")
        exit_action = QAction("Salir", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        view_menu = menubar.addMenu("Ver")
        self.auto_arrange_action = QAction("Auto-organizar ventanas", self)
        self.auto_arrange_action.setShortcut("Ctrl+A")
        view_menu.addAction(self.auto_arrange_action)
        help_menu = menubar.addMenu("Ayuda")
        about_action = QAction("Acerca de", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_status_bar(self):
        self.statusBar().showMessage("Listo - Inicia Brawlhalla y presiona Iniciar")

    def _show_about(self):
        QMessageBox.about(
            self,
            "Acerca de Bot Brawlhalla",
            "Bot de Brawlhalla - Motor Mahoraga\n\n"
            "Un bot inteligente que se adapta a tu estilo de juego\n"
            "y te ayuda a mejorar tus habilidades.\n\n"
            "Usa IA por refuerzo + análisis de patrones."
        )

    def update_game_frame(self, frame):
        self.game_viewer.update_frame(frame)

    def update_game_state(self, state):
        self.game_viewer.update_state_info(state)
        self.stats_panel.update_game_state(state)

    def update_stats(self, stats):
        self.stats_panel.update_stats(stats)

    def update_difficulty(self, level, name):
        self.stats_panel.update_difficulty(level, name)

    def update_exploration(self, rate):
        self.stats_panel.update_exploration(rate)

    def update_patterns(self, count):
        self.stats_panel.update_patterns(count)

    def update_reward_chart(self, reward):
        self.learning_chart.update_reward_chart(reward)

    def update_winrate_chart(self, winrate):
        self.learning_chart.update_winrate_chart(winrate)

    def update_session(self, time_str, frames, reward):
        self.stats_panel.update_session(time_str, frames, reward)

    def set_status(self, message):
        self.statusBar().showMessage(message)

    def set_running(self, running):
        self.control_panel.set_running(running)
