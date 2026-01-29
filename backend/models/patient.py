from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum
from models.base import MongoBaseModel, PyObjectId

class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class Patient(MongoBaseModel):
    user_id: PyObjectId
    age: Optional[int] = None
    gender: Optional[Gender] = None
    abha_id: Optional[str] = None
    medical_history: List[str] = Field(default_factory=list)
    allergies: List[str] = Field(default_factory=list)
    current_medications: List[str] = Field(default_factory=list)
    profile_image: Optional[str] = None  # base64
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PatientCreate(BaseModel):
    age: Optional[int] = None
    gender: Optional[Gender] = None
    abha_id: Optional[str] = None

class PatientUpdate(BaseModel):
    age: Optional[int] = None
    gender: Optional[Gender] = None
    abha_id: Optional[str] = None
    medical_history: Optional[List[str]] = None
    allergies: Optional[List[str]] = None
    current_medications: Optional[List[str]] = None
    profile_image: Optional[str] = None

class PatientResponse(BaseModel):
    id: str
    user_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    abha_id: Optional[str] = None
    medical_history: List[str] = []
    allergies: List[str] = []
    current_medications: List[str] = []
    profile_image: Optional[str] = None

# Aliases for router compatibility
PatientProfile = Patient
PatientProfileUpdate = PatientUpdate