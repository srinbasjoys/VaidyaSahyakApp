from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from models.base import MongoBaseModel, PyObjectId

class Medicine(BaseModel):
    """Medicine details in prescription"""
    name: str
    dosage: str
    frequency: str  # e.g., "2 times a day", "Once daily"
    duration: str  # e.g., "7 days", "2 weeks"
    instructions: Optional[str] = None  # e.g., "Take after meals"

class Prescription(MongoBaseModel):
    """Prescription document"""
    consultation_id: PyObjectId
    patient_id: PyObjectId
    doctor_id: PyObjectId
    medicines: List[Medicine] = Field(default_factory=list)
    diagnosis: Optional[str] = None
    lab_tests: List[str] = Field(default_factory=list)
    follow_up_date: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PrescriptionCreate(BaseModel):
    """Request model for creating prescription"""
    consultation_id: str
    medicines: List[Medicine]
    diagnosis: Optional[str] = None
    lab_tests: List[str] = Field(default_factory=list)
    follow_up_date: Optional[datetime] = None
    notes: Optional[str] = None

class PrescriptionUpdate(BaseModel):
    """Request model for updating prescription"""
    medicines: Optional[List[Medicine]] = None
    diagnosis: Optional[str] = None
    lab_tests: Optional[List[str]] = None
    follow_up_date: Optional[datetime] = None
    notes: Optional[str] = None

class PrescriptionResponse(BaseModel):
    """Response model for prescription"""
    id: str
    consultation_id: str
    patient_id: str
    doctor_id: str
    medicines: List[Medicine]
    diagnosis: Optional[str] = None
    lab_tests: List[str] = []
    follow_up_date: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime
