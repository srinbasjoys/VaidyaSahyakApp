from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import logging
import os
from bson import ObjectId

from middleware.auth import get_current_user, require_role
from models.user import UserInDB
from models.payment import PaymentCreate, PaymentVerify
from services.razorpay_service import razorpay_service
from server import db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/payment", tags=["Payment"])

PLATFORM_COMMISSION_PERCENTAGE = float(os.getenv("PLATFORM_COMMISSION_PERCENTAGE", "15"))


@router.post("/create-order")
async def create_payment_order(
    payment_data: PaymentCreate,
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Create a Razorpay payment order for an appointment."""
    try:
        # Get appointment
        appointment = await db.appointments.find_one({
            "_id": ObjectId(payment_data.appointment_id)
        })
        
        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        # Verify patient
        if appointment["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This appointment does not belong to you"
            )
        
        # Check if appointment already paid
        if appointment["status"] not in ["pending_payment", "confirmed"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appointment is not in a payable state"
            )
        
        # Check if payment already exists
        existing_payment = await db.payments.find_one({
            "appointment_id": appointment["_id"],
            "status": "success"
        })
        
        if existing_payment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment already completed for this appointment"
            )
        
        amount = appointment["consultation_fee"]
        
        # Calculate platform commission
        platform_commission = (amount * PLATFORM_COMMISSION_PERCENTAGE) / 100
        doctor_amount = amount - platform_commission
        
        # Create Razorpay order
        razorpay_order = await razorpay_service.create_order(
            amount=amount,
            currency="INR",
            receipt=f"appointment_{payment_data.appointment_id}"
        )
        
        # Create payment record
        payment = {
            "appointment_id": appointment["_id"],
            "patient_id": current_user.id,
            "doctor_id": appointment["doctor_id"],
            "amount": amount,
            "platform_commission": platform_commission,
            "doctor_amount": doctor_amount,
            "currency": "INR",
            "status": "pending",
            "razorpay_order_id": razorpay_order.get("id"),
            "razorpay_payment_id": None,
            "razorpay_signature": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.payments.insert_one(payment)
        payment_id = str(result.inserted_id)
        
        logger.info(f"Payment order created: payment_id={payment_id}, appointment_id={payment_data.appointment_id}")
        
        return {
            "success": True,
            "payment_id": payment_id,
            "razorpay_order_id": razorpay_order.get("id"),
            "amount": amount,
            "currency": "INR",
            "razorpay_key": razorpay_service.key_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating payment order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment order"
        )


@router.post("/verify")
async def verify_payment(
    verify_data: PaymentVerify,
    current_user: UserInDB = Depends(require_role(["patient"]))
):
    """Verify Razorpay payment signature."""
    try:
        # Find payment by Razorpay order ID
        payment = await db.payments.find_one({
            "razorpay_order_id": verify_data.razorpay_order_id
        })
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        # Verify patient
        if payment["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This payment does not belong to you"
            )
        
        # Verify signature
        is_valid = razorpay_service.verify_payment_signature(
            razorpay_order_id=verify_data.razorpay_order_id,
            razorpay_payment_id=verify_data.razorpay_payment_id,
            razorpay_signature=verify_data.razorpay_signature
        )
        
        if not is_valid:
            # Update payment status to failed
            await db.payments.update_one(
                {"_id": payment["_id"]},
                {"$set": {
                    "status": "failed",
                    "updated_at": datetime.utcnow()
                }}
            )
            
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid payment signature"
            )
        
        # Update payment status
        await db.payments.update_one(
            {"_id": payment["_id"]},
            {"$set": {
                "status": "success",
                "razorpay_payment_id": verify_data.razorpay_payment_id,
                "razorpay_signature": verify_data.razorpay_signature,
                "paid_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }}
        )
        
        # Update appointment status
        await db.appointments.update_one(
            {"_id": payment["appointment_id"]},
            {"$set": {
                "status": "confirmed",
                "updated_at": datetime.utcnow()
            }}
        )
        
        # Update doctor earnings
        await db.doctors.update_one(
            {"user_id": payment["doctor_id"]},
            {"$inc": {"total_earnings": payment["doctor_amount"]}}
        )
        
        logger.info(f"Payment verified: payment_id={str(payment['_id'])}, appointment_id={str(payment['appointment_id'])}")
        
        return {
            "success": True,
            "message": "Payment verified successfully",
            "payment_id": str(payment["_id"]),
            "appointment_id": str(payment["appointment_id"])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify payment"
        )


@router.get("/{payment_id}")
async def get_payment(
    payment_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get payment details."""
    try:
        payment = await db.payments.find_one({
            "_id": ObjectId(payment_id)
        })
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        # Check access
        if current_user.role == "patient" and payment["patient_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        if current_user.role == "doctor" and payment["doctor_id"] != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get appointment details
        appointment = await db.appointments.find_one({"_id": payment["appointment_id"]})
        
        # Get doctor details
        doctor = await db.doctors.find_one({"user_id": payment["doctor_id"]})
        
        payment["id"] = str(payment.pop("_id"))
        payment["appointment_id"] = str(payment["appointment_id"])
        payment["patient_id"] = str(payment["patient_id"])
        payment["doctor_id"] = str(payment["doctor_id"])
        
        payment["doctor_name"] = doctor.get("name") if doctor else "Unknown"
        payment["consultation_type"] = appointment.get("type") if appointment else None
        
        return {
            "success": True,
            "payment": payment
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch payment"
        )
