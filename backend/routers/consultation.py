from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import logging
from bson import ObjectId

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from models.consultation import ConsultationCreate, ConsultationNotes
from services.webrtc_service import webrtc_service
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/consultation", tags=["Consultation"])


@router.post("/start")
async def start_consultation(
    consultation_data: ConsultationCreate,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Start a consultation."""
    try:
        # Get appointment
        appointment = await db.appointments.find_one({
            "_id": ObjectId(consultation_data.appointment_id)
        })
        
        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        # Verify doctor
        if appointment["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This appointment is not assigned to you"
            )
        
        # Check if already has consultation
        existing = await db.consultations.find_one({
            "appointment_id": appointment["_id"]
        })
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Consultation already exists for this appointment"
            )
        
        # Create consultation
        consultation = {
            "appointment_id": appointment["_id"],
            "patient_id": appointment["patient_id"],
            "doctor_id": current_user.id,
            "type": appointment["type"],
            "status": "in_progress",
            "start_time": datetime.utcnow(),
            "end_time": None,
            "chief_complaint": appointment.get("ai_summary", {}).get("chief_complaint"),
            "diagnosis": None,
            "notes": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.consultations.insert_one(consultation)
        consultation_id = str(result.inserted_id)
        
        # Update appointment status
        await db.appointments.update_one(
            {"_id": appointment["_id"]},
            {"$set": {
                "status": "in_progress",
                "updated_at": datetime.utcnow()
            }}
        )
        
        # Create WebRTC session for video call
        webrtc_session = None
        if appointment["type"] == "online":
            webrtc_session = await webrtc_service.create_session(
                consultation_id=consultation_id,
                patient_id=str(appointment["patient_id"]),
                doctor_id=str(current_user.id)
            )
        
        # Add to doctor ledger
        await db.doctor_ledger.insert_one({
            "doctor_id": current_user.id,
            "consultation_id": result.inserted_id,
            "event_type": "consultation_started",
            "data": {
                "appointment_id": str(appointment["_id"]),
                "type": appointment["type"]
            },
            "timestamp": datetime.utcnow()
        })
        
        logger.info(f"Consultation started: consultation_id={consultation_id}, doctor_id={current_user.id}")
        
        return {
            "success": True,
            "consultation_id": consultation_id,
            "webrtc_session": webrtc_session,
            "ai_summary": appointment.get("ai_summary"),
            "message": "Consultation started"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting consultation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start consultation"
        )


@router.put("/{consultation_id}/end")
async def end_consultation(
    consultation_id: str,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """End a consultation."""
    try:
        consultation = await db.consultations.find_one({
            "_id": ObjectId(consultation_id)
        })
        
        if not consultation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consultation not found"
            )
        
        if consultation["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if consultation["status"] == "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Consultation already completed"
            )
        
        # Update consultation
        await db.consultations.update_one(
            {"_id": ObjectId(consultation_id)},
            {"$set": {
                "status": "completed",
                "end_time": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }}
        )
        
        # Update appointment status
        await db.appointments.update_one(
            {"_id": consultation["appointment_id"]},
            {"$set": {
                "status": "completed",
                "updated_at": datetime.utcnow()
            }}
        )
        
        # Update doctor stats
        await db.doctors.update_one(
            {"user_id": current_user.id},
            {"$inc": {"total_consultations": 1}}
        )
        
        # Add to doctor ledger
        await db.doctor_ledger.insert_one({
            "doctor_id": current_user.id,
            "consultation_id": ObjectId(consultation_id),
            "event_type": "consultation_completed",
            "data": {
                "duration_minutes": (datetime.utcnow() - consultation["start_time"]).total_seconds() / 60
            },
            "timestamp": datetime.utcnow()
        })
        
        logger.info(f"Consultation ended: consultation_id={consultation_id}")
        
        return {
            "success": True,
            "message": "Consultation completed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ending consultation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to end consultation"
        )


@router.post("/{consultation_id}/notes")
async def add_consultation_notes(
    consultation_id: str,
    notes_data: ConsultationNotes,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Add notes to consultation."""
    try:
        consultation = await db.consultations.find_one({
            "_id": ObjectId(consultation_id)
        })
        
        if not consultation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consultation not found"
            )
        
        if consultation["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Update consultation with notes
        update_data = {
            "updated_at": datetime.utcnow()
        }
        
        if notes_data.diagnosis:
            update_data["diagnosis"] = notes_data.diagnosis
        
        if notes_data.notes:
            update_data["notes"] = notes_data.notes
        
        await db.consultations.update_one(
            {"_id": ObjectId(consultation_id)},
            {"$set": update_data}
        )
        
        # Add to doctor ledger
        await db.doctor_ledger.insert_one({
            "doctor_id": current_user.id,
            "consultation_id": ObjectId(consultation_id),
            "event_type": "consultation_notes_added",
            "data": {
                "diagnosis": notes_data.diagnosis,
                "notes": notes_data.notes
            },
            "timestamp": datetime.utcnow()
        })
        
        logger.info(f"Consultation notes added: consultation_id={consultation_id}")
        
        return {
            "success": True,
            "message": "Notes saved successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding consultation notes: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add notes"
        )


@router.get("/{consultation_id}")
async def get_consultation(
    consultation_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get consultation details."""
    try:
        consultation = await db.consultations.find_one({
            "_id": ObjectId(consultation_id)
        })
        
        if not consultation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consultation not found"
            )
        
        # Check access
        if current_user.role == "patient" and consultation["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if current_user.role == "doctor" and consultation["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get appointment details
        appointment = await db.appointments.find_one({"_id": consultation["appointment_id"]})
        
        # Get patient details
        patient = await db.patients.find_one({"user_id": consultation["patient_id"]})
        
        # Get doctor details
        doctor = await db.doctors.find_one({"user_id": consultation["doctor_id"]})
        
        # Get prescription if exists
        prescription = await db.prescriptions.find_one({"consultation_id": consultation["_id"]})
        
        consultation["id"] = str(consultation.pop("_id"))
        consultation["appointment_id"] = str(consultation["appointment_id"])
        consultation["patient_id"] = str(consultation["patient_id"])
        consultation["doctor_id"] = str(consultation["doctor_id"])
        
        consultation["patient_info"] = {
            "name": patient.get("name") if patient else "Unknown",
            "age": patient.get("age") if patient else None,
            "gender": patient.get("gender") if patient else None
        }
        
        consultation["doctor_info"] = {
            "name": doctor.get("name") if doctor else "Unknown",
            "specialization": doctor.get("specialization") if doctor else None
        }
        
        consultation["has_prescription"] = prescription is not None
        
        if appointment:
            consultation["ai_summary"] = appointment.get("ai_summary")
        
        return {
            "success": True,
            "consultation": consultation
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching consultation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch consultation"
        )
