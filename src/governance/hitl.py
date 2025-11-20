"""Human-in-the-Loop (HITL) approval system."""

from typing import Any, Dict, Optional
from enum import Enum
from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class ApprovalStatus(str, Enum):
    """Approval request statuses."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class ApprovalRequest(BaseModel):
    """A request for human approval."""

    request_id: str = Field(default_factory=lambda: str(uuid4()))
    agent_id: str = Field(..., description="Agent requesting approval")
    workflow_id: Optional[str] = Field(None, description="Associated workflow")
    action: str = Field(..., description="Action requiring approval")
    context: Dict[str, Any] = Field(..., description="Context for approval decision")
    status: ApprovalStatus = Field(default=ApprovalStatus.PENDING)
    requested_at: datetime = Field(default_factory=datetime.now)
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None
    rejection_reason: Optional[str] = None


class HITLGate:
    """Human-in-the-Loop approval gate.

    This manages approval requests for high-risk or sensitive agent actions.
    """

    def __init__(self) -> None:
        """Initialize HITL gate."""
        self._pending_requests: Dict[str, ApprovalRequest] = {}
        self._completed_requests: Dict[str, ApprovalRequest] = {}

    async def request_approval(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
        workflow_id: Optional[str] = None,
    ) -> ApprovalRequest:
        """Request approval for an action.

        Args:
            agent_id: Agent ID
            action: Action requiring approval
            context: Context for decision
            workflow_id: Optional workflow ID

        Returns:
            Approval request
        """
        request = ApprovalRequest(
            agent_id=agent_id,
            workflow_id=workflow_id,
            action=action,
            context=context,
        )

        self._pending_requests[request.request_id] = request

        # TODO: Send notification to approvers
        print(f"[HITL] Approval requested: {request.request_id} - {action}")

        return request

    async def approve(
        self,
        request_id: str,
        approver: str,
    ) -> bool:
        """Approve a request.

        Args:
            request_id: Request ID
            approver: Who approved

        Returns:
            True if approved successfully
        """
        request = self._pending_requests.get(request_id)
        if not request:
            return False

        request.status = ApprovalStatus.APPROVED
        request.decided_at = datetime.now()
        request.decided_by = approver

        self._completed_requests[request_id] = request
        del self._pending_requests[request_id]

        print(f"[HITL] Approved: {request_id} by {approver}")

        return True

    async def reject(
        self,
        request_id: str,
        approver: str,
        reason: Optional[str] = None,
    ) -> bool:
        """Reject a request.

        Args:
            request_id: Request ID
            approver: Who rejected
            reason: Rejection reason

        Returns:
            True if rejected successfully
        """
        request = self._pending_requests.get(request_id)
        if not request:
            return False

        request.status = ApprovalStatus.REJECTED
        request.decided_at = datetime.now()
        request.decided_by = approver
        request.rejection_reason = reason

        self._completed_requests[request_id] = request
        del self._pending_requests[request_id]

        print(f"[HITL] Rejected: {request_id} by {approver}")

        return True

    def get_request(self, request_id: str) -> Optional[ApprovalRequest]:
        """Get an approval request.

        Args:
            request_id: Request ID

        Returns:
            Approval request or None
        """
        return (
            self._pending_requests.get(request_id)
            or self._completed_requests.get(request_id)
        )

    def get_pending_requests(
        self,
        agent_id: Optional[str] = None,
    ) -> list[ApprovalRequest]:
        """Get pending approval requests.

        Args:
            agent_id: Optional filter by agent

        Returns:
            List of pending requests
        """
        requests = list(self._pending_requests.values())

        if agent_id:
            requests = [r for r in requests if r.agent_id == agent_id]

        return requests

    async def wait_for_approval(
        self,
        request_id: str,
        timeout: int = 3600,
    ) -> ApprovalStatus:
        """Wait for approval decision.

        Args:
            request_id: Request ID
            timeout: Timeout in seconds

        Returns:
            Approval status
        """
        # TODO: Implement actual async waiting
        # For now, just return pending
        request = self.get_request(request_id)
        if request:
            return request.status

        return ApprovalStatus.EXPIRED


# Global HITL gate
hitl_gate = HITLGate()
