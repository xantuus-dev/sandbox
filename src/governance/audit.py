"""Audit logging for compliance and traceability."""

from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class AuditEvent(BaseModel):
    """An audit log event."""

    timestamp: datetime = Field(default_factory=datetime.now)
    event_type: str = Field(..., description="Type of event")
    actor: str = Field(..., description="Who performed the action")
    resource: str = Field(..., description="What resource was affected")
    action: str = Field(..., description="What action was performed")
    result: str = Field(..., description="Success or failure")
    details: Dict[str, Any] = Field(default_factory=dict)


class AuditLogger:
    """Audit logger for tracking all agent and system actions."""

    def __init__(self) -> None:
        """Initialize audit logger."""
        self._events: List[AuditEvent] = []

    def log_event(
        self,
        event_type: str,
        actor: str,
        resource: str,
        action: str,
        result: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log an audit event.

        Args:
            event_type: Type of event
            actor: Who performed the action
            resource: What resource was affected
            action: What action was performed
            result: Success or failure
            details: Optional additional details
        """
        event = AuditEvent(
            event_type=event_type,
            actor=actor,
            resource=resource,
            action=action,
            result=result,
            details=details or {},
        )

        self._events.append(event)

        # TODO: Persist to database for production
        print(f"[AUDIT] {event.json()}")

    def get_trail(
        self,
        actor: Optional[str] = None,
        resource: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[AuditEvent]:
        """Get audit trail with optional filters.

        Args:
            actor: Filter by actor
            resource: Filter by resource
            start_time: Filter by start time
            end_time: Filter by end time

        Returns:
            List of matching audit events
        """
        events = self._events

        if actor:
            events = [e for e in events if e.actor == actor]

        if resource:
            events = [e for e in events if e.resource == resource]

        if start_time:
            events = [e for e in events if e.timestamp >= start_time]

        if end_time:
            events = [e for e in events if e.timestamp <= end_time]

        return events


# Global audit logger
_audit_logger = AuditLogger()


def log_audit_event(
    event_type: str,
    actor: str,
    resource: str,
    action: str,
    result: str,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    """Log an audit event.

    Args:
        event_type: Type of event
        actor: Who performed the action
        resource: What resource was affected
        action: What action was performed
        result: Success or failure
        details: Optional additional details
    """
    _audit_logger.log_event(
        event_type=event_type,
        actor=actor,
        resource=resource,
        action=action,
        result=result,
        details=details,
    )


def get_audit_trail(
    actor: Optional[str] = None,
    resource: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
) -> List[AuditEvent]:
    """Get audit trail.

    Args:
        actor: Filter by actor
        resource: Filter by resource
        start_time: Filter by start time
        end_time: Filter by end time

    Returns:
        List of audit events
    """
    return _audit_logger.get_trail(actor, resource, start_time, end_time)
