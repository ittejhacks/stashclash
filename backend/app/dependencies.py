"""FastAPI dependencies — auth verification and DB session injection."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.adapters.auth.supabase_verifier import auth_verifier
from app.models.user import User
from app.services.user_service import get_user_by_supabase_uid

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Verify the Supabase JWT and return the corresponding User model.
    Creates the user record on first API call after Supabase signup.
    """
    try:
        payload = auth_verifier.verify_token(credentials.credentials)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    supabase_uid = payload["sub"]
    user = await get_user_by_supabase_uid(db, supabase_uid)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not registered. Call POST /api/v1/auth/register first.",
        )

    return user
