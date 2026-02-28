"""
Color palette definitions and character-to-color mapping for clawd GIF generation.
"""

from typing import Tuple

# RGB color tuple type
ColorRGB = Tuple[int, int, int]

# Define multiple color palettes
PALETTES = {
    'vibrant': {
        'background': (50, 30, 70),      # Dark purple
        'body': (255, 140, 180),         # Bright pink
        'eyes': (20, 20, 20),            # Almost black
        'legs': (255, 255, 255),         # White
        'sparkles': (255, 255, 100),     # Bright yellow
        'default': (200, 200, 255)       # Light blue
    },
    'neon': {
        'background': (10, 0, 20),       # Very dark purple
        'body': (255, 50, 255),          # Hot magenta
        'eyes': (0, 255, 255),           # Cyan
        'legs': (255, 255, 0),           # Yellow
        'sparkles': (0, 255, 0),         # Green
        'default': (255, 100, 255)       # Bright magenta
    },
    'sunset': {
        'background': (40, 30, 60),      # Deep purple-blue
        'body': (203, 116, 86),          # Coral (matching original clawd)
        'eyes': (30, 30, 30),            # Very dark gray
        'legs': (245, 245, 245),         # Off-white
        'sparkles': (255, 200, 50),      # Gold
        'default': (255, 150, 150)       # Light coral
    }
}

# Character to color category mapping
CHARACTER_COLORS = {
    '*': 'sparkles',
    '·': 'sparkles',
    '█': 'body',      # Body and arms
    '■': 'eyes',      # Eyes (black squares)
    '▌': 'legs',      # Legs (lighter color)
    '━': 'eyes',      # Winking eye
}

def get_char_color(char: str, palette_name: str = 'vibrant') -> ColorRGB:
    """
    Get RGB color for a specific character based on the selected palette.

    Args:
        char: The character to get color for
        palette_name: Name of the palette to use ('vibrant', 'neon', or 'sunset')

    Returns:
        RGB tuple (r, g, b) where each value is 0-255
    """
    palette = PALETTES.get(palette_name, PALETTES['vibrant'])
    category = CHARACTER_COLORS.get(char, 'default')
    return palette[category]
