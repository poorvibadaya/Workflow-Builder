from pydantic import BaseModel, Field, computed_field
from typing import List, Dict, Optional, Any
from datetime import datetime


class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]


class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    nodes: Optional[List[Dict[str, Any]]] = None
    edges: Optional[List[Dict[str, Any]]] = None


class WorkflowResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class WorkflowValidationResponse(BaseModel):
    valid: bool
    errors: List[str]
    warnings: List[str]


class ExecuteWorkflowRequest(BaseModel):
    query: str
    session_id: Optional[int] = None


class ExecuteWorkflowResponse(BaseModel):
    response: str
    session_id: int
    context_used: bool


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    file_size: int
    content: Optional[str]
    meta_data: Optional[Dict[str, Any]] = Field(None, alias="metadata")
    
    class Config:
        from_attributes = True
        populate_by_name = True
    
    @computed_field
    @property
    def metadata(self) -> Optional[Dict[str, Any]]:
        """Alias for meta_data for API compatibility"""
        return self.meta_data if hasattr(self, 'meta_data') else None


class ChatSessionResponse(BaseModel):
    id: int
    workflow_id: int
    session_name: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    meta_data: Optional[Dict[str, Any]] = Field(None, alias="metadata")
    
    class Config:
        from_attributes = True
        populate_by_name = True
    
    @computed_field
    @property
    def metadata(self) -> Optional[Dict[str, Any]]:
        """Alias for meta_data for API compatibility"""
        return self.meta_data if hasattr(self, 'meta_data') else None


class SearchDocumentsRequest(BaseModel):
    query: str
    top_k: int = 5
    embedding_model: str = "openai"

