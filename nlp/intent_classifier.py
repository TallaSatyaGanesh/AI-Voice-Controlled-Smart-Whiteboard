"""
Intent Classifier Module for AI Voice Controlled Smart Whiteboard.
Routes spoken phrases into four distinct action categories:
- CONTROL (Clear board, undo, redo, save, new page, etc.)
- SHAPE (Square, rectangle, circle, triangle, line, arrow, star, etc.)
- OBJECT (Laptop, phone, computer, house, tree, car, person, book, map, etc.)
- TEXT (Normal educational notes, definitions, explanations)
"""

import re
from typing import Dict, Any, Tuple

class IntentCategory:
    CONTROL = "CONTROL"
    SHAPE = "SHAPE"
    OBJECT = "OBJECT"
    TEXT = "TEXT"

class IntentClassifier:
    """
    Intelligent routing engine to classify spoken sentences into whiteboard intents.
    """

    CONTROL_MAPPINGS = {
        r"\b(clear|wipe|clean|reset)\s+(board|canvas|screen|whiteboard)\b": "CLEAR_BOARD",
        r"\bclear\b": "CLEAR_BOARD",
        r"\bundo\b": "UNDO",
        r"\bredo\b": "REDO",
        r"\b(save|export|download)\s+(board|canvas|whiteboard|file|image)?\b": "SAVE_BOARD",
        r"\b(new|create|add)\s+page\b": "NEW_PAGE",
        r"\bnext\s+page\b": "NEXT_PAGE",
        r"\bprevious\s+page\b": "PREVIOUS_PAGE",
        r"\bzoom\s+in\b": "ZOOM_IN",
        r"\bzoom\s+out\b": "ZOOM_OUT",
        r"\breset\s+zoom\b": "RESET_ZOOM",
    }

    SHAPES = {
        "square": "square",
        "rectangle": "rectangle",
        "circle": "circle",
        "oval": "circle",
        "triangle": "triangle",
        "line": "line",
        "straight line": "line",
        "arrow": "arrow",
        "star": "star",
        "hexagon": "hexagon",
        "diamond": "diamond"
    }

    OBJECTS = {
        "laptop": "laptop",
        "notebook": "laptop",
        "phone": "phone",
        "mobile": "phone",
        "smartphone": "phone",
        "computer": "computer",
        "pc": "computer",
        "desktop": "computer",
        "house": "house",
        "home": "house",
        "building": "house",
        "tree": "tree",
        "plant": "tree",
        "car": "car",
        "automobile": "car",
        "vehicle": "car",
        "person": "person",
        "man": "person",
        "woman": "person",
        "human": "person",
        "user": "person",
        "stick figure": "person",
        "book": "book",
        "textbook": "book",
        "map": "map",
        "world map": "map",
        "location map": "map",
    }

    def __init__(self):
        pass

    def classify(self, raw_text: str) -> Dict[str, Any]:
        """
        Main routing logic.
        Analyzes raw speech text and returns intent metadata.
        """
        text = raw_text.strip().lower()
        cleaned_text = re.sub(r'[^\w\s]', '', text).strip()

        if not text:
            res = {"category": IntentCategory.TEXT, "action": None, "payload": "", "raw": raw_text}
            return res

        # 1. Check for Control Commands
        for pattern, action_name in self.CONTROL_MAPPINGS.items():
            if re.search(pattern, cleaned_text):
                res = {
                    "category": IntentCategory.CONTROL,
                    "action": action_name,
                    "payload": action_name,
                    "raw": raw_text
                }
                print(f"[ROUTER] command detected: category={res['category']}, action={res['action']}, payload={res['payload']}")
                return res

        # 2. Check for Drawing command patterns (flexible prefix matching)
        draw_match = re.match(
            r"^(?:can\s+you\s+|please\s+)?(?:draw|make|create|add|insert|show|put|display|render|place)\s+(?:a|an|the|some|my)?\s*(.+)$",
            cleaned_text
        )
        
        target_item = cleaned_text
        is_explicit_draw_command = False
        if draw_match:
            target_item = draw_match.group(1).strip()
            is_explicit_draw_command = True

        # Exact / Direct Shape Match
        for shape_key, shape_val in self.SHAPES.items():
            if target_item == shape_key or (is_explicit_draw_command and shape_key in target_item.split()):
                res = {
                    "category": IntentCategory.SHAPE,
                    "action": "DRAW_SHAPE",
                    "payload": shape_val,
                    "raw": raw_text
                }
                print(f"[ROUTER] command detected: category={res['category']}, action={res['action']}, payload={res['payload']}")
                return res

        # Exact / Direct Object Match
        for obj_key, obj_val in self.OBJECTS.items():
            if target_item == obj_key or (is_explicit_draw_command and obj_key in target_item.split()):
                res = {
                    "category": IntentCategory.OBJECT,
                    "action": "DRAW_OBJECT",
                    "payload": obj_val,
                    "raw": raw_text
                }
                print(f"[ROUTER] command detected: category={res['category']}, action={res['action']}, payload={res['payload']}")
                return res

        # If explicit draw command, check if target contains shape or object word anywhere in short command phrase (<= 5 words)
        words = cleaned_text.split()
        if is_explicit_draw_command or len(words) <= 5:
            for shape_key, shape_val in self.SHAPES.items():
                if shape_key in words:
                    res = {
                        "category": IntentCategory.SHAPE,
                        "action": "DRAW_SHAPE",
                        "payload": shape_val,
                        "raw": raw_text
                    }
                    print(f"[ROUTER] command detected: category={res['category']}, action={res['action']}, payload={res['payload']}")
                    return res
            for obj_key, obj_val in self.OBJECTS.items():
                if obj_key in words:
                    res = {
                        "category": IntentCategory.OBJECT,
                        "action": "DRAW_OBJECT",
                        "payload": obj_val,
                        "raw": raw_text
                    }
                    print(f"[ROUTER] command detected: category={res['category']}, action={res['action']}, payload={res['payload']}")
                    return res

        # 3. Default: Normal Text/Content Mode
        res = {
            "category": IntentCategory.TEXT,
            "action": "WRITE_TEXT",
            "payload": raw_text.strip(),
            "raw": raw_text
        }
        print(f"[ROUTER] command detected: category={res['category']}, action={res['action']}, payload='{res['payload'][:40]}...'")
        return res
