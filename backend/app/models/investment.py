"""Investment and Fund models — simulated mutual fund execution."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Fund(Base):
    __tablename__ = "funds"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # equity | debt | hybrid | liquid
    risk_level: Mapped[str] = mapped_column(String(50), nullable=False)  # low | medium | high
    simulated_nav: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    simulated_1y_return: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    simulated_3y_return: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    investments: Mapped[list["Investment"]] = relationship(back_populates="fund")


class Investment(Base):
    __tablename__ = "investments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    fund_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("funds.id"), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    units: Mapped[float] = mapped_column(Numeric(14, 6), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # auto_sweep | manual
    status: Mapped[str] = mapped_column(String(50), default="executed")  # pending | executed | redeemed
    current_value: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="investments")
    fund: Mapped["Fund"] = relationship(back_populates="investments")
