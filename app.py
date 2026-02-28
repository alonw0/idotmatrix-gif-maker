#!/usr/bin/env python3
"""
iDotMatrix Pixel Art Editor - Flask Backend
Handles image processing, resizing, and GIF generation.
"""

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import io
from src.image_processor import ImageProcessor
from src.pixel_renderer import PixelRenderer
from src.bluetooth_utils import is_bluetooth_available, check_platform_support

app = Flask(__name__, static_folder='static', template_folder='static')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize processors
image_processor = ImageProcessor()
pixel_renderer = PixelRenderer()

# Bluetooth feature flag - check if dependencies are installed
BLUETOOTH_ENABLED = is_bluetooth_available()

# Mock mode for testing without physical device
USE_MOCK_BLUETOOTH = os.getenv('MOCK_BLUETOOTH', 'false').lower() == 'true'

# Import Bluetooth manager (real or mock)
if BLUETOOTH_ENABLED or USE_MOCK_BLUETOOTH:
    if USE_MOCK_BLUETOOTH:
        from src.bluetooth_manager_mock import (
            MockBluetoothManager as BluetoothManager,
            BluetoothNotAvailableError,
            NotConnectedError,
            DeviceNotFoundError
        )
        BLUETOOTH_ENABLED = True  # Enable feature in mock mode
        bluetooth_manager = BluetoothManager.get_instance()
        print("🔵 Bluetooth MOCK MODE enabled (for testing without physical device)")
    else:
        from src.bluetooth_manager import (
            BluetoothManager,
            BluetoothNotAvailableError,
            NotConnectedError,
            DeviceNotFoundError
        )
        bluetooth_manager = BluetoothManager.get_instance()
else:
    bluetooth_manager = None


@app.route('/')
def index():
    """Serve the main web app."""
    return render_template('index.html')


@app.route('/api/import-image', methods=['POST'])
def import_image():
    """
    Accept uploaded image, resize to specified size, return pixel data.

    Returns:
        JSON with NxN array of hex colors
    """
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image file provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'Empty filename'}), 400

    # Get target size from request (default to 16)
    size = int(request.form.get('size', 16))

    # Validate size
    if size not in [16, 32]:
        return jsonify({'success': False, 'error': 'Invalid size. Must be 16 or 32'}), 400

    try:
        # Create processor with target size
        processor = ImageProcessor(target_size=(size, size))

        # Process uploaded image
        pixels = processor.process_upload(file)

        return jsonify({
            'success': True,
            'pixels': pixels  # NxN array of hex color strings
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/export-png', methods=['POST'])
def export_png():
    """
    Accept pixel grid data, return PNG file.

    Input: JSON with grid data (16x16 pixel array)
    Returns: PNG file (actual size 16x16)
    """
    try:
        data = request.get_json()
        pixels = data['pixels']  # 16x16 array of hex colors

        # Create PIL Image
        img = pixel_renderer.create_image_from_grid(pixels)

        # Save to bytes
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)

        return send_file(
            img_bytes,
            mimetype='image/png',
            as_attachment=True,
            download_name='pixel-art.png'
        )

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/export-gif', methods=['POST'])
def export_gif():
    """
    Accept multiple frames, return animated GIF.

    Input: JSON with frames array, duration, loop
    Returns: GIF file
    """
    try:
        data = request.get_json()
        frames = data['frames']  # Array of grid data objects
        duration = data.get('duration', 200)  # ms per frame
        loop = data.get('loop', 0)  # 0 = infinite

        # Convert frames to PIL Images
        images = []
        for frame in frames:
            img = pixel_renderer.create_image_from_grid(frame['pixels'])
            images.append(img)

        # Create GIF
        gif_bytes = io.BytesIO()
        images[0].save(
            gif_bytes,
            format='GIF',
            save_all=True,
            append_images=images[1:],
            duration=duration,
            loop=loop,
            optimize=True
        )
        gif_bytes.seek(0)

        return send_file(
            gif_bytes,
            mimetype='image/gif',
            as_attachment=True,
            download_name='pixel-art.gif'
        )

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================================
# Bluetooth Endpoints (Experimental)
# ============================================================================

@app.route('/api/bluetooth/status', methods=['GET'])
def bluetooth_status():
    """
    Get Bluetooth feature availability and connection status.

    Returns:
        JSON: {
            'available': bool,
            'platform_supported': bool,
            'platform': str,
            'connected': bool,
            'device_mac': str or null,
            'device_name': str or null
        }
    """
    platform_info = check_platform_support()

    if not BLUETOOTH_ENABLED:
        return jsonify({
            'available': False,
            'platform_supported': platform_info['supported'],
            'platform': platform_info['platform'],
            'connected': False,
            'device_mac': None,
            'device_name': None
        })

    # Get connection status from manager
    status = bluetooth_manager.get_connection_status()

    return jsonify({
        'available': True,
        'platform_supported': platform_info['supported'],
        'platform': platform_info['platform'],
        'warnings': platform_info['warnings'],
        'connected': status['connected'],
        'device_mac': status['device_mac'],
        'device_name': status['device_name']
    })


@app.route('/api/bluetooth/scan', methods=['POST'])
def bluetooth_scan():
    """
    Scan for iDotMatrix devices via Bluetooth.

    Returns:
        JSON: {
            'success': bool,
            'devices': [{'name': str, 'mac': str, 'rssi': int}, ...],
            'error': str (if failed)
        }
    """
    if not BLUETOOTH_ENABLED:
        return jsonify({
            'success': False,
            'error': 'Bluetooth not available. Install: pip install bleak idotmatrix'
        }), 503

    try:
        devices = bluetooth_manager.scan_devices(timeout=10)

        return jsonify({
            'success': True,
            'devices': devices
        })

    except BluetoothNotAvailableError as e:
        return jsonify({'success': False, 'error': str(e)}), 503
    except Exception as e:
        return jsonify({'success': False, 'error': f'Scan failed: {str(e)}'}), 500


@app.route('/api/bluetooth/connect', methods=['POST'])
def bluetooth_connect():
    """
    Connect to iDotMatrix device by MAC address.

    Request:
        JSON: {'mac': '00:11:22:33:44:55'}

    Returns:
        JSON: {
            'success': bool,
            'message': str,
            'device_mac': str,
            'device_name': str
        }
    """
    if not BLUETOOTH_ENABLED:
        return jsonify({
            'success': False,
            'error': 'Bluetooth not available. Install: pip install bleak idotmatrix'
        }), 503

    try:
        data = request.get_json()
        mac = data.get('mac')

        if not mac:
            return jsonify({'success': False, 'error': 'MAC address required'}), 400

        result = bluetooth_manager.connect(mac)
        return jsonify(result)

    except DeviceNotFoundError as e:
        return jsonify({'success': False, 'error': str(e)}), 404
    except BluetoothNotAvailableError as e:
        return jsonify({'success': False, 'error': str(e)}), 503
    except Exception as e:
        return jsonify({'success': False, 'error': f'Connection failed: {str(e)}'}), 500


@app.route('/api/bluetooth/disconnect', methods=['POST'])
def bluetooth_disconnect():
    """
    Disconnect from current device.

    Returns:
        JSON: {'success': bool, 'message': str}
    """
    if not BLUETOOTH_ENABLED:
        return jsonify({
            'success': False,
            'error': 'Bluetooth not available'
        }), 503

    try:
        result = bluetooth_manager.disconnect()
        return jsonify(result)

    except Exception as e:
        return jsonify({'success': False, 'error': f'Disconnect failed: {str(e)}'}), 500


@app.route('/api/bluetooth/send-frame', methods=['POST'])
def bluetooth_send_frame():
    """
    Send current frame to device as static image.

    Request:
        JSON: {
            'width': int,
            'height': int,
            'pixels': [[hex_color, ...], ...]
        }

    Returns:
        JSON: {'success': bool, 'message': str}
    """
    if not BLUETOOTH_ENABLED:
        return jsonify({
            'success': False,
            'error': 'Bluetooth not available. Install: pip install bleak idotmatrix'
        }), 503

    try:
        data = request.get_json()
        pixels = data['pixels']
        width = data.get('width', 16)
        height = data.get('height', 16)

        # Convert hex array to PIL Image
        pil_image = image_processor.hex_array_to_image(pixels)

        # Prepare for iDotMatrix (ensure correct size and RGB mode)
        target_size = width  # 16 or 32
        pil_image = image_processor.prepare_for_idotmatrix(pil_image, target_size)

        # Send to device
        result = bluetooth_manager.send_frame(pil_image)
        return jsonify(result)

    except NotConnectedError:
        return jsonify({'success': False, 'error': 'Not connected to device'}), 400
    except BluetoothNotAvailableError as e:
        return jsonify({'success': False, 'error': str(e)}), 503
    except Exception as e:
        return jsonify({'success': False, 'error': f'Send failed: {str(e)}'}), 500


@app.route('/api/bluetooth/send-animation', methods=['POST'])
def bluetooth_send_animation():
    """
    Send all frames as GIF animation to device.

    Request:
        JSON: {
            'frames': [
                {'width': int, 'height': int, 'pixels': [[hex, ...], ...]},
                ...
            ],
            'duration': int  # milliseconds per frame
        }

    Returns:
        JSON: {'success': bool, 'message': str}
    """
    if not BLUETOOTH_ENABLED:
        return jsonify({
            'success': False,
            'error': 'Bluetooth not available. Install: pip install bleak idotmatrix'
        }), 503

    try:
        data = request.get_json()
        frames = data['frames']
        duration = data.get('duration', 200)

        if not frames or len(frames) == 0:
            return jsonify({'success': False, 'error': 'No frames provided'}), 400

        # Convert all frames to PIL Images
        pil_images = []
        target_size = frames[0].get('width', 16)

        for frame in frames:
            pil_image = image_processor.hex_array_to_image(frame['pixels'])
            pil_image = image_processor.prepare_for_idotmatrix(pil_image, target_size)
            pil_images.append(pil_image)

        # Send animation to device
        result = bluetooth_manager.send_animation(pil_images, duration)
        return jsonify(result)

    except NotConnectedError:
        return jsonify({'success': False, 'error': 'Not connected to device'}), 400
    except BluetoothNotAvailableError as e:
        return jsonify({'success': False, 'error': str(e)}), 503
    except Exception as e:
        return jsonify({'success': False, 'error': f'Send animation failed: {str(e)}'}), 500


if __name__ == '__main__':
    os.makedirs('output', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5001)
