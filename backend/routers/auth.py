from fastapi import APIRouter, HTTPException, Depends
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
from bson import ObjectId
import os

from models.auth import SendOTPRequest, VerifyOTPRequest, OTPResponse, AuthResponse, OTPVerification
from models.user import User, UserRole
from models.patient import Patient
from models.doctor import Doctor
from utils.security import generate_otp, hash_otp, create_access_token, create_refresh_token, decode_token
from utils.validation import validate_indian_phone, normalize_phone
from services.twilio_service import twilio_service
from middleware.rate_limit import check_otp_rate_limit
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Database will be injected via dependency
from server import db

@router.post("/send-otp", response_model=OTPResponse)
async def send_otp(request: SendOTPRequest):
    """
    Send OTP to phone number.
    Rate limited: 3 requests per 10 minutes per phone.
    """
    try:
        # Validate phone number
        if not validate_indian_phone(request.phone):
            raise HTTPException(status_code=400, detail="Invalid Indian phone number format")
        
        # Normalize phone number
        phone = normalize_phone(request.phone)
        
        # Check rate limit
        await check_otp_rate_limit(phone)
        
        # Generate OTP
        otp = generate_otp()
        hashed_otp = hash_otp(otp)
        
        # Delete any existing OTP for this phone
        await db.otp_verifications.delete_many({"phone": phone})
        
        # Create OTP verification record
        otp_record = OTPVerification.create_new(phone, hashed_otp)
        await db.otp_verifications.insert_one(otp_record.dict(by_alias=True, exclude={"id"}))
        
        # Send OTP via Twilio
        sent = await twilio_service.send_otp(phone, otp)
        
        if not sent:
            raise HTTPException(status_code=500, detail="Failed to send OTP")
        
        logger.info(f"OTP sent to {phone}")
        
        return OTPResponse(
            message="OTP sent successfully",
            phone=phone
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in send_otp: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/verify-otp", response_model=AuthResponse)
async def verify_otp(request: VerifyOTPRequest):
    """
    Verify OTP and authenticate user.
    Creates new user if doesn't exist (registration + login in one step).
    Returns JWT tokens.
    """
    try:
        # Validate phone number
        if not validate_indian_phone(request.phone):
            raise HTTPException(status_code=400, detail="Invalid phone number format")
        
        # Normalize phone number
        phone = normalize_phone(request.phone)
        
        # Validate role
        if request.role not in ["patient", "doctor", "admin"]:
            raise HTTPException(status_code=400, detail="Invalid role")
        
        # Find OTP record
        otp_record = await db.otp_verifications.find_one({"phone": phone})
        
        if not otp_record:
            raise HTTPException(status_code=400, detail="No OTP request found. Please request OTP first.")
        
        # Check if OTP expired
        if datetime.utcnow() > otp_record["expires_at"]:
            await db.otp_verifications.delete_one({"_id": otp_record["_id"]})
            raise HTTPException(status_code=400, detail="OTP expired. Please request a new one.")
        
        # Check attempts
        max_attempts = int(os.getenv("MAX_OTP_ATTEMPTS", 3))
        if otp_record["attempts"] >= max_attempts:
            await db.otp_verifications.delete_one({"_id": otp_record["_id"]})
            raise HTTPException(status_code=400, detail="Too many invalid attempts. Please request a new OTP.")
        
        # Verify OTP
        hashed_input_otp = hash_otp(request.otp)
        
        if hashed_input_otp != otp_record["otp_code"]:
            # Increment attempts
            await db.otp_verifications.update_one(
                {"_id": otp_record["_id"]},
                {"$inc": {"attempts": 1}}
            )
            raise HTTPException(status_code=400, detail="Invalid OTP")
        
        # OTP verified successfully
        await db.otp_verifications.update_one(
            {"_id": otp_record["_id"]},
            {"$set": {"is_verified": True}}
        )
        
        # Check if user exists
        user = await db.users.find_one({"phone": phone})
        
        if user:
            user_id = str(user["_id"])
            user_role = user["role"]
            user_name = user.get("name", "")
            
            # Update last login
            await db.users.update_one(
                {"_id": user["_id"]},
                {"$set": {"updated_at": datetime.utcnow()}}
            )
        else:
            # Create new user
            new_user = User(
                phone=phone,
                role=UserRole(request.role),
                name=request.name,
                is_verified=True
            )
            
            result = await db.users.insert_one(new_user.dict(by_alias=True, exclude={"id"}))
            user_id = str(result.inserted_id)
            user_role = request.role
            user_name = request.name or ""
            
            # Create role-specific profile
            if request.role == "patient":
                patient = Patient(user_id=result.inserted_id)
                await db.patients.insert_one(patient.dict(by_alias=True, exclude={"id"}))
            elif request.role == "doctor":
                # Doctor profile will be created during registration process
                pass
            
            logger.info(f"New user created: {user_id} with role {user_role}")
        
        # Generate JWT tokens
        token_data = {
            "user_id": user_id,
            "role": user_role,
            "phone": phone
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        # Delete OTP record (one-time use)
        await db.otp_verifications.delete_one({"_id": otp_record["_id"]})
        
        logger.info(f"User authenticated: {user_id}")
        
        return AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user={
                "id": user_id,
                "phone": phone,
                "role": user_role,
                "name": user_name
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in verify_otp: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/refresh", response_model=dict)
async def refresh_token(refresh_token: str):
    """
    Refresh access token using refresh token.
    """
    try:
        # Decode refresh token
        payload = decode_token(refresh_token)
        
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        
        # Generate new access token
        token_data = {
            "user_id": payload["user_id"],
            "role": payload["role"],
            "phone": payload["phone"]
        }
        
        new_access_token = create_access_token(token_data)
        
        return {
            "access_token": new_access_token,
            "token_type": "bearer"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in refresh_token: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/logout")
async def logout():
    """
    Logout user.
    In production, implement token blacklisting with Redis.
    """
    return {"message": "Logged out successfully"}
