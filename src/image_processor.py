"""
Image processing utilities for importing and resizing images to 16x16.
Handles image upload, conversion, and formatting for the iDotMatrix device.
"""

from PIL import Image
import io


class ImageProcessor:
    """Handles image import and conversion to 16x16 pixel grid."""

    def __init__(self, target_size=(16, 16)):
        """
        Initialize image processor.

        Args:
            target_size: Target dimensions for resized images (default: 16x16)
        """
        self.target_size = target_size

    def load_image(self, file_or_path):
        """
        Load image from file upload or path.

        Args:
            file_or_path: FileStorage object from Flask or file path string

        Returns:
            PIL Image object in RGB mode
        """
        if hasattr(file_or_path, 'read'):
            # FileStorage object from Flask
            img = Image.open(file_or_path)
        else:
            # File path string
            img = Image.open(file_or_path)

        # Convert to RGB (remove alpha channel for solid colors only)
        return img.convert('RGB')

    def resize_to_target(self, img):
        """
        Resize image to target size using high-quality downsampling.

        Args:
            img: PIL Image object

        Returns:
            PIL Image object resized to target_size
        """
        # Ensure RGB mode
        if img.mode != 'RGB':
            img = img.convert('RGB')

        # Use LANCZOS for high-quality downsampling
        return img.resize(self.target_size, Image.Resampling.LANCZOS)

    def resize_to_16x16(self, img):
        """Legacy method for backward compatibility."""
        return self.resize_to_target(img)

    def image_to_hex_array(self, img):
        """
        Convert PIL Image to 2D array of hex color strings.

        Args:
            img: PIL Image object

        Returns:
            Nested list with hex color strings (e.g., "#FF0000")
        """
        width, height = img.size
        pixels = []

        for y in range(height):
            row = []
            for x in range(width):
                r, g, b = img.getpixel((x, y))
                hex_color = f'#{r:02x}{g:02x}{b:02x}'
                row.append(hex_color)
            pixels.append(row)

        return pixels

    def hex_array_to_image(self, pixels):
        """
        Convert 2D hex color array to PIL Image.

        Args:
            pixels: 2D array of hex color strings (e.g., "#FF0000")

        Returns:
            PIL Image object
        """
        height = len(pixels)
        width = len(pixels[0]) if height > 0 else 0

        img = Image.new('RGB', (width, height))

        for y in range(height):
            for x in range(width):
                hex_color = pixels[y][x]
                # Convert hex to RGB tuple
                rgb = self.hex_to_rgb(hex_color)
                img.putpixel((x, y), rgb)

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

    def process_upload(self, file):
        """
        Complete processing pipeline for uploaded image.
        Convenience method that combines load, resize, and convert.

        Args:
            file: FileStorage object from Flask request.files

        Returns:
            Array of hex color strings sized to target_size
        """
        img = self.load_image(file)
        img_resized = self.resize_to_target(img)
        return self.image_to_hex_array(img_resized)

    def prepare_for_idotmatrix(self, pil_image, target_size=16):
        """
        Prepare PIL Image for iDotMatrix device transmission.
        Ensures correct size (16x16 or 32x32) and RGB color mode.

        Args:
            pil_image: PIL Image object to prepare
            target_size: Target size in pixels (16 or 32, default 16)

        Returns:
            PIL Image object ready for device (RGB mode, correct size)

        Raises:
            ValueError: If target_size is not 16 or 32
        """
        if target_size not in [16, 32]:
            raise ValueError(f"target_size must be 16 or 32, got {target_size}")

        # Ensure RGB mode (no alpha channel)
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')

        # Resize if needed
        if pil_image.size != (target_size, target_size):
            pil_image = pil_image.resize(
                (target_size, target_size),
                Image.Resampling.LANCZOS
            )

        return pil_image
