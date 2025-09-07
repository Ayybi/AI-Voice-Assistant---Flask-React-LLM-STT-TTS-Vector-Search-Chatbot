"""
Embeddings Service - Generate text embeddings using various models
"""
import numpy as np
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseEmbeddingsService(ABC):
    """Abstract base class for embeddings services"""
    
    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generate embeddings for a single text"""
        pass
    
    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available"""
        pass

class SentenceTransformersEmbeddingsService(BaseEmbeddingsService):
    """Sentence Transformers embeddings service"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Sentence Transformers model"""
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
        except ImportError:
            print("Sentence Transformers not installed. Install with: pip install sentence-transformers")
        except Exception as e:
            print(f"Error loading Sentence Transformers model: {e}")
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embeddings for a single text"""
        if not self.model:
            return [0.0] * 384  # Default dimension for all-MiniLM-L6-v2
        
        try:
            embedding = self.model.encode(text)
            return embedding.tolist()
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return [0.0] * 384
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        if not self.model:
            return [[0.0] * 384] * len(texts)
        
        try:
            embeddings = self.model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return [[0.0] * 384] * len(texts)
    
    def is_available(self) -> bool:
        """Check if Sentence Transformers is available"""
        return self.model is not None

class OpenAIEmbeddingsService(BaseEmbeddingsService):
    """OpenAI embeddings service"""
    
    def __init__(self, api_key: str, model: str = "text-embedding-ada-002"):
        self.api_key = api_key
        self.model = model
        self.client = None
        self._load_client()
    
    def _load_client(self):
        """Load the OpenAI client"""
        try:
            import openai
            self.client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            print("OpenAI not installed. Install with: pip install openai")
        except Exception as e:
            print(f"Error loading OpenAI client: {e}")
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embeddings for a single text"""
        if not self.client:
            return [0.0] * 1536  # Default dimension for text-embedding-ada-002
        
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return [0.0] * 1536
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        if not self.client:
            return [[0.0] * 1536] * len(texts)
        
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return [[0.0] * 1536] * len(texts)
    
    def is_available(self) -> bool:
        """Check if OpenAI is available"""
        return self.client is not None

class MockEmbeddingsService(BaseEmbeddingsService):
    """Mock embeddings service for development/testing"""
    
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
    
    def embed_text(self, text: str) -> List[float]:
        """Generate mock embeddings"""
        # Simple hash-based mock embedding
        import hashlib
        hash_obj = hashlib.md5(text.encode())
        hash_bytes = hash_obj.digest()
        
        # Convert to float values
        embedding = []
        for i in range(0, len(hash_bytes), 4):
            chunk = hash_bytes[i:i+4]
            while len(chunk) < 4:
                chunk += b'\x00'
            value = int.from_bytes(chunk, byteorder='big') / (2**32)
            embedding.append(value)
        
        # Pad or truncate to desired dimension
        while len(embedding) < self.dimension:
            embedding.append(0.0)
        
        return embedding[:self.dimension]
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate mock embeddings for multiple texts"""
        return [self.embed_text(text) for text in texts]
    
    def is_available(self) -> bool:
        """Mock service is always available"""
        return True

class EmbeddingsService:
    """Main embeddings service with provider switching"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_provider = None
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the embeddings provider based on configuration"""
        # Try OpenAI first if API key is available
        if self.config.get('OPENAI_API_KEY'):
            self.current_provider = OpenAIEmbeddingsService(self.config['OPENAI_API_KEY'])
            if self.current_provider.is_available():
                return
        
        # Fallback to Sentence Transformers
        model_name = self.config.get('EMBEDDINGS_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
        self.current_provider = SentenceTransformersEmbeddingsService(model_name)
        
        if not self.current_provider.is_available():
            # Fallback to mock service
            self.current_provider = MockEmbeddingsService()
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embeddings for a single text"""
        return self.current_provider.embed_text(text)
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        return self.current_provider.embed_texts(texts)
    
    def switch_provider(self, provider_type: str, **kwargs):
        """Switch to a different embeddings provider"""
        if provider_type == "openai":
            self.current_provider = OpenAIEmbeddingsService(
                kwargs.get('api_key', ''),
                kwargs.get('model', 'text-embedding-ada-002')
            )
        elif provider_type == "sentence_transformers":
            self.current_provider = SentenceTransformersEmbeddingsService(
                kwargs.get('model_name', 'sentence-transformers/all-MiniLM-L6-v2')
            )
        else:
            self.current_provider = MockEmbeddingsService()
    
    def get_current_provider(self) -> str:
        """Get the name of the current provider"""
        return type(self.current_provider).__name__
