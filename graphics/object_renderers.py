"""
Object Renderers for AI Voice Controlled Smart Whiteboard.
Provides high-quality vector QPainter path drawings for visual objects:
- Laptop
- Phone
- Computer
- House
- Tree
- Car
- Person
- Book
- Map
"""

from PyQt6.QtCore import QRectF, QPointF, Qt
from PyQt6.QtGui import QPainter, QPainterPath, QColor, QPen, QBrush, QFont, QPolygonF

class ObjectRenderer:
    """
    Renders detailed procedural vector illustrations for visual objects onto a QPainter.
    """

    @staticmethod
    def render_object(painter: QPainter, obj_type: str, rect: QRectF, primary_color: QColor = None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        if primary_color is None:
            primary_color = QColor("#3B82F6") # Default vibrant blue theme accent

        w = rect.width()
        h = rect.height()
        x = rect.x()
        y = rect.y()

        obj_type = obj_type.lower()

        if obj_type in ["laptop", "notebook"]:
            ObjectRenderer._draw_laptop(painter, x, y, w, h, primary_color)
        elif obj_type in ["phone", "mobile", "smartphone"]:
            ObjectRenderer._draw_phone(painter, x, y, w, h, primary_color)
        elif obj_type in ["computer", "pc", "desktop"]:
            ObjectRenderer._draw_computer(painter, x, y, w, h, primary_color)
        elif obj_type in ["house", "home", "building"]:
            ObjectRenderer._draw_house(painter, x, y, w, h, primary_color)
        elif obj_type in ["tree", "plant"]:
            ObjectRenderer._draw_tree(painter, x, y, w, h, primary_color)
        elif obj_type in ["car", "automobile", "vehicle"]:
            ObjectRenderer._draw_car(painter, x, y, w, h, primary_color)
        elif obj_type in ["person", "man", "woman", "human", "stick figure"]:
            ObjectRenderer._draw_person(painter, x, y, w, h, primary_color)
        elif obj_type in ["book", "textbook"]:
            ObjectRenderer._draw_book(painter, x, y, w, h, primary_color)
        elif obj_type in ["map", "world map", "location map"]:
            ObjectRenderer._draw_map(painter, x, y, w, h, primary_color)
        else:
            # Fallback generic box with icon text
            ObjectRenderer._draw_fallback(painter, x, y, w, h, obj_type, primary_color)

        painter.restore()

    @staticmethod
    def _draw_laptop(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Laptop Screen Frame
        screen_rect = QRectF(x + w * 0.15, y + h * 0.1, w * 0.7, h * 0.55)
        p.setPen(QPen(QColor("#1E293B"), 3))
        p.setBrush(QBrush(QColor("#0F172A")))
        p.drawRoundedRect(screen_rect, 8, 8)

        # Display Screen Content
        display_rect = QRectF(x + w * 0.18, y + h * 0.14, w * 0.64, h * 0.47)
        p.setBrush(QBrush(color.darker(120)))
        p.drawRect(display_rect)
        
        # Screen logo / code lines representation
        p.setPen(QPen(QColor("#60A5FA"), 2))
        p.drawLine(QPointF(x + w * 0.22, y + h * 0.22), QPointF(x + w * 0.45, y + h * 0.22))
        p.drawLine(QPointF(x + w * 0.22, y + h * 0.30), QPointF(x + w * 0.60, y + h * 0.30))
        p.drawLine(QPointF(x + w * 0.22, y + h * 0.38), QPointF(x + w * 0.50, y + h * 0.38))

        # Laptop Base / Keyboard deck
        base_path = QPainterPath()
        base_path.moveTo(x + w * 0.05, y + h * 0.72)
        base_path.lineTo(x + w * 0.95, y + h * 0.72)
        base_path.lineTo(x + w * 0.92, y + h * 0.85)
        base_path.lineTo(x + w * 0.08, y + h * 0.85)
        base_path.closeSubpath()

        p.setPen(QPen(QColor("#334155"), 2))
        p.setBrush(QBrush(QColor("#64748B")))
        p.drawPath(base_path)

        # Trackpad notch
        pad_rect = QRectF(x + w * 0.42, y + h * 0.75, w * 0.16, h * 0.07)
        p.setBrush(QBrush(QColor("#94A3B8")))
        p.drawRoundedRect(pad_rect, 2, 2)

    @staticmethod
    def _draw_phone(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        body_rect = QRectF(x + w * 0.25, y + h * 0.05, w * 0.5, h * 0.9)
        p.setPen(QPen(QColor("#0F172A"), 3))
        p.setBrush(QBrush(QColor("#1E293B")))
        p.drawRoundedRect(body_rect, 16, 16)

        # Screen
        screen_rect = QRectF(x + w * 0.28, y + h * 0.10, w * 0.44, h * 0.80)
        p.setBrush(QBrush(color))
        p.drawRoundedRect(screen_rect, 10, 10)

        # Dynamic island / camera notch
        p.setBrush(QBrush(QColor("#0F172A")))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(x + w * 0.42, y + h * 0.12, w * 0.16, h * 0.04), 4, 4)

        # App grid icons on phone screen
        colors = ["#EF4444", "#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899"]
        idx = 0
        for r in range(3):
            for c in range(2):
                icon_rect = QRectF(x + w * (0.33 + c * 0.19), y + h * (0.24 + r * 0.15), w * 0.13, h * 0.10)
                p.setBrush(QBrush(QColor(colors[idx % len(colors)])))
                p.drawRoundedRect(icon_rect, 4, 4)
                idx += 1

    @staticmethod
    def _draw_computer(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Monitor Screen
        screen_rect = QRectF(x + w * 0.1, y + h * 0.05, w * 0.8, h * 0.55)
        p.setPen(QPen(QColor("#1E293B"), 3))
        p.setBrush(QBrush(QColor("#0F172A")))
        p.drawRoundedRect(screen_rect, 6, 6)

        # Display area
        p.setBrush(QBrush(color.darker(110)))
        p.drawRect(QRectF(x + w * 0.13, y + h * 0.08, w * 0.74, h * 0.49))

        # Stand Neck & Base
        p.setPen(QPen(QColor("#475569"), 2))
        p.setBrush(QBrush(QColor("#64748B")))
        p.drawRect(QRectF(x + w * 0.44, y + h * 0.60, w * 0.12, h * 0.18))
        p.drawRoundedRect(QRectF(x + w * 0.30, y + h * 0.78, w * 0.40, h * 0.06), 3, 3)

        # Keyboard
        p.drawRoundedRect(QRectF(x + w * 0.20, y + h * 0.87, w * 0.60, h * 0.08), 2, 2)

    @staticmethod
    def _draw_house(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Main Building Wall
        wall_rect = QRectF(x + w * 0.15, y + h * 0.40, w * 0.70, h * 0.52)
        p.setPen(QPen(QColor("#1E293B"), 3))
        p.setBrush(QBrush(QColor("#F8FAFC")))
        p.drawRect(wall_rect)

        # Roof Triangle
        roof_path = QPainterPath()
        roof_path.moveTo(x + w * 0.10, y + h * 0.40)
        roof_path.lineTo(x + w * 0.50, y + h * 0.08)
        roof_path.lineTo(x + w * 0.90, y + h * 0.40)
        roof_path.closeSubpath()
        p.setBrush(QBrush(color))
        p.drawPath(roof_path)

        # Door
        door_rect = QRectF(x + w * 0.42, y + h * 0.62, w * 0.16, h * 0.30)
        p.setBrush(QBrush(QColor("#78350F")))
        p.drawRect(door_rect)
        # Door Knob
        p.setBrush(QBrush(QColor("#F59E0B")))
        p.drawEllipse(QPointF(x + w * 0.54, y + h * 0.77), w * 0.015, w * 0.015)

        # Window Left & Right
        win_left = QRectF(x + w * 0.22, y + h * 0.50, w * 0.15, h * 0.18)
        win_right = QRectF(x + w * 0.63, y + h * 0.50, w * 0.15, h * 0.18)
        p.setBrush(QBrush(QColor("#38BDF8")))
        p.drawRect(win_left)
        p.drawRect(win_right)

        p.setPen(QPen(QColor("#1E293B"), 1))
        p.drawLine(QPointF(x + w * 0.295, y + h * 0.50), QPointF(x + w * 0.295, y + h * 0.68))
        p.drawLine(QPointF(x + w * 0.22, y + h * 0.59), QPointF(x + w * 0.37, y + h * 0.59))
        p.drawLine(QPointF(x + w * 0.705, y + h * 0.50), QPointF(x + w * 0.705, y + h * 0.68))
        p.drawLine(QPointF(x + w * 0.63, y + h * 0.59), QPointF(x + w * 0.78, y + h * 0.59))

    @staticmethod
    def _draw_tree(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Trunk
        trunk_rect = QRectF(x + w * 0.42, y + h * 0.55, w * 0.16, h * 0.40)
        p.setPen(QPen(QColor("#451A03"), 2))
        p.setBrush(QBrush(QColor("#78350F")))
        p.drawRect(trunk_rect)

        # Foliage (Layered circles)
        green_dark = QColor("#15803D")
        green_mid = QColor("#22C55E")
        green_light = QColor("#4ADE80")

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(green_dark))
        p.drawEllipse(QPointF(x + w * 0.50, y + h * 0.40), w * 0.35, h * 0.30)
        p.setBrush(QBrush(green_mid))
        p.drawEllipse(QPointF(x + w * 0.38, y + h * 0.30), w * 0.28, h * 0.26)
        p.drawEllipse(QPointF(x + w * 0.62, y + h * 0.30), w * 0.28, h * 0.26)
        p.setBrush(QBrush(green_light))
        p.drawEllipse(QPointF(x + w * 0.50, y + h * 0.20), w * 0.25, h * 0.22)

    @staticmethod
    def _draw_car(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Body lower chassis
        p.setPen(QPen(QColor("#0F172A"), 3))
        p.setBrush(QBrush(color))
        body_path = QPainterPath()
        body_path.moveTo(x + w * 0.08, y + h * 0.60)
        body_path.lineTo(x + w * 0.22, y + h * 0.35)
        body_path.lineTo(x + w * 0.68, y + h * 0.35)
        body_path.lineTo(x + w * 0.88, y + h * 0.50)
        body_path.lineTo(x + w * 0.95, y + h * 0.60)
        body_path.lineTo(x + w * 0.95, y + h * 0.75)
        body_path.lineTo(x + w * 0.05, y + h * 0.75)
        body_path.closeSubpath()
        p.drawPath(body_path)

        # Windows
        win_path = QPainterPath()
        win_path.moveTo(x + w * 0.26, y + h * 0.39)
        win_path.lineTo(x + w * 0.46, y + h * 0.39)
        win_path.lineTo(x + w * 0.46, y + h * 0.55)
        win_path.lineTo(x + w * 0.20, y + h * 0.55)
        win_path.closeSubpath()

        win_path2 = QPainterPath()
        win_path2.moveTo(x + w * 0.50, y + h * 0.39)
        win_path2.lineTo(x + w * 0.65, y + h * 0.39)
        win_path2.lineTo(x + w * 0.80, y + h * 0.55)
        win_path2.lineTo(x + w * 0.50, y + h * 0.55)
        win_path2.closeSubpath()

        p.setBrush(QBrush(QColor("#BAE6FD")))
        p.drawPath(win_path)
        p.drawPath(win_path2)

        # Wheels
        wheel_radius = w * 0.10
        p.setBrush(QBrush(QColor("#1E293B")))
        p.setPen(QPen(QColor("#64748B"), 3))
        p.drawEllipse(QPointF(x + w * 0.25, y + h * 0.78), wheel_radius, wheel_radius)
        p.drawEllipse(QPointF(x + w * 0.75, y + h * 0.78), wheel_radius, wheel_radius)

        # Wheel Rims
        p.setBrush(QBrush(QColor("#CBD5E1")))
        p.drawEllipse(QPointF(x + w * 0.25, y + h * 0.78), wheel_radius * 0.4, wheel_radius * 0.4)
        p.drawEllipse(QPointF(x + w * 0.75, y + h * 0.78), wheel_radius * 0.4, wheel_radius * 0.4)

    @staticmethod
    def _draw_person(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        p.setPen(QPen(color, 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))

        # Head
        head_radius = w * 0.14
        p.setBrush(QBrush(color.lighter(130)))
        p.drawEllipse(QPointF(x + w * 0.50, y + h * 0.20), head_radius, head_radius)

        # Torso / Body
        p.drawLine(QPointF(x + w * 0.50, y + h * 0.34), QPointF(x + w * 0.50, y + h * 0.65))

        # Arms
        p.drawLine(QPointF(x + w * 0.25, y + h * 0.48), QPointF(x + w * 0.50, y + h * 0.40))
        p.drawLine(QPointF(x + w * 0.50, y + h * 0.40), QPointF(x + w * 0.75, y + h * 0.48))

        # Legs
        p.drawLine(QPointF(x + w * 0.50, y + h * 0.65), QPointF(x + w * 0.32, y + h * 0.90))
        p.drawLine(QPointF(x + w * 0.50, y + h * 0.65), QPointF(x + w * 0.68, y + h * 0.90))

    @staticmethod
    def _draw_book(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Open Book Pages (Left and Right curves)
        p.setPen(QPen(QColor("#1E293B"), 2))
        
        # Book Cover base
        cover_path = QPainterPath()
        cover_path.moveTo(x + w * 0.08, y + h * 0.25)
        cover_path.lineTo(x + w * 0.08, y + h * 0.85)
        cover_path.quadTo(QPointF(x + w * 0.30, y + h * 0.92), QPointF(x + w * 0.50, y + h * 0.82))
        cover_path.quadTo(QPointF(x + w * 0.70, y + h * 0.92), QPointF(x + w * 0.92, y + h * 0.85))
        cover_path.lineTo(x + w * 0.92, y + h * 0.25)
        cover_path.quadTo(QPointF(x + w * 0.70, y + h * 0.32), QPointF(x + w * 0.50, y + h * 0.22))
        cover_path.quadTo(QPointF(x + w * 0.30, y + h * 0.32), QPointF(x + w * 0.08, y + h * 0.25))
        p.setBrush(QBrush(color))
        p.drawPath(cover_path)

        # White Pages inside
        pages_path = QPainterPath()
        pages_path.moveTo(x + w * 0.12, y + h * 0.22)
        pages_path.quadTo(QPointF(x + w * 0.30, y + h * 0.28), QPointF(x + w * 0.49, y + h * 0.20))
        pages_path.lineTo(x + w * 0.49, y + h * 0.78)
        pages_path.quadTo(QPointF(x + w * 0.30, y + h * 0.86), QPointF(x + w * 0.12, y + h * 0.78))
        pages_path.closeSubpath()

        pages_path2 = QPainterPath()
        pages_path2.moveTo(x + w * 0.51, y + h * 0.20)
        pages_path2.quadTo(QPointF(x + w * 0.70, y + h * 0.28), QPointF(x + w * 0.88, y + h * 0.22))
        pages_path2.lineTo(x + w * 0.88, y + h * 0.78)
        pages_path2.quadTo(QPointF(x + w * 0.70, y + h * 0.86), QPointF(x + w * 0.51, y + h * 0.78))
        pages_path2.closeSubpath()

        p.setBrush(QBrush(QColor("#FFFFFF")))
        p.drawPath(pages_path)
        p.drawPath(pages_path2)

        # Text line details on left page
        p.setPen(QPen(QColor("#94A3B8"), 2))
        p.drawLine(QPointF(x + w * 0.18, y + h * 0.35), QPointF(x + w * 0.43, y + h * 0.37))
        p.drawLine(QPointF(x + w * 0.18, y + h * 0.45), QPointF(x + w * 0.43, y + h * 0.47))
        p.drawLine(QPointF(x + w * 0.18, y + h * 0.55), QPointF(x + w * 0.43, y + h * 0.57))

        # Text line details on right page
        p.drawLine(QPointF(x + w * 0.57, y + h * 0.37), QPointF(x + w * 0.82, y + h * 0.35))
        p.drawLine(QPointF(x + w * 0.57, y + h * 0.47), QPointF(x + w * 0.82, y + h * 0.45))
        p.drawLine(QPointF(x + w * 0.57, y + h * 0.57), QPointF(x + w * 0.82, y + h * 0.55))

        # Red Bookmark ribbon
        ribbon = QPainterPath()
        ribbon.moveTo(x + w * 0.49, y + h * 0.20)
        ribbon.lineTo(x + w * 0.53, y + h * 0.70)
        ribbon.lineTo(x + w * 0.51, y + h * 0.67)
        ribbon.lineTo(x + w * 0.49, y + h * 0.70)
        ribbon.closeSubpath()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor("#EF4444")))
        p.drawPath(ribbon)

    @staticmethod
    def _draw_map(p: QPainter, x: float, y: float, w: float, h: float, color: QColor):
        # Folded Paper Map background
        p.setPen(QPen(QColor("#1E293B"), 2))
        
        # 3 Folded map panels (Z-fold parchment)
        p1 = QPolygonF([
            QPointF(x + w * 0.10, y + h * 0.15),
            QPointF(x + w * 0.36, y + h * 0.20),
            QPointF(x + w * 0.36, y + h * 0.85),
            QPointF(x + w * 0.10, y + h * 0.80)
        ])
        p2 = QPolygonF([
            QPointF(x + w * 0.36, y + h * 0.20),
            QPointF(x + w * 0.64, y + h * 0.15),
            QPointF(x + w * 0.64, y + h * 0.80),
            QPointF(x + w * 0.36, y + h * 0.85)
        ])
        p3 = QPolygonF([
            QPointF(x + w * 0.64, y + h * 0.15),
            QPointF(x + w * 0.90, y + h * 0.20),
            QPointF(x + w * 0.90, y + h * 0.85),
            QPointF(x + w * 0.64, y + h * 0.80)
        ])

        p.setBrush(QBrush(QColor("#FEF3C7")))
        p.drawPolygon(p1)
        p.setBrush(QBrush(QColor("#FDE68A")))
        p.drawPolygon(p2)
        p.setBrush(QBrush(QColor("#FEF3C7")))
        p.drawPolygon(p3)

        # Topographic river / road contour paths
        p.setPen(QPen(QColor("#3B82F6"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        river = QPainterPath()
        river.moveTo(x + w * 0.15, y + h * 0.30)
        river.quadTo(QPointF(x + w * 0.40, y + h * 0.45), QPointF(x + w * 0.60, y + h * 0.35))
        river.quadTo(QPointF(x + w * 0.75, y + h * 0.25), QPointF(x + w * 0.85, y + h * 0.60))
        p.drawPath(river)

        p.setPen(QPen(QColor("#F59E0B"), 2, Qt.PenStyle.DashLine))
        road = QPainterPath()
        road.moveTo(x + w * 0.25, y + h * 0.75)
        road.lineTo(x + w * 0.50, y + h * 0.50)
        road.lineTo(x + w * 0.78, y + h * 0.70)
        p.drawPath(road)

        # Red Location Pin Marker on map center
        pin_center = QPointF(x + w * 0.50, y + h * 0.45)
        pin_path = QPainterPath()
        pin_path.moveTo(pin_center)
        pin_path.cubicTo(
            QPointF(x + w * 0.43, y + h * 0.35),
            QPointF(x + w * 0.43, y + h * 0.25),
            QPointF(x + w * 0.50, y + h * 0.25)
        )
        pin_path.cubicTo(
            QPointF(x + w * 0.57, y + h * 0.25),
            QPointF(x + w * 0.57, y + h * 0.35),
            pin_center
        )
        pin_path.closeSubpath()

        p.setPen(QPen(QColor("#991B1B"), 2))
        p.setBrush(QBrush(QColor("#EF4444")))
        p.drawPath(pin_path)

        # Pin inner white dot
        p.setBrush(QBrush(QColor("#FFFFFF")))
        p.drawEllipse(QPointF(x + w * 0.50, y + h * 0.30), w * 0.025, w * 0.025)

    @staticmethod
    def _draw_fallback(p: QPainter, x: float, y: float, w: float, h: float, label: str, color: QColor):
        p.setPen(QPen(color.darker(), 3))
        p.setBrush(QBrush(color.lighter(160)))
        p.drawRoundedRect(QRectF(x, y, w, h), 10, 10)
        p.setPen(QPen(QColor("#0F172A")))
        p.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        p.drawText(QRectF(x, y, w, h), Qt.AlignmentFlag.AlignCenter, label.capitalize())
