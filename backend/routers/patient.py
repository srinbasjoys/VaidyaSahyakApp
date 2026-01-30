from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import logging
import os

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from models.patient import PatientProfile, PatientProfileUpdate
from utils.serialization import serialize_doc, serialize_docs, serialize_objectid
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/patient", tags=["Patient"])


@router.get("/profile")
async def get_patient_profile(
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Get patient profile."""
    try:
        patient = await db.patients.find_one({"user_id": current_user.id})
        
        if not patient:
            # Create default patient profile if not exists
            patient_data = {
                "user_id": current_user.id,
                "name": "",
                "age": None,
                "gender": None,
                "abha_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            result = await db.patients.insert_one(patient_data)
            patient = await db.patients.find_one({"_id": result.inserted_id})
        
        # Serialize all ObjectId fields
        patient = serialize_doc(patient)
        
        return {
            "success": True,
            "patient": patient
        }
        
    except Exception as e:
        logger.error(f"Error fetching patient profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch profile"
        )


@router.put("/profile")
async def update_patient_profile(
    profile_data: PatientProfileUpdate,
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Update patient profile."""
    try:
        update_data = profile_data.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()
        
        result = await db.patients.update_one(
            {"user_id": current_user.id},
            {"$set": update_data},
            upsert=True
        )
        
        # Fetch updated profile
        patient = await db.patients.find_one({"user_id": current_user.id})
        
        # Serialize all ObjectId fields
        patient = serialize_doc(patient)
        
        logger.info(f"Patient profile updated: user_id={current_user.id}")
        
        return {
            "success": True,
            "message": "Profile updated successfully",
            "patient": patient
        }
        
    except Exception as e:
        logger.error(f"Error updating patient profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@router.get("/history")
async def get_patient_history(
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Get patient consultation history."""
    try:
        # Get all consultations for this patient
        consultations = await db.consultations.find(
            {"patient_id": current_user.id}
        ).sort("created_at", -1).to_list(length=100)
        
        history = []
        
        for consultation in consultations:
            consultation = serialize_doc(consultation)
            consultation_id = consultation["id"]
            
            # Get appointment details
            appointment = await db.appointments.find_one(
                {"_id": consultation.get("appointment_id")}
            )
            if appointment:
                appointment = serialize_doc(appointment)
            
            # Get doctor details
            doctor_user = await db.users.find_one(
                {"_id": consultation.get("doctor_id")}
            )
            doctor = await db.doctors.find_one(
                {"user_id": consultation.get("doctor_id")}
            )
            if doctor:
                doctor = serialize_doc(doctor)
            
            # Get prescription if exists
            prescription = await db.prescriptions.find_one(
                {"consultation_id": consultation_id}
            )
            if prescription:
                prescription = serialize_doc(prescription)
            
            # Get payment details
            payment = None
            if appointment:
                payment = await db.payments.find_one(
                    {"appointment_id": appointment.get("id")}
                )
                if payment:
                    payment = serialize_doc(payment)
            
            history_item = {
                "consultation_id": consultation_id,
                "date": consultation.get("start_time"),
                "doctor_name": doctor.get("name") if doctor else "Unknown",
                "specialization": doctor.get("specialization") if doctor else None,
                "consultation_type": appointment.get("type") if appointment else "online",
                "status": consultation.get("status"),
                "chief_complaint": consultation.get("chief_complaint"),
                "has_prescription": prescription is not None,
                "prescription_id": prescription.get("id") if prescription else None,
                "amount_paid": payment.get("amount") if payment else None
            }
            
            history.append(history_item)
        
        return {
            "success": True,
            "history": history,
            "total": len(history)
        }
        
    except Exception as e:
        logger.error(f"Error fetching patient history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch history"
        )


@router.get("/prescriptions")
async def get_patient_prescriptions(
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Get all patient prescriptions."""
    try:
        prescriptions = await db.prescriptions.find(
            {"patient_id": current_user.id}
        ).sort("created_at", -1).to_list(length=100)
        
        result = []
        for prescription in prescriptions:
            prescription = serialize_doc(prescription)
            
            # Get consultation details
            consultation = await db.consultations.find_one(
                {"_id": prescription.get("consultation_id")}
            )
            if consultation:
                consultation = serialize_doc(consultation)
            
            # Get doctor details
            doctor = await db.doctors.find_one(
                {"user_id": prescription.get("doctor_id")}
            )
            if doctor:
                doctor = serialize_doc(doctor)
            
            prescription["doctor_name"] = doctor.get("name") if doctor else "Unknown"
            prescription["date"] = consultation.get("start_time") if consultation else None
            
            result.append(prescription)
        
        return {
            "success": True,
            "prescriptions": result
        }
        
    except Exception as e:
        logger.error(f"Error fetching prescriptions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch prescriptions"
        )
