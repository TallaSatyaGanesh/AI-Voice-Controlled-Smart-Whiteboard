"""
Main Entry Point for AI Voice Controlled Smart Whiteboard Application.
"""
print("MAIN FILE RUNNING - VERSION 2")
import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from ui.main_window import SmartWhiteboardMainWindow

def main():
    # Enable High DPI Scaling for crisp rendering on retina/4K monitors
    app = QApplication(sys.argv)
    app.setApplicationName("Voice Controlled Smart Whiteboard")
    app.setOrganizationName("AIVoiceWhiteboard")

    window = SmartWhiteboardMainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
