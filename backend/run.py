#!/usr/bin/env python3
"""
Run script for KLU RAG Chatbot Backend - FIXED VERSION
"""
import os
import sys

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import the app
from app import create_app

if __name__ == '__main__':
    # Create and run the application
    app = create_app('development')

    print("=" * 60)
    print("🚀 KLU RAG Chatbot Backend Server - FIXED VERSION")
    print("=" * 60)
    print(f"📍 URL: http://localhost:{app.config['API_PORT']}")
    print(f"🔧 Environment: {'Development' if app.config['DEBUG'] else 'Production'}")
    print("=" * 60)
    print("Available Endpoints:")
    print("  • GET  /              - API Information")
    print("  • POST /api/ask        - Chat with the bot")
    print("  • POST /api/upload     - Upload documents")
    print("  • GET  /api/documents  - List documents")
    print("  • GET  /api/health     - Health check")
    print("=" * 60)
    print("⏹️  Press Ctrl+C to stop the server")
    print("")

    try:
        app.run(
            host=app.config['API_HOST'],
            port=app.config['API_PORT'],
            debug=app.config['DEBUG']
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")