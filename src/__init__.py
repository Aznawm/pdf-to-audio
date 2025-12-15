"""
PDF-to-Audio Converter
A comprehensive tool for converting PDF documents to audio files or live speech.
"""

__version__ = "2.0.0"
__author__ = "PDF-to-Audio Team"

from .audio_engine import AudioEngine
from .pdf_reader import PDFReader
from .text_processor import TextProcessor
from .config_manager import ConfigManager

__all__ = [
    'AudioEngine',
    'PDFReader',
    'TextProcessor',
    'ConfigManager',
]
