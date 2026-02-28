/**
 * Main Application Controller
 * Initializes all modules and wires up UI event handlers
 */

document.addEventListener('DOMContentLoaded', () => {
    // Initialize canvas
    const canvas = document.getElementById('pixelGrid');
    let pixelGrid = new PixelGrid(canvas, 16, 16, 32); // Start with 16x16

    // Initialize modules
    let colorPicker = new ColorPicker(pixelGrid);
    let frameManager = new FrameManager(pixelGrid);
    let imageImporter = new ImageImporter(pixelGrid);
    let exporter = new Exporter(pixelGrid, frameManager);
    let animationPlayer = new AnimationPlayer(frameManager, pixelGrid);
    frameManager.setAnimationPlayer(animationPlayer);
    let bluetoothController = new BluetoothController();
    bluetoothController.checkStatus(); // Async call to check availability

    // Grid size selector
    const gridSizeInputs = document.querySelectorAll('input[name="gridSize"]');
    gridSizeInputs.forEach(input => {
        input.addEventListener('change', (e) => {
            const newSize = parseInt(e.target.value);
            const pixelSize = newSize === 16 ? 32 : 16; // Adjust pixel size to keep canvas ~512px

            if (confirm(`Change grid size to ${newSize}x${newSize}? This will clear the current canvas.`)) {
                // Stop any playing animation first
                if (animationPlayer) {
                    animationPlayer.stop();
                }

                // Reinitialize with new size
                pixelGrid = new PixelGrid(canvas, newSize, newSize, pixelSize);
                colorPicker = new ColorPicker(pixelGrid);
                frameManager = new FrameManager(pixelGrid);
                imageImporter = new ImageImporter(pixelGrid);
                exporter = new Exporter(pixelGrid, frameManager);
                animationPlayer = new AnimationPlayer(frameManager, pixelGrid);
                frameManager.setAnimationPlayer(animationPlayer);
                bluetoothController = new BluetoothController();
                bluetoothController.checkStatus();

                // Re-wire tool buttons
                setupTools();
                setupActions();
                setupAnimationControls();
                setupBluetoothControls();
            } else {
                // Reset radio button to current size
                document.querySelector(`input[name="gridSize"][value="${pixelGrid.width}"]`).checked = true;
            }
        });
    });

    function setupTools() {
        const toolButtons = document.querySelectorAll('.tool-button');
        const currentToolSpan = document.getElementById('currentTool');

        toolButtons.forEach(button => {
            // Remove old listeners by cloning
            const newButton = button.cloneNode(true);
            button.parentNode.replaceChild(newButton, button);
        });

        document.querySelectorAll('.tool-button').forEach(button => {
            button.addEventListener('click', () => {
                const tool = button.dataset.tool;

                // Update active state
                document.querySelectorAll('.tool-button').forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');

                // Set tool
                pixelGrid.setTool(tool);

                // Update display
                const toolNames = {
                    'pencil': 'Pencil',
                    'eyedropper': 'Eyedropper',
                    'fill': 'Fill',
                    'eraser': 'Eraser'
                };
                currentToolSpan.textContent = toolNames[tool] || tool;
            });
        });
    }

    function setupActions() {
        // Clear button
        const clearBtn = document.getElementById('clearBtn');
        const newClearBtn = clearBtn.cloneNode(true);
        clearBtn.parentNode.replaceChild(newClearBtn, clearBtn);

        document.getElementById('clearBtn').addEventListener('click', () => {
            if (confirm('Clear the entire canvas?')) {
                pixelGrid.clear();
            }
        });

        // Import image
        const imageUploadInput = document.getElementById('imageUpload');
        const importBtn = document.getElementById('importBtn');

        const newImportBtn = importBtn.cloneNode(true);
        importBtn.parentNode.replaceChild(newImportBtn, importBtn);

        document.getElementById('importBtn').addEventListener('click', () => {
            imageUploadInput.click();
        });

        imageUploadInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                imageImporter.handleFileUpload(file);
            }
            e.target.value = '';
        });

        // Export buttons
        const exportPNG = document.getElementById('exportPNG');
        const exportGIF = document.getElementById('exportGIF');

        const newExportPNG = exportPNG.cloneNode(true);
        const newExportGIF = exportGIF.cloneNode(true);
        exportPNG.parentNode.replaceChild(newExportPNG, exportPNG);
        exportGIF.parentNode.replaceChild(newExportGIF, exportGIF);

        document.getElementById('exportPNG').addEventListener('click', () => {
            exporter.exportPNG();
        });

        document.getElementById('exportGIF').addEventListener('click', () => {
            exporter.exportGIF();
        });

        // Add frame button
        const addFrameBtn = document.getElementById('addFrameBtn');
        const newAddFrameBtn = addFrameBtn.cloneNode(true);
        addFrameBtn.parentNode.replaceChild(newAddFrameBtn, addFrameBtn);

        document.getElementById('addFrameBtn').addEventListener('click', () => {
            frameManager.addFrame();
        });
    }

    function setupAnimationControls() {
        // Play button
        const playBtn = document.getElementById('playBtn');
        const newPlayBtn = playBtn.cloneNode(true);
        playBtn.parentNode.replaceChild(newPlayBtn, playBtn);

        document.getElementById('playBtn').addEventListener('click', () => {
            animationPlayer.play();
        });

        // Pause button
        const pauseBtn = document.getElementById('pauseBtn');
        const newPauseBtn = pauseBtn.cloneNode(true);
        pauseBtn.parentNode.replaceChild(newPauseBtn, pauseBtn);

        document.getElementById('pauseBtn').addEventListener('click', () => {
            animationPlayer.pause();
        });

        // Stop button
        const stopBtn = document.getElementById('stopBtn');
        const newStopBtn = stopBtn.cloneNode(true);
        stopBtn.parentNode.replaceChild(newStopBtn, stopBtn);

        document.getElementById('stopBtn').addEventListener('click', () => {
            animationPlayer.stop();
        });

        // Speed slider
        const speedSlider = document.getElementById('speedSlider');
        const newSpeedSlider = speedSlider.cloneNode(true);
        speedSlider.parentNode.replaceChild(newSpeedSlider, speedSlider);

        document.getElementById('speedSlider').addEventListener('input', (e) => {
            const speed = e.target.value / 100; // Convert to multiplier (0.5x to 2x)
            document.getElementById('speedValue').textContent = speed.toFixed(1) + 'x';
            animationPlayer.setSpeed(speed);
        });
    }

    function setupBluetoothControls() {
        const scanBtn = document.getElementById('scanBtn');
        const connectBtn = document.getElementById('connectBtn');
        const disconnectBtn = document.getElementById('disconnectBtn');
        const sendFrameBtn = document.getElementById('sendFrameBtn');
        const sendAnimationBtn = document.getElementById('sendAnimationBtn');
        const deviceSelect = document.getElementById('deviceSelect');

        scanBtn?.addEventListener('click', async () => {
            await bluetoothController.scanDevices();
        });

        deviceSelect?.addEventListener('change', (e) => {
            if (connectBtn) {
                connectBtn.disabled = !e.target.value;
            }
        });

        connectBtn?.addEventListener('click', async () => {
            const mac = deviceSelect?.value;
            if (mac) {
                await bluetoothController.connect(mac);
            }
        });

        disconnectBtn?.addEventListener('click', async () => {
            await bluetoothController.disconnect();
        });

        sendFrameBtn?.addEventListener('click', async () => {
            await bluetoothController.sendCurrentFrame(pixelGrid);
        });

        sendAnimationBtn?.addEventListener('click', async () => {
            if (frameManager.frames.length === 1) {
                alert('Add more frames to send an animation!');
                return;
            }
            await bluetoothController.sendAnimation(frameManager);
        });
    }

    // Initial setup
    setupTools();
    setupActions();
    setupAnimationControls();
    setupBluetoothControls();

    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // Only handle if not typing in input
        if (e.target.tagName === 'INPUT') return;

        switch (e.key.toLowerCase()) {
            case 'p':
                document.querySelector('[data-tool="pencil"]').click();
                break;
            case 'i':
                document.querySelector('[data-tool="eyedropper"]').click();
                break;
            case 'f':
                document.querySelector('[data-tool="fill"]').click();
                break;
            case 'e':
                document.querySelector('[data-tool="eraser"]').click();
                break;
            case 'c':
                if (e.ctrlKey || e.metaKey) {
                    e.preventDefault();
                    // Don't clear on Ctrl+C
                }
                break;
        }
    });

    console.log('iDotMatrix Pixel Art Editor initialized!');
});
