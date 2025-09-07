# 🎤 AI Voice & Video Assistant

A full-stack AI assistant application with swappable LLM, STT, TTS, and Vector DB providers. Built with Flask, React, and modern AI technologies.

## ✨ Features

- **🔄 Swappable Providers**: Easily switch between different AI service providers
- **🎙️ Voice Processing**: Speech-to-text and text-to-speech capabilities
- **🧠 Multiple LLMs**: Support for Gemini, Ollama, GPT4All, and more
- **🔍 Vector Search**: ChromaDB, FAISS, and other vector databases
- **🎨 Modern UI**: Beautiful React frontend with Tailwind CSS
- **🐳 Docker Ready**: Complete containerization with docker-compose
- **⚙️ Environment Management**: Separate configs for dev/prod/test

## 🏗️ Architecture

### Backend (Flask + Python)
- **Framework**: Flask with dependency injection
- **Server**: Uvicorn ASGI server
- **Architecture**: Clean architecture with service layer
- **Dependency Injection**: Swappable service providers

### Frontend (React + Vite)
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS
- **State Management**: Custom hooks
- **Audio**: Web Audio API for recording/playback

### AI Services
- **LLM**: Gemini API, Ollama, GPT4All
- **STT**: Vosk, Coqui STT
- **TTS**: Coqui TTS, pyttsx3
- **Embeddings**: Sentence Transformers, OpenAI
- **Vector DB**: ChromaDB, FAISS

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- Docker & Docker Compose (optional)

### 1. Clone the Repository
```bash
git clone <repository-url>
cd ai-voice-video-assistant
```

### 2. Environment Setup
```bash
# Copy environment file
cp envs/env.dev envs/.env.dev

# Edit the environment file with your API keys
nano envs/.env.dev
```

### 3. Backend Setup
```bash
cd backend

# Install dependencies
pip install -e .

# Install optional dependencies
pip install -e ".[stt,tts,openai]"

# Run the backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 5. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/v1/health

## 🐳 Docker Setup

### Using Docker Compose (Recommended)
```bash
# Start all services
docker-compose up -d

# Start with Ollama (local LLM)
docker-compose --profile ollama up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Individual Services
```bash
# Backend only
docker-compose up backend

# Frontend only
docker-compose up frontend
```

## ⚙️ Configuration

### Environment Variables

#### Required API Keys
```bash
# Gemini API (for LLM)
GEMINI_API_KEY=your_gemini_api_key_here

# OpenAI API (optional, for embeddings)
OPENAI_API_KEY=your_openai_api_key_here
```

#### Service Configuration
```bash
# LLM Provider
OLLAMA_BASE_URL=http://localhost:11434

# STT/TTS Models
VOSK_MODEL_PATH=./models/vosk
TTS_MODEL=coqui
STT_MODEL=vosk

# Vector Database
VECTOR_DB_TYPE=chromadb
CHROMADB_PATH=./data/chromadb
FAISS_INDEX_PATH=./data/faiss

# Embeddings
EMBEDDINGS_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Service Providers

#### LLM Providers
- **Gemini**: Google's Gemini API (free tier available)
- **Ollama**: Local LLM server (free, requires setup)
- **GPT4All**: Local LLM (free, requires setup)

#### STT Providers
- **Vosk**: Offline speech recognition (free)
- **Coqui STT**: Open-source STT (free)

#### TTS Providers
- **Coqui TTS**: High-quality neural TTS (free)
- **pyttsx3**: System TTS (free)

#### Vector DB Providers
- **ChromaDB**: Persistent vector database (free)
- **FAISS**: Facebook's similarity search (free)

## 📡 API Endpoints

### Core Endpoints
- `POST /api/v1/chat` - Conversational AI
- `POST /api/v1/speech-to-text` - Audio transcription
- `POST /api/v1/text-to-speech` - Audio synthesis
- `POST /api/v1/embed` - Text embeddings
- `POST /api/v1/vector-search` - Semantic search
- `POST /api/v1/documents` - Add documents to vector DB

### Management Endpoints
- `GET /api/v1/health` - Health check
- `GET /api/v1/status` - Service status
- `POST /api/v1/provider/switch` - Switch service providers

### Example API Usage

#### Chat with AI
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?"}'
```

#### Speech to Text
```bash
curl -X POST http://localhost:8000/api/v1/speech-to-text \
  -F "audio=@recording.wav"
```

#### Text to Speech
```bash
curl -X POST http://localhost:8000/api/v1/text-to-speech \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, this is a test"}' \
  --output speech.wav
```

## 🛠️ Development

### Project Structure
```
ai-voice-video-assistant/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── core/          # Configuration & DI
│   │   ├── models/        # Request/Response models
│   │   ├── services/      # AI service implementations
│   │   └── tests/         # Unit tests
│   ├── pyproject.toml     # Python dependencies
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/           # API client
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom hooks
│   │   ├── pages/         # Page components
│   │   └── styles/        # CSS styles
│   ├── package.json       # Node dependencies
│   └── Dockerfile
├── envs/                  # Environment configurations
├── docker-compose.yml     # Docker services
└── README.md
```

### Adding New Providers

#### 1. Create Service Implementation
```python
# backend/app/services/new_service.py
class NewLLMService(BaseLLMService):
    def __init__(self, config):
        # Initialize your service
        
    def generate_response(self, prompt, context=None):
        # Implement your logic
        return response
    
    def is_available(self):
        # Check if service is available
        return True
```

#### 2. Update Main Service
```python
# backend/app/services/llm_service.py
def _initialize_provider(self):
    if self.config.get('NEW_SERVICE_API_KEY'):
        self.current_provider = NewLLMService(self.config)
        if self.current_provider.is_available():
            return
    # ... existing providers
```

#### 3. Update Configuration
```bash
# envs/env.dev
NEW_SERVICE_API_KEY=your_api_key_here
```

### Running Tests
```bash
cd backend
pytest app/tests/
```

### Code Quality
```bash
# Backend
cd backend
black app/
flake8 app/
mypy app/

# Frontend
cd frontend
npm run lint
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Backend Won't Start
- Check if port 8000 is available
- Verify Python dependencies are installed
- Check environment variables in `envs/env.dev`

#### 2. Frontend Connection Issues
- Ensure backend is running on port 8000
- Check CORS settings in backend
- Verify `VITE_API_URL` in frontend

#### 3. Audio Recording Issues
- Check microphone permissions in browser
- Ensure HTTPS for production (required for microphone access)
- Test with different browsers

#### 4. Service Provider Issues
- Check API keys are valid
- Verify service URLs are correct
- Check service availability with `/api/v1/status`

### Logs
```bash
# Docker logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Local development
# Backend logs appear in terminal
# Frontend logs in browser console
```

## 📚 Additional Resources

### Free AI Services
- [Gemini API](https://ai.google.dev/) - Google's AI API
- [Ollama](https://ollama.ai/) - Local LLM server
- [Vosk](https://alphacephei.com/vosk/) - Offline STT
- [Coqui TTS](https://github.com/coqui-ai/TTS) - Neural TTS
- [Sentence Transformers](https://www.sbert.net/) - Text embeddings

### Documentation
- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Docker Compose](https://docs.docker.com/compose/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google for Gemini API
- Ollama team for local LLM server
- Coqui team for open-source TTS
- Vosk team for offline STT
- All open-source contributors

---

**Happy coding! 🚀**
