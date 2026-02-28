# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A web-based pixel art editor for creating and exporting PNG/GIF images, with optional Bluetooth connectivity to iDotMatrix LED matrix devices. The app runs as a Flask server serving a single-page canvas-based frontend.

## Setup & Running

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: Bluetooth support (Linux/macOS recommended)
pip install -r requirements-bluetooth.txt

# Start the server
python app.py
# Opens at http://localhost:5001
```

## Architecture

### Backend (Python/Flask)

`app.py` is the Flask entry point (port 5001). It wires together two core processors:

- `src/image_processor.py` — `ImageProcessor`: handles file uploads, image resizing (LANCZOS), and conversion between PIL Images and 2D hex color arrays (`#RRGGBB`)
- `src/pixel_renderer.py` — `PixelRenderer`: converts grid data to PIL Images and assembles animated GIFs

Bluetooth is a conditional feature: `src/bluetooth_manager.py` (real) vs `src/bluetooth_manager_mock.py` (testing). `src/bluetooth_utils.py` handles platform detection. The manager uses a singleton pattern with an async/sync bridge (`_run_async()`) for the underlying `idotmatrix` BLE library.

**API surface:**
- `POST /api/import-image` — upload → resize → return 2D hex array
- `POST /api/export-png` — hex grid → PNG download
- `POST /api/export-gif` — frames array → animated GIF download (200ms/frame, infinite loop)
- `GET/POST /api/bluetooth/*` — scan, connect, disconnect, send-frame, send-animation

### Frontend (Vanilla JS)

`static/index.html` loads modular class-based JS files. `app.js` is the main controller that initializes and wires all modules:

| File | Class | Responsibility |
|------|-------|----------------|
| `grid.js` | `PixelGrid` | Canvas rendering, drawing tools, flood fill, state (2D hex array) |
| `frameManager.js` | `FrameManager` | Multi-frame storage, thumbnails, frame CRUD |
| `animationPlayer.js` | `AnimationPlayer` | Playback with speed control (0.5x–2x) |
| `colorPicker.js` | `ColorPicker` | Draw/background colors, 10 presets |
| `imageImport.js` | `ImageImporter` | File upload → grid population |
| `export.js` | `Exporter` | PNG/GIF download via backend API |
| `bluetooth.js` | `BluetoothController` | BLE device UI and API calls |

**Grid state** is a 2D array of hex color strings. Canvas is always rendered at 512×512px (pixel size = 512 ÷ grid dimension). Supported grid sizes: 16×16 and 32×32.

**Drawing tools:** Pencil (P), Eraser (E), Fill/Flood (F), Eyedropper (I). Flood fill uses a stack-based (non-recursive) algorithm.

## Ignored Legacy Files

`main.py` and `src/frames.py`, `src/colors.py`, `src/renderer.py`, `src/gif_generator.py` are from a prior ASCII art project and are unused.
