"""
History Manager module for Undo/Redo stack on AI Voice Controlled Smart Whiteboard.
Uses standard Command Pattern.
"""

from typing import List
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsScene

class Command:
    def execute(self):
        raise NotImplementedError
    def undo(self):
        raise NotImplementedError


class AddItemCommand(Command):
    """
    Command to add an item to the canvas.
    """
    def __init__(self, scene: QGraphicsScene, item: QGraphicsItem):
        self.scene = scene
        self.item = item

    def execute(self):
        if self.item.scene() != self.scene:
            self.scene.addItem(self.item)
        self.item.setVisible(True)

    def undo(self):
        if self.item.scene() == self.scene:
            self.scene.removeItem(self.item)


class ClearBoardCommand(Command):
    """
    Command to clear all items from canvas.
    """
    def __init__(self, scene: QGraphicsScene):
        self.scene = scene
        self.removed_items: List[QGraphicsItem] = []

    def execute(self):
        self.removed_items = list(self.scene.items())
        for item in self.removed_items:
            self.scene.removeItem(item)

    def undo(self):
        for item in self.removed_items:
            self.scene.addItem(item)


class HistoryManager:
    """
    Manages undo and redo stacks for whiteboard actions.
    """
    def __init__(self, max_history: int = 50):
        self.undo_stack: List[Command] = []
        self.redo_stack: List[Command] = []
        self.max_history = max_history

    def push_and_execute(self, command: Command):
        command.execute()
        self.undo_stack.append(command)
        self.redo_stack.clear()
        if len(self.undo_stack) > self.max_history:
            self.undo_stack.pop(0)

    def undo(self) -> bool:
        if not self.undo_stack:
            return False
        cmd = self.undo_stack.pop()
        cmd.undo()
        self.redo_stack.append(cmd)
        return True

    def redo(self) -> bool:
        if not self.redo_stack:
            return False
        cmd = self.redo_stack.pop()
        cmd.execute()
        self.undo_stack.append(cmd)
        return True

    def can_undo(self) -> bool:
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self.redo_stack) > 0

    def clear(self):
        self.undo_stack.clear()
        self.redo_stack.clear()
