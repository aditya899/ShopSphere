"""
Session Management Service
Handles session creation, tracking, and cleanup
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class SessionContext:
    """Context for a chat session"""
    session_id: str
    created_at: datetime
    last_activity: datetime
    agent_id: str
    message_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    timeout_seconds: int = 900  # 15 minutes


class SessionManager:
    """Manages user sessions and conversation context"""
    
    def __init__(self, session_ttl_seconds: int = 900):
        """
        Initialize session manager.
        
        Args:
            session_ttl_seconds: Session time-to-live in seconds (default: 15 min)
        """
        self.sessions: Dict[str, SessionContext] = {}
        self.session_ttl_seconds = session_ttl_seconds
    
    def create_session(self, agent_id: str, metadata: Optional[Dict] = None) -> str:
        """
        Create a new session.
        
        Args:
            agent_id: ID of the agent to use
            metadata: Optional metadata
        
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        now = datetime.now()
        
        session = SessionContext(
            session_id=session_id,
            created_at=now,
            last_activity=now,
            agent_id=agent_id,
            metadata=metadata or {},
            timeout_seconds=self.session_ttl_seconds,
        )
        
        self.sessions[session_id] = session
        logger.info(f"Created session {session_id} with agent {agent_id}")
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[SessionContext]:
        """
        Get session by ID.
        
        Args:
            session_id: Session ID
        
        Returns:
            SessionContext or None if not found or expired
        """
        if session_id not in self.sessions:
            logger.warning(f"Session {session_id} not found")
            return None
        
        session = self.sessions[session_id]
        
        # Check if session has expired
        elapsed = (datetime.now() - session.last_activity).total_seconds()
        if elapsed > session.timeout_seconds:
            logger.info(f"Session {session_id} expired after {elapsed}s")
            self.delete_session(session_id)
            return None
        
        # Update last activity
        session.last_activity = datetime.now()
        return session
    
    def update_session(
        self, 
        session_id: str, 
        agent_id: Optional[str] = None,
        increment_messages: bool = False,
        metadata_update: Optional[Dict] = None
    ) -> bool:
        """
        Update session state.
        
        Args:
            session_id: Session ID
            agent_id: Update agent ID
            increment_messages: Increment message counter
            metadata_update: Merge metadata
        
        Returns:
            True if successful, False if session not found
        """
        session = self.get_session(session_id)
        if not session:
            return False
        
        if agent_id:
            session.agent_id = agent_id
        
        if increment_messages:
            session.message_count += 1
        
        if metadata_update:
            session.metadata.update(metadata_update)
        
        session.last_activity = datetime.now()
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: Session ID
        
        Returns:
            True if deleted, False if not found
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session {session_id}")
            return True
        return False
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions.
        
        Returns:
            Number of sessions cleaned up
        """
        expired = []
        now = datetime.now()
        
        for session_id, session in self.sessions.items():
            elapsed = (now - session.last_activity).total_seconds()
            if elapsed > session.timeout_seconds:
                expired.append(session_id)
        
        for session_id in expired:
            self.delete_session(session_id)
        
        if expired:
            logger.info(f"Cleaned up {len(expired)} expired sessions")
        
        return len(expired)
    
    def get_session_summary(self, session_id: str) -> Optional[Dict]:
        """
        Get session summary.
        
        Args:
            session_id: Session ID
        
        Returns:
            Session summary dict or None
        """
        session = self.get_session(session_id)
        if not session:
            return None
        
        return {
            "session_id": session.session_id,
            "created_at": session.created_at.isoformat(),
            "last_activity": session.last_activity.isoformat(),
            "agent_id": session.agent_id,
            "message_count": session.message_count,
            "duration_seconds": (session.last_activity - session.created_at).total_seconds(),
            "metadata": session.metadata,
        }
    
    def list_active_sessions(self) -> list:
        """List all active sessions."""
        self.cleanup_expired_sessions()
        return [
            {
                "session_id": session.session_id,
                "agent_id": session.agent_id,
                "messages": session.message_count,
            }
            for session in self.sessions.values()
        ]


# Global session manager instance
_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """Get or create global session manager."""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager(session_ttl_seconds=900)
    return _session_manager
