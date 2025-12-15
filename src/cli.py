"""
Command-Line Interface for PDF-to-Audio application.
Provides enhanced CLI with rich argument parsing and interactive mode.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
from .logger import logger, setup_logger
from .audio_engine import AudioEngine, AudioFormat, VoiceGender
from .pdf_reader import PDFReader
from .text_processor import TextProcessor
from .config_manager import ConfigManager
from .utils import validate_file, format_time

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    logger.warning("tqdm not available. Progress bars will be disabled.")


class CLI:
    """Command-line interface handler."""
    
    def __init__(self):
        """Initialize CLI."""
        self.config = ConfigManager()
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create argument parser."""
        parser = argparse.ArgumentParser(
            description='PDF-to-Audio Converter - Convert PDF documents to audio files or live speech',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Convert PDF to MP3
  python main.py --file book.pdf --output audiobook.mp3
  
  # Read specific pages aloud
  python main.py --file document.pdf --pages 1-10 --live
  
  # Export with custom voice settings
  python main.py --file book.pdf --rate 180 --volume 0.8 --voice female
  
  # Use OCR for scanned PDFs
  python main.py --file scanned.pdf --ocr --output scanned_audio.mp3
  
  # Launch GUI
  python main.py --gui
            """
        )
        
        # File options
        parser.add_argument(
            '--file', '-f',
            type=str,
            help='Path to PDF file'
        )
        
        parser.add_argument(
            '--pages', '-p',
            type=str,
            default='all',
            help='Page range (e.g., "1-5,8,10-12" or "all")'
        )
        
        # Output options
        parser.add_argument(
            '--output', '-o',
            type=str,
            help='Output filename (without extension)'
        )
        
        parser.add_argument(
            '--format',
            type=str,
            choices=['mp3', 'wav', 'ogg'],
            default=None,
            help='Output audio format (default: from config or mp3)'
        )
        
        parser.add_argument(
            '--output-dir',
            type=str,
            default=None,
            help='Output directory (default: from config or "output")'
        )
        
        # Voice options
        parser.add_argument(
            '--rate', '-r',
            type=int,
            default=None,
            help='Speech rate in words per minute (default: from config or 150)'
        )
        
        parser.add_argument(
            '--volume', '-v',
            type=float,
            default=None,
            help='Volume level 0.0 to 1.0 (default: from config or 1.0)'
        )
        
        parser.add_argument(
            '--voice',
            type=str,
            choices=['male', 'female', 'neutral'],
            default=None,
            help='Voice gender preference (default: from config or neutral)'
        )
        
        # Processing options
        parser.add_argument(
            '--ocr',
            action='store_true',
            help='Use OCR for scanned PDFs'
        )
        
        parser.add_argument(
            '--no-clean',
            action='store_true',
            help='Disable text cleaning (headers, footers, etc.)'
        )
        
        # Mode options
        parser.add_argument(
            '--live', '-l',
            action='store_true',
            help='Read aloud instead of exporting to file'
        )
        
        parser.add_argument(
            '--gui', '-g',
            action='store_true',
            help='Launch graphical user interface'
        )
        
        # Other options
        parser.add_argument(
            '--resume',
            action='store_true',
            help='Resume from last saved position'
        )
        
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose logging'
        )
        
        parser.add_argument(
            '--list-voices',
            action='store_true',
            help='List available voices and exit'
        )
        
        return parser
    
    def run(self, args=None):
        """
        Run CLI application.
        
        Args:
            args: Command-line arguments (None = sys.argv)
        """
        parsed_args = self.parser.parse_args(args)
        
        # Set up logging level
        if parsed_args.verbose:
            setup_logger(level='DEBUG')
        
        # List voices and exit
        if parsed_args.list_voices:
            self._list_voices()
            return
        
        # Launch GUI
        if parsed_args.gui:
            self._launch_gui()
            return
        
        # Get file path
        file_path = parsed_args.file
        if not file_path:
            file_path = input("Enter the path to your PDF file: ").strip().strip('"')
        
        if not validate_file(file_path, ['.pdf']):
            logger.error("Invalid PDF file")
            sys.exit(1)
        
        # Add to recent files
        self.config.add_recent_file(file_path)
        
        # Check for resume
        start_page = 0
        if parsed_args.resume:
            progress = self.config.get_reading_progress(file_path)
            if progress:
                start_page = progress['current_page']
                logger.info(f"Resuming from page {start_page + 1}")
        
        # Process PDF
        if parsed_args.live:
            self._process_live(file_path, parsed_args, start_page)
        else:
            self._process_export(file_path, parsed_args, start_page)
    
    def _list_voices(self):
        """List available voices."""
        print("\nAvailable Voices:")
        print("-" * 60)
        
        engine = AudioEngine()
        voices = engine.get_available_voices()
        
        for i, voice in enumerate(voices, 1):
            print(f"{i}. {voice['name']}")
            print(f"   ID: {voice['id']}")
            print(f"   Languages: {', '.join(voice['languages']) if voice['languages'] else 'N/A'}")
            print()
    
    def _launch_gui(self):
        """Launch GUI application."""
        try:
            from .gui import PDFToAudioGUI
            logger.info("Launching GUI...")
            app = PDFToAudioGUI(self.config)
            app.run()
        except ImportError as e:
            logger.error(f"GUI not available: {e}")
            print("GUI dependencies not installed. Please install tkinter.")
            sys.exit(1)
    
    def _process_live(self, file_path: str, args, start_page: int = 0):
        """Process PDF with live speech."""
        logger.info(f"Processing {file_path} (live mode)")
        
        # Initialize components
        pdf_reader = PDFReader(file_path)
        text_processor = TextProcessor(
            remove_headers=not args.no_clean,
            remove_footers=not args.no_clean
        )
        audio_engine = AudioEngine(
            rate=args.rate or self.config.get('audio.rate'),
            volume=args.volume or self.config.get('audio.volume'),
            voice_gender=VoiceGender(args.voice or self.config.get('audio.voice_gender'))
        )
        
        # Get pages to read
        pages_data = pdf_reader.get_pages_text(args.pages, args.ocr)
        
        # Filter from start page
        pages_data = [p for p in pages_data if p['page_num'] >= start_page]
        
        logger.info(f"Reading {len(pages_data)} pages starting from page {start_page + 1}")
        
        # Process each page
        iterator = tqdm(pages_data, desc="Reading") if TQDM_AVAILABLE else pages_data
        
        for page_data in iterator:
            page_num = page_data['page_num']
            text = page_data['text']
            
            if not text.strip():
                logger.warning(f"Page {page_num + 1} has no text")
                continue
            
            # Process text
            processed_text = text_processor.process(text)
            
            # Speak
            if not TQDM_AVAILABLE:
                print(f"Reading page {page_num + 1}/{pdf_reader.total_pages}...")
            
            audio_engine.speak_text(processed_text)
            
            # Save progress
            if self.config.get('ui.auto_save_progress'):
                self.config.save_reading_progress(
                    file_path,
                    page_num,
                    pdf_reader.total_pages
                )
        
        logger.info("Finished reading PDF")
    
    def _process_export(self, file_path: str, args, start_page: int = 0):
        """Process PDF and export to audio file."""
        logger.info(f"Processing {file_path} (export mode)")
        
        # Initialize components
        pdf_reader = PDFReader(file_path)
        text_processor = TextProcessor(
            remove_headers=not args.no_clean,
            remove_footers=not args.no_clean
        )
        
        # Determine output format
        format_str = args.format or self.config.get('audio.output_format', 'mp3')
        audio_format = AudioFormat(format_str)
        
        # Determine output directory
        output_dir = args.output_dir or self.config.get('audio.output_dir', 'output')
        
        audio_engine = AudioEngine(
            rate=args.rate or self.config.get('audio.rate'),
            volume=args.volume or self.config.get('audio.volume'),
            voice_gender=VoiceGender(args.voice or self.config.get('audio.voice_gender')),
            output_dir=output_dir
        )
        
        # Get output filename
        if args.output:
            output_name = args.output
        else:
            output_name = Path(file_path).stem + "_audio"
        
        # Extract all text
        logger.info("Extracting text from PDF...")
        all_text = pdf_reader.get_all_text(args.pages, args.ocr)
        
        if not all_text.strip():
            logger.error("No text extracted from PDF")
            sys.exit(1)
        
        # Process text
        logger.info("Processing text...")
        processed_text = text_processor.process(all_text)
        
        # Estimate time
        estimated_time = text_processor.estimate_reading_time(
            processed_text,
            audio_engine.rate
        )
        logger.info(f"Estimated audio length: {format_time(estimated_time * 60)}")
        
        # Export to file
        logger.info(f"Exporting to {audio_format.value.upper()} file...")
        output_file = audio_engine.export_to_file(
            processed_text,
            output_name,
            audio_format
        )
        
        if output_file:
            logger.info(f"Successfully created: {output_file}")
            print(f"\n✓ Audio file created: {output_file}")
        else:
            logger.error("Failed to create audio file")
            sys.exit(1)


def main():
    """Main entry point for CLI."""
    cli = CLI()
    cli.run()


if __name__ == '__main__':
    main()
