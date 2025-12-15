"""
Graphical User Interface for PDF-to-Audio application.
Built with tkinter for cross-platform compatibility.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from pathlib import Path
from typing import Optional
from .logger import logger
from .audio_engine import AudioEngine, AudioFormat, VoiceGender
from .pdf_reader import PDFReader
from .text_processor import TextProcessor
from .config_manager import ConfigManager


class PDFToAudioGUI:
    """Main GUI application class."""
    
    def __init__(self, config: Optional[ConfigManager] = None):
        """
        Initialize GUI.
        
        Args:
            config: Configuration manager instance
        """
        self.config = config or ConfigManager()
        self.root = tk.Tk()
        self.root.title("PDF-to-Audio Converter")
        self.root.geometry("900x700")
        
        # State variables
        self.current_file = None
        self.pdf_reader = None
        self.audio_engine = None
        self.text_processor = None
        self.is_processing = False
        self.processing_thread = None
        
        # Create UI
        self._create_menu()
        self._create_widgets()
        self._load_settings()
        
        logger.info("GUI initialized")
    
    def _create_menu(self):
        """Create menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open PDF...", command=self._open_file, accelerator="Ctrl+O")
        file_menu.add_separator()
        
        # Recent files
        recent_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="Recent Files", menu=recent_menu)
        self._populate_recent_files(recent_menu)
        
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Settings menu
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        settings_menu.add_command(label="Preferences...", command=self._show_preferences)
        settings_menu.add_command(label="Reset to Defaults", command=self._reset_settings)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
        
        # Keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self._open_file())
    
    def _populate_recent_files(self, menu):
        """Populate recent files menu."""
        recent_files = self.config.get_recent_files()
        
        if not recent_files:
            menu.add_command(label="(No recent files)", state=tk.DISABLED)
            return
        
        for file_path in recent_files[:10]:
            file_name = Path(file_path).name
            menu.add_command(
                label=file_name,
                command=lambda f=file_path: self._load_file(f)
            )
    
    def _create_widgets(self):
        """Create main UI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # File selection section
        self._create_file_section(main_frame)
        
        # Options section
        self._create_options_section(main_frame)
        
        # Text preview section
        self._create_preview_section(main_frame)
        
        # Progress section
        self._create_progress_section(main_frame)
        
        # Control buttons
        self._create_control_buttons(main_frame)
        
        # Status bar
        self._create_status_bar()
    
    def _create_file_section(self, parent):
        """Create file selection section."""
        file_frame = ttk.LabelFrame(parent, text="PDF File", padding="10")
        file_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="File:").grid(row=0, column=0, sticky=tk.W)
        
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state='readonly')
        file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        browse_btn = ttk.Button(file_frame, text="Browse...", command=self._open_file)
        browse_btn.grid(row=0, column=2, sticky=tk.E)
        
        # File info
        self.file_info_var = tk.StringVar(value="No file loaded")
        info_label = ttk.Label(file_frame, textvariable=self.file_info_var, foreground="gray")
        info_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))
    
    def _create_options_section(self, parent):
        """Create options section."""
        options_frame = ttk.LabelFrame(parent, text="Options", padding="10")
        options_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Create notebook for tabs
        notebook = ttk.Notebook(options_frame)
        notebook.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Audio tab
        audio_tab = ttk.Frame(notebook, padding="10")
        notebook.add(audio_tab, text="Audio")
        self._create_audio_options(audio_tab)
        
        # Pages tab
        pages_tab = ttk.Frame(notebook, padding="10")
        notebook.add(pages_tab, text="Pages")
        self._create_pages_options(pages_tab)
        
        # Processing tab
        processing_tab = ttk.Frame(notebook, padding="10")
        notebook.add(processing_tab, text="Processing")
        self._create_processing_options(processing_tab)
    
    def _create_audio_options(self, parent):
        """Create audio options."""
        # Voice rate
        ttk.Label(parent, text="Speech Rate (WPM):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.rate_var = tk.IntVar(value=150)
        rate_spin = ttk.Spinbox(parent, from_=50, to=300, textvariable=self.rate_var, width=10)
        rate_spin.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Volume
        ttk.Label(parent, text="Volume:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.volume_var = tk.DoubleVar(value=1.0)
        volume_scale = ttk.Scale(parent, from_=0.0, to=1.0, variable=self.volume_var, orient=tk.HORIZONTAL)
        volume_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # Voice gender
        ttk.Label(parent, text="Voice:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.voice_var = tk.StringVar(value="neutral")
        voice_combo = ttk.Combobox(parent, textvariable=self.voice_var, values=["male", "female", "neutral"], state='readonly', width=10)
        voice_combo.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Output format
        ttk.Label(parent, text="Output Format:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.format_var = tk.StringVar(value="mp3")
        format_combo = ttk.Combobox(parent, textvariable=self.format_var, values=["mp3", "wav", "ogg"], state='readonly', width=10)
        format_combo.grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
    
    def _create_pages_options(self, parent):
        """Create pages options."""
        ttk.Label(parent, text="Page Range:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.page_range_var = tk.StringVar(value="all")
        page_entry = ttk.Entry(parent, textvariable=self.page_range_var, width=20)
        page_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(parent, text='Examples: "all", "1-10", "1,3,5-8"', foreground="gray").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Resume option
        self.resume_var = tk.BooleanVar(value=False)
        resume_check = ttk.Checkbutton(parent, text="Resume from last position", variable=self.resume_var)
        resume_check.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=10)
    
    def _create_processing_options(self, parent):
        """Create processing options."""
        self.use_ocr_var = tk.BooleanVar(value=False)
        ocr_check = ttk.Checkbutton(parent, text="Use OCR for scanned PDFs", variable=self.use_ocr_var)
        ocr_check.grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.clean_text_var = tk.BooleanVar(value=True)
        clean_check = ttk.Checkbutton(parent, text="Clean text (remove headers/footers)", variable=self.clean_text_var)
        clean_check.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.add_pauses_var = tk.BooleanVar(value=True)
        pauses_check = ttk.Checkbutton(parent, text="Add natural pauses", variable=self.add_pauses_var)
        pauses_check.grid(row=2, column=0, sticky=tk.W, pady=5)
    
    def _create_preview_section(self, parent):
        """Create text preview section."""
        preview_frame = ttk.LabelFrame(parent, text="Text Preview", padding="10")
        preview_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        
        self.preview_text = scrolledtext.ScrolledText(preview_frame, height=10, wrap=tk.WORD, state=tk.DISABLED)
        self.preview_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    def _create_progress_section(self, parent):
        """Create progress section."""
        progress_frame = ttk.Frame(parent)
        progress_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.progress_label_var = tk.StringVar(value="Ready")
        progress_label = ttk.Label(progress_frame, textvariable=self.progress_label_var)
        progress_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
    
    def _create_control_buttons(self, parent):
        """Create control buttons."""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=4, column=0, sticky=tk.E, pady=(0, 10))
        
        self.export_btn = ttk.Button(button_frame, text="Export to File", command=self._export_audio, width=15)
        self.export_btn.grid(row=0, column=0, padx=5)
        
        self.read_btn = ttk.Button(button_frame, text="Read Aloud", command=self._read_aloud, width=15)
        self.read_btn.grid(row=0, column=1, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="Stop", command=self._stop_processing, width=15, state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=2, padx=5)
    
    def _create_status_bar(self):
        """Create status bar."""
        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        status_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(status_frame, textvariable=self.status_var, padding="5")
        status_label.grid(row=0, column=0, sticky=tk.W)
    
    def _load_settings(self):
        """Load settings from config."""
        self.rate_var.set(self.config.get('audio.rate', 150))
        self.volume_var.set(self.config.get('audio.volume', 1.0))
        self.voice_var.set(self.config.get('audio.voice_gender', 'neutral'))
        self.format_var.set(self.config.get('audio.output_format', 'mp3'))
        self.use_ocr_var.set(self.config.get('pdf.use_ocr', False))
        self.clean_text_var.set(self.config.get('text_processing.remove_headers', True))
        self.add_pauses_var.set(self.config.get('text_processing.add_pauses', True))
    
    def _save_settings(self):
        """Save current settings to config."""
        self.config.set('audio.rate', self.rate_var.get())
        self.config.set('audio.volume', self.volume_var.get())
        self.config.set('audio.voice_gender', self.voice_var.get())
        self.config.set('audio.output_format', self.format_var.get())
        self.config.set('pdf.use_ocr', self.use_ocr_var.get())
        self.config.set('text_processing.remove_headers', self.clean_text_var.get())
        self.config.set('text_processing.add_pauses', self.add_pauses_var.get())
    
    def _open_file(self):
        """Open file dialog."""
        file_path = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if file_path:
            self._load_file(file_path)
    
    def _load_file(self, file_path: str):
        """Load PDF file."""
        try:
            self.current_file = file_path
            self.file_path_var.set(file_path)
            
            # Load PDF
            self.pdf_reader = PDFReader(file_path)
            
            # Update file info
            metadata = self.pdf_reader.get_metadata()
            info_text = f"{metadata['total_pages']} pages"
            if metadata.get('title') and metadata['title'] != 'Unknown':
                info_text += f" - {metadata['title']}"
            self.file_info_var.set(info_text)
            
            # Load preview
            self._load_preview()
            
            # Add to recent files
            self.config.add_recent_file(file_path)
            
            self.status_var.set(f"Loaded: {Path(file_path).name}")
            logger.info(f"Loaded PDF: {file_path}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load PDF:\n{str(e)}")
            logger.error(f"Error loading PDF: {e}")
    
    def _load_preview(self):
        """Load text preview from first page."""
        if not self.pdf_reader:
            return
        
        try:
            # Get first page text
            text = self.pdf_reader.get_page_text(0, self.use_ocr_var.get())
            
            # Update preview
            self.preview_text.config(state=tk.NORMAL)
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, text[:1000] + ("..." if len(text) > 1000 else ""))
            self.preview_text.config(state=tk.DISABLED)
        
        except Exception as e:
            logger.error(f"Error loading preview: {e}")
    
    def _export_audio(self):
        """Export PDF to audio file."""
        if not self.current_file:
            messagebox.showwarning("No File", "Please select a PDF file first.")
            return
        
        # Get output filename
        output_file = filedialog.asksaveasfilename(
            title="Save Audio File",
            defaultextension=f".{self.format_var.get()}",
            filetypes=[
                (f"{self.format_var.get().upper()} files", f"*.{self.format_var.get()}"),
                ("All files", "*.*")
            ],
            initialfile=Path(self.current_file).stem + "_audio"
        )
        
        if not output_file:
            return
        
        # Start processing in thread
        self._start_processing(lambda: self._export_worker(output_file))
    
    def _read_aloud(self):
        """Read PDF aloud."""
        if not self.current_file:
            messagebox.showwarning("No File", "Please select a PDF file first.")
            return
        
        # Start processing in thread
        self._start_processing(self._read_worker)
    
    def _start_processing(self, worker_func):
        """Start processing in background thread."""
        if self.is_processing:
            messagebox.showwarning("Processing", "Already processing. Please wait or stop current operation.")
            return
        
        self.is_processing = True
        self.export_btn.config(state=tk.DISABLED)
        self.read_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        
        self.processing_thread = threading.Thread(target=worker_func, daemon=True)
        self.processing_thread.start()
    
    def _export_worker(self, output_file: str):
        """Worker thread for export."""
        try:
            # Save settings
            self._save_settings()
            
            # Initialize components
            self.text_processor = TextProcessor(
                remove_headers=self.clean_text_var.get(),
                remove_footers=self.clean_text_var.get(),
                add_pauses=self.add_pauses_var.get()
            )
            
            self.audio_engine = AudioEngine(
                rate=self.rate_var.get(),
                volume=self.volume_var.get(),
                voice_gender=VoiceGender(self.voice_var.get())
            )
            
            # Extract text
            self.root.after(0, lambda: self.progress_label_var.set("Extracting text..."))
            all_text = self.pdf_reader.get_all_text(
                self.page_range_var.get(),
                self.use_ocr_var.get()
            )
            
            # Process text
            self.root.after(0, lambda: self.progress_label_var.set("Processing text..."))
            processed_text = self.text_processor.process(all_text)
            
            # Export
            self.root.after(0, lambda: self.progress_label_var.set("Generating audio..."))
            self.root.after(0, lambda: self.progress_var.set(50))
            
            output_path = self.audio_engine.export_to_file(
                processed_text,
                Path(output_file).stem,
                AudioFormat(self.format_var.get())
            )
            
            self.root.after(0, lambda: self.progress_var.set(100))
            self.root.after(0, lambda: self.progress_label_var.set("Complete!"))
            self.root.after(0, lambda: self.status_var.set(f"Exported: {Path(output_file).name}"))
            self.root.after(0, lambda: messagebox.showinfo("Success", f"Audio file created:\n{output_path}"))
        
        except Exception as e:
            logger.error(f"Export error: {e}")
            self.root.after(0, lambda: messagebox.showerror("Error", f"Export failed:\n{str(e)}"))
        
        finally:
            self.root.after(0, self._finish_processing)
    
    def _read_worker(self):
        """Worker thread for reading aloud."""
        try:
            # Save settings
            self._save_settings()
            
            # Initialize components
            self.text_processor = TextProcessor(
                remove_headers=self.clean_text_var.get(),
                remove_footers=self.clean_text_var.get(),
                add_pauses=self.add_pauses_var.get()
            )
            
            self.audio_engine = AudioEngine(
                rate=self.rate_var.get(),
                volume=self.volume_var.get(),
                voice_gender=VoiceGender(self.voice_var.get())
            )
            
            # Get pages
            pages_data = self.pdf_reader.get_pages_text(
                self.page_range_var.get(),
                self.use_ocr_var.get()
            )
            
            total_pages = len(pages_data)
            
            for i, page_data in enumerate(pages_data):
                if not self.is_processing:
                    break
                
                page_num = page_data['page_num']
                text = page_data['text']
                
                if not text.strip():
                    continue
                
                # Update progress
                progress = int((i + 1) / total_pages * 100)
                self.root.after(0, lambda p=progress: self.progress_var.set(p))
                self.root.after(0, lambda n=page_num: self.progress_label_var.set(f"Reading page {n + 1}/{total_pages}..."))
                
                # Process and speak
                processed_text = self.text_processor.process(text)
                self.audio_engine.speak_text(processed_text)
            
            self.root.after(0, lambda: self.progress_label_var.set("Finished reading"))
            self.root.after(0, lambda: self.status_var.set("Reading complete"))
        
        except Exception as e:
            logger.error(f"Reading error: {e}")
            self.root.after(0, lambda: messagebox.showerror("Error", f"Reading failed:\n{str(e)}"))
        
        finally:
            self.root.after(0, self._finish_processing)
    
    def _stop_processing(self):
        """Stop current processing."""
        self.is_processing = False
        if self.audio_engine:
            self.audio_engine.stop()
        self.progress_label_var.set("Stopped")
        self.status_var.set("Operation stopped")
    
    def _finish_processing(self):
        """Finish processing and reset UI."""
        self.is_processing = False
        self.export_btn.config(state=tk.NORMAL)
        self.read_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
    
    def _show_preferences(self):
        """Show preferences dialog."""
        messagebox.showinfo("Preferences", "Preferences dialog coming soon!")
    
    def _reset_settings(self):
        """Reset settings to defaults."""
        if messagebox.askyesno("Reset Settings", "Reset all settings to defaults?"):
            self.config.reset_to_defaults()
            self._load_settings()
            messagebox.showinfo("Reset", "Settings reset to defaults")
    
    def _show_about(self):
        """Show about dialog."""
        about_text = """PDF-to-Audio Converter v2.0
        
A comprehensive tool for converting PDF documents
to audio files or live speech.

Features:
• Multiple audio formats (MP3, WAV, OGG)
• Voice customization
• OCR support for scanned PDFs
• Text cleaning and processing
• Progress tracking and bookmarks

© 2024 PDF-to-Audio Team"""
        
        messagebox.showinfo("About", about_text)
    
    def run(self):
        """Run the GUI application."""
        logger.info("Starting GUI")
        self.root.mainloop()


if __name__ == '__main__':
    app = PDFToAudioGUI()
    app.run()
