from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Optional
from enum import Enum
from models.base import MongoBaseModel, PyObjectId

class UserRole(str, Enum):
    PATIENT = "patient"
    DOCTOR = "doctor"
    ADMIN = "admin"

class User(MongoBaseModel):
    phone: str = Field(..., description="Phone number with country code")
    role: UserRole
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(BaseModel):
    phone: str
    role: UserRole
    name: Optional[str] = None
    email: Optional[EmailStr] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None

class UserResponse(BaseModel):
    id: str
    phone: str
    role: str
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: bool
    is_verified: bool

class UserInDB(BaseModel):
    """User object returned from authentication middleware"""
    id: PyObjectId
    phone: str
    role: str