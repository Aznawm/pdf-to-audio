"""
Utility functions for PDF-to-Audio application.
"""

import os
import time
from pathlib import Path
from typing import Optional, Callable, Any
from functools import wraps
from .logger import logger


def validate_file(file_path: str, allowed_extensions: Optional[list] = None) -> bool:
    """
    Validate if file exists and has allowed extension.
    
    Args:
        file_path: Path to file
        allowed_extensions: List of allowed extensions (e.g., ['.pdf', '.txt'])
        
    Returns:
        True if valid, False otherwise
    """
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        return False
    
    if not os.path.isfile(file_path):
        logger.error(f"Path is not a file: {file_path}")
        return False
    
    if allowed_extensions:
        ext = Path(file_path).suffix.lower()
        if ext not in allowed_extensions:
            logger.error(f"Invalid file extension: {ext}. Allowed: {allowed_extensions}")
            return False
    
    return True


def format_time(seconds: float) -> str:
    """
    Format seconds into human-readable time string.
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted string (e.g., "2h 15m 30s" or "45s")
    """
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}h {minutes}m {secs}s"


def format_size(bytes: int) -> str:
    """
    Format bytes into human-readable size string.
    
    Args:
        bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.1f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.1f} TB"


def retry(max_attempts: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)):
    """
    Decorator to retry a function on failure.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Delay between retries in seconds
        exceptions: Tuple of exceptions to catch
        
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        logger.warning(
                            f"Attempt {attempt + 1}/{max_attempts} failed for {func.__name__}: {e}. "
                            f"Retrying in {delay}s..."
                        )
                        time.sleep(delay)
                    else:
                        logger.error(f"All {max_attempts} attempts failed for {func.__name__}")
            raise last_exception
        return wrapper
    return decorator


def ensure_dir(directory: str) -> Path:
    """
    Ensure directory exists, create if it doesn't.
    
    Args:
        directory: Directory path
        
    Returns:
        Path object
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def parse_page_range(page_range: str, total_pages: int) -> list:
    """
    Parse page range string into list of page numbers.
    
    Args:
        page_range: Range string (e.g., "1-5,8,10-12")
        total_pages: Total number of pages in document
        
    Returns:
        List of page numbers (0-indexed)
        
    Examples:
        >>> parse_page_range("1-3,5", 10)
        [0, 1, 2, 4]
        >>> parse_page_range("all", 5)
        [0, 1, 2, 3, 4]
    """
    if page_range.lower() == 'all':
        return list(range(total_pages))
    
    pages = set()
    parts = page_range.split(',')
    
    for part in parts:
        part = part.strip()
        if '-' in part:
            start, end = part.split('-')
            start = int(start.strip())
            end = int(end.strip())
            # Convert to 0-indexed and validate
            start = max(1, min(start, total_pages))
            end = max(1, min(end, total_pages))
            pages.update(range(start - 1, end))
        else:
            page = int(part.strip())
            if 1 <= page <= total_pages:
                pages.add(page - 1)
    
    return sorted(list(pages))
