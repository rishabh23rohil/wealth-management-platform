from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Boolean, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.sqlite import JSON

from app.database import Base


class Entity(Base):
    __tablename__ = "entities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(String(255))
    model_type: Mapped[str] = mapped_column(String(50), nullable=False)  # HOUSEHOLD, PERSON_NODE, TRUST, LLC, FINANCIAL_ACCOUNT, INVESTMENT, REAL_ESTATE, PRIVATE_EQUITY
    ownership_type: Mapped[str] = mapped_column(String(20), default="PERCENT_BASED")
    currency_factor: Mapped[str] = mapped_column(String(3), default="USD")
    custodian: Mapped[Optional[str]] = mapped_column(String(100))
    account_number: Mapped[Optional[str]] = mapped_column(String(100))
    asset_class: Mapped[Optional[str]] = mapped_column(String(50))
    region: Mapped[Optional[str]] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    modified_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    metadata_json: Mapped[Optional[dict]] = mapped_column("metadata", JSON, default=dict)

    # Relationships
    owned_positions = relationship("Position", foreign_keys="Position.owner_entity_id", back_populates="owner", cascade="all, delete-orphan")
    owning_positions = relationship("Position", foreign_keys="Position.owned_entity_id", back_populates="owned", cascade="all, delete-orphan")
    transactions = relationship("Transaction", foreign_keys="Transaction.account_entity_id", back_populates="account")
    holdings = relationship("Holding", foreign_keys="Holding.account_entity_id", back_populates="account")
