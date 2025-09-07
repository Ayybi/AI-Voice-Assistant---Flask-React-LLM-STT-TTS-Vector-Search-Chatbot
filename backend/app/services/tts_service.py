"""
Text-to-Speech Service - Swappable TTS providers (Coqui TTS, etc.)
"""
import os
import tempfile
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

class BaseTTSService(ABC):
    """Abstract base class for TTS services"""
    
    @abstractmethod
    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Synthesize text to speech and return audio file path"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available"""
        pass

class CoquiTTSService(BaseTTSService):
    """Coqui TTS service"""
    
    def __init__(self, model_name: str = "tts_models/en/ljspeech/tacotron2-DDC"):
        self.model_name = model_name
        self.tts = None
        self._load_model()
    
    def _load_model(self):
        """Load the Coqui TTS model"""
        try:
            from TTS.api import TTS
            self.tts = TTS(model_name=self.model_name)
        except ImportError:
            print("Coqui TTS not installed. Install with: pip install TTS")
        except Exception as e:
            print(f"Error loading Coqui TTS model: {e}")
    
    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Synthesize text to speech using Coqui TTS"""
        if not self.tts:
            return ""
        
        try:
            if not output_path:
                # Create temporary file
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
                output_path = temp_file.name
                temp_file.close()
            
            self.tts.tts_to_file(text=text, file_path=output_path)
            return output_path
        except Exception as e:
            print(f"Error synthesizing speech: {e}")
            return ""
    
    def is_available(self) -> bool:
        """Check if Coqui TTS is available"""
        return self.tts is not None

class Pyttsx3TTSService(BaseTTSService):
    """pyttsx3 TTS service (built-in system TTS)"""
    
    def __init__(self):
        self.engine = None
        self._load_engine()
    
    def _load_engine(self):
        """Load the pyttsx3 engine"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            # Set properties
            self.engine.setProperty('rate', 150)  # Speed of speech
            self.engine.setProperty('volume', 0.9)  # Volume level
        except ImportError:
            print("pyttsx3 not installed. Install with: pip install pyttsx3")
        except Exception as e:
            print(f"Error loading pyttsx3 engine: {e}")
    
    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Synthesize text to speech using pyttsx3"""
        if not self.engine:
            return ""
        
        try:
            if not output_path:
                # Create temporary file
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
                output_path = temp_file.name
                temp_file.close()
            
            # Save to file
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
            return output_path
        except Exception as e:
            print(f"Error synthesizing speech: {e}")
            return ""
    
    def is_available(self) -> bool:
        """Check if pyttsx3 is available"""
        return self.engine is not None

class MockTTSService(BaseTTSService):
    """Mock TTS service for development/testing"""
    
    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Create a mock audio file"""
        if not output_path:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            output_path = temp_file.name
            temp_file.close()
        
        # Create a minimal WAV file
        import wave
        import struct
        
        # Create a simple sine wave
        sample_rate = 44100
        duration = 1.0  # 1 second
        frequency = 440  # A4 note
        
        frames = []
        for i in range(int(sample_rate * duration)):
            value = int(32767 * 0.3 * (i / sample_rate))  # Simple ramp
            frames.append(struct.pack('<h', value))
        
        with wave.open(output_path, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(b''.join(frames))
        
        return output_path
    
    def is_available(self) -> bool:
        """Mock service is always available"""
        return True

class TTSService:
    """Main TTS service with provider switching"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_provider = None
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the TTS provider based on configuration"""
        tts_model = self.config.get('TTS_MODEL', 'coqui')
        
        if tts_model == 'coqui':
            model_name = self.config.get('TTS_MODEL', 'tts_models/en/ljspeech/tacotron2-DDC')
            self.current_provider = CoquiTTSService(model_name)
        elif tts_model == 'pyttsx3':
            self.current_provider = Pyttsx3TTSService()
        else:
            self.current_provider = MockTTSService()
        
        if not self.current_provider.is_available():
            self.current_provider = MockTTSService()
    
    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Synthesize text to speech using the current provider"""
        return self.current_provider.synthesize(text, output_path)
    
    def switch_provider(self, provider_type: str, **kwargs):
        """Switch to a different TTS provider"""
        if provider_type == "coqui":
            self.current_provider = CoquiTTSService(kwargs.get('model_name', 'tts_models/en/ljspeech/tacotron2-DDC'))
        elif provider_type == "pyttsx3":
            self.current_provider = Pyttsx3TTSService()
        else:
            self.current_provider = MockTTSService()
    
    def get_current_provider(self) -> str:
        """Get the name of the current provider"""
        return type(self.current_provider).__name__
