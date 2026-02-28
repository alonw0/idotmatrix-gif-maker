/**
 * ImageImporter - Image upload and processing
 * Handles file upload and populates grid with resized image
 */

class ImageImporter {
    constructor(pixelGrid) {
        this.pixelGrid = pixelGrid;
    }

    async handleFileUpload(file) {
        if (!file) {
            alert('No file selected');
            return;
        }

        if (!file.type.startsWith('image/')) {
            alert('Please select an image file');
            return;
        }

        const formData = new FormData();
        formData.append('image', file);
        formData.append('size', this.pixelGrid.width); // Send current grid size

        try {
            const response = await fetch('/api/import-image', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                // data.pixels is an NxN array of hex colors
                this.pixelGrid.importData({
                    width: this.pixelGrid.width,
                    height: this.pixelGrid.height,
                    pixels: data.pixels
                });
            } else {
                alert('Failed to import image: ' + data.error);
            }
        } catch (error) {
            alert('Error uploading image: ' + error.message);
        }
    }
}
