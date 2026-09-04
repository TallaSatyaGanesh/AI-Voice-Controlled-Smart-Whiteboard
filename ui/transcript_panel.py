"""
Real-time Transcript Feed and Command Log Drawer Panel.
Displays recognized speech utterances, intent classification logs, and system events.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton
)

class TranscriptPanel(QWidget):
    """
    Side panel displaying live speech transcripts and AI command routing history.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TranscriptPanel")
        self.setMinimumWidth(280)
        self.setMaximumWidth(360)

        self._build_panel_ui()

    def _build_panel_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Panel Header
        header_layout = QHBoxLayout()
        title_label = QLabel("🎙️ Speech & AI Log", self)
        title_label.setStyleSheet("font-size: 15px; font-weight: 700; color: #38BDF8;")
        header_layout.addWidget(title_label)

        btn_clear_log = QPushButton("Clear", self)
        btn_clear_log.setStyleSheet("""
            QPushButton {
                background-color: #334155;
                color: #CBD5E1;
                border: 1px solid #475569;
                border-radius: 4px;
                padding: 3px 8px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #EF4444;
                color: #FFFFFF;
            }
        """)
        btn_clear_log.clicked.connect(self.clear_logs)
        header_layout.addWidget(btn_clear_log)

        layout.addLayout(header_layout)

        # Log List Widget
        self.log_list = QListWidget(self)
        layout.addWidget(self.log_list)

        # Instructions / Tip Note at bottom
        tip_label = QLabel(
            "💡 <b>Tips for Voice Commands:</b><br>"
            "• Say <i>'Draw a square'</i> or <i>'Draw a laptop'</i><br>"
            "• Say <i>'Clear board'</i> or <i>'Undo'</i><br>"
            "• Speak sentences to type educational notes!",
            self
        )
        tip_label.setWordWrap(True)
        tip_label.setStyleSheet("""
            background-color: #0F172A;
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 8px;
            font-size: 11px;
            color: #94A3B8;
        """)
        layout.addWidget(tip_label)

    def add_transcript_entry(self, raw_text: str, intent_category: str, action: str, payload: str):
        """
        Adds a new transcript entry card with colored category tag.
        """
        category_colors = {
            "SHAPE": "#3B82F6",
            "OBJECT": "#10B981",
            "CONTROL": "#F59E0B",
            "TEXT": "#8B5CF6"
        }
        color = category_colors.get(intent_category, "#64748B")

        display_text = f"🗣️ '{raw_text}'\n↳ [{intent_category}] Action: {action}"
        if payload and payload != action:
            display_text += f" ({payload})"

        item = QListWidgetItem(display_text)
        item.setToolTip(f"Category: {intent_category}")
        self.log_list.addItem(item)
        self.log_list.scrollToBottom()

    def clear_logs(self):
        self.log_list.clear()
