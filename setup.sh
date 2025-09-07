#!/bin/bash

# AI Voice & Video Assistant Setup Script

set -e

echo "🎤 Setting up AI Voice & Video Assistant..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python is installed
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        print_success "Python $PYTHON_VERSION found"
    else
        print_error "Python 3.8+ is required but not installed"
        exit 1
    fi
}

# Check if Node.js is installed
check_node() {
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version)
        print_success "Node.js $NODE_VERSION found"
    else
        print_error "Node.js 18+ is required but not installed"
        exit 1
    fi
}

# Check if Docker is installed
check_docker() {
    if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
        print_success "Docker and Docker Compose found"
        return 0
    else
        print_warning "Docker not found. You can still run the application locally"
        return 1
    fi
}

# Setup backend
setup_backend() {
    print_status "Setting up backend..."
    
    cd backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -e .
    
    # Install optional dependencies
    print_status "Installing optional dependencies..."
    pip install -e ".[stt,tts,openai]"
    
    cd ..
    print_success "Backend setup complete"
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend
    
    # Install dependencies
    print_status "Installing Node.js dependencies..."
    npm install
    
    cd ..
    print_success "Frontend setup complete"
}

# Setup environment files
setup_env() {
    print_status "Setting up environment files..."
    
    # Create data directories
    mkdir -p data uploads models
    
    # Copy environment files if they don't exist
    if [ ! -f "envs/.env.dev" ]; then
        cp envs/env.dev envs/.env.dev
        print_warning "Please edit envs/.env.dev with your API keys"
    fi
    
    if [ ! -f "frontend/.env.local" ]; then
        cp frontend/.env.example frontend/.env.local
        print_success "Frontend environment file created"
    fi
    
    print_success "Environment setup complete"
}

# Main setup function
main() {
    echo "🚀 Starting setup process..."
    
    # Check prerequisites
    print_status "Checking prerequisites..."
    check_python
    check_node
    DOCKER_AVAILABLE=$(check_docker && echo "true" || echo "false")
    
    # Setup components
    setup_backend
    setup_frontend
    setup_env
    
    echo ""
    print_success "🎉 Setup complete!"
    echo ""
    echo "📋 Next steps:"
    echo "1. Edit envs/.env.dev with your API keys"
    echo "2. Start the backend: cd backend && source venv/bin/activate && python -m uvicorn app.main:app --reload"
    echo "3. Start the frontend: cd frontend && npm run dev"
    echo "4. Open http://localhost:3000 in your browser"
    echo ""
    
    if [ "$DOCKER_AVAILABLE" = "true" ]; then
        echo "🐳 Docker option:"
        echo "   docker-compose up -d"
        echo ""
    fi
    
    echo "📚 For more information, see README.md"
}

# Run main function
main "$@"
