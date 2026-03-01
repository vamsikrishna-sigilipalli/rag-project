from flask import Blueprint, request, jsonify
import os
import uuid
import numpy as np
from werkzeug.utils import secure_filename
from storage.file_storage import FileStorage
from models.document import Document, DocumentChunk
from utils.response_utils import ResponseUtils
from utils.validation_utils import ValidationUtils
from config import Config
import logging

# Import shared service instances
from shared_services import knowledge_service, rag_service, document_processor, text_processor

document_bp = Blueprint('document', __name__)
logger = logging.getLogger(__name__)

# Initialize file storage
file_storage = FileStorage(
    Config.UPLOAD_FOLDER,
    Config.PROCESSED_FOLDER,
    Config.TEMP_FOLDER
)


@document_bp.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload - auto-replace old files"""
    try:
        if 'file' not in request.files:
            return jsonify(ResponseUtils.error_response("No file provided")), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify(ResponseUtils.error_response("No file selected")), 400

        # Validate file
        if not ValidationUtils.allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            return jsonify(ResponseUtils.error_response(
                f"File type not allowed. Allowed types: {', '.join(Config.ALLOWED_EXTENSIONS)}"
            )), 400

        if not ValidationUtils.validate_file_size(file, Config.MAX_CONTENT_LENGTH):
            return jsonify(ResponseUtils.error_response("File size too large")), 400

        # AUTO-DELETE: Remove all existing documents before uploading new one
        logger.info("Auto-deleting all existing documents before new upload")
        for document in knowledge_service.get_all_documents():
            if os.path.exists(document.file_path):
                try:
                    os.remove(document.file_path)
                    logger.info(f"Deleted old file: {document.filename}")
                except Exception as e:
                    logger.warning(f"Could not delete {document.file_path}: {e}")
        
        # Reset services to clear old data
        rag_service.reset_index()
        knowledge_service.documents.clear()
        logger.info("Cleared all old documents and reset RAG index")

        # Save file
        file_path = file_storage.save_uploaded_file(file)
        if not file_path:
            return jsonify(ResponseUtils.error_response("Failed to save file")), 500

        # Create document record
        document = Document.create_new(
            filename=file.filename,
            file_path=file_path,
            file_size=os.path.getsize(file_path),
            file_type=file.filename.split('.')[-1].lower()
        )

        # Process document
        extracted_text = document_processor.process_document(file_path, file.filename)

        # Split text into chunks
        text_chunks = text_processor.split_text_into_chunks(extracted_text)

        # Generate embeddings for chunks
        if text_chunks:
            embeddings = text_processor.generate_embeddings(text_chunks)

            # Create document chunks
            document_chunks = []
            for i, (chunk_text, embedding) in enumerate(zip(text_chunks, embeddings)):
                chunk = DocumentChunk(
                    id=str(uuid.uuid4()),
                    document_id=document.id,
                    content=chunk_text,
                    embedding=embedding.tolist(),
                    metadata={
                        'filename': file.filename,
                        'chunk_index': i,
                        'total_chunks': len(text_chunks)
                    },
                    chunk_index=i
                )
                document_chunks.append(chunk)

            # Add to RAG service
            rag_service.add_documents(document_chunks, embeddings)

            # Update document
            document.chunks = document_chunks
            document.processed = True
            document.metadata = {
                'chunk_count': len(text_chunks),
                'text_length': len(extracted_text),
                'processing_success': True
            }

        # Add to knowledge base
        knowledge_service.add_document(document)

        return jsonify(ResponseUtils.success_response({
            "document": document.to_dict(),
            "chunks_processed": len(text_chunks),
            "text_length": len(extracted_text)
        }, "File uploaded and processed successfully"))

    except Exception as e:
        logger.error(f"Error in upload_file: {str(e)}")
        return jsonify(ResponseUtils.error_response("File upload failed", 500)), 500


@document_bp.route('/documents', methods=['GET'])
def list_documents():
    """List all processed documents"""
    try:
        documents = knowledge_service.get_all_documents()
        documents_data = [doc.to_dict() for doc in documents]

        return jsonify(ResponseUtils.success_response({
            "documents": documents_data,
            "total_count": len(documents_data)
        }, "Documents retrieved successfully"))

    except Exception as e:
        logger.error(f"Error in list_documents: {str(e)}")
        return jsonify(ResponseUtils.error_response("Failed to retrieve documents", 500)), 500


@document_bp.route('/documents/<document_id>', methods=['GET'])
def get_document(document_id):
    """Get specific document details"""
    try:
        document = knowledge_service.get_document(document_id)
        if not document:
            return jsonify(ResponseUtils.error_response("Document not found")), 404

        return jsonify(ResponseUtils.success_response({
            "document": document.to_dict()
        }, "Document retrieved successfully"))

    except Exception as e:
        logger.error(f"Error in get_document: {str(e)}")
        return jsonify(ResponseUtils.error_response("Failed to retrieve document", 500)), 500


@document_bp.route('/documents/<document_id>', methods=['DELETE'])
def delete_document(document_id):
    """Delete a document"""
    try:
        document = knowledge_service.get_document(document_id)
        if not document:
            return jsonify(ResponseUtils.error_response("Document not found")), 404

        # Delete file from storage
        if os.path.exists(document.file_path):
            os.remove(document.file_path)

        # Remove from knowledge base
        knowledge_service.delete_document(document_id)

        # Reset RAG index (simplified approach - in production, you'd remove specific chunks)
        rag_service.reset_index()
        # Re-add all remaining documents
        for doc in knowledge_service.get_all_documents():
            if doc.chunks:
                embeddings = np.array([chunk.embedding for chunk in doc.chunks])
                rag_service.add_documents(doc.chunks, embeddings)

        return jsonify(ResponseUtils.success_response(
            message="Document deleted successfully"
        ))

    except Exception as e:
        logger.error(f"Error in delete_document: {str(e)}")
        return jsonify(ResponseUtils.error_response("Failed to delete document", 500)), 500


@document_bp.route('/reset', methods=['POST'])
def reset_knowledge_base():
    """Reset entire knowledge base"""
    try:
        # Clear knowledge service
        for document in knowledge_service.get_all_documents():
            if os.path.exists(document.file_path):
                os.remove(document.file_path)

        # Reset services
        knowledge_service.__init__()
        rag_service.reset_index()

        return jsonify(ResponseUtils.success_response(
            message="Knowledge base reset successfully"
        ))

    except Exception as e:
        logger.error(f"Error in reset_knowledge_base: {str(e)}")
        return jsonify(ResponseUtils.error_response("Failed to reset knowledge base", 500)), 500