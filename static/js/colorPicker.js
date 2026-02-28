/**
 * ColorPicker - Color selection UI management
 * Handles color inputs and preset swatches
 */

class ColorPicker {
    constructor(pixelGrid) {
        this.pixelGrid = pixelGrid;

        // Preset colors for quick access
        this.presets = [
            '#000000', '#FFFFFF', '#FF0000', '#00FF00', '#0000FF',
            '#FFFF00', '#FF00FF', '#00FFFF', '#FF8800', '#8800FF'
        ];

        this.setupColorControls();
        this.createPresetSwatches();
    }

    setupColorControls() {
        const drawColorInput = document.getElementById('drawColor');
        const bgColorInput = document.getElementById('bgColor');
        const drawColorHex = document.getElementById('drawColorHex');
        const bgColorHex = document.getElementById('bgColorHex');

        // Draw color change
        drawColorInput.addEventListener('change', (e) => {
            this.pixelGrid.setCurrentColor(e.target.value);
            drawColorHex.textContent = e.target.value.toUpperCase();
        });

        drawColorInput.addEventListener('input', (e) => {
            drawColorHex.textContent = e.target.value.toUpperCase();
        });

        // Background color change
        bgColorInput.addEventListener('change', (e) => {
            this.pixelGrid.setBackgroundColor(e.target.value);
            bgColorHex.textContent = e.target.value.toUpperCase();
        });

        bgColorInput.addEventListener('input', (e) => {
            bgColorHex.textContent = e.target.value.toUpperCase();
        });
    }

    createPresetSwatches() {
        const presetsContainer = document.getElementById('presetSwatches');
        presetsContainer.innerHTML = '';

        this.presets.forEach(color => {
            const swatch = document.createElement('div');
            swatch.className = 'color-swatch';
            swatch.style.backgroundColor = color;
            swatch.title = color;

            swatch.addEventListener('click', () => {
                const drawColorInput = document.getElementById('drawColor');
                const drawColorHex = document.getElementById('drawColorHex');
                drawColorInput.value = color;
                drawColorHex.textContent = color.toUpperCase();
                this.pixelGrid.setCurrentColor(color);
            });

            presetsContainer.appendChild(swatch);
        });
    }
}
