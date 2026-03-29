"""Vault router — manual saves and vault state."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.vault import ManualSaveRequest, SaveResponse, WithdrawRequest, VaultSummaryOut
from app.services.vault_service import manual_save, withdraw, get_vault_summary

router = APIRouter(prefix="/vault", tags=["vault"])


@router.post("/save", response_model=SaveResponse)
async def save_to_vault(
    body: ManualSaveRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a manual save to the vault."""
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    try:
        result = await manual_save(db, user, body.amount)
        return SaveResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/withdraw")
async def withdraw_from_vault(
    body: WithdrawRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Withdraw from vault. Triggers score penalty and villain arc."""
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    try:
        result = await withdraw(db, user, body.amount)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/summary", response_model=VaultSummaryOut)
async def vault_summary(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get vault balance and stats."""
    summary = await get_vault_summary(db, user.id)
    if not summary:
        raise HTTPException(status_code=404, detail="Vault not initialized")
    return summary
