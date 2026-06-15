from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QGroupBox, QGridLayout
)
from PyQt5.QtCore import Qt

class StatsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        match_group = QGroupBox("Estadísticas de Partida")
        match_layout = QGridLayout()
        self.wins_label = QLabel("Victorias: 0")
        self.losses_label = QLabel("Derrotas: 0")
        self.winrate_label = QLabel("Win Rate: 0%")
        self.matches_label = QLabel("Partidas: 0")
        match_layout.addWidget(self.wins_label, 0, 0)
        match_layout.addWidget(self.losses_label, 0, 1)
        match_layout.addWidget(self.winrate_label, 1, 0)
        match_layout.addWidget(self.matches_label, 1, 1)
        match_group.setLayout(match_layout)
        layout.addWidget(match_group)

        ai_group = QGroupBox("Estado de la IA")
        ai_layout = QGridLayout()
        self.difficulty_label = QLabel("Dificultad: Fácil (1)")
        self.level_label = QLabel("Nivel: 1")
        self.exploration_label = QLabel("Exploración: 30%")
        self.patterns_label = QLabel("Patrones: 0")
        ai_layout.addWidget(self.difficulty_label, 0, 0)
        ai_layout.addWidget(self.level_label, 0, 1)
        ai_layout.addWidget(self.exploration_label, 1, 0)
        ai_layout.addWidget(self.patterns_label, 1, 1)
        ai_group.setLayout(ai_layout)
        layout.addWidget(ai_group)

        game_group = QGroupBox("Estado del Juego")
        game_layout = QGridLayout()
        self.p1_damage_label = QLabel("Tu daño: 0%")
        self.p2_damage_label = QLabel("Bot daño: 0%")
        self.p1_stocks_label = QLabel("Tus vidas: 3")
        self.p2_stocks_label = QLabel("Bot vidas: 3")
        self.distance_label = QLabel("Distancia: 0")
        game_layout.addWidget(self.p1_damage_label, 0, 0)
        game_layout.addWidget(self.p2_damage_label, 0, 1)
        game_layout.addWidget(self.p1_stocks_label, 1, 0)
        game_layout.addWidget(self.p2_stocks_label, 1, 1)
        game_layout.addWidget(self.distance_label, 2, 0, 1, 2)
        game_group.setLayout(game_layout)
        layout.addWidget(game_group)

        session_group = QGroupBox("Sesión")
        session_layout = QGridLayout()
        self.session_time_label = QLabel("Tiempo: 00:00")
        self.frames_label = QLabel("Frames: 0")
        self.reward_label = QLabel("Recompensa: 0.0")
        session_layout.addWidget(self.session_time_label, 0, 0)
        session_layout.addWidget(self.frames_label, 0, 1)
        session_layout.addWidget(self.reward_label, 1, 0, 1, 2)
        session_group.setLayout(session_layout)
        layout.addWidget(session_group)

        layout.addStretch()

    def update_stats(self, stats: dict):
        if "wins" in stats:
            self.wins_label.setText(f"Victorias: {stats['wins']}")
        if "losses" in stats:
            self.losses_label.setText(f"Derrotas: {stats['losses']}")
        if "win_rate" in stats:
            self.winrate_label.setText(f"Win Rate: {stats['win_rate']*100:.1f}%")
        if "total_matches" in stats:
            self.matches_label.setText(f"Partidas: {stats['total_matches']}")

    def update_difficulty(self, level: int, name: str):
        self.difficulty_label.setText(f"Dificultad: {name} ({level})")
        self.level_label.setText(f"Nivel: {level}")

    def update_exploration(self, rate: float):
        self.exploration_label.setText(f"Exploración: {rate*100:.0f}%")

    def update_patterns(self, count: int):
        self.patterns_label.setText(f"Patrones: {count}")

    def update_game_state(self, state: dict):
        if state:
            self.p1_damage_label.setText(f"Tu daño: {state.get('player1_damage', 0)}%")
            self.p2_damage_label.setText(f"Bot daño: {state.get('player2_damage', 0)}%")
            self.p1_stocks_label.setText(f"Tus vidas: {state.get('player1_stocks', 3)}")
            self.p2_stocks_label.setText(f"Bot vidas: {state.get('player2_stocks', 3)}")
            self.distance_label.setText(f"Distancia: {state.get('distance', 0):.0f}")

    def update_session(self, time_str: str, frames: int, reward: float):
        self.session_time_label.setText(f"Tiempo: {time_str}")
        self.frames_label.setText(f"Frames: {frames}")
        self.reward_label.setText(f"Recompensa: {reward:.2f}")
