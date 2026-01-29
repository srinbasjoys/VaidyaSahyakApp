from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging
from bson import ObjectId

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from services.webrtc_service import webrtc_service
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webrtc", tags=["WebRTC"])


class SessionJoin(BaseModel):
    consultation_id: str


@router.post("/session/create")
async def create_webrtc_session(
    session_data: SessionJoin,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Create a WebRTC session for video consultation."""
    try:
        # Get consultation
        consultation = await db.consultations.find_one({
            "_id": ObjectId(session_data.consultation_id)
        })
        
        if not consultation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consultation not found"
            )
        
        # Verify doctor
        if consultation["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This consultation is not assigned to you"
            )
        
        # Create WebRTC session
        session = await webrtc_service.create_session(
            consultation_id=session_data.consultation_id,
            patient_id=str(consultation["patient_id"]),
            doctor_id=str(current_user.id)
        )
        
        logger.info(f"WebRTC session created: session_id={session['session_id']}, consultation_id={session_data.consultation_id}")
        
        return {
            "success": True,
            "session": session
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating WebRTC session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create WebRTC session"
        )


@router.get("/session/{session_id}")
async def get_webrtc_session(
    session_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get WebRTC session details."""
    try:
        session = webrtc_service.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify participant
        user_id_str = str(current_user.id)
        if user_id_str not in [session["patient_id"], session["doctor_id"]]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a participant in this session"
            )
        
        return {
            "success": True,
            "session": session
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching WebRTC session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch WebRTC session"
        )


@router.post("/session/{session_id}/join")
async def join_webrtc_session(
    session_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Join a WebRTC session."""
    try:
        session = webrtc_service.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Verify participant
        user_id_str = str(current_user.id)
        if user_id_str not in [session["patient_id"], session["doctor_id"]]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to join this session"
            )
        
        # Add participant
        webrtc_service.add_participant(session_id, user_id_str)
        
        logger.info(f"User joined WebRTC session: session_id={session_id}, user_id={user_id_str}")
        
        return {
            "success": True,
            "message": "Joined session successfully",
            "session": webrtc_service.get_session(session_id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error joining WebRTC session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to join session"
        )


@router.post("/session/{session_id}/leave")
async def leave_webrtc_session(
    session_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Leave a WebRTC session."""
    try:
        session = webrtc_service.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Remove participant
        user_id_str = str(current_user.id)
        webrtc_service.remove_participant(session_id, user_id_str)
        
        logger.info(f"User left WebRTC session: session_id={session_id}, user_id={user_id_str}")
        
        return {
            "success": True,
            "message": "Left session successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error leaving WebRTC session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to leave session"
        )


@router.get("/ice-servers")
async def get_ice_servers(
    current_user: UserInDB = Depends(get_current_user)
):
    """Get ICE servers configuration for WebRTC."""
    try:
        ice_servers = webrtc_service.get_ice_servers()
        
        return {
            "success": True,
            "ice_servers": ice_servers
        }
        
    except Exception as e:
        logger.error(f"Error fetching ICE servers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch ICE servers"
        )
