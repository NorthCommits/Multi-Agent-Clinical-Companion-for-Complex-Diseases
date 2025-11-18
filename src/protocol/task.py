"""
Task lifecycle management for A2A protocol
"""
from enum import Enum
from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task lifecycle states"""
    CREATED = "created"
    PROCESSING = "processing"
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class Task(BaseModel):
    """
    Task object for A2A protocol communication
    """
    task_id: str = Field(..., description="Unique task identifier")
    status: TaskStatus = Field(TaskStatus.CREATED, description="Current task status")
    created_at: datetime = Field(default_factory=datetime.now, description="Task creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    content: Optional[Dict[str, Any]] = Field(None, description="Task content/data")
    artifact: Optional[Dict[str, Any]] = Field(None, description="Task result artifact")
    error: Optional[Dict[str, Any]] = Field(None, description="Error information if failed")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional task metadata")
    
    def update_status(self, status: TaskStatus):
        """Update task status and timestamp"""
        self.status = status
        self.updated_at = datetime.now()
    
    def set_artifact(self, artifact: Dict[str, Any]):
        """Set task artifact and mark as completed"""
        self.artifact = artifact
        self.update_status(TaskStatus.COMPLETED)
    
    def set_error(self, error: Dict[str, Any]):
        """Set error and mark as failed"""
        self.error = error
        self.update_status(TaskStatus.FAILED)

