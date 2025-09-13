# Image Processing API Documentation

## Overview

The Image Processing API provides endpoints for uploading, processing, and retrieving images with automatic thumbnail generation, metadata extraction, and AI-powered captioning.

**Base URL:** `http://127.0.0.1:5000/api`

## Authentication

Currently, no authentication is required. All endpoints are publicly accessible.

## Rate Limiting

No rate limiting is currently implemented. Consider implementing rate limiting for production use.

## Error Responses

All error responses follow this format:

```json
{
  "error": "Error message describing what went wrong"
}
```

Common HTTP status codes:
- `200` - Success
- `202` - Accepted (processing started)
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error

## Endpoints

### 1. Upload Image

Upload an image for processing.

**Endpoint:** `POST /api/images`

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body Parameters:**
  - `file` (required): Image file (JPEG or PNG)

**Request Example:**
```bash
curl -X POST \
  -F "file=@/path/to/image.jpg" \
  http://127.0.0.1:5000/api/images
```

**Success Response (202):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "message": "Image uploaded successfully. Processing started."
}
```

**Error Responses:**

**400 - No file uploaded:**
```json
{
  "error": "No file uploaded"
}
```

**400 - Unsupported format:**
```json
{
  "error": "Unsupported format. Allowed: image/jpeg, image/jpg, image/png"
}
```

**400 - File too large:**
```json
{
  "error": "File too large. Maximum size: 52428800 bytes"
}
```

**500 - Upload failed:**
```json
{
  "error": "Upload failed: [error details]"
}
```

### 2. List All Images

Retrieve a list of all images with their processing status.

**Endpoint:** `GET /api/images`

**Request Example:**
```bash
curl http://127.0.0.1:5000/api/images
```

**Success Response (200):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "filename": "550e8400-e29b-41d4-a716-446655440000_photo.jpg",
    "status": "completed",
    "format": "JPEG",
    "width": 1920,
    "height": 1080,
    "filesize": 2048576,
    "datetime": "2024-03-10T10:00:00Z",
    "caption": "a beautiful landscape with mountains and trees",
    "error": null
  },
  {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "filename": "550e8400-e29b-41d4-a716-446655440001_image.png",
    "status": "failed",
    "format": null,
    "width": null,
    "height": null,
    "filesize": null,
    "datetime": null,
    "caption": null,
    "error": "Image processing failed: Invalid image format"
  },
  {
    "id": "550e8400-e29b-41d4-a716-446655440002",
    "filename": "550e8400-e29b-41d4-a716-446655440002_upload.jpg",
    "status": "processing",
    "format": null,
    "width": null,
    "height": null,
    "filesize": null,
    "datetime": null,
    "caption": null,
    "error": null
  }
]
```

### 3. Get Image Details

Get detailed information about a specific image.

**Endpoint:** `GET /api/images/{id}`

**Path Parameters:**
- `id` (required): Image UUID

**Request Example:**
```bash
curl http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000
```

**Success Response (200):**
```json
{
  "status": "success",
  "data": {
    "image_id": "550e8400-e29b-41d4-a716-446655440000",
    "original_name": "550e8400-e29b-41d4-a716-446655440000_photo.jpg",
    "processed_at": "2024-03-10T10:00:00Z",
    "caption": "a beautiful landscape with mountains and trees",
    "metadata": {
      "width": 1920,
      "height": 1080,
      "format": "JPEG",
      "size_bytes": 2048576
    },
    "thumbnails": {
      "small": "/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/small",
      "medium": "/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/medium"
    }
  },
  "error": null
}
```

**Failed Image Response (200):**
```json
{
  "status": "failed",
  "data": null,
  "error": "Image processing failed: Invalid image format"
}
```

**Error Responses:**

**404 - Image not found:**
```json
{
  "error": "Not found"
}
```

### 4. Get Thumbnail

Retrieve a thumbnail image.

**Endpoint:** `GET /api/images/{id}/thumbnails/{size}`

**Path Parameters:**
- `id` (required): Image UUID
- `size` (required): Thumbnail size (`small` or `medium`)

**Request Example:**
```bash
curl http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/small
```

**Success Response (200):**
- **Content-Type:** `image/jpeg`
- **Body:** Thumbnail image data

**Error Response (404):**
```json
{
  "error": "Thumbnail not found"
}
```

### 5. Get Statistics

Retrieve processing statistics and metrics.

**Endpoint:** `GET /api/stats`

**Request Example:**
```bash
curl http://127.0.0.1:5000/api/stats
```

**Success Response (200):**
```json
{
  "total": 100,
  "completed": 85,
  "failed": 10,
  "processing": 5,
  "success_rate": 85.0,
  "average_file_size_bytes": 1024000.5
}
```

## Processing Status

Images can have the following statuses:

- **`processing`**: Image is currently being processed
- **`completed`**: Processing finished successfully
- **`failed`**: Processing failed with an error

## Supported Image Formats

- **JPEG** (.jpg, .jpeg)
- **PNG** (.png)

## File Size Limits

- **Maximum file size:** 50MB (52,428,800 bytes)
- **Recommended:** Under 10MB for optimal performance

## Thumbnail Sizes

- **Small:** 128x128 pixels
- **Medium:** 512x512 pixels

## AI Captioning

The API uses the Salesforce BLIP image-captioning-large model to generate captions for images. Captions are generated asynchronously during the processing phase.

## Example Workflows

### 1. Upload and Process an Image

```bash
# 1. Upload image
curl -X POST -F "file=@image.jpg" http://127.0.0.1:5000/api/images

# Response:
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "message": "Image uploaded successfully. Processing started."
}

# 2. Check processing status
curl http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000

# Response (when completed):
{
  "status": "success",
  "data": {
    "image_id": "550e8400-e29b-41d4-a716-446655440000",
    "original_name": "550e8400-e29b-41d4-a716-446655440000_image.jpg",
    "processed_at": "2024-03-10T10:00:00Z",
    "caption": "a person standing in front of a building",
    "metadata": {
      "width": 1920,
      "height": 1080,
      "format": "JPEG",
      "size_bytes": 2048576
    },
    "thumbnails": {
      "small": "/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/small",
      "medium": "/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/medium"
    }
  },
  "error": null
}

# 3. Get thumbnail
curl -O http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/small
```

### 2. Monitor Processing Statistics

```bash
# Get current statistics
curl http://127.0.0.1:5000/api/stats

# Response:
{
  "total": 50,
  "completed": 45,
  "failed": 3,
  "processing": 2,
  "success_rate": 93.75,
  "average_file_size_bytes": 1024000.5
}
```

## Python SDK Example

```python
import requests
import time

class ImageProcessingAPI:
    def __init__(self, base_url="http://127.0.0.1:5000/api"):
        self.base_url = base_url
    
    def upload_image(self, image_path):
        """Upload an image for processing."""
        with open(image_path, 'rb') as f:
            response = requests.post(f"{self.base_url}/images", files={'file': f})
        return response.json()
    
    def get_image_details(self, image_id):
        """Get detailed information about an image."""
        response = requests.get(f"{self.base_url}/images/{image_id}")
        return response.json()
    
    def wait_for_processing(self, image_id, timeout=300):
        """Wait for image processing to complete."""
        start_time = time.time()
        while time.time() - start_time < timeout:
            details = self.get_image_details(image_id)
            if details.get('status') in ['success', 'failed']:
                return details
            time.sleep(2)
        raise TimeoutError("Processing timeout")
    
    def get_thumbnail_url(self, image_id, size='small'):
        """Get thumbnail URL for an image."""
        return f"{self.base_url}/images/{image_id}/thumbnails/{size}"
    
    def get_statistics(self):
        """Get processing statistics."""
        response = requests.get(f"{self.base_url}/stats")
        return response.json()

# Usage example
api = ImageProcessingAPI()

# Upload image
result = api.upload_image('image.jpg')
image_id = result['id']
print(f"Uploaded image: {image_id}")

# Wait for processing
details = api.wait_for_processing(image_id)
if details['status'] == 'success':
    print(f"Caption: {details['data']['caption']}")
    print(f"Thumbnail: {api.get_thumbnail_url(image_id)}")
else:
    print(f"Processing failed: {details['error']}")
```

## JavaScript/Node.js Example

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

class ImageProcessingAPI {
    constructor(baseUrl = 'http://127.0.0.1:5000/api') {
        this.baseUrl = baseUrl;
    }
    
    async uploadImage(imagePath) {
        const form = new FormData();
        form.append('file', fs.createReadStream(imagePath));
        
        const response = await axios.post(`${this.baseUrl}/images`, form, {
            headers: form.getHeaders()
        });
        return response.data;
    }
    
    async getImageDetails(imageId) {
        const response = await axios.get(`${this.baseUrl}/images/${imageId}`);
        return response.data;
    }
    
    async waitForProcessing(imageId, timeout = 300000) {
        const startTime = Date.now();
        
        while (Date.now() - startTime < timeout) {
            const details = await this.getImageDetails(imageId);
            if (details.status === 'success' || details.status === 'failed') {
                return details;
            }
            await new Promise(resolve => setTimeout(resolve, 2000));
        }
        throw new Error('Processing timeout');
    }
    
    getThumbnailUrl(imageId, size = 'small') {
        return `${this.baseUrl}/images/${imageId}/thumbnails/${size}`;
    }
    
    async getStatistics() {
        const response = await axios.get(`${this.baseUrl}/stats`);
        return response.data;
    }
}

// Usage example
async function main() {
    const api = new ImageProcessingAPI();
    
    try {
        // Upload image
        const result = await api.uploadImage('image.jpg');
        console.log(`Uploaded image: ${result.id}`);
        
        // Wait for processing
        const details = await api.waitForProcessing(result.id);
        if (details.status === 'success') {
            console.log(`Caption: ${details.data.caption}`);
            console.log(`Thumbnail: ${api.getThumbnailUrl(result.id)}`);
        } else {
            console.log(`Processing failed: ${details.error}`);
        }
    } catch (error) {
        console.error('Error:', error.message);
    }
}

main();
```

## Troubleshooting

### Common Issues

1. **"No file uploaded" error**
   - Ensure you're sending the file with the correct field name `file`
   - Check that the file exists and is readable

2. **"Unsupported format" error**
   - Only JPEG and PNG files are supported
   - Check the file extension and MIME type

3. **"File too large" error**
   - Maximum file size is 50MB
   - Compress the image or use a smaller file

4. **"Thumbnail not found" error**
   - Image processing may have failed
   - Check the image status using the details endpoint

5. **Processing stuck in "processing" status**
   - Check the logs for error details
   - The processing may have failed silently

### Log Files

- **Application logs:** `app.log`
- **Processing logs:** `image_processing.log`

Check these files for detailed error information and processing status.
