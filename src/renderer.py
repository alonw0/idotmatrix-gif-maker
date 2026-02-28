"""
ASCII to image rendering engine for converting text frames to colored images.
"""

from PIL import Image, ImageDraw, ImageFont
from typing import List
from . import colors


class ASCIIRenderer:
    """Renders ASCII art frames as colored PIL images."""

    def __init__(self,
                 char_width: int = 20,
                 char_height: int = 24,
                 palette: str = 'vibrant'):
        """
        Initialize renderer with character dimensions and color palette.

        Args:
            char_width: Width of each character in pixels
            char_height: Height of each character in pixels
            palette: Color palette name from colors.py ('vibrant', 'neon', or 'sunset')
        """
        self.char_width = char_width
        self.char_height = char_height
        self.palette = palette

        # Try to load a monospace font, fall back to default
        try:
            # Try common monospace fonts
            self.font = ImageFont.truetype("Courier", size=18)
        except:
            try:
                self.font = ImageFont.truetype("/System/Library/Fonts/Courier.dfont", size=18)
            except:
                try:
                    self.font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size=16)
                except:
                    # Fall back to default font
                    self.font = ImageFont.load_default()

    def render_frame(self, frame_lines: List[str]) -> Image.Image:
        """
        Convert ASCII frame to PIL Image with colors.

        Args:
            frame_lines: List of strings, each is one line of ASCII art

        Returns:
            PIL Image object with rendered and colored ASCII art
        """
        # Calculate image dimensions
        max_width = max(len(line) for line in frame_lines)
        height = len(frame_lines)

        img_width = max_width * self.char_width
        img_height = height * self.char_height

        # Get background color from palette
        bg_color = colors.PALETTES[self.palette]['background']

        # Create image
        img = Image.new('RGB', (img_width, img_height), bg_color)
        draw = ImageDraw.Draw(img)

        # Draw each character with its color
        for y, line in enumerate(frame_lines):
            for x, char in enumerate(line):
                if char and char.strip():  # Skip empty/whitespace characters
                    color = colors.get_char_color(char, self.palette)
                    position = (x * self.char_width, y * self.char_height)
                    draw.text(position, char, fill=color, font=self.font)

        return img
