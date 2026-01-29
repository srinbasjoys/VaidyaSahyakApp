from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging
from bson import ObjectId
import json

from middleware.auth import get_current_user, require_role
from middleware.rate_limit import rate_limit
from models.user import UserInDB
from models.ai_session import AISessionCreate, AIMessage
from services.groq_service import groq_service
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ai", tags=["AI Triage"])

# Emergency keywords detection
EMERGENCY_KEYWORDS = [
    "chest pain", "sweating", "breathing difficulty", "seizure",
    "paralysis", "unconscious", "heavy bleeding", "pregnancy bleeding",
    "severe bleeding", "can't breathe", "heart attack", "stroke"
]


class ChatRequest(BaseModel):
    session_id: str
    message: str


class EmergencyAlert(BaseModel):
    symptoms: str
    location: Optional[str] = None


@router.post("/start-session")
@rate_limit(max_requests=10, window_seconds=60)
async def start_ai_session(
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Start a new AI triage session."""
    try:
        # Check if there's an active session
        active_session = await db.ai_sessions.find_one({
            "patient_id": current_user.id,
            "status": "active"
        })
        
        if active_session:
            # Return existing session
            active_session["id"] = str(active_session.pop("_id"))
            return {
                "success": True,
                "session": active_session,
                "message": "Resuming existing session"
            }
        
        # Create new session
        session_data = {
            "patient_id": current_user.id,
            "status": "active",
            "messages": [],
            "chief_complaint": None,
            "symptoms": [],
            "urgency_level": None,
            "recommended_specialization": None,
            "ai_summary": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.ai_sessions.insert_one(session_data)
        session_id = str(result.inserted_id)
        
        # Get initial greeting from AI
        greeting = await groq_service.get_initial_greeting()
        
        # Add AI greeting to messages
        await db.ai_sessions.update_one(
            {"_id": result.inserted_id},
            {"$push": {"messages": {
                "role": "assistant",
                "content": greeting,
                "timestamp": datetime.utcnow()
            }}}
        )
        
        # Add to patient ledger
        await db.patient_ledger.insert_one({
            "patient_id": current_user.id,
            "consultation_id": None,
            "session_id": result.inserted_id,
            "event_type": "ai_session_started",
            "data": {"greeting": greeting},
            "timestamp": datetime.utcnow()
        })
        
        logger.info(f"AI session started: session_id={session_id}, patient_id={current_user.id}")
        
        return {
            "success": True,
            "session_id": session_id,
            "greeting": greeting,
            "disclaimer": "AI does not diagnose. Please consult a qualified doctor for medical advice."
        }
        
    except Exception as e:
        logger.error(f"Error starting AI session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start AI session"
        )


@router.post("/chat")
@rate_limit(max_requests=30, window_seconds=60)
async def chat_with_ai(
    chat_request: ChatRequest,
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Chat with AI triage assistant."""
    try:
        # Get session
        session = await db.ai_sessions.find_one({
            "_id": ObjectId(chat_request.session_id),
            "patient_id": current_user.id
        })
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        if session.get("status") != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session is not active"
            )
        
        # Check for emergency keywords
        message_lower = chat_request.message.lower()
        is_emergency = any(keyword in message_lower for keyword in EMERGENCY_KEYWORDS)
        
        if is_emergency:
            # Mark as emergency and end session
            await db.ai_sessions.update_one(
                {"_id": ObjectId(chat_request.session_id)},
                {"$set": {
                    "status": "emergency",
                    "urgency_level": "emergency",
                    "updated_at": datetime.utcnow()
                }}
            )
            
            emergency_response = {
                "role": "assistant",
                "content": "⚠️ This appears to be a medical emergency. Please call emergency services (108/102) immediately or visit the nearest hospital. Do not wait.",
                "is_emergency": True,
                "timestamp": datetime.utcnow()
            }
            
            await db.ai_sessions.update_one(
                {"_id": ObjectId(chat_request.session_id)},
                {"$push": {"messages": emergency_response}}
            )
            
            logger.warning(f"Emergency detected in session: {chat_request.session_id}")
            
            return {
                "success": True,
                "response": emergency_response["content"],
                "is_emergency": True,
                "session_ended": True
            }
        
        # Add user message to session
        user_message = {
            "role": "user",
            "content": chat_request.message,
            "timestamp": datetime.utcnow()
        }
        
        await db.ai_sessions.update_one(
            {"_id": ObjectId(chat_request.session_id)},
            {
                "$push": {"messages": user_message},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        
        # Get AI response
        conversation_history = session.get("messages", []) + [user_message]
        ai_response = await groq_service.get_triage_response(
            message=chat_request.message,
            conversation_history=conversation_history
        )
        
        # Add AI response to session
        ai_message = {
            "role": "assistant",
            "content": ai_response.get("response"),
            "timestamp": datetime.utcnow()
        }
        
        await db.ai_sessions.update_one(
            {"_id": ObjectId(chat_request.session_id)},
            {"$push": {"messages": ai_message}}
        )
        
        # Update session data if AI provides analysis
        if ai_response.get("analysis"):
            analysis = ai_response["analysis"]
            update_fields = {"updated_at": datetime.utcnow()}
            
            if analysis.get("chief_complaint"):
                update_fields["chief_complaint"] = analysis["chief_complaint"]
            
            if analysis.get("symptoms"):
                update_fields["symptoms"] = analysis["symptoms"]
            
            if analysis.get("urgency_level"):
                update_fields["urgency_level"] = analysis["urgency_level"]
            
            if analysis.get("recommended_specialization"):
                update_fields["recommended_specialization"] = analysis["recommended_specialization"]
            
            if analysis.get("should_end_session"):
                update_fields["status"] = "completed"
                update_fields["ai_summary"] = analysis.get("summary")
            
            await db.ai_sessions.update_one(
                {"_id": ObjectId(chat_request.session_id)},
                {"$set": update_fields}
            )
        
        # Add to patient ledger
        await db.patient_ledger.insert_one({
            "patient_id": current_user.id,
            "session_id": ObjectId(chat_request.session_id),
            "consultation_id": None,
            "event_type": "ai_chat_message",
            "data": {
                "user_message": chat_request.message,
                "ai_response": ai_response.get("response")
            },
            "timestamp": datetime.utcnow()
        })
        
        return {
            "success": True,
            "response": ai_response.get("response"),
            "is_emergency": False,
            "session_ended": ai_response.get("analysis", {}).get("should_end_session", False),
            "recommended_specialization": ai_response.get("analysis", {}).get("recommended_specialization")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in AI chat: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat message"
        )


@router.get("/session/{session_id}")
async def get_ai_session(
    session_id: str,
    current_user: UserInDB = Depends(require_role(["patient", "doctor"]))
):
    """Get AI session details."""
    try:
        session = await db.ai_sessions.find_one({
            "_id": ObjectId(session_id)
        })
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Patients can only see their own sessions
        # Doctors can see sessions for their appointments
        if current_user.role == "patient" and session["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        session["id"] = str(session.pop("_id"))
        session["patient_id"] = str(session["patient_id"])
        
        return {
            "success": True,
            "session": session
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching AI session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch session"
        )


@router.post("/emergency")
@rate_limit(max_requests=5, window_seconds=60)
async def report_emergency(
    alert: EmergencyAlert,
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Report a medical emergency."""
    try:
        # Log emergency
        emergency_data = {
            "patient_id": current_user.id,
            "symptoms": alert.symptoms,
            "location": alert.location,
            "timestamp": datetime.utcnow(),
            "handled": False
        }
        
        await db.emergency_logs.insert_one(emergency_data)
        
        # Add to patient ledger
        await db.patient_ledger.insert_one({
            "patient_id": current_user.id,
            "consultation_id": None,
            "event_type": "emergency_reported",
            "data": emergency_data,
            "timestamp": datetime.utcnow()
        })
        
        logger.warning(f"Emergency reported: patient_id={current_user.id}")
        
        return {
            "success": True,
            "message": "Emergency reported. Please call 108/102 or visit the nearest hospital immediately.",
            "emergency_numbers": ["108", "102"]
        }
        
    except Exception as e:
        logger.error(f"Error reporting emergency: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to report emergency"
        )
