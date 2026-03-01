import os
import sys
from flask import Flask
from flask_cors import CORS
import logging

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import config and blueprints
from config import config

def create_app(config_name='default'):
    """Create and configure Flask application - FIXED VERSION"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Enable CORS
    CORS(app, origins=["*"])  # Allow all origins for testing

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Import blueprints here to avoid circular imports
    from api.chat_api import chat_bp
    from api.document_api import document_bp
    from api.voice_api import voice_bp

    # Register blueprints
    app.register_blueprint(chat_bp, url_prefix='/api')
    app.register_blueprint(document_bp, url_prefix='/api')
    app.register_blueprint(voice_bp, url_prefix='/api')

    # Root endpoint
    @app.route('/')
    def home():
        return {
            "message": "KLU RAG Chatbot API - FIXED VERSION",
            "version": "1.0.0",
            "endpoints": {
                "chat": "/api/ask",
                "upload": "/api/upload",
                "documents": "/api/documents",
                "health": "/api/health",
                "voice": {
                    "save_recording": "/api/save-voice-recording",
                    "save_transcript": "/api/save-transcript",
                    "summarize_answer": "/api/summarize-answer",
                    "get_voice_files": "/api/get-voice-files",
                    "download_pdf": "/api/download-pdf/<filename>"
                }
            }
        }

    return app


if __name__ == '__main__':
    app = create_app()
    print("🚀 Starting KLU RAG Backend Server - FIXED VERSION...")
    print("📍 http://localhost:5000")

    app.run(
        host=app.config['API_HOST'],
        port=app.config['API_PORT'],
        debug=app.config['DEBUG']
    )