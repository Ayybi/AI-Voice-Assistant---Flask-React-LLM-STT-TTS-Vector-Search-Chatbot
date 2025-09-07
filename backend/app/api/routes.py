"""
API routes for the AI Voice & Video Assistant
"""
import os
import tempfile
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
from dependency_injector.wiring import inject, Provide

from app.models.request_models import (
    ChatRequest, EmbedRequest, EmbedBatchRequest, 
    VectorSearchRequest, AddDocumentsRequest, SwitchProviderRequest
)
from app.models.response_models import (
    ChatResponse, EmbedResponse, EmbedBatchResponse,
    VectorSearchResponse, AddDocumentsResponse, SwitchProviderResponse,
    ServiceStatusResponse, ErrorResponse
)
from app.core.container import Container

api_bp = Blueprint('api', __name__)

# Configure upload folder
UPLOAD_FOLDER = './uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'm4a', 'ogg'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "AI Voice & Video Assistant API is running"})

@api_bp.route('/chat', methods=['POST'])
@inject
def chat(llm_service=Provide[Container.llm_service]):
    """Chat endpoint for conversational AI"""
    try:
        data = request.get_json()
        chat_request = ChatRequest(**data)
        
        response_text = llm_service.generate_response(
            chat_request.message, 
            chat_request.context
        )
        
        return jsonify(ChatResponse(
            response=response_text,
            conversation_id=chat_request.conversation_id,
            provider=llm_service.get_current_provider()
        ).dict())
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="chat_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/speech-to-text', methods=['POST'])
@inject
def speech_to_text(stt_service=Provide[Container.stt_service]):
    """Speech-to-text endpoint"""
    try:
        if 'audio' not in request.files:
            return jsonify(ErrorResponse(
                error="no_audio_file",
                message="No audio file provided"
            ).dict()), 400
        
        file = request.files['audio']
        if file.filename == '':
            return jsonify(ErrorResponse(
                error="no_file_selected",
                message="No file selected"
            ).dict()), 400
        
        if file and allowed_file(file.filename):
            # Save uploaded file temporarily
            filename = secure_filename(file.filename)
            temp_path = os.path.join(tempfile.gettempdir(), filename)
            file.save(temp_path)
            
            # Transcribe audio
            transcription = stt_service.transcribe(temp_path)
            
            # Clean up temporary file
            os.remove(temp_path)
            
            return jsonify({
                "transcription": transcription,
                "provider": stt_service.get_current_provider()
            })
        
        return jsonify(ErrorResponse(
            error="invalid_file_type",
            message="Invalid file type. Allowed types: wav, mp3, m4a, ogg"
        ).dict()), 400
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="stt_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/text-to-speech', methods=['POST'])
@inject
def text_to_speech(tts_service=Provide[Container.tts_service]):
    """Text-to-speech endpoint"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify(ErrorResponse(
                error="no_text_provided",
                message="No text provided for synthesis"
            ).dict()), 400
        
        # Generate audio file
        audio_path = tts_service.synthesize(text)
        
        if not audio_path or not os.path.exists(audio_path):
            return jsonify(ErrorResponse(
                error="tts_failed",
                message="Failed to generate audio"
            ).dict()), 500
        
        return send_file(
            audio_path,
            as_attachment=True,
            download_name='synthesized_audio.wav',
            mimetype='audio/wav'
        )
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="tts_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/embed', methods=['POST'])
@inject
def embed_text(embeddings_service=Provide[Container.embeddings_service]):
    """Generate embeddings for a single text"""
    try:
        data = request.get_json()
        embed_request = EmbedRequest(**data)
        
        embedding = embeddings_service.embed_text(embed_request.text)
        
        return jsonify(EmbedResponse(
            embedding=embedding,
            provider=embeddings_service.get_current_provider()
        ).dict())
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="embed_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/embed/batch', methods=['POST'])
@inject
def embed_texts_batch(embeddings_service=Provide[Container.embeddings_service]):
    """Generate embeddings for multiple texts"""
    try:
        data = request.get_json()
        embed_request = EmbedBatchRequest(**data)
        
        embeddings = embeddings_service.embed_texts(embed_request.texts)
        
        return jsonify(EmbedBatchResponse(
            embeddings=embeddings,
            provider=embeddings_service.get_current_provider()
        ).dict())
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="embed_batch_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/vector-search', methods=['POST'])
@inject
def vector_search(
    vector_db_service=Provide[Container.vector_db_service],
    embeddings_service=Provide[Container.embeddings_service]
):
    """Perform vector search"""
    try:
        data = request.get_json()
        search_request = VectorSearchRequest(**data)
        
        # Generate query embedding
        query_embedding = embeddings_service.embed_text(search_request.query)
        
        # Search vector database
        results = vector_db_service.search(query_embedding, search_request.k)
        
        # Format results
        formatted_results = []
        for doc, score, metadata in results:
            formatted_results.append({
                "document": doc,
                "score": score,
                "metadata": metadata
            })
        
        return jsonify(VectorSearchResponse(
            results=formatted_results,
            provider=vector_db_service.get_current_provider()
        ).dict())
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="vector_search_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/documents', methods=['POST'])
@inject
def add_documents(
    vector_db_service=Provide[Container.vector_db_service],
    embeddings_service=Provide[Container.embeddings_service]
):
    """Add documents to vector database"""
    try:
        data = request.get_json()
        add_request = AddDocumentsRequest(**data)
        
        # Generate embeddings
        embeddings = embeddings_service.embed_texts(add_request.texts)
        
        # Add to vector database
        document_ids = vector_db_service.add_documents(
            add_request.texts,
            embeddings,
            add_request.metadatas
        )
        
        return jsonify(AddDocumentsResponse(
            document_ids=document_ids,
            provider=vector_db_service.get_current_provider()
        ).dict())
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="add_documents_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/provider/switch', methods=['POST'])
@inject
def switch_provider(
    llm_service=Provide[Container.llm_service],
    stt_service=Provide[Container.stt_service],
    tts_service=Provide[Container.tts_service],
    embeddings_service=Provide[Container.embeddings_service],
    vector_db_service=Provide[Container.vector_db_service]
):
    """Switch service provider"""
    try:
        data = request.get_json()
        switch_request = SwitchProviderRequest(**data)
        
        service_map = {
            'llm': llm_service,
            'stt': stt_service,
            'tts': tts_service,
            'embeddings': embeddings_service,
            'vector_db': vector_db_service
        }
        
        if switch_request.service not in service_map:
            return jsonify(ErrorResponse(
                error="invalid_service",
                message=f"Invalid service: {switch_request.service}"
            ).dict()), 400
        
        service = service_map[switch_request.service]
        service.switch_provider(switch_request.provider, **(switch_request.config or {}))
        
        return jsonify(SwitchProviderResponse(
            success=True,
            message=f"Switched {switch_request.service} to {switch_request.provider}",
            current_provider=service.get_current_provider()
        ).dict())
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="switch_provider_error",
            message=str(e)
        ).dict()), 500

@api_bp.route('/status', methods=['GET'])
@inject
def get_status(
    llm_service=Provide[Container.llm_service],
    stt_service=Provide[Container.stt_service],
    tts_service=Provide[Container.tts_service],
    embeddings_service=Provide[Container.embeddings_service],
    vector_db_service=Provide[Container.vector_db_service]
):
    """Get status of all services"""
    try:
        services = [
            ('llm', llm_service),
            ('stt', stt_service),
            ('tts', tts_service),
            ('embeddings', embeddings_service),
            ('vector_db', vector_db_service)
        ]
        
        status_list = []
        for service_name, service in services:
            try:
                available = service.current_provider.is_available() if hasattr(service, 'current_provider') else False
                provider = service.get_current_provider() if hasattr(service, 'get_current_provider') else 'Unknown'
                status_list.append(ServiceStatusResponse(
                    service=service_name,
                    provider=provider,
                    available=available
                ).dict())
            except Exception as e:
                status_list.append(ServiceStatusResponse(
                    service=service_name,
                    provider='Unknown',
                    available=False,
                    message=str(e)
                ).dict())
        
        return jsonify({"services": status_list})
    
    except Exception as e:
        return jsonify(ErrorResponse(
            error="status_error",
            message=str(e)
        ).dict()), 500
