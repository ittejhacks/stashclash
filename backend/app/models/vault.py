"""Vault models — transactions and per-user summary."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class VaultTransaction(Base):
    __tablename__ = "vault_transactions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # manual_save | roundup | auto_sweep | withdrawal
    roundup_original: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="completed")  # completed | pending | reversed
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="vault_transactions")


class VaultSummary(Base):
    __tablename__ = "vault_summaries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)
    total_balance: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    total_saved_lifetime: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    total_withdrawn: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    save_count_current_cycle: Mapped[int] = mapped_column(Integer, default=0)
    last_save_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cycle_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    cycle_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="vault_summary")
