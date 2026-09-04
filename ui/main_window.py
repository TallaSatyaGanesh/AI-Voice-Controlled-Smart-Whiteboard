"""
Main Application Window for AI Voice Controlled Smart Whiteboard.
Assembles PyQt6 Canvas, Toolbar, Transcript Drawer, Voice Simulator, Audio Worker, and NLP Engine.
"""

import sys
import os
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFileDialog, QProgressBar, QSplitter,
    QMessageBox
)

from graphics.canvas_view import WhiteboardCanvasView
from core.board_manager import BoardManager
from nlp.intent_classifier import IntentClassifier, IntentCategory
from nlp.command_parser import CommandParser
from audio.whisper_stt import WhisperSTTWorker
from audio.mic_stream import MicrophoneStream
from ui.toolbar import MainWhiteboardToolbar
from ui.transcript_panel import TranscriptPanel
from ui.style_sheets import MAIN_STYLESHEET

class SmartWhiteboardMainWindow(QMainWindow):
    """
    Main Application Window integrating UI components, STT worker, and Board Manager.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Voice Controlled Smart Whiteboard")
        self.resize(1340, 840)
        self.setMinimumSize(900, 600)

        # Apply QSS Styling
        self.setStyleSheet(MAIN_STYLESHEET)

        # Core Engines
        self.intent_classifier = IntentClassifier()
        self.command_parser = CommandParser()

        # Build UI layout
        self._init_ui()

        # Initialize Board Manager
        self.board_manager = BoardManager(self.canvas_view)
        self.board_manager.status_message.connect(self.statusBar().showMessage)
        self.board_manager.page_changed.connect(self._on_page_changed)

        # Audio threads initialization
        self._init_audio_system()

        self.statusBar().showMessage("Ready. Speak into microphone or type voice commands below.")

    def _init_ui(self):
        main_central = QWidget(self)
        self.setCentralWidget(main_central)
        root_layout = QVBoxLayout(main_central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 1. Header Bar
        header_frame = QWidget(self)
        header_frame.setObjectName("HeaderFrame")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 8, 16, 8)

        app_title = QLabel("✨ AI Voice Controlled Smart Whiteboard", self)
        app_title.setObjectName("AppTitle")
        header_layout.addWidget(app_title)

        header_layout.addStretch()

        # Microphone audio volume meter bar
        self.vol_bar = QProgressBar(self)
        self.vol_bar.setRange(0, 100)
        self.vol_bar.setValue(0)
        self.vol_bar.setTextVisible(False)
        self.vol_bar.setFixedSize(90, 10)
        self.vol_bar.setStyleSheet("""
            QProgressBar {
                background-color: #0F172A;
                border: 1px solid #334155;
                border-radius: 5px;
            }
            QProgressBar::chunk {
                background-color: #10B981;
                border-radius: 4px;
            }
        """)
        header_layout.addWidget(self.vol_bar)

        # Mic Status Pill
        self.lbl_mic_status = QLabel("🎙️ Mic Listening", self)
        self.lbl_mic_status.setObjectName("MicStatusPill")
        header_layout.addWidget(self.lbl_mic_status)

        # Active Page Indicator Label
        self.lbl_page_info = QLabel("Page 1", self)
        self.lbl_page_info.setStyleSheet("font-weight: 700; color: #94A3B8; margin-left: 10px;")
        header_layout.addWidget(self.lbl_page_info)

        root_layout.addWidget(header_frame)

        # 2. Toolbar
        self.toolbar = MainWhiteboardToolbar(self)
        self.toolbar.action_triggered.connect(self.handle_toolbar_action)
        root_layout.addWidget(self.toolbar)

        # 3. Canvas & Side Drawer Splitter Container
        self.splitter = QSplitter(Qt.Orientation.Horizontal, self)

        # Whiteboard Canvas View
        self.canvas_view = WhiteboardCanvasView(self)
        self.splitter.addWidget(self.canvas_view)

        # Side Transcript Panel Drawer
        self.transcript_panel = TranscriptPanel(self)
        self.splitter.addWidget(self.transcript_panel)

        # 80% canvas, 20% drawer ratio
        self.splitter.setSizes([1000, 300])
        root_layout.addWidget(self.splitter, 1)

        # 4. Voice Simulation Bar (Bottom Input)
        voice_bar_frame = QWidget(self)
        voice_bar_frame.setObjectName("VoiceSimContainer")
        voice_bar_layout = QHBoxLayout(voice_bar_frame)
        voice_bar_layout.setContentsMargins(16, 8, 16, 8)

        lbl_sim_icon = QLabel("🗣️ Voice Command Simulation:", self)
        lbl_sim_icon.setStyleSheet("font-weight: 700; color: #38BDF8;")
        voice_bar_layout.addWidget(lbl_sim_icon)

        self.txt_sim_input = QLineEdit(self)
        self.txt_sim_input.setPlaceholderText("Type a spoken voice command (e.g., 'Draw a laptop', 'Bioinformatics is...', 'Clear board')")
        self.txt_sim_input.returnPressed.connect(self._on_sim_voice_submitted)
        voice_bar_layout.addWidget(self.txt_sim_input, 1)

        btn_send_voice = QPushButton("Speak / Process", self)
        btn_send_voice.setObjectName("VoiceSendBtn")
        btn_send_voice.clicked.connect(self._on_sim_voice_submitted)
        voice_bar_layout.addWidget(btn_send_voice)

        root_layout.addWidget(voice_bar_frame)

    def _init_audio_system(self):
        """
        Starts Whisper STT worker and Microphone recording stream.
        """
        # STT Worker (uses 'small' for higher domain accuracy, falls back to 'base')
        self.stt_worker = WhisperSTTWorker(model_name="small", parent=self)
        self.stt_worker.status_changed.connect(self._on_stt_status_changed)
        # CONNECT STT TEXT SIGNAL TO ROUTING HANDLER!
        self.stt_worker.text_recognized.connect(self.process_spoken_text)
        self.stt_worker.start()

        # Mic Stream
        self.mic_stream = MicrophoneStream(parent=self)
        self.mic_stream.mic_status_changed.connect(self._on_mic_status_changed)
        self.mic_stream.volume_level_changed.connect(self._on_volume_level_changed)
        self.mic_stream.audio_chunk_ready.connect(self._on_audio_chunk_captured)
        self.mic_stream.start()

    def process_spoken_text(self, text: str):
        """
        Core routing engine handler.
        Receives transcribed or simulated speech text, classifies intent, and executes canvas action.
        """
        text = text.strip()
        if not text:
            return

        print(f"[MAIN] Processing speech input: '{text}'")

        # 1. Classify Intent
        intent = self.intent_classifier.classify(text)
        category = intent["category"]
        action = intent["action"]
        payload = intent["payload"]

        # Parse extra style attributes if present (e.g. color, scale)
        style = self.command_parser.parse_style(text)
        color = style.get("color") or "#2563EB"
        scale = style.get("scale") or 1.0

        # Log entry in Side Panel Drawer
        self.transcript_panel.add_transcript_entry(text, category, action, str(payload))

        # 2. Execute Action based on Category
        if category == IntentCategory.SHAPE:
            shape_type = str(payload).lower()
            self.board_manager.add_shape(shape_type, color=color, size_scale=scale)

        elif category == IntentCategory.OBJECT:
            obj_type = str(payload).lower()
            self.board_manager.add_object(obj_type, color=color, size_scale=scale)

        elif category == IntentCategory.CONTROL:
            self._execute_control_command(action)

        elif category == IntentCategory.TEXT:
            self.board_manager.add_text_note(text)

    def _execute_control_command(self, action: str):
        if action == "CLEAR_BOARD":
            self.board_manager.clear_board()
        elif action == "UNDO":
            self.board_manager.undo()
        elif action == "REDO":
            self.board_manager.redo()
        elif action == "SAVE_BOARD":
            self._prompt_save_board()
        elif action == "NEW_PAGE":
            self.board_manager.new_page()
        elif action == "ZOOM_IN":
            self.canvas_view.zoom_in()
        elif action == "ZOOM_OUT":
            self.canvas_view.zoom_out()
        elif action == "RESET_ZOOM":
            self.canvas_view.reset_zoom()

    def handle_toolbar_action(self, action_code: str, payload: object):
        if action_code == "DRAW_SHAPE":
            self.board_manager.add_shape(str(payload))
            self.transcript_panel.add_transcript_entry(f"Draw {payload}", "SHAPE", "DRAW_SHAPE", str(payload))
        elif action_code == "DRAW_OBJECT":
            self.board_manager.add_object(str(payload))
            self.transcript_panel.add_transcript_entry(f"Draw {payload}", "OBJECT", "DRAW_OBJECT", str(payload))
        elif action_code == "CLEAR_BOARD":
            self.board_manager.clear_board()
        elif action_code == "UNDO":
            self.board_manager.undo()
        elif action_code == "REDO":
            self.board_manager.redo()
        elif action_code == "NEW_PAGE":
            self.board_manager.new_page()
        elif action_code == "SAVE_BOARD":
            self._prompt_save_board()
        elif action_code == "ZOOM_IN":
            self.canvas_view.zoom_in()
        elif action_code == "ZOOM_OUT":
            self.canvas_view.zoom_out()
        elif action_code == "TOGGLE_MIC":
            self.mic_stream.toggle_mic()

    def _on_sim_voice_submitted(self):
        text = self.txt_sim_input.text().strip()
        if text:
            self.process_spoken_text(text)
            self.txt_sim_input.clear()

    def _prompt_save_board(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Smart Whiteboard", "smart_whiteboard.png", "PNG Images (*.png);;JPEG Images (*.jpg)"
        )
        if file_path:
            self.board_manager.save_board_to_file(file_path)

    def _on_stt_status_changed(self, msg: str):
        self.statusBar().showMessage(f"AI STT: {msg}")

    def _on_mic_status_changed(self, is_listening: bool, status_text: str):
        if is_listening:
            self.lbl_mic_status.setText(f"🎙️ {status_text}")
            self.lbl_mic_status.setStyleSheet("background-color: #065F46; border: 1px solid #10B981; color: #34D399;")
        else:
            self.lbl_mic_status.setText(f"🔇 {status_text}")
            self.lbl_mic_status.setStyleSheet("background-color: #7F1D1D; border: 1px solid #EF4444; color: #FCA5A5;")

    def _on_volume_level_changed(self, val: float):
        self.vol_bar.setValue(int(val * 100))

    def _on_audio_chunk_captured(self, pcm_bytes: bytes, sample_rate: int):
        # Push audio chunk into STT worker background queue safely!
        self.stt_worker.process_audio(pcm_bytes, sample_rate)

    def _on_page_changed(self, idx: int, name: str):
        self.lbl_page_info.setText(name)

    def closeEvent(self, event):
        self.mic_stream.stop()
        self.stt_worker.stop()
        super().closeEvent(event)
