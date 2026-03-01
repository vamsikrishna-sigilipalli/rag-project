from dataclasses import dataclass
from typing import List, Dict, Any
import uuid
from datetime import datetime


@dataclass
class DocumentChunk:
    id: str
    document_id: str
    content: str
    embedding: List[float]
    metadata: Dict[str, Any]
    chunk_index: int

    def to_dict(self):
        return {
            'id': self.id,
            'document_id': self.document_id,
            'content': self.content,
            'metadata': self.metadata,
            'chunk_index': self.chunk_index
        }


@dataclass
class Document:
    id: str
    filename: str
    file_path: str
    file_size: int
    file_type: str
    upload_date: datetime
    processed: bool = False
    chunks: List[DocumentChunk] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.chunks is None:
            self.chunks = []
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'upload_date': self.upload_date.isoformat(),
            'processed': self.processed,
            'chunk_count': len(self.chunks),
            'metadata': self.metadata
        }

    @classmethod
    def create_new(cls, filename: str, file_path: str, file_size: int, file_type: str):
        return cls(
            id=str(uuid.uuid4()),
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            file_type=file_type,
            upload_date=datetime.now()
        )