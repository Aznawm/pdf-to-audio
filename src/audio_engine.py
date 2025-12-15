"""
Audio Engine for PDF-to-Audio application.
Handles text-to-speech conversion with support for live playback and file export.
"""

import os
import pyttsx3
from pathlib import Path
from typing import Optional, Callable, List
from enum import Enum
from .logger import logger
from .utils import ensure_dir, sanitize_filename

# Try to import optional dependencies
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    logger.warning("gTTS not available. MP3 export will be limited.")

try:
    from pydub import AudioSegment
    from pydub.playback import play
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    logger.warning("pydub not available. Audio format conversion will be limited.")


class AudioFormat(Enum):
    """Supported audio output formats."""
    MP3 = "mp3"
    WAV = "wav"
    OGG = "ogg"


class VoiceGender(Enum):
    """Voice gender options."""
    MALE = "male"
    FEMALE = "female"
    NEUTRAL = "neutral"


class AudioEngine:
    """
    Audio engine for text-to-speech conversion.
    Supports both live playback and file export in multiple formats.
    """
    
    def __init__(
        self,
        rate: int = 150,
        volume: float = 1.0,
        voice_gender: VoiceGender = VoiceGender.NEUTRAL,
        output_dir: str = "output"
    ):
        """
        Initialize audio engine.
        
        Args:
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
            voice_gender: Preferred voice gender
            output_dir: Directory for output files
        """
        self.rate = rate
        self.volume = volume
        self.voice_gender = voice_gender
        self.output_dir = ensure_dir(output_dir)
        
        # Initialize pyttsx3 for live playback
        try:
            self.engine = pyttsx3.init()
            self._configure_engine()
            self.live_available = True
        except Exception as e:
            logger.error(f"Failed to initialize pyttsx3: {e}")
            self.engine = None
            self.live_available = False
        
        logger.info(f"AudioEngine initialized: rate={rate}, volume={volume}, gender={voice_gender.value}")
    
    def _configure_engine(self):
        """Configure pyttsx3 engine with current settings."""
        if not self.engine:
            return
        
        try:
            # Set rate
            self.engine.setProperty('rate', self.rate)
            
            # Set volume
            self.engine.setProperty('volume', self.volume)
            
            # Set voice based on gender preference
            voices = self.engine.getProperty('voices')
            if voices:
                selected_voice = None
                
                # Try to find voice matching gender preference
                for voice in voices:
                    voice_name = voice.name.lower()
                    if self.voice_gender == VoiceGender.FEMALE and 'female' in voice_name:
                        selected_voice = voice.id
                        break
                    elif self.voice_gender == VoiceGender.MALE and 'male' in voice_name:
                        selected_voice = voice.id
                        break
                
                # Fallback to first available voice
                if not selected_voice:
                    selected_voice = voices[0].id
                
                self.engine.setProperty('voice', selected_voice)
                logger.debug(f"Voice set to: {selected_voice}")
        
        except Exception as e:
            logger.warning(f"Error configuring engine: {e}")
    
    def set_rate(self, rate: int):
        """Set speech rate."""
        self.rate = rate
        if self.engine:
            self.engine.setProperty('rate', rate)
        logger.debug(f"Speech rate set to {rate}")
    
    def set_volume(self, volume: float):
        """Set volume level (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))
        if self.engine:
            self.engine.setProperty('volume', self.volume)
        logger.debug(f"Volume set to {self.volume}")
    
    def set_voice_gender(self, gender: VoiceGender):
        """Set preferred voice gender."""
        self.voice_gender = gender
        self._configure_engine()
        logger.debug(f"Voice gender set to {gender.value}")
    
    def get_available_voices(self) -> List[dict]:
        """
        Get list of available voices.
        
        Returns:
            List of voice dictionaries with id, name, and languages
        """
        if not self.engine:
            return []
        
        voices = self.engine.getProperty('voices')
        return [
            {
                'id': voice.id,
                'name': voice.name,
                'languages': voice.languages
            }
            for voice in voices
        ]
    
    def speak_text(self, text: str, blocking: bool = True):
        """
        Speak text using live TTS.
        
        Args:
            text: Text to speak
            blocking: If True, wait for speech to complete
        """
        if not self.live_available or not self.engine:
            logger.error("Live speech not available")
            return
        
        if not text.strip():
            logger.warning("Empty text provided for speech")
            return
        
        try:
            self.engine.say(text)
            if blocking:
                self.engine.runAndWait()
        except Exception as e:
            logger.error(f"Error during speech: {e}")
    
    def export_to_file(
        self,
        text: str,
        output_file: str,
        format: AudioFormat = AudioFormat.MP3,
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> Optional[str]:
        """
        Export text to audio file.
        
        Args:
            text: Text to convert
            output_file: Output filename (without extension)
            format: Audio format
            progress_callback: Optional callback for progress updates
            
        Returns:
            Path to created file, or None if failed
        """
        if not text.strip():
            logger.warning("Empty text provided for export")
            return None
        
        # Sanitize filename
        output_file = sanitize_filename(output_file)
        
        # Use gTTS for MP3 export if available
        if format == AudioFormat.MP3 and GTTS_AVAILABLE:
            return self._export_with_gtts(text, output_file, progress_callback)
        
        # Use pyttsx3 for WAV export
        elif format == AudioFormat.WAV:
            return self._export_with_pyttsx3(text, output_file, progress_callback)
        
        # Convert to other formats using pydub
        elif PYDUB_AVAILABLE:
            wav_file = self._export_with_pyttsx3(text, output_file, progress_callback)
            if wav_file:
                return self._convert_format(wav_file, format)
            return None
        
        else:
            logger.error(f"Cannot export to {format.value}. Missing dependencies.")
            return None
    
    def _export_with_gtts(
        self,
        text: str,
        output_file: str,
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> Optional[str]:
        """Export using gTTS (Google Text-to-Speech)."""
        try:
            output_path = self.output_dir / f"{output_file}.mp3"
            
            logger.info(f"Generating MP3 with gTTS: {output_path}")
            
            # Create gTTS object
            tts = gTTS(text=text, lang='en', slow=False)
            
            # Save to file
            tts.save(str(output_path))
            
            if progress_callback:
                progress_callback(100)
            
            logger.info(f"Successfully created: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error exporting with gTTS: {e}")
            return None
    
    def _export_with_pyttsx3(
        self,
        text: str,
        output_file: str,
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> Optional[str]:
        """Export using pyttsx3."""
        if not self.engine:
            logger.error("pyttsx3 engine not available")
            return None
        
        try:
            output_path = self.output_dir / f"{output_file}.wav"
            
            logger.info(f"Generating WAV with pyttsx3: {output_path}")
            
            # Save to file
            self.engine.save_to_file(text, str(output_path))
            self.engine.runAndWait()
            
            if progress_callback:
                progress_callback(100)
            
            logger.info(f"Successfully created: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error exporting with pyttsx3: {e}")
            return None
    
    def _convert_format(self, input_file: str, target_format: AudioFormat) -> Optional[str]:
        """Convert audio file to different format using pydub."""
        if not PYDUB_AVAILABLE:
            logger.error("pydub not available for format conversion")
            return None
        
        try:
            logger.info(f"Converting {input_file} to {target_format.value}")
            
            # Load audio file
            audio = AudioSegment.from_wav(input_file)
            
            # Generate output path
            output_path = Path(input_file).with_suffix(f".{target_format.value}")
            
            # Export in target format
            audio.export(str(output_path), format=target_format.value)
            
            logger.info(f"Successfully converted to: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error converting format: {e}")
            return None
    
    def stop(self):
        """Stop current speech."""
        if self.engine:
            try:
                self.engine.stop()
            except Exception as e:
                logger.error(f"Error stopping engine: {e}")
    
    def __del__(self):
        """Cleanup resources."""
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass
