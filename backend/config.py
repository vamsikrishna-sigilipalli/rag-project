import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'klu-rag-chatbot-secret-key-2024'
    DEBUG = True

    # File upload settings
    UPLOAD_FOLDER = '../data/uploaded_files'
    PROCESSED_FOLDER = '../data/processed'
    TEMP_FOLDER = '../data/temp'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    # Allowed file extensions
    ALLOWED_EXTENSIONS = {
        'pdf', 'txt', 'docx', 'xlsx', 'pptx',
        'jpg', 'jpeg', 'png', 'csv', 'json'
    }

    # AI Model settings
    EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50

    # API settings
    API_HOST = '0.0.0.0'
    API_PORT = 5000

    # FAISS settings
    FAISS_INDEX_PATH = '../data/processed/faiss_index'
    DOCUMENT_STORE_PATH = '../data/processed/document_store.pkl'


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    DEBUG = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}