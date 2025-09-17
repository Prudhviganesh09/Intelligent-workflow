# Architecture Overview

## System Architecture

The Intelligent Workflow Builder is a full-stack application that enables users to create and execute AI-powered workflows through a visual interface.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                           │
├─────────────────────────────────────────────────────────────────┤
│  React.js Frontend (Port 3000)                                 │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ Component   │ │ Workflow    │ │ Config      │ │ Chat        ││
│  │ Library     │ │ Builder     │ │ Panel       │ │ Interface   ││
│  │             │ │ (React Flow)│ │             │ │             ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ HTTP/REST API
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Backend Services                         │
├─────────────────────────────────────────────────────────────────┤
│  FastAPI Backend (Port 8000)                                   │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ Workflow    │ │ Document    │ │ LLM         │ │ Chat        ││
│  │ Service     │ │ Service     │ │ Service     │ │ Service     ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ SQL Queries
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Data Layer                               │
├─────────────────────────────────────────────────────────────────┤
│  PostgreSQL Database          │  ChromaDB Cloud Vector Store   │
│  ┌─────────────┐             │  ┌─────────────┐                │
│  │ Workflows   │             │  │ Document    │                │
│  │ Components  │             │  │ Embeddings  │                │
│  │ Connections │             │  │ Collections │                │
│  │ Documents   │             │  │ Metadata    │                │
│  │ Chat Logs   │             │  │ (Cloud API) │                │
│  └─────────────┘             │  └─────────────┘                │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ API Calls
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        External Services                        │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ OpenAI      │ │ Google      │ │ SerpAPI     │ │ PyMuPDF     ││
│  │ GPT Models  │ │ Gemini      │ │ Web Search  │ │ PDF        ││
│  │ Embeddings  │ │ Models      │ │             │ │ Processing ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### Frontend Components

#### 1. App.js
- Main application component
- Manages global state and routing
- Handles workflow selection and creation

#### 2. WorkflowBuilder.js
- React Flow canvas for workflow construction
- Custom node components for each workflow type
- Drag-and-drop functionality

#### 3. ComponentLibrary.js
- Sidebar with draggable components
- Component type definitions
- Visual component representations

#### 4. ConfigurationPanel.js
- Dynamic configuration forms
- Component-specific settings
- Real-time validation

#### 5. ChatInterface.js
- Modal chat interface
- Message history display
- Real-time workflow execution

### Backend Services

#### 1. WorkflowService
- CRUD operations for workflows
- Component management
- Connection handling
- Workflow validation

#### 2. DocumentService
- File upload and processing
- PDF text extraction
- Embedding generation
- Vector search operations

#### 3. LLMService
- OpenAI GPT integration
- Google Gemini integration
- Web search via SerpAPI
- Response generation

#### 4. ChatService
- Workflow execution engine
- Message processing
- Component orchestration
- Execution logging

## Data Flow

### Workflow Creation Flow

```
1. User creates workflow → WorkflowService.create_workflow()
2. User adds components → WorkflowService.create_component()
3. User connects components → WorkflowService.create_connection()
4. User configures components → WorkflowService.update_component()
5. Workflow validation → WorkflowService.validate_workflow()
```

### Workflow Execution Flow

```
1. User sends message → ChatService.execute_workflow()
2. Find user query component → WorkflowService.get_workflow_components()
3. Execute knowledge base → DocumentService.search_documents()
4. Execute LLM engine → LLMService.generate_response()
5. Execute output component → Format and return response
6. Save chat message → ChatService.save_message()
```

### Document Processing Flow

```
1. User uploads PDF → DocumentService.upload_document()
2. Extract text → PyMuPDF processing
3. Generate embeddings → OpenAI embeddings API
4. Store in ChromaDB → Vector database storage
5. Index for search → DocumentService.search_documents()
```

## Database Schema

### Core Tables

#### workflows
- id (Primary Key)
- name
- description
- is_active
- created_at
- updated_at

#### components
- id (Primary Key)
- workflow_id (Foreign Key)
- component_type
- name
- position_x, position_y
- configuration (JSON)
- is_active
- created_at
- updated_at

#### connections
- id (Primary Key)
- workflow_id (Foreign Key)
- source_component_id (Foreign Key)
- target_component_id (Foreign Key)
- created_at

#### documents
- id (Primary Key)
- filename
- original_filename
- file_path
- file_size
- file_type
- content
- metadata (JSON)
- is_processed
- created_at
- updated_at

#### chat_messages
- id (Primary Key)
- workflow_id (Foreign Key)
- message
- response
- is_user_message
- execution_log (JSON)
- created_at

## API Endpoints

### Workflow Management
- `GET /api/workflows/` - List all workflows
- `POST /api/workflows/` - Create new workflow
- `GET /api/workflows/{id}` - Get workflow details
- `PUT /api/workflows/{id}` - Update workflow
- `DELETE /api/workflows/{id}` - Delete workflow

### Component Management
- `GET /api/workflows/{id}/components/` - List workflow components
- `POST /api/workflows/{id}/components/` - Add component
- `PUT /api/components/{id}` - Update component
- `DELETE /api/components/{id}` - Delete component

### Connection Management
- `GET /api/workflows/{id}/connections/` - List workflow connections
- `POST /api/workflows/{id}/connections/` - Create connection
- `DELETE /api/connections/{id}` - Delete connection

### Document Management
- `POST /api/documents/upload` - Upload document
- `GET /api/documents/` - List documents
- `DELETE /api/documents/{id}` - Delete document

### Chat Interface
- `POST /api/workflows/{id}/execute` - Execute workflow
- `GET /api/workflows/{id}/chat/` - Get chat history
- `POST /api/chat/` - Send message

## Security Considerations

### API Security
- CORS configuration for frontend access
- Input validation using Pydantic schemas
- SQL injection prevention via SQLAlchemy ORM
- File upload validation and sanitization

### Data Security
- Environment variable configuration
- API key management
- Database connection security
- File storage security

### User Data
- Workflow data isolation
- Document access control
- Chat history privacy
- Configuration data protection

## Scalability Considerations

### Horizontal Scaling
- Stateless backend services
- Database connection pooling
- Load balancer compatibility
- Microservices architecture ready

### Performance Optimization
- Database indexing
- Caching strategies
- Async processing
- Connection pooling

### Monitoring
- Health check endpoints
- Error logging
- Performance metrics
- Usage analytics

## Deployment Architecture

### Development Environment
```
Local Machine:
├── React Dev Server (Port 3000)
├── FastAPI Dev Server (Port 8000)
├── PostgreSQL (Port 5432)
└── ChromaDB (Local Storage)
```

### Production Environment
```
Load Balancer
├── React App (Static Files)
├── FastAPI App (Multiple Instances)
├── PostgreSQL (Primary/Replica)
└── ChromaDB (Distributed)
```

## Technology Stack Summary

### Frontend
- **React.js** - UI framework
- **Material-UI** - Component library
- **React Flow** - Workflow builder
- **Axios** - HTTP client

### Backend
- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **Alembic** - Database migrations
- **Pydantic** - Data validation

### Database
- **PostgreSQL** - Primary database
- **ChromaDB Cloud** - Vector database (HTTP API)

### External Services
- **OpenAI API** - LLM and embeddings
- **Google Gemini API** - Alternative LLM
- **SerpAPI** - Web search
- **PyMuPDF** - PDF processing

### Development Tools
- **Python 3.8+** - Backend runtime
- **Node.js 16+** - Frontend runtime
- **npm** - Package management
- **pip** - Python package management
