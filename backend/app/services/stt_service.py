"""
Speech-to-Text Service - Swappable STT providers (Vosk, Coqui STT)
"""
import os
import json
import wave
import requests
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

class BaseSTTService(ABC):
    """Abstract base class for STT services"""
    
    @abstractmethod
    def transcribe(self, audio_file_path: str) -> str:
        """Transcribe audio file to text"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available"""
        pass

class VoskSTTService(BaseSTTService):
    """Vosk STT service for offline speech recognition"""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Vosk model"""
        try:
            import vosk
            if os.path.exists(self.model_path):
                self.model = vosk.Model(self.model_path)
        except ImportError:
            print("Vosk not installed. Install with: pip install vosk")
        except Exception as e:
            print(f"Error loading Vosk model: {e}")
    
    def transcribe(self, audio_file_path: str) -> str:
        """Transcribe audio using Vosk"""
        if not self.model:
            return "Vosk model not available"
        
        try:
            import vosk
            import wave
            
            wf = wave.open(audio_file_path, 'rb')
            rec = vosk.KaldiRecognizer(self.model, wf.getframerate())
            
            results = []
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    if result.get('text'):
                        results.append(result['text'])
            
            # Get final result
            final_result = json.loads(rec.FinalResult())
            if final_result.get('text'):
                results.append(final_result['text'])
            
            wf.close()
            return ' '.join(results)
        except Exception as e:
            return f"Error transcribing audio: {str(e)}"
    
    def is_available(self) -> bool:
        """Check if Vosk is available"""
        return self.model is not None

class CoquiSTTService(BaseSTTService):
    """Coqui STT service"""
    
    def __init__(self, model_name: str = "english"):
        self.model_name = model_name
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Coqui STT model"""
        try:
            import stt
            self.model = stt.Model(f"models/{self.model_name}.tflite")
        except ImportError:
            print("Coqui STT not installed. Install with: pip install coqui-stt")
        except Exception as e:
            print(f"Error loading Coqui STT model: {e}")
    
    def transcribe(self, audio_file_path: str) -> str:
        """Transcribe audio using Coqui STT"""
        if not self.model:
            return "Coqui STT model not available"
        
        try:
            import stt
            import wave
            
            wf = wave.open(audio_file_path, 'rb')
            audio_data = wf.readframes(wf.getnframes())
            wf.close()
            
            return self.model.stt(audio_data)
        except Exception as e:
            return f"Error transcribing audio: {str(e)}"
    
    def is_available(self) -> bool:
        """Check if Coqui STT is available"""
        return self.model is not None

class MockSTTService(BaseSTTService):
    """Mock STT service for development/testing"""
    
    def transcribe(self, audio_file_path: str) -> str:
        """Return mock transcription"""
        return "This is a mock transcription of the audio file."
    
    def is_available(self) -> bool:
        """Mock service is always available"""
        return True

class STTService:
    """Main STT service with provider switching"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_provider = None
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the STT provider based on configuration"""
        stt_model = self.config.get('STT_MODEL', 'vosk')
        
        if stt_model == 'vosk':
            model_path = self.config.get('VOSK_MODEL_PATH', './models/vosk')
            self.current_provider = VoskSTTService(model_path)
        elif stt_model == 'coqui':
            self.current_provider = CoquiSTTService()
        else:
            self.current_provider = MockSTTService()
        
        if not self.current_provider.is_available():
            self.current_provider = MockSTTService()
    
    def transcribe(self, audio_file_path: str) -> str:
        """Transcribe audio using the current provider"""
        return self.current_provider.transcribe(audio_file_path)
    
    def switch_provider(self, provider_type: str, **kwargs):
        """Switch to a different STT provider"""
        if provider_type == "vosk":
            self.current_provider = VoskSTTService(kwargs.get('model_path', './models/vosk'))
        elif provider_type == "coqui":
            self.current_provider = CoquiSTTService(kwargs.get('model_name', 'english'))
        else:
            self.current_provider = MockSTTService()
    
    def get_current_provider(self) -> str:
        """Get the name of the current provider"""
        return type(self.current_provider).__name__
