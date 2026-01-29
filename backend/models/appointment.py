from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum
from models.base import MongoBaseModel, PyObjectId

class ConsultationType(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"

class AppointmentType(str, Enum):
    INSTANT = "instant"
    SCHEDULED = "scheduled"

class AppointmentStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Appointment(MongoBaseModel):
    patient_id: PyObjectId
    doctor_id: PyObjectId
    ai_session_id: Optional[PyObjectId] = None
    consultation_type: ConsultationType
    appointment_type: AppointmentType
    scheduled_time: Optional[datetime] = None
    status: AppointmentStatus = AppointmentStatus.PENDING
    payment_id: Optional[PyObjectId] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AppointmentCreate(BaseModel):
    doctor_id: str
    ai_session_id: Optional[str] = None
    consultation_type: ConsultationType
    appointment_type: AppointmentType
    scheduled_time: Optional[datetime] = None

class AppointmentResponse(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    doctor_name: str
    doctor_specialization: str
    ai_session_id: Optional[str] = None
    consultation_type: str
    appointment_type: str
    scheduled_time: Optional[datetime] = None
    status: str
    payment_id: Optional[str] = None
    created_at: datetime

# Additional models for router compatibility
class AppointmentCreate(BaseModel):
    doctor_id: str
    ai_session_id: Optional[str] = None
    type: str  # online or offline
    scheduled_time: Optional[datetime] = None
    notes: Optional[str] = None

class AppointmentUpdate(BaseModel):
    status: str