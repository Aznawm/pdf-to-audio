"""
Unit tests for PDF Reader module.
"""

import pytest
import os
from pathlib import Path
from src.pdf_reader import PDFReader


class TestPDFReader:
    """Test cases for PDFReader class."""
    
    def test_init_invalid_file(self):
        """Test initialization with invalid file."""
        with pytest.raises(FileNotFoundError):
            PDFReader("nonexistent.pdf")
    
    def test_init_invalid_extension(self):
        """Test initialization with invalid extension."""
        with pytest.raises(FileNotFoundError):
            PDFReader("test.txt")
    
    # Add more tests when you have sample PDF files
    # def test_get_page_text(self):
    #     """Test text extraction from page."""
    #     reader = PDFReader("sample.pdf")
    #     text = reader.get_page_text(0)
    #     assert isinstance(text, str)
    
    # def test_get_metadata(self):
    #     """Test metadata extraction."""
    #     reader = PDFReader("sample.pdf")
    #     metadata = reader.get_metadata()
    #     assert 'total_pages' in metadata
    #     assert 'file_size' in metadata
