/**
 * BluetoothController - Frontend controller for iDotMatrix Bluetooth connectivity
 * Manages UI state, device discovery, connection, and data transmission
 */

class BluetoothController {
    constructor() {
        this.available = false;
        this.connected = false;
        this.deviceMac = null;
        this.deviceName = null;
        this.devices = [];
        this.platformWarnings = [];
    }

    async checkStatus() {
        /**
         * Check Bluetooth availability and connection status.
         * Updates internal state and UI based on server response.
         */
        try {
            const response = await fetch('/api/bluetooth/status');
            const data = await response.json();

            this.available = data.available;
            this.connected = data.connected;
            this.deviceMac = data.device_mac;
            this.deviceName = data.device_name;
            this.platformWarnings = data.warnings || [];

            // Update UI based on status
            this.updateUI();

            // Show platform warnings if any
            if (this.platformWarnings.length > 0 && this.available) {
                const warningDiv = document.getElementById('platformWarning');
                if (warningDiv) {
                    warningDiv.textContent = '⚠️ ' + this.platformWarnings.join('. ');
                    warningDiv.style.display = 'block';
                }
            }

        } catch (error) {
            console.error('Failed to check Bluetooth status:', error);
            this.available = false;
            this.updateUI();
        }
    }

    async scanDevices() {
        /**
         * Scan for iDotMatrix devices (10s timeout).
         * Shows spinner during scan, populates device dropdown with results.
         */
        this.showMessage('Scanning for devices...', 'info');

        const spinner = document.getElementById('scanSpinner');
        const scanBtn = document.getElementById('scanBtn');

        if (spinner) spinner.style.display = 'block';
        if (scanBtn) scanBtn.disabled = true;

        try {
            const response = await fetch('/api/bluetooth/scan', {
                method: 'POST'
            });
            const data = await response.json();

            if (data.success) {
                this.devices = data.devices;

                if (this.devices.length === 0) {
                    this.showMessage('No devices found. Ensure device is powered on and in pairing mode.', 'warning');
                } else {
                    this.populateDeviceList();
                    this.showMessage(`Found ${this.devices.length} device(s)`, 'success');
                }
            } else {
                this.showMessage(data.error || 'Scan failed', 'error');
            }

        } catch (error) {
            this.showMessage(`Scan error: ${error.message}`, 'error');
        } finally {
            if (spinner) spinner.style.display = 'none';
            if (scanBtn) scanBtn.disabled = false;
        }
    }

    async connect(mac) {
        /**
         * Connect to iDotMatrix device by MAC address.
         * Shows connection status and updates UI on success.
         */
        this.showMessage('Connecting...', 'info');

        const connectBtn = document.getElementById('connectBtn');
        if (connectBtn) connectBtn.disabled = true;

        try {
            const response = await fetch('/api/bluetooth/connect', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({mac: mac})
            });
            const data = await response.json();

            if (data.success) {
                this.connected = true;
                this.deviceMac = data.device_mac;
                this.deviceName = data.device_name;
                this.showMessage(`Connected to ${data.device_name}`, 'success');
            } else {
                this.showMessage(data.error || 'Connection failed', 'error');
            }

        } catch (error) {
            this.showMessage(`Connection error: ${error.message}`, 'error');
        } finally {
            if (connectBtn) connectBtn.disabled = false;
            this.updateUI();
        }
    }

    async disconnect() {
        /**
         * Disconnect from current device.
         * Resets connection state and returns to initial UI.
         */
        this.showMessage('Disconnecting...', 'info');

        try {
            const response = await fetch('/api/bluetooth/disconnect', {
                method: 'POST'
            });
            const data = await response.json();

            this.connected = false;
            this.deviceMac = null;
            this.deviceName = null;

            this.showMessage('Disconnected', 'info');

        } catch (error) {
            this.showMessage(`Disconnect error: ${error.message}`, 'error');
        } finally {
            this.updateUI();
        }
    }

    async sendCurrentFrame(pixelGrid) {
        /**
         * Send current frame to device as static image.
         *
         * Args:
         *     pixelGrid: PixelGrid instance with exportData() method
         */
        if (!this.connected) {
            this.showMessage('Not connected to device', 'error');
            return;
        }

        this.showMessage('Sending frame...', 'info');

        const sendBtn = document.getElementById('sendFrameBtn');
        if (sendBtn) sendBtn.disabled = true;

        try {
            const frameData = pixelGrid.exportData();

            const response = await fetch('/api/bluetooth/send-frame', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(frameData)
            });
            const data = await response.json();

            if (data.success) {
                this.showMessage('Frame sent successfully! ✓', 'success');
            } else {
                this.showMessage(data.error || 'Send failed', 'error');
            }

        } catch (error) {
            this.showMessage(`Send error: ${error.message}`, 'error');
        } finally {
            if (sendBtn) sendBtn.disabled = false;
        }
    }

    async sendAnimation(frameManager) {
        /**
         * Send all frames as GIF animation to device.
         *
         * Args:
         *     frameManager: FrameManager instance with getAllFrames() method
         */
        if (!this.connected) {
            this.showMessage('Not connected to device', 'error');
            return;
        }

        const frames = frameManager.getAllFrames();

        if (frames.length < 2) {
            this.showMessage('Need at least 2 frames for animation', 'warning');
            return;
        }

        this.showMessage(`Sending ${frames.length} frames...`, 'info');

        const sendBtn = document.getElementById('sendAnimationBtn');
        if (sendBtn) sendBtn.disabled = true;

        try {
            const response = await fetch('/api/bluetooth/send-animation', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    frames: frames,
                    duration: 200  // milliseconds per frame
                })
            });
            const data = await response.json();

            if (data.success) {
                this.showMessage(`Animation sent! ${frames.length} frames ✓`, 'success');
            } else {
                this.showMessage(data.error || 'Send failed', 'error');
            }

        } catch (error) {
            this.showMessage(`Send error: ${error.message}`, 'error');
        } finally {
            if (sendBtn) sendBtn.disabled = false;
        }
    }

    updateUI() {
        /**
         * Update UI elements based on current connection state.
         * Shows/hides sections and enables/disables buttons appropriately.
         */
        const section = document.getElementById('bluetoothSection');
        const unavailable = document.getElementById('bluetoothUnavailable');
        const available = document.getElementById('bluetoothAvailable');
        const statusDisconnected = document.getElementById('statusDisconnected');
        const statusConnected = document.getElementById('statusConnected');
        const sendControls = document.getElementById('sendControls');
        const connectedDeviceName = document.getElementById('connectedDeviceName');

        if (!section) return;

        if (this.available) {
            // Bluetooth is available - show controls
            section.style.display = 'block';
            if (unavailable) unavailable.style.display = 'none';
            if (available) available.style.display = 'block';

            if (this.connected) {
                // Connected state
                if (statusDisconnected) statusDisconnected.style.display = 'none';
                if (statusConnected) statusConnected.style.display = 'block';
                if (connectedDeviceName) connectedDeviceName.textContent = this.deviceName;
                if (sendControls) sendControls.style.display = 'block';
            } else {
                // Disconnected state
                if (statusDisconnected) statusDisconnected.style.display = 'block';
                if (statusConnected) statusConnected.style.display = 'none';
                if (sendControls) sendControls.style.display = 'none';
            }
        } else {
            // Bluetooth not available - show info message
            section.style.display = 'block';
            if (unavailable) unavailable.style.display = 'block';
            if (available) available.style.display = 'none';
        }
    }

    populateDeviceList() {
        /**
         * Populate device dropdown with scan results.
         * Displays device name, MAC address, and signal strength (RSSI).
         */
        const select = document.getElementById('deviceSelect');
        const container = document.getElementById('deviceListContainer');

        if (!select || !container) return;

        // Clear existing options
        select.innerHTML = '<option value="">-- Select a device --</option>';

        // Add devices
        this.devices.forEach(device => {
            const option = document.createElement('option');
            option.value = device.mac;
            option.textContent = `${device.name} (${device.mac}) [${device.rssi} dBm]`;
            select.appendChild(option);
        });

        // Show container
        container.style.display = 'block';
    }

    showMessage(message, type = 'info') {
        /**
         * Display user feedback message.
         *
         * Args:
         *     message: Text to display
         *     type: 'info', 'success', 'error', or 'warning'
         */
        const messagesDiv = document.getElementById('bluetoothMessages');
        if (!messagesDiv) return;

        // Clear existing messages
        messagesDiv.innerHTML = '';

        // Create new message
        const msg = document.createElement('div');
        msg.className = `message message-${type}`;
        msg.textContent = message;
        messagesDiv.appendChild(msg);

        // Auto-clear success messages after 3s
        if (type === 'success') {
            setTimeout(() => {
                if (msg.parentNode) {
                    msg.remove();
                }
            }, 3000);
        }
    }
}
