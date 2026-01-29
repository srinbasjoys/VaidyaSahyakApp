import os
import razorpay
import hmac
import hashlib
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)

class RazorpayService:
    def __init__(self):
        self.key_id = os.getenv("RAZORPAY_KEY_ID")
        self.key_secret = os.getenv("RAZORPAY_KEY_SECRET")
        
        # Check if credentials are configured
        self.is_configured = all([
            self.key_id and self.key_id != "your_razorpay_key_id",
            self.key_secret and self.key_secret != "your_razorpay_key_secret"
        ])
        
        if self.is_configured:
            self.client = razorpay.Client(auth=(self.key_id, self.key_secret))
        else:
            self.client = None
            logger.warning("Razorpay not configured. Using mock payment mode.")
    
    async def create_order(self, amount: float, currency: str = "INR", receipt: str = None) -> Dict:
        """Create Razorpay order."""
        try:
            if not self.is_configured:
                # Mock mode
                import uuid
                order_id = f"order_mock_{uuid.uuid4().hex[:12]}"
                logger.info(f"[MOCK] Created order: {order_id} for amount: {amount}")
                return {
                    "id": order_id,
                    "amount": int(amount * 100),  # Convert to paise
                    "currency": currency,
                    "receipt": receipt,
                    "status": "created"
                }
            
            # Convert amount to paise (smallest currency unit)
            amount_paise = int(amount * 100)
            
            order_data = {
                "amount": amount_paise,
                "currency": currency,
                "receipt": receipt,
                "payment_capture": 1  # Auto capture
            }
            
            order = self.client.order.create(data=order_data)
            logger.info(f"Created Razorpay order: {order['id']}")
            return order
            
        except Exception as e:
            logger.error(f"Error creating Razorpay order: {str(e)}")
            raise
    
    async def verify_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        """Verify Razorpay payment signature."""
        try:
            if not self.is_configured:
                # Mock mode - always verify successfully
                logger.info(f"[MOCK] Verified payment: {payment_id}")
                return True
            
            # Generate expected signature
            message = f"{order_id}|{payment_id}"
            expected_signature = hmac.new(
                self.key_secret.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()
            
            is_valid = hmac.compare_digest(expected_signature, signature)
            
            if is_valid:
                logger.info(f"Payment verified successfully: {payment_id}")
            else:
                logger.warning(f"Payment verification failed: {payment_id}")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Error verifying payment: {str(e)}")
            return False
    
    async def get_payment(self, payment_id: str) -> Optional[Dict]:
        """Get payment details."""
        try:
            if not self.is_configured:
                return {
                    "id": payment_id,
                    "status": "captured",
                    "method": "card"
                }
            
            payment = self.client.payment.fetch(payment_id)
            return payment
            
        except Exception as e:
            logger.error(f"Error fetching payment: {str(e)}")
            return None

# Global instance
razorpay_service = RazorpayService()