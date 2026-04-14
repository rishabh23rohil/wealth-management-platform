"""Tests for portfolio calculation and ownership graph."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import *
from app.seed.seed_all import (
    seed_entities, seed_positions, seed_holdings, seed_exchange_rates,
    HOUSEHOLD_ID, CARLOS_ID, SCHWAB_TRUST_ACCT, SCHWAB_JOINT, ANDRES_ID,
)
from app.services.portfolio_calculator import get_portfolio_summary
from app.services.ownership_graph import get_hierarchy, get_children, get_all_descendant_account_ids


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    seed_entities(session)
    seed_positions(session)
    seed_holdings(session)
    seed_exchange_rates(session)
    session.commit()
    yield session
    session.close()


def test_hierarchy_traversal(db):
    """From household, traverse down to find all leaf investments."""
    tree = get_hierarchy(db, HOUSEHOLD_ID)
    assert tree is not None
    assert tree["name"] == "Rodriguez Family Office"
    assert len(tree["children"]) == 3  # Carlos, Maria, Andres


def test_household_has_accounts(db):
    """Household should resolve to multiple financial accounts."""
    accounts = get_all_descendant_account_ids(db, HOUSEHOLD_ID)
    account_ids = [a[0] for a in accounts]
    assert len(account_ids) >= 7  # trust, pershing, individual, ira, itau, joint, llc


def test_joint_account_splits_correctly(db):
    """50/50 joint account: each owner sees 50% of the ownership."""
    # Andres owns 50% of joint
    andres_accounts = get_all_descendant_account_ids(db, ANDRES_ID)
    joint_entries = [(aid, pct) for aid, pct in andres_accounts if aid == SCHWAB_JOINT]
    assert len(joint_entries) == 1
    assert joint_entries[0][1] == 0.5


def test_family_level_portfolio_summary(db):
    """Household total should include all descendant holdings."""
    summary = get_portfolio_summary(db, HOUSEHOLD_ID)
    assert summary["total_market_value"] > 0
    assert summary["entity_name"] == "Rodriguez Family Office"
    assert len(summary["asset_allocation"]) > 0
    assert len(summary["custodian_breakdown"]) > 0


def test_multi_currency_exposure(db):
    """Portfolio should show both USD and BRL currency exposure."""
    summary = get_portfolio_summary(db, HOUSEHOLD_ID)
    currencies = [c["name"] for c in summary["currency_exposure"]]
    assert "USD" in currencies
    assert "BRL" in currencies


def test_asset_allocation_has_multiple_classes(db):
    """Asset allocation should cover equity, fixed income, cash, etc."""
    summary = get_portfolio_summary(db, HOUSEHOLD_ID)
    classes = [a["name"] for a in summary["asset_allocation"]]
    assert "EQUITY" in classes
    assert "CASH" in classes


def test_account_level_summary(db):
    """Individual account summary should work."""
    summary = get_portfolio_summary(db, SCHWAB_TRUST_ACCT)
    assert summary["total_market_value"] > 0
    assert summary["entity_name"] == "Schwab Trust Account"


def test_children_of_household(db):
    children = get_children(db, HOUSEHOLD_ID)
    names = [c["entity"].original_name for c in children]
    assert "Carlos Rodriguez" in names
    assert "Maria Rodriguez" in names
    assert "Andres Rodriguez" in names
