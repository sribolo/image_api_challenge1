# Image Processing Pipeline API

A comprehensive image processing API that automatically processes images, generates thumbnails, extracts metadata, and provides AI-powered analysis through REST endpoints and web interfaces.

## 🚀 Features

- **Automatic Image Processing**: Upload images and get them processed automatically
- **Thumbnail Generation**: Creates small (128x128) and medium (512x512) thumbnails
- **Metadata Extraction**: Extracts dimensions, format, file size, and EXIF data
- **AI Captioning**: Uses Salesforce BLIP model for intelligent image captioning
- **Asynchronous Processing**: Non-blocking background processing with status tracking
- **Database Storage**: SQLite database for storing image data and processing status
- **RESTful API**: Clean REST endpoints for all operations
- **Web Interface**: User-friendly web interface for image management
- **Comprehensive Logging**: Detailed logging for monitoring and debugging
- **Error Handling**: Robust error handling for invalid images and processing failures

## 📋 Requirements

- Python 3.8+
- Flask 2.3.3
- Pillow 10.0.1
- Transformers 4.35.0
- PyTorch 2.1.0

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd image_api_challenge1
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the application:**
   - Web Interface: http://127.0.0.1:5000/
   - API Base URL: http://127.0.0.1:5000/api

## 📁 Project Structure

```
image_api_challenge1/
├── app.py                 # Main Flask application
├── database.py            # Database operations
├── image_processing.py    # Image processing pipeline
├── captioning.py          # AI captioning functionality
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   ├── index.html
│   ├── upload.html
│   ├── images.html
│   ├── stats.html
│   └── image_detail.html
├── uploads/               # Uploaded images
├── thumbnails/            # Generated thumbnails
├── images.db             # SQLite database
├── app.log               # Application logs
├── image_processing.log  # Processing logs
└── tests/                # Unit tests
```

## 🔌 API Endpoints

### 1. Upload Image
**POST** `/api/images`

Upload an image for processing.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (image file)

**Response:**
```json
{
  "id": "uuid-string",
  "status": "processing",
  "message": "Image uploaded successfully. Processing started."
}
```

**Status Codes:**
- `202` - Accepted (processing started)
- `400` - Bad Request (invalid file)
- `500` - Internal Server Error

### 2. List All Images
**GET** `/api/images`

Get a list of all processed and processing images.

**Response:**
```json
[
  {
    "id": "uuid-string",
    "filename": "original_name.jpg",
    "status": "completed",
    "format": "JPEG",
    "width": 1920,
    "height": 1080,
    "filesize": 2048576,
    "datetime": "2024-03-10T10:00:00Z",
    "caption": "A beautiful landscape",
    "error": null
  }
]
```

### 3. Get Image Details
**GET** `/api/images/{id}`

Get detailed information about a specific image.

**Response:**
```json
{
  "status": "success",
  "data": {
    "image_id": "uuid-string",
    "original_name": "photo.jpg",
    "processed_at": "2024-03-10T10:00:00Z",
    "caption": "smiling woman with long black hair wearing a necklace and orange shirt",
    "metadata": {
      "width": 1920,
      "height": 1080,
      "format": "jpg",
      "size_bytes": 2048576
    },
    "thumbnails": {
      "small": "/api/images/uuid-string/thumbnails/small",
      "medium": "/api/images/uuid-string/thumbnails/medium"
    }
  },
  "error": null
}
```

### 4. Get Thumbnail
**GET** `/api/images/{id}/thumbnails/{size}`

Get a thumbnail image (small or medium).

**Parameters:**
- `size`: `small` or `medium`

**Response:**
- Content-Type: `image/jpeg`
- Body: Thumbnail image data

### 5. Get Statistics
**GET** `/api/stats`

Get processing statistics and metrics.

**Response:**
```json
{
  "total": 100,
  "completed": 85,
  "failed": 10,
  "processing": 5,
  "success_rate": 85.0,
  "average_file_size_bytes": 1024000
}
```

## 🌐 Web Interface

### Pages
- **`/`** - Home page showing recent processed images
- **`/upload`** - Upload form for new images
- **`/images`** - Complete list of all images with details
- **`/stats`** - Statistics dashboard with charts
- **`/image/{id}`** - Detailed view of individual images

## 🔄 Image Processing Pipeline

1. **Upload**: Image is uploaded and saved to filesystem
2. **Validation**: File type, size, and format validation
3. **Database Entry**: Image record created with "processing" status
4. **Background Processing**: Asynchronous processing starts
5. **Metadata Extraction**: Dimensions, format, file size, EXIF data
6. **Thumbnail Generation**: Small and medium thumbnails created
7. **AI Captioning**: BLIP model generates image caption
8. **Database Update**: Processing results stored in database
9. **Status Update**: Status changed to "completed" or "failed"

## 📊 Supported Formats

- **JPEG** (.jpg, .jpeg)
- **PNG** (.png)

## 📏 File Size Limits

- Maximum file size: 50MB
- Recommended: Under 10MB for optimal performance

## 🚨 Error Handling

The API provides comprehensive error handling:

- **Validation Errors**: Invalid file types, oversized files
- **Processing Errors**: Image corruption, processing failures
- **Database Errors**: Storage and retrieval issues
- **Network Errors**: Upload and download failures

## 📝 Logging

The application uses structured logging:

- **Application Logs**: `app.log` - API requests, responses, errors
- **Processing Logs**: `image_processing.log` - Image processing details
- **Log Levels**: INFO, WARNING, ERROR
- **Format**: Timestamp - Logger - Level - Message

## 🧪 Testing

Run the test suite:

```bash
python -m pytest tests/
```

Run specific tests:

```bash
python -m pytest tests/test_image_processing.py
python -m pytest tests/test_api.py
```

## 📖 Example Usage

### Upload an image using curl:
```bash
curl -X POST -F "file=@image.jpg" http://127.0.0.1:5000/api/images
```

### Get image details:
```bash
curl http://127.0.0.1:5000/api/images/{image-id}
```

### Get statistics:
```bash
curl http://127.0.0.1:5000/api/stats
```

### Upload using Python:
```python
import requests

# Upload image
with open('image.jpg', 'rb') as f:
    response = requests.post('http://127.0.0.1:5000/api/images', 
                           files={'file': f})
    data = response.json()
    image_id = data['id']

# Check processing status
response = requests.get(f'http://127.0.0.1:5000/api/images/{image_id}')
image_data = response.json()
print(f"Status: {image_data['data']['status']}")
```

## 🗄️ Database Schema

```sql
CREATE TABLE images (
    id TEXT PRIMARY KEY,
    filename TEXT,
    status TEXT,
    format TEXT,
    width INTEGER,
    height INTEGER,
    filesize INTEGER,
    datetime TEXT,
    caption TEXT,
    error TEXT
)
```

## 🔧 Configuration

Environment variables (optional):
- `FLASK_ENV`: Set to `production` for production deployment
- `LOG_LEVEL`: Set logging level (DEBUG, INFO, WARNING, ERROR)

## 🚀 Deployment

For production deployment:

1. Set `FLASK_ENV=production`
2. Use a production WSGI server (e.g., Gunicorn)
3. Configure reverse proxy (e.g., Nginx)
4. Set up proper logging and monitoring
5. Configure database backups

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the logs in `app.log` and `image_processing.log`
2. Review the API documentation
3. Check the test cases for examples
4. Open an issue on GitHub# image_api_challenge1
