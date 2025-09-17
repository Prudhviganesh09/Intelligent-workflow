from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
import os
from dotenv import load_dotenv

from database import get_db, engine, Base
from models import Workflow, Component, Document, ChatMessage
from schemas import (
    WorkflowCreate, WorkflowResponse, ComponentCreate, ComponentResponse,
    DocumentUpload, ChatMessageCreate, ChatMessageResponse, WorkflowExecute
)
from services.workflow_service import WorkflowService
from services.document_service import DocumentService
from services.llm_service import LLMService
from services.chat_service import ChatService

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Intelligent Workflow Builder API",
    description="API for building and executing intelligent workflows",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Initialize services
workflow_service = WorkflowService()
document_service = DocumentService()
llm_service = LLMService()
chat_service = ChatService()

@app.get("/")
async def root():
    return {"message": "Intelligent Workflow Builder API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Workflow endpoints
@app.post("/api/workflows/", response_model=WorkflowResponse)
async def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
    return workflow_service.create_workflow(db, workflow)

@app.get("/api/workflows/", response_model=List[WorkflowResponse])
async def get_workflows(db: Session = Depends(get_db)):
    return workflow_service.get_workflows(db)

@app.get("/api/workflows/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    workflow = workflow_service.get_workflow(db, workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow

@app.put("/api/workflows/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: int, 
    workflow: WorkflowCreate, 
    db: Session = Depends(get_db)
):
    updated_workflow = workflow_service.update_workflow(db, workflow_id, workflow)
    if not updated_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return updated_workflow

@app.delete("/api/workflows/{workflow_id}")
async def delete_workflow(workflow_id: int, db: Session = Depends(get_db)):
    success = workflow_service.delete_workflow(db, workflow_id)
    if not success:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"message": "Workflow deleted successfully"}

# Component endpoints
@app.post("/api/workflows/{workflow_id}/components/", response_model=ComponentResponse)
async def create_component(
    workflow_id: int,
    component: ComponentCreate,
    db: Session = Depends(get_db)
):
    return workflow_service.create_component(db, workflow_id, component)

@app.get("/api/workflows/{workflow_id}/components/", response_model=List[ComponentResponse])
async def get_workflow_components(workflow_id: int, db: Session = Depends(get_db)):
    return workflow_service.get_workflow_components(db, workflow_id)

@app.put("/api/components/{component_id}", response_model=ComponentResponse)
async def update_component(
    component_id: int,
    component: ComponentCreate,
    db: Session = Depends(get_db)
):
    updated_component = workflow_service.update_component(db, component_id, component)
    if not updated_component:
        raise HTTPException(status_code=404, detail="Component not found")
    return updated_component

@app.delete("/api/components/{component_id}")
async def delete_component(component_id: int, db: Session = Depends(get_db)):
    success = workflow_service.delete_component(db, component_id)
    if not success:
        raise HTTPException(status_code=404, detail="Component not found")
    return {"message": "Component deleted successfully"}

# Connection endpoints
@app.post("/api/workflows/{workflow_id}/connections/")
async def create_connection(
    workflow_id: int,
    connection: dict,
    db: Session = Depends(get_db)
):
    return workflow_service.create_connection(db, workflow_id, connection)

@app.get("/api/workflows/{workflow_id}/connections/")
async def get_workflow_connections(workflow_id: int, db: Session = Depends(get_db)):
    return workflow_service.get_workflow_connections(db, workflow_id)

@app.delete("/api/connections/{connection_id}")
async def delete_connection(connection_id: int, db: Session = Depends(get_db)):
    success = workflow_service.delete_connection(db, connection_id)
    if not success:
        raise HTTPException(status_code=404, detail="Connection not found")
    return {"message": "Connection deleted successfully"}

# Document endpoints
@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    return await document_service.upload_document(db, file)

@app.get("/api/documents/", response_model=List[DocumentUpload])
async def get_documents(db: Session = Depends(get_db)):
    return document_service.get_documents(db)

@app.delete("/api/documents/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    success = document_service.delete_document(db, document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted successfully"}

# Chat endpoints
@app.post("/api/workflows/{workflow_id}/execute", response_model=ChatMessageResponse)
async def execute_workflow(
    workflow_id: int,
    message: ChatMessageCreate,
    db: Session = Depends(get_db)
):
    return await chat_service.execute_workflow(db, workflow_id, message)

@app.get("/api/workflows/{workflow_id}/chat/", response_model=List[ChatMessageResponse])
async def get_chat_history(workflow_id: int, db: Session = Depends(get_db)):
    return chat_service.get_chat_history(db, workflow_id)

@app.post("/api/chat/", response_model=ChatMessageResponse)
async def send_message(
    message: ChatMessageCreate,
    db: Session = Depends(get_db)
):
    return await chat_service.send_message(db, message)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
