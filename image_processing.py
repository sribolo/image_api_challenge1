from PIL import Image, ExifTags
import os
import threading
import logging
from captioning import generate_caption
from database import update_image, mark_failed
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('image_processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def process_image_background(id, path):
    logger.info(f"Starting background processing for image {id}")
    thread = threading.Thread(target=process_image, args=(id, path))
    thread.daemon = True
    thread.start()

def process_image(id, path):
    try:
        # Validate file exists
        if not os.path.exists(path):
            raise FileNotFoundError(f"Image file not found: {path}")
        
        # Open and validate image
        img = Image.open(path)
        width, height = img.size
        format = img.format
        filesize = os.path.getsize(path)
        
        # Validate image dimensions
        if width == 0 or height == 0:
            raise ValueError("Invalid image dimensions")
        
        # Validate file size (max 50MB)
        max_size = 50 * 1024 * 1024  # 50MB
        if filesize > max_size:
            raise ValueError(f"Image too large. Maximum size: {max_size} bytes")
        
        dt = None

        # EXIF date extraction
        try:
            exif = img._getexif()
            if exif:
                for tag, value in exif.items():
                    if ExifTags.TAGS.get(tag) == 'DateTimeOriginal':
                        dt = value
                        break
        except Exception as exif_error:
            logger.warning(f"EXIF extraction warning for image {id}: {exif_error}")

        if not dt:
            dt = datetime.utcnow().isoformat() + "Z"

        # Generate thumbnails
        for size_name, size in {"small": (128, 128), "medium": (512, 512)}.items():
            try:
                img_copy = img.copy()
                # Convert RGBA to RGB if necessary for JPEG compatibility
                if img_copy.mode in ('RGBA', 'LA', 'P'):
                    # Create a white background
                    background = Image.new('RGB', img_copy.size, (255, 255, 255))
                    if img_copy.mode == 'P':
                        img_copy = img_copy.convert('RGBA')
                    background.paste(img_copy, mask=img_copy.split()[-1] if img_copy.mode == 'RGBA' else None)
                    img_copy = background
                elif img_copy.mode != 'RGB':
                    img_copy = img_copy.convert('RGB')
                
                img_copy.thumbnail(size, Image.Resampling.LANCZOS)
                thumbnail_path = f"thumbnails/{id}_{size_name}.jpg"
                img_copy.save(thumbnail_path, "JPEG", quality=85)
                logger.info(f"Generated {size_name} thumbnail for image {id}")
            except Exception as thumb_error:
                logger.error(f"Thumbnail generation error for {size_name} of image {id}: {thumb_error}")
                raise

        # Generate AI caption
        try:
            logger.info(f"Generating AI caption for image {id}")
            caption = generate_caption(path)
            logger.info(f"Generated caption for image {id}: {caption}")
        except Exception as caption_error:
            logger.error(f"Caption generation error for image {id}: {caption_error}")
            caption = "Caption generation failed"

        # Update database with metadata
        metadata = (format, width, height, filesize, dt)
        update_image(id, metadata, caption)
        logger.info(f"Successfully processed image {id} - {width}x{height} {format}")

    except Exception as e:
        logger.error(f"Error processing image {id}: {str(e)}")
        mark_failed(id, str(e))
