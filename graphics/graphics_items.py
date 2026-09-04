"""
Custom QGraphicsItems for AI Voice Controlled Smart Whiteboard:
- SmartTextItem (formatted text notes/cards)
- SmartShapeItem (squares, circles, triangles, arrows, etc.)
- SmartObjectItem (vector objects like laptop, house, car, tree, etc.)
"""

import math
from PyQt6.QtCore import QRectF, QPointF, Qt
from PyQt6.QtGui import (
    QPainter, QPainterPath, QColor, QPen, QBrush, QFont,
    QFontMetrics, QPolygonF
)
from PyQt6.QtWidgets import (
    QGraphicsItem, QGraphicsObject, QStyleOptionGraphicsItem, QWidget
)

from graphics.object_renderers import ObjectRenderer

class BaseWhiteboardItem(QGraphicsObject):
    """
    Base class for interactive whiteboard graphics items.
    Provides selection highlights, dragging, and hover effects.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self.is_hovered = False

    def hoverEnterEvent(self, event):
        self.is_hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.is_hovered = False
        self.update()
        super().hoverLeaveEvent(event)


class SmartTextItem(BaseWhiteboardItem):
    """
    Text block item representing recognized educational speech/sentences.
    Appears as a clean modern card on the whiteboard canvas.
    Automatically resizes height and width based on text content with full word wrapping.
    """
    def __init__(self, text: str, font_size: int = 14, card_color: str = "#FFFFFF", text_color: str = "#1E293B", parent=None):
        super().__init__(parent)
        self.text = text
        self.font = QFont("Inter", font_size, QFont.Weight.Medium)
        if not self.font.exactMatch():
            self.font = QFont("Segoe UI", font_size, QFont.Weight.Medium)
            
        self.card_color = QColor(card_color)
        self.text_color = QColor(text_color)
        self.padding = 16
        self.max_width = 520

        # Calculate bounding rect based on wrapped text length
        self._recalculate_bounds()

    def set_text(self, text: str):
        self.text = text
        self._recalculate_bounds()
        self.update()

    def _recalculate_bounds(self):
        self.prepareGeometryChange()
        fm = QFontMetrics(self.font)
        
        # Calculate raw un-wrapped width
        if hasattr(fm, 'horizontalAdvance'):
            raw_width = fm.horizontalAdvance(self.text)
        else:
            raw_width = fm.width(self.text)

        # Dynamic inner width selection based on content length
        desired_inner_w = min(self.max_width - self.padding * 2, max(240, raw_width + 10))
        
        # Determine exact height needed for word wrapping
        text_rect = fm.boundingRect(
            0, 0, desired_inner_w, 10000,
            Qt.TextFlag.TextWordWrap, self.text
        )
        
        w = max(260.0, float(text_rect.width() + self.padding * 2 + 24))
        h = max(64.0, float(text_rect.height() + self.padding * 2 + 16))
        self._rect = QRectF(0, 0, w, h)

    def boundingRect(self) -> QRectF:
        return self._rect.adjusted(-6, -6, 6, 6)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        # Background Card
        p_path = QPainterPath()
        p_path.addRoundedRect(self._rect, 10, 10)

        # Card Shadow
        shadow_rect = self._rect.translated(2, 3)
        shadow_path = QPainterPath()
        shadow_path.addRoundedRect(shadow_rect, 10, 10)
        painter.fillPath(shadow_path, QColor(0, 0, 0, 25))

        # Card Fill
        painter.fillPath(p_path, QBrush(self.card_color))

        # Selection or Hover Border
        if self.isSelected():
            painter.setPen(QPen(QColor("#3B82F6"), 2, Qt.PenStyle.DashLine))
        elif self.is_hovered:
            painter.setPen(QPen(QColor("#93C5FD"), 2))
        else:
            painter.setPen(QPen(QColor("#E2E8F0"), 1.5))
        painter.drawPath(p_path)

        # Left indicator accent bar
        accent_bar = QRectF(self._rect.x(), self._rect.y() + 8, 4, max(12.0, self._rect.height() - 16))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#3B82F6")))
        painter.drawRoundedRect(accent_bar, 2, 2)

        # Draw wrapped text starting cleanly from top padding
        painter.setPen(QPen(self.text_color))
        painter.setFont(self.font)
        text_target = self._rect.adjusted(self.padding + 8, self.padding + 8, -self.padding - 4, -self.padding - 8)
        painter.drawText(
            text_target,
            Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
            self.text
        )

        painter.restore()


class SmartShapeItem(BaseWhiteboardItem):
    """
    Renders standard geometric shapes: square, rectangle, circle, triangle, line, arrow, star, hexagon.
    """
    def __init__(self, shape_type: str, width: float = 120, height: float = 120, color: str = "#2563EB", parent=None):
        super().__init__(parent)
        self.shape_type = shape_type.lower()
        self.width = width
        self.height = height
        self.color = QColor(color)
        self.stroke_color = self.color.darker(130)
        self.fill_color = QColor(color)
        self.fill_color.setAlpha(40) # semi-transparent fill

    def boundingRect(self) -> QRectF:
        return QRectF(0, 0, self.width, self.height).adjusted(-6, -6, 6, 6)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        rect = QRectF(0, 0, self.width, self.height)
        
        # Pen setup
        pen_width = 3
        if self.isSelected():
            pen = QPen(QColor("#3B82F6"), pen_width + 1, Qt.PenStyle.DashLine)
        elif self.is_hovered:
            pen = QPen(QColor("#60A5FA"), pen_width + 1)
        else:
            pen = QPen(self.stroke_color, pen_width)
            
        painter.setPen(pen)
        painter.setBrush(QBrush(self.fill_color))

        st = self.shape_type
        if st in ["square", "rectangle"]:
            painter.drawRoundedRect(rect, 8, 8)

        elif st in ["circle", "oval"]:
            painter.drawEllipse(rect)

        elif st == "triangle":
            path = QPainterPath()
            path.moveTo(rect.width() / 2, 0)
            path.lineTo(rect.width(), rect.height())
            path.lineTo(0, rect.height())
            path.closeSubpath()
            painter.drawPath(path)

        elif st == "line":
            painter.setPen(QPen(self.stroke_color, 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(QPointF(0, rect.height() / 2), QPointF(rect.width(), rect.height() / 2))

        elif st == "arrow":
            painter.setPen(QPen(self.stroke_color, 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            y_mid = rect.height() / 2
            painter.drawLine(QPointF(0, y_mid), QPointF(rect.width() - 15, y_mid))
            
            # Arrow head
            arrow_head = QPolygonF([
                QPointF(rect.width(), y_mid),
                QPointF(rect.width() - 20, y_mid - 12),
                QPointF(rect.width() - 20, y_mid + 12)
            ])
            painter.setBrush(QBrush(self.stroke_color))
            painter.drawPolygon(arrow_head)

        elif st == "star":
            path = QPainterPath()
            cx, cy = rect.width() / 2, rect.height() / 2
            r_outer = min(rect.width(), rect.height()) / 2
            r_inner = r_outer * 0.4
            points = []
            for i in range(10):
                r = r_outer if i % 2 == 0 else r_inner
                angle = i * math.pi / 5 - math.pi / 2
                points.append(QPointF(cx + r * math.cos(angle), cy + r * math.sin(angle)))
            path.moveTo(points[0])
            for pt in points[1:]:
                path.lineTo(pt)
            path.closeSubpath()
            painter.drawPath(path)

        else:
            # Fallback polygon shape (hexagon)
            painter.drawRoundedRect(rect, 6, 6)

        painter.restore()


class SmartObjectItem(BaseWhiteboardItem):
    """
    Renders visual objects (laptop, phone, computer, house, tree, car, person, book).
    """
    def __init__(self, object_type: str, width: float = 140, height: float = 140, color: str = "#3B82F6", parent=None):
        super().__init__(parent)
        self.object_type = object_type
        self.width = width
        self.height = height
        self.color = QColor(color)

    def boundingRect(self) -> QRectF:
        return QRectF(0, 0, self.width, self.height).adjusted(-6, -6, 6, 6)

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget = None):
        painter.save()
        rect = QRectF(0, 0, self.width, self.height)

        # Selection or hover outline box
        if self.isSelected():
            painter.setPen(QPen(QColor("#3B82F6"), 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect, 8, 8)
        elif self.is_hovered:
            painter.setPen(QPen(QColor("#93C5FD"), 1.5, Qt.PenStyle.DotLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect, 8, 8)

        # Render procedural object vector
        ObjectRenderer.render_object(painter, self.object_type, rect, self.color)

        painter.restore()
