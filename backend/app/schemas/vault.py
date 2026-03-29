"""Vault request/response schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ManualSaveRequest(BaseModel):
    amount: float  # must be positive


class RoundupRequest(BaseModel):
    spend_amount: float  # the actual amount spent


class WithdrawRequest(BaseModel):
    amount: float


class VaultTransactionOut(BaseModel):
    id: UUID
    amount: float
    type: str
    roundup_original: float | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class RoundupResponse(BaseModel):
    spend_amount: float
    rounded_to: float
    roundup_amount: float
    new_vault_balance: float
    transaction_id: UUID


class VaultSummaryOut(BaseModel):
    total_balance: float
    total_saved_lifetime: float
    total_withdrawn: float
    save_count_current_cycle: int
    last_save_at: datetime | None
    cycle_start: datetime
    cycle_end: datetime | None

    model_config = {"from_attributes": True}


class SaveResponse(BaseModel):
    amount: float
    new_vault_balance: float
    transaction_id: UUID
    streak_updated: bool
