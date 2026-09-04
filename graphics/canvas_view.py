"""
Interactive QGraphicsView Whiteboard Canvas for PyQt6.
Supports zooming, smooth panning, modern dot grid rendering, selection, drag/drop,
and safe Qt C++ object lifecycle management.
"""

from PyQt6.QtCore import QRectF, QPointF, Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QTransform, QWheelEvent, QMouseEvent
from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt6.sip import isdeleted

class WhiteboardCanvasView(QGraphicsView):
    """
    Custom QGraphicsView with modern whiteboard canvas features.
    """
    zoom_changed = pyqtSignal(float)
    item_selected = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        # Parent QGraphicsScene to self for strict C++ object lifecycle bounding
        self.scene_ref = QGraphicsScene(-5000, -5000, 10000, 10000, parent=self)
        self.setScene(self.scene_ref)

        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)

        self.zoom_factor = 1.0
        self._is_panning = False
        self._pan_start = QPointF()

        # Grid settings
        self.grid_size = 40
        self.grid_color = QColor("#CBD5E1")
        self.bg_color = QColor("#F8FAFC")
        
        self.setBackgroundBrush(QBrush(self.bg_color))
        self.scene_ref.selectionChanged.connect(self._on_selection_changed)

    def drawBackground(self, painter: QPainter, rect: QRectF):
        # Draw background color
        painter.fillRect(rect, self.bg_color)

        # Draw subtle grid dots
        left = int(rect.left()) - (int(rect.left()) % self.grid_size)
        top = int(rect.top()) - (int(rect.top()) % self.grid_size)

        painter.setPen(QPen(self.grid_color, 1.5))
        
        x = left
        while x < rect.right():
            y = top
            while y < rect.bottom():
                painter.drawPoint(QPointF(x, y))
                y += self.grid_size
            x += self.grid_size

    def wheelEvent(self, event: QWheelEvent):
        """
        Handle Ctrl + Wheel or Wheel to Zoom in / Zoom out smoothly.
        """
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier or True:
            zoom_in_factor = 1.15
            zoom_out_factor = 1 / zoom_in_factor

            if event.angleDelta().y() > 0:
                zoom = zoom_in_factor
            else:
                zoom = zoom_out_factor

            new_zoom = self.zoom_factor * zoom
            if 0.2 <= new_zoom <= 5.0:
                self.zoom_factor = new_zoom
                self.scale(zoom, zoom)
                self.zoom_changed.emit(self.zoom_factor)
            event.accept()
        else:
            super().wheelEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        # Middle click or Space + Left click to pan
        if event.button() == Qt.MouseButton.MiddleButton or (event.button() == Qt.MouseButton.LeftButton and event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self._is_panning = True
            self._pan_start = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._is_panning:
            delta = event.position() - self._pan_start
            self._pan_start = event.position()
            self.horizontalScrollBar().setValue(int(self.horizontalScrollBar().value() - delta.x()))
            self.verticalScrollBar().setValue(int(self.verticalScrollBar().value() - delta.y()))
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._is_panning:
            self._is_panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def reset_zoom(self):
        self.resetTransform()
        self.zoom_factor = 1.0
        self.zoom_changed.emit(self.zoom_factor)

    def zoom_in(self):
        if self.zoom_factor < 4.0:
            self.zoom_factor *= 1.2
            self.scale(1.2, 1.2)
            self.zoom_changed.emit(self.zoom_factor)

    def zoom_out(self):
        if self.zoom_factor > 0.3:
            self.zoom_factor /= 1.2
            self.scale(1 / 1.2, 1 / 1.2)
            self.zoom_changed.emit(self.zoom_factor)

    def _on_selection_changed(self):
        # Guard against deleted C++ QGraphicsScene object during cleanup/teardown
        if isdeleted(self.scene_ref):
            return
        try:
            selected = self.scene_ref.selectedItems()
            if selected:
                self.item_selected.emit(selected[0])
            else:
                self.item_selected.emit(None)
        except RuntimeError:
            pass

    def closeEvent(self, event):
        try:
            if hasattr(self, 'scene_ref') and not isdeleted(self.scene_ref):
                self.scene_ref.selectionChanged.disconnect(self._on_selection_changed)
        except Exception:
            pass
        super().closeEvent(event)
