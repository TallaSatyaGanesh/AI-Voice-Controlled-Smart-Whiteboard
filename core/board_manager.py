"""
Board Manager for AI Voice Controlled Smart Whiteboard.
Orchestrates canvas scene, page switching, item additions via SmartLayoutEngine,
and export/save capabilities. Includes DEBUG logs [BOARD].
"""

from typing import Dict, List, Optional
from PyQt6.QtCore import QObject, pyqtSignal, QRectF, QPointF
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsItem
from PyQt6.QtGui import QImage, QPainter, QColor

from graphics.canvas_view import WhiteboardCanvasView
from graphics.graphics_items import SmartTextItem, SmartShapeItem, SmartObjectItem
from graphics.layout_engine import SmartLayoutEngine
from core.history_manager import HistoryManager, AddItemCommand, ClearBoardCommand

class WhiteboardPage:
    def __init__(self, page_id: int, name: str):
        self.page_id = page_id
        self.name = name
        self.history = HistoryManager()
        self.items: List[QGraphicsItem] = []

class BoardManager(QObject):
    """
    Core manager handling canvas pages, item additions, routing calls, and undo/redo.
    """
    status_message = pyqtSignal(str)
    page_changed = pyqtSignal(int, str) # (page_index, page_name)

    def __init__(self, canvas_view: WhiteboardCanvasView):
        super().__init__()
        self.canvas_view = canvas_view
        self.scene = canvas_view.scene_ref
        
        self.pages: List[WhiteboardPage] = []
        self.current_page_idx = 0

        # Create default initial Page 1
        self._init_pages()

        self.layout_engine = SmartLayoutEngine(self.scene)

    def _init_pages(self):
        page1 = WhiteboardPage(1, "Page 1")
        self.pages.append(page1)
        self.current_page_idx = 0

    @property
    def current_page(self) -> WhiteboardPage:
        return self.pages[self.current_page_idx]

    def add_text_note(self, text: str, card_color: str = "#FFFFFF") -> SmartTextItem:
        """
        Adds a text block note to the whiteboard with auto-layout.
        """
        item = SmartTextItem(text, font_size=14, card_color=card_color)
        pos = self.layout_engine.get_next_position(item.boundingRect().width(), item.boundingRect().height())
        item.setPos(pos)

        cmd = AddItemCommand(self.scene, item)
        self.current_page.history.push_and_execute(cmd)
        self.current_page.items.append(item)
        self.status_message.emit(f"Added text note: '{text[:30]}...'")
        print(f"[BOARD] item added: SmartTextItem pos=({pos.x():.1f}, {pos.y():.1f}) text='{text[:35]}...'")
        return item

    def add_shape(self, shape_type: str, color: str = "#2563EB", size_scale: float = 1.0) -> SmartShapeItem:
        """
        Adds a geometric shape (square, circle, triangle, line, arrow, etc.) to the canvas.
        """
        w = 120 * size_scale
        h = 120 * size_scale
        item = SmartShapeItem(shape_type, width=w, height=h, color=color)
        pos = self.layout_engine.get_next_position(w, h)
        item.setPos(pos)

        cmd = AddItemCommand(self.scene, item)
        self.current_page.history.push_and_execute(cmd)
        self.current_page.items.append(item)
        self.status_message.emit(f"Drawn shape: '{shape_type.capitalize()}'")
        print(f"[BOARD] item added: SmartShapeItem shape='{shape_type}' pos=({pos.x():.1f}, {pos.y():.1f})")
        return item

    def add_object(self, object_type: str, color: str = "#3B82F6", size_scale: float = 1.0) -> SmartObjectItem:
        """
        Adds a visual object graphic (laptop, phone, computer, house, tree, car, person, book).
        """
        w = 150 * size_scale
        h = 150 * size_scale
        item = SmartObjectItem(object_type, width=w, height=h, color=color)
        pos = self.layout_engine.get_next_position(w, h)
        item.setPos(pos)

        cmd = AddItemCommand(self.scene, item)
        self.current_page.history.push_and_execute(cmd)
        self.current_page.items.append(item)
        self.status_message.emit(f"Drawn object graphic: '{object_type.capitalize()}'")
        print(f"[BOARD] item added: SmartObjectItem type='{object_type}' pos=({pos.x():.1f}, {pos.y():.1f})")
        return item

    def clear_board(self):
        """
        Clears current canvas page items with undo history support.
        """
        if not self.scene.items():
            return
        cmd = ClearBoardCommand(self.scene)
        self.current_page.history.push_and_execute(cmd)
        self.status_message.emit("Board cleared.")
        print("[BOARD] board cleared")

    def undo(self) -> bool:
        success = self.current_page.history.undo()
        if success:
            self.status_message.emit("Undo performed.")
            print("[BOARD] undo performed")
        return success

    def redo(self) -> bool:
        success = self.current_page.history.redo()
        if success:
            self.status_message.emit("Redo performed.")
            print("[BOARD] redo performed")
        return success

    def new_page(self):
        """
        Creates and switches to a new canvas page.
        """
        new_id = len(self.pages) + 1
        page = WhiteboardPage(new_id, f"Page {new_id}")
        self.pages.append(page)
        print(f"[BOARD] created new page: Page {new_id}")
        self.switch_to_page(len(self.pages) - 1)

    def switch_to_page(self, page_idx: int):
        if 0 <= page_idx < len(self.pages):
            self.current_page_idx = page_idx
            self.scene.clear()
            for item in self.current_page.items:
                if item.scene() != self.scene:
                    self.scene.addItem(item)
            self.page_changed.emit(self.current_page_idx, self.current_page.name)
            self.status_message.emit(f"Switched to {self.current_page.name}")
            print(f"[BOARD] switched to page {self.current_page.name}")

    def save_board_to_file(self, file_path: str) -> bool:
        """
        Renders the active canvas items to an image file (PNG / JPG).
        """
        items_rect = self.scene.itemsBoundingRect()
        if items_rect.isEmpty():
            items_rect = QRectF(0, 0, 800, 600)
        else:
            items_rect = items_rect.adjusted(-40, -40, 40, 40)

        image = QImage(int(items_rect.width()), int(items_rect.height()), QImage.Format.Format_ARGB32)
        image.fill(QColor("#F8FAFC"))

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.scene.render(painter, target=QRectF(image.rect()), source=items_rect)
        painter.end()

        saved = image.save(file_path)
        if saved:
            self.status_message.emit(f"Board saved successfully to: {file_path}")
            print(f"[BOARD] saved board image to {file_path}")
        return saved
