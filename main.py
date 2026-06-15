import sys
import time
import threading
import signal
from typing import Optional
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, pyqtSignal, QObject

from config import config
from core.screen_capture import ScreenCapture
from core.input_controller import InputController
from vision.state_extractor import StateExtractor
from vision.game_state import GameStateDetector
from ai.mahoraga_engine import MahoragaEngine
from ai.difficulty import DifficultyManager
from data.session_recorder import SessionRecorder
from data.model_manager import ModelManager
from gui.main_window import MainWindow

class BotSignals(QObject):
    frame_ready = pyqtSignal(object)
    state_ready = pyqtSignal(object)
    match_result = pyqtSignal(bool, object)
    stats_update = pyqtSignal(dict)
    error = pyqtSignal(str)

class BrawlhallaBot:
    def __init__(self):
        self.screen_capture = ScreenCapture()
        self.input_controller = InputController()
        self.state_extractor = StateExtractor()
        self.game_state_detector = GameStateDetector()
        self.mahoraga = MahoragaEngine()
        self.session_recorder = SessionRecorder()
        self.model_manager = ModelManager()
        self.signals = BotSignals()
        self.running = False
        self.training_mode = False
        self.frame_count = 0
        self.start_time = None
        self.current_state = None
        self.bot_thread = None
        self.match_active = False
        self.match_started = False

    def initialize(self):
        self.mahoraga.initialize()
        latest_model = self.model_manager.get_latest_model()
        if latest_model:
            self.mahoraga.load(latest_model)

    def start(self, training: bool = False):
        if self.running:
            return
        self.running = True
        self.training_mode = training
        self.start_time = time.time()
        self.frame_count = 0
        if training:
            self.mahoraga.start_training_mode()
        else:
            self.mahoraga.stop_training_mode()
        self.session_recorder.start_session(
            mode="training" if training else "match"
        )
        self.bot_thread = threading.Thread(target=self._run_loop, daemon=True)
        self.bot_thread.start()

    def stop(self):
        self.running = False
        if self.bot_thread:
            self.bot_thread.join(timeout=2.0)
        self.input_controller.release_all()
        session_path = self.session_recorder.end_session()
        if self.training_mode:
            self.mahoraga.stop_training_mode()
        self.match_active = False
        self.match_started = False
        return session_path

    def _run_loop(self):
        fps_counter = 0
        fps_timer = time.time()
        while self.running:
            try:
                frame = self.screen_capture.capture()
                state = self.state_extractor.extract_state(frame)
                gs = self.game_state_detector.detect(frame, state.get("hud", {}))
                state["game_state"] = gs
                self.current_state = state
                now_active = gs == "fighting"
                if now_active:
                    if not self.match_started:
                        self.match_started = True
                        self.match_active = True
                        self.signals.state_ready.emit(state)
                    action = self.mahoraga.get_action(state)
                    self.input_controller.execute_action(action)
                    reward = self.mahoraga.reward_calculator.calculate(
                        state, action, False
                    )
                    self.session_recorder.record_frame(
                        state, action.value, reward
                    )
                    self.signals.frame_ready.emit(frame)
                    self.signals.state_ready.emit(state)
                elif self.match_active:
                    self._handle_match_end(state)
                else:
                    self.signals.frame_ready.emit(frame)
                    self.signals.state_ready.emit(state)
                self.frame_count += 1
                fps_counter += 1
                if time.time() - fps_timer >= 1.0:
                    fps = fps_counter / (time.time() - fps_timer)
                    self.signals.stats_update.emit({
                        "fps": fps,
                        "frame_count": self.frame_count,
                    })
                    fps_counter = 0
                    fps_timer = time.time()
                time.sleep(1.0 / config.capture.target_fps)
            except Exception as e:
                self.signals.error.emit(str(e))
                time.sleep(0.1)

    def _handle_match_end(self, state: dict):
        if self.match_active:
            winner = self.state_extractor.get_winner(state)
            won = winner == 1
            self.mahoraga.process_match_result(won, state)
            self.session_recorder.record_match_result(won, state)
            self.signals.match_result.emit(won, state)
        self.match_active = False
        self.match_started = False
        self.state_extractor.reset()
        self.mahoraga.reward_calculator.reset()

    def set_difficulty(self, level: int):
        self.mahoraga.difficulty_manager.set_level(level)

    def get_stats(self) -> dict:
        return self.mahoraga.get_stats()

def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    bot = BrawlhallaBot()
    bot.initialize()

    def on_start(training=False):
        window.set_running(True)
        window.set_status("Bot en ejecución...")
        bot.start(training=training)

    def on_stop():
        session_path = bot.stop()
        window.set_running(False)
        window.set_status(f"Bot detenido. Sesión guardada.")
        stats = bot.get_stats()
        window.update_stats(stats)

    def on_train():
        on_start(training=True)
        window.set_status("Modo entrenamiento activo...")

    def on_difficulty_changed(level):
        bot.set_difficulty(level)

    def on_frame_ready(frame):
        window.update_game_frame(frame)

    def on_state_ready(state):
        window.update_game_state(state)
        stats = bot.get_stats()
        window.update_stats(stats)
        if "difficulty" in stats:
            diff = stats["difficulty"]
            window.update_difficulty(diff["current_level"], diff["level_name"])
        window.update_exploration(stats.get("exploration_rate", 0))
        window.update_patterns(stats.get("patterns_detected", 0))

    def on_match_result(won, state):
        result_text = "¡Victoria!" if won else "Derrota"
        window.set_status(f"Partida finalizada: {result_text}")
        stats = bot.get_stats()
        window.update_stats(stats)

    def on_stats_update(stats):
        if "fps" in stats:
            window.game_viewer.update_fps(stats["fps"])
        elapsed = time.time() - bot.start_time if bot.start_time else 0
        mins = int(elapsed // 60)
        secs = int(elapsed % 60)
        window.update_session(
            f"{mins:02d}:{secs:02d}",
            bot.frame_count,
            sum(bot.session_recorder.current_session["rewards"])
            if bot.session_recorder.current_session else 0
        )

    def on_error(msg):
        window.set_status(f"Error: {msg}")

    window.control_panel.startClicked.connect(lambda: on_start(False))
    window.control_panel.stopClicked.connect(on_stop)
    window.control_panel.trainClicked.connect(on_train)
    window.control_panel.difficultyChanged.connect(on_difficulty_changed)
    bot.signals.frame_ready.connect(on_frame_ready)
    bot.signals.state_ready.connect(on_state_ready)
    bot.signals.match_result.connect(on_match_result)
    bot.signals.stats_update.connect(on_stats_update)
    bot.signals.error.connect(on_error)

    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
