from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from typing import Optional
from models.base import MongoBaseModel
import os

class OTPVerification(MongoBaseModel):
    phone: str
    otp_code: str  # This will be hashed
    attempts: int = 0
    is_verified: bool = False
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @classmethod
    def create_new(cls, phone: str, otp_code: str):
        expiry_minutes = int(os.getenv("OTP_EXPIRY_MINUTES", 10))
        return cls(
            phone=phone,
            otp_code=otp_code,
            expires_at=datetime.utcnow() + timedelta(minutes=expiry_minutes)
        )

class SendOTPRequest(BaseModel):
    phone: str

class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str
    role: str  # patient, doctor, admin
    name: Optional[str] = None

class OTPResponse(BaseModel):
    message: str
    phone: str

class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict