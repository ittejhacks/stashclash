"""Supabase JWT verification — validates tokens from the Flutter app."""

from jose import jwt, JWTError
from app.config import get_settings


class SupabaseAuthVerifier:
    """Verify Supabase-issued JWTs using the project's JWT secret."""

    def __init__(self):
        self.settings = get_settings()

    def verify_token(self, token: str) -> dict:
        """
        Decode and verify a Supabase JWT.
        Returns the payload dict with 'sub' (user's Supabase UID).
        Raises ValueError on invalid/expired tokens.
        """
        try:
            payload = jwt.decode(
                token,
                self.settings.supabase_jwt_secret,
                algorithms=["HS256"],
                audience="authenticated",
            )
            if not payload.get("sub"):
                raise ValueError("Token missing 'sub' claim")
            return payload
        except JWTError as e:
            raise ValueError(f"Invalid token: {e}")


# Singleton for dependency injection
auth_verifier = SupabaseAuthVerifier()
