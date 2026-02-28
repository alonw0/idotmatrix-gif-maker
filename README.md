# iDotMatrix Pixel Art Editor

A web-based pixel art editor designed for the iDotMatrix device. Create pixel art from scratch with 16x16 or 32x32 grids, convert photos to pixel art, and export as PNG or animated GIF.

## Features

- **Flexible Grid Size**: Choose between 16x16 or 32x32 grid
- **Drawing Tools**: Interactive canvas with pencil, eyedropper, fill, and eraser tools
- **Color Picker**: Choose any color for drawing and background
- **Eyedropper Tool**: Click any pixel to pick its color
- **Preset Colors**: Quick access to 10 common colors
- **Image Import**: Upload any image and automatically resize to current grid size
- **Multi-Frame Animation**: Create animated GIFs with multiple frames
- **Animation Preview**: Play, pause, and preview animations before exporting
- **Bluetooth Connectivity**: Send pixel art directly to iDotMatrix devices (experimental)
- **Export Options**: Save as PNG or animated GIF at actual grid size
- **Responsive Design**: Works on desktop and tablet devices
- **Keyboard Shortcuts**: P (pencil), I (eyedropper), F (fill), E (eraser)

## Installation

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Dependencies:
- Pillow >= 10.0.0 (image processing)
- Flask >= 3.0.0 (web server)

## Usage

### 1. Start the Server

```bash
source venv/bin/activate  # Activate venv if not already active
python app.py
```

The server will start on **http://localhost:5001**

### 2. Open in Browser

Navigate to: **http://localhost:5001**

### 3. Grid Size

- **16x16**: Standard size for iDotMatrix device
- **32x32**: Higher resolution for more detailed pixel art
- Changing grid size will clear the canvas (you'll be prompted to confirm)
- Imported images are automatically resized to match current grid size

### 4. Drawing Tools

- **Pencil** (P): Click or drag to draw pixels
- **Eyedropper** (I): Click on any pixel to pick its color
- **Fill** (F): Flood fill - click to fill connected areas with current color
- **Eraser** (E): Click or drag to erase pixels (sets to background color)
- **Clear**: Clear entire canvas

### 5. Color Selection

- **Draw Color**: Click the color input to choose drawing color
- **Background Color**: Click to set canvas background
- **Preset Swatches**: Click any preset to quickly select that color

### 6. Image Import

1. Click **"Import Image"** button
2. Select any image file (PNG, JPG, GIF, etc.)
3. Image will be automatically resized to current grid size and loaded into canvas

### 7. Creating Animations

1. Draw your first frame
2. Click **"+ Add Frame"** to create a new frame
3. Draw on the new frame
4. Repeat to create multi-frame animation
5. Click frame thumbnails to switch between frames
6. Hover over frames and click X to delete (minimum 1 frame)

### 8. Animation Preview

Preview your animation before exporting to see how it will look:

1. **Play**: Click the **▶️ Play** button to start the animation preview
   - Animation will cycle through all frames automatically
   - Requires at least 2 frames to play
   - Currently playing frame is highlighted with a green border
2. **Pause**: Click **⏸️ Pause** to pause at the current frame
   - Resume playback by clicking Play again
3. **Stop**: Click **⏹️ Stop** to stop and return to the first frame
4. **Speed Control**: Adjust the speed slider to change playback speed
   - Range: 0.5x (slower) to 2x (faster)
   - Default: 1x (200ms per frame, matching GIF export)
5. **Frame Counter**: Shows current frame number and playback status
   - Example: "Frame 3/5 (Playing)"

### 9. Bluetooth Connectivity (Experimental)

Send pixel art and animations directly to iDotMatrix devices via Bluetooth.

#### Platform Support

- ✅ **Linux**: Full support (recommended)
- ✅ **macOS**: Full support
- ⚠️ **Windows**: Experimental (connection issues common)

#### Installation

1. **Install Bluetooth dependencies:**
   ```bash
   pip install -r requirements-bluetooth.txt
   ```

2. **Platform-specific setup:**

   **Linux:**
   ```bash
   # Ensure BlueZ is installed
   sudo apt-get install bluetooth bluez

   # Add user to bluetooth group (may be needed)
   sudo usermod -a -G bluetooth $USER
   ```

   **macOS:**
   - No additional setup required
   - Grant Bluetooth permissions when prompted

   **Windows:**
   - Experimental - may not work reliably
   - Requires Windows 10 build 15063 or later

3. **Restart the Flask server:**
   ```bash
   python app.py
   ```

#### Usage

1. **Check Availability**: Bluetooth section appears in sidebar if dependencies installed
2. **Scan**: Click "🔍 Scan for Devices" (takes ~10 seconds)
3. **Connect**: Select device from dropdown and click "Connect"
4. **Send**:
   - "📤 Send Current Frame" - Upload current frame as static image
   - "🎬 Send Animation" - Upload all frames as GIF animation
5. **Disconnect**: Click "🔌 Disconnect" when done

#### Troubleshooting

**"Bluetooth not available" message:**
- Check dependencies: `pip list | grep -E "bleak|idotmatrix"`
- Reinstall: `pip install -r requirements-bluetooth.txt`

**No devices found:**
- Ensure iDotMatrix device is powered on and in pairing mode
- Device is within Bluetooth range (~10 meters)
- Try scanning again (sometimes takes multiple attempts)

**Connection fails:**
- Try disconnecting and reconnecting
- Restart iDotMatrix device
- Restart Flask server
- On Windows: Unpair device from system Bluetooth settings first

**Upload fails:**
- Check connection is still active
- Try reconnecting
- Ensure grid size matches device (16x16 recommended)

#### Technical Details

- Uses `python3-idotmatrix-client` library (archived but functional)
- Backend-managed Bluetooth (Flask server handles BLE, not browser)
- Async operations bridged with asyncio
- Graceful degradation - app works without Bluetooth installed

### 10. Exporting

- **Export PNG**: Saves current frame as PNG at actual grid size (16x16 or 32x32)
- **Export GIF**: Saves all frames as animated GIF (200ms per frame, infinite loop)

## Project Structure

```
gif-maker/
├── app.py                       # Flask web server
├── requirements.txt             # Python dependencies
├── venv/                        # Virtual environment (created locally)
├── static/                      # Frontend files
│   ├── index.html              # Main web interface
│   ├── css/
│   │   └── style.css           # UI styling
│   └── js/
│       ├── grid.js             # 16x16 canvas drawing logic
│       ├── frameManager.js     # Multi-frame management
│       ├── animationPlayer.js  # Animation preview/playback
│       ├── imageImport.js      # Image upload handler
│       ├── export.js           # PNG/GIF export
│       ├── colorPicker.js      # Color selection UI
│       └── app.js              # Main controller
├── src/
│   ├── image_processor.py      # Image import/resize to 16x16
│   ├── pixel_renderer.py       # Render pixel grids as images
│   ├── frames.py               # (Old clawd ASCII frames - ignore)
│   ├── colors.py               # (Old color system - ignore)
│   ├── renderer.py             # (Old ASCII renderer - ignore)
│   └── gif_generator.py        # (Old GIF generator - ignore)
└── output/                      # Downloaded files go here
```

## API Endpoints

The Flask backend provides three API endpoints:

### POST /api/import-image
Upload an image file and receive 16x16 pixel data.

**Request**: `multipart/form-data` with image file

**Response**:
```json
{
  "success": true,
  "pixels": [
    ["#FF0000", "#00FF00", ...],  // 16 hex colors per row
    ...                            // 16 rows total
  ]
}
```

### POST /api/export-png
Convert pixel grid to PNG file.

**Request**:
```json
{
  "width": 16,
  "height": 16,
  "pixels": [[...], ...]
}
```

**Response**: PNG file download (16x16 pixels)

### POST /api/export-gif
Convert multiple frames to animated GIF.

**Request**:
```json
{
  "frames": [
    {"width": 16, "height": 16, "pixels": [[...], ...]},
    {"width": 16, "height": 16, "pixels": [[...], ...]}
  ],
  "duration": 200,  // ms per frame
  "loop": 0         // 0 = infinite
}
```

**Response**: GIF file download

## Technical Details

- **Grid Sizes**: 16x16 or 32x32 pixels (selectable)
- **Display Size**: ~512x512px canvas (scaled for visibility: 32px per pixel for 16x16, 16px per pixel for 32x32)
- **Export Size**: Actual grid size (16x16px or 32x32px files)
- **Color Format**: RGB hex strings (#RRGGBB)
- **No Transparency**: All colors are solid (no alpha channel)
- **Image Resampling**: LANCZOS algorithm for high-quality downscaling

## Keyboard Shortcuts

- **P**: Select Pencil tool
- **I**: Select Eyedropper tool
- **F**: Select Fill tool
- **E**: Select Eraser tool

## Tips

1. **Grid Size Selection**:
   - Use **16x16** for standard iDotMatrix display
   - Use **32x32** for more detailed artwork or when you need finer control
2. **Photo Conversion**: For best results converting photos, use high-contrast images with clear subjects
3. **Animation**: Keep animations simple with 3-6 frames for smooth looping
4. **Animation Preview**: Use the preview feature to test your animation timing before exporting to GIF
5. **Color Limit**: While you can use any color, limiting your palette creates a more cohesive retro look
6. **Frame Thumbnails**: Click thumbnails to switch frames, hover to see delete button
7. **Eyedropper**: Use the eyedropper tool to quickly pick colors from imported images

## Troubleshooting

### Port Already in Use
If port 5001 is already in use, edit `app.py` line 133 to use a different port:
```python
app.run(debug=True, host='0.0.0.0', port=5002)  # Change to 5002 or any available port
```

### Virtual Environment Issues
Make sure to activate the virtual environment before running:
```bash
source venv/bin/activate
```

### Image Import Not Working
- Check that the file is a valid image format
- Try a smaller file size (< 16MB)
- Check browser console for JavaScript errors

## Future Enhancements

- Undo/redo functionality
- Save/load projects
- More drawing tools (line, rectangle, circle)
- Custom frame timing per frame
- Onion skinning for animation
- Advanced Bluetooth features (brightness control, device info)

## License

This project generates pixel art for the iDotMatrix device.

## Old Files (Can Be Ignored)

The following files are from the previous "clawd dancing" project and are not used by the pixel art editor:
- `main.py` - Old ASCII GIF generator
- `src/frames.py` - ASCII art frames
- `src/colors.py` - ASCII color system
- `src/renderer.py` - ASCII renderer
- `src/gif_generator.py` - Old GIF logic

The new pixel art editor uses:
- `app.py` - New Flask server
- `src/image_processor.py` - Image handling
- `src/pixel_renderer.py` - Pixel grid rendering
- All files in `static/` directory
