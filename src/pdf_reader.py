"""
PDF Reader module for PDF-to-Audio application.
Handles PDF parsing, text extraction, and OCR for scanned documents.
"""

import os
import PyPDF2
from pathlib import Path
from typing import Optional, List, Dict
from .logger import logger
from .utils import validate_file, parse_page_range

# Try to import optional dependencies
try:
    import pytesseract
    from pdf2image import convert_from_path
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    logger.warning("OCR dependencies not available. Install pytesseract and pdf2image for scanned PDF support.")


class PDFReader:
    """
    PDF reader with support for text extraction and OCR.
    """
    
    def __init__(self, pdf_path: str, password: Optional[str] = None):
        """
        Initialize PDF reader.
        
        Args:
            pdf_path: Path to PDF file
            password: Optional password for encrypted PDFs
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            ValueError: If file is not a valid PDF
        """
        if not validate_file(pdf_path, ['.pdf']):
            raise FileNotFoundError(f"Invalid PDF file: {pdf_path}")
        
        self.pdf_path = pdf_path
        self.password = password
        self.reader = None
        self.total_pages = 0
        
        self._load_pdf()
        
        logger.info(f"PDFReader initialized: {pdf_path} ({self.total_pages} pages)")
    
    def _load_pdf(self):
        """Load PDF file and initialize reader."""
        try:
            with open(self.pdf_path, 'rb') as file:
                self.reader = PyPDF2.PdfReader(file)
                
                # Handle encrypted PDFs
                if self.reader.is_encrypted:
                    if self.password:
                        self.reader.decrypt(self.password)
                        logger.info("PDF decrypted successfully")
                    else:
                        logger.warning("PDF is encrypted but no password provided")
                
                self.total_pages = len(self.reader.pages)
        
        except Exception as e:
            logger.error(f"Error loading PDF: {e}")
            raise ValueError(f"Failed to load PDF: {e}")
    
    def get_page_text(self, page_num: int, use_ocr: bool = False) -> str:
        """
        Extract text from a specific page.
        
        Args:
            page_num: Page number (0-indexed)
            use_ocr: If True, use OCR for text extraction
            
        Returns:
            Extracted text
        """
        if page_num < 0 or page_num >= self.total_pages:
            logger.warning(f"Invalid page number: {page_num}")
            return ""
        
        try:
            # Try regular text extraction first
            with open(self.pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                if reader.is_encrypted and self.password:
                    reader.decrypt(self.password)
                
                page = reader.pages[page_num]
                text = page.extract_text()
            
            # If no text found and OCR is available, try OCR
            if (not text.strip() or use_ocr) and OCR_AVAILABLE:
                logger.info(f"Using OCR for page {page_num + 1}")
                text = self._ocr_page(page_num)
            
            return text
        
        except Exception as e:
            logger.error(f"Error extracting text from page {page_num}: {e}")
            return ""
    
    def _ocr_page(self, page_num: int) -> str:
        """
        Extract text from page using OCR.
        
        Args:
            page_num: Page number (0-indexed)
            
        Returns:
            Extracted text via OCR
        """
        if not OCR_AVAILABLE:
            logger.warning("OCR not available")
            return ""
        
        try:
            # Convert PDF page to image
            images = convert_from_path(
                self.pdf_path,
                first_page=page_num + 1,
                last_page=page_num + 1,
                dpi=300
            )
            
            if not images:
                return ""
            
            # Perform OCR on image
            text = pytesseract.image_to_string(images[0])
            return text
        
        except Exception as e:
            logger.error(f"OCR error on page {page_num}: {e}")
            return ""
    
    def get_all_text(self, page_range: Optional[str] = None, use_ocr: bool = False) -> str:
        """
        Extract text from all pages or specified range.
        
        Args:
            page_range: Page range string (e.g., "1-5,8,10-12" or "all")
            use_ocr: If True, use OCR for text extraction
            
        Returns:
            Combined text from all pages
        """
        if page_range:
            pages = parse_page_range(page_range, self.total_pages)
        else:
            pages = list(range(self.total_pages))
        
        logger.info(f"Extracting text from {len(pages)} pages")
        
        all_text = []
        for page_num in pages:
            text = self.get_page_text(page_num, use_ocr)
            if text.strip():
                all_text.append(text)
        
        return "\n\n".join(all_text)
    
    def get_pages_text(
        self,
        page_range: Optional[str] = None,
        use_ocr: bool = False
    ) -> List[Dict[str, any]]:
        """
        Extract text from pages with metadata.
        
        Args:
            page_range: Page range string (e.g., "1-5,8,10-12" or "all")
            use_ocr: If True, use OCR for text extraction
            
        Returns:
            List of dictionaries with page_num and text
        """
        if page_range:
            pages = parse_page_range(page_range, self.total_pages)
        else:
            pages = list(range(self.total_pages))
        
        logger.info(f"Extracting text from {len(pages)} pages with metadata")
        
        pages_data = []
        for page_num in pages:
            text = self.get_page_text(page_num, use_ocr)
            pages_data.append({
                'page_num': page_num,
                'page_label': page_num + 1,  # 1-indexed for display
                'text': text,
                'has_text': bool(text.strip())
            })
        
        return pages_data
    
    def get_metadata(self) -> Dict[str, any]:
        """
        Get PDF metadata.
        
        Returns:
            Dictionary with metadata
        """
        try:
            with open(self.pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                if reader.is_encrypted and self.password:
                    reader.decrypt(self.password)
                
                metadata = reader.metadata
                
                return {
                    'title': metadata.get('/Title', 'Unknown') if metadata else 'Unknown',
                    'author': metadata.get('/Author', 'Unknown') if metadata else 'Unknown',
                    'subject': metadata.get('/Subject', 'Unknown') if metadata else 'Unknown',
                    'creator': metadata.get('/Creator', 'Unknown') if metadata else 'Unknown',
                    'producer': metadata.get('/Producer', 'Unknown') if metadata else 'Unknown',
                    'total_pages': self.total_pages,
                    'file_size': os.path.getsize(self.pdf_path),
                    'is_encrypted': reader.is_encrypted
                }
        
        except Exception as e:
            logger.error(f"Error getting metadata: {e}")
            return {
                'total_pages': self.total_pages,
                'file_size': os.path.getsize(self.pdf_path)
            }
    
    def search_text(self, query: str, case_sensitive: bool = False) -> List[Dict[str, any]]:
        """
        Search for text across all pages.
        
        Args:
            query: Search query
            case_sensitive: If True, perform case-sensitive search
            
        Returns:
            List of matches with page numbers
        """
        matches = []
        
        for page_num in range(self.total_pages):
            text = self.get_page_text(page_num)
            
            search_text = text if case_sensitive else text.lower()
            search_query = query if case_sensitive else query.lower()
            
            if search_query in search_text:
                # Find all occurrences
                start = 0
                while True:
                    pos = search_text.find(search_query, start)
                    if pos == -1:
                        break
                    
                    # Get context around match
                    context_start = max(0, pos - 50)
                    context_end = min(len(text), pos + len(query) + 50)
                    context = text[context_start:context_end]
                    
                    matches.append({
                        'page_num': page_num,
                        'page_label': page_num + 1,
                        'position': pos,
                        'context': context
                    })
                    
                    start = pos + 1
        
        logger.info(f"Found {len(matches)} matches for '{query}'")
        return matches
    
    def __repr__(self):
        return f"PDFReader('{self.pdf_path}', pages={self.total_pages})"
