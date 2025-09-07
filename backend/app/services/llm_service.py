"""
LLM Service - Swappable LLM providers (Gemini, Ollama, GPT4All)
"""
import google.generativeai as genai
import requests
import json
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseLLMService(ABC):
    """Abstract base class for LLM services"""
    
    @abstractmethod
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate a response from the LLM"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available"""
        pass

class GeminiLLMService(BaseLLMService):
    """Google Gemini LLM service"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate response using Gemini"""
        if not self.api_key:
            return "Gemini API key not configured"
        
        try:
            full_prompt = f"{context}\n\n{prompt}" if context else prompt
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def is_available(self) -> bool:
        """Check if Gemini is available"""
        return bool(self.api_key)

class OllamaLLMService(BaseLLMService):
    """Ollama LLM service"""
    
    def __init__(self, base_url: str, model: str = "llama2"):
        self.base_url = base_url
        self.model = model
    
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate response using Ollama"""
        try:
            full_prompt = f"{context}\n\n{prompt}" if context else prompt
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json().get("response", "No response generated")
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def is_available(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

class LLMService:
    """Main LLM service with provider switching"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_provider = None
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the LLM provider based on configuration"""
        # Try Gemini first if API key is available
        if self.config.get('GEMINI_API_KEY'):
            self.current_provider = GeminiLLMService(self.config['GEMINI_API_KEY'])
            if self.current_provider.is_available():
                return
        
        # Fallback to Ollama
        ollama_url = self.config.get('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.current_provider = OllamaLLMService(ollama_url)
        
        if not self.current_provider.is_available():
            # Fallback to a mock service for development
            self.current_provider = MockLLMService()
    
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate a response using the current provider"""
        return self.current_provider.generate_response(prompt, context)
    
    def switch_provider(self, provider_type: str, **kwargs):
        """Switch to a different LLM provider"""
        if provider_type == "gemini":
            self.current_provider = GeminiLLMService(kwargs.get('api_key', ''))
        elif provider_type == "ollama":
            self.current_provider = OllamaLLMService(
                kwargs.get('base_url', 'http://localhost:11434'),
                kwargs.get('model', 'llama2')
            )
        else:
            self.current_provider = MockLLMService()
    
    def get_current_provider(self) -> str:
        """Get the name of the current provider"""
        return type(self.current_provider).__name__

class MockLLMService(BaseLLMService):
    """Mock LLM service for development/testing"""
    
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate a mock response"""
        return f"Mock response to: {prompt[:50]}..."
    
    def is_available(self) -> bool:
        """Mock service is always available"""
        return True
