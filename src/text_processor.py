"""
Text Processor module for PDF-to-Audio application.
Handles text cleaning, normalization, and enhancement for better TTS output.
"""

import re
from typing import List, Optional
from .logger import logger


class TextProcessor:
    """
    Text processor for cleaning and enhancing extracted text.
    """
    
    def __init__(
        self,
        remove_headers: bool = True,
        remove_footers: bool = True,
        fix_hyphenation: bool = True,
        add_pauses: bool = True
    ):
        """
        Initialize text processor.
        
        Args:
            remove_headers: Remove common header patterns
            remove_footers: Remove common footer patterns (page numbers, etc.)
            fix_hyphenation: Fix word hyphenation at line breaks
            add_pauses: Add pauses at sentence boundaries
        """
        self.remove_headers = remove_headers
        self.remove_footers = remove_footers
        self.fix_hyphenation = fix_hyphenation
        self.add_pauses = add_pauses
        
        logger.debug("TextProcessor initialized")
    
    def process(self, text: str) -> str:
        """
        Process text with all enabled features.
        
        Args:
            text: Raw text to process
            
        Returns:
            Processed text
        """
        if not text:
            return ""
        
        processed = text
        
        # Clean whitespace
        processed = self._clean_whitespace(processed)
        
        # Fix hyphenation
        if self.fix_hyphenation:
            processed = self._fix_hyphenation(processed)
        
        # Remove headers and footers
        if self.remove_headers:
            processed = self._remove_headers(processed)
        if self.remove_footers:
            processed = self._remove_footers(processed)
        
        # Clean special characters
        processed = self._clean_special_chars(processed)
        
        # Add pauses
        if self.add_pauses:
            processed = self._add_pauses(processed)
        
        # Final cleanup
        processed = self._final_cleanup(processed)
        
        return processed
    
    def _clean_whitespace(self, text: str) -> str:
        """Clean excessive whitespace."""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with double newline
        text = re.sub(r'\n\n+', '\n\n', text)
        
        # Remove spaces at start/end of lines
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        return text.strip()
    
    def _fix_hyphenation(self, text: str) -> str:
        """Fix word hyphenation at line breaks."""
        # Match word-\n followed by word continuation
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
        return text
    
    def _remove_headers(self, text: str) -> str:
        """Remove common header patterns."""
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip lines that look like headers (all caps, short, etc.)
            if len(line.strip()) < 50 and line.strip().isupper():
                continue
            
            # Skip lines with common header patterns
            if re.match(r'^(Chapter|CHAPTER|Section|SECTION)\s+\d+', line.strip()):
                continue
            
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _remove_footers(self, text: str) -> str:
        """Remove common footer patterns (page numbers, etc.)."""
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            
            # Skip lines that are just page numbers
            if re.match(r'^\d+$', line_stripped):
                continue
            
            # Skip lines like "Page 5" or "5 of 10"
            if re.match(r'^(Page\s+)?\d+(\s+of\s+\d+)?$', line_stripped, re.IGNORECASE):
                continue
            
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _clean_special_chars(self, text: str) -> str:
        """Clean special characters that don't read well."""
        # Replace common symbols with words
        replacements = {
            '&': ' and ',
            '@': ' at ',
            '#': ' number ',
            '%': ' percent ',
            '$': ' dollars ',
            '€': ' euros ',
            '£': ' pounds ',
            '©': ' copyright ',
            '®': ' registered ',
            '™': ' trademark ',
        }
        
        for symbol, word in replacements.items():
            text = text.replace(symbol, word)
        
        # Remove other special characters that might cause issues
        text = re.sub(r'[^\w\s.,!?;:\-\'"()\n]', ' ', text)
        
        return text
    
    def _add_pauses(self, text: str) -> str:
        """Add pauses at sentence boundaries for more natural speech."""
        # Add slight pause after periods, question marks, exclamation marks
        text = re.sub(r'([.!?])\s+', r'\1 ... ', text)
        
        # Add pause after colons and semicolons
        text = re.sub(r'([;:])\s+', r'\1 .. ', text)
        
        # Add pause after commas
        text = re.sub(r'(,)\s+', r'\1 . ', text)
        
        return text
    
    def _final_cleanup(self, text: str) -> str:
        """Final cleanup pass."""
        # Remove multiple consecutive punctuation
        text = re.sub(r'([.,!?;:])\1+', r'\1', text)
        
        # Clean up spacing around punctuation
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)
        
        # Ensure space after punctuation
        text = re.sub(r'([.,!?;:])([A-Za-z])', r'\1 \2', text)
        
        # Final whitespace cleanup
        text = re.sub(r' +', ' ', text)
        text = re.sub(r'\n\n+', '\n\n', text)
        
        return text.strip()
    
    def split_into_chunks(self, text: str, max_length: int = 5000) -> List[str]:
        """
        Split text into chunks for processing.
        
        Args:
            text: Text to split
            max_length: Maximum chunk length
            
        Returns:
            List of text chunks
        """
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        # Split by sentences
        sentences = re.split(r'([.!?]+\s+)', text)
        
        for i in range(0, len(sentences), 2):
            sentence = sentences[i]
            if i + 1 < len(sentences):
                sentence += sentences[i + 1]
            
            sentence_length = len(sentence)
            
            if current_length + sentence_length > max_length and current_chunk:
                # Save current chunk and start new one
                chunks.append(''.join(current_chunk))
                current_chunk = [sentence]
                current_length = sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunks.append(''.join(current_chunk))
        
        logger.debug(f"Split text into {len(chunks)} chunks")
        return chunks
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        Extract individual sentences from text.
        
        Args:
            text: Text to process
            
        Returns:
            List of sentences
        """
        # Split by sentence-ending punctuation
        sentences = re.split(r'[.!?]+', text)
        
        # Clean and filter
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def get_word_count(self, text: str) -> int:
        """Get word count of text."""
        words = re.findall(r'\b\w+\b', text)
        return len(words)
    
    def estimate_reading_time(self, text: str, words_per_minute: int = 150) -> float:
        """
        Estimate reading time in minutes.
        
        Args:
            text: Text to estimate
            words_per_minute: Reading speed
            
        Returns:
            Estimated time in minutes
        """
        word_count = self.get_word_count(text)
        return word_count / words_per_minute
