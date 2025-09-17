from sqlalchemy.orm import Session
from typing import List, Optional
from models import ChatMessage, Workflow, Component, Connection
from schemas import ChatMessageCreate, ChatMessageResponse
from services.workflow_service import WorkflowService
from services.document_service import DocumentService
from services.llm_service import LLMService
import json

class ChatService:
    def __init__(self):
        self.workflow_service = WorkflowService()
        self.document_service = DocumentService()
        self.llm_service = LLMService()

    async def execute_workflow(self, db: Session, workflow_id: int, message: ChatMessageCreate) -> ChatMessageResponse:
        """Execute a workflow with the given message"""
        
        # Get workflow and validate
        workflow = self.workflow_service.get_workflow(db, workflow_id)
        if not workflow:
            raise ValueError("Workflow not found")
        
        validation = self.workflow_service.validate_workflow(db, workflow_id)
        if not validation["is_valid"]:
            raise ValueError(f"Invalid workflow: {validation}")
        
        # Get workflow components and connections
        components = self.workflow_service.get_workflow_components(db, workflow_id)
        connections = self.workflow_service.get_workflow_connections(db, workflow_id)
        
        # Create execution log
        execution_log = {
            "workflow_id": workflow_id,
            "message": message.message,
            "components_executed": [],
            "errors": []
        }
        
        try:
            # Execute workflow
            result = await self._execute_workflow_components(
                db, components, connections, message.message, execution_log
            )
            
            # Save chat message
            chat_message = ChatMessage(
                workflow_id=workflow_id,
                message=message.message,
                response=result["response"],
                is_user_message=True,
                execution_log=execution_log
            )
            db.add(chat_message)
            db.commit()
            db.refresh(chat_message)
            
            return ChatMessageResponse.from_orm(chat_message)
            
        except Exception as e:
            execution_log["errors"].append(str(e))
            
            # Save error message
            chat_message = ChatMessage(
                workflow_id=workflow_id,
                message=message.message,
                response=f"Error executing workflow: {str(e)}",
                is_user_message=True,
                execution_log=execution_log
            )
            db.add(chat_message)
            db.commit()
            db.refresh(chat_message)
            
            return ChatMessageResponse.from_orm(chat_message)

    async def _execute_workflow_components(
        self, 
        db: Session, 
        components: List[Component], 
        connections: List[Connection], 
        user_query: str,
        execution_log: dict
    ) -> dict:
        """Execute workflow components in the correct order"""
        
        # Find the user query component (entry point)
        user_query_component = next(
            (comp for comp in components if comp.component_type == "user_query"), 
            None
        )
        if not user_query_component:
            raise ValueError("No user query component found")
        
        # Build component graph
        component_map = {comp.id: comp for comp in components}
        connection_map = {}
        for conn in connections:
            if conn.source_component_id not in connection_map:
                connection_map[conn.source_component_id] = []
            connection_map[conn.source_component_id].append(conn.target_component_id)
        
        # Execute components in order
        current_data = {"query": user_query}
        visited = set()
        
        def execute_component(component_id: int):
            if component_id in visited:
                return current_data
            
            component = component_map[component_id]
            visited.add(component_id)
            
            execution_log["components_executed"].append({
                "component_id": component_id,
                "component_type": component.component_type,
                "component_name": component.name
            })
            
            # Execute based on component type
            if component.component_type == "user_query":
                # User query component just passes the query forward
                pass
                
            elif component.component_type == "knowledge_base":
                # Knowledge base component searches for relevant documents
                context = await self._execute_knowledge_base(component, current_data["query"])
                current_data["context"] = context
                
            elif component.component_type == "llm_engine":
                # LLM engine component generates response
                response = await self._execute_llm_engine(component, current_data)
                current_data["response"] = response
                
            elif component.component_type == "output":
                # Output component formats the final response
                final_response = self._execute_output(component, current_data)
                current_data["final_response"] = final_response
            
            # Execute connected components
            if component_id in connection_map:
                for next_component_id in connection_map[component_id]:
                    execute_component(next_component_id)
            
            return current_data
        
        # Start execution from user query component
        execute_component(user_query_component.id)
        
        return {
            "response": current_data.get("final_response", current_data.get("response", "No response generated")),
            "context": current_data.get("context"),
            "execution_log": execution_log
        }

    async def _execute_knowledge_base(self, component: Component, query: str) -> str:
        """Execute knowledge base component"""
        try:
            config = component.configuration or {}
            document_ids = config.get("document_ids", [])
            similarity_threshold = config.get("similarity_threshold", 0.7)
            max_results = config.get("max_results", 5)
            
            # Search for relevant documents
            results = await self.document_service.search_documents(
                query, document_ids, max_results
            )
            
            # Filter by similarity threshold
            relevant_results = [
                r for r in results 
                if r.get("distance", 1.0) <= (1 - similarity_threshold)
            ]
            
            # Combine results into context
            context_parts = []
            for result in relevant_results:
                context_parts.append(result["content"])
            
            return "\n\n".join(context_parts) if context_parts else ""
            
        except Exception as e:
            print(f"Knowledge base execution error: {e}")
            return ""

    async def _execute_llm_engine(self, component: Component, data: dict) -> str:
        """Execute LLM engine component"""
        try:
            config = component.configuration or {}
            provider = config.get("provider", "openai")
            model = config.get("model", "gpt-3.5-turbo")
            temperature = config.get("temperature", 0.7)
            max_tokens = config.get("max_tokens", 1000)
            custom_prompt = config.get("custom_prompt")
            use_web_search = config.get("use_web_search", False)
            
            # Prepare inputs
            query = data.get("query", "")
            context = data.get("context", "")
            
            # Generate response
            result = await self.llm_service.generate_response(
                query=query,
                context=context,
                provider=provider,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                custom_prompt=custom_prompt,
                use_web_search=use_web_search
            )
            
            return result["response"]
            
        except Exception as e:
            print(f"LLM engine execution error: {e}")
            return f"Error generating response: {str(e)}"

    def _execute_output(self, component: Component, data: dict) -> str:
        """Execute output component"""
        try:
            config = component.configuration or {}
            show_timestamp = config.get("show_timestamp", True)
            show_source = config.get("show_source", True)
            max_response_length = config.get("max_response_length", 2000)
            
            response = data.get("response", "No response generated")
            
            # Truncate if too long
            if len(response) > max_response_length:
                response = response[:max_response_length] + "..."
            
            # Add metadata if requested
            if show_timestamp:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                response = f"[{timestamp}] {response}"
            
            if show_source and data.get("context"):
                response += f"\n\nSource: Knowledge Base"
            
            return response
            
        except Exception as e:
            print(f"Output execution error: {e}")
            return f"Error formatting output: {str(e)}"

    async def send_message(self, db: Session, message: ChatMessageCreate) -> ChatMessageResponse:
        """Send a message without specific workflow (for general chat)"""
        # This could be used for general chat functionality
        # For now, we'll just save the message
        chat_message = ChatMessage(
            workflow_id=message.workflow_id or 0,
            message=message.message,
            is_user_message=message.is_user_message,
            execution_log={"general_chat": True}
        )
        db.add(chat_message)
        db.commit()
        db.refresh(chat_message)
        
        return ChatMessageResponse.from_orm(chat_message)

    def get_chat_history(self, db: Session, workflow_id: int) -> List[ChatMessageResponse]:
        """Get chat history for a workflow"""
        messages = db.query(ChatMessage).filter(
            ChatMessage.workflow_id == workflow_id
        ).order_by(ChatMessage.created_at.asc()).all()
        
        return [ChatMessageResponse.from_orm(msg) for msg in messages]
