from fastapi import HTTPException, Request
from datetime import datetime, timedelta
from typing import Dict, Tuple
import asyncio

class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self):
        self.requests: Dict[str, list] = {}
        self.lock = asyncio.Lock()
    
    async def check_rate_limit(self, identifier: str, max_requests: int, window_seconds: int) -> bool:
        """Check if identifier has exceeded rate limit."""
        async with self.lock:
            now = datetime.utcnow()
            window_start = now - timedelta(seconds=window_seconds)
            
            # Get or create request list for this identifier
            if identifier not in self.requests:
                self.requests[identifier] = []
            
            # Remove old requests outside the window
            self.requests[identifier] = [
                req_time for req_time in self.requests[identifier]
                if req_time > window_start
            ]
            
            # Check if limit exceeded
            if len(self.requests[identifier]) >= max_requests:
                return False
            
            # Add current request
            self.requests[identifier].append(now)
            return True
    
    async def cleanup_old_entries(self):
        """Periodic cleanup of old entries."""
        async with self.lock:
            now = datetime.utcnow()
            cutoff = now - timedelta(hours=1)
            
            keys_to_remove = []
            for identifier, requests in self.requests.items():
                # Remove requests older than 1 hour
                self.requests[identifier] = [
                    req for req in requests if req > cutoff
                ]
                # If no requests left, mark for removal
                if not self.requests[identifier]:
                    keys_to_remove.append(identifier)
            
            for key in keys_to_remove:
                del self.requests[key]

# Global rate limiter instance
rate_limiter = RateLimiter()

async def check_otp_rate_limit(phone: str):
    """Rate limit for OTP requests: 3 per 10 minutes."""
    allowed = await rate_limiter.check_rate_limit(f"otp_{phone}", 3, 600)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many OTP requests. Please try again in 10 minutes."
        )

async def check_api_rate_limit(request: Request):
    """Rate limit for API requests: 100 per minute per IP."""
    client_ip = request.client.host
    allowed = await rate_limiter.check_rate_limit(f"api_{client_ip}", 100, 60)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later."
        )

def rate_limit(max_requests: int, window_seconds: int):
    """Decorator for rate limiting endpoints."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # This is a no-op decorator for now as we handle rate limiting at middleware level
            # In production, this should be replaced with proper per-endpoint rate limiting
            return await func(*args, **kwargs)
        return wrapper
    return decorator