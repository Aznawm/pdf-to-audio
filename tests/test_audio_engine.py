"""
Unit tests for Audio Engine module.
"""

import pytest
from src.audio_engine import AudioEngine, AudioFormat, VoiceGender


class TestAudioEngine:
    """Test cases for AudioEngine class."""
    
    def test_init(self):
        """Test initialization."""
        engine = AudioEngine()
        assert engine.rate == 150
        assert engine.volume == 1.0
        assert engine.voice_gender == VoiceGender.NEUTRAL
    
    def test_set_rate(self):
        """Test setting speech rate."""
        engine = AudioEngine()
        engine.set_rate(200)
        assert engine.rate == 200
    
    def test_set_volume(self):
        """Test setting volume."""
        engine = AudioEngine()
        engine.set_volume(0.5)
        assert engine.volume == 0.5
        
        # Test clamping
        engine.set_volume(1.5)
        assert engine.volume == 1.0
        
        engine.set_volume(-0.5)
        assert engine.volume == 0.0
    
    def test_set_voice_gender(self):
        """Test setting voice gender."""
        engine = AudioEngine()
        engine.set_voice_gender(VoiceGender.FEMALE)
        assert engine.voice_gender == VoiceGender.FEMALE
    
    def test_get_available_voices(self):
        """Test getting available voices."""
        engine = AudioEngine()
        voices = engine.get_available_voices()
        assert isinstance(voices, list)
