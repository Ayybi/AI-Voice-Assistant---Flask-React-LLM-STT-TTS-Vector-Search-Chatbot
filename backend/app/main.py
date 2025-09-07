"""
Main Flask application entry point
"""
from flask import Flask
from flask_cors import CORS
from app.api.routes import api_bp
from app.core.config import get_config
from app.core.container import Container

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    config = get_config()
    app.config.update(config)
    
    # Enable CORS for frontend
    CORS(app, origins=["http://localhost:3000", "http://localhost:5173"])
    
    # Initialize dependency injection container
    container = Container()
    container.wire(modules=["app.api.routes"])
    
    # Register blueprints
    app.register_blueprint(api_bp, url_prefix="/api/v1")
    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)
