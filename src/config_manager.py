"""
Configuration Manager for PDF-to-Audio application.
Handles user preferences, settings, and progress tracking.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from .logger import logger
from .utils import ensure_dir


class ConfigManager:
    """
    Manages application configuration and reading progress.
    """
    
    DEFAULT_CONFIG = {
        'audio': {
            'rate': 150,
            'volume': 1.0,
            'voice_gender': 'neutral',
            'output_format': 'mp3',
            'output_dir': 'output'
        },
        'text_processing': {
            'remove_headers': True,
            'remove_footers': True,
            'fix_hyphenation': True,
            'add_pauses': True
        },
        'pdf': {
            'use_ocr': False,
            'default_page_range': 'all'
        },
        'ui': {
            'theme': 'light',
            'show_text_preview': True,
            'auto_save_progress': True
        },
        'general': {
            'log_level': 'INFO',
            'recent_files_limit': 10
        }
    }
    
    def __init__(self, config_dir: str = 'config'):
        """
        Initialize configuration manager.
        
        Args:
            config_dir: Directory for configuration files
        """
        self.config_dir = ensure_dir(config_dir)
        self.config_file = self.config_dir / 'user_config.json'
        self.progress_file = self.config_dir / 'progress.json'
        self.bookmarks_file = self.config_dir / 'bookmarks.json'
        
        self.config = self._load_config()
        self.progress = self._load_progress()
        self.bookmarks = self._load_bookmarks()
        
        logger.info("ConfigManager initialized")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info(f"Loaded config from {self.config_file}")
                
                # Merge with defaults to ensure all keys exist
                return self._merge_configs(self.DEFAULT_CONFIG, config)
            
            except Exception as e:
                logger.error(f"Error loading config: {e}. Using defaults.")
                return self.DEFAULT_CONFIG.copy()
        else:
            logger.info("No config file found. Using defaults.")
            self._save_config(self.DEFAULT_CONFIG)
            return self.DEFAULT_CONFIG.copy()
    
    def _merge_configs(self, default: Dict, user: Dict) -> Dict:
        """Recursively merge user config with defaults."""
        merged = default.copy()
        
        for key, value in user.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configs(merged[key], value)
            else:
                merged[key] = value
        
        return merged
    
    def _save_config(self, config: Optional[Dict] = None):
        """Save configuration to file."""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2)
            logger.debug(f"Saved config to {self.config_file}")
        
        except Exception as e:
            logger.error(f"Error saving config: {e}")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated path.
        
        Args:
            key_path: Dot-separated path (e.g., 'audio.rate')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path: str, value: Any, save: bool = True):
        """
        Set configuration value by dot-separated path.
        
        Args:
            key_path: Dot-separated path (e.g., 'audio.rate')
            value: Value to set
            save: If True, save to file immediately
        """
        keys = key_path.split('.')
        config = self.config
        
        # Navigate to parent dict
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # Set value
        config[keys[-1]] = value
        
        if save:
            self._save_config()
        
        logger.debug(f"Set config {key_path} = {value}")
    
    def reset_to_defaults(self):
        """Reset configuration to defaults."""
        self.config = self.DEFAULT_CONFIG.copy()
        self._save_config()
        logger.info("Configuration reset to defaults")
    
    # Progress tracking
    
    def _load_progress(self) -> Dict[str, Any]:
        """Load reading progress from file."""
        if self.progress_file.exists():
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading progress: {e}")
                return {}
        return {}
    
    def _save_progress(self):
        """Save reading progress to file."""
        try:
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(self.progress, f, indent=2)
            logger.debug("Saved progress")
        except Exception as e:
            logger.error(f"Error saving progress: {e}")
    
    def save_reading_progress(
        self,
        file_path: str,
        current_page: int,
        total_pages: int,
        metadata: Optional[Dict] = None
    ):
        """
        Save reading progress for a file.
        
        Args:
            file_path: Path to PDF file
            current_page: Current page number (0-indexed)
            total_pages: Total number of pages
            metadata: Optional metadata
        """
        file_key = os.path.abspath(file_path)
        
        self.progress[file_key] = {
            'current_page': current_page,
            'total_pages': total_pages,
            'last_read': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        self._save_progress()
        logger.debug(f"Saved progress for {file_path}: page {current_page + 1}/{total_pages}")
    
    def get_reading_progress(self, file_path: str) -> Optional[Dict]:
        """
        Get reading progress for a file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Progress dictionary or None
        """
        file_key = os.path.abspath(file_path)
        return self.progress.get(file_key)
    
    def clear_reading_progress(self, file_path: str):
        """Clear reading progress for a file."""
        file_key = os.path.abspath(file_path)
        if file_key in self.progress:
            del self.progress[file_key]
            self._save_progress()
            logger.debug(f"Cleared progress for {file_path}")
    
    # Bookmarks
    
    def _load_bookmarks(self) -> Dict[str, Any]:
        """Load bookmarks from file."""
        if self.bookmarks_file.exists():
            try:
                with open(self.bookmarks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading bookmarks: {e}")
                return {}
        return {}
    
    def _save_bookmarks(self):
        """Save bookmarks to file."""
        try:
            with open(self.bookmarks_file, 'w', encoding='utf-8') as f:
                json.dump(self.bookmarks, f, indent=2)
            logger.debug("Saved bookmarks")
        except Exception as e:
            logger.error(f"Error saving bookmarks: {e}")
    
    def add_bookmark(
        self,
        file_path: str,
        page_num: int,
        note: str = "",
        name: Optional[str] = None
    ):
        """
        Add bookmark for a page.
        
        Args:
            file_path: Path to PDF file
            page_num: Page number (0-indexed)
            note: Optional note
            name: Optional bookmark name
        """
        file_key = os.path.abspath(file_path)
        
        if file_key not in self.bookmarks:
            self.bookmarks[file_key] = []
        
        bookmark = {
            'page_num': page_num,
            'name': name or f"Page {page_num + 1}",
            'note': note,
            'created': datetime.now().isoformat()
        }
        
        self.bookmarks[file_key].append(bookmark)
        self._save_bookmarks()
        
        logger.info(f"Added bookmark for {file_path} page {page_num + 1}")
    
    def get_bookmarks(self, file_path: str) -> list:
        """Get all bookmarks for a file."""
        file_key = os.path.abspath(file_path)
        return self.bookmarks.get(file_key, [])
    
    def remove_bookmark(self, file_path: str, page_num: int):
        """Remove bookmark for a page."""
        file_key = os.path.abspath(file_path)
        
        if file_key in self.bookmarks:
            self.bookmarks[file_key] = [
                b for b in self.bookmarks[file_key]
                if b['page_num'] != page_num
            ]
            self._save_bookmarks()
            logger.debug(f"Removed bookmark for {file_path} page {page_num + 1}")
    
    # Recent files
    
    def add_recent_file(self, file_path: str):
        """Add file to recent files list."""
        recent = self.get('general.recent_files', [])
        file_path = os.path.abspath(file_path)
        
        # Remove if already exists
        if file_path in recent:
            recent.remove(file_path)
        
        # Add to beginning
        recent.insert(0, file_path)
        
        # Limit size
        limit = self.get('general.recent_files_limit', 10)
        recent = recent[:limit]
        
        self.set('general.recent_files', recent)
    
    def get_recent_files(self) -> list:
        """Get list of recent files."""
        recent = self.get('general.recent_files', [])
        # Filter out files that no longer exist
        return [f for f in recent if os.path.exists(f)]
