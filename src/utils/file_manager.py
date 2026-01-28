import os
import shutil
import time
from typing import List, Optional
from ..core.logger import get_logger

logger = get_logger(__name__)

class FileManager:
    @staticmethod
    def cleanup_temp(directory: str, max_age_seconds: int = 3600):
        """Removes files in directory older than max_age_seconds."""
        try:
            now = time.time()
            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                if os.path.isfile(filepath):
                    if now - os.path.getmtime(filepath) > max_age_seconds:
                        os.remove(filepath)
                        logger.info(f"Cleaned up old temp file: {filename}")
        except Exception as e:
            logger.error(f"Error cleaning up temp directory: {e}")

    @staticmethod
    def get_file_size(filepath: str) -> str:
        """Returns human readable file size."""
        try:
            size_bytes = os.path.getsize(filepath)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size_bytes < 1024.0:
                    return f"{size_bytes:.2f} {unit}"
                size_bytes /= 1024.0
            return f"{size_bytes:.2f} TB"
        except Exception:
            return "Unknown"

    @staticmethod
    def safe_filename(filename: str) -> str:
        """Sanitizes filename."""
        return "".join([c for c in filename if c.isalpha() or c.isdigit() or c in (' ', '-', '_')]).rstrip()
