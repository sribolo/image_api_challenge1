from flask import Flask, request, jsonify, send_file, render_template, redirect, url_for
import os
import uuid
import logging
from database import insert_image, get_all_images, get_image_by_id, update_image, mark_failed, get_stats
from image_processing import process_image_background

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__,  template_folder="templates")
UPLOAD_FOLDER = 'uploads'
THUMBNAIL_FOLDER = 'thumbnails'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(THUMBNAIL_FOLDER, exist_ok=True)

@app.route("/")
def home():
    images = get_all_images()
    return render_template("index.html", images=images)

@app.route("/upload", methods=["GET", "POST"])
def upload_page():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == '':
            return "No file selected", 400

        if file.content_type not in ["image/jpeg", "image/png"]:
            return "Unsupported file format", 400

        img_id = str(uuid.uuid4())
        filename = f"{img_id}_{file.filename}"
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)

        insert_image(img_id, filename)
        process_image_background(img_id, path)

        return redirect(url_for("home"))
    return render_template("upload.html")


@app.route("/api/images", methods=["POST"])
def upload_image():
    try:
        logger.info("Received image upload request")
        
        # Check if file is present
        if 'file' not in request.files:
            logger.warning("Upload request missing file")
            return jsonify({"error": "No file uploaded"}), 400
            
        file = request.files['file']
        if not file or file.filename == '':
            logger.warning("Upload request with empty filename")
            return jsonify({"error": "No file selected"}), 400

        # Validate file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png"]
        if file.content_type not in allowed_types:
            logger.warning(f"Invalid file type: {file.content_type}")
            return jsonify({"error": f"Unsupported format. Allowed: {', '.join(allowed_types)}"}), 400

        # Validate file size (50MB limit)
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        max_size = 50 * 1024 * 1024  # 50MB
        if file_size > max_size:
            logger.warning(f"File too large: {file_size} bytes")
            return jsonify({"error": f"File too large. Maximum size: {max_size} bytes"}), 400

        # Generate unique ID and filename
        img_id = str(uuid.uuid4())
        filename = f"{img_id}_{file.filename}"
        path = os.path.join(UPLOAD_FOLDER, filename)
        
        logger.info(f"Processing upload: {filename} ({file_size} bytes)")
        
        # Save file
        file.save(path)
        
        # Insert into database
        insert_image(img_id, filename)
        
        # Start background processing
        process_image_background(img_id, path)

        logger.info(f"Image upload successful: {img_id}")
        return jsonify({
            "id": img_id, 
            "status": "processing",
            "message": "Image uploaded successfully. Processing started."
        }), 202
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        return jsonify({"error": f"Upload failed: {str(e)}"}), 500

@app.route("/api/images", methods=["GET"])
def list_images():
    images = get_all_images()
    return jsonify([dict(row) for row in images])

@app.route("/api/images/<img_id>", methods=["GET"])
def get_image(img_id):
    row = get_image_by_id(img_id)
    if not row:
        return jsonify({"error": "Not found"}), 404

    if row["status"] == "failed":
        return jsonify({"status": "failed", "data": None, "error": row["error"]})

    return jsonify({
        "status": "success",
        "data": {
            "image_id": row["id"],
            "original_name": row["filename"],
            "processed_at": row["datetime"],
            "caption": row["caption"],
            "metadata": {
                "width": row["width"],
                "height": row["height"],
                "format": row["format"],
                "size_bytes": row["filesize"]
            },
            "thumbnails": {
                "small": f"/api/images/{img_id}/thumbnails/small",
                "medium": f"/api/images/{img_id}/thumbnails/medium"
            }
        },
        "error": None
    })

@app.route("/api/images/<img_id>/thumbnails/<size>", methods=["GET"])
def get_thumbnail(img_id, size):
    path = f"thumbnails/{img_id}_{size}.jpg"
    if os.path.exists(path):
        return send_file(path, mimetype='image/jpeg')
    return jsonify({"error": "Thumbnail not found"}), 404

@app.route("/api/stats", methods=["GET"])
def stats():
    return jsonify(get_stats())

@app.route("/images")
def images_page():
    return render_template("images.html")

@app.route("/stats")
def stats_page():
    return render_template("stats.html")

@app.route("/image/<img_id>")
def image_detail_page(img_id):
    return render_template("image_detail.html")

if __name__ == "__main__":
    app.run(debug=True)
