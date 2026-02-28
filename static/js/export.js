/**
 * Exporter - PNG and GIF export functionality
 * Handles exporting current frame as PNG or all frames as GIF
 */

class Exporter {
    constructor(pixelGrid, frameManager) {
        this.pixelGrid = pixelGrid;
        this.frameManager = frameManager;
    }

    async exportPNG() {
        const gridData = this.pixelGrid.exportData();

        try {
            const response = await fetch('/api/export-png', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(gridData)
            });

            if (response.ok) {
                const blob = await response.blob();
                this.downloadFile(blob, 'pixel-art.png');
            } else {
                const error = await response.json();
                alert('Failed to export PNG: ' + error.error);
            }
        } catch (error) {
            alert('Error exporting PNG: ' + error.message);
        }
    }

    async exportGIF() {
        const frames = this.frameManager.getAllFrames();

        if (frames.length === 1) {
            alert('Add more frames to create a GIF animation! Use the "+ Add Frame" button.');
            return;
        }

        try {
            const response = await fetch('/api/export-gif', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    frames: frames,
                    duration: 200, // ms per frame
                    loop: 0 // infinite loop
                })
            });

            if (response.ok) {
                const blob = await response.blob();
                this.downloadFile(blob, 'pixel-art.gif');
            } else {
                const error = await response.json();
                alert('Failed to export GIF: ' + error.error);
            }
        } catch (error) {
            alert('Error exporting GIF: ' + error.message);
        }
    }

    downloadFile(blob, filename) {
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
}
