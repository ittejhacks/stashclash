"""Vault service — saves, round-ups, withdrawals, and vault state."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.vault import VaultTransaction, VaultSummary
from app.models.leaderboard import Streak
from app.adapters.simulated.roundup import SimulatedRoundupAdapter
from app.adapters.simulated.payment import SimulatedPaymentAdapter
from app.engine.streak import update_streak_on_save, break_streak
from app.services.scoring_service import recalculate_user_score

roundup_adapter = SimulatedRoundupAdapter()
payment_adapter = SimulatedPaymentAdapter()


async def get_vault_summary(db: AsyncSession, user_id: UUID) -> VaultSummary | None:
    result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user_id))
    return result.scalar_one_or_none()


async def manual_save(db: AsyncSession, user: User, amount: float) -> dict:
    """Add a manual save to the vault."""
    if amount <= 0:
        raise ValueError("Save amount must be positive")

    # Simulate payment
    await payment_adapter.credit(user.id, amount)

    # Create transaction
    tx = VaultTransaction(
        user_id=user.id,
        amount=amount,
        type="manual_save",
        status="completed",
    )
    db.add(tx)

    # Update summary
    summary = await _get_or_create_summary(db, user.id)
    summary.total_balance = float(summary.total_balance) + amount
    summary.total_saved_lifetime = float(summary.total_saved_lifetime) + amount
    summary.save_count_current_cycle += 1
    summary.last_save_at = datetime.now(timezone.utc)

    # Update streak
    streak = await _get_or_create_streak(db, user.id)
    streak_result = await update_streak_on_save(streak)

    # Recalculate score
    await recalculate_user_score(db, user, event="save")

    await db.flush()

    return {
        "amount": amount,
        "new_vault_balance": float(summary.total_balance),
        "transaction_id": tx.id,
        "streak_updated": streak_result.get("streak_incremented", False),
    }


async def roundup_save(db: AsyncSession, user: User, spend_amount: float) -> dict:
    """Simulate a round-up from spending."""
    if spend_amount <= 0:
        raise ValueError("Spend amount must be positive")

    rounded_to, roundup_amount = roundup_adapter.calculate_roundup(spend_amount)

    # Simulate payment
    await payment_adapter.credit(user.id, roundup_amount)

    # Create transaction
    tx = VaultTransaction(
        user_id=user.id,
        amount=roundup_amount,
        type="roundup",
        roundup_original=spend_amount,
        status="completed",
    )
    db.add(tx)

    # Update summary
    summary = await _get_or_create_summary(db, user.id)
    summary.total_balance = float(summary.total_balance) + roundup_amount
    summary.total_saved_lifetime = float(summary.total_saved_lifetime) + roundup_amount
    summary.save_count_current_cycle += 1
    summary.last_save_at = datetime.now(timezone.utc)

    # Update streak
    streak = await _get_or_create_streak(db, user.id)
    await update_streak_on_save(streak)

    # Recalculate score
    await recalculate_user_score(db, user, event="roundup")

    await db.flush()

    return {
        "spend_amount": spend_amount,
        "rounded_to": rounded_to,
        "roundup_amount": roundup_amount,
        "new_vault_balance": float(summary.total_balance),
        "transaction_id": tx.id,
    }


async def withdraw(db: AsyncSession, user: User, amount: float) -> dict:
    """Withdraw from vault — applies score penalty and may break streak."""
    if amount <= 0:
        raise ValueError("Withdrawal amount must be positive")

    summary = await _get_or_create_summary(db, user.id)
    if float(summary.total_balance) < amount:
        raise ValueError("Insufficient vault balance")

    # Simulate debit
    await payment_adapter.debit(user.id, amount)

    # Create transaction
    tx = VaultTransaction(
        user_id=user.id,
        amount=amount,
        type="withdrawal",
        status="completed",
    )
    db.add(tx)

    # Update summary
    summary.total_balance = float(summary.total_balance) - amount
    summary.total_withdrawn = float(summary.total_withdrawn) + amount

    # Break streak and apply penalties
    streak = await _get_or_create_streak(db, user.id)
    streak_penalty = break_streak(streak)

    # Mark villain arc
    user.villain_arc = True
    user.redemption_active = False
    user.redemption_streak = 0

    # Recalculate score with withdrawal penalty
    await recalculate_user_score(db, user, event="withdraw", extra_penalty=streak_penalty)

    await db.flush()

    return {
        "amount": amount,
        "new_vault_balance": float(summary.total_balance),
        "transaction_id": tx.id,
        "score_penalty_applied": True,
        "villain_arc_triggered": True,
    }


async def get_transaction_history(db: AsyncSession, user_id: UUID, limit: int = 20, offset: int = 0) -> list[VaultTransaction]:
    result = await db.execute(
        select(VaultTransaction)
        .where(VaultTransaction.user_id == user_id)
        .order_by(desc(VaultTransaction.created_at))
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def _get_or_create_summary(db: AsyncSession, user_id: UUID) -> VaultSummary:
    result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user_id))
    summary = result.scalar_one_or_none()
    if not summary:
        summary = VaultSummary(user_id=user_id)
        db.add(summary)
        await db.flush()
    return summary


async def _get_or_create_streak(db: AsyncSession, user_id: UUID) -> Streak:
    result = await db.execute(select(Streak).where(Streak.user_id == user_id))
    streak = result.scalar_one_or_none()
    if not streak:
        streak = Streak(user_id=user_id)
        db.add(streak)
        await db.flush()
    return streak
