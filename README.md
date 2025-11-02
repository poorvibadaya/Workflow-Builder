# Workflow Builder - No-Code/Low-Code Workflow Application

A full-stack web application that enables users to visually create and interact with intelligent workflows. Build workflows using drag-and-drop components that handle user input, extract knowledge from documents, interact with language models, and return answers through a chat interface.

## Features

- **Visual Workflow Builder**: Drag-and-drop interface for creating workflows using React Flow
- **Four Core Components**:
  - **User Query Component**: Accepts user queries
  - **Knowledge Base Component**: Upload PDFs, extract text, generate embeddings, and retrieve relevant context
  - **LLM Engine Component**: Generate responses using OpenAI GPT or Google Gemini with optional web search
  - **Output Component**: Display responses in a chat interface
- **Document Processing**: Upload PDF documents, extract text, generate embeddings, and store in ChromaDB vector store
- **Multiple LLM Support**: OpenAI GPT (3.5-turbo, GPT-4) and Google Gemini
- **Web Search Integration**: SerpAPI and Brave Search support
- **Chat Interface**: Interactive chat interface for querying workflows
- **Workflow Persistence**: Save and load workflows from PostgreSQL database

## Tech Stack

### Frontend
- React.js 18
- React Flow 11 (for workflow visualization)
- TypeScript
- TailwindCSS
- Vite

### Backend
- FastAPI
- PostgreSQL
- ChromaDB (Vector Store)
- PyMuPDF (PDF processing)
- OpenAI API
- Google Gemini API
- SerpAPI / Brave Search API

### Deployment
- Docker & Docker Compose
- Kubernetes (optional)

## Project Structure

```
PdfExtractor/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/
│   │   │   │   ├── workflows.py
│   │   │   │   ├── documents.py
│   │   │   │   └── chat.py
│   │   │   └── schemas.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── database.py
│   │   ├── models/
│   │   │   └── workflow.py
│   │   ├── services/
│   │   │   ├── workflow_service.py
│   │   │   ├── document_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── vector_store_service.py
│   │   │   ├── llm_service.py
│   │   │   └── web_search_service.py
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── workflow/
│   │   │   ├── config/
│   │   │   └── chat/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── Dockerfile
├── docker/
│   └── k8s/
├── docker-compose.yml
└── README.md
```

## Prerequisites

- Docker and Docker Compose (for containerized deployment)
- Python 3.11+ (for local development)
- Node.js 18+ and npm (for local development)
- PostgreSQL (or use Docker)
- API Keys:
  - OpenAI API Key (optional, for OpenAI embeddings and GPT)
  - Google API Key (optional, for Gemini)
  - SerpAPI Key (optional, for web search)
  - Brave API Key (optional, for web search)

## Quick Start with Docker

1. **Clone the repository**:
```bash
git clone <repository-url>
cd PdfExtractor
```

2. **Create environment file**:
```bash
# Copy the example env file
cp backend/.env.example backend/.env

# Edit backend/.env with your API keys
# At minimum, configure at least one embedding model and LLM
```

3. **Start services with Docker Compose**:
```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Backend API (port 8000)
- Frontend (port 3000)

4. **Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

5. **Initialize the database**:
The database tables will be created automatically on first run.

## Local Development

### Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
```bash
# Create .env file
cp .env.example .env
# Edit .env with your configuration
```

5. **Set up PostgreSQL database**:
```bash
# Create database
createdb workflow_db

# Or using Docker:
docker run -d --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=workflow_db \
  -p 5432:5432 \
  postgres:15-alpine
```

6. **Run database migrations**:
```bash
# Tables are created automatically, but you can use Alembic for migrations
# alembic upgrade head
```

7. **Run the backend**:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Create environment file** (optional):
```bash
# Create .env file if needed
VITE_API_URL=http://localhost:8000
```

4. **Run the frontend**:
```bash
npm run dev
```

The frontend will be available at http://localhost:3000

## Usage

### Creating a Workflow

1. **Access the application** at http://localhost:3000
2. Click "Create New Workflow"
3. Drag components from the Component Library to the canvas
4. Connect components by dragging from output handles to input handles
5. Click on a component to configure it in the Configuration Panel
6. Click "Save Workflow" to save your workflow

### Component Configuration

#### User Query Component
- No configuration needed
- Serves as the entry point for queries

#### Knowledge Base Component
- **Top K Results**: Number of relevant chunks to retrieve (default: 5)
- **Embedding Model**: Choose between OpenAI or Gemini embeddings

#### LLM Engine Component
- **LLM Provider**: OpenAI or Gemini
- **Model Name**: Select specific model (for OpenAI: gpt-3.5-turbo, gpt-4, etc.)
- **Temperature**: Control randomness (0.0 to 2.0)
- **Max Tokens**: Maximum response length
- **Custom Prompt**: Optional system prompt
- **Enable Web Search**: Toggle web search integration
- **Web Search Provider**: SerpAPI or Brave Search

#### Output Component
- No configuration needed
- Displays the final response

### Using a Workflow

1. **Build and save your workflow**
2. Click "Chat with Stack"
3. Enter your query in the chat interface
4. The system will process your query through the workflow and return a response
5. Continue the conversation - follow-up questions will use the same workflow

### Uploading Documents

1. Navigate to the Knowledge Base component configuration
2. Upload PDF documents (this feature can be extended through the API)
3. Documents are processed:
   - Text extraction
   - Chunking
   - Embedding generation
   - Vector store indexing

## API Endpoints

### Workflows
- `POST /workflows/` - Create workflow
- `GET /workflows/` - List all workflows
- `GET /workflows/{id}` - Get workflow by ID
- `PUT /workflows/{id}` - Update workflow
- `DELETE /workflows/{id}` - Delete workflow
- `POST /workflows/{id}/validate` - Validate workflow
- `POST /workflows/{id}/execute` - Execute workflow with query

### Documents
- `POST /documents/upload` - Upload and process document
- `GET /documents/` - List all documents
- `GET /documents/{id}` - Get document by ID
- `DELETE /documents/{id}` - Delete document
- `POST /documents/search` - Search documents

### Chat
- `POST /chat/sessions` - Create chat session
- `GET /chat/sessions/{id}/messages` - Get chat messages
- `GET /chat/sessions/{id}` - Get chat session

Full API documentation available at `/docs` when the backend is running.

## Kubernetes Deployment

See `docker/k8s/README.md` for Kubernetes deployment instructions.

## Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/workflow_db
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
SERPAPI_API_KEY=your_serpapi_key_here
BRAVE_API_KEY=your_brave_api_key_here
CHROMA_PERSIST_DIRECTORY=./chroma_db
HOST=0.0.0.0
PORT=8000
```

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env file
- Verify network connectivity

### API Key Errors
- Ensure API keys are set in .env file
- Check API key validity
- Verify API quotas

### Vector Store Issues
- Ensure chroma_db directory has write permissions
- Check disk space

### Frontend Not Connecting to Backend
- Verify backend is running on port 8000
- Check CORS settings
- Verify API_URL in frontend configuration

## Development Notes

- The application uses React Flow for workflow visualization
- ChromaDB is used as the vector store for document embeddings
- PostgreSQL stores workflow definitions and chat history
- The workflow execution engine processes components in topological order

## Future Enhancements

- User authentication and authorization
- Workflow templates
- Advanced workflow validation
- Real-time collaboration
- Workflow versioning
- Performance monitoring and analytics
- Additional document format support (Word, Excel, etc.)
- Custom component creation


## Support

For issues or questions, please refer to the API documentation at `/docs` or check the code comments for implementation details.

