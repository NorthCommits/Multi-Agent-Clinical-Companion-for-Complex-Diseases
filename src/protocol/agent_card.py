"""
Agent Card data models for A2A protocol
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class AgentCard(BaseModel):
    """
    Agent Card structure for capability discovery in A2A protocol
    """
    name: str = Field(..., description="Agent name")
    description: str = Field(..., description="Agent description")
    version: str = Field(..., description="Agent version (semver)")
    capabilities: List[str] = Field(..., description="List of agent capabilities")
    endpoint: str = Field(..., description="Agent endpoint URL")
    health_check_endpoint: Optional[str] = Field(None, description="Health check endpoint")
    authentication: Optional[str] = Field(None, description="Authentication method")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "SymptomAnalyzerAgent",
                "description": "Extracts and structures clinical symptoms",
                "version": "1.0.0",
                "capabilities": ["symptom_extraction", "clinical_structuring"],
                "endpoint": "http://localhost:8001/symptom-analyzer",
                "health_check_endpoint": "http://localhost:8001/health",
                "authentication": "bearer",
                "metadata": {
                    "role": "analyzer",
                    "domain": "symptomatology"
                }
            }
        }

