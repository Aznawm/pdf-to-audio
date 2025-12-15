"""
Unit tests for Text Processor module.
"""

import pytest
from src.text_processor import TextProcessor


class TestTextProcessor:
    """Test cases for TextProcessor class."""
    
    def test_init(self):
        """Test initialization."""
        processor = TextProcessor()
        assert processor.remove_headers == True
        assert processor.remove_footers == True
    
    def test_clean_whitespace(self):
        """Test whitespace cleaning."""
        processor = TextProcessor()
        text = "Hello    world\n\n\nTest"
        result = processor._clean_whitespace(text)
        assert "    " not in result
        assert "\n\n\n" not in result
    
    def test_fix_hyphenation(self):
        """Test hyphenation fixing."""
        processor = TextProcessor()
        text = "This is a test-\nword"
        result = processor._fix_hyphenation(text)
        assert "testword" in result
    
    def test_get_word_count(self):
        """Test word counting."""
        processor = TextProcessor()
        text = "Hello world, this is a test."
        count = processor.get_word_count(text)
        assert count == 6
    
    def test_estimate_reading_time(self):
        """Test reading time estimation."""
        processor = TextProcessor()
        text = " ".join(["word"] * 150)  # 150 words
        time = processor.estimate_reading_time(text, 150)
        assert time == 1.0  # 1 minute
    
    def test_split_into_chunks(self):
        """Test text chunking."""
        processor = TextProcessor()
        text = "Short text."
        chunks = processor.split_into_chunks(text, max_length=100)
        assert len(chunks) == 1
        assert chunks[0] == "Short text."
