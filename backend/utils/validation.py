import re
from typing import Optional

def validate_indian_phone(phone: str) -> bool:
    """Validate Indian phone number format."""
    # Indian phone numbers: +91XXXXXXXXXX or 10 digits
    pattern = r'^(\+91)?[6-9]\d{9}$'
    return bool(re.match(pattern, phone))

def normalize_phone(phone: str) -> str:
    """Normalize phone number to +91XXXXXXXXXX format."""
    # Remove spaces, dashes, etc.
    phone = re.sub(r'[^0-9+]', '', phone)
    if phone.startswith('+91'):
        return phone
    elif phone.startswith('91') and len(phone) == 12:
        return '+' + phone
    elif len(phone) == 10:
        return '+91' + phone
    return phone

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_medical_council_number(number: str) -> bool:
    """Validate medical council registration number format."""
    # Allow alphanumeric with hyphens, 5-20 characters
    pattern = r'^[A-Z0-9\-]{5,20}$'
    return bool(re.match(pattern, number.upper()))

def validate_abha_id(abha_id: str) -> bool:
    """Validate ABHA ID format (14 digits)."""
    pattern = r'^\d{14}$'
    return bool(re.match(pattern, abha_id))