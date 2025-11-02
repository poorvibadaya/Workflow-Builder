# Code Documentation

## Overview

This document provides an overview of the code architecture, including key components, their roles, and interactions to clarify the structure and flow.

## Project Structure

```
PdfExtractor/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── api/               # API layer
│   │   │   ├── endpoints/     # Route handlers
│   │   │   └── schemas.py     # Pydantic models
│   │   ├── core/              # Core configuration
│   │   │   ├── config.py      # Settings management
│   │   │   └── database.py    # Database connection
│   │   ├── models/             # SQLAlchemy models
│   │   │   └── workflow.py    # Database models
│   │   ├── services/          # Business logic
│   │   │   ├── workflow_service.py
│   │   │   ├── document_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── vector_store_service.py
│   │   │   ├── llm_service.py
│   │   │   └── web_search_service.py
│   │   └── main.py            # FastAPI application
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # React Frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── workflow/      # Workflow builder components
│   │   │   ├── config/        # Configuration panel
│   │   │   └── chat/          # Chat interface
│   │   ├── pages/             # Page components
│   │   ├── services/          # API client
│   │   └── types/             # TypeScript types
│   ├── package.json
│   └── Dockerfile
│
└── docker/                     # Deployment configs
    └── k8s/                    # Kubernetes manifests
```

## Backend Architecture

### Core Components

#### 1. Configuration (`app/core/config.py`)
- Manages environment variables using Pydantic Settings
- Provides centralized configuration access
- Handles API keys and database connection strings

**Key Classes:**
- `Settings`: Configuration class with all environment variables

#### 2. Database (`app/core/database.py`)
- SQLAlchemy setup and session management
- Database engine and session factory
- Dependency injection for database sessions

**Key Functions:**
- `get_db()`: Database session dependency

### Data Models (`app/models/workflow.py`)

#### Workflow Model
- Stores workflow definitions with nodes and edges
- Links to chat sessions
- Metadata: name, description, timestamps

#### Document Model
- Stores uploaded document metadata
- Contains extracted text content
- Links to document chunks

#### DocumentChunk Model
- Represents text chunks for embedding
- Stores chunk index and metadata
- Links to parent document

#### ChatSession Model
- Represents a chat conversation
- Links to workflow
- Stores session metadata

#### ChatMessage Model
- Stores individual chat messages
- Role-based (user/assistant)
- Includes content and metadata

### Service Layer

#### 1. Workflow Service (`workflow_service.py`)

**Purpose**: Manages workflow CRUD operations and execution

**Key Methods:**
- `create_workflow()`: Create new workflow
- `get_workflow()`: Retrieve workflow by ID
- `update_workflow()`: Update workflow definition
- `delete_workflow()`: Delete workflow
- `validate_workflow()`: Validate workflow structure
- `execute_workflow()`: Execute workflow with query
  - Builds execution graph
  - Processes components in topological order
  - Handles component data flow
  - Integrates with other services

**Workflow Execution Flow:**
1. Parse workflow nodes and edges
2. Build execution graph
3. Process components in order:
   - User Query → passes query forward
   - Knowledge Base → retrieves relevant chunks
   - LLM Engine → generates response
   - Output → final result
4. Save messages to database

#### 2. Document Service (`document_service.py`)

**Purpose**: Handles document processing and vector search

**Key Methods:**
- `extract_text_from_pdf()`: Extract text using PyMuPDF
- `chunk_text()`: Split text into chunks with overlap
- `upload_document()`: Full document processing pipeline
  1. Extract text from PDF
  2. Create document record
  3. Chunk text
  4. Generate embeddings
  5. Store in vector DB
- `search_documents()`: Vector similarity search
- `get_document()`: Retrieve document by ID
- `list_documents()`: List all documents
- `delete_document()`: Delete document and chunks

#### 3. Embedding Service (`embedding_service.py`)

**Purpose**: Generate embeddings using OpenAI or Gemini

**Key Methods:**
- `generate_embedding()`: Async embedding generation
- `generate_embedding_sync()`: Synchronous embedding
- `_generate_openai_embedding()`: OpenAI implementation
- `_generate_gemini_embedding()`: Gemini implementation

**Supported Models:**
- OpenAI: text-embedding-ada-002
- Gemini: embedding-001

#### 4. Vector Store Service (`vector_store_service.py`)

**Purpose**: ChromaDB integration for vector storage

**Key Methods:**
- `add_document()`: Store document chunks with embeddings
- `search()`: Vector similarity search
- `delete_document()`: Remove document from vector store
- `get_collection_stats()`: Collection statistics

**Features:**
- Persistent storage
- Cosine similarity search
- Metadata filtering

#### 5. LLM Service (`llm_service.py`)

**Purpose**: Generate responses using LLMs

**Key Methods:**
- `generate_response()`: Main generation method
- `_generate_openai_response()`: OpenAI implementation
- `_generate_gemini_response()`: Gemini implementation

**Parameters:**
- Query text
- Optional context from knowledge base
- Optional custom prompt
- Model selection (OpenAI/Gemini)
- Temperature, max_tokens

**Supported Models:**
- OpenAI: gpt-3.5-turbo, gpt-4, gpt-4-turbo
- Gemini: gemini-pro

#### 6. Web Search Service (`web_search_service.py`)

**Purpose**: Web search integration for LLM context

**Key Methods:**
- `search()`: Execute web search
- `_search_serpapi()`: SerpAPI implementation
- `_search_brave()`: Brave Search implementation
- `format_search_results_as_context()`: Format for LLM

**Supported Providers:**
- SerpAPI
- Brave Search API

### API Layer (`app/api/`)

#### Endpoints

**Workflows (`endpoints/workflows.py`):**
- `POST /workflows/` - Create workflow
- `GET /workflows/` - List workflows
- `GET /workflows/{id}` - Get workflow
- `PUT /workflows/{id}` - Update workflow
- `DELETE /workflows/{id}` - Delete workflow
- `POST /workflows/{id}/validate` - Validate workflow
- `POST /workflows/{id}/execute` - Execute workflow

**Documents (`endpoints/documents.py`):**
- `POST /documents/upload` - Upload document
- `GET /documents/` - List documents
- `GET /documents/{id}` - Get document
- `DELETE /documents/{id}` - Delete document
- `POST /documents/search` - Search documents

**Chat (`endpoints/chat.py`):**
- `POST /chat/sessions` - Create session
- `GET /chat/sessions/{id}/messages` - Get messages
- `GET /chat/sessions/{id}` - Get session

#### Schemas (`schemas.py`)

Pydantic models for request/response validation:
- WorkflowCreate, WorkflowUpdate, WorkflowResponse
- ExecuteWorkflowRequest, ExecuteWorkflowResponse
- DocumentResponse
- ChatSessionResponse, ChatMessageResponse

### Main Application (`app/main.py`)

**Setup:**
- FastAPI application initialization
- CORS middleware configuration
- Router inclusion
- Database table creation

**Endpoints:**
- `GET /` - Root endpoint
- `GET /health` - Health check

## Frontend Architecture

### Component Structure

#### 1. Workflow Builder (`components/workflow/WorkflowBuilder.tsx`)

**Purpose**: Main workflow visualization and editing canvas

**Features:**
- React Flow integration
- Drag-and-drop nodes
- Connection management
- Component configuration
- Workflow validation

**Key State:**
- React Flow nodes and edges
- Selected node
- Component library visibility
- Configuration panel visibility

**Custom Node Components:**
- UserQueryNode
- KnowledgeBaseNode
- LLMEngineNode
- OutputNode

#### 2. Component Library (`components/workflow/ComponentLibrary.tsx`)

**Purpose**: Sidebar panel with available components

**Features:**
- Component list with descriptions
- Drag-and-drop support
- Click to add functionality

**Components:**
- User Query
- Knowledge Base
- LLM Engine
- Output

#### 3. Configuration Panel (`components/config/ConfigurationPanel.tsx`)

**Purpose**: Dynamic configuration UI for selected component

**Features:**
- Component-specific fields
- Real-time configuration updates
- Form validation
- Configuration persistence

**Configuration Options:**
- **Knowledge Base**: Top K, Embedding Model
- **LLM Engine**: Provider, Model, Temperature, Max Tokens, Prompt, Web Search

#### 4. Chat Interface (`components/chat/ChatInterface.tsx`)

**Purpose**: Modal chat interface for workflow execution

**Features:**
- Message display
- User input
- Loading states
- Session management
- Scroll handling

**State Management:**
- Messages array
- Input value
- Loading state
- Session ID

### Pages

#### 1. Home Page (`pages/HomePage.tsx`)

**Purpose**: Workflow list and management

**Features:**
- List all workflows
- Create new workflow
- Edit workflow
- Delete workflow
- Navigate to workflow builder

#### 2. Workflow Page (`pages/WorkflowPage.tsx`)

**Purpose**: Workflow builder and editor

**Features:**
- Load existing workflow
- Create new workflow
- Save workflow
- Execute workflow (chat)
- Integration with WorkflowBuilder component

### Services

#### API Client (`services/api.ts`)

**Purpose**: Axios-based API client

**Modules:**
- `workflowAPI`: Workflow CRUD and execution
- `documentAPI`: Document management
- `chatAPI`: Chat session management

**Features:**
- Base URL configuration
- Request/response interceptors
- Error handling
- TypeScript types

### Types

#### Workflow Types (`types/workflow.ts`)

**Interfaces:**
- `NodeData`: Node configuration data
- `WorkflowNode`: React Flow node structure
- `WorkflowEdge`: React Flow edge structure
- `Workflow`: Complete workflow definition
- `ComponentConfig`: Component configuration

## Data Flow

### Workflow Creation Flow

```
User Action → Frontend Component
  → API Request → Backend Endpoint
    → Service Layer → Database
      → Response → Frontend
        → State Update → UI Update
```

### Workflow Execution Flow

```
User Query → Chat Interface
  → API Request → Execute Workflow Endpoint
    → Workflow Service
      → Parse Workflow Graph
        → Execute Components in Order:
          1. User Query → passes query
          2. Knowledge Base → Document Service
            → Embedding Service
            → Vector Store Service
          3. Web Search (optional) → Web Search Service
          4. LLM Engine → LLM Service
            → Generate Response
          5. Output → Save Message
        → Return Response
          → Chat Interface
            → Display Response
```

### Document Upload Flow

```
PDF Upload → Document Upload Endpoint
  → Document Service
    → Extract Text (PyMuPDF)
    → Chunk Text
    → For Each Chunk:
      → Embedding Service
        → Generate Embedding
      → Vector Store Service
        → Store in ChromaDB
    → Database
      → Save Document Metadata
    → Return Document
      → Frontend
        → Success Message
```

## Key Design Patterns

### 1. Service Layer Pattern
- Business logic separated from API layer
- Reusable service methods
- Clear separation of concerns

### 2. Dependency Injection
- FastAPI dependency system
- Database sessions injected
- Configuration injected

### 3. Repository Pattern (Implicit)
- Database operations abstracted
- Service methods act as repositories

### 4. Component Pattern (Frontend)
- Modular React components
- Props-based communication
- State management in components

### 5. API Client Pattern
- Centralized API calls
- Type-safe interfaces
- Error handling abstraction

## Error Handling

### Backend
- Exception handling in services
- HTTP status codes
- Error messages in responses
- Database transaction rollback

### Frontend
- Try-catch blocks
- User-friendly error messages
- Loading states
- Error boundaries (can be added)

## Testing Strategy

### Unit Tests (Recommended)
- Service layer logic
- Utility functions
- Component rendering

### Integration Tests (Recommended)
- API endpoints
- Database operations
- Service interactions

### E2E Tests (Recommended)
- Workflow creation
- Workflow execution
- Document upload

## Performance Considerations

1. **Async Operations**: I/O operations use async/await
2. **Database**: Connection pooling
3. **Vector Search**: Indexed in ChromaDB
4. **Frontend**: Code splitting with Vite
5. **Caching**: Not implemented (can be added)

## Security Considerations

1. **API Keys**: Environment variables only
2. **File Upload**: Type and size validation
3. **CORS**: Configured for frontend origin
4. **SQL Injection**: Protected by SQLAlchemy ORM
5. **XSS**: React escapes by default

## Future Enhancements

1. **Authentication**: User management and JWT
2. **Authorization**: Role-based access control
3. **Caching**: Redis for frequently accessed data
4. **Queue**: Background job processing
5. **Monitoring**: Prometheus and Grafana
6. **Logging**: Structured logging with ELK
7. **Testing**: Comprehensive test suite
8. **Documentation**: API documentation improvements

