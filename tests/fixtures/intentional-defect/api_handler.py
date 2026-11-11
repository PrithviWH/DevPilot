"""
API handler fixture containing an intentional defect for DevPilot evaluation.
"""
from auth_service import AuthService

auth_service = AuthService()

def handle_user_profile_request(auth_header: str) -> dict:
    """
    Handles request for user profile.
    DEFECT: Does not check if session is None before accessing keys,
    causing an unhandled TypeError: 'NoneType' object is not subscriptable
    when an invalid or expired token is provided.
    """
    token = auth_header.replace("Bearer ", "").strip()
    session = auth_service.verify_token(token)
    
    # INTENTIONAL DEFECT: Unhandled None check
    user_id = session["user_id"]
    return {"status": "success", "user_id": user_id, "data": "profile_data"}
