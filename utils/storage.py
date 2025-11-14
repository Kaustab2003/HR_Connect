"""
File storage and handling utilities for HR Connect Pro+
"""
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import BinaryIO, Optional, Tuple, Union

from fastapi import UploadFile
from supabase import Client

from config import (
    SUPABASE_STORAGE_BUCKET,
    MAX_UPLOAD_SIZE_MB,
    ALLOWED_FILE_TYPES,
    FILE_UPLOAD_CONFIG,
)
from utils.logger import get_logger

logger = get_logger(__name__)

class FileStorage:
    """Handle file storage operations."""
    
    def __init__(self, supabase_client: Client):
        self.supabase = supabase_client
        self.bucket = SUPABASE_STORAGE_BUCKET
        self.max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024  # Convert MB to bytes
        self.allowed_extensions = set(ext.lower() for ext in ALLOWED_FILE_TYPES)
        
        # Ensure the bucket exists
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Ensure the storage bucket exists."""
        try:
            self.supabase.storage.get_bucket(self.bucket)
        except Exception as e:
            logger.warning(f"Bucket {self.bucket} does not exist, creating...")
            try:
                self.supabase.storage.create_bucket(
                    self.bucket,
                    public=False,  # Make bucket private
                    file_size_limit=MAX_UPLOAD_SIZE_MB,
                    allowed_mime_types=["*/*"],  # Allow all MIME types
                )
                logger.info(f"Created storage bucket: {self.bucket}")
            except Exception as create_error:
                logger.error(f"Failed to create bucket: {create_error}")
                raise
    
    def get_file_extension(self, filename: str) -> str:
        """Get the file extension from a filename."""
        return Path(filename).suffix.lower()
    
    def is_allowed_file(self, filename: str) -> bool:
        """Check if the file type is allowed."""
        return self.get_file_extension(filename) in self.allowed_extensions
    
    async def save_upload_file(
        self, 
        file: UploadFile, 
        user_id: str,
        folder: str = "uploads"
    ) -> Tuple[bool, Union[str, dict]]:
        """
        Save an uploaded file to the storage.
        
        Args:
            file: The uploaded file
            user_id: ID of the user uploading the file
            folder: The folder to save the file in
            
        Returns:
            Tuple of (success, message_or_url)
        """
        try:
            # Check file size
            file.file.seek(0, 2)  # Move to the end of the file
            file_size = file.file.tell()
            file.file.seek(0)  # Reset file pointer
            
            if file_size > self.max_size:
                return False, f"File size exceeds maximum allowed size of {MAX_UPLOAD_SIZE_MB}MB"
            
            # Check file extension
            if not self.is_allowed_file(file.filename):
                return False, f"File type not allowed. Allowed types: {', '.join(ALLOWED_FILE_TYPES)}"
            
            # Generate a unique filename
            file_ext = self.get_file_extension(file.filename)
            timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            filename = f"{user_id}_{timestamp}{file_ext}"
            file_path = f"{folder}/{filename}"
            
            # Read file content
            content = await file.read()
            
            # Upload to Supabase Storage
            self.supabase.storage.\
                from_('supabase').\
                storage.\
                from_(self.bucket).\
                upload(file_path, content)
            
            # Get the public URL (if the file is public)
            file_url = self.supabase.storage.\
                from_('supabase').\
                storage.\
                from_(self.bucket).\
                get_public_url(file_path)
            
            logger.info(f"Uploaded file {file.filename} to {file_path}")
            
            return True, {
                "filename": filename,
                "file_path": file_path,
                "file_url": file_url,
                "size": file_size,
                "content_type": file.content_type,
            }
            
        except Exception as e:
            logger.error(f"Error uploading file: {str(e)}", exc_info=True)
            return False, f"Error uploading file: {str(e)}"
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            file_path: Path to the file in the storage bucket
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        try:
            self.supabase.storage.\
                from_('supabase').\
                storage.\
                from_(self.bucket).\
                remove([file_path])
            logger.info(f"Deleted file: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {str(e)}")
            return False
    
    def get_file_url(self, file_path: str) -> Optional[str]:
        """
        Get the public URL for a file.
        
        Args:
            file_path: Path to the file in the storage bucket
            
        Returns:
            str: Public URL of the file, or None if not found
        """
        try:
            return self.supabase.storage.\
                from_('supabase').\
                storage.\
                from_(self.bucket).\
                get_public_url(file_path)
        except Exception as e:
            logger.error(f"Error getting file URL for {file_path}: {str(e)}")
            return None
