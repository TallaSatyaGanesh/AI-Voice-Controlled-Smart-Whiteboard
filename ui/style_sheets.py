"""
QSS Styling Tokens & Theme Sheets for AI Voice Controlled Smart Whiteboard.
Provides a modern, slick, glassmorphism dark & white UI theme.
"""

MAIN_STYLESHEET = """
QMainWindow {
    background-color: #0F172A;
}

QWidget {
    font-family: 'Segoe UI', 'Inter', -apple-system, sans-serif;
    color: #F8FAFC;
}

/* Header Container */
#HeaderFrame {
    background-color: #1E293B;
    border-bottom: 1px solid #334155;
    padding: 6px 12px;
}

#AppTitle {
    font-size: 17px;
    font-weight: 700;
    color: #38BDF8;
    letter-spacing: 0.5px;
}

/* Status Indicators */
#MicStatusPill {
    background-color: #0F172A;
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 4px 14px;
    font-weight: 600;
    font-size: 13px;
}

/* Toolbars */
QToolBar {
    background-color: #1E293B;
    border: none;
    spacing: 6px;
    padding: 6px;
}

QToolButton {
    background-color: #334155;
    color: #F8FAFC;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 6px 12px;
    font-weight: 600;
    font-size: 13px;
}

QToolButton:hover {
    background-color: #3B82F6;
    border-color: #60A5FA;
}

QToolButton:pressed {
    background-color: #1D4ED8;
}

QToolButton:checked {
    background-color: #EF4444;
    border-color: #F87171;
}

/* Voice Command Simulation Bar */
#VoiceSimContainer {
    background-color: #1E293B;
    border-top: 1px solid #334155;
    padding: 8px 16px;
}

QLineEdit {
    background-color: #0F172A;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 8px 14px;
    color: #F8FAFC;
    font-size: 14px;
}

QLineEdit:focus {
    border-color: #38BDF8;
}

QPushButton#VoiceSendBtn {
    background-color: #2563EB;
    color: #FFFFFF;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: 700;
    font-size: 13px;
}

QPushButton#VoiceSendBtn:hover {
    background-color: #3B82F6;
}

/* Transcript Drawer Panel */
#TranscriptPanel {
    background-color: #1E293B;
    border-left: 1px solid #334155;
}

QListWidget {
    background-color: #0F172A;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 6px;
    font-size: 13px;
}

QListWidget::item {
    padding: 8px 10px;
    margin-bottom: 4px;
    border-radius: 6px;
    background-color: #1E293B;
    color: #E2E8F0;
}

QListWidget::item:hover {
    background-color: #334155;
}

/* Status Bar */
QStatusBar {
    background-color: #0F172A;
    color: #94A3B8;
    border-top: 1px solid #1E293B;
}
"""
