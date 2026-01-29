from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, List
from utils.security import decode_token
from motor.motor_asyncio import AsyncIOMotorClient
from models.user import UserInDB
import os
from bson import ObjectId

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)) -> UserInDB:
    """Get current authenticated user from JWT token."""
    token = credentials.credentials
    payload = decode_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type")
    
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    return UserInDB(
        id=ObjectId(user_id),
        role=payload.get("role"),
        phone=payload.get("phone")
    )

def require_role(required_roles: List[str]):
    """Dependency to require specific role(s)."""
    async def role_checker(current_user: UserInDB = Depends(get_current_user)) -> UserInDB:
        if current_user.role not in required_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return role_checker

async def get_patient_user(current_user: dict = Depends(get_current_user)):
    """Require patient role."""
    if current_user.get("role") != "patient":
        raise HTTPException(status_code=403, detail="Patient access required")
    return current_user

async def get_doctor_user(current_user: dict = Depends(get_current_user)):
    """Require doctor role."""
    if current_user.get("role") != "doctor":
        raise HTTPException(status_code=403, detail="Doctor access required")
    return current_user

async def get_admin_user(current_user: dict = Depends(get_current_user)):
    """Require admin role."""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user