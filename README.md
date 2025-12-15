# PDF-to-Audio Converter

A comprehensive Python application for converting PDF documents to audio files or live speech. Features include MP3/WAV export, voice customization, OCR support for scanned PDFs, and both CLI and GUI interfaces.

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Features

### Core Functionality
- **📄 PDF to Audio Conversion**: Convert any PDF document to audio
- **🎵 Multiple Audio Formats**: Export to MP3, WAV, or OGG
- **🎙️ Live Reading**: Read PDFs aloud in real-time
- **📖 OCR Support**: Extract text from scanned PDFs using Tesseract

### Voice Customization
- **🗣️ Voice Selection**: Choose male, female, or neutral voices
- **⚡ Adjustable Speed**: Control speech rate (50-300 WPM)
- **🔊 Volume Control**: Set volume level (0.0 to 1.0)

### Advanced Features
- **📑 Page Range Selection**: Process specific pages (e.g., "1-10,15,20-25")
- **🧹 Text Cleaning**: Automatic removal of headers, footers, and formatting
- **⏸️ Natural Pauses**: Intelligent pause insertion for better listening
- **💾 Progress Tracking**: Resume reading from where you left off
- **🔖 Bookmarks**: Mark and return to specific pages
- **📝 Recent Files**: Quick access to recently opened PDFs

### User Interfaces
- **🖥️ Graphical Interface**: User-friendly GUI with tkinter
- **⌨️ Command-Line Interface**: Powerful CLI with rich options
- **📊 Progress Indicators**: Visual feedback during processing

## 📦 Installation

### Prerequisites

**Python 3.8 or higher** is required.

### Step 1: Clone or Download

```bash
git clone https://github.com/yourusername/pdf-to-audio.git
cd pdf-to-audio
```

### Step 2: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Install System Dependencies (Optional but Recommended)

For full functionality, install these system-level tools:

#### Windows (using Chocolatey)
```bash
choco install ffmpeg tesseract
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install ffmpeg tesseract-ocr
```

#### macOS (using Homebrew)
```bash
brew install ffmpeg tesseract
```

**Note**: 
- **FFmpeg** is required for MP3/OGG export
- **Tesseract** is required for OCR (scanned PDF) support

## 🚀 Usage

### Graphical Interface (GUI)

Launch the GUI for an easy-to-use interface:

```bash
python main.py --gui
```

Features:
- Browse and select PDF files
- Adjust voice settings with sliders and dropdowns
- Preview extracted text
- Export to file or read aloud
- Visual progress tracking

### Command-Line Interface (CLI)

#### Basic Examples

```bash
# Convert PDF to MP3 (default)
python main.py --file document.pdf --output audiobook

# Read PDF aloud
python main.py --file book.pdf --live

# Convert specific pages
python main.py --file document.pdf --pages 1-10 --output chapter1

# Use OCR for scanned PDF
python main.py --file scanned.pdf --ocr --output scanned_audio
```

#### Advanced Examples

```bash
# Custom voice settings
python main.py --file book.pdf --rate 180 --volume 0.8 --voice female --output audiobook

# Export to WAV format
python main.py --file document.pdf --format wav --output audio

# Resume from last position
python main.py --file book.pdf --resume --live

# Disable text cleaning
python main.py --file document.pdf --no-clean --output raw_audio

# Verbose logging
python main.py --file document.pdf --verbose --output audiobook
```

#### CLI Options

```
--file, -f          Path to PDF file
--output, -o        Output filename (without extension)
--format            Audio format: mp3, wav, ogg (default: mp3)
--pages, -p         Page range (e.g., "1-5,8,10-12" or "all")
--rate, -r          Speech rate in WPM (default: 150)
--volume, -v        Volume level 0.0-1.0 (default: 1.0)
--voice             Voice gender: male, female, neutral
--ocr               Use OCR for scanned PDFs
--no-clean          Disable text cleaning
--live, -l          Read aloud instead of exporting
--gui, -g           Launch GUI
--resume            Resume from last position
--verbose           Enable verbose logging
--list-voices       List available voices
```

### Backward Compatibility

The old simple usage still works:

```bash
python main.py path/to/file.pdf
```

This will read the PDF aloud using default settings.

## 📁 Project Structure

```
pdf-to-audio/
├── src/
│   ├── __init__.py
│   ├── audio_engine.py      # Audio processing and TTS
│   ├── pdf_reader.py         # PDF parsing and text extraction
│   ├── text_processor.py     # Text cleaning and enhancement
│   ├── config_manager.py     # Configuration and progress tracking
│   ├── cli.py                # Command-line interface
│   ├── gui.py                # Graphical user interface
│   ├── logger.py             # Logging system
│   └── utils.py              # Utility functions
├── config/
│   └── default_config.json   # Default configuration
├── output/                   # Generated audio files (created automatically)
├── logs/                     # Log files (created automatically)
├── main.py                   # Main entry point
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## ⚙️ Configuration

Configuration is stored in `config/user_config.json` (created automatically on first run).

### Default Settings

```json
{
  "audio": {
    "rate": 150,
    "volume": 1.0,
    "voice_gender": "neutral",
    "output_format": "mp3",
    "output_dir": "output"
  },
  "text_processing": {
    "remove_headers": true,
    "remove_footers": true,
    "fix_hyphenation": true,
    "add_pauses": true
  },
  "pdf": {
    "use_ocr": false,
    "default_page_range": "all"
  }
}
```

You can edit this file directly or use the GUI settings panel.

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## 🐛 Troubleshooting

### "gTTS not available" warning
- Install gTTS: `pip install gTTS`
- Or use WAV format instead of MP3

### "pydub not available" warning
- Install pydub: `pip install pydub`
- Install FFmpeg (see installation section)

### "OCR not available" warning
- Install pytesseract: `pip install pytesseract`
- Install Tesseract OCR (see installation section)

### No audio output
- Check volume settings
- Verify audio device is working
- Try different voice or TTS engine

### "File not found" error
- Use absolute paths or ensure file exists
- Check file permissions

## 📝 Examples

### Example 1: Convert Entire Book to MP3

```bash
python main.py --file "My Book.pdf" --output "My Book Audio" --rate 160 --voice female
```

### Example 2: Read Specific Chapter Aloud

```bash
python main.py --file textbook.pdf --pages 45-67 --live --rate 140
```

### Example 3: OCR Scanned Document

```bash
python main.py --file scanned_doc.pdf --ocr --output scanned_audio --format wav
```

### Example 4: Quick Preview

```bash
python main.py --file document.pdf --pages 1-3 --live
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **pyttsx3** - Text-to-speech conversion
- **PyPDF2** - PDF parsing
- **gTTS** - Google Text-to-Speech
- **pytesseract** - OCR capabilities
- **pydub** - Audio processing

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Email: support@example.com

## 🗺️ Roadmap

- [ ] Multi-language support
- [ ] Background music option
- [ ] Cloud storage integration
- [ ] Mobile app
- [ ] EPUB and DOCX support
- [ ] AI-powered text summarization
- [ ] Voice cloning

---

**Made with ❤️ by the PDF-to-Audio Team**
