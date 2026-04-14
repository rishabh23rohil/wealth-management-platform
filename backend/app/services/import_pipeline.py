"""
CSV Import Pipeline — the core of the operations role.
Multi-step: Parse → Validate → Cleanse → Deduplicate → Import or Report.
"""
import csv
import io
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.entity import Entity
from app.models.transaction import Transaction
from app.models.holding import Holding
from app.models.import_batch import ImportBatch
from app.models.audit_trail import AuditTrail
from app.services.data_cleansing import (
    normalize_ticker, normalize_currency, normalize_date,
    normalize_amount, compute_row_hash,
)


TRANSACTION_REQUIRED_COLUMNS = {
    "account_id", "transaction_type", "trade_date", "amount",
}
TRANSACTION_ALL_COLUMNS = {
    "account_id", "investment_ticker", "transaction_type", "trade_date",
    "settlement_date", "units", "amount", "price_per_unit", "currency",
    "custodian_ref", "description",
}

HOLDINGS_REQUIRED_COLUMNS = {
    "account_id", "ticker", "as_of_date", "market_value",
}
HOLDINGS_ALL_COLUMNS = {
    "account_id", "ticker", "security_name", "asset_class", "units",
    "cost_basis", "market_value", "price_per_unit", "currency", "as_of_date",
}


def process_import(
    db: Session,
    file_content: str,
    import_type: str,
    file_name: str,
    is_dry_run: bool = False,
    imported_by: str = "system",
) -> dict:
    """
    Main import pipeline entry point.
    Returns detailed results with errors, warnings, and imported row counts.
    """
    # Create import batch record
    batch = ImportBatch(
        import_type=import_type,
        file_name=file_name,
        status="VALIDATING",
        is_dry_run=is_dry_run,
        imported_by=imported_by,
    )
    db.add(batch)
    db.flush()

    try:
        reader = csv.DictReader(io.StringIO(file_content))
        rows = list(reader)
    except Exception as e:
        batch.status = "VALIDATION_FAILED"
        batch.error_details = [{"row": 0, "field": "file", "error": f"CSV parse error: {str(e)}", "severity": "ERROR"}]
        batch.completed_at = datetime.utcnow()
        db.commit()
        return _batch_to_result(batch)

    batch.total_rows = len(rows)

    if not rows:
        batch.status = "VALIDATION_FAILED"
        batch.error_details = [{"row": 0, "field": "file", "error": "Empty CSV file", "severity": "ERROR"}]
        batch.completed_at = datetime.utcnow()
        db.commit()
        return _batch_to_result(batch)

    # Step 1: Schema validation
    actual_columns = set(rows[0].keys()) if rows else set()
    if import_type == "TRANSACTIONS":
        required = TRANSACTION_REQUIRED_COLUMNS
        known = TRANSACTION_ALL_COLUMNS
    elif import_type == "HOLDINGS":
        required = HOLDINGS_REQUIRED_COLUMNS
        known = HOLDINGS_ALL_COLUMNS
    else:
        batch.status = "VALIDATION_FAILED"
        batch.error_details = [{"row": 0, "field": "import_type", "error": f"Unsupported import type: {import_type}", "severity": "ERROR"}]
        batch.completed_at = datetime.utcnow()
        db.commit()
        return _batch_to_result(batch)

    missing_cols = required - actual_columns
    if missing_cols:
        batch.status = "VALIDATION_FAILED"
        batch.error_details = [{"row": 0, "field": "columns", "error": f"Missing required columns: {', '.join(sorted(missing_cols))}", "severity": "ERROR"}]
        batch.completed_at = datetime.utcnow()
        db.commit()
        return _batch_to_result(batch)

    unknown_cols = actual_columns - known
    warnings_header = []
    if unknown_cols:
        warnings_header.append({"row": 0, "field": "columns", "error": f"Unknown columns ignored: {', '.join(sorted(unknown_cols))}", "severity": "WARNING"})

    # Step 2-3: Row-level validation + cleansing
    if import_type == "TRANSACTIONS":
        result = _validate_and_import_transactions(db, rows, batch, is_dry_run, warnings_header)
    else:
        result = _validate_and_import_holdings(db, rows, batch, is_dry_run, warnings_header)

    batch.completed_at = datetime.utcnow()
    db.commit()
    return _batch_to_result(batch)


def _validate_and_import_transactions(
    db: Session, rows: list[dict], batch: ImportBatch, is_dry_run: bool, extra_warnings: list
) -> None:
    errors = list(extra_warnings)
    valid_rows = []
    existing_hashes = set()

    # Pre-load account numbers for reference validation
    accounts = db.query(Entity).filter(Entity.model_type == "FINANCIAL_ACCOUNT").all()
    account_map = {a.account_number: a for a in accounts if a.account_number}

    # Pre-load existing transaction hashes for dedup
    # Build reverse map: entity_id -> account_number for consistent hashing
    entity_to_acct_num = {a.id: a.account_number for a in accounts if a.account_number}
    existing_txns = db.query(Transaction).all()
    for t in existing_txns:
        acct_num = entity_to_acct_num.get(t.account_entity_id, str(t.account_entity_id))
        h = compute_row_hash(
            acct_num, str(t.trade_date),
            t.transaction_type, str(t.amount), ""
        )
        existing_hashes.add(h)

    for i, row in enumerate(rows, start=1):
        row_errors = []
        row_warnings = []

        # --- Required field checks ---
        account_id_raw = row.get("account_id", "").strip()
        if not account_id_raw:
            row_errors.append({"row": i, "field": "account_id", "error": "Account ID is required", "severity": "ERROR"})

        txn_type = row.get("transaction_type", "").strip().lower()
        if not txn_type:
            row_errors.append({"row": i, "field": "transaction_type", "error": "Transaction type is required", "severity": "ERROR"})

        # --- Date validation ---
        trade_date, date_err = normalize_date(row.get("trade_date"))
        if date_err:
            row_errors.append({"row": i, "field": "trade_date", "error": date_err, "severity": "ERROR"})

        settlement_date = None
        if row.get("settlement_date", "").strip():
            settlement_date, settle_err = normalize_date(row.get("settlement_date"))
            if settle_err:
                row_warnings.append({"row": i, "field": "settlement_date", "error": settle_err, "severity": "WARNING"})
            elif trade_date and settlement_date and settlement_date < trade_date:
                row_errors.append({"row": i, "field": "settlement_date", "error": f"Settlement date ({settlement_date}) before trade date ({trade_date})", "severity": "ERROR"})

        # --- Amount ---
        amount, amt_err = normalize_amount(row.get("amount"))
        if amt_err:
            row_errors.append({"row": i, "field": "amount", "error": amt_err, "severity": "ERROR"})
        elif amount and abs(amount) > 100_000_000:
            row_warnings.append({"row": i, "field": "amount", "error": f"Unusually large amount: {amount}", "severity": "WARNING"})

        # --- Ticker ---
        ticker_raw = row.get("investment_ticker", "").strip()
        ticker = None
        if ticker_raw:
            ticker, tick_warn = normalize_ticker(ticker_raw)
            if tick_warn and not ticker:
                row_errors.append({"row": i, "field": "investment_ticker", "error": tick_warn, "severity": "ERROR"})
            elif tick_warn:
                row_warnings.append({"row": i, "field": "investment_ticker", "error": tick_warn, "severity": "WARNING"})
        elif txn_type in ("buy", "sell", "dividend", "cash_dividend"):
            row_errors.append({"row": i, "field": "investment_ticker", "error": "Ticker required for buy/sell/dividend transactions", "severity": "ERROR"})

        # --- Currency ---
        currency, curr_err = normalize_currency(row.get("currency", "USD"))
        if curr_err and not currency:
            row_errors.append({"row": i, "field": "currency", "error": curr_err, "severity": "ERROR"})

        # --- Account reference check ---
        account_entity = None
        if account_id_raw and account_id_raw not in account_map:
            row_errors.append({"row": i, "field": "account_id", "error": f"Account not found: {account_id_raw}", "severity": "ERROR"})
        elif account_id_raw:
            account_entity = account_map[account_id_raw]
            # Currency consistency check
            if currency and account_entity.currency_factor and currency != account_entity.currency_factor:
                row_warnings.append({"row": i, "field": "currency", "error": f"Currency mismatch: transaction is {currency}, account is {account_entity.currency_factor}", "severity": "WARNING"})

        # --- Units / price ---
        units = None
        if row.get("units", "").strip():
            units, u_err = normalize_amount(row.get("units"))
            if u_err:
                row_warnings.append({"row": i, "field": "units", "error": u_err, "severity": "WARNING"})

        price_per_unit = None
        if row.get("price_per_unit", "").strip():
            price_per_unit, p_err = normalize_amount(row.get("price_per_unit"))
            if p_err:
                row_warnings.append({"row": i, "field": "price_per_unit", "error": p_err, "severity": "WARNING"})

        # --- Deduplication ---
        if not row_errors and trade_date and amount:
            row_hash = compute_row_hash(account_id_raw, str(trade_date), txn_type, str(amount), "")
            if row_hash in existing_hashes:
                row_warnings.append({"row": i, "field": "*", "error": "Duplicate transaction detected — will be skipped", "severity": "WARNING"})
                errors.extend(row_warnings)
                batch.warning_rows += 1
                continue
            existing_hashes.add(row_hash)

        if row_errors:
            errors.extend(row_errors)
            errors.extend(row_warnings)
            batch.failed_rows += 1
        else:
            errors.extend(row_warnings)
            if row_warnings:
                batch.warning_rows += 1
            valid_rows.append({
                "account_entity_id": account_entity.id if account_entity else None,
                "transaction_type": txn_type,
                "trade_date": trade_date,
                "settlement_date": settlement_date,
                "units": float(units) if units else None,
                "amount": float(amount) if amount else 0,
                "price_per_unit": float(price_per_unit) if price_per_unit else None,
                "currency": currency or "USD",
                "description": row.get("description", ""),
                "custodian_ref": row.get("custodian_ref", ""),
                "ticker": ticker,
            })

    # Step 4: Import or report
    if not is_dry_run and valid_rows:
        for vr in valid_rows:
            txn = Transaction(
                account_entity_id=vr["account_entity_id"],
                transaction_type=vr["transaction_type"],
                trade_date=vr["trade_date"],
                settlement_date=vr["settlement_date"],
                units=vr["units"],
                amount=vr["amount"],
                price_per_unit=vr["price_per_unit"],
                currency=vr["currency"],
                description=vr["description"],
                custodian_ref=vr["custodian_ref"],
                import_batch_id=batch.id,
            )
            db.add(txn)
            db.flush()

            # Audit trail
            db.add(AuditTrail(
                entity_type="transaction", entity_id=txn.id,
                action="CREATE", changed_by=batch.imported_by,
                change_source="import", import_batch_id=batch.id,
            ))

        batch.successful_rows = len(valid_rows)
    elif is_dry_run:
        batch.successful_rows = len(valid_rows)

    batch.error_details = errors

    if batch.failed_rows > 0:
        batch.status = "DRY_RUN_SUCCESSFUL" if is_dry_run else "ERRORS_READY_FOR_REVIEW"
    elif batch.warning_rows > 0:
        batch.status = "DRY_RUN_SUCCESSFUL" if is_dry_run else "WARNINGS_READY_FOR_REVIEW"
    else:
        batch.status = "DRY_RUN_SUCCESSFUL" if is_dry_run else "IMPORT_SUCCESSFUL"


def _validate_and_import_holdings(
    db: Session, rows: list[dict], batch: ImportBatch, is_dry_run: bool, extra_warnings: list
) -> None:
    errors = list(extra_warnings)
    valid_rows = []

    accounts = db.query(Entity).filter(Entity.model_type == "FINANCIAL_ACCOUNT").all()
    account_map = {a.account_number: a for a in accounts if a.account_number}

    for i, row in enumerate(rows, start=1):
        row_errors = []
        row_warnings = []

        account_id_raw = row.get("account_id", "").strip()
        if not account_id_raw:
            row_errors.append({"row": i, "field": "account_id", "error": "Account ID is required", "severity": "ERROR"})

        ticker_raw = row.get("ticker", "").strip()
        ticker, tick_warn = normalize_ticker(ticker_raw)
        if tick_warn and not ticker:
            row_errors.append({"row": i, "field": "ticker", "error": tick_warn, "severity": "ERROR"})
        elif tick_warn:
            row_warnings.append({"row": i, "field": "ticker", "error": tick_warn, "severity": "WARNING"})

        as_of_date, date_err = normalize_date(row.get("as_of_date"))
        if date_err:
            row_errors.append({"row": i, "field": "as_of_date", "error": date_err, "severity": "ERROR"})

        market_value, mv_err = normalize_amount(row.get("market_value"))
        if mv_err:
            row_errors.append({"row": i, "field": "market_value", "error": mv_err, "severity": "ERROR"})

        cost_basis, _ = normalize_amount(row.get("cost_basis", "0"))
        units, _ = normalize_amount(row.get("units", "0"))
        price_per_unit, _ = normalize_amount(row.get("price_per_unit", "0"))
        currency, curr_err = normalize_currency(row.get("currency", "USD"))

        account_entity = None
        if account_id_raw and account_id_raw not in account_map:
            row_errors.append({"row": i, "field": "account_id", "error": f"Account not found: {account_id_raw}", "severity": "ERROR"})
        elif account_id_raw:
            account_entity = account_map[account_id_raw]

        # Reconciliation: check price × units vs market_value
        if units and price_per_unit and market_value:
            calculated = units * price_per_unit
            if abs(float(calculated) - float(market_value)) / max(float(market_value), 1) > 0.01:
                row_warnings.append({"row": i, "field": "market_value", "error": f"Price×Units ({calculated}) differs from market_value ({market_value}) by >1%", "severity": "WARNING"})

        if row_errors:
            errors.extend(row_errors)
            errors.extend(row_warnings)
            batch.failed_rows += 1
        else:
            errors.extend(row_warnings)
            if row_warnings:
                batch.warning_rows += 1
            valid_rows.append({
                "account_entity_id": account_entity.id if account_entity else None,
                "ticker": ticker,
                "security_name": row.get("security_name", ""),
                "asset_class": row.get("asset_class", ""),
                "units": float(units) if units else 0,
                "cost_basis": float(cost_basis) if cost_basis else 0,
                "market_value": float(market_value) if market_value else 0,
                "price_per_unit": float(price_per_unit) if price_per_unit else 0,
                "currency": currency or "USD",
                "as_of_date": as_of_date,
            })

    if not is_dry_run and valid_rows:
        for vr in valid_rows:
            mv = vr["market_value"]
            cb = vr["cost_basis"]
            h = Holding(
                account_entity_id=vr["account_entity_id"],
                ticker=vr["ticker"],
                security_name=vr["security_name"],
                asset_class=vr["asset_class"],
                units=vr["units"],
                cost_basis=cb,
                market_value=mv,
                price_per_unit=vr["price_per_unit"],
                currency=vr["currency"],
                as_of_date=vr["as_of_date"],
                unrealized_gain_loss=round(mv - cb, 2),
                import_batch_id=batch.id,
            )
            db.add(h)
            db.flush()

            db.add(AuditTrail(
                entity_type="holding", entity_id=h.id,
                action="CREATE", changed_by=batch.imported_by,
                change_source="import", import_batch_id=batch.id,
            ))

        batch.successful_rows = len(valid_rows)
    elif is_dry_run:
        batch.successful_rows = len(valid_rows)

    batch.error_details = errors

    if batch.failed_rows > 0:
        batch.status = "DRY_RUN_SUCCESSFUL" if is_dry_run else "ERRORS_READY_FOR_REVIEW"
    elif batch.warning_rows > 0:
        batch.status = "DRY_RUN_SUCCESSFUL" if is_dry_run else "WARNINGS_READY_FOR_REVIEW"
    else:
        batch.status = "DRY_RUN_SUCCESSFUL" if is_dry_run else "IMPORT_SUCCESSFUL"


def _batch_to_result(batch: ImportBatch) -> dict:
    return {
        "id": batch.id,
        "import_type": batch.import_type,
        "file_name": batch.file_name,
        "status": batch.status,
        "is_dry_run": batch.is_dry_run,
        "total_rows": batch.total_rows,
        "successful_rows": batch.successful_rows,
        "failed_rows": batch.failed_rows,
        "warning_rows": batch.warning_rows,
        "error_details": batch.error_details or [],
        "started_at": str(batch.started_at) if batch.started_at else None,
        "completed_at": str(batch.completed_at) if batch.completed_at else None,
    }
