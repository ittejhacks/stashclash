"""Auth router — register users after Supabase signup."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.adapters.auth.supabase_verifier import auth_verifier
from app.services.user_service import get_or_create_user, get_user_by_supabase_uid
from app.schemas.user import UserCreate, UserProfile

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer()


@router.post("/register", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
async def register(
    body: UserCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    """Register a new user after Supabase signup. Idempotent — returns existing user if already registered."""
    try:
        payload = auth_verifier.verify_token(credentials.credentials)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    if payload["sub"] != body.supabase_uid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token UID mismatch")

    user = await get_or_create_user(db, body.supabase_uid, body.email, body.display_name)
    return user


@router.get("/me", response_model=UserProfile)
async def get_me(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    """Get current user profile from JWT."""
    try:
        payload = auth_verifier.verify_token(credentials.credentials)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    user = await get_user_by_supabase_uid(db, payload["sub"])
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not registered")

    return user
