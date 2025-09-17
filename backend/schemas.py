from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

# Base schemas
class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    is_active: bool = True

class WorkflowCreate(WorkflowBase):
    pass

class WorkflowResponse(WorkflowBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ComponentBase(BaseModel):
    component_type: str
    name: str
    position_x: float = 0.0
    position_y: float = 0.0
    configuration: Optional[Dict[str, Any]] = None
    is_active: bool = True

class ComponentCreate(ComponentBase):
    pass

class ComponentResponse(ComponentBase):
    id: int
    workflow_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ConnectionBase(BaseModel):
    source_component_id: int
    target_component_id: int

class ConnectionCreate(ConnectionBase):
    pass

class ConnectionResponse(ConnectionBase):
    id: int
    workflow_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class DocumentBase(BaseModel):
    filename: str
    original_filename: str
    file_path: str
    file_size: Optional[int] = None
    file_type: Optional[str] = None
    content: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    is_processed: bool = False

class DocumentUpload(DocumentBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ChatMessageBase(BaseModel):
    message: str
    is_user_message: bool = True

class ChatMessageCreate(ChatMessageBase):
    workflow_id: Optional[int] = None

class ChatMessageResponse(ChatMessageBase):
    id: int
    workflow_id: int
    response: Optional[str] = None
    execution_log: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class WorkflowExecute(BaseModel):
    message: str
    workflow_id: int

# Component-specific configuration schemas
class UserQueryConfig(BaseModel):
    placeholder: str = "Enter your question..."
    max_length: int = 1000

class KnowledgeBaseConfig(BaseModel):
    collection_name: str
    similarity_threshold: float = 0.7
    max_results: int = 5
    use_reranking: bool = False

class LLMEngineConfig(BaseModel):
    provider: str = "openai"  # openai, gemini
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 1000
    use_web_search: bool = False
    custom_prompt: Optional[str] = None

class OutputConfig(BaseModel):
    show_timestamp: bool = True
    show_source: bool = True
    max_response_length: int = 2000
