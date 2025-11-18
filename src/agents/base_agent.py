"""
Base agent class implementing A2A protocol server
"""
import json
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from src.protocol.message import JSONRPCRequest, JSONRPCResponse, MessagePart
from src.protocol.task import Task, TaskStatus
from src.protocol.agent_card import AgentCard
from src.utils.logger import setup_logger
from src.utils.openai_client import OpenAIClient

logger = setup_logger(__name__)


class A2ARequest(BaseModel):
    """Request model for A2A endpoints"""
    jsonrpc: str
    id: str
    method: str
    params: Dict[str, Any]


class BaseAgent:
    """
    Base class for all A2A agents
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        capabilities: list,
        endpoint: str,
        system_prompt: str,
        port: int
    ):
        """
        Initialize base agent
        
        Args:
            name: Agent name
            description: Agent description
            capabilities: List of agent capabilities
            endpoint: Agent endpoint path
            system_prompt: System prompt for OpenAI
            port: Server port
        """
        self.name = name
        self.description = description
        self.capabilities = capabilities
        self.endpoint = endpoint
        self.system_prompt = system_prompt
        self.port = port
        self.openai_client = OpenAIClient()
        self.app = FastAPI(title=f"{name} - A2A Agent")
        self.tasks: Dict[str, Task] = {}
        
        # Setup routes
        self._setup_routes()
        
        # Create agent card
        self.agent_card = AgentCard(
            name=name,
            description=description,
            version="1.0.0",
            capabilities=capabilities,
            endpoint=f"http://localhost:{port}{endpoint}",
            health_check_endpoint=f"http://localhost:{port}/health",
            authentication="bearer",
            metadata={
                "role": name.lower().replace("agent", "").strip(),
                "domain": "medical"
            }
        )
    
    def _setup_routes(self):
        """Setup FastAPI routes for A2A protocol"""
        
        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {"status": "healthy", "agent": self.name}
        
        @self.app.post(self.endpoint)
        async def handle_a2a_request(request: A2ARequest):
            """Handle A2A protocol requests"""
            try:
                if request.method == "agent.discover":
                    return self._handle_discover(request.id)
                elif request.method == "message.send":
                    return self._handle_message_send(request.id, request.params)
                else:
                    return JSONRPCResponse.error_response(
                        request.id,
                        -32601,
                        f"Method not found: {request.method}"
                    ).to_dict()
            
            except Exception as e:
                logger.error(f"Error handling A2A request: {str(e)}")
                return JSONRPCResponse.error_response(
                    request.id,
                    -32603,
                    "Internal error",
                    {"detail": str(e)}
                ).to_dict()
    
    def _handle_discover(self, request_id: str) -> Dict[str, Any]:
        """Handle agent discovery request"""
        return JSONRPCResponse.success(
            request_id,
            self.agent_card.dict()
        ).to_dict()
    
    def _handle_message_send(self, request_id: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle message send request"""
        task_id = params.get("task_id", str(uuid.uuid4()))
        content = params.get("content", {})
        metadata = params.get("metadata", {})
        
        # Extract message content
        parts = content.get("parts", [])
        if not parts:
            return JSONRPCResponse.error_response(
                request_id,
                -32602,
                "Invalid params: missing content parts"
            ).to_dict()
        
        # Get first part content
        part = parts[0]
        part_type = part.get("type", "text")
        message_content = part.get("content", "")
        
        # If content is a dict (from JSON part), use it directly
        # Otherwise, use as string
        if part_type == "json" and isinstance(message_content, dict):
            task_content = message_content
        else:
            task_content = message_content
        
        # Create or update task
        if task_id not in self.tasks:
            self.tasks[task_id] = Task(
                task_id=task_id,
                status=TaskStatus.CREATED,
                content={"message": task_content, "metadata": metadata}
            )
        
        task = self.tasks[task_id]
        task.update_status(TaskStatus.PROCESSING)
        
        try:
            # Process task using agent-specific logic
            artifact = self.process_task(task_content, metadata)
            
            task.set_artifact(artifact)
            
            return JSONRPCResponse.success(
                request_id,
                {
                    "task_id": task_id,
                    "status": task.status.value,
                    "artifact": {
                        "type": "json",
                        "content": artifact
                    },
                    "metadata": {
                        "processing_time_ms": 0,  # Could track actual time
                        "model_used": self.openai_client.model,
                        "confidence": 0.85
                    }
                }
            ).to_dict()
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error processing task {task_id}: {error_msg}", exc_info=True)
            task.set_error({"detail": error_msg})
            
            return JSONRPCResponse.error_response(
                request_id,
                -32603,
                "Internal error",
                {"detail": error_msg, "task_id": task_id, "error_type": type(e).__name__}
            ).to_dict()
    
    def process_task(self, content: Any, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process task - to be implemented by subclasses
        
        Args:
            content: Task content
            metadata: Task metadata
        
        Returns:
            Task artifact (result)
        """
        raise NotImplementedError("Subclasses must implement process_task")
    
    def run(self, host: str = "0.0.0.0"):
        """Run the agent server"""
        import uvicorn
        logger.info(f"Starting {self.name} on {host}:{self.port}")
        uvicorn.run(self.app, host=host, port=self.port, log_level="info")

