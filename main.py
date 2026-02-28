#!/usr/bin/env python3
"""
Clawd Dancing GIF Generator

Generates colorful animated ASCII GIFs of the clawd mascot dancing.
Creates three different color palette variations.
"""

import os
from src.gif_generator import GIFGenerator


def main():
    """Main entry point for generating dancing clawd GIFs."""
    print("🎬 Clawd Dancing GIF Generator")
    print("=" * 50)
    print()

    # Create output directory if it doesn't exist
    os.makedirs('output', exist_ok=True)

    # Generate GIFs with different palettes
    palettes = ['vibrant', 'neon', 'sunset']

    for palette in palettes:
        print(f"✨ Generating {palette.upper()} palette GIF...")
        generator = GIFGenerator(palette=palette)
        output_file = f'output/clawd_dancing_{palette}.gif'
        generator.generate(
            output_path=output_file,
            frame_duration=200,  # 200ms = 5 fps
            loop=0  # Infinite loop
        )
        print()

    print("=" * 50)
    print("✨ All GIFs generated successfully! ✨")
    print()
    print("Check the 'output' directory for your dancing clawd GIFs:")
    for palette in palettes:
        print(f"  - clawd_dancing_{palette}.gif")
    print()


if __name__ == '__main__':
    main()
