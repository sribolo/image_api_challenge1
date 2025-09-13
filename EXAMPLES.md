# API Examples and Usage

This document provides practical examples of how to use the Image Processing API.

## Prerequisites

Make sure the API is running:
```bash
python3 app.py
```

The API will be available at `http://127.0.0.1:5000`

## Example 1: Basic Image Upload and Processing

### Step 1: Upload an Image

```bash
curl -X POST \
  -F "file=@/path/to/your/image.jpg" \
  http://127.0.0.1:5000/api/images
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "message": "Image uploaded successfully. Processing started."
}
```

### Step 2: Check Processing Status

```bash
curl http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000
```

**Response (while processing):**
```json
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
```

### Step 3: Download Thumbnails

```bash
# Download small thumbnail
curl -O http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/small

# Download medium thumbnail
curl -O http://127.0.0.1:5000/api/images/550e8400-e29b-41d4-a716-446655440000/thumbnails/medium
```

## Example 2: Python Integration

```python
import requests
import time
import json

class ImageProcessor:
    def __init__(self, base_url="http://127.0.0.1:5000/api"):
        self.base_url = base_url
    
    def upload_image(self, image_path):
        """Upload an image and return the image ID."""
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{self.base_url}/images", files=files)
        
        if response.status_code == 202:
            return response.json()['id']
        else:
            raise Exception(f"Upload failed: {response.json()}")
    
    def wait_for_processing(self, image_id, timeout=300):
        """Wait for image processing to complete."""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            response = requests.get(f"{self.base_url}/images/{image_id}")
            data = response.json()
            
            if data['status'] == 'success':
                return data['data']
            elif data['status'] == 'failed':
                raise Exception(f"Processing failed: {data['error']}")
            
            time.sleep(2)  # Wait 2 seconds before checking again
        
        raise TimeoutError("Processing timeout")
    
    def get_thumbnail_url(self, image_id, size='small'):
        """Get thumbnail URL."""
        return f"{self.base_url}/images/{image_id}/thumbnails/{size}"
    
    def process_image(self, image_path):
        """Complete image processing workflow."""
        print(f"Uploading {image_path}...")
        image_id = self.upload_image(image_path)
        print(f"Image ID: {image_id}")
        
        print("Waiting for processing...")
        result = self.wait_for_processing(image_id)
        
        print(f"Processing complete!")
        print(f"Caption: {result['caption']}")
        print(f"Dimensions: {result['metadata']['width']}x{result['metadata']['height']}")
        print(f"File size: {result['metadata']['size_bytes']} bytes")
        print(f"Small thumbnail: {self.get_thumbnail_url(image_id, 'small')}")
        print(f"Medium thumbnail: {self.get_thumbnail_url(image_id, 'medium')}")
        
        return result

# Usage
processor = ImageProcessor()
result = processor.process_image('my_image.jpg')
```

## Example 3: JavaScript/Node.js Integration

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

class ImageProcessor {
    constructor(baseUrl = 'http://127.0.0.1:5000/api') {
        this.baseUrl = baseUrl;
    }
    
    async uploadImage(imagePath) {
        const form = new FormData();
        form.append('file', fs.createReadStream(imagePath));
        
        const response = await axios.post(`${this.baseUrl}/images`, form, {
            headers: form.getHeaders()
        });
        
        if (response.status === 202) {
            return response.data.id;
        } else {
            throw new Error(`Upload failed: ${response.data.error}`);
        }
    }
    
    async waitForProcessing(imageId, timeout = 300000) {
        const startTime = Date.now();
        
        while (Date.now() - startTime < timeout) {
            const response = await axios.get(`${this.baseUrl}/images/${imageId}`);
            const data = response.data;
            
            if (data.status === 'success') {
                return data.data;
            } else if (data.status === 'failed') {
                throw new Error(`Processing failed: ${data.error}`);
            }
            
            await new Promise(resolve => setTimeout(resolve, 2000));
        }
        
        throw new Error('Processing timeout');
    }
    
    getThumbnailUrl(imageId, size = 'small') {
        return `${this.baseUrl}/images/${imageId}/thumbnails/${size}`;
    }
    
    async processImage(imagePath) {
        console.log(`Uploading ${imagePath}...`);
        const imageId = await this.uploadImage(imagePath);
        console.log(`Image ID: ${imageId}`);
        
        console.log('Waiting for processing...');
        const result = await this.waitForProcessing(imageId);
        
        console.log('Processing complete!');
        console.log(`Caption: ${result.caption}`);
        console.log(`Dimensions: ${result.metadata.width}x${result.metadata.height}`);
        console.log(`File size: ${result.metadata.size_bytes} bytes`);
        console.log(`Small thumbnail: ${this.getThumbnailUrl(imageId, 'small')}`);
        console.log(`Medium thumbnail: ${this.getThumbnailUrl(imageId, 'medium')}`);
        
        return result;
    }
}

// Usage
async function main() {
    const processor = new ImageProcessor();
    try {
        const result = await processor.processImage('my_image.jpg');
    } catch (error) {
        console.error('Error:', error.message);
    }
}

main();
```

## Example 4: Batch Processing

```python
import requests
import time
import os
from pathlib import Path

def batch_process_images(image_directory):
    """Process all images in a directory."""
    processor = ImageProcessor()
    results = []
    
    image_extensions = {'.jpg', '.jpeg', '.png'}
    image_files = [f for f in os.listdir(image_directory) 
                   if Path(f).suffix.lower() in image_extensions]
    
    print(f"Found {len(image_files)} images to process")
    
    for i, filename in enumerate(image_files, 1):
        image_path = os.path.join(image_directory, filename)
        print(f"\nProcessing {i}/{len(image_files)}: {filename}")
        
        try:
            result = processor.process_image(image_path)
            results.append({
                'filename': filename,
                'success': True,
                'image_id': result['image_id'],
                'caption': result['caption']
            })
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            results.append({
                'filename': filename,
                'success': False,
                'error': str(e)
            })
    
    return results

# Usage
results = batch_process_images('/path/to/images')
successful = [r for r in results if r['success']]
failed = [r for r in results if not r['success']]

print(f"\nProcessed {len(successful)} successfully, {len(failed)} failed")
```

## Example 5: Error Handling

```python
import requests

def safe_upload_image(image_path):
    """Upload image with comprehensive error handling."""
    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post('http://127.0.0.1:5000/api/images', files=files)
        
        if response.status_code == 202:
            return response.json()
        elif response.status_code == 400:
            error_data = response.json()
            if 'File too large' in error_data['error']:
                return {'error': 'File too large. Please use a smaller image.'}
            elif 'Unsupported format' in error_data['error']:
                return {'error': 'Unsupported format. Please use JPEG or PNG.'}
            else:
                return {'error': f"Bad request: {error_data['error']}"}
        elif response.status_code == 500:
            return {'error': 'Server error. Please try again later.'}
        else:
            return {'error': f"Unexpected error: {response.status_code}"}
    
    except FileNotFoundError:
        return {'error': 'Image file not found.'}
    except requests.exceptions.ConnectionError:
        return {'error': 'Cannot connect to server. Is the API running?'}
    except Exception as e:
        return {'error': f"Unexpected error: {str(e)}"}

# Usage
result = safe_upload_image('my_image.jpg')
if 'error' in result:
    print(f"Upload failed: {result['error']}")
else:
    print(f"Upload successful: {result['id']}")
```

## Example 6: Monitoring and Statistics

```python
import requests
import time

def monitor_processing():
    """Monitor processing statistics."""
    while True:
        try:
            response = requests.get('http://127.0.0.1:5000/api/stats')
            stats = response.json()
            
            print(f"\nProcessing Statistics:")
            print(f"Total images: {stats['total']}")
            print(f"Completed: {stats['completed']}")
            print(f"Failed: {stats['failed']}")
            print(f"Processing: {stats['processing']}")
            print(f"Success rate: {stats['success_rate']}%")
            print(f"Average file size: {stats['average_file_size_bytes']/1024:.1f} KB")
            
            if stats['processing'] > 0:
                print("Images are currently being processed...")
            else:
                print("No images currently processing.")
            
            time.sleep(10)  # Check every 10 seconds
        
        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            break
        except Exception as e:
            print(f"Error monitoring: {e}")
            time.sleep(5)

# Usage
monitor_processing()
```

## Example 7: Web Interface Usage

### Access the Web Interface

1. **Home Page**: http://127.0.0.1:5000/
   - View recent processed images
   - Click "View Details" for individual images

2. **Upload Page**: http://127.0.0.1:5000/upload
   - Upload new images through the web form

3. **All Images Page**: http://127.0.0.1:5000/images
   - View all images with status and thumbnails
   - Auto-refreshes every 5 seconds

4. **Statistics Page**: http://127.0.0.1:5000/stats
   - View processing statistics and charts
   - Auto-refreshes every 10 seconds

5. **Image Details Page**: http://127.0.0.1:5000/image/{image-id}
   - Detailed view of individual images
   - Full metadata and thumbnail URLs

## Example 8: Testing the API

```bash
# Test all endpoints
echo "Testing API endpoints..."

# 1. Test statistics
echo "1. Getting statistics..."
curl -s http://127.0.0.1:5000/api/stats | jq

# 2. Test listing images
echo "2. Listing images..."
curl -s http://127.0.0.1:5000/api/images | jq

# 3. Test upload (replace with actual image)
echo "3. Uploading image..."
UPLOAD_RESPONSE=$(curl -s -X POST -F "file=@test_image.jpg" http://127.0.0.1:5000/api/images)
echo $UPLOAD_RESPONSE | jq

# 4. Extract image ID and test details
IMAGE_ID=$(echo $UPLOAD_RESPONSE | jq -r '.id')
echo "4. Getting image details for ID: $IMAGE_ID"
curl -s http://127.0.0.1:5000/api/images/$IMAGE_ID | jq

# 5. Test thumbnail
echo "5. Testing thumbnail..."
curl -s -I http://127.0.0.1:5000/api/images/$IMAGE_ID/thumbnails/small

echo "API testing complete!"
```

## Example 9: Production Deployment

```bash
# Using Gunicorn for production
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app

# Using Docker
cat > Dockerfile << EOF
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
EOF

docker build -t image-processing-api .
docker run -p 5000:5000 image-processing-api
```

These examples demonstrate various ways to interact with the Image Processing API, from simple curl commands to full integration in Python and JavaScript applications.
