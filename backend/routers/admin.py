from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import logging
from bson import ObjectId

from middleware.auth import require_role
from models.user import UserInDB
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["Admin"])


class DoctorApproval(BaseModel):
    is_approved: bool
    rejection_reason: Optional[str] = None


@router.get("/doctors/pending")
async def get_pending_doctors(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Get list of doctors pending approval."""
    try:
        doctors = await db.doctors.find(
            {"is_approved": False}
        ).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
        
        result = []
        for doctor in doctors:
            # Get user details
            user = await db.users.find_one({"_id": doctor["user_id"]})
            
            doctor["id"] = str(doctor.pop("_id"))
            doctor["user_id"] = str(doctor["user_id"])
            doctor["phone"] = user.get("phone") if user else None
            doctor["registered_at"] = doctor.get("created_at")
            
            result.append(doctor)
        
        total = await db.doctors.count_documents({"is_approved": False})
        
        return {
            "success": True,
            "doctors": result,
            "total": total,
            "page": skip // limit + 1,
            "total_pages": (total + limit - 1) // limit
        }
        
    except Exception as e:
        logger.error(f"Error fetching pending doctors: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch pending doctors"
        )


@router.put("/doctors/{doctor_id}/approve")
async def approve_or_reject_doctor(
    doctor_id: str,
    approval_data: DoctorApproval,
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Approve or reject a doctor."""
    try:
        # Find doctor by user_id
        doctor = await db.doctors.find_one({"user_id": ObjectId(doctor_id)})
        
        if not doctor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Doctor not found"
            )
        
        # Update doctor approval status
        update_data = {
            "is_approved": approval_data.is_approved,
            "approved_by": current_user.id,
            "approved_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        if not approval_data.is_approved and approval_data.rejection_reason:
            update_data["rejection_reason"] = approval_data.rejection_reason
        
        await db.doctors.update_one(
            {"user_id": ObjectId(doctor_id)},
            {"$set": update_data}
        )
        
        action = "approved" if approval_data.is_approved else "rejected"
        logger.info(f"Doctor {action}: doctor_id={doctor_id}, admin_id={current_user.id}")
        
        return {
            "success": True,
            "message": f"Doctor {action} successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving/rejecting doctor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process doctor approval"
        )


@router.get("/consultations")
async def get_all_consultations(
    status_filter: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Get all consultations for monitoring."""
    try:
        query = {}
        if status_filter:
            query["status"] = status_filter
        
        consultations = await db.consultations.find(query).sort(
            "created_at", -1
        ).skip(skip).limit(limit).to_list(length=limit)
        
        result = []
        for consultation in consultations:
            # Get patient details
            patient = await db.patients.find_one({"user_id": consultation["patient_id"]})
            
            # Get doctor details
            doctor = await db.doctors.find_one({"user_id": consultation["doctor_id"]})
            
            consultation["id"] = str(consultation.pop("_id"))
            consultation["appointment_id"] = str(consultation["appointment_id"])
            consultation["patient_id"] = str(consultation["patient_id"])
            consultation["doctor_id"] = str(consultation["doctor_id"])
            
            consultation["patient_name"] = patient.get("name") if patient else "Unknown"
            consultation["doctor_name"] = doctor.get("name") if doctor else "Unknown"
            
            result.append(consultation)
        
        total = await db.consultations.count_documents(query)
        
        return {
            "success": True,
            "consultations": result,
            "total": total
        }
        
    except Exception as e:
        logger.error(f"Error fetching consultations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch consultations"
        )


@router.get("/payments")
async def get_all_payments(
    status_filter: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Get all payments for monitoring."""
    try:
        query = {}
        if status_filter:
            query["status"] = status_filter
        
        payments = await db.payments.find(query).sort(
            "created_at", -1
        ).skip(skip).limit(limit).to_list(length=limit)
        
        result = []
        for payment in payments:
            # Get patient details
            patient_user = await db.users.find_one({"_id": payment["patient_id"]})
            
            # Get doctor details
            doctor = await db.doctors.find_one({"user_id": payment["doctor_id"]})
            
            payment["id"] = str(payment.pop("_id"))
            payment["appointment_id"] = str(payment["appointment_id"])
            payment["patient_id"] = str(payment["patient_id"])
            payment["doctor_id"] = str(payment["doctor_id"])
            
            payment["patient_phone"] = patient_user.get("phone") if patient_user else None
            payment["doctor_name"] = doctor.get("name") if doctor else "Unknown"
            
            result.append(payment)
        
        total = await db.payments.count_documents(query)
        
        # Calculate summary stats
        total_amount = sum(p.get("amount", 0) for p in payments)
        total_commission = sum(p.get("platform_commission", 0) for p in payments)
        
        return {
            "success": True,
            "payments": result,
            "total": total,
            "summary": {
                "total_amount": total_amount,
                "total_commission": total_commission
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching payments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch payments"
        )


@router.get("/ledger/audit")
async def audit_ledger(
    ledger_type: str = Query(..., regex="^(patient|doctor)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Audit patient or doctor ledger."""
    try:
        collection = db.patient_ledger if ledger_type == "patient" else db.doctor_ledger
        
        ledger_entries = await collection.find({}).sort(
            "timestamp", -1
        ).skip(skip).limit(limit).to_list(length=limit)
        
        for entry in ledger_entries:
            entry["id"] = str(entry.pop("_id"))
            if "patient_id" in entry:
                entry["patient_id"] = str(entry["patient_id"])
            if "doctor_id" in entry:
                entry["doctor_id"] = str(entry["doctor_id"])
            if "consultation_id" in entry and entry["consultation_id"]:
                entry["consultation_id"] = str(entry["consultation_id"])
            if "session_id" in entry and entry["session_id"]:
                entry["session_id"] = str(entry["session_id"])
        
        total = await collection.count_documents({})
        
        return {
            "success": True,
            "ledger_type": ledger_type,
            "entries": ledger_entries,
            "total": total
        }
        
    except Exception as e:
        logger.error(f"Error auditing ledger: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to audit ledger"
        )


@router.get("/dashboard/stats")
async def get_dashboard_stats(
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Get dashboard statistics."""
    try:
        # Get stats
        total_patients = await db.patients.count_documents({})
        total_doctors = await db.doctors.count_documents({"is_approved": True})
        pending_doctors = await db.doctors.count_documents({"is_approved": False})
        
        total_consultations = await db.consultations.count_documents({})
        today_consultations = await db.consultations.count_documents({
            "created_at": {"$gte": datetime.utcnow() - timedelta(days=1)}
        })
        
        total_payments = await db.payments.count_documents({"status": "success"})
        
        # Calculate revenue
        payments = await db.payments.find({"status": "success"}).to_list(length=None)
        total_revenue = sum(p.get("amount", 0) for p in payments)
        platform_commission = sum(p.get("platform_commission", 0) for p in payments)
        
        # Emergency logs
        total_emergencies = await db.emergency_logs.count_documents({})
        unhandled_emergencies = await db.emergency_logs.count_documents({"handled": False})
        
        return {
            "success": True,
            "stats": {
                "users": {
                    "total_patients": total_patients,
                    "total_doctors": total_doctors,
                    "pending_doctors": pending_doctors
                },
                "consultations": {
                    "total": total_consultations,
                    "today": today_consultations
                },
                "payments": {
                    "total_transactions": total_payments,
                    "total_revenue": total_revenue,
                    "platform_commission": platform_commission
                },
                "emergencies": {
                    "total": total_emergencies,
                    "unhandled": unhandled_emergencies
                }
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard stats"
        )


@router.get("/emergency/logs")
async def get_emergency_logs(
    handled: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: UserInDB = Depends(require_role(["admin"]))
):
    """Get emergency logs."""
    try:
        query = {}
        if handled is not None:
            query["handled"] = handled
        
        logs = await db.emergency_logs.find(query).sort(
            "timestamp", -1
        ).skip(skip).limit(limit).to_list(length=limit)
        
        for log in logs:
            log["id"] = str(log.pop("_id"))
            log["patient_id"] = str(log["patient_id"])
            
            # Get patient details
            patient = await db.patients.find_one({"user_id": log["patient_id"]})
            patient_user = await db.users.find_one({"_id": ObjectId(log["patient_id"])})
            
            log["patient_name"] = patient.get("name") if patient else "Unknown"
            log["patient_phone"] = patient_user.get("phone") if patient_user else None
        
        total = await db.emergency_logs.count_documents(query)
        
        return {
            "success": True,
            "logs": logs,
            "total": total
        }
        
    except Exception as e:
        logger.error(f"Error fetching emergency logs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch emergency logs"
        )
