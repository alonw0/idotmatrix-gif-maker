"""
iDotMatrix Bluetooth Manager
Singleton manager that bridges async idotmatrix library with synchronous Flask.
Handles device discovery, connection management, and image/animation transmission.
"""

import asyncio
import logging
import time
import io
import tempfile
import os
from typing import List, Dict, Optional
from PIL import Image

# Import idotmatrix components
try:
    from idotmatrix import ConnectionManager, Image as IDMImage, Gif as IDMGif
    IDOTMATRIX_AVAILABLE = True
except ImportError:
    IDOTMATRIX_AVAILABLE = False


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Custom exceptions
class BluetoothNotAvailableError(Exception):
    """Raised when Bluetooth dependencies are not installed"""
    pass


class NotConnectedError(Exception):
    """Raised when operation requires connection but none exists"""
    pass


class DeviceNotFoundError(Exception):
    """Raised when specified device cannot be found"""
    pass


class BluetoothManager:
    """
    Singleton manager for iDotMatrix Bluetooth connections.
    Bridges async idotmatrix library with synchronous Flask context.
    """

    _instance = None
    _connection_manager = None
    _connected_device_mac = None
    _connected_device_name = None
    _is_connected = False

    def __new__(cls):
        """Singleton pattern: only one instance allowed"""
        if cls._instance is None:
            cls._instance = super(BluetoothManager, cls).__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls):
        """Get singleton instance"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _run_async(self, coro):
        """
        Bridge method: Run async coroutine in synchronous context.
        Creates new event loop to avoid conflicts with existing loops.

        Args:
            coro: Async coroutine to execute

        Returns:
            Result from coroutine execution
        """
        try:
            # Create new event loop for this operation
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(coro)
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Async execution failed: {e}")
            raise

    def scan_devices(self, timeout=10):
        """
        Scan for iDotMatrix devices via Bluetooth LE.

        Args:
            timeout: Scan timeout in seconds (default 10)

        Returns:
            List[Dict]: [{'name': str, 'mac': str, 'rssi': int}, ...]

        Raises:
            BluetoothNotAvailableError: If idotmatrix not installed
        """
        if not IDOTMATRIX_AVAILABLE:
            raise BluetoothNotAvailableError("idotmatrix library not installed")

        logger.info(f"Scanning for devices (timeout: {timeout}s)...")

        async def _scan():
            from bleak import BleakScanner

            devices = await BleakScanner.discover(timeout=timeout)

            # Filter for iDotMatrix devices (name prefix: IDM-)
            idm_devices = []
            for device in devices:
                if device.name and device.name.startswith('IDM'):
                    idm_devices.append({
                        'name': device.name,
                        'mac': device.address,
                        'rssi': device.rssi if hasattr(device, 'rssi') else -100
                    })

            logger.info(f"Found {len(idm_devices)} iDotMatrix device(s)")
            return idm_devices

        try:
            return self._run_async(_scan())
        except Exception as e:
            logger.error(f"Scan failed: {e}")
            raise

    def connect(self, mac_address, max_retries=3):
        """
        Connect to iDotMatrix device by MAC address.

        Args:
            mac_address: Device MAC address (e.g., '00:11:22:33:44:55')
            max_retries: Maximum connection attempts (default 3)

        Returns:
            Dict: {'success': bool, 'message': str, 'device_mac': str, 'device_name': str}

        Raises:
            DeviceNotFoundError: If device cannot be found
            BluetoothNotAvailableError: If idotmatrix not installed
        """
        if not IDOTMATRIX_AVAILABLE:
            raise BluetoothNotAvailableError("idotmatrix library not installed")

        logger.info(f"Connecting to {mac_address}...")

        async def _connect():
            for attempt in range(max_retries):
                try:
                    # Create connection manager
                    conn = ConnectionManager()

                    # Connect by address
                    await conn.connectByAddress(mac_address)

                    # Store connection
                    self._connection_manager = conn
                    self._connected_device_mac = mac_address
                    self._connected_device_name = f"iDotMatrix-{mac_address[-5:].replace(':', '')}"
                    self._is_connected = True

                    logger.info(f"Connected to {self._connected_device_name}")

                    return {
                        'success': True,
                        'message': f'Connected to {self._connected_device_name}',
                        'device_mac': mac_address,
                        'device_name': self._connected_device_name
                    }

                except Exception as e:
                    logger.warning(f"Connection attempt {attempt + 1}/{max_retries} failed: {e}")

                    if attempt < max_retries - 1:
                        # Exponential backoff: 1s, 2s, 4s
                        wait_time = 2 ** attempt
                        logger.info(f"Retrying in {wait_time}s...")
                        await asyncio.sleep(wait_time)
                    else:
                        raise DeviceNotFoundError(f"Failed to connect after {max_retries} attempts")

        try:
            return self._run_async(_connect())
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            self._is_connected = False
            self._connection_manager = None
            raise

    def disconnect(self):
        """
        Disconnect from current device.

        Returns:
            Dict: {'success': bool, 'message': str}
        """
        if not self._is_connected or not self._connection_manager:
            logger.warning("Not connected to any device")
            return {'success': True, 'message': 'Not connected'}

        logger.info(f"Disconnecting from {self._connected_device_name}...")

        async def _disconnect():
            try:
                await self._connection_manager.disconnect()
                logger.info("Disconnected successfully")
                return {'success': True, 'message': 'Disconnected'}
            except Exception as e:
                logger.error(f"Disconnect error: {e}")
                return {'success': True, 'message': f'Disconnect error: {e}'}

        try:
            result = self._run_async(_disconnect())
        finally:
            # Clear connection state regardless of disconnect result
            self._is_connected = False
            self._connection_manager = None
            self._connected_device_mac = None
            self._connected_device_name = None

        return result

    def get_connection_status(self):
        """
        Get current connection state.

        Returns:
            Dict: {
                'connected': bool,
                'device_mac': str or None,
                'device_name': str or None
            }
        """
        return {
            'connected': self._is_connected,
            'device_mac': self._connected_device_mac,
            'device_name': self._connected_device_name
        }

    def send_frame(self, pil_image):
        """
        Send single frame to device as static image.

        Args:
            pil_image: PIL.Image object (will be converted to 16x16 or 32x32 RGB)

        Returns:
            Dict: {'success': bool, 'message': str}

        Raises:
            NotConnectedError: If not connected to device
            BluetoothNotAvailableError: If idotmatrix not installed
        """
        if not IDOTMATRIX_AVAILABLE:
            raise BluetoothNotAvailableError("idotmatrix library not installed")

        if not self._is_connected or not self._connection_manager:
            raise NotConnectedError("Not connected to device")

        logger.info(f"Sending frame {pil_image.size} to device...")

        async def _send():
            temp_file_path = None
            try:
                # Save PIL image to temporary file
                with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as temp_file:
                    pil_image.save(temp_file, format='PNG')
                    temp_file_path = temp_file.name

                # Create idotmatrix Image instance (uses singleton ConnectionManager)
                idm_image = IDMImage()

                # Upload processed image
                pixel_size = pil_image.size[0]  # 16 or 32
                await idm_image.uploadProcessed(file_path=temp_file_path, pixel_size=pixel_size)

                logger.info("Frame sent successfully")
                return {'success': True, 'message': 'Frame sent successfully'}

            except Exception as e:
                logger.error(f"Send frame failed: {e}")
                return {'success': False, 'message': f'Send failed: {str(e)}'}

            finally:
                # Clean up temporary file
                if temp_file_path and os.path.exists(temp_file_path):
                    try:
                        os.unlink(temp_file_path)
                    except Exception as e:
                        logger.warning(f"Failed to delete temp file: {e}")

        return self._run_async(_send())

    def send_animation(self, pil_images, duration_ms=200):
        """
        Send multiple frames as GIF animation to device.

        Args:
            pil_images: List of PIL.Image objects
            duration_ms: Milliseconds per frame (default 200)

        Returns:
            Dict: {'success': bool, 'message': str}

        Raises:
            NotConnectedError: If not connected to device
            BluetoothNotAvailableError: If idotmatrix not installed
        """
        if not IDOTMATRIX_AVAILABLE:
            raise BluetoothNotAvailableError("idotmatrix library not installed")

        if not self._is_connected or not self._connection_manager:
            raise NotConnectedError("Not connected to device")

        if not pil_images or len(pil_images) == 0:
            return {'success': False, 'message': 'No frames provided'}

        logger.info(f"Sending animation with {len(pil_images)} frames...")

        async def _send():
            temp_file_path = None
            try:
                # Save frames to temporary GIF file
                with tempfile.NamedTemporaryFile(mode='wb', suffix='.gif', delete=False) as temp_file:
                    pil_images[0].save(
                        temp_file,
                        format='GIF',
                        save_all=True,
                        append_images=pil_images[1:],
                        duration=duration_ms,
                        loop=0,  # Infinite loop
                        optimize=True
                    )
                    temp_file_path = temp_file.name

                # Create idotmatrix Gif instance (uses singleton ConnectionManager)
                idm_gif = IDMGif()

                # Upload processed GIF
                pixel_size = pil_images[0].size[0]  # 16 or 32
                await idm_gif.uploadProcessed(file_path=temp_file_path, pixel_size=pixel_size)

                logger.info(f"Animation sent successfully ({len(pil_images)} frames)")
                return {'success': True, 'message': f'Animation sent: {len(pil_images)} frames'}

            except Exception as e:
                logger.error(f"Send animation failed: {e}")
                return {'success': False, 'message': f'Send failed: {str(e)}'}

            finally:
                # Clean up temporary file
                if temp_file_path and os.path.exists(temp_file_path):
                    try:
                        os.unlink(temp_file_path)
                    except Exception as e:
                        logger.warning(f"Failed to delete temp file: {e}")

        return self._run_async(_send())
