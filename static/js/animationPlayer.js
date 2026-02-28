/**
 * AnimationPlayer - Animation preview/playback controller
 * Manages playing, pausing, and stopping frame animations
 */

class AnimationPlayer {
    constructor(frameManager, pixelGrid) {
        this.frameManager = frameManager;
        this.pixelGrid = pixelGrid;
        this.isPlaying = false;
        this.currentPlaybackFrame = 0;
        this.frameDuration = 200;  // ms, matches GIF export default
        this.playbackInterval = null;
        this.speedMultiplier = 1.0;
    }

    play() {
        if (this.isPlaying) return;

        const frames = this.frameManager.frames;
        if (frames.length <= 1) {
            alert('Add more frames to preview animation!');
            return;
        }

        this.isPlaying = true;

        // Start from current frame
        this.playbackInterval = setInterval(() => {
            this.nextFrame();
        }, this.frameDuration / this.speedMultiplier);

        this.updateUI();
    }

    pause() {
        if (!this.isPlaying) return;

        this.isPlaying = false;
        if (this.playbackInterval) {
            clearInterval(this.playbackInterval);
            this.playbackInterval = null;
        }

        this.updateUI();
    }

    stop() {
        this.isPlaying = false;
        if (this.playbackInterval) {
            clearInterval(this.playbackInterval);
            this.playbackInterval = null;
        }

        // Reset to first frame
        this.currentPlaybackFrame = 0;
        this.frameManager.selectFrame(0);

        this.updateUI();
    }

    nextFrame() {
        const frames = this.frameManager.frames;
        this.currentPlaybackFrame = (this.currentPlaybackFrame + 1) % frames.length;
        this.frameManager.selectFrame(this.currentPlaybackFrame);
        this.updateUI();
    }

    setSpeed(multiplier) {
        this.speedMultiplier = multiplier;

        // If currently playing, restart interval with new speed
        if (this.isPlaying) {
            clearInterval(this.playbackInterval);
            this.playbackInterval = setInterval(() => {
                this.nextFrame();
            }, this.frameDuration / this.speedMultiplier);
        }
    }

    updateUI() {
        // Update frame counter
        const frameCounter = document.getElementById('frameCounter');
        if (frameCounter) {
            const total = this.frameManager.frames.length;
            const current = this.currentPlaybackFrame + 1;

            let status = '';
            if (this.isPlaying) {
                status = ' (Playing)';
            } else if (this.currentPlaybackFrame !== this.frameManager.currentFrameIndex) {
                status = ' (Paused)';
            }

            frameCounter.textContent = `Frame ${current}/${total}${status}`;
        }

        // Update play/pause/stop button states
        const playBtn = document.getElementById('playBtn');
        const pauseBtn = document.getElementById('pauseBtn');
        const stopBtn = document.getElementById('stopBtn');

        if (playBtn) playBtn.disabled = this.isPlaying;
        if (pauseBtn) pauseBtn.disabled = !this.isPlaying;
        if (stopBtn) stopBtn.disabled = !this.isPlaying && this.currentPlaybackFrame === 0;

        // Update frame list to highlight playing frame
        if (this.isPlaying) {
            this.frameManager.updateFrameList(this.currentPlaybackFrame);
        } else {
            this.frameManager.updateFrameList();
        }
    }

    // Call this when frames are added/deleted to update UI
    onFramesChanged() {
        // Stop if only one frame left
        if (this.frameManager.frames.length <= 1 && this.isPlaying) {
            this.stop();
        }

        this.updateUI();
    }
}
