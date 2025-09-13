import unittest
import json
import tempfile
import os
import sys
sys.path.append('..')

from app import app
from database import insert_image, get_all_images, get_image_by_id


class TestImageAPI(unittest.TestCase):
    
    def setUp(self):
        """Set up test client and test data."""
        self.app = app.test_client()
        self.app.testing = True
        
        # Create test directories
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('thumbnails', exist_ok=True)
    
    def tearDown(self):
        """Clean up after each test."""
        # Clean up test files
        for file in os.listdir('uploads'):
            if file.startswith('test-'):
                os.remove(os.path.join('uploads', file))
        
        for file in os.listdir('thumbnails'):
            if file.startswith('test-'):
                os.remove(os.path.join('thumbnails', file))
    
    def create_test_image_file(self):
        """Create a temporary test image file."""
        from PIL import Image
        image = Image.new('RGB', (100, 100), color='red')
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        image.save(temp_file.name, 'JPEG')
        temp_file.close()
        return temp_file.name
    
    def test_upload_image_success(self):
        """Test successful image upload."""
        test_image_path = self.create_test_image_file()
        
        try:
            with open(test_image_path, 'rb') as f:
                response = self.app.post('/api/images', 
                                       data={'file': (f, 'test.jpg', 'image/jpeg')})
            
            self.assertEqual(response.status_code, 202)
            data = json.loads(response.data)
            self.assertIn('id', data)
            self.assertEqual(data['status'], 'processing')
            self.assertIn('message', data)
        
        finally:
            os.unlink(test_image_path)
    
    def test_upload_image_no_file(self):
        """Test upload without file."""
        response = self.app.post('/api/images')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'No file uploaded')
    
    def test_upload_image_empty_filename(self):
        """Test upload with empty filename."""
        response = self.app.post('/api/images', 
                               data={'file': (b'', '', 'image/jpeg')})
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'No file selected')
    
    def test_upload_image_invalid_format(self):
        """Test upload with invalid file format."""
        test_file = tempfile.NamedTemporaryFile(suffix='.txt', delete=False)
        test_file.write(b'This is not an image')
        test_file.close()
        
        try:
            with open(test_file.name, 'rb') as f:
                response = self.app.post('/api/images', 
                                       data={'file': (f, 'test.txt', 'text/plain')})
            
            self.assertEqual(response.status_code, 400)
            data = json.loads(response.data)
            self.assertIn('error', data)
            self.assertIn('Unsupported format', data['error'])
        
        finally:
            os.unlink(test_file.name)
    
    def test_upload_image_too_large(self):
        """Test upload with oversized file."""
        # Create a large file (simulate)
        large_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        large_file.write(b'x' * (50 * 1024 * 1024 + 1))  # 50MB + 1 byte
        large_file.close()
        
        try:
            with open(large_file.name, 'rb') as f:
                response = self.app.post('/api/images', 
                                       data={'file': (f, 'large.jpg', 'image/jpeg')})
            
            self.assertEqual(response.status_code, 400)
            data = json.loads(response.data)
            self.assertIn('error', data)
            self.assertIn('File too large', data['error'])
        
        finally:
            os.unlink(large_file.name)
    
    def test_list_images(self):
        """Test listing all images."""
        response = self.app.get('/api/images')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
    
    def test_get_image_not_found(self):
        """Test getting non-existent image."""
        response = self.app.get('/api/images/non-existent-id')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'Not found')
    
    def test_get_thumbnail_not_found(self):
        """Test getting non-existent thumbnail."""
        response = self.app.get('/api/images/non-existent-id/thumbnails/small')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'Thumbnail not found')
    
    def test_get_stats(self):
        """Test getting statistics."""
        response = self.app.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('total', data)
        self.assertIn('completed', data)
        self.assertIn('failed', data)
        self.assertIn('processing', data)
        self.assertIn('success_rate', data)
        self.assertIn('average_file_size_bytes', data)
    
    def test_home_page(self):
        """Test home page loads."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Processed Images', response.data)
    
    def test_upload_page(self):
        """Test upload page loads."""
        response = self.app.get('/upload')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Upload an Image', response.data)
    
    def test_images_page(self):
        """Test images page loads."""
        response = self.app.get('/images')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'All Processed Images', response.data)
    
    def test_stats_page(self):
        """Test stats page loads."""
        response = self.app.get('/stats')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Processing Statistics', response.data)


class TestImageProcessingIntegration(unittest.TestCase):
    
    def setUp(self):
        """Set up integration test."""
        self.app = app.test_client()
        self.app.testing = True
        
        # Create test directories
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('thumbnails', exist_ok=True)
    
    def test_full_processing_workflow(self):
        """Test complete image processing workflow."""
        # This test would require mocking the AI captioning
        # and database operations for a full integration test
        pass


if __name__ == '__main__':
    unittest.main()
