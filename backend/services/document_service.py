import os
import uuid
import pdfplumber
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from fastapi import UploadFile
from models import Document
from schemas import DocumentUpload
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class DocumentService:
    def __init__(self):
        # Initialize OpenAI
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Simple in-memory storage for embeddings (temporary solution)
        self.embeddings_store: Dict[int, List[Dict]] = {}

    async def upload_document(self, db: Session, file: UploadFile) -> DocumentUpload:
        # Create upload directory if it doesn't exist
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Extract text content
        text_content = self._extract_text(file_path, file_extension)
        
        # Create database record
        db_document = Document(
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            file_type=file.content_type,
            content=text_content,
            is_processed=False
        )
        
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        # Process document for embeddings
        await self._process_document_embeddings(db_document)
        
        return DocumentUpload.from_orm(db_document)

    def _extract_text(self, file_path: str, file_extension: str) -> str:
        """Extract text from various file types"""
        try:
            if file_extension.lower() == '.pdf':
                return self._extract_pdf_text(file_path)
            else:
                # For other file types, you can add more extractors
                return ""
        except Exception as e:
            print(f"Error extracting text: {e}")
            return ""

    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF using pdfplumber"""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
        return text

    async def _process_document_embeddings(self, document: Document):
        """Process document and create embeddings"""
        if not document.content:
            return
        
        try:
            # Split content into chunks
            chunks = self._split_text_into_chunks(document.content)
            
            # Generate embeddings
            embeddings = await self._generate_embeddings(chunks)
            
            # Store in memory (temporary solution)
            self.embeddings_store[document.id] = [
                {
                    "content": chunk,
                    "embedding": embedding,
                    "id": f"chunk_{i}"
                }
                for i, (chunk, embedding) in enumerate(zip(chunks, embeddings))
            ]
            
            # Update document as processed
            document.is_processed = True
            
        except Exception as e:
            print(f"Error processing document embeddings: {e}")

    def _split_text_into_chunks(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
        return chunks

    async def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI"""
        try:
            response = self.openai_client.embeddings.create(
                model="text-embedding-ada-002",
                input=texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return []

    def get_documents(self, db: Session) -> List[DocumentUpload]:
        return [DocumentUpload.from_orm(doc) for doc in db.query(Document).all()]

    def delete_document(self, db: Session, document_id: int) -> bool:
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            # Delete file
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
            
            # Delete from ChromaDB
            try:
                collection_name = f"doc_{document.id}"
                self.chroma_client.delete_collection(collection_name)
            except:
                pass  # Collection might not exist
            
            # Delete from database
            db.delete(document)
            db.commit()
            return True
        return False

    async def search_documents(self, query: str, document_ids: List[int], top_k: int = 5) -> List[dict]:
        """Search for relevant documents using vector similarity"""
        try:
            # Generate query embedding
            query_embedding = await self._generate_embeddings([query])
            if not query_embedding:
                return []
            
            results = []
            query_emb = query_embedding[0]
            
            for doc_id in document_ids:
                if doc_id in self.embeddings_store:
                    for chunk_data in self.embeddings_store[doc_id]:
                        # Simple cosine similarity calculation
                        similarity = self._cosine_similarity(query_emb, chunk_data["embedding"])
                        results.append({
                            "content": chunk_data["content"],
                            "distance": 1 - similarity,  # Convert similarity to distance
                            "document_id": doc_id
                        })
            
            # Sort by distance (lower is better)
            results.sort(key=lambda x: x["distance"])
            return results[:top_k]
            
        except Exception as e:
            print(f"Error searching documents: {e}")
            return []

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        import math
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(a * a for a in vec2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0
        
        return dot_product / (magnitude1 * magnitude2)
