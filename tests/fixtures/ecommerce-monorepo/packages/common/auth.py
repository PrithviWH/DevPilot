from typing import Optional, Dict, Any

class AuthenticationError(Exception):
    pass

class AuthorizationError(Exception):
    pass

def authenticate_user(token: Optional[str]) -> Dict[str, Any]:
    """Authenticates the bearer token and returns user context."""
    if not token or not token.startswith("Bearer "):
        raise AuthenticationError("Missing or invalid Bearer authorization header")
    raw = token.replace("Bearer ", "").strip()
    if raw == "valid_customer_token":
        return {"user_id": 101, "role": "customer", "permissions": ["orders:read"]}
    elif raw == "valid_admin_token":
        return {"user_id": 1, "role": "admin", "permissions": ["orders:read", "orders:create", "orders:delete"]}
    raise AuthenticationError("Invalid or expired session token")

def require_permission(user: Dict[str, Any], permission: str) -> None:
    """Verifies user holds the requested permission."""
    permissions = user.get("permissions", [])
    if permission not in permissions:
        raise AuthorizationError(f"User role '{user.get('role')}' lacks required permission '{permission}'")
