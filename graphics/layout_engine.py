"""
Smart Layout Engine for AI Voice Controlled Smart Whiteboard.
Calculates optimal canvas positions for text blocks, shapes, and objects to prevent visual overlap.
"""

from typing import List, Tuple
from PyQt6.QtCore import QRectF, QPointF
from PyQt6.QtWidgets import QGraphicsScene

class SmartLayoutEngine:
    """
    Grid-flow spatial manager that detects collision boxes and computes clear placement slots.
    """
    def __init__(self, scene: QGraphicsScene, start_x: float = 60, start_y: float = 60, padding: float = 30):
        self.scene = scene
        self.start_x = start_x
        self.start_y = start_y
        self.padding = padding
        self.max_row_width = 1200 # wrap to new line after this width

    def get_next_position(self, item_w: float, item_h: float) -> QPointF:
        """
        Finds the next optimal (x, y) coordinate that does not intersect any existing items.
        """
        existing_items = self.scene.items()
        
        if not existing_items:
            return QPointF(self.start_x, self.start_y)

        # Collect bounding rects in scene coordinates
        occupied_rects: List[QRectF] = []
        for item in existing_items:
            if item.isVisible():
                scene_rect = item.mapRectToScene(item.boundingRect())
                occupied_rects.append(scene_rect)

        if not occupied_rects:
            return QPointF(self.start_x, self.start_y)

        # Scan candidate positions starting top-left down to bottom-right
        candidate_x = self.start_x
        candidate_y = self.start_y
        
        # Determine highest y extent of existing layout to iterate in structured rows
        max_y = max((r.bottom() for r in occupied_rects), default=self.start_y)

        step_x = 40
        step_y = 40

        curr_y = self.start_y
        while curr_y <= max_y + item_h + self.padding:
            curr_x = self.start_x
            while curr_x <= self.start_x + self.max_row_width:
                candidate_rect = QRectF(curr_x, curr_y, item_w, item_h)
                
                # Check collision with all occupied rects (with padding)
                has_collision = False
                for r in occupied_rects:
                    padded_r = r.adjusted(-self.padding, -self.padding, self.padding, self.padding)
                    if candidate_rect.intersects(padded_r):
                        has_collision = True
                        break

                if not has_collision:
                    return QPointF(curr_x, curr_y)

                curr_x += step_x
            curr_y += step_y

        # If all candidate spots in existing bounds collided, place cleanly at the bottom
        return QPointF(self.start_x, max_y + self.padding)
