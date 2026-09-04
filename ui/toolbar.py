"""
Toolbar Component for AI Voice Controlled Smart Whiteboard.
Provides visual manual buttons for mic control, shapes, objects, board actions, and page selector.
"""

from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QToolBar, QToolButton, QComboBox, QWidget, QHBoxLayout, QLabel

class MainWhiteboardToolbar(QToolBar):
    """
    Main Action Toolbar for Smart Whiteboard UI.
    """
    action_triggered = pyqtSignal(str, object) # (action_code, payload)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMovable(False)
        self.setOrientation(Qt.Orientation.Horizontal)

        self._build_toolbar_ui()

    def _build_toolbar_ui(self):
        # 1. Microphone Toggle Button
        self.btn_mic = QToolButton(self)
        self.btn_mic.setText("🎙️ Mic: ON")
        self.btn_mic.setCheckable(True)
        self.btn_mic.setChecked(False)
        self.btn_mic.clicked.connect(self._on_mic_toggled)
        self.addWidget(self.btn_mic)

        self.addSeparator()

        # 2. Quick Shape Buttons
        shapes = [
            ("Square", "square", "🔲"),
            ("Circle", "circle", "⚪"),
            ("Triangle", "triangle", "🔺"),
            ("Arrow", "arrow", "➡️"),
            ("Line", "line", "➖")
        ]
        for label, shape_id, icon in shapes:
            btn = QToolButton(self)
            btn.setText(f"{icon} {label}")
            btn.clicked.connect(lambda checked, s=shape_id: self.action_triggered.emit("DRAW_SHAPE", s))
            self.addWidget(btn)

        self.addSeparator()

        # 3. Quick Object Selector Dropdown
        obj_label = QLabel(" 🎨 Object: ", self)
        obj_label.setStyleSheet("font-weight: 600; color: #94A3B8;")
        self.addWidget(obj_label)

        self.combo_objects = QComboBox(self)
        self.combo_objects.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: #F8FAFC;
                border: 1px solid #475569;
                border-radius: 6px;
                padding: 4px 10px;
                font-weight: 600;
            }
        """)
        self.combo_objects.addItems([
            "💻 Laptop", "📱 Phone", "🖥️ Computer", "🏠 House",
            "🌲 Tree", "🚗 Car", "👤 Person", "📚 Book"
        ])
        self.combo_objects.setToolTip("Select object graphic to insert")
        self.addWidget(self.combo_objects)

        btn_insert_obj = QToolButton(self)
        btn_insert_obj.setText("➕ Insert Object")
        btn_insert_obj.clicked.connect(self._on_insert_combo_object)
        self.addWidget(btn_insert_obj)

        self.addSeparator()

        # 4. Canvas Control Buttons
        btn_undo = QToolButton(self)
        btn_undo.setText("↩️ Undo")
        btn_undo.clicked.connect(lambda: self.action_triggered.emit("UNDO", None))
        self.addWidget(btn_undo)

        btn_redo = QToolButton(self)
        btn_redo.setText("↪️ Redo")
        btn_redo.clicked.connect(lambda: self.action_triggered.emit("REDO", None))
        self.addWidget(btn_redo)

        btn_clear = QToolButton(self)
        btn_clear.setText("🗑️ Clear")
        btn_clear.clicked.connect(lambda: self.action_triggered.emit("CLEAR_BOARD", None))
        self.addWidget(btn_clear)

        btn_new_page = QToolButton(self)
        btn_new_page.setText("📄 New Page")
        btn_new_page.clicked.connect(lambda: self.action_triggered.emit("NEW_PAGE", None))
        self.addWidget(btn_new_page)

        btn_save = QToolButton(self)
        btn_save.setText("💾 Save Board")
        btn_save.clicked.connect(lambda: self.action_triggered.emit("SAVE_BOARD", None))
        self.addWidget(btn_save)

        self.addSeparator()

        # 5. Zoom buttons
        btn_zoom_in = QToolButton(self)
        btn_zoom_in.setText("🔍+")
        btn_zoom_in.clicked.connect(lambda: self.action_triggered.emit("ZOOM_IN", None))
        self.addWidget(btn_zoom_in)

        btn_zoom_out = QToolButton(self)
        btn_zoom_out.setText("🔍-")
        btn_zoom_out.clicked.connect(lambda: self.action_triggered.emit("ZOOM_OUT", None))
        self.addWidget(btn_zoom_out)

    def _on_mic_toggled(self):
        is_muted = self.btn_mic.isChecked()
        if is_muted:
            self.btn_mic.setText("🔇 Mic: OFF")
        else:
            self.btn_mic.setText("🎙️ Mic: ON")
        self.action_triggered.emit("TOGGLE_MIC", not is_muted)

    def _on_insert_combo_object(self):
        text = self.combo_objects.currentText()
        # Extract object key e.g. "Laptop" from "💻 Laptop"
        obj_key = text.split(" ")[1].lower()
        self.action_triggered.emit("DRAW_OBJECT", obj_key)
