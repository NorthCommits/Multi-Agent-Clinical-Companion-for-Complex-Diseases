"""
A2A Protocol implementation using JSON-RPC 2.0 over HTTP
"""
import json
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import httpx
from src.protocol.message import JSONRPCRequest, JSONRPCResponse, MessagePart, MessageContent, MessageMetadata
from src.protocol.task import Task, TaskStatus
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class A2AClient:
    """
    Client for A2A protocol communication
    """
    
    def __init__(self, timeout: int = 120, max_retries: int = 3):
        """
        Initialize A2A client
        
        Args:
            timeout: Request timeout in seconds (increased for OpenAI API calls)
            max_retries: Maximum number of retry attempts
        """
        self.timeout = timeout
        self.max_retries = max_retries
        # Use a longer timeout for OpenAI API calls which can take time
        self.client = httpx.Client(timeout=timeout)
    
    def send_message(
        self,
        endpoint: str,
        task_id: str,
        content: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send a message to a remote agent using A2A protocol
        
        Args:
            endpoint: Remote agent endpoint URL
            task_id: Task identifier
            content: Message content (can be string, dict, or structured data)
            metadata: Optional message metadata
        
        Returns:
            Response from remote agent
        """
        request_id = str(uuid.uuid4())
        
        # Create message parts
        if isinstance(content, str):
            content_type = "text"
        elif isinstance(content, dict):
            content_type = "json"
        else:
            content_type = "text"
            content = str(content)
        
        parts = [MessagePart(type=content_type, content=content)]
        message_content = MessageContent(parts=parts)
        
        # Create metadata
        msg_metadata = MessageMetadata(
            timestamp=datetime.now().isoformat(),
            sender="CoordinatorAgent",
            priority="high",
            correlation_id=task_id
        )
        if metadata:
            msg_metadata = MessageMetadata(**{**msg_metadata.dict(), **metadata})
        
        # Create JSON-RPC request
        params = {
            "task_id": task_id,
            "content": message_content.dict(),
            "metadata": msg_metadata.dict()
        }
        
        request = JSONRPCRequest(
            id=request_id,
            method="message.send",
            params=params
        )
        
        # Send request with retries
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Sending A2A request to {endpoint} (attempt {attempt + 1})")
                response = self.client.post(
                    endpoint,
                    json=request.to_dict(),
                    headers={"Content-Type": "application/json"}
                )
                response.raise_for_status()
                
                response_data = response.json()
                jsonrpc_response = JSONRPCResponse(**response_data)
                
                if jsonrpc_response.error:
                    error_msg = jsonrpc_response.error.get("message", "Unknown error")
                    error_data = jsonrpc_response.error.get("data", {})
                    error_detail = error_data.get("detail", "")
                    if error_detail:
                        raise Exception(f"A2A protocol error: {error_msg} - {error_detail}")
                    else:
                        raise Exception(f"A2A protocol error: {error_msg}")
                
                return jsonrpc_response.result
            
            except httpx.HTTPError as e:
                last_error = e
                logger.warning(f"A2A request failed (attempt {attempt + 1}/{self.max_retries}): {str(e)}")
                if attempt < self.max_retries - 1:
                    continue
                else:
                    raise Exception(f"Failed to communicate with agent at {endpoint}: {str(last_error)}")
        
        raise Exception(f"Failed to communicate with agent after {self.max_retries} attempts")
    
    def discover_agent(self, endpoint: str) -> Dict[str, Any]:
        """
        Discover agent capabilities via Agent Card
        
        Args:
            endpoint: Agent endpoint URL
        
        Returns:
            Agent Card information
        """
        request_id = str(uuid.uuid4())
        request = JSONRPCRequest(
            id=request_id,
            method="agent.discover",
            params={}
        )
        
        try:
            response = self.client.post(
                endpoint,
                json=request.to_dict(),
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            response_data = response.json()
            jsonrpc_response = JSONRPCResponse(**response_data)
            
            if jsonrpc_response.error:
                raise Exception(f"Agent discovery error: {jsonrpc_response.error.get('message')}")
            
            return jsonrpc_response.result
        
        except Exception as e:
            raise Exception(f"Failed to discover agent at {endpoint}: {str(e)}")
    
    def close(self):
        """Close HTTP client"""
        self.client.close()

