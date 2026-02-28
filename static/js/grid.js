/**
 * PixelGrid - Core 16x16 drawing canvas logic
 * Handles mouse/touch drawing, tools, and grid state management
 */

class PixelGrid {
    constructor(canvas, width = 16, height = 16, pixelSize = 32) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.width = width;   // 16 pixels
        this.height = height; // 16 pixels
        this.pixelSize = pixelSize; // Display size per pixel (32px = 512px canvas)
        this.grid = []; // 2D array of hex color values
        this.currentColor = '#000000';
        this.backgroundColor = '#ffffff';
        this.tool = 'pencil'; // pencil, fill, eraser

        // Set canvas size
        this.canvas.width = this.width * this.pixelSize;
        this.canvas.height = this.height * this.pixelSize;

        // Initialize grid with background color
        this.clear();

        // Set up mouse/touch events
        this.setupEventListeners();
    }

    clear() {
        // Fill entire grid with background color
        this.grid = [];
        for (let y = 0; y < this.height; y++) {
            this.grid[y] = [];
            for (let x = 0; x < this.width; x++) {
                this.grid[y][x] = this.backgroundColor;
            }
        }
        this.render();
    }

    setPixel(x, y, color) {
        if (x >= 0 && x < this.width && y >= 0 && y < this.height) {
            this.grid[y][x] = color;
            this.renderPixel(x, y);
        }
    }

    getPixel(x, y) {
        if (x >= 0 && x < this.width && y >= 0 && y < this.height) {
            return this.grid[y][x];
        }
        return null;
    }

    fill(startX, startY, targetColor, replacementColor) {
        // Flood fill algorithm using stack
        if (targetColor === replacementColor) return;

        const stack = [{ x: startX, y: startY }];
        const visited = new Set();

        while (stack.length > 0) {
            const { x, y } = stack.pop();
            const key = `${x},${y}`;

            if (visited.has(key)) continue;
            if (x < 0 || x >= this.width || y < 0 || y >= this.height) continue;
            if (this.getPixel(x, y) !== targetColor) continue;

            visited.add(key);
            this.setPixel(x, y, replacementColor);

            // Add neighbors to stack
            stack.push({ x: x + 1, y });
            stack.push({ x: x - 1, y });
            stack.push({ x, y: y + 1 });
            stack.push({ x, y: y - 1 });
        }
    }

    render() {
        // Redraw entire canvas
        for (let y = 0; y < this.height; y++) {
            for (let x = 0; x < this.width; x++) {
                this.renderPixel(x, y);
            }
        }
        this.drawGridLines();
    }

    renderPixel(x, y) {
        this.ctx.fillStyle = this.grid[y][x];
        this.ctx.fillRect(
            x * this.pixelSize,
            y * this.pixelSize,
            this.pixelSize,
            this.pixelSize
        );
    }

    drawGridLines() {
        // Draw light grid lines for visibility
        this.ctx.strokeStyle = 'rgba(0, 0, 0, 0.1)';
        this.ctx.lineWidth = 1;

        // Vertical lines
        for (let i = 0; i <= this.width; i++) {
            this.ctx.beginPath();
            this.ctx.moveTo(i * this.pixelSize, 0);
            this.ctx.lineTo(i * this.pixelSize, this.height * this.pixelSize);
            this.ctx.stroke();
        }

        // Horizontal lines
        for (let i = 0; i <= this.height; i++) {
            this.ctx.beginPath();
            this.ctx.moveTo(0, i * this.pixelSize);
            this.ctx.lineTo(this.width * this.pixelSize, i * this.pixelSize);
            this.ctx.stroke();
        }
    }

    setupEventListeners() {
        let isDrawing = false;

        const startDrawing = (e) => {
            isDrawing = true;
            this.handleDraw(e);
        };

        const stopDrawing = () => {
            isDrawing = false;
        };

        const continueDrawing = (e) => {
            if (isDrawing) {
                this.handleDraw(e);
            }
        };

        // Mouse events
        this.canvas.addEventListener('mousedown', startDrawing);
        this.canvas.addEventListener('mousemove', continueDrawing);
        this.canvas.addEventListener('mouseup', stopDrawing);
        this.canvas.addEventListener('mouseleave', stopDrawing);

        // Touch events for mobile
        this.canvas.addEventListener('touchstart', (e) => {
            e.preventDefault();
            isDrawing = true;
            this.handleDraw(e.touches[0]);
        });

        this.canvas.addEventListener('touchmove', (e) => {
            e.preventDefault();
            if (isDrawing) {
                this.handleDraw(e.touches[0]);
            }
        });

        this.canvas.addEventListener('touchend', (e) => {
            e.preventDefault();
            isDrawing = false;
        });
    }

    handleDraw(e) {
        const rect = this.canvas.getBoundingClientRect();
        const x = Math.floor((e.clientX - rect.left) / this.pixelSize);
        const y = Math.floor((e.clientY - rect.top) / this.pixelSize);

        switch (this.tool) {
            case 'pencil':
                this.setPixel(x, y, this.currentColor);
                break;
            case 'eraser':
                this.setPixel(x, y, this.backgroundColor);
                break;
            case 'fill':
                const targetColor = this.getPixel(x, y);
                if (targetColor !== null) {
                    this.fill(x, y, targetColor, this.currentColor);
                }
                break;
            case 'eyedropper':
                const pickedColor = this.getPixel(x, y);
                if (pickedColor !== null) {
                    this.pickColor(pickedColor);
                }
                break;
        }
    }

    setTool(tool) {
        this.tool = tool;
    }

    setCurrentColor(color) {
        this.currentColor = color;
    }

    setBackgroundColor(color) {
        // Update background color and redraw grid
        const oldBg = this.backgroundColor;
        this.backgroundColor = color;

        // Replace all pixels with old background color
        for (let y = 0; y < this.height; y++) {
            for (let x = 0; x < this.width; x++) {
                if (this.grid[y][x] === oldBg) {
                    this.grid[y][x] = color;
                }
            }
        }
        this.render();
    }

    pickColor(color) {
        // Update current color and UI when color is picked with eyedropper
        this.currentColor = color;

        // Update color input and hex display
        const drawColorInput = document.getElementById('drawColor');
        const drawColorHex = document.getElementById('drawColorHex');
        if (drawColorInput) {
            drawColorInput.value = color;
        }
        if (drawColorHex) {
            drawColorHex.textContent = color.toUpperCase();
        }
    }

    // Export grid as JSON
    exportData() {
        return {
            width: this.width,
            height: this.height,
            pixels: JSON.parse(JSON.stringify(this.grid)) // Deep copy
        };
    }

    // Import grid from JSON
    importData(data) {
        if (data.width !== this.width || data.height !== this.height) {
            console.warn('Grid size mismatch');
            return;
        }
        this.grid = JSON.parse(JSON.stringify(data.pixels)); // Deep copy
        this.render();
    }
}
