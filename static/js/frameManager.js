/**
 * FrameManager - Multi-frame management for GIF creation
 * Handles frame addition, deletion, switching, and thumbnails
 */

class FrameManager {
    constructor(pixelGrid) {
        this.pixelGrid = pixelGrid;
        this.frames = []; // Array of frame data objects
        this.currentFrameIndex = -1;
        this.animationPlayer = null; // Reference to AnimationPlayer

        // Create first frame
        this.addFrame();
    }

    setAnimationPlayer(animationPlayer) {
        this.animationPlayer = animationPlayer;
    }

    addFrame() {
        // Save current grid state as a frame
        const frameData = this.pixelGrid.exportData();
        this.frames.push(frameData);
        this.currentFrameIndex = this.frames.length - 1;
        this.updateFrameList();

        // Notify animation player of frame change
        if (this.animationPlayer) {
            this.animationPlayer.onFramesChanged();
        }
    }

    selectFrame(index) {
        if (index >= 0 && index < this.frames.length) {
            // Save current frame state first
            this.frames[this.currentFrameIndex] = this.pixelGrid.exportData();

            // Load selected frame
            this.currentFrameIndex = index;
            this.pixelGrid.importData(this.frames[index]);
            this.updateFrameList();
        }
    }

    deleteFrame(index) {
        if (this.frames.length > 1) {
            this.frames.splice(index, 1);

            // Adjust current frame index if needed
            if (this.currentFrameIndex >= this.frames.length) {
                this.currentFrameIndex = this.frames.length - 1;
            } else if (this.currentFrameIndex > index) {
                this.currentFrameIndex--;
            }

            this.pixelGrid.importData(this.frames[this.currentFrameIndex]);
            this.updateFrameList();

            // Notify animation player of frame change
            if (this.animationPlayer) {
                this.animationPlayer.onFramesChanged();
            }
        } else {
            alert('Cannot delete the last frame!');
        }
    }

    updateFrameList(playingFrameIndex = null) {
        const frameListEl = document.getElementById('frameList');
        frameListEl.innerHTML = '';

        this.frames.forEach((frame, index) => {
            const frameDiv = document.createElement('div');
            let classes = 'frame-thumb';
            if (index === this.currentFrameIndex) classes += ' active';
            if (playingFrameIndex !== null && index === playingFrameIndex) classes += ' playing';
            frameDiv.className = classes;

            // Create thumbnail canvas
            const thumbCanvas = document.createElement('canvas');
            thumbCanvas.width = 64;
            thumbCanvas.height = 64;
            const ctx = thumbCanvas.getContext('2d');

            // Draw frame thumbnail (4px per pixel for 64x64 thumb of 16x16 grid)
            const pixelSize = 4;
            for (let y = 0; y < frame.height; y++) {
                for (let x = 0; x < frame.width; x++) {
                    ctx.fillStyle = frame.pixels[y][x];
                    ctx.fillRect(x * pixelSize, y * pixelSize, pixelSize, pixelSize);
                }
            }

            // Add click handler for selecting frame
            thumbCanvas.addEventListener('click', () => this.selectFrame(index));

            // Add delete button (only show if more than 1 frame)
            if (this.frames.length > 1) {
                const deleteBtn = document.createElement('button');
                deleteBtn.className = 'delete-btn';
                deleteBtn.textContent = '×';
                deleteBtn.addEventListener('click', (e) => {
                    e.stopPropagation();
                    if (confirm('Delete this frame?')) {
                        this.deleteFrame(index);
                    }
                });
                frameDiv.appendChild(deleteBtn);
            }

            frameDiv.appendChild(thumbCanvas);
            frameListEl.appendChild(frameDiv);
        });
    }

    getAllFrames() {
        // Save current frame first
        this.frames[this.currentFrameIndex] = this.pixelGrid.exportData();
        return this.frames;
    }
}
