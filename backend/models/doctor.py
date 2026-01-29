from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from models.base import MongoBaseModel, PyObjectId

class Doctor(MongoBaseModel):
    user_id: PyObjectId
    qualification: str
    specialization: str
    medical_council_number: str
    experience_years: int
    languages: List[str] = Field(default_factory=list)
    bio: Optional[str] = None
    profile_image: Optional[str] = None  # base64
    certificates: List[str] = Field(default_factory=list)  # base64 images
    is_approved: bool = False
    approval_date: Optional[datetime] = None
    rating: float = 0.0
    total_consultations: int = 0
    is_online: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DoctorCreate(BaseModel):
    qualification: str
    specialization: str
    medical_council_number: str
    experience_years: int
    languages: List[str]
    bio: Optional[str] = None
    profile_image: Optional[str] = None
    certificates: Optional[List[str]] = None

class DoctorUpdate(BaseModel):
    qualification: Optional[str] = None
    specialization: Optional[str] = None
    experience_years: Optional[int] = None
    languages: Optional[List[str]] = None
    bio: Optional[str] = None
    profile_image: Optional[str] = None
    is_online: Optional[bool] = None

class DoctorPricing(MongoBaseModel):
    doctor_id: PyObjectId
    online_consultation_fee: float
    offline_consultation_fee: float
    follow_up_fee: float
    currency: str = "INR"
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class DoctorPricingUpdate(BaseModel):
    online_consultation_fee: Optional[float] = None
    offline_consultation_fee: Optional[float] = None
    follow_up_fee: Optional[float] = None

class DoctorResponse(BaseModel):
    id: str
    user_id: str
    name: str
    qualification: str
    specialization: str
    experience_years: int
    languages: List[str]
    bio: Optional[str] = None
    profile_image: Optional[str] = None
    is_approved: bool
    rating: float
    total_consultations: int
    is_online: bool
    pricing: Optional[dict] = None

# Additional models for router compatibility
class DoctorRegistration(BaseModel):
    name: str
    qualification: str
    medical_council_number: str
    specialization: str
    experience_years: int
    languages: List[str]
    bio: Optional[str] = None

class DoctorProfileUpdate(BaseModel):
    name: Optional[str] = None
    qualification: Optional[str] = None
    experience_years: Optional[int] = None
    languages: Optional[List[str]] = None
    bio: Optional[str] = None
    profile_image: Optional[str] = None

class DoctorPricing(BaseModel):
    online_consultation_fee: float
    offline_consultation_fee: float
    follow_up_fee: float

class DoctorAvailability(BaseModel):
    is_online: bool