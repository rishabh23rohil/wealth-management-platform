"""Tests for the CSV import pipeline — validates data quality enforcement."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import *
from app.services.import_pipeline import process_import
from app.seed.seed_all import seed_entities, seed_positions


@pytest.fixture
def db():
    """Create a fresh in-memory database for each test."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    # Seed the entities so account references work
    seed_entities(session)
    seed_positions(session)
    session.commit()
    yield session
    session.close()


VALID_CSV = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
SCHWAB-TRUST-001,AAPL,buy,2024-11-15,2024-11-18,50,11250.00,225.00,USD,TXN-T001,Buy 50 AAPL
SCHWAB-TRUST-001,VTI,buy,2024-12-10,2024-12-13,200,52000.00,260.00,USD,TXN-T002,Buy 200 VTI"""


def test_valid_csv_imports_successfully(db):
    result = process_import(db, VALID_CSV, "TRANSACTIONS", "test.csv", is_dry_run=False)
    assert result["status"] == "IMPORT_SUCCESSFUL"
    assert result["successful_rows"] == 2
    assert result["failed_rows"] == 0


def test_dry_run_does_not_write_to_database(db):
    result = process_import(db, VALID_CSV, "TRANSACTIONS", "test.csv", is_dry_run=True)
    assert result["status"] == "DRY_RUN_SUCCESSFUL"
    assert result["successful_rows"] == 2
    # Verify no transactions were actually written
    count = db.query(Transaction).filter(Transaction.import_batch_id != None).count()
    # Only the import batch itself, not transactions
    assert count == 0


def test_invalid_account_reference_flagged(db):
    csv = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
NONEXISTENT-ACCT,AAPL,buy,2024-12-01,,50,11250.00,225.00,USD,TXN-T003,Bad account ref"""
    result = process_import(db, csv, "TRANSACTIONS", "test.csv", is_dry_run=True)
    assert result["failed_rows"] == 1
    errors = [e for e in result["error_details"] if e["severity"] == "ERROR"]
    assert any("Account not found" in e["error"] for e in errors)


def test_future_date_flagged(db):
    csv = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
SCHWAB-TRUST-001,AAPL,buy,2027-12-01,,50,11250.00,225.00,USD,TXN-T004,Future date"""
    result = process_import(db, csv, "TRANSACTIONS", "test.csv", is_dry_run=True)
    assert result["failed_rows"] == 1
    errors = [e for e in result["error_details"] if e["severity"] == "ERROR"]
    assert any("Future date" in e["error"] for e in errors)


def test_settlement_before_trade_flagged(db):
    csv = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
SCHWAB-TRUST-001,AAPL,buy,2024-11-15,2024-11-10,50,11250.00,225.00,USD,TXN-T005,Settlement before trade"""
    result = process_import(db, csv, "TRANSACTIONS", "test.csv", is_dry_run=True)
    assert result["failed_rows"] == 1
    errors = [e for e in result["error_details"] if e["severity"] == "ERROR"]
    assert any("Settlement date" in e["error"] for e in errors)


def test_currency_mismatch_flagged(db):
    csv = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
SCHWAB-TRUST-001,AAPL,buy,2024-11-15,2024-11-18,50,11250.00,225.00,BRL,TXN-T006,Currency mismatch"""
    result = process_import(db, csv, "TRANSACTIONS", "test.csv", is_dry_run=True)
    warnings = [e for e in result["error_details"] if e["severity"] == "WARNING"]
    assert any("Currency mismatch" in w["error"] for w in warnings)


def test_missing_required_field_flagged(db):
    csv = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
SCHWAB-TRUST-001,,buy,2024-12-01,,50,11250.00,225.00,USD,TXN-T007,Missing ticker"""
    result = process_import(db, csv, "TRANSACTIONS", "test.csv", is_dry_run=True)
    assert result["failed_rows"] == 1
    errors = [e for e in result["error_details"] if e["severity"] == "ERROR"]
    assert any("Ticker required" in e["error"] for e in errors)


def test_duplicate_row_detected(db):
    # Import once
    process_import(db, VALID_CSV, "TRANSACTIONS", "test.csv", is_dry_run=False)
    db.commit()
    # Import same data again
    result = process_import(db, VALID_CSV, "TRANSACTIONS", "test2.csv", is_dry_run=True)
    warnings = [e for e in result["error_details"] if e["severity"] == "WARNING"]
    assert any("Duplicate" in w["error"] for w in warnings)


def test_partial_import_on_errors(db):
    csv = """account_id,investment_ticker,transaction_type,trade_date,settlement_date,units,amount,price_per_unit,currency,custodian_ref,description
SCHWAB-TRUST-001,AAPL,buy,2024-11-15,2024-11-18,50,11250.00,225.00,USD,TXN-T008,Valid row
NONEXISTENT-ACCT,AAPL,buy,2024-12-01,,50,11250.00,225.00,USD,TXN-T009,Invalid row
SCHWAB-TRUST-001,VTI,buy,2024-12-10,2024-12-13,200,52000.00,260.00,USD,TXN-T010,Another valid row"""
    result = process_import(db, csv, "TRANSACTIONS", "test.csv", is_dry_run=False)
    assert result["successful_rows"] == 2
    assert result["failed_rows"] == 1


def test_empty_csv_fails(db):
    result = process_import(db, "", "TRANSACTIONS", "empty.csv")
    assert "FAILED" in result["status"]


def test_missing_required_columns_fails(db):
    csv = """investment_ticker,units,amount
AAPL,50,11250"""
    result = process_import(db, csv, "TRANSACTIONS", "bad_cols.csv")
    assert "FAILED" in result["status"]
    assert any("Missing required columns" in e["error"] for e in result["error_details"])
