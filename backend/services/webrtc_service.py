import uuid
import asyncio
from typing import Dict, Optional, Set
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class WebRTCSession:
    """Represents an isolated WebRTC session for a consultation."""
    
    def __init__(self, consultation_id: str, patient_id: str, doctor_id: str):
        # Generate unique session ID for complete isolation
        self.session_id = f"session_{uuid.uuid4().hex}"
        self.consultation_id = consultation_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.created_at = datetime.utcnow()
        self.participants: Set[str] = set()
        self.is_active = True
        
    def add_participant(self, user_id: str) -> bool:
        """Add participant to session. Only patient and doctor allowed."""
        if user_id not in [self.patient_id, self.doctor_id]:
            return False
        self.participants.add(user_id)
        return True
    
    def remove_participant(self, user_id: str):
        """Remove participant from session."""
        self.participants.discard(user_id)
    
    def is_participant(self, user_id: str) -> bool:
        """Check if user is a valid participant."""
        return user_id in [self.patient_id, self.doctor_id]
    
    def to_dict(self) -> Dict:
        return {
            "session_id": self.session_id,
            "consultation_id": self.consultation_id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "participants": list(self.participants),
            "is_active": self.is_active
        }

class WebRTCService:
    """Manages WebRTC sessions with complete isolation for 2M+ users.
    
    Key features for scalability:
    - Each consultation gets a unique session ID
    - Sessions are completely isolated
    - Only authorized participants can join
    - Automatic cleanup of stale sessions
    - In-memory storage with TTL (can be moved to Redis for multi-server setup)
    """
    
    def __init__(self):
        self.sessions: Dict[str, WebRTCSession] = {}
        self.consultation_to_session: Dict[str, str] = {}  # Fast lookup
        self.lock = asyncio.Lock()
        
        # STUN/TURN server configuration
        # Using Google's free STUN server
        self.ice_servers = [
            {"urls": "stun:stun.l.google.com:19302"},
            {"urls": "stun:stun1.l.google.com:19302"},
        ]
        
        # In production, add TURN servers for better connectivity:
        # {
        #     "urls": "turn:your-turn-server.com:3478",
        #     "username": "your-username",
        #     "credential": "your-password"
        # }
    
    async def create_session(self, consultation_id: str, patient_id: str, doctor_id: str) -> WebRTCSession:
        """Create a new isolated WebRTC session."""
        async with self.lock:
            # Check if session already exists for this consultation
            if consultation_id in self.consultation_to_session:
                session_id = self.consultation_to_session[consultation_id]
                return self.sessions[session_id]
            
            # Create new session
            session = WebRTCSession(consultation_id, patient_id, doctor_id)
            self.sessions[session.session_id] = session
            self.consultation_to_session[consultation_id] = session.session_id
            
            logger.info(f"Created WebRTC session {session.session_id} for consultation {consultation_id}")
            return session
    
    async def get_session(self, session_id: str) -> Optional[WebRTCSession]:
        """Get session by ID."""
        return self.sessions.get(session_id)
    
    async def get_session_by_consultation(self, consultation_id: str) -> Optional[WebRTCSession]:
        """Get session by consultation ID."""
        session_id = self.consultation_to_session.get(consultation_id)
        if session_id:
            return self.sessions.get(session_id)
        return None
    
    async def join_session(self, session_id: str, user_id: str) -> bool:
        """Join a session. Only authorized participants allowed."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if not session:
                logger.warning(f"Session {session_id} not found")
                return False
            
            if not session.is_participant(user_id):
                logger.warning(f"User {user_id} not authorized for session {session_id}")
                return False
            
            session.add_participant(user_id)
            logger.info(f"User {user_id} joined session {session_id}")
            return True
    
    async def leave_session(self, session_id: str, user_id: str):
        """Leave a session."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if session:
                session.remove_participant(user_id)
                logger.info(f"User {user_id} left session {session_id}")
    
    async def end_session(self, session_id: str):
        """End a session and clean up."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if session:
                session.is_active = False
                logger.info(f"Ended session {session_id}")
    
    async def cleanup_session(self, session_id: str):
        """Remove session from memory."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if session:
                # Remove from both lookups
                del self.sessions[session_id]
                if session.consultation_id in self.consultation_to_session:
                    del self.consultation_to_session[session.consultation_id]
                logger.info(f"Cleaned up session {session_id}")
    
    async def cleanup_stale_sessions(self, max_age_hours: int = 24):
        """Clean up sessions older than max_age_hours."""
        async with self.lock:
            now = datetime.utcnow()
            stale_sessions = []
            
            for session_id, session in self.sessions.items():
                age = now - session.created_at
                if age > timedelta(hours=max_age_hours):
                    stale_sessions.append(session_id)
            
            for session_id in stale_sessions:
                await self.cleanup_session(session_id)
            
            if stale_sessions:
                logger.info(f"Cleaned up {len(stale_sessions)} stale sessions")
    
    def get_ice_servers(self) -> list:
        """Get ICE servers configuration for WebRTC."""
        return self.ice_servers
    
    async def validate_access(self, session_id: str, user_id: str) -> bool:
        """Validate if user has access to session."""
        session = await self.get_session(session_id)
        if not session:
            return False
        return session.is_participant(user_id)

# Global instance
webrtc_service = WebRTCService()

# Background task to cleanup stale sessions
async def cleanup_background_task():
    """Background task to cleanup stale sessions every hour."""
    while True:
        try:
            await asyncio.sleep(3600)  # Run every hour
            await webrtc_service.cleanup_stale_sessions()
        except Exception as e:
            logger.error(f"Error in cleanup task: {str(e)}")