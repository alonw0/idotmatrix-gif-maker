"""
Mock Bluetooth Manager for Testing
Simulates iDotMatrix device connectivity without requiring physical hardware.
"""

import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Custom exceptions (same as real manager)
class BluetoothNotAvailableError(Exception):
    """Raised when Bluetooth dependencies are not installed"""
    pass


class NotConnectedError(Exception):
    """Raised when operation requires connection but none exists"""
    pass


class DeviceNotFoundError(Exception):
    """Raised when specified device cannot be found"""
    pass


class MockBluetoothManager:
    """
    Mock implementation of BluetoothManager for testing without physical device.
    Simulates device scanning, connection, and image transmission.
    """

    def __init__(self):
        self._is_connected = False
        self._connected_device_mac = None
        self._connected_device_name = None
        logger.info("[MOCK] Bluetooth Manager initialized")

    @classmethod
    def get_instance(cls):
        """Get singleton instance"""
        if not hasattr(cls, '_instance'):
            cls._instance = cls()
        return cls._instance

    def scan_devices(self, timeout=10):
        """
        Simulate device scan.
        Returns list of mock iDotMatrix devices.
        """
        logger.info(f"[MOCK] Scanning for devices (timeout: {timeout}s)...")
        time.sleep(1)  # Simulate scan delay

        # Return mock devices
        devices = [
            {'name': 'iDotMatrix-MOCK-1', 'mac': '00:11:22:33:44:55', 'rssi': -65},
            {'name': 'iDotMatrix-MOCK-2', 'mac': 'AA:BB:CC:DD:EE:FF', 'rssi': -72},
            {'name': 'iDotMatrix-TEST', 'mac': 'DE:AD:BE:EF:00:01', 'rssi': -58}
        ]

        logger.info(f"[MOCK] Found {len(devices)} mock devices")
        return devices

    def connect(self, mac_address, max_retries=3):
        """
        Simulate connection to device.
        Always succeeds after a brief delay.
        """
        logger.info(f"[MOCK] Connecting to {mac_address}...")
        time.sleep(1)  # Simulate connection delay

        self._connected_device_mac = mac_address
        self._connected_device_name = f"iDotMatrix-{mac_address[-5:].replace(':', '')}"
        self._is_connected = True

        logger.info(f"[MOCK] Connected to {self._connected_device_name}")

        return {
            'success': True,
            'message': f'Connected to {self._connected_device_name}',
            'device_mac': mac_address,
            'device_name': self._connected_device_name
        }

    def disconnect(self):
        """
        Simulate disconnection from device.
        """
        if not self._is_connected:
            logger.warning("[MOCK] Not connected to any device")
            return {'success': True, 'message': 'Not connected'}

        logger.info(f"[MOCK] Disconnecting from {self._connected_device_name}...")

        self._is_connected = False
        self._connection_manager = None
        self._connected_device_mac = None
        self._connected_device_name = None

        logger.info("[MOCK] Disconnected successfully")
        return {'success': True, 'message': 'Disconnected'}

    def get_connection_status(self):
        """
        Get current connection state.
        """
        return {
            'connected': self._is_connected,
            'device_mac': self._connected_device_mac,
            'device_name': self._connected_device_name
        }

    def send_frame(self, pil_image):
        """
        Simulate sending frame to device.
        Validates image and simulates transmission delay.
        """
        if not self._is_connected:
            raise NotConnectedError("Not connected to device")

        logger.info(f"[MOCK] Would send frame: {pil_image.size}, mode={pil_image.mode}")

        # Validate image
        if pil_image.mode != 'RGB':
            logger.warning(f"[MOCK] Image mode is {pil_image.mode}, should be RGB")

        # Simulate transmission delay
        time.sleep(0.5)

        logger.info("[MOCK] Frame sent successfully")
        return {'success': True, 'message': 'Frame sent successfully'}

    def send_animation(self, pil_images, duration_ms=200):
        """
        Simulate sending animation to device.
        Validates frames and simulates transmission delay.
        """
        if not self._is_connected:
            raise NotConnectedError("Not connected to device")

        logger.info(f"[MOCK] Would send {len(pil_images)} frames at {duration_ms}ms/frame")

        for i, img in enumerate(pil_images):
            logger.info(f"[MOCK]   Frame {i+1}: {img.size}, mode={img.mode}")

        # Simulate longer transmission delay for animations
        time.sleep(1.5)

        logger.info(f"[MOCK] Animation sent successfully: {len(pil_images)} frames")
        return {'success': True, 'message': f'Animation sent: {len(pil_images)} frames'}
