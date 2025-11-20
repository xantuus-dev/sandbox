"""Authorization and access control."""

from typing import List, Optional
from enum import Enum


class Permission(str, Enum):
    """Platform permissions."""

    # Agent permissions
    AGENT_CREATE = "agent:create"
    AGENT_READ = "agent:read"
    AGENT_UPDATE = "agent:update"
    AGENT_DELETE = "agent:delete"
    AGENT_EXECUTE = "agent:execute"

    # Workflow permissions
    WORKFLOW_CREATE = "workflow:create"
    WORKFLOW_READ = "workflow:read"
    WORKFLOW_UPDATE = "workflow:update"
    WORKFLOW_DELETE = "workflow:delete"
    WORKFLOW_EXECUTE = "workflow:execute"

    # Tool permissions
    TOOL_REGISTER = "tool:register"
    TOOL_EXECUTE = "tool:execute"

    # Admin permissions
    ADMIN_ALL = "admin:all"


class Role(str, Enum):
    """User roles."""

    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"


# Role-based permissions mapping
ROLE_PERMISSIONS = {
    Role.ADMIN: [Permission.ADMIN_ALL],
    Role.OPERATOR: [
        Permission.AGENT_CREATE,
        Permission.AGENT_READ,
        Permission.AGENT_UPDATE,
        Permission.AGENT_EXECUTE,
        Permission.WORKFLOW_CREATE,
        Permission.WORKFLOW_READ,
        Permission.WORKFLOW_UPDATE,
        Permission.WORKFLOW_EXECUTE,
        Permission.TOOL_REGISTER,
        Permission.TOOL_EXECUTE,
    ],
    Role.VIEWER: [
        Permission.AGENT_READ,
        Permission.WORKFLOW_READ,
    ],
}


def check_permission(
    user_roles: List[Role],
    required_permission: Permission,
) -> bool:
    """Check if user has required permission.

    Args:
        user_roles: List of user roles
        required_permission: Required permission

    Returns:
        True if user has permission
    """
    for role in user_roles:
        permissions = ROLE_PERMISSIONS.get(role, [])

        # Check for admin role
        if Permission.ADMIN_ALL in permissions:
            return True

        # Check for specific permission
        if required_permission in permissions:
            return True

    return False


def require_permission(required_permission: Permission):
    """Decorator to require a permission.

    Args:
        required_permission: Required permission

    Returns:
        Decorator function
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # TODO: Get user from request context
            # For now, assume admin role
            user_roles = [Role.ADMIN]

            if not check_permission(user_roles, required_permission):
                raise PermissionError(
                    f"Permission denied: {required_permission.value}"
                )

            return await func(*args, **kwargs)

        return wrapper

    return decorator


def get_agent_permissions(agent_id: str) -> List[str]:
    """Get permissions for a specific agent.

    Args:
        agent_id: Agent ID

    Returns:
        List of tool/resource names the agent can access
    """
    # TODO: Implement agent-specific permission management
    # For now, return empty list
    return []
