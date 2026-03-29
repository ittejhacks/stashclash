"""Transactions router — vault transaction history."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.vault import VaultTransactionOut
from app.services.vault_service import get_transaction_history

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[VaultTransactionOut])
async def list_transactions(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated vault transaction history."""
    transactions = await get_transaction_history(db, user.id, limit, offset)
    return transactions
