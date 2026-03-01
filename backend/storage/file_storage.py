import os
import uuid
import shutil
from werkzeug.utils import secure_filename
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class FileStorage:
    """Handle file storage operations"""

    def __init__(self, upload_folder: str, processed_folder: str, temp_folder: str):
        self.upload_folder = upload_folder
        self.processed_folder = processed_folder
        self.temp_folder = temp_folder

        # Create directories if they don't exist
        os.makedirs(upload_folder, exist_ok=True)
        os.makedirs(processed_folder, exist_ok=True)
        os.makedirs(temp_folder, exist_ok=True)

    def save_uploaded_file(self, file) -> Optional[str]:
        """Save uploaded file and return file path"""
        try:
            if file.filename == '':
                return None

            # Secure filename and create unique name
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            file_path = os.path.join(self.upload_folder, unique_filename)

            # Save file
            file.save(file_path)

            logger.info(f"File saved successfully: {filename} -> {unique_filename}")
            return file_path

        except Exception as e:
            logger.error(f"Error saving file: {str(e)}")
            return None

    def get_file_path(self, filename: str) -> Optional[str]:
        """Get full path for a filename"""
        for root, dirs, files in os.walk(self.upload_folder):
            if filename in files:
                return os.path.join(root, filename)
        return None

    def delete_file(self, filename: str) -> bool:
        """Delete a file from storage"""
        try:
            file_path = self.get_file_path(filename)
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {filename}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file {filename}: {str(e)}")
            return False

    def list_uploaded_files(self) -> list:
        """List all uploaded files"""
        files = []
        for filename in os.listdir(self.upload_folder):
            file_path = os.path.join(self.upload_folder, filename)
            if os.path.isfile(file_path):
                file_info = {
                    'filename': filename,
                    'original_name': filename.split('_', 1)[1] if '_' in filename else filename,
                    'size': os.path.getsize(file_path),
                    'upload_time': os.path.getctime(file_path)
                }
                files.append(file_info)

        return files

    def cleanup_temp_files(self):
        """Clean up temporary files"""
        try:
            for filename in os.listdir(self.temp_folder):
                file_path = os.path.join(self.temp_folder, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
            logger.info("Temporary files cleaned up")
        except Exception as e:
            logger.error(f"Error cleaning temp files: {str(e)}")

    def get_file_size(self, filename: str) -> Optional[int]:
        """Get file size in bytes"""
        file_path = self.get_file_path(filename)
        if file_path and os.path.exists(file_path):
            return os.path.getsize(file_path)
        return None