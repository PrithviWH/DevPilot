"""
Authentication service fixture with simulated token store.
"""
from typing import Optional, Dict

class AuthService:
    def __init__(self):
        self.tokens: Dict[str, dict] = {
            "valid_token_123": {"user_id": "user_42", "role": "member", "expired": False},
            "expired_token_999": {"user_id": "user_13", "role": "member", "expired": True}
        }

    def verify_token(self, token: str) -> Optional[dict]:
        """
        Returns session dictionary if token is valid, or None if invalid or expired.
        """
        session = self.tokens.get(token)
        if not session or session.get("expired"):
            return None
        return session
