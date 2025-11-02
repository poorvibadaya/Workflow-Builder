# Architecture Documentation

## High-Level Architecture

The Workflow Builder application follows a three-tier architecture:

1. **Frontend Layer**: React-based UI with React Flow for workflow visualization
2. **Backend Layer**: FastAPI REST API handling business logic
3. **Data Layer**: PostgreSQL for structured data and ChromaDB for vector embeddings

## System Components

### Frontend Components

#### 1. Workflow Builder (`WorkflowBuilder.tsx`)
- Main canvas for workflow creation
- Integrates React Flow for drag-and-drop functionality
- Manages node and edge state
- Handles component configuration

#### 2. Component Library (`ComponentLibrary.tsx`)
- Sidebar panel displaying available components
- Enables drag-and-drop component addition
- Provides component descriptions

#### 3. Configuration Panel (`ConfigurationPanel.tsx`)
- Dynamic configuration UI based on selected component
- Updates component settings in real-time
- Validates configuration inputs

#### 4. Chat Interface (`ChatInterface.tsx`)
- Modal dialog for workflow execution
- Handles user queries and displays responses
- Manages chat session state

### Backend Services

#### 1. Workflow Service (`workflow_service.py`)
- **Responsibilities**:
  - Workflow CRUD operations
  - Workflow validation
  - Workflow execution orchestration
- **Key Methods**:
  - `create_workflow()`: Create new workflow
  - `validate_workflow()`: Validate workflow structure
  - `execute_workflow()`: Execute workflow with query
- **Execution Logic**:
  - Builds execution graph from nodes and edges
  - Processes components in topological order
  - Passes data between components
  - Handles optional knowledge base and web search

#### 2. Document Service (`document_service.py`)
- **Responsibilities**:
  - PDF text extraction
  - Text chunking with overlap
  - Embedding generation coordination
  - Vector store integration
- **Key Methods**:
  - `upload_document()`: Process and store document
  - `search_documents()`: Vector similarity search
  - `chunk_text()`: Split text into chunks

#### 3. Embedding Service (`embedding_service.py`)
- **Responsibilities**:
  - Generate embeddings using OpenAI or Gemini
  - Abstract embedding model differences
- **Key Methods**:
  - `generate_embedding()`: Async embedding generation
  - `generate_embedding_sync()`: Sync embedding generation

#### 4. Vector Store Service (`vector_store_service.py`)
- **Responsibilities**:
  - ChromaDB integration
  - Document storage and retrieval
  - Similarity search
- **Key Methods**:
  - `add_document()`: Store document chunks
  - `search()`: Vector similarity search
  - `delete_document()`: Remove document from store

#### 5. LLM Service (`llm_service.py`)
- **Responsibilities**:
  - LLM API integration (OpenAI, Gemini)
  - Response generation with context
  - Prompt management
- **Key Methods**:
  - `generate_response()`: Generate LLM response
  - Supports custom prompts and context injection

#### 6. Web Search Service (`web_search_service.py`)
- **Responsibilities**:
  - Web search integration (SerpAPI, Brave)
  - Result formatting for LLM context
- **Key Methods**:
  - `search()`: Execute web search
  - `format_search_results_as_context()`: Format for LLM

### Data Models

#### Workflow Model
- Stores workflow definitions (nodes, edges)
- Includes metadata (name, description, timestamps)
- Relationships: One-to-many with ChatSession

#### Document Model
- Stores uploaded document metadata
- Contains extracted text
- Relationships: One-to-many with DocumentChunk

#### DocumentChunk Model
- Represents text chunks for embedding
- Links to parent document
- Stores chunk index and metadata

#### ChatSession Model
- Represents a chat conversation
- Links to workflow
- Relationships: One-to-many with ChatMessage

#### ChatMessage Model
- Stores individual chat messages
- Role-based (user/assistant)
- Includes metadata and timestamps

## Workflow Execution Flow

```
1. User Query
   ↓
2. User Query Component (Entry Point)
   ↓
3. Optional: Knowledge Base Component
   - Generate query embedding
   - Vector similarity search
   - Retrieve relevant chunks
   - Format as context
   ↓
4. Optional: Web Search (if enabled in LLM Engine)
   - Execute search query
   - Format results as context
   ↓
5. LLM Engine Component
   - Combine query + knowledge context + web search context
   - Generate response using configured LLM
   ↓
6. Output Component
   - Display final response
```

## Data Flow

### Document Upload Flow
```
PDF File Upload
  → Document Service (extract text)
  → Text Chunking
  → Embedding Service (generate embeddings)
  → Vector Store Service (store in ChromaDB)
  → Database (store metadata)
```

### Query Execution Flow
```
User Query
  → Workflow Service (parse workflow)
  → Component Execution (in order)
    → Knowledge Base: Document Service → Vector Store
    → Web Search Service (if enabled)
    → LLM Service (generate response)
  → Chat Message Storage
  → Response to User
```

## API Architecture

### RESTful Endpoints Structure

#### Workflows API (`/workflows/`)
- Resource-based endpoints
- Supports CRUD operations
- Includes validation and execution endpoints

#### Documents API (`/documents/`)
- File upload support
- Search capabilities
- Metadata management

#### Chat API (`/chat/`)
- Session management
- Message retrieval
- Conversation persistence

## Security Considerations

1. **API Keys**: Stored as environment variables
2. **CORS**: Configured for frontend origin
3. **File Upload**: Validation for file types and size
4. **Database**: Parameterized queries (SQLAlchemy ORM)
5. **Authentication**: Not implemented (can be added)

## Scalability Considerations

### Horizontal Scaling
- Backend: Stateless, can scale horizontally
- Frontend: Stateless, served via CDN
- Database: PostgreSQL replication
- Vector Store: ChromaDB can be distributed

### Caching Strategy
- Workflow definitions: Can be cached
- Document embeddings: Stored in ChromaDB (persistent)
- LLM responses: Not cached (can be added)

### Performance Optimizations
- Async operations for I/O-heavy tasks
- Vector search indexing in ChromaDB
- Connection pooling for database
- Frontend code splitting

## Deployment Architecture

### Docker Compose Setup
```
┌─────────────┐
│  Frontend   │ (Nginx)
│  Port 3000  │
└──────┬──────┘
       │
       ↓
┌─────────────┐
│   Backend   │ (FastAPI)
│  Port 8000  │
└──────┬──────┘
       │
       ├──→ ┌─────────────┐
       │    │ PostgreSQL  │
       │    │  Port 5432  │
       │    └─────────────┘
       │
       └──→ ┌─────────────┐
            │  ChromaDB   │
            │  (Local FS) │
            └─────────────┘
```

### Kubernetes Deployment (Optional)
- Namespace isolation
- Service mesh for inter-service communication
- ConfigMaps and Secrets for configuration
- Persistent volumes for databases
- Horizontal Pod Autoscaling

## Error Handling

1. **Backend**: Exception handling in services, HTTP status codes
2. **Frontend**: Try-catch blocks, user-friendly error messages
3. **Database**: Transaction rollback on errors
4. **API Calls**: Retry logic for external services
5. **Validation**: Input validation at API level

## Testing Strategy

### Unit Tests
- Service layer logic
- Utility functions
- Data transformations

### Integration Tests
- API endpoints
- Database operations
- External service mocking

### E2E Tests
- Workflow creation and execution
- Document upload and search
- Chat interface interaction

## Monitoring and Logging

### Logging
- Structured logging (can use Python logging)
- Request/response logging
- Error tracking

### Metrics (Optional)
- API response times
- Workflow execution times
- Document processing metrics
- LLM API usage

### Health Checks
- `/health` endpoint
- Database connectivity check
- External API availability

## Future Architecture Enhancements

1. **Microservices**: Split into separate services
2. **Message Queue**: For async workflow execution
3. **Caching Layer**: Redis for frequently accessed data
4. **API Gateway**: Centralized API management
5. **Event Sourcing**: For workflow execution history
6. **GraphQL**: Alternative API interface
7. **WebSockets**: Real-time workflow updates
8. **Background Jobs**: Celery for long-running tasks

