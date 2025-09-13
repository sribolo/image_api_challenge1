import unittest
import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock
from PIL import Image
import sys
sys.path.append('..')

from image_processing import process_image, process_image_background
from database import insert_image, get_image_by_id, mark_failed


class TestImageProcessing(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_dir = tempfile.mkdtemp()
        self.original_uploads = 'uploads'
        self.original_thumbnails = 'thumbnails'
        
        # Create test directories
        os.makedirs(os.path.join(self.test_dir, 'uploads'), exist_ok=True)
        os.makedirs(os.path.join(self.test_dir, 'thumbnails'), exist_ok=True)
        
        # Change to test directory
        os.chdir(self.test_dir)
    
    def tearDown(self):
        """Clean up after each test method."""
        # Change back to original directory
        os.chdir('..')
        # Remove test directory
        shutil.rmtree(self.test_dir)
    
    def create_test_image(self, filename, size=(100, 100), format='JPEG'):
        """Create a test image file."""
        image = Image.new('RGB', size, color='red')
        image_path = os.path.join('uploads', filename)
        image.save(image_path, format)
        return image_path
    
    @patch('image_processing.generate_caption')
    @patch('image_processing.update_image')
    def test_process_image_success(self, mock_update_image, mock_generate_caption):
        """Test successful image processing."""
        # Setup
        mock_generate_caption.return_value = "Test caption"
        image_path = self.create_test_image('test.jpg')
        image_id = 'test-id-123'
        
        # Execute
        process_image(image_id, image_path)
        
        # Verify
        mock_generate_caption.assert_called_once_with(image_path)
        mock_update_image.assert_called_once()
        
        # Check that thumbnails were created
        self.assertTrue(os.path.exists('thumbnails/test-id-123_small.jpg'))
        self.assertTrue(os.path.exists('thumbnails/test-id-123_medium.jpg'))
    
    def test_process_image_file_not_found(self):
        """Test processing with non-existent file."""
        with patch('image_processing.mark_failed') as mock_mark_failed:
            process_image('test-id', 'non-existent.jpg')
            mock_mark_failed.assert_called_once()
    
    def test_process_image_invalid_dimensions(self):
        """Test processing with invalid image dimensions."""
        # Create an image with 0 dimensions (this should fail)
        image_path = self.create_test_image('invalid.jpg', size=(0, 0))
        
        with patch('image_processing.mark_failed') as mock_mark_failed:
            process_image('test-id', image_path)
            mock_mark_failed.assert_called_once()
    
    def test_process_image_too_large(self):
        """Test processing with oversized file."""
        # Create a large image
        large_image = Image.new('RGB', (10000, 10000), color='red')
        image_path = os.path.join('uploads', 'large.jpg')
        large_image.save(image_path, 'JPEG')
        
        with patch('image_processing.mark_failed') as mock_mark_failed:
            process_image('test-id', image_path)
            mock_mark_failed.assert_called_once()
    
    @patch('image_processing.generate_caption')
    @patch('image_processing.update_image')
    def test_process_image_caption_failure(self, mock_update_image, mock_generate_caption):
        """Test processing when caption generation fails."""
        # Setup
        mock_generate_caption.side_effect = Exception("Caption generation failed")
        image_path = self.create_test_image('test.jpg')
        image_id = 'test-id-123'
        
        # Execute
        process_image(image_id, image_path)
        
        # Verify
        mock_update_image.assert_called_once()
        # Check that the caption parameter is "Caption generation failed"
        call_args = mock_update_image.call_args[0]
        self.assertEqual(call_args[1], "Caption generation failed")
    
    def test_process_image_background(self):
        """Test background processing starts a thread."""
        with patch('image_processing.process_image') as mock_process_image:
            with patch('threading.Thread') as mock_thread:
                mock_thread_instance = MagicMock()
                mock_thread.return_value = mock_thread_instance
                
                process_image_background('test-id', 'test.jpg')
                
                mock_thread.assert_called_once_with(target=process_image, args=('test-id', 'test.jpg'))
                mock_thread_instance.daemon = True
                mock_thread_instance.start.assert_called_once()


class TestDatabaseOperations(unittest.TestCase):
    
    def setUp(self):
        """Set up test database."""
        self.test_db = tempfile.NamedTemporaryFile(delete=False)
        self.test_db.close()
        
        # Mock the database connection
        with patch('database.conn') as mock_conn:
            self.mock_conn = mock_conn
    
    def tearDown(self):
        """Clean up test database."""
        os.unlink(self.test_db.name)
    
    def test_insert_image(self):
        """Test inserting an image record."""
        with patch('database.conn') as mock_conn:
            mock_cursor = MagicMock()
            mock_conn.execute.return_value = mock_cursor
            
            insert_image('test-id', 'test.jpg')
            
            mock_conn.execute.assert_called_once()
            mock_conn.commit.assert_called_once()
    
    def test_mark_failed(self):
        """Test marking an image as failed."""
        with patch('database.conn') as mock_conn:
            mock_cursor = MagicMock()
            mock_conn.execute.return_value = mock_cursor
            
            mark_failed('test-id', 'Test error')
            
            mock_conn.execute.assert_called_once()
            mock_conn.commit.assert_called_once()


if __name__ == '__main__':
    unittest.main()
