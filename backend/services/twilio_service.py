import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Try to import Twilio, but make it optional
try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    logger.warning("Twilio package not installed. OTP will be logged instead of sent.")
    Client = None

class TwilioService:
    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.phone_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        # Check if credentials are configured and Twilio is available
        self.is_configured = TWILIO_AVAILABLE and all([
            self.account_sid and self.account_sid != "your_twilio_account_sid",
            self.auth_token and self.auth_token != "your_twilio_auth_token",
            self.phone_number and self.phone_number != "your_twilio_phone_number"
        ])
        
        if self.is_configured:
            self.client = Client(self.account_sid, self.auth_token)
        else:
            self.client = None
            if not TWILIO_AVAILABLE:
                logger.warning("Twilio package not installed. Running in mock mode.")
            else:
                logger.warning("Twilio not configured. OTP will be logged instead of sent.")
    
    async def send_otp(self, phone: str, otp: str) -> bool:
        """Send OTP via SMS."""
        try:
            if not self.is_configured:
                # Development mode - just log the OTP
                logger.info(f"[DEV MODE] OTP for {phone}: {otp}")
                print(f"\n{'='*50}\n[OTP] Phone: {phone}\nOTP Code: {otp}\n{'='*50}\n")
                return True
            
            message = self.client.messages.create(
                body=f"Your VaidyaSahayak verification code is: {otp}. Valid for 10 minutes.",
                from_=self.phone_number,
                to=phone
            )
            
            logger.info(f"OTP sent to {phone}, SID: {message.sid}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending OTP to {phone}: {str(e)}")
            return False

# Global instance
twilio_service = TwilioService()