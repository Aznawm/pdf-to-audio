#!/usr/bin/env python3
"""
PDF-to-Audio Converter
A comprehensive tool for converting PDF documents to audio files or live speech.

Usage:
    python main.py --file document.pdf --output audiobook.mp3
    python main.py --gui
    python main.py --help

For backward compatibility, you can still use:
    python main.py path/to/file.pdf
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.cli import CLI
from src.logger import logger


def main():
    """Main entry point for PDF-to-Audio application."""
    try:
        # Check for backward compatibility (single argument = file path)
        if len(sys.argv) == 2 and not sys.argv[1].startswith('-'):
            # Old usage: python main.py file.pdf
            # Convert to new CLI format
            sys.argv = [sys.argv[0], '--file', sys.argv[1], '--live']
        
        # Run CLI
        cli = CLI()
        cli.run()
    
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        sys.exit(0)
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
