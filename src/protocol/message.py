"""
Message format handling for A2A protocol (JSON-RPC 2.0)
"""
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class MessagePart(BaseModel):
    """Message part with content type"""
    type: str = Field(..., description="Content type (text, json, etc.)")
    content: Any = Field(..., description="Part content")


class MessageContent(BaseModel):
    """Message content structure"""
    parts: List[MessagePart] = Field(..., description="Message parts")


class MessageMetadata(BaseModel):
    """Message metadata"""
    timestamp: Optional[str] = Field(None, description="Message timestamp")
    sender: Optional[str] = Field(None, description="Sender agent name")
    priority: Optional[str] = Field(None, description="Message priority")
    correlation_id: Optional[str] = Field(None, description="Correlation ID for tracking")


class JSONRPCRequest(BaseModel):
    """JSON-RPC 2.0 request structure"""
    jsonrpc: str = Field("2.0", description="JSON-RPC version")
    id: str = Field(..., description="Request ID")
    method: str = Field(..., description="Method name")
    params: Dict[str, Any] = Field(..., description="Method parameters")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "jsonrpc": self.jsonrpc,
            "id": self.id,
            "method": self.method,
            "params": self.params
        }


class JSONRPCResponse(BaseModel):
    """JSON-RPC 2.0 response structure"""
    jsonrpc: str = Field("2.0", description="JSON-RPC version")
    id: str = Field(..., description="Request ID")
    result: Optional[Dict[str, Any]] = Field(None, description="Result data")
    error: Optional[Dict[str, Any]] = Field(None, description="Error data")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        response = {
            "jsonrpc": self.jsonrpc,
            "id": self.id
        }
        if self.error:
            response["error"] = self.error
        else:
            response["result"] = self.result
        return response
    
    @classmethod
    def success(cls, request_id: str, result: Dict[str, Any]) -> "JSONRPCResponse":
        """Create a success response"""
        return cls(id=request_id, result=result)
    
    @classmethod
    def error_response(
        cls,
        request_id: str,
        code: int,
        message: str,
        data: Optional[Dict[str, Any]] = None
    ) -> "JSONRPCResponse":
        """Create an error response"""
        error = {
            "code": code,
            "message": message
        }
        if data:
            error["data"] = data
        return cls(id=request_id, error=error)

