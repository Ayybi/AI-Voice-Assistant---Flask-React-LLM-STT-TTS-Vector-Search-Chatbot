"""
Configuration management for the application
"""
import os
from pathlib import Path
from typing import Dict, Any

def load_env_file(env_file: str) -> Dict[str, str]:
    """Load environment variables from a file"""
    env_vars = {}
    env_path = Path(env_file)
    
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip().strip('"\'')
    
    return env_vars

def get_config() -> Dict[str, Any]:
    """Get application configuration based on environment"""
    # Determine environment
    env = os.getenv('ENVIRONMENT', 'dev')
    
    # Load base environment variables
    base_env_path = Path(__file__).parent.parent.parent.parent / 'envs' / f'.env.{env}'
    env_vars = load_env_file(str(base_env_path))
    
    # Override with system environment variables
    for key, value in os.environ.items():
        env_vars[key] = value
    
    config = {
        'DEBUG': env_vars.get('DEBUG', 'True').lower() == 'true',
        'SECRET_KEY': env_vars.get('SECRET_KEY', 'dev-secret-key-change-in-production'),
        'ENVIRONMENT': env,
        
        # API Keys
        'GEMINI_API_KEY': env_vars.get('GEMINI_API_KEY', ''),
        'OPENAI_API_KEY': env_vars.get('OPENAI_API_KEY', ''),
        
        # Service URLs
        'OLLAMA_BASE_URL': env_vars.get('OLLAMA_BASE_URL', 'http://localhost:11434'),
        'VOSK_MODEL_PATH': env_vars.get('VOSK_MODEL_PATH', './models/vosk'),
        
        # Vector DB
        'VECTOR_DB_TYPE': env_vars.get('VECTOR_DB_TYPE', 'chromadb'),
        'CHROMADB_PATH': env_vars.get('CHROMADB_PATH', './data/chromadb'),
        'FAISS_INDEX_PATH': env_vars.get('FAISS_INDEX_PATH', './data/faiss'),
        
        # Embeddings
        'EMBEDDINGS_MODEL': env_vars.get('EMBEDDINGS_MODEL', 'sentence-transformers/all-MiniLM-L6-v2'),
        
        # TTS/STT
        'TTS_MODEL': env_vars.get('TTS_MODEL', 'tts_models/en/ljspeech/tacotron2-DDC'),
        'STT_MODEL': env_vars.get('STT_MODEL', 'vosk'),
        
        # File uploads
        'MAX_CONTENT_LENGTH': int(env_vars.get('MAX_CONTENT_LENGTH', '16777216')),  # 16MB
        'UPLOAD_FOLDER': env_vars.get('UPLOAD_FOLDER', './uploads'),
    }
    
    return config
