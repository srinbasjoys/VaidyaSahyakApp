from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum
from models.base import MongoBaseModel, PyObjectId

class ConsultationStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class Consultation(MongoBaseModel):
    appointment_id: PyObjectId
    patient_id: PyObjectId
    doctor_id: PyObjectId
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    consultation_notes: Optional[str] = None
    prescription_id: Optional[PyObjectId] = None
    status: ConsultationStatus = ConsultationStatus.IN_PROGRESS
    video_session_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ConsultationCreate(BaseModel):
    appointment_id: str

class ConsultationUpdate(BaseModel):
    consultation_notes: Optional[str] = None
    status: Optional[ConsultationStatus] = None

class ConsultationResponse(BaseModel):
    id: str
    appointment_id: str
    patient_id: str
    patient_name: str
    doctor_id: str
    doctor_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    consultation_notes: Optional[str] = None
    prescription_id: Optional[str] = None
    status: str
    ai_summary: Optional[dict] = None

# Additional models for router compatibility
class ConsultationNotes(BaseModel):
    diagnosis: Optional[str] = None
    notes: Optional[str] = None

class Medicine(BaseModel):
    name: str
    dosage: str
    frequency: str
    duration: str
    instructions: Optional[str] = None

class Prescription(MongoBaseModel):
    consultation_id: PyObjectId
    patient_id: PyObjectId
    doctor_id: PyObjectId
    medicines: List[Medicine] = Field(default_factory=list)
    diagnosis: Optional[str] = None
    notes: Optional[str] = None
    pdf_base64: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PrescriptionCreate(BaseModel):
    consultation_id: str
    medicines: List[Medicine]
    diagnosis: Optional[str] = None
    notes: Optional[str] = None

class PrescriptionResponse(BaseModel):
    id: str
    consultation_id: str
    patient_id: str
    patient_name: str
    doctor_id: str
    doctor_name: str
    doctor_qualification: str
    medicines: List[Medicine]
    diagnosis: Optional[str] = None
    notes: Optional[str] = None
    pdf_base64: Optional[str] = None
    created_at: datetime