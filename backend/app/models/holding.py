from __future__ import annotations
import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import String, DateTime, Date, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Holding(Base):
    __tablename__ = "holdings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    account_entity_id: Mapped[str] = mapped_column(String(36), ForeignKey("entities.id", ondelete="CASCADE"), nullable=False)
    investment_entity_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("entities.id"))
    ticker: Mapped[Optional[str]] = mapped_column(String(20))
    security_name: Mapped[Optional[str]] = mapped_column(String(255))
    asset_class: Mapped[Optional[str]] = mapped_column(String(50))
    units: Mapped[Optional[float]] = mapped_column(Numeric(18, 8))
    cost_basis: Mapped[Optional[float]] = mapped_column(Numeric(18, 2))
    market_value: Mapped[Optional[float]] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    price_per_unit: Mapped[Optional[float]] = mapped_column(Numeric(18, 6))
    price_date: Mapped[Optional[date]] = mapped_column(Date)
    unrealized_gain_loss: Mapped[Optional[float]] = mapped_column(Numeric(18, 2))
    weight_in_account: Mapped[Optional[float]] = mapped_column(Numeric(10, 6))
    as_of_date: Mapped[date] = mapped_column(Date, nullable=False)
    import_batch_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("import_batches.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    account = relationship("Entity", foreign_keys=[account_entity_id], back_populates="holdings")
    investment = relationship("Entity", foreign_keys=[investment_entity_id])
