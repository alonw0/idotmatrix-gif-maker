"""
Bluetooth utility functions for iDotMatrix device connectivity.
Feature detection, platform validation, and image validation helpers.
"""

import platform


def is_bluetooth_available():
    """
    Check if Bluetooth dependencies are installed.

    Returns:
        bool: True if bleak and idotmatrix are available, False otherwise
    """
    try:
        import bleak
        import idotmatrix
        return True
    except ImportError:
        return False


def check_platform_support():
    """
    Check if current platform supports Bluetooth connectivity.

    Returns:
        dict: {
            'supported': bool,
            'platform': str,
            'warnings': list
        }
    """
    system = platform.system()
    warnings = []

    if system == 'Windows':
        warnings.append('Windows Bluetooth support is experimental and may not work reliably')
        warnings.append('Requires Windows 10 build 15063 or later')
        supported = True  # Still allow, but with warnings
    elif system == 'Darwin':  # macOS
        supported = True
    elif system == 'Linux':
        supported = True
    else:
        supported = False
        warnings.append(f'Platform {system} is not officially supported')

    return {
        'supported': supported,
        'platform': system,
        'warnings': warnings
    }


def validate_image_size(pil_image):
    """
    Validate that PIL Image meets iDotMatrix device requirements.

    Args:
        pil_image: PIL.Image object to validate

    Returns:
        tuple: (bool, str) - (is_valid, error_message)
    """
    if pil_image is None:
        return False, "Image is None"

    width, height = pil_image.size

    # Check if image is square
    if width != height:
        return False, f"Image must be square, got {width}x{height}"

    # Check if size is supported (16x16 or 32x32)
    if width not in [16, 32]:
        return False, f"Image size must be 16x16 or 32x32, got {width}x{height}"

    # Check color mode
    if pil_image.mode != 'RGB':
        return False, f"Image must be in RGB mode, got {pil_image.mode}"

    return True, ""
