from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QSlider, QComboBox, QGroupBox
)
from PyQt5.QtCore import Qt, pyqtSignal

class ControlPanel(QWidget):
    startClicked = pyqtSignal()
    stopClicked = pyqtSignal()
    trainClicked = pyqtSignal()
    difficultyChanged = pyqtSignal(int)
    modeChanged = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        mode_group = QGroupBox("Modo")
        mode_layout = QVBoxLayout()
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Entrenamiento", "Partida", "Observar"])
        self.mode_combo.currentTextChanged.connect(self.modeChanged.emit)
        mode_layout.addWidget(QLabel("Modo de operación:"))
        mode_layout.addWidget(self.mode_combo)
        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)

        difficulty_group = QGroupBox("Dificultad")
        diff_layout = QVBoxLayout()
        self.diff_slider = QSlider(Qt.Horizontal)
        self.diff_slider.setMinimum(1)
        self.diff_slider.setMaximum(4)
        self.diff_slider.setValue(1)
        self.diff_slider.setTickPosition(QSlider.TicksBelow)
        self.diff_slider.setTickInterval(1)
        self.diff_slider.valueChanged.connect(self._on_difficulty_changed)
        self.diff_label = QLabel("Nivel 1: Fácil")
        diff_layout.addWidget(self.diff_slider)
        diff_layout.addWidget(self.diff_label)
        difficulty_group.setLayout(diff_layout)
        layout.addWidget(difficulty_group)

        button_group = QGroupBox("Controles")
        btn_layout = QVBoxLayout()
        self.start_btn = QPushButton("▶ Iniciar")
        self.start_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }")
        self.start_btn.clicked.connect(self.startClicked.emit)
        self.stop_btn = QPushButton("⏹ Detener")
        self.stop_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 8px; }")
        self.stop_btn.clicked.connect(self.stopClicked.emit)
        self.stop_btn.setEnabled(False)
        self.train_btn = QPushButton("🧠 Entrenar IA")
        self.train_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-weight: bold; padding: 8px; }")
        self.train_btn.clicked.connect(self.trainClicked.emit)
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.stop_btn)
        btn_layout.addWidget(self.train_btn)
        button_group.setLayout(btn_layout)
        layout.addWidget(button_group)

        layout.addStretch()

    def _on_difficulty_changed(self, value):
        names = {1: "Fácil", 2: "Medio", 3: "Avanzado", 4: "Mahoraga"}
        self.diff_label.setText(f"Nivel {value}: {names.get(value, '')}")
        self.difficultyChanged.emit(value)

    def set_running(self, running: bool):
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        self.train_btn.setEnabled(not running)

    def set_mode(self, mode: str):
        index = self.mode_combo.findText(mode)
        if index >= 0:
            self.mode_combo.setCurrentIndex(index)

    def get_difficulty(self) -> int:
        return self.diff_slider.value()

    def get_mode(self) -> str:
        return self.mode_combo.currentText()
