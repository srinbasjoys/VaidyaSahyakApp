from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
from models.base import MongoBaseModel, PyObjectId

class PatientLedger(MongoBaseModel):
    """Immutable ledger entry for patient interaction."""
    consultation_id: PyObjectId
    patient_id: PyObjectId
    ai_session_data: Dict[str, Any]  # Full AI conversation
    symptoms_reported: list
    chief_complaint: str
    patient_inputs: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    is_anonymized: bool = False

    class Config:
        # This collection should have write-once semantics
        # In production, use MongoDB's write concern for extra safety
        pass

class DoctorLedger(MongoBaseModel):
    """Immutable ledger entry for doctor's actions."""
    consultation_id: PyObjectId
    doctor_id: PyObjectId
    diagnosis: Optional[str] = None
    clinical_notes: Optional[str] = None
    prescription_data: Optional[Dict[str, Any]] = None
    follow_up_instructions: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    is_anonymized: bool = False

    class Config:
        # This collection should have write-once semantics
        pass

class LedgerResponse(BaseModel):
    id: str
    consultation_id: str
    timestamp: datetime
    is_anonymized: bool
    # Sensitive data excluded from response