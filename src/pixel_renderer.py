"""
Pixel grid rendering for creating images from color arrays.
Converts 16x16 hex color grids to PIL Images for export.
"""

from PIL import Image


class PixelRenderer:
    """Renders 16x16 pixel grids as PIL Images."""

    def __init__(self, grid_size=16):
        """
        Initialize pixel renderer.

        Args:
            grid_size: Size of the grid (default: 16 for 16x16)
        """
        self.grid_size = grid_size

    def create_image_from_grid(self, pixels, scale=1):
        """
        Create PIL Image from pixel grid data.

        Args:
            pixels: 2D array of hex color strings (e.g., "#FF0000")
            scale: Upscale factor (1 = 16x16, 2 = 32x32, etc.)

        Returns:
            PIL Image object
        """
        height = len(pixels)
        width = len(pixels[0]) if height > 0 else 0

        img_width = width * scale
        img_height = height * scale

        img = Image.new('RGB', (img_width, img_height))

        for y in range(height):
            for x in range(width):
                hex_color = pixels[y][x]
                rgb = self.hex_to_rgb(hex_color)

                # Fill pixel (or scaled block if scale > 1)
                for dy in range(scale):
                    for dx in range(scale):
                        img.putpixel(
                            (x * scale + dx, y * scale + dy),
                            rgb
                        )

        return img

    def hex_to_rgb(self, hex_color):
        """
        Convert hex color string to RGB tuple.

        Args:
            hex_color: String like '#FF0000' or 'FF0000'

        Returns:
            (r, g, b) tuple with values 0-255
        """
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def create_gif_from_frames(self, frames, duration=200, loop=0):
        """
        Create animated GIF from multiple frame grids.

        Args:
            frames: List of grid data objects, each with 'pixels' key
            duration: Milliseconds per frame (default: 200ms)
            loop: Number of loops (0 = infinite, default: 0)

        Returns:
            List of PIL Image objects ready for GIF save
        """
        images = []
        for frame in frames:
            img = self.create_image_from_grid(frame['pixels'])
            images.append(img)

        return images
