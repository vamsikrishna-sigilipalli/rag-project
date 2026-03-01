import os
from typing import List
from werkzeug.datastructures import FileStorage


class ValidationUtils:
    """Validation utility functions"""

    @staticmethod
    def allowed_file(filename: str, allowed_extensions: set) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in allowed_extensions

    @staticmethod
    def validate_file_size(file: FileStorage, max_size: int) -> bool:
        """Validate file size"""
        # Get file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset seek position

        return file_size <= max_size

    @staticmethod
    def validate_file_type(file: FileStorage, allowed_types: List[str]) -> bool:
        """Validate file type using magic numbers or extension"""
        # Simple extension-based validation
        filename = file.filename.lower()
        return any(filename.endswith(ext) for ext in allowed_types)

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename to prevent path traversal"""
        return os.path.basename(filename)