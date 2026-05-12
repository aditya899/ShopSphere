"""
Enhanced API Models for ShopSphere
Request/Response schemas with validation
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class AgentType(str, Enum):
    """Available agent types"""
    BASIC = "basic"
    DEEP = "deep"
    ORCHESTRATOR = "orchestrator"


class QueryRequest(BaseModel):
    """User query request"""
    query: str = Field(..., min_length=1, max_length=500, description="User query")
    agent_id: AgentType = Field(default=AgentType.ORCHESTRATOR, description="Agent to use")
    session_id: Optional[str] = Field(None, description="Session ID for context")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @validator("query")
    def query_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()


class ToolCall(BaseModel):
    """Record of a tool execution"""
    tool_name: str
    arguments: Dict[str, Any]
    result: Any
    duration_ms: float


class QueryResponse(BaseModel):
    """Response to a user query"""
    query: str
    response: str
    agent_used: str
    session_id: str
    timestamp: datetime
    success: bool
    tools_called: List[ToolCall] = []
    metadata: Optional[Dict[str, Any]] = None
    safety_status: str = Field(default="safe", description="safe|unsafe|filtered")


class SafetyCheckResult(BaseModel):
    """Result of safety validation"""
    is_valid: bool
    reason: str
    severity: str = Field(default="info", description="info|warning|critical")
    details: Dict[str, Any] = {}


class Session(BaseModel):
    """Chat session"""
    session_id: str
    created_at: datetime
    last_activity: datetime
    agent_id: str = AgentType.ORCHESTRATOR
    message_count: int = 0
    metadata: Optional[Dict[str, Any]] = None


class SessionCreateRequest(BaseModel):
    """Request to create new session"""
    agent_id: AgentType = Field(default=AgentType.ORCHESTRATOR)
    metadata: Optional[Dict[str, Any]] = None


class Message(BaseModel):
    """Single message in conversation"""
    role: str = Field(..., description="user|assistant|system")
    content: str
    timestamp: datetime
    tools_used: List[str] = []
    metadata: Optional[Dict[str, Any]] = None


class Agent(BaseModel):
    """Agent metadata"""
    id: str
    name: str
    description: str
    tools: List[str]
    capabilities: List[str]
    model: str
    version: str


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = Field(description="healthy|degraded|unhealthy")
    version: str
    agents_available: List[str]
    groq_api_status: str = Field(default="unknown")
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    code: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime
