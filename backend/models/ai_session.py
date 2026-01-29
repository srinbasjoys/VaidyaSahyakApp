from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
from models.base import MongoBaseModel, PyObjectId

class UrgencyLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"

class SessionStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    EMERGENCY = "emergency"

class ChatMessage(BaseModel):
    role: str  # user or assistant
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AISession(MongoBaseModel):
    patient_id: PyObjectId
    messages: List[ChatMessage] = Field(default_factory=list)
    chief_complaint: Optional[str] = None
    symptoms: List[str] = Field(default_factory=list)
    duration: Optional[str] = None
    severity: Optional[str] = None
    red_flags: List[str] = Field(default_factory=list)
    urgency_level: Optional[UrgencyLevel] = None
    recommended_specialization: Optional[str] = None
    doctor_summary: Optional[str] = None
    status: SessionStatus = SessionStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

class ChatMessageInput(BaseModel):
    message: str

class AISessionResponse(BaseModel):
    id: str
    patient_id: str
    messages: List[Dict]
    chief_complaint: Optional[str] = None
    symptoms: List[str] = []
    urgency_level: Optional[str] = None
    recommended_specialization: Optional[str] = None
    doctor_summary: Optional[str] = None
    status: str
    created_at: datetime

class AISessionCreate(BaseModel):
    """Request model for creating a new AI session"""
    patient_id: Optional[str] = None

class AIMessage(BaseModel):
    """Message in AI triage conversation"""
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)