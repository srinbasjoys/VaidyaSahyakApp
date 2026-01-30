from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, time
import logging
from bson import ObjectId

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from models.doctor import DoctorRegistration, DoctorProfileUpdate, DoctorPricing, DoctorAvailability
from utils.validation import validate_medical_council_number
from utils.serialization import serialize_doc, serialize_docs, serialize_objectid
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/doctor", tags=["Doctor"])


@router.post("/register")
async def register_doctor(
    registration: DoctorRegistration,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Register as a doctor (requires admin approval)."""
    try:
        # Check if doctor already registered
        existing = await db.doctors.find_one({"user_id": current_user.id})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Doctor already registered"
            )
        
        # Validate medical council number
        if not validate_medical_council_number(registration.medical_council_number):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid medical council number format. Use format: ABC-1234 or ABC1234 (5-20 characters, uppercase letters, numbers, and hyphens)"
            )
        
        # Check if medical council number already exists
        existing_mcn = await db.doctors.find_one(
            {"medical_council_number": registration.medical_council_number}
        )
        if existing_mcn:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Medical council number already registered"
            )
        
        # Create doctor profile
        doctor_data = {
            "user_id": current_user.id,
            "name": registration.name,
            "qualification": registration.qualification,
            "medical_council_number": registration.medical_council_number,
            "specialization": registration.specialization,
            "experience_years": registration.experience_years,
            "languages": registration.languages,
            "bio": registration.bio,
            "is_approved": False,
            "is_online": False,
            "rating": 0.0,
            "total_consultations": 0,
            "total_earnings": 0.0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.doctors.insert_one(doctor_data)
        
        # Create default pricing
        pricing_data = {
            "doctor_id": current_user.id,
            "online_consultation_fee": 0.0,
            "offline_consultation_fee": 0.0,
            "follow_up_fee": 0.0,
            "updated_at": datetime.utcnow()
        }
        await db.doctor_pricing.insert_one(pricing_data)
        
        logger.info(f"Doctor registered: user_id={current_user.id}, mcn={registration.medical_council_number}")
        
        return {
            "success": True,
            "message": "Registration submitted. Awaiting admin approval.",
            "doctor_id": str(result.inserted_id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering doctor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register doctor"
        )


@router.get("/profile")
async def get_doctor_profile(
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Get doctor profile."""
    try:
        doctor = await db.doctors.find_one({"user_id": current_user.id})
        
        if not doctor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor profile not found. Please register first."
            )
        
        # Get pricing
        pricing = await db.doctor_pricing.find_one({"doctor_id": current_user.id})
        
        # Serialize all ObjectId fields
        doctor = serialize_doc(doctor)
        if pricing:
            pricing = serialize_doc(pricing)
            doctor["pricing"] = pricing
        
        return {
            "success": True,
            "doctor": doctor
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching doctor profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch profile"
        )


@router.put("/profile")
async def update_doctor_profile(
    profile_data: DoctorProfileUpdate,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Update doctor profile."""
    try:
        update_data = profile_data.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()
        
        result = await db.doctors.update_one(
            {"user_id": current_user.id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor profile not found"
            )
        
        logger.info(f"Doctor profile updated: user_id={current_user.id}")
        
        return {
            "success": True,
            "message": "Profile updated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating doctor profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@router.put("/pricing")
async def update_doctor_pricing(
    pricing: DoctorPricing,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Update doctor pricing."""
    try:
        pricing_data = pricing.model_dump()
        pricing_data["updated_at"] = datetime.utcnow()
        
        result = await db.doctor_pricing.update_one(
            {"doctor_id": current_user.id},
            {"$set": pricing_data},
            upsert=True
        )
        
        logger.info(f"Doctor pricing updated: user_id={current_user.id}")
        
        return {
            "success": True,
            "message": "Pricing updated successfully"
        }
        
    except Exception as e:
        logger.error(f"Error updating doctor pricing: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update pricing"
        )


@router.put("/availability")
async def update_doctor_availability(
    availability: DoctorAvailability,
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Update doctor availability status."""
    try:
        update_data = {
            "is_online": availability.is_online,
            "updated_at": datetime.utcnow()
        }
        
        result = await db.doctors.update_one(
            {"user_id": current_user.id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor profile not found"
            )
        
        status_text = "online" if availability.is_online else "offline"
        logger.info(f"Doctor availability updated: user_id={current_user.id}, status={status_text}")
        
        return {
            "success": True,
            "message": f"Availability updated to {status_text}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating doctor availability: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update availability"
        )


@router.get("/list")
async def list_doctors(
    specialization: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    min_rating: Optional[float] = Query(None, ge=0, le=5),
    is_online: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user)
):
    """List doctors with filters."""
    try:
        # Build filter query
        query = {"is_approved": True}
        
        if specialization:
            query["specialization"] = specialization
        
        if language:
            query["languages"] = language
        
        if min_rating is not None:
            query["rating"] = {"$gte": min_rating}
        
        if is_online is not None:
            query["is_online"] = is_online
        
        # Get doctors
        doctors = await db.doctors.find(query).sort([
            ("rating", -1),
            ("total_consultations", -1)
        ]).skip(skip).limit(limit).to_list(length=limit)
        
        # Get pricing for each doctor
        result = []
        for doctor in doctors:
            doctor = serialize_doc(doctor)
            
            pricing = await db.doctor_pricing.find_one({"doctor_id": ObjectId(doctor["user_id"])})
            
            if pricing:
                doctor["pricing"] = {
                    "online_consultation_fee": pricing.get("online_consultation_fee", 0),
                    "offline_consultation_fee": pricing.get("offline_consultation_fee", 0),
                    "follow_up_fee": pricing.get("follow_up_fee", 0)
                }
            
            result.append(doctor)
        
        # Get total count
        total = await db.doctors.count_documents(query)
        
        return {
            "success": True,
            "doctors": result,
            "total": total,
            "page": skip // limit + 1,
            "total_pages": (total + limit - 1) // limit
        }
        
    except Exception as e:
        logger.error(f"Error listing doctors: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list doctors"
        )


@router.get("/{doctor_id}")
async def get_doctor_by_id(
    doctor_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get doctor details by ID."""
    try:
        # Find by user_id (stored as ObjectId)
        doctor = await db.doctors.find_one({"user_id": ObjectId(doctor_id)})
        
        if not doctor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor not found"
            )
        
        if not doctor.get("is_approved"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Doctor not approved yet"
            )
        
        # Get pricing
        pricing = await db.doctor_pricing.find_one({"doctor_id": doctor["user_id"]})
        
        # Serialize all ObjectId fields
        doctor = serialize_doc(doctor)
        
        if pricing:
            doctor["pricing"] = {
                "online_consultation_fee": pricing.get("online_consultation_fee", 0),
                "offline_consultation_fee": pricing.get("offline_consultation_fee", 0),
                "follow_up_fee": pricing.get("follow_up_fee", 0)
            }
        
        return {
            "success": True,
            "doctor": doctor
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching doctor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch doctor details"
        )


@router.get("/dashboard/earnings")
async def get_doctor_earnings(
    current_user: UserInDB = Depends(require_role(["doctor"]))
):
    """Get doctor earnings dashboard."""
    try:
        # Get doctor profile
        doctor = await db.doctors.find_one({"user_id": current_user.id})
        
        if not doctor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor profile not found"
            )
        
        # Get completed consultations
        completed_consultations = await db.consultations.find({
            "doctor_id": current_user.id,
            "status": "completed"
        }).sort("created_at", -1).to_list(length=100)
        
        # Get payments
        payments = await db.payments.find({
            "doctor_id": current_user.id,
            "status": "success"
        }).to_list(length=None)
        
        # Calculate earnings
        total_earnings = sum(p.get("amount", 0) for p in payments)
        platform_commission = sum(p.get("platform_commission", 0) for p in payments)
        net_earnings = total_earnings - platform_commission
        
        # Get payouts
        payouts = await db.payouts.find({
            "doctor_id": current_user.id
        }).sort("payout_date", -1).to_list(length=50)
        
        payouts = serialize_docs(payouts)
        
        return {
            "success": True,
            "earnings": {
                "total_consultations": doctor.get("total_consultations", 0),
                "total_earnings": total_earnings,
                "platform_commission": platform_commission,
                "net_earnings": net_earnings,
                "pending_payout": net_earnings - sum(p.get("amount", 0) for p in payouts if p.get("status") == "completed")
            },
            "recent_payouts": payouts[:10]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching doctor earnings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch earnings"
        )
