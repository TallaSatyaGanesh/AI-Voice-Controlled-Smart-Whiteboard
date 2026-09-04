"""
Command Parser module to extract optional parameters (color, size, styling) from spoken commands.
"""

import re
from typing import Dict, Any

COLOR_MAP = {
    "red": "#E53935",
    "blue": "#1E88E5",
    "green": "#43A047",
    "yellow": "#FDD835",
    "orange": "#FB8C00",
    "purple": "#8E24AA",
    "cyan": "#00ACC1",
    "pink": "#D81B60",
    "black": "#212121",
    "white": "#FFFFFF",
    "dark": "#263238",
    "gray": "#78909C"
}

SIZE_MAP = {
    "small": 0.7,
    "tiny": 0.5,
    "medium": 1.0,
    "large": 1.4,
    "big": 1.4,
    "huge": 1.8
}

class CommandParser:
    """
    Parses optional styling directives from raw speech strings.
    """

    @staticmethod
    def parse_style(raw_text: str) -> Dict[str, Any]:
        text_lower = raw_text.lower()
        extracted_color = None
        extracted_size = 1.0

        # Check color keywords
        for color_name, hex_val in COLOR_MAP.items():
            if re.search(r'\b' + color_name + r'\b', text_lower):
                extracted_color = hex_val
                break

        # Check size keywords
        for size_name, multiplier in SIZE_MAP.items():
            if re.search(r'\b' + size_name + r'\b', text_lower):
                extracted_size = multiplier
                break

        return {
            "color": extracted_color,
            "scale": extracted_size
        }
