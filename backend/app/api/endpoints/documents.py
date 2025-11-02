from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from pathlib import Path
from app.core.database import get_db
from app.api.schemas import DocumentResponse, SearchDocumentsRequest
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    chunk_size: int = 1000,
    overlap: int = 200,
    embedding_model: str = "openai",
    db: Session = Depends(get_db)
):
    """Upload and process a document."""
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Save file
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Process document
    service = DocumentService(db)
    try:
        document = await service.upload_document(
            file_path=str(file_path),
            filename=file.filename,
            chunk_size=chunk_size,
            overlap=overlap,
            embedding_model=embedding_model
        )
        return document
    except Exception as e:
        # Clean up file on error
        if file_path.exists():
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(db: Session = Depends(get_db)):
    """List all documents."""
    service = DocumentService(db)
    return service.list_documents()


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a document by ID."""
    service = DocumentService(db)
    document = service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.delete("/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document."""
    service = DocumentService(db)
    document = service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete file
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    success = service.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=500, detail="Error deleting document")
    
    return {"message": "Document deleted successfully"}


@router.post("/search")
async def search_documents(
    request: SearchDocumentsRequest,
    db: Session = Depends(get_db)
):
    """Search documents using vector similarity."""
    service = DocumentService(db)
    try:
        results = service.search_documents(
            query=request.query,
            top_k=request.top_k,
            embedding_model=request.embedding_model
        )
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching documents: {str(e)}")

