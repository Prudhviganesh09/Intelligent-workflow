#!/usr/bin/env python3
"""
Simplified FastAPI application for Python 3.13 compatibility
"""
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Simple in-memory storage for demo
workflows_db = []
components_db = []
documents_db = []
chat_messages_db = []

app = FastAPI(
    title="Intelligent Workflow Builder API",
    description="API for building and executing intelligent workflows",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Intelligent Workflow Builder API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Simple workflow endpoints
@app.post("/api/workflows/")
async def create_workflow(workflow: dict):
    workflow_id = len(workflows_db) + 1
    workflow["id"] = workflow_id
    workflows_db.append(workflow)
    return workflow

@app.get("/api/workflows/")
async def get_workflows():
    return workflows_db

@app.get("/api/workflows/{workflow_id}")
async def get_workflow(workflow_id: int):
    for workflow in workflows_db:
        if workflow["id"] == workflow_id:
            return workflow
    raise HTTPException(status_code=404, detail="Workflow not found")

# Simple component endpoints
@app.post("/api/workflows/{workflow_id}/components/")
async def create_component(workflow_id: int, component: dict):
    component_id = len(components_db) + 1
    component["id"] = component_id
    component["workflow_id"] = workflow_id
    components_db.append(component)
    return component

@app.get("/api/workflows/{workflow_id}/components/")
async def get_workflow_components(workflow_id: int):
    return [comp for comp in components_db if comp["workflow_id"] == workflow_id]

# Simple document endpoints
@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    document_id = len(documents_db) + 1
    document = {
        "id": document_id,
        "filename": file.filename,
        "content": "Sample document content",
        "is_processed": True
    }
    documents_db.append(document)
    return document

@app.get("/api/documents/")
async def get_documents():
    return documents_db

# Simple chat endpoints
@app.post("/api/workflows/{workflow_id}/execute")
async def execute_workflow(workflow_id: int, message: dict):
    response = {
        "id": len(chat_messages_db) + 1,
        "workflow_id": workflow_id,
        "message": message["message"],
        "response": f"Response to: {message['message']}",
        "is_user_message": True,
        "execution_log": {"components_executed": []}
    }
    chat_messages_db.append(response)
    return response

@app.get("/api/workflows/{workflow_id}/chat/")
async def get_chat_history(workflow_id: int):
    return [msg for msg in chat_messages_db if msg["workflow_id"] == workflow_id]

if __name__ == "__main__":
    print("Starting Intelligent Workflow Builder API...")
    print("API will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
