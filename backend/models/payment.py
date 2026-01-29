from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum
from models.base import MongoBaseModel, PyObjectId

class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class Payment(MongoBaseModel):
    appointment_id: PyObjectId
    patient_id: PyObjectId
    doctor_id: PyObjectId
    amount: float
    currency: str = "INR"
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    razorpay_signature: Optional[str] = None
    status: PaymentStatus = PaymentStatus.PENDING
    invoice_number: Optional[str] = None
    invoice_pdf: Optional[str] = None
    platform_commission: float
    doctor_amount: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

class PaymentCreate(BaseModel):
    appointment_id: str
    amount: float

class PaymentVerify(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class PaymentResponse(BaseModel):
    id: str
    appointment_id: str
    amount: float
    currency: str
    razorpay_order_id: Optional[str] = None
    status: str
    invoice_number: Optional[str] = None
    created_at: datetime

class PayoutStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Payout(MongoBaseModel):
    doctor_id: PyObjectId
    payment_ids: List[PyObjectId]
    total_amount: float
    status: PayoutStatus = PayoutStatus.PENDING
    payout_date: Optional[datetime] = None
    transaction_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)