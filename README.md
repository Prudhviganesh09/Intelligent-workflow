# No-Code/Low-Code Intelligent Workflow Builder

A full-stack web application that enables users to visually create and interact with intelligent workflows using drag-and-drop components.

## Features

- **Visual Workflow Builder**: Drag-and-drop interface using React Flow
- **Four Core Components**:
  - User Query Component (entry point)
  - KnowledgeBase Component (document processing & vector search)
  - LLM Engine Component (OpenAI GPT & Gemini integration)
  - Output Component (chat interface)
- **Document Processing**: PDF text extraction with PyMuPDF
- **Vector Search**: ChromaDB for embeddings storage and retrieval
- **Multiple LLMs**: Support for OpenAI GPT and Google Gemini
- **Web Search**: SerpAPI integration for real-time information
- **Real-time Chat**: Interactive workflow execution

## Tech Stack

### Frontend
- React.js
- React Flow (drag-and-drop)
- Material-UI (components)
- Axios (API calls)

### Backend
- FastAPI
- PostgreSQL
- ChromaDB (vector store)
- PyMuPDF (PDF processing)
- OpenAI API
- Google Gemini API
- SerpAPI

## Project Structure

```
Assessment/
├── frontend/          # React.js application
├── backend/           # FastAPI application
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Quick Start

### Automated Setup (Recommended)

1. **Run the setup script:**
```bash
python setup.py
```

2. **Configure your API keys:**
   Edit `backend/.env` with your actual API keys:
   ```env
   OPENAI_API_KEY=your_actual_openai_key
   GEMINI_API_KEY=your_actual_gemini_key
   SERPAPI_API_KEY=your_actual_serpapi_key
   DATABASE_URL=postgresql://user:password@localhost/workflow_db
   CHROMA_API_KEY=your_chroma_api_key
   CHROMA_TENANT=your_chroma_tenant
   CHROMA_DATABASE=your_chroma_database
   CHROMA_HOST=https://api.trychroma.com
   ```

3. **Create the database:**
```bash
createdb workflow_db
```

4. **Start the application:**
```bash
# Terminal 1 - Backend
python start_backend.py

# Terminal 2 - Frontend  
python start_frontend.py
```

5. **Open your browser:**
   Navigate to `http://localhost:3000`

### Manual Setup

#### Prerequisites
- Node.js (v16 or higher)
- Python (v3.8 or higher)
- PostgreSQL
- API Keys for OpenAI, Gemini, and SerpAPI

#### Backend Setup

1. **Navigate to the backend directory:**
```bash
cd backend
```

2. **Create a virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp env.example .env
# Edit .env with your API keys and database credentials
```

5. **Create the database:**
```bash
createdb workflow_db
```

6. **Run database migrations:**
```bash
alembic upgrade head
```

7. **Start the FastAPI server:**
```bash
uvicorn main:app --reload
```

#### Frontend Setup

1. **Navigate to the frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start the development server:**
```bash
npm start
```

The application will be available at `http://localhost:3000` and the API at `http://localhost:8000`.

## Usage

### Building Workflows

1. **Create a New Workflow**: Click "New Workflow" and enter a name and description
2. **Add Components**: Drag components from the left panel onto the canvas:
   - **User Query**: Entry point for user questions
   - **Knowledge Base**: Document processing and vector search
   - **LLM Engine**: AI response generation with OpenAI or Gemini
   - **Output**: Display final response with formatting options
3. **Configure Components**: Click on any component to configure its settings in the right panel
4. **Connect Components**: Draw connections between components to define the workflow flow
5. **Validate Workflow**: The system automatically validates your workflow structure

### Executing Workflows

1. **Start Chat**: Click "Chat with Stack" to open the chat interface
2. **Ask Questions**: Type your questions in the chat input
3. **View Results**: See the processed response with execution details
4. **Follow-up Questions**: Continue the conversation with follow-up questions

### Document Management

1. **Upload Documents**: Use the document upload feature to add PDFs to your knowledge base
2. **Process Documents**: Documents are automatically processed and indexed for search
3. **Search Integration**: Knowledge base components can search through uploaded documents

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React.js      │    │   FastAPI       │    │   PostgreSQL    │
│   Frontend      │◄──►│   Backend       │◄──►│   Database      │
│                 │    │                 │    │                 │
│ • React Flow    │    │ • REST API      │    │ • Workflows     │
│ • Material-UI   │    │ • Workflow      │    │ • Components    │
│ • Chat Interface│    │   Execution     │    │ • Documents     │
│ • Drag & Drop   │    │ • Document      │    │ • Chat History  │
│                 │    │   Processing    │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   External APIs │
                       │                 │
                       │ • OpenAI GPT    │
                       │ • Google Gemini │
                       │ • SerpAPI       │
                       │ • ChromaDB      │
                       │   (Vector Store)│
                       └─────────────────┘
```

### Component Flow

```
User Query → Knowledge Base → LLM Engine → Output
     │              │              │
     │              ▼              │
     │         Document Search     │
     │         Vector Similarity   │
     │         Context Retrieval   │
     │                            │
     ▼                            ▼
Web Search (Optional)      Response Generation
SerpAPI Integration        OpenAI/Gemini API
```

## API Endpoints

- `POST /api/workflows/` - Create a new workflow
- `GET /api/workflows/{id}` - Get workflow details
- `POST /api/workflows/{id}/execute` - Execute a workflow
- `POST /api/documents/upload` - Upload documents for knowledge base
- `POST /api/chat/` - Send chat message through workflow

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/workflow_db

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Google Gemini
GEMINI_API_KEY=your_gemini_api_key

# SerpAPI
SERPAPI_API_KEY=your_serpapi_key

# ChromaDB (Cloud)
CHROMA_API_KEY=your_chroma_api_key
CHROMA_TENANT=your_chroma_tenant
CHROMA_DATABASE=your_chroma_database
CHROMA_HOST=https://api.trychroma.com
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License
