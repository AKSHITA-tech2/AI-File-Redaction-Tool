import os
from werkzeug.utils import secure_filename
from flask import current_app
from typing import Tuple, Optional

class FileHandler:
    def allowed_file(self, filename: str) -> bool:
        allowed_extensions = {'pdf', 'png', 'jpg', 'jpeg'}
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    def get_file_type(self, filename: str) -> Optional[str]:
        ext = filename.rsplit('.', 1)[1].lower()
        if ext == 'pdf':
            return 'pdf'
        elif ext in ['png', 'jpg', 'jpeg']:
            return 'images'
        return None
    
    def save_uploaded_file(self, file) -> Tuple[bool, str, str]:
        if file.filename == '':
            return False, "No file selected", ""
        
        if file and self.allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join('app/static/uploads', filename)
            file.save(filepath)
            return True, "File uploaded successfully", filepath
        else:
            return False, "Invalid file type", ""
    
    def generate_output_filename(self, original_filename: str, suffix: str = "_redacted") -> str:
        name, ext = os.path.splitext(original_filename)
        return f"{name}{suffix}{ext}"