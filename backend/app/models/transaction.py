from __future__ import annotations
import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import String, Boolean, DateTime, Date, Numeric, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    account_entity_id: Mapped[str] = mapped_column(String(36), ForeignKey("entities.id", ondelete="CASCADE"), nullable=False)
    investment_entity_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("entities.id"))
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)
    trade_date: Mapped[date] = mapped_column(Date, nullable=False)
    settlement_date: Mapped[Optional[date]] = mapped_column(Date)
    posted_date: Mapped[Optional[date]] = mapped_column(Date)
    units: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    price_per_unit: Mapped[Optional[float]] = mapped_column(Numeric(18, 6))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    fee: Mapped[float] = mapped_column(Numeric(18, 2), default=0)
    description: Mapped[Optional[str]] = mapped_column(Text)
    custodian_ref: Mapped[Optional[str]] = mapped_column(String(100))
    import_batch_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("import_batches.id"))
    is_cancelled: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    modified_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    account = relationship("Entity", foreign_keys=[account_entity_id], back_populates="transactions")
    investment = relationship("Entity", foreign_keys=[investment_entity_id])
