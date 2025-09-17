#!/usr/bin/env python3
"""
Minimal FastAPI application that avoids Python 3.13 compatibility issues
"""
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Simple in-memory storage
workflows_db = []
components_db = []
documents_db = []
chat_messages_db = []

class APIHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

        if self.path == '/':
            response = {"message": "Intelligent Workflow Builder API"}
        elif self.path == '/health':
            response = {"status": "healthy"}
        elif self.path == '/api/workflows/':
            response = workflows_db
        elif self.path.startswith('/api/workflows/') and self.path.endswith('/components/'):
            try:
                workflow_id = int(self.path.split('/')[-3])
                response = [comp for comp in components_db if comp["workflow_id"] == workflow_id]
            except (ValueError, IndexError):
                response = {"error": "Invalid workflow ID"}
        elif self.path == '/api/documents/':
            response = documents_db
        elif self.path.startswith('/api/workflows/') and '/chat/' in self.path:
            try:
                workflow_id = int(self.path.split('/')[-3])
                response = [msg for msg in chat_messages_db if msg["workflow_id"] == workflow_id]
            except (ValueError, IndexError):
                response = {"error": "Invalid workflow ID"}
        else:
            response = {"error": "Not found"}

        self.wfile.write(json.dumps(response).encode())

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            data = {}

        if self.path == '/api/workflows/':
            workflow_id = len(workflows_db) + 1
            workflow = {"id": workflow_id, **data}
            workflows_db.append(workflow)
            response = workflow
        elif self.path.startswith('/api/workflows/') and self.path.endswith('/components/'):
            try:
                workflow_id = int(self.path.split('/')[-3])
                component_id = len(components_db) + 1
                component = {"id": component_id, "workflow_id": workflow_id, **data}
                components_db.append(component)
                response = component
            except (ValueError, IndexError):
                response = {"error": "Invalid workflow ID"}
        elif self.path == '/api/documents/upload':
            document_id = len(documents_db) + 1
            document = {
                "id": document_id,
                "filename": "sample.pdf",
                "content": "Sample document content",
                "is_processed": True
            }
            documents_db.append(document)
            response = document
        elif self.path.startswith('/api/workflows/') and '/execute' in self.path:
            try:
                workflow_id = int(self.path.split('/')[-3])
                response = {
                    "id": len(chat_messages_db) + 1,
                    "workflow_id": workflow_id,
                    "message": data.get("message", ""),
                    "response": f"Response to: {data.get('message', '')}",
                    "is_user_message": True,
                    "execution_log": {"components_executed": []}
                }
                chat_messages_db.append(response)
            except (ValueError, IndexError):
                response = {"error": "Invalid workflow ID"}
        else:
            response = {"error": "Not found"}

        self.wfile.write(json.dumps(response).encode())

    def do_PUT(self):
        content_length = int(self.headers['Content-Length'])
        put_data = self.rfile.read(content_length)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

        try:
            data = json.loads(put_data.decode('utf-8'))
        except:
            data = {}

        if self.path.startswith('/api/components/'):
            try:
                component_id = int(self.path.split('/')[-1])
                # Find and update the component
                for i, comp in enumerate(components_db):
                    if comp["id"] == component_id:
                        components_db[i] = {**comp, **data}
                        response = components_db[i]
                        break
                else:
                    response = {"error": "Component not found"}
            except (ValueError, IndexError):
                response = {"error": "Invalid component ID"}
        else:
            response = {"error": "Not found"}

        self.wfile.write(json.dumps(response).encode())

def run_server():
    server = HTTPServer(('localhost', 8000), APIHandler)
    print("=" * 60)
    print("Intelligent Workflow Builder - Minimal Backend")
    print("=" * 60)
    print("🚀 Starting minimal backend server...")
    print("📡 API available at: http://localhost:8000")
    print("📚 This version uses a simple HTTP server")
    print("✅ Compatible with Python 3.13")
    print()
    print("Available endpoints:")
    print("  GET  /api/workflows/")
    print("  POST /api/workflows/")
    print("  GET  /api/workflows/{id}/components/")
    print("  POST /api/workflows/{id}/components/")
    print("  POST /api/documents/upload")
    print("  POST /api/workflows/{id}/execute")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
        server.shutdown()

if __name__ == "__main__":
    run_server()
