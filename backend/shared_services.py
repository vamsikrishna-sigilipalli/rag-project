"""
Shared service instances to ensure all APIs use the same RAG and Knowledge services
This prevents the issue where uploads and queries use different service instances
"""
from services.knowledge_service import KnowledgeService
from services.rag_service import RAGService
from processors.document_processor import DocumentProcessor
from processors.text_processor import TextProcessor

# Create single shared instances
knowledge_service = KnowledgeService()
rag_service = RAGService()
document_processor = DocumentProcessor()
text_processor = TextProcessor()
