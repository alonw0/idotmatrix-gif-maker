"""
GIF generation orchestrator that combines frames and creates animated GIFs.
"""

from PIL import Image
from typing import List
from . import renderer
from . import frames


class GIFGenerator:
    """Generates animated GIFs from ASCII art frames."""

    def __init__(self, palette: str = 'vibrant'):
        """
        Initialize GIF generator with color palette.

        Args:
            palette: Color palette name from colors.py ('vibrant', 'neon', or 'sunset')
        """
        self.renderer = renderer.ASCIIRenderer(palette=palette)

    def generate(self,
                 output_path: str,
                 frame_duration: int = 200,
                 loop: int = 0) -> None:
        """
        Generate animated GIF from frame data.

        Args:
            output_path: Where to save the GIF file
            frame_duration: Milliseconds per frame (200 = 0.2 seconds = 5 FPS)
            loop: 0 = infinite loop, N = loop N times
        """
        # Render all frames to PIL Images
        images = []
        for frame_data in frames.ALL_FRAMES:
            img = self.renderer.render_frame(frame_data)
            images.append(img)

        # Save as animated GIF
        images[0].save(
            output_path,
            save_all=True,
            append_images=images[1:],
            duration=frame_duration,
            loop=loop,
            optimize=True
        )

        print(f"GIF saved to: {output_path}")
        print(f"  Frames: {len(images)}")
        print(f"  Frame duration: {frame_duration}ms")
        print(f"  Total loop duration: {len(images) * frame_duration}ms")
