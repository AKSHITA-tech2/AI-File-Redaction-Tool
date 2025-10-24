import os
import re
from datetime import datetime
from typing import Optional, Tuple

def format_file_size(size_bytes: int) -> str:
    """
    Convert file size in bytes to human-readable format
    
    Args:
        size_bytes (int): File size in bytes
        
    Returns:
        str: Human-readable file size (e.g., "2.5 MB")
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    size = float(size_bytes)
    
    while size >= 1024 and i < len(size_names) - 1:
        size /= 1024.0
        i += 1
    
    return f"{size:.2f} {size_names[i]}"

def generate_timestamp() -> str:
    """
    Generate current timestamp in ISO format
    
    Returns:
        str: Current timestamp in ISO format
    """
    return datetime.now().isoformat()

def safe_filename(filename: str) -> str:
    """
    Ensure filename is safe for storage by removing special characters
    
    Args:
        filename (str): Original filename
        
    Returns:
        str: Safe filename with special characters replaced
    """
    # Keep only alphanumeric, dots, hyphens, and underscores
    safe_name = re.sub(r'[^\w\.-]', '_', filename)
    return safe_name

def ensure_directory(directory: str) -> bool:
    """
    Create directory if it doesn't exist
    
    Args:
        directory (str): Directory path to create
        
    Returns:
        bool: True if directory exists or was created successfully
    """
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory {directory}: {e}")
        return False

def get_file_extension(filename: str) -> str:
    """
    Extract file extension from filename
    
    Args:
        filename (str): Full filename
        
    Returns:
        str: File extension in lowercase (without the dot)
    """
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

def validate_file_type(filename: str, allowed_extensions: set) -> Tuple[bool, str]:
    """
    Validate if file type is allowed
    
    Args:
        filename (str): Name of the file to validate
        allowed_extensions (set): Set of allowed extensions
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    if not filename:
        return False, "No filename provided"
    
    extension = get_file_extension(filename)
    
    if not extension:
        return False, "File has no extension"
    
    if extension not in allowed_extensions:
        return False, f"File type '{extension}' is not allowed"
    
    return True, "File type is valid"

def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to specified length and add ellipsis if needed
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length before truncation
        
    Returns:
        str: Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

def calculate_confidence_color(confidence: float) -> str:
    """
    Get color based on confidence score for UI display
    
    Args:
        confidence (float): Confidence score between 0 and 1
        
    Returns:
        str: Color name for the confidence level
    """
    if confidence >= 0.9:
        return "green"
    elif confidence >= 0.7:
        return "orange"
    else:
        return "red"

def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable format
    
    Args:
        seconds (float): Duration in seconds
        
    Returns:
        str: Formatted duration (e.g., "2.5s", "1m 30s")
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"

def sanitize_text_for_display(text: str, max_display_length: int = 50) -> str:
    """
    Sanitize text for safe display in UI
    
    Args:
        text (str): Text to sanitize
        max_display_length (int): Maximum length to display
        
    Returns:
        str: Sanitized text for display
    """
    # Remove or escape potentially dangerous characters
    sanitized = text.replace('<', '&lt;').replace('>', '&gt;')
    sanitized = sanitized.replace('"', '&quot;').replace("'", '&#39;')
    
    # Truncate if too long
    if len(sanitized) > max_display_length:
        sanitized = truncate_text(sanitized, max_display_length)
    
    return sanitized

def generate_unique_filename(original_filename: str, suffix: str = "") -> str:
    """
    Generate a unique filename with timestamp to avoid conflicts
    
    Args:
        original_filename (str): Original filename
        suffix (str): Suffix to add before extension
        
    Returns:
        str: Unique filename
    """
    name, ext = os.path.splitext(original_filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if suffix:
        return f"{name}_{suffix}_{timestamp}{ext}"
    else:
        return f"{name}_{timestamp}{ext}"

def parse_content_range_header(header: str) -> Optional[Tuple[int, int, int]]:
    """
    Parse Content-Range header for file uploads
    
    Args:
        header (str): Content-Range header value
        
    Returns:
        Optional[Tuple[int, int, int]]: (start, end, total) or None if invalid
    """
    try:
        # Format: "bytes 0-999/1000"
        if not header or not header.startswith('bytes '):
            return None
        
        range_part, total_part = header[6:].split('/')
        start, end = range_part.split('-')
        
        return int(start), int(end), int(total_part)
    except:
        return None

def is_safe_path(base_path: str, test_path: str) -> bool:
    """
    Check if a file path is safe (prevents directory traversal)
    
    Args:
        base_path (str): Base directory path
        test_path (str): Path to test
        
    Returns:
        bool: True if path is safe
    """
    # Make both paths absolute
    base_path = os.path.abspath(base_path)
    test_path = os.path.abspath(test_path)
    
    # Check if test_path is within base_path
    return test_path.startswith(base_path)

def get_mime_type(filename: str) -> str:
    """
    Get MIME type based on file extension
    
    Args:
        filename (str): Filename to check
        
    Returns:
        str: MIME type
    """
    extension = get_file_extension(filename)
    
    mime_types = {
        'pdf': 'application/pdf',
        'png': 'image/png',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'txt': 'text/plain',
        'json': 'application/json'
    }
    
    return mime_types.get(extension, 'application/octet-stream')