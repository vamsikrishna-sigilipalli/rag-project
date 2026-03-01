import faiss
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from models.document import DocumentChunk

logger = logging.getLogger(__name__)


class RAGService:
    """Retrieval-Augmented Generation Service"""

    def __init__(self):
        self.index = None
        self.dimension = 384  # all-MiniLM-L6-v2 dimension
        self.document_chunks = []

    def initialize_index(self):
        """Initialize FAISS index"""
        if self.index is None:
            self.index = faiss.IndexFlatIP(self.dimension)
        return self.index

    def add_documents(self, chunks: List[DocumentChunk], embeddings: np.ndarray):
        """Add document chunks to the index"""
        if self.index is None:
            self.initialize_index()

        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)

        # Add to index
        self.index.add(embeddings.astype('float32'))

        # Store document chunks
        self.document_chunks.extend(chunks)

        logger.info(f"Added {len(chunks)} chunks to index. Total chunks: {len(self.document_chunks)}")

    def search_similar(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if self.index is None or len(self.document_chunks) == 0:
            return []

        # Normalize query embedding
        query_embedding = query_embedding.astype('float32')
        faiss.normalize_L2(query_embedding.reshape(1, -1))

        # Search
        k = min(k, len(self.document_chunks))
        scores, indices = self.index.search(query_embedding.reshape(1, -1), k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.document_chunks):
                chunk = self.document_chunks[idx]
                results.append({
                    'chunk': chunk,
                    'score': float(score),
                    'content': chunk.content,
                    'source': chunk.metadata.get('filename', 'Unknown'),
                    'chunk_index': chunk.chunk_index
                })
        # Sort by score descending
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def get_context_for_query(self, query: str, text_processor, k: int = 3) -> str:
        """Get relevant context for a query"""
        # Generate query embedding
        query_embedding = text_processor.generate_embeddings([query])[0]

        # Search for similar chunks
        similar_chunks = self.search_similar(query_embedding, k=k)

        if not similar_chunks:
            logger.warning("No similar chunks found for query")
            return ""

        # Combine top chunks - no threshold, retrieve all
        context_parts = []
        for result in similar_chunks[:k]:
            logger.info(f"Chunk score: {result['score']:.4f} from {result['source']}")
            # No threshold - include all chunks
            context_parts.append(
                f"From {result['source']} (Chunk {result['chunk_index'] + 1}):\n{result['content']}")

        if not context_parts:
            logger.warning(f"No chunks found")
        
        return "\n\n".join(context_parts)

    def get_document_count(self) -> int:
        """Get total number of document chunks"""
        return len(self.document_chunks)

    def reset_index(self):
        """Reset the FAISS index"""
        self.index = None
        self.document_chunks = []
        self.initialize_index()
        logger.info("FAISS index reset")