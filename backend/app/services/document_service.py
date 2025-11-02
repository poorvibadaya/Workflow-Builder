import os
import fitz  # PyMuPDF
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.workflow import Document, DocumentChunk
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStoreService()
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file using PyMuPDF."""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into chunks with overlap."""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
            
        return chunks
    
    async def upload_document(
        self,
        file_path: str,
        filename: str,
        chunk_size: int = 1000,
        overlap: int = 200,
        embedding_model: str = "openai"
    ) -> Document:
        """Upload and process a document."""
        # Extract text
        text = self.extract_text_from_pdf(file_path)
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Create document record
        document = Document(
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            content=text,
            meta_data={"chunk_size": chunk_size, "overlap": overlap}
        )
        self.db.add(document)
        self.db.flush()
        
        # Chunk text
        chunks = self.chunk_text(text, chunk_size, overlap)
        
        # Create chunks and generate embeddings
        chunk_records = []
        for idx, chunk_text in enumerate(chunks):
            chunk_record = DocumentChunk(
                document_id=document.id,
                chunk_text=chunk_text,
                chunk_index=idx,
                meta_data={"chunk_size": len(chunk_text)}
            )
            chunk_records.append(chunk_record)
            self.db.add(chunk_record)
        
        self.db.flush()
        
        # Generate embeddings and store in vector DB
        for chunk_record in chunk_records:
            embedding = await self.embedding_service.generate_embedding(
                chunk_record.chunk_text,
                model=embedding_model
            )
            
            # Store in ChromaDB
            self.vector_store.add_document(
                document_id=document.id,
                chunk_id=chunk_record.id,
                text=chunk_record.chunk_text,
                embedding=embedding,
                metadata={
                    "document_id": document.id,
                    "chunk_id": chunk_record.id,
                    "filename": filename
                }
            )
        
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def search_documents(
        self,
        query: str,
        top_k: int = 5,
        embedding_model: str = "openai"
    ) -> List[Dict]:
        """Search for relevant document chunks based on query."""
        # Generate query embedding
        query_embedding = self.embedding_service.generate_embedding_sync(
            query,
            model=embedding_model
        )
        
        # Search in vector store
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )
        
        return results
    
    def get_document(self, document_id: int) -> Optional[Document]:
        """Get document by ID."""
        return self.db.query(Document).filter(Document.id == document_id).first()
    
    def list_documents(self) -> List[Document]:
        """List all documents."""
        return self.db.query(Document).all()
    
    def delete_document(self, document_id: int) -> bool:
        """Delete a document and its chunks."""
        document = self.get_document(document_id)
        if document:
            # Remove from vector store
            self.vector_store.delete_document(document_id)
            
            # Delete from database
            self.db.delete(document)
            self.db.commit()
            return True
        return False

