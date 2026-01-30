from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import logging
from bson import ObjectId

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from models.appointment import AppointmentCreate, AppointmentUpdate
from utils.serialization import serialize_doc, serialize_docs, serialize_objectid
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/appointment", tags=["Appointment"])


@router.post("/book")
async def book_appointment(
    appointment_data: AppointmentCreate,
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Book an appointment with a doctor."""
    try:
        # Verify doctor exists and is approved
        doctor = await db.doctors.find_one({
            "user_id": ObjectId(appointment_data.doctor_id)
        })
        
        if not doctor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor not found"
            )
        
        if not doctor.get("is_approved"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Doctor is not approved yet"
            )
        
        # Get doctor pricing
        pricing = await db.doctor_pricing.find_one({
            "doctor_id": ObjectId(appointment_data.doctor_id)
        })
        
        if not pricing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Doctor pricing not set"
            )
        
        # Determine consultation fee
        if appointment_data.type == "online":
            consultation_fee = pricing.get("online_consultation_fee", 0)
        else:
            consultation_fee = pricing.get("offline_consultation_fee", 0)
        
        if consultation_fee <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Doctor has not set {appointment_data.type} consultation fee"
            )
        
        # Get AI session if provided
        ai_summary = None
        if appointment_data.ai_session_id:
            ai_session = await db.ai_sessions.find_one({
                "_id": ObjectId(appointment_data.ai_session_id),
                "patient_id": current_user.id
            })
            
            if ai_session:
                ai_summary = {
                    "chief_complaint": ai_session.get("chief_complaint"),
                    "symptoms": ai_session.get("symptoms"),
                    "urgency_level": ai_session.get("urgency_level"),
                    "ai_summary": ai_session.get("ai_summary")
                }
        
        # Create appointment
        appointment = {
            "patient_id": current_user.id,
            "doctor_id": ObjectId(appointment_data.doctor_id),
            "type": appointment_data.type,
            "scheduled_time": appointment_data.scheduled_time if appointment_data.scheduled_time else datetime.utcnow(),
            "consultation_fee": consultation_fee,
            "status": "pending_payment",
            "ai_session_id": ObjectId(appointment_data.ai_session_id) if appointment_data.ai_session_id else None,
            "ai_summary": ai_summary,
            "notes": appointment_data.notes,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.appointments.insert_one(appointment)
        appointment_id = str(result.inserted_id)
        
        logger.info(f"Appointment booked: appointment_id={appointment_id}, patient_id={current_user.id}, doctor_id={appointment_data.doctor_id}")
        
        return {
            "success": True,
            "appointment_id": appointment_id,
            "consultation_fee": consultation_fee,
            "message": "Appointment created. Please proceed with payment."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error booking appointment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to book appointment"
        )


@router.get("/{appointment_id}")
async def get_appointment(
    appointment_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get appointment details."""
    try:
        appointment = await db.appointments.find_one({
            "_id": ObjectId(appointment_id)
        })
        
        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        # Check access - patient or doctor
        if current_user.role == "patient" and appointment["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if current_user.role == "doctor" and appointment["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get patient details
        patient = await db.patients.find_one({"user_id": appointment["patient_id"]})
        patient_user = await db.users.find_one({"_id": appointment["patient_id"]})
        
        # Get doctor details
        doctor = await db.doctors.find_one({"user_id": appointment["doctor_id"]})
        
        appointment["id"] = str(appointment.pop("_id"))
        appointment["patient_id"] = str(appointment["patient_id"])
        appointment["doctor_id"] = str(appointment["doctor_id"])
        
        if appointment.get("ai_session_id"):
            appointment["ai_session_id"] = str(appointment["ai_session_id"])
        
        appointment["patient_info"] = {
            "name": patient.get("name") if patient else "Unknown",
            "age": patient.get("age") if patient else None,
            "gender": patient.get("gender") if patient else None,
            "phone": patient_user.get("phone") if patient_user else None
        }
        
        appointment["doctor_info"] = {
            "name": doctor.get("name") if doctor else "Unknown",
            "specialization": doctor.get("specialization") if doctor else None,
            "qualification": doctor.get("qualification") if doctor else None
        }
        
        return {
            "success": True,
            "appointment": appointment
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching appointment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch appointment"
        )


@router.get("/list/my-appointments")
async def list_my_appointments(
    status_filter: Optional[str] = None,
    current_user: UserInDB = Depends(get_current_user)
):
    """List appointments for current user."""
    try:
        query = {}
        
        if current_user.role == "patient":
            query["patient_id"] = current_user.id
        elif current_user.role == "doctor":
            query["doctor_id"] = current_user.id
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only patients and doctors can view appointments"
            )
        
        if status_filter:
            query["status"] = status_filter
        
        appointments = await db.appointments.find(query).sort(
            "scheduled_time", -1
        ).to_list(length=100)
        
        result = []
        for appointment in appointments:
            # Get patient details
            patient = await db.patients.find_one({"user_id": appointment["patient_id"]})
            
            # Get doctor details
            doctor = await db.doctors.find_one({"user_id": appointment["doctor_id"]})
            
            appointment["id"] = str(appointment.pop("_id"))
            appointment["patient_id"] = str(appointment["patient_id"])
            appointment["doctor_id"] = str(appointment["doctor_id"])
            
            if appointment.get("ai_session_id"):
                appointment["ai_session_id"] = str(appointment["ai_session_id"])
            
            appointment["patient_name"] = patient.get("name") if patient else "Unknown"
            appointment["doctor_name"] = doctor.get("name") if doctor else "Unknown"
            appointment["specialization"] = doctor.get("specialization") if doctor else None
            
            result.append(appointment)
        
        return {
            "success": True,
            "appointments": result,
            "total": len(result)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing appointments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list appointments"
        )


@router.put("/{appointment_id}/cancel")
async def cancel_appointment(
    appointment_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Cancel an appointment."""
    try:
        appointment = await db.appointments.find_one({
            "_id": ObjectId(appointment_id)
        })
        
        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        # Check access
        if current_user.role == "patient" and appointment["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if current_user.role == "doctor" and appointment["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Cannot cancel completed appointments
        if appointment["status"] in ["completed", "cancelled"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel {appointment['status']} appointment"
            )
        
        # Update appointment status
        await db.appointments.update_one(
            {"_id": ObjectId(appointment_id)},
            {"$set": {
                "status": "cancelled",
                "cancelled_by": current_user.role,
                "cancelled_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }}
        )
        
        logger.info(f"Appointment cancelled: appointment_id={appointment_id}, cancelled_by={current_user.role}")
        
        return {
            "success": True,
            "message": "Appointment cancelled successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling appointment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel appointment"
        )


@router.put("/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: str,
    status_update: AppointmentUpdate,
    current_user: UserInDB = Depends(get_current_user)
):
    """Update appointment status (internal use)."""
    try:
        appointment = await db.appointments.find_one({
            "_id": ObjectId(appointment_id)
        })
        
        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        # Update status
        await db.appointments.update_one(
            {"_id": ObjectId(appointment_id)},
            {"$set": {
                "status": status_update.status,
                "updated_at": datetime.utcnow()
            }}
        )
        
        logger.info(f"Appointment status updated: appointment_id={appointment_id}, status={status_update.status}")
        
        return {
            "success": True,
            "message": "Appointment status updated"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating appointment status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update appointment status"
        )
