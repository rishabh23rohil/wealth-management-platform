"""
Seed script — populates the database with the Rodriguez Family Office demo data.
Run: python -m app.seed.seed_all
"""
import uuid
import hashlib
import random
from datetime import date, datetime, timedelta
from decimal import Decimal

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.database import engine, SessionLocal, Base
from app.models import (
    Entity, Position, Transaction, Holding, HistoricalPrice,
    ExchangeRate, ImportBatch, AuditTrail, User, ValidationRule,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------------------------------------------------------------------
# Deterministic UUIDs so we can reference them across seed functions
# ---------------------------------------------------------------------------
def _uid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"wealthgraph.{name}"))


# Entity IDs
HOUSEHOLD_ID = _uid("rodriguez-household")
CARLOS_ID = _uid("carlos-rodriguez")
MARIA_ID = _uid("maria-rodriguez")
ANDRES_ID = _uid("andres-rodriguez")
TRUST_ID = _uid("carlos-irrevocable-trust")
LLC_ID = _uid("rodriguez-ventures-llc")

SCHWAB_TRUST_ACCT = _uid("schwab-trust-account")
PERSHING_TRUST_ACCT = _uid("pershing-trust-account")
SCHWAB_INDIVIDUAL = _uid("schwab-individual-brokerage")
FIDELITY_IRA = _uid("fidelity-ira")
ITAU_ACCT = _uid("itau-account")
SCHWAB_JOINT = _uid("schwab-joint-account")
LLC_OPERATING = _uid("llc-operating-account")

# Investment entity IDs
INV_AAPL = _uid("inv-aapl")
INV_VTI = _uid("inv-vti")
INV_BND = _uid("inv-bnd")
INV_CASH_TRUST = _uid("inv-cash-schwab-trust")
INV_MSFT = _uid("inv-msft")
INV_GOOGL = _uid("inv-googl")
INV_AMZN = _uid("inv-amzn")
INV_JPM = _uid("inv-jpm")
INV_CASH_IND = _uid("inv-cash-schwab-ind")
INV_VTI_IRA = _uid("inv-vti-ira")
INV_VXUS = _uid("inv-vxus")
INV_PETR4 = _uid("inv-petr4")
INV_VALE3 = _uid("inv-vale3")
INV_TSLA = _uid("inv-tsla")
INV_NVDA = _uid("inv-nvda")
INV_CASH_LLC = _uid("inv-cash-llc")
INV_MIAMI_RE = _uid("inv-miami-condo")
INV_LATAM_PE = _uid("inv-latam-pe-fund")

# Account number mapping for CSV references
ACCOUNT_NUMBER_MAP = {
    SCHWAB_TRUST_ACCT: "SCHWAB-TRUST-001",
    PERSHING_TRUST_ACCT: "PERSHING-TRUST-001",
    SCHWAB_INDIVIDUAL: "SCHWAB-IND-001",
    FIDELITY_IRA: "FIDELITY-IRA-001",
    ITAU_ACCT: "ITAU-001",
    SCHWAB_JOINT: "SCHWAB-JOINT-001",
    LLC_OPERATING: "SCHWAB-LLC-001",
}

# User IDs
ADMIN_USER_ID = _uid("user-admin")
ADVISOR_USER_ID = _uid("user-advisor")
OPS_USER_ID = _uid("user-operations")


# ---------------------------------------------------------------------------
# Seed functions
# ---------------------------------------------------------------------------

def seed_entities(db: Session):
    """Create the full Rodriguez family ownership tree."""
    entities = [
        # Household
        Entity(id=HOUSEHOLD_ID, original_name="Rodriguez Family Office", display_name="Rodriguez Family Office",
               model_type="HOUSEHOLD", currency_factor="USD", region="US"),

        # Clients
        Entity(id=CARLOS_ID, original_name="Carlos Rodriguez", display_name="Carlos Rodriguez",
               model_type="PERSON_NODE", currency_factor="USD", region="US",
               metadata_json={"age": 62, "role": "Patriarch", "citizenship": "Venezuela/US"}),
        Entity(id=MARIA_ID, original_name="Maria Rodriguez", display_name="Maria Rodriguez",
               model_type="PERSON_NODE", currency_factor="USD", region="LATAM",
               metadata_json={"age": 58, "role": "Spouse", "citizenship": "Brazil/US"}),
        Entity(id=ANDRES_ID, original_name="Andres Rodriguez", display_name="Andres Rodriguez",
               model_type="PERSON_NODE", currency_factor="USD", region="US",
               metadata_json={"age": 34, "role": "Son"}),

        # Trust & LLC
        Entity(id=TRUST_ID, original_name="Carlos Rodriguez Irrevocable Trust",
               display_name="Carlos Irrevocable Trust", model_type="TRUST", currency_factor="USD"),
        Entity(id=LLC_ID, original_name="Rodriguez Ventures LLC", display_name="Rodriguez Ventures LLC",
               model_type="LLC", currency_factor="USD"),

        # Financial Accounts
        Entity(id=SCHWAB_TRUST_ACCT, original_name="Schwab Trust Account", model_type="FINANCIAL_ACCOUNT",
               currency_factor="USD", custodian="Schwab", account_number="SCHWAB-TRUST-001"),
        Entity(id=PERSHING_TRUST_ACCT, original_name="Pershing Trust Account", model_type="FINANCIAL_ACCOUNT",
               currency_factor="USD", custodian="Pershing", account_number="PERSHING-TRUST-001"),
        Entity(id=SCHWAB_INDIVIDUAL, original_name="Schwab Individual Brokerage", model_type="FINANCIAL_ACCOUNT",
               currency_factor="USD", custodian="Schwab", account_number="SCHWAB-IND-001"),
        Entity(id=FIDELITY_IRA, original_name="Fidelity IRA", model_type="FINANCIAL_ACCOUNT",
               currency_factor="USD", custodian="Fidelity", account_number="FIDELITY-IRA-001"),
        Entity(id=ITAU_ACCT, original_name="Itaú Account", model_type="FINANCIAL_ACCOUNT",
               currency_factor="BRL", custodian="Itaú", account_number="ITAU-001"),
        Entity(id=SCHWAB_JOINT, original_name="Schwab Joint Account", model_type="FINANCIAL_ACCOUNT",
               currency_factor="USD", custodian="Schwab", account_number="SCHWAB-JOINT-001"),
        Entity(id=LLC_OPERATING, original_name="LLC Operating Account", model_type="FINANCIAL_ACCOUNT",
               currency_factor="USD", custodian="Schwab", account_number="SCHWAB-LLC-001"),

        # Investments
        Entity(id=INV_AAPL, original_name="Apple Inc", display_name="AAPL", model_type="INVESTMENT",
               asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_VTI, original_name="Vanguard Total Stock Market ETF", display_name="VTI",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_BND, original_name="Vanguard Total Bond Market ETF", display_name="BND",
               model_type="INVESTMENT", asset_class="FIXED_INCOME", currency_factor="USD"),
        Entity(id=INV_CASH_TRUST, original_name="Cash - Schwab Trust", display_name="CASH",
               model_type="INVESTMENT", asset_class="CASH", currency_factor="USD"),
        Entity(id=INV_MSFT, original_name="Microsoft Corp", display_name="MSFT",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_GOOGL, original_name="Alphabet Inc", display_name="GOOGL",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_AMZN, original_name="Amazon.com Inc", display_name="AMZN",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_JPM, original_name="JPMorgan Chase & Co", display_name="JPM",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_CASH_IND, original_name="Cash - Schwab Individual", display_name="CASH",
               model_type="INVESTMENT", asset_class="CASH", currency_factor="USD"),
        Entity(id=INV_VTI_IRA, original_name="Vanguard Total Stock Market ETF (IRA)", display_name="VTI",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_VXUS, original_name="Vanguard Total Intl Stock ETF", display_name="VXUS",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_PETR4, original_name="Petrobras PN", display_name="PETR4",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="BRL"),
        Entity(id=INV_VALE3, original_name="Vale SA", display_name="VALE3",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="BRL"),
        Entity(id=INV_TSLA, original_name="Tesla Inc", display_name="TSLA",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_NVDA, original_name="NVIDIA Corp", display_name="NVDA",
               model_type="INVESTMENT", asset_class="EQUITY", currency_factor="USD"),
        Entity(id=INV_CASH_LLC, original_name="Cash - LLC Operating", display_name="CASH",
               model_type="INVESTMENT", asset_class="CASH", currency_factor="USD"),

        # Real Estate & PE
        Entity(id=INV_MIAMI_RE, original_name="Miami Beach Condo", display_name="Miami Beach Condo",
               model_type="REAL_ESTATE", asset_class="REAL_ESTATE", currency_factor="USD",
               metadata_json={"address": "1500 Ocean Drive, Miami Beach, FL", "purchase_date": "2018-06-15"}),
        Entity(id=INV_LATAM_PE, original_name="LatAm Growth Fund III", display_name="LatAm Growth Fund III",
               model_type="PRIVATE_EQUITY", asset_class="PRIVATE_EQUITY", currency_factor="USD",
               ownership_type="VALUE_BASED",
               metadata_json={"fund_manager": "Patria Investments", "vintage_year": 2022}),
    ]
    db.add_all(entities)
    db.flush()


def seed_positions(db: Session):
    """Wire up ownership graph: Household → Clients → Trusts/Accounts → Investments."""
    positions = [
        # Household owns clients
        Position(owner_entity_id=HOUSEHOLD_ID, owned_entity_id=CARLOS_ID, ownership_percentage=100, inception_date=date(2020, 1, 1)),
        Position(owner_entity_id=HOUSEHOLD_ID, owned_entity_id=MARIA_ID, ownership_percentage=100, inception_date=date(2020, 1, 1)),
        Position(owner_entity_id=HOUSEHOLD_ID, owned_entity_id=ANDRES_ID, ownership_percentage=100, inception_date=date(2020, 1, 1)),

        # Carlos owns trust, individual account, real estate, PE
        Position(owner_entity_id=CARLOS_ID, owned_entity_id=TRUST_ID, ownership_percentage=100, inception_date=date(2019, 3, 1)),
        Position(owner_entity_id=CARLOS_ID, owned_entity_id=SCHWAB_INDIVIDUAL, ownership_percentage=100, inception_date=date(2018, 1, 15)),
        Position(owner_entity_id=CARLOS_ID, owned_entity_id=INV_MIAMI_RE, ownership_percentage=100, value=2100000, inception_date=date(2018, 6, 15)),
        Position(owner_entity_id=CARLOS_ID, owned_entity_id=INV_LATAM_PE, ownership_percentage=100, value=500000, inception_date=date(2022, 9, 1)),

        # Trust owns accounts
        Position(owner_entity_id=TRUST_ID, owned_entity_id=SCHWAB_TRUST_ACCT, ownership_percentage=100, inception_date=date(2019, 3, 15)),
        Position(owner_entity_id=TRUST_ID, owned_entity_id=PERSHING_TRUST_ACCT, ownership_percentage=100, inception_date=date(2019, 4, 1)),

        # Schwab Trust Account → Investments
        Position(owner_entity_id=SCHWAB_TRUST_ACCT, owned_entity_id=INV_AAPL, ownership_percentage=100),
        Position(owner_entity_id=SCHWAB_TRUST_ACCT, owned_entity_id=INV_VTI, ownership_percentage=100),
        Position(owner_entity_id=SCHWAB_TRUST_ACCT, owned_entity_id=INV_BND, ownership_percentage=100),
        Position(owner_entity_id=SCHWAB_TRUST_ACCT, owned_entity_id=INV_CASH_TRUST, ownership_percentage=100),

        # Pershing Trust Account → Investments
        Position(owner_entity_id=PERSHING_TRUST_ACCT, owned_entity_id=INV_MSFT, ownership_percentage=100),
        Position(owner_entity_id=PERSHING_TRUST_ACCT, owned_entity_id=INV_GOOGL, ownership_percentage=100),

        # Schwab Individual → Investments
        Position(owner_entity_id=SCHWAB_INDIVIDUAL, owned_entity_id=INV_AMZN, ownership_percentage=100),
        Position(owner_entity_id=SCHWAB_INDIVIDUAL, owned_entity_id=INV_JPM, ownership_percentage=100),
        Position(owner_entity_id=SCHWAB_INDIVIDUAL, owned_entity_id=INV_CASH_IND, ownership_percentage=100),

        # Maria owns Fidelity IRA + Itaú
        Position(owner_entity_id=MARIA_ID, owned_entity_id=FIDELITY_IRA, ownership_percentage=100, inception_date=date(2017, 5, 1)),
        Position(owner_entity_id=MARIA_ID, owned_entity_id=ITAU_ACCT, ownership_percentage=100, inception_date=date(2015, 2, 1)),

        # Fidelity IRA → Investments
        Position(owner_entity_id=FIDELITY_IRA, owned_entity_id=INV_VTI_IRA, ownership_percentage=100),
        Position(owner_entity_id=FIDELITY_IRA, owned_entity_id=INV_VXUS, ownership_percentage=100),

        # Itaú → Brazilian investments
        Position(owner_entity_id=ITAU_ACCT, owned_entity_id=INV_PETR4, ownership_percentage=100),
        Position(owner_entity_id=ITAU_ACCT, owned_entity_id=INV_VALE3, ownership_percentage=100),

        # Andres — joint account (50/50 with Carlos) + LLC
        Position(owner_entity_id=ANDRES_ID, owned_entity_id=SCHWAB_JOINT, ownership_percentage=50, inception_date=date(2023, 1, 10)),
        Position(owner_entity_id=CARLOS_ID, owned_entity_id=SCHWAB_JOINT, ownership_percentage=50, inception_date=date(2023, 1, 10)),
        Position(owner_entity_id=ANDRES_ID, owned_entity_id=LLC_ID, ownership_percentage=100, inception_date=date(2022, 6, 1)),

        # Joint account → Investments
        Position(owner_entity_id=SCHWAB_JOINT, owned_entity_id=INV_TSLA, ownership_percentage=100),
        Position(owner_entity_id=SCHWAB_JOINT, owned_entity_id=INV_NVDA, ownership_percentage=100),

        # LLC → Operating Account → Cash
        Position(owner_entity_id=LLC_ID, owned_entity_id=LLC_OPERATING, ownership_percentage=100, inception_date=date(2022, 6, 15)),
        Position(owner_entity_id=LLC_OPERATING, owned_entity_id=INV_CASH_LLC, ownership_percentage=100),
    ]
    db.add_all(positions)
    db.flush()


def seed_holdings(db: Session):
    """Seed Q1 2025 holdings snapshot."""
    as_of = date(2025, 3, 31)
    holdings = [
        # Schwab Trust
        Holding(account_entity_id=SCHWAB_TRUST_ACCT, investment_entity_id=INV_AAPL, ticker="AAPL",
                security_name="Apple Inc", asset_class="EQUITY", units=150, cost_basis=33750,
                market_value=35250, price_per_unit=235, price_date=as_of, currency="USD",
                unrealized_gain_loss=1500, weight_in_account=15.2, as_of_date=as_of),
        Holding(account_entity_id=SCHWAB_TRUST_ACCT, investment_entity_id=INV_VTI, ticker="VTI",
                security_name="Vanguard Total Stock Market ETF", asset_class="EQUITY", units=500,
                cost_basis=125000, market_value=137500, price_per_unit=275, price_date=as_of, currency="USD",
                unrealized_gain_loss=12500, weight_in_account=59.3, as_of_date=as_of),
        Holding(account_entity_id=SCHWAB_TRUST_ACCT, investment_entity_id=INV_BND, ticker="BND",
                security_name="Vanguard Total Bond Market ETF", asset_class="FIXED_INCOME", units=300,
                cost_basis=21900, market_value=21600, price_per_unit=72, price_date=as_of, currency="USD",
                unrealized_gain_loss=-300, weight_in_account=9.3, as_of_date=as_of),
        Holding(account_entity_id=SCHWAB_TRUST_ACCT, investment_entity_id=INV_CASH_TRUST, ticker="CASH",
                security_name="Cash", asset_class="CASH", units=1, cost_basis=37500,
                market_value=37500, price_per_unit=37500, price_date=as_of, currency="USD",
                unrealized_gain_loss=0, weight_in_account=16.2, as_of_date=as_of),

        # Pershing Trust
        Holding(account_entity_id=PERSHING_TRUST_ACCT, investment_entity_id=INV_MSFT, ticker="MSFT",
                security_name="Microsoft Corp", asset_class="EQUITY", units=200, cost_basis=72000,
                market_value=84000, price_per_unit=420, price_date=as_of, currency="USD",
                unrealized_gain_loss=12000, weight_in_account=58.0, as_of_date=as_of),
        Holding(account_entity_id=PERSHING_TRUST_ACCT, investment_entity_id=INV_GOOGL, ticker="GOOGL",
                security_name="Alphabet Inc", asset_class="EQUITY", units=100, cost_basis=54000,
                market_value=60800, price_per_unit=608, price_date=as_of, currency="USD",
                unrealized_gain_loss=6800, weight_in_account=42.0, as_of_date=as_of),

        # Schwab Individual
        Holding(account_entity_id=SCHWAB_INDIVIDUAL, investment_entity_id=INV_AMZN, ticker="AMZN",
                security_name="Amazon.com Inc", asset_class="EQUITY", units=75, cost_basis=12750,
                market_value=14250, price_per_unit=190, price_date=as_of, currency="USD",
                unrealized_gain_loss=1500, weight_in_account=11.8, as_of_date=as_of),
        Holding(account_entity_id=SCHWAB_INDIVIDUAL, investment_entity_id=INV_JPM, ticker="JPM",
                security_name="JPMorgan Chase & Co", asset_class="EQUITY", units=400, cost_basis=68000,
                market_value=84000, price_per_unit=210, price_date=as_of, currency="USD",
                unrealized_gain_loss=16000, weight_in_account=69.5, as_of_date=as_of),
        Holding(account_entity_id=SCHWAB_INDIVIDUAL, investment_entity_id=INV_CASH_IND, ticker="CASH",
                security_name="Cash", asset_class="CASH", units=1, cost_basis=22600,
                market_value=22600, price_per_unit=22600, price_date=as_of, currency="USD",
                unrealized_gain_loss=0, weight_in_account=18.7, as_of_date=as_of),

        # Fidelity IRA
        Holding(account_entity_id=FIDELITY_IRA, investment_entity_id=INV_VTI_IRA, ticker="VTI",
                security_name="Vanguard Total Stock Market ETF", asset_class="EQUITY", units=800,
                cost_basis=192000, market_value=220000, price_per_unit=275, price_date=as_of, currency="USD",
                unrealized_gain_loss=28000, weight_in_account=68.8, as_of_date=as_of),
        Holding(account_entity_id=FIDELITY_IRA, investment_entity_id=INV_VXUS, ticker="VXUS",
                security_name="Vanguard Total Intl Stock ETF", asset_class="EQUITY", units=600,
                cost_basis=36000, market_value=39600, price_per_unit=66, price_date=as_of, currency="USD",
                unrealized_gain_loss=3600, weight_in_account=12.4, as_of_date=as_of),

        # Itaú (BRL)
        Holding(account_entity_id=ITAU_ACCT, investment_entity_id=INV_PETR4, ticker="PETR4",
                security_name="Petrobras PN", asset_class="EQUITY", units=1000, cost_basis=38000,
                market_value=42000, price_per_unit=42, price_date=as_of, currency="BRL",
                unrealized_gain_loss=4000, weight_in_account=54.5, as_of_date=as_of),
        Holding(account_entity_id=ITAU_ACCT, investment_entity_id=INV_VALE3, ticker="VALE3",
                security_name="Vale SA", asset_class="EQUITY", units=500, cost_basis=33500,
                market_value=35000, price_per_unit=70, price_date=as_of, currency="BRL",
                unrealized_gain_loss=1500, weight_in_account=45.5, as_of_date=as_of),

        # Schwab Joint
        Holding(account_entity_id=SCHWAB_JOINT, investment_entity_id=INV_TSLA, ticker="TSLA",
                security_name="Tesla Inc", asset_class="EQUITY", units=100, cost_basis=25000,
                market_value=17500, price_per_unit=175, price_date=as_of, currency="USD",
                unrealized_gain_loss=-7500, weight_in_account=18.9, as_of_date=as_of),
        Holding(account_entity_id=SCHWAB_JOINT, investment_entity_id=INV_NVDA, ticker="NVDA",
                security_name="NVIDIA Corp", asset_class="EQUITY", units=150, cost_basis=60000,
                market_value=75000, price_per_unit=500, price_date=as_of, currency="USD",
                unrealized_gain_loss=15000, weight_in_account=81.1, as_of_date=as_of),

        # LLC Operating
        Holding(account_entity_id=LLC_OPERATING, investment_entity_id=INV_CASH_LLC, ticker="CASH",
                security_name="Cash", asset_class="CASH", units=1, cost_basis=350000,
                market_value=350000, price_per_unit=350000, price_date=as_of, currency="USD",
                unrealized_gain_loss=0, weight_in_account=100, as_of_date=as_of),
    ]
    db.add_all(holdings)
    db.flush()


def seed_transactions(db: Session):
    """Generate 6 months of transaction history across all accounts."""
    txns = []
    base_date = date(2024, 10, 1)

    # Helper
    def _txn(acct, inv, typ, td, units, amount, ppu, curr="USD", desc=""):
        return Transaction(
            account_entity_id=acct, investment_entity_id=inv, transaction_type=typ,
            trade_date=td, settlement_date=td + timedelta(days=2) if typ in ("buy", "sell") else None,
            units=units, amount=amount, price_per_unit=ppu, currency=curr, description=desc,
            custodian_ref=f"TXN-{hashlib.md5(f'{acct}{td}{typ}{amount}'.encode()).hexdigest()[:8].upper()}",
        )

    # Schwab Trust Account transactions
    txns += [
        _txn(SCHWAB_TRUST_ACCT, INV_AAPL, "buy", date(2024, 10, 5), 50, 11250, 225, desc="Buy 50 AAPL"),
        _txn(SCHWAB_TRUST_ACCT, INV_VTI, "buy", date(2024, 10, 15), 200, 50000, 250, desc="Buy 200 VTI"),
        _txn(SCHWAB_TRUST_ACCT, INV_AAPL, "dividend", date(2024, 11, 1), 50, 62.50, None, desc="AAPL Q4 Dividend"),
        _txn(SCHWAB_TRUST_ACCT, INV_BND, "buy", date(2024, 11, 10), 150, 10800, 72, desc="Buy 150 BND"),
        _txn(SCHWAB_TRUST_ACCT, INV_VTI, "buy", date(2024, 12, 5), 150, 39750, 265, desc="Buy 150 VTI"),
        _txn(SCHWAB_TRUST_ACCT, INV_AAPL, "sell", date(2025, 1, 15), 20, 4700, 235, desc="Sell 20 AAPL — Tax Loss Harvest"),
        _txn(SCHWAB_TRUST_ACCT, INV_BND, "buy", date(2025, 1, 20), 150, 10800, 72, desc="Buy 150 BND"),
        _txn(SCHWAB_TRUST_ACCT, INV_VTI, "buy", date(2025, 2, 10), 150, 41250, 275, desc="Buy 150 VTI"),
        _txn(SCHWAB_TRUST_ACCT, INV_AAPL, "buy", date(2025, 3, 1), 70, 16450, 235, desc="Buy 70 AAPL"),
        _txn(SCHWAB_TRUST_ACCT, None, "contribution", date(2025, 3, 15), None, 37500, None, desc="Q1 Trust Contribution"),
    ]

    # Pershing Trust
    txns += [
        _txn(PERSHING_TRUST_ACCT, INV_MSFT, "buy", date(2024, 10, 8), 100, 38000, 380, desc="Buy 100 MSFT"),
        _txn(PERSHING_TRUST_ACCT, INV_GOOGL, "buy", date(2024, 11, 5), 50, 28500, 570, desc="Buy 50 GOOGL"),
        _txn(PERSHING_TRUST_ACCT, INV_MSFT, "dividend", date(2024, 12, 15), 100, 75, None, desc="MSFT Dividend"),
        _txn(PERSHING_TRUST_ACCT, INV_MSFT, "buy", date(2025, 1, 10), 100, 40000, 400, desc="Buy 100 MSFT"),
        _txn(PERSHING_TRUST_ACCT, INV_GOOGL, "buy", date(2025, 2, 15), 50, 29500, 590, desc="Buy 50 GOOGL"),
    ]

    # Schwab Individual
    txns += [
        _txn(SCHWAB_INDIVIDUAL, INV_AMZN, "buy", date(2024, 10, 12), 75, 12750, 170, desc="Buy 75 AMZN"),
        _txn(SCHWAB_INDIVIDUAL, INV_JPM, "buy", date(2024, 11, 1), 200, 38000, 190, desc="Buy 200 JPM"),
        _txn(SCHWAB_INDIVIDUAL, INV_JPM, "buy", date(2025, 1, 5), 200, 40000, 200, desc="Buy 200 JPM"),
        _txn(SCHWAB_INDIVIDUAL, INV_JPM, "dividend", date(2025, 2, 1), 400, 400, None, desc="JPM Q4 Dividend"),
        _txn(SCHWAB_INDIVIDUAL, None, "contribution", date(2025, 3, 1), None, 22600, None, desc="Cash deposit"),
    ]

    # Fidelity IRA
    txns += [
        _txn(FIDELITY_IRA, INV_VTI_IRA, "buy", date(2024, 10, 20), 300, 75000, 250, desc="Buy 300 VTI"),
        _txn(FIDELITY_IRA, INV_VXUS, "buy", date(2024, 11, 15), 300, 18600, 62, desc="Buy 300 VXUS"),
        _txn(FIDELITY_IRA, INV_VTI_IRA, "buy", date(2025, 1, 15), 250, 66250, 265, desc="Buy 250 VTI"),
        _txn(FIDELITY_IRA, INV_VXUS, "buy", date(2025, 2, 20), 300, 19200, 64, desc="Buy 300 VXUS"),
        _txn(FIDELITY_IRA, INV_VTI_IRA, "buy", date(2025, 3, 10), 250, 68750, 275, desc="Buy 250 VTI"),
    ]

    # Itaú (BRL)
    txns += [
        _txn(ITAU_ACCT, INV_PETR4, "buy", date(2024, 10, 25), 500, 19000, 38, "BRL", "Compra 500 PETR4"),
        _txn(ITAU_ACCT, INV_VALE3, "buy", date(2024, 11, 20), 250, 16250, 65, "BRL", "Compra 250 VALE3"),
        _txn(ITAU_ACCT, INV_PETR4, "buy", date(2025, 1, 8), 500, 20000, 40, "BRL", "Compra 500 PETR4"),
        _txn(ITAU_ACCT, INV_VALE3, "buy", date(2025, 2, 5), 250, 17250, 69, "BRL", "Compra 250 VALE3"),
        _txn(ITAU_ACCT, INV_PETR4, "dividend", date(2025, 3, 1), 1000, 2500, None, "BRL", "PETR4 Dividendos"),
    ]

    # Schwab Joint
    txns += [
        _txn(SCHWAB_JOINT, INV_TSLA, "buy", date(2024, 10, 30), 100, 25000, 250, desc="Buy 100 TSLA"),
        _txn(SCHWAB_JOINT, INV_NVDA, "buy", date(2024, 11, 25), 75, 33750, 450, desc="Buy 75 NVDA"),
        _txn(SCHWAB_JOINT, INV_NVDA, "buy", date(2025, 2, 1), 75, 37500, 500, desc="Buy 75 NVDA"),
    ]

    # LLC Operating
    txns += [
        _txn(LLC_OPERATING, None, "contribution", date(2024, 10, 1), None, 350000, None, desc="Initial LLC Capital"),
    ]

    db.add_all(txns)
    db.flush()


def seed_prices(db: Session):
    """Seed 6 months of historical prices for all tickers."""
    tickers_usd = {
        "AAPL": (220, 235), "VTI": (248, 275), "BND": (71, 73), "MSFT": (375, 420),
        "GOOGL": (560, 608), "AMZN": (165, 190), "JPM": (185, 210), "VXUS": (58, 66),
        "TSLA": (240, 175), "NVDA": (440, 500),
    }
    tickers_brl = {"PETR4": (36, 42), "VALE3": (62, 70)}

    random.seed(42)  # reproducible
    start = date(2024, 10, 1)
    end = date(2025, 3, 31)

    prices = []
    for ticker, (p_start, p_end) in {**tickers_usd, **tickers_brl}.items():
        currency = "BRL" if ticker in tickers_brl else "USD"
        days = (end - start).days
        for i in range(days + 1):
            d = start + timedelta(days=i)
            if d.weekday() >= 5:  # skip weekends
                continue
            progress = i / days
            base = p_start + (p_end - p_start) * progress
            noise = random.uniform(-0.02, 0.02) * base
            price = round(base + noise, 2)
            prices.append(HistoricalPrice(
                ticker=ticker, price_date=d, close_price=price,
                currency=currency, source="market_data",
            ))

    db.add_all(prices)
    db.flush()


def seed_exchange_rates(db: Session):
    """Seed USD/BRL and USD/MXN rates for 6 months."""
    start = date(2024, 10, 1)
    end = date(2025, 3, 31)
    rates = []
    random.seed(99)

    for i in range((end - start).days + 1):
        d = start + timedelta(days=i)
        if d.weekday() >= 5:
            continue
        brl_rate = round(5.0 + random.uniform(-0.3, 0.3), 4)
        mxn_rate = round(17.2 + random.uniform(-0.5, 0.5), 4)
        rates.append(ExchangeRate(from_currency="BRL", to_currency="USD", rate_date=d, rate=round(1 / brl_rate, 8), source="market_data"))
        rates.append(ExchangeRate(from_currency="USD", to_currency="BRL", rate_date=d, rate=brl_rate, source="market_data"))
        rates.append(ExchangeRate(from_currency="MXN", to_currency="USD", rate_date=d, rate=round(1 / mxn_rate, 8), source="market_data"))
        rates.append(ExchangeRate(from_currency="USD", to_currency="MXN", rate_date=d, rate=mxn_rate, source="market_data"))

    db.add_all(rates)
    db.flush()


def seed_users(db: Session):
    """Create demo users."""
    users = [
        User(id=ADMIN_USER_ID, email="admin@wealthgraph.io", full_name="System Admin",
             hashed_password=pwd_context.hash("admin123"), role="ADMIN"),
        User(id=ADVISOR_USER_ID, email="jacob.taurel@wealthgraph.io", full_name="Jacob Taurel",
             hashed_password=pwd_context.hash("advisor123"), role="ADVISOR"),
        User(id=OPS_USER_ID, email="ops@wealthgraph.io", full_name="Operations Team",
             hashed_password=pwd_context.hash("ops123"), role="OPERATIONS"),
    ]
    db.add_all(users)
    db.flush()


def seed_validation_rules(db: Session):
    """Pre-configure validation rules for the import pipeline."""
    rules = [
        ValidationRule(rule_name="Account ID Required", import_type="TRANSACTIONS", field_name="account_id",
                       rule_type="REQUIRED", rule_config={"message": "Account ID is required"}, severity="ERROR"),
        ValidationRule(rule_name="Transaction Type Required", import_type="TRANSACTIONS", field_name="transaction_type",
                       rule_type="REQUIRED", rule_config={"message": "Transaction type is required"}, severity="ERROR"),
        ValidationRule(rule_name="Trade Date Required", import_type="TRANSACTIONS", field_name="trade_date",
                       rule_type="REQUIRED", rule_config={"message": "Trade date is required"}, severity="ERROR"),
        ValidationRule(rule_name="Amount Required", import_type="TRANSACTIONS", field_name="amount",
                       rule_type="REQUIRED", rule_config={"message": "Amount is required"}, severity="ERROR"),
        ValidationRule(rule_name="Trade Date Not Future", import_type="TRANSACTIONS", field_name="trade_date",
                       rule_type="RANGE", rule_config={"max": "today"}, severity="ERROR"),
        ValidationRule(rule_name="Amount Reasonable", import_type="TRANSACTIONS", field_name="amount",
                       rule_type="RANGE", rule_config={"min": -100000000, "max": 100000000}, severity="WARNING"),
        ValidationRule(rule_name="Valid Currency", import_type="TRANSACTIONS", field_name="currency",
                       rule_type="FORMAT", rule_config={"pattern": "^[A-Z]{3}$", "message": "Must be 3-letter ISO currency code"}, severity="ERROR"),
        ValidationRule(rule_name="Account Exists", import_type="TRANSACTIONS", field_name="account_id",
                       rule_type="REFERENCE", rule_config={"reference_table": "entities", "reference_field": "account_number"}, severity="ERROR"),
        ValidationRule(rule_name="Duplicate Check", import_type="TRANSACTIONS", field_name="custodian_ref",
                       rule_type="DUPLICATE_CHECK", rule_config={"fields": ["account_id", "trade_date", "transaction_type", "amount"]}, severity="WARNING"),

        # Holdings rules
        ValidationRule(rule_name="Ticker Required", import_type="HOLDINGS", field_name="ticker",
                       rule_type="REQUIRED", rule_config={"message": "Ticker is required"}, severity="ERROR"),
        ValidationRule(rule_name="As-of Date Required", import_type="HOLDINGS", field_name="as_of_date",
                       rule_type="REQUIRED", rule_config={"message": "As-of date is required"}, severity="ERROR"),
        ValidationRule(rule_name="Market Value Required", import_type="HOLDINGS", field_name="market_value",
                       rule_type="REQUIRED", rule_config={"message": "Market value is required"}, severity="ERROR"),
    ]
    db.add_all(rules)
    db.flush()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_seed():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(Entity).first():
            print("Database already seeded. Skipping.")
            return

        print("Seeding entities...")
        seed_entities(db)
        print("Seeding positions (ownership graph)...")
        seed_positions(db)
        print("Seeding holdings...")
        seed_holdings(db)
        print("Seeding transactions...")
        seed_transactions(db)
        print("Seeding historical prices...")
        seed_prices(db)
        print("Seeding exchange rates...")
        seed_exchange_rates(db)
        print("Seeding users...")
        seed_users(db)
        print("Seeding validation rules...")
        seed_validation_rules(db)

        db.commit()
        print("Seed complete!")
    except Exception as e:
        db.rollback()
        print(f"Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
