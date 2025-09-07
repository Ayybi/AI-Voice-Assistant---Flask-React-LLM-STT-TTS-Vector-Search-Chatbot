"""
Dependency injection container for the application
"""
from dependency_injector import containers, providers
from app.services.llm_service import LLMService
from app.services.stt_service import STTService
from app.services.tts_service import TTSService
from app.services.embeddings_service import EmbeddingsService
from app.services.vector_db_service import VectorDBService
from app.core.config import get_config

class Container(containers.DeclarativeContainer):
    """Dependency injection container"""
    
    # Configuration
    config = providers.Configuration()
    
    # Services
    llm_service = providers.Singleton(
        LLMService,
        config=config
    )
    
    stt_service = providers.Singleton(
        STTService,
        config=config
    )
    
    tts_service = providers.Singleton(
        TTSService,
        config=config
    )
    
    embeddings_service = providers.Singleton(
        EmbeddingsService,
        config=config
    )
    
    vector_db_service = providers.Singleton(
        VectorDBService,
        config=config
    )

def configure_container():
    """Configure the container with application settings"""
    container = Container()
    config = get_config()
    container.config.from_dict(config)
    return container
