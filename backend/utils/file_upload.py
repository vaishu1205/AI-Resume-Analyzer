"""
File Upload Utility
Handles file uploads, validation, and storage
"""

import os
from werkzeug.utils import secure_filename
from typing import Tuple, Optional
import hashlib
from datetime import datetime

class FileUploadHandler:
    """Handle file uploads and validation"""
    
    def __init__(self, upload_folder: str = 'uploads'):
        """Initialize file upload handler"""
        self.upload_folder = upload_folder
        self.allowed_extensions = {'pdf', 'docx', 'doc', 'txt'}
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        
        # Create upload folders if they don't exist
        self.resume_folder = os.path.join(upload_folder, 'resumes')
        self.jd_folder = os.path.join(upload_folder, 'jds')
        
        os.makedirs(self.resume_folder, exist_ok=True)
        os.makedirs(self.jd_folder, exist_ok=True)
    
    def allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def get_file_extension(self, filename: str) -> str:
        """Get file extension"""
        return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    def generate_unique_filename(self, original_filename: str) -> str:
        """Generate unique filename using timestamp and hash"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_hash = hashlib.md5(original_filename.encode()).hexdigest()[:8]
        extension = self.get_file_extension(original_filename)
        
        return f"{timestamp}_{file_hash}.{extension}"
    
    def validate_file(self, file) -> Tuple[bool, str]:
        """Validate uploaded file"""
        if not file:
            return False, "No file provided"
        
        if file.filename == '':
            return False, "No file selected"
        
        if not self.allowed_file(file.filename):
            return False, f"Invalid file type. Allowed: {', '.join(self.allowed_extensions)}"
        
        # Check file size (read first chunk to estimate)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > self.max_file_size:
            return False, f"File too large. Maximum size: {self.max_file_size / (1024*1024):.1f}MB"
        
        return True, "File is valid"
    
    def save_file(self, file, file_type: str = 'resume') -> Tuple[bool, str, str]:
        """
        Save uploaded file
        
        Args:
            file: File object from request
            file_type: 'resume' or 'jd'
        
        Returns:
            Tuple of (success, message, filepath)
        """
        # Validate file
        is_valid, message = self.validate_file(file)
        if not is_valid:
            return False, message, ""
        
        try:
            # Generate secure filename
            original_filename = secure_filename(file.filename)
            unique_filename = self.generate_unique_filename(original_filename)
            
            # Determine save folder
            save_folder = self.resume_folder if file_type == 'resume' else self.jd_folder
            filepath = os.path.join(save_folder, unique_filename)
            
            # Save file
            file.save(filepath)
            
            return True, f"File saved successfully", filepath
        
        except Exception as e:
            return False, f"Error saving file: {str(e)}", ""
    
    def delete_file(self, filepath: str) -> Tuple[bool, str]:
        """Delete a file"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                return True, "File deleted successfully"
            else:
                return False, "File not found"
        except Exception as e:
            return False, f"Error deleting file: {str(e)}"
    
    def get_file_info(self, filepath: str) -> dict:
        """Get file information"""
        if not os.path.exists(filepath):
            return {'error': 'File not found'}
        
        file_stats = os.stat(filepath)
        
        return {
            'filename': os.path.basename(filepath),
            'size': file_stats.st_size,
            'size_mb': round(file_stats.st_size / (1024*1024), 2),
            'created': datetime.fromtimestamp(file_stats.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            'modified': datetime.fromtimestamp(file_stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'extension': self.get_file_extension(filepath)
        }
    
    def cleanup_old_files(self, days: int = 7) -> int:
        """Delete files older than specified days"""
        count = 0
        current_time = datetime.now().timestamp()
        max_age = days * 24 * 60 * 60  # Convert days to seconds
        
        for folder in [self.resume_folder, self.jd_folder]:
            for filename in os.listdir(folder):
                filepath = os.path.join(folder, filename)
                
                if os.path.isfile(filepath):
                    file_age = current_time - os.path.getmtime(filepath)
                    
                    if file_age > max_age:
                        try:
                            os.remove(filepath)
                            count += 1
                        except Exception as e:
                            print(f"Error deleting {filepath}: {e}")
        
        return count

# Global instance
file_upload_handler = FileUploadHandler()