from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import logging
from bson import ObjectId

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from models.prescription import PrescriptionCreate, Medicine
from services.pdf_service import pdf_service
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/prescription", tags=["Prescription"])


@router.post("/create")
async def create_prescription(
    prescription_data: PrescriptionCreate,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Create a prescription for a consultation."""
    try:
        # Get consultation
        consultation = await db.consultations.find_one({
            "_id": ObjectId(prescription_data.consultation_id)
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
                detail="You can only create prescriptions for your own consultations"
            )
        
        # Check if prescription already exists
        existing = await db.prescriptions.find_one({
            "consultation_id": consultation["_id"]
        })
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Prescription already exists for this consultation"
            )
        
        # Get patient details
        patient = await db.patients.find_one({"user_id": consultation["patient_id"]})
        patient_user = await db.users.find_one({"_id": consultation["patient_id"]})
        
        # Get doctor details
        doctor = await db.doctors.find_one({"user_id": current_user.id})
        
        # Create prescription
        prescription = {
            "consultation_id": consultation["_id"],
            "patient_id": consultation["patient_id"],
            "doctor_id": current_user.id,
            "medicines": [medicine.model_dump() for medicine in prescription_data.medicines],
            "diagnosis": prescription_data.diagnosis,
            "notes": prescription_data.notes,
            "follow_up_date": prescription_data.follow_up_date,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.prescriptions.insert_one(prescription)
        prescription_id = str(result.inserted_id)
        
        # Generate PDF
        pdf_data = {
            "prescription_id": prescription_id,
            "patient": {
                "name": patient.get("name", "Unknown"),
                "age": patient.get("age"),
                "gender": patient.get("gender"),
                "phone": patient_user.get("phone") if patient_user else None
            },
            "doctor": {
                "name": doctor.get("name", "Unknown"),
                "qualification": doctor.get("qualification"),
                "medical_council_number": doctor.get("medical_council_number"),
                "specialization": doctor.get("specialization")
            },
            "date": datetime.utcnow(),
            "diagnosis": prescription_data.diagnosis,
            "medicines": [medicine.model_dump() for medicine in prescription_data.medicines],
            "notes": prescription_data.notes,
            "follow_up_date": prescription_data.follow_up_date
        }
        
        pdf_bytes = await pdf_service.generate_prescription_pdf(pdf_data)
        
        # Store PDF (in production, upload to S3)
        # For now, we'll just log that we generated it
        
        # Add to doctor ledger
        await db.doctor_ledger.insert_one({
            "doctor_id": current_user.id,
            "consultation_id": consultation["_id"],
            "event_type": "prescription_created",
            "data": {
                "prescription_id": prescription_id,
                "diagnosis": prescription_data.diagnosis,
                "medicines_count": len(prescription_data.medicines)
            },
            "timestamp": datetime.utcnow()
        })
        
        logger.info(f"Prescription created: prescription_id={prescription_id}, consultation_id={prescription_data.consultation_id}")
        
        return {
            "success": True,
            "prescription_id": prescription_id,
            "message": "Prescription created successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating prescription: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create prescription"
        )


@router.get("/{prescription_id}")
async def get_prescription(
    prescription_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get prescription details."""
    try:
        prescription = await db.prescriptions.find_one({
            "_id": ObjectId(prescription_id)
        })
        
        if not prescription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prescription not found"
            )
        
        # Check access
        if current_user.role == "patient" and prescription["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if current_user.role == "doctor" and prescription["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get patient details
        patient = await db.patients.find_one({"user_id": prescription["patient_id"]})
        
        # Get doctor details
        doctor = await db.doctors.find_one({"user_id": prescription["doctor_id"]})
        
        # Get consultation details
        consultation = await db.consultations.find_one({"_id": prescription["consultation_id"]})
        
        prescription["id"] = str(prescription.pop("_id"))
        prescription["consultation_id"] = str(prescription["consultation_id"])
        prescription["patient_id"] = str(prescription["patient_id"])
        prescription["doctor_id"] = str(prescription["doctor_id"])
        
        prescription["patient_info"] = {
            "name": patient.get("name") if patient else "Unknown",
            "age": patient.get("age") if patient else None,
            "gender": patient.get("gender") if patient else None
        }
        
        prescription["doctor_info"] = {
            "name": doctor.get("name") if doctor else "Unknown",
            "qualification": doctor.get("qualification") if doctor else None,
            "specialization": doctor.get("specialization") if doctor else None,
            "medical_council_number": doctor.get("medical_council_number") if doctor else None
        }
        
        prescription["consultation_date"] = consultation.get("start_time") if consultation else None
        
        return {
            "success": True,
            "prescription": prescription
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching prescription: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch prescription"
        )


@router.get("/{prescription_id}/pdf")
async def download_prescription_pdf(
    prescription_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Download prescription as PDF."""
    try:
        prescription = await db.prescriptions.find_one({
            "_id": ObjectId(prescription_id)
        })
        
        if not prescription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prescription not found"
            )
        
        # Check access
        if current_user.role == "patient" and prescription["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if current_user.role == "doctor" and prescription["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get patient details
        patient = await db.patients.find_one({"user_id": prescription["patient_id"]})
        patient_user = await db.users.find_one({"_id": prescription["patient_id"]})
        
        # Get doctor details
        doctor = await db.doctors.find_one({"user_id": prescription["doctor_id"]})
        
        # Generate PDF
        pdf_data = {
            "prescription_id": prescription_id,
            "patient": {
                "name": patient.get("name", "Unknown"),
                "age": patient.get("age"),
                "gender": patient.get("gender"),
                "phone": patient_user.get("phone") if patient_user else None
            },
            "doctor": {
                "name": doctor.get("name", "Unknown"),
                "qualification": doctor.get("qualification"),
                "medical_council_number": doctor.get("medical_council_number"),
                "specialization": doctor.get("specialization")
            },
            "date": prescription.get("created_at"),
            "diagnosis": prescription.get("diagnosis"),
            "medicines": prescription.get("medicines", []),
            "notes": prescription.get("notes"),
            "follow_up_date": prescription.get("follow_up_date")
        }
        
        pdf_bytes = await pdf_service.generate_prescription_pdf(pdf_data)
        
        logger.info(f"Prescription PDF generated: prescription_id={prescription_id}")
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=prescription_{prescription_id}.pdf"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating prescription PDF: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate PDF"
        )
