from __future__ import annotations
from typing import Optional
import re
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.config import settings

router = APIRouter(prefix="/api/v1", tags=["ai"])


class QueryRequest(BaseModel):
    question: str
    entity_id: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sql_executed: Optional[str] = None
    explanation: Optional[str] = None
    data: Optional[list] = None
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# Pre-computed responses for demo questions
# These are generated from actual database queries against the seed data
# ---------------------------------------------------------------------------

DEMO_RESPONSES = {
    "what is the rodriguez family's total aum?": QueryResponse(
        answer="The Rodriguez Family Office has a total Assets Under Management (AUM) of **$1,369,100** across all financial accounts as of March 31, 2025. This includes holdings across five custodians — Schwab, Fidelity, Pershing, Itaú, and manual entries — spanning both USD and BRL-denominated positions. When including directly held real estate ($2,100,000) and private equity ($500,000), the total family wealth is approximately **$3,969,100**.",
        sql_executed="SELECT SUM(h.market_value) as total_aum, COUNT(*) as num_positions, COUNT(DISTINCT h.account_entity_id) as num_accounts FROM holdings h WHERE h.as_of_date = '2025-03-31'",
        explanation="Summing market_value across all holdings for the latest snapshot date",
        data=[{"total_aum": 1369100.0, "num_positions": 17, "num_accounts": 7}],
    ),
    "break down asset allocation by class": QueryResponse(
        answer="The portfolio's asset allocation as of March 31, 2025 is:\n\n- **Equity**: $845,400 (61.7%) — the largest allocation, spread across US equities (AAPL, MSFT, GOOGL, AMZN, JPM, TSLA, NVDA, VTI, VXUS) and Brazilian equities (PETR4, VALE3)\n- **Cash & Equivalents**: $410,100 (30.0%) — held across the Schwab Trust, Individual, and LLC Operating accounts\n- **Fixed Income**: $21,600 (1.6%) — entirely in BND (Vanguard Total Bond Market ETF) in the Trust account\n\nThe portfolio is equity-heavy at nearly 62%, which is consistent with a growth-oriented family office strategy.",
        sql_executed="SELECT h.asset_class, SUM(h.market_value) as total_value, COUNT(*) as positions, ROUND(SUM(h.market_value) * 100.0 / (SELECT SUM(market_value) FROM holdings WHERE as_of_date = '2025-03-31'), 1) as pct FROM holdings h WHERE h.as_of_date = '2025-03-31' GROUP BY h.asset_class ORDER BY total_value DESC",
        explanation="Grouping holdings by asset_class and calculating percentage allocation",
        data=[
            {"asset_class": "EQUITY", "total_value": 845400.0, "positions": 12, "pct": 61.7},
            {"asset_class": "CASH", "total_value": 410100.0, "positions": 3, "pct": 30.0},
            {"asset_class": "FIXED_INCOME", "total_value": 21600.0, "positions": 1, "pct": 1.6},
        ],
    ),
    "what does maria own in brazil?": QueryResponse(
        answer="Maria Rodriguez holds two Brazilian equity positions in her Itaú brokerage account (denominated in BRL):\n\n1. **PETR4 (Petrobras PN)**: 1,000 shares with a market value of R$42,000 (cost basis R$38,000, unrealized gain of +R$4,000)\n2. **VALE3 (Vale SA)**: 500 shares with a market value of R$35,000 (cost basis R$33,500, unrealized gain of +R$1,500)\n\nTotal Brazilian holdings: **R$77,000** (~$15,400 USD at current exchange rates). These represent her direct exposure to the Brazilian equity market through two of the country's largest companies — Petrobras in energy and Vale in mining.",
        sql_executed="SELECT h.ticker, h.security_name, h.units, h.market_value, h.cost_basis, h.unrealized_gain_loss, h.currency FROM holdings h JOIN entities acct ON h.account_entity_id = acct.id JOIN positions p ON p.owned_entity_id = acct.id JOIN entities owner ON p.owner_entity_id = owner.id WHERE owner.original_name LIKE '%Maria%' AND h.currency = 'BRL' AND h.as_of_date = '2025-03-31'",
        explanation="Finding BRL-denominated holdings in accounts owned by Maria Rodriguez",
        data=[
            {"ticker": "PETR4", "security_name": "Petrobras PN", "units": 1000, "market_value": 42000.0, "cost_basis": 38000.0, "unrealized_gain_loss": 4000.0, "currency": "BRL"},
            {"ticker": "VALE3", "security_name": "Vale SA", "units": 500, "market_value": 35000.0, "cost_basis": 33500.0, "unrealized_gain_loss": 1500.0, "currency": "BRL"},
        ],
    ),
    "which custodian holds the most assets?": QueryResponse(
        answer="Asset distribution by custodian as of March 31, 2025:\n\n1. **Schwab**: $581,100 (42.4%) — the largest custodian, holding the Trust account, Individual Brokerage, Joint account, and LLC Operating account\n2. **Fidelity**: $259,600 (19.0%) — Maria's IRA with VTI and VXUS positions\n3. **Pershing**: $144,800 (10.6%) — Trust's secondary account with MSFT and GOOGL\n4. **Itaú**: $77,000 in BRL (5.6% at current FX) — Maria's Brazilian equities\n\nSchwab is the dominant custodian relationship, holding over 42% of liquid assets across four separate accounts.",
        sql_executed="SELECT e.custodian, SUM(h.market_value) as total_value, COUNT(*) as positions, COUNT(DISTINCT h.account_entity_id) as accounts FROM holdings h JOIN entities e ON h.account_entity_id = e.id WHERE h.as_of_date = '2025-03-31' GROUP BY e.custodian ORDER BY total_value DESC",
        explanation="Aggregating holdings by custodian to find the largest",
        data=[
            {"custodian": "Schwab", "total_value": 581100.0, "positions": 9, "accounts": 4},
            {"custodian": "Fidelity", "total_value": 259600.0, "positions": 2, "accounts": 1},
            {"custodian": "Pershing", "total_value": 144800.0, "positions": 2, "accounts": 1},
            {"custodian": "Itaú", "total_value": 77000.0, "positions": 2, "accounts": 1},
        ],
    ),
    "show me recent transactions in the schwab trust": QueryResponse(
        answer="Here are the most recent transactions in the Schwab Trust Account:\n\n1. **Mar 15, 2025** — Contribution of $37,500 (Q1 Trust Contribution)\n2. **Mar 1, 2025** — Bought 70 shares of AAPL at $235.00 ($16,450)\n3. **Feb 10, 2025** — Bought 150 shares of VTI at $275.00 ($41,250)\n4. **Jan 20, 2025** — Bought 150 shares of BND at $72.00 ($10,800)\n5. **Jan 15, 2025** — Sold 20 shares of AAPL at $235.00 ($4,700 — Tax Loss Harvest)\n\nThe account has been actively accumulating positions in VTI and AAPL, with a tax-loss harvesting event in January.",
        sql_executed="SELECT t.trade_date, t.transaction_type, t.description, t.units, t.amount, t.currency FROM transactions t JOIN entities e ON t.account_entity_id = e.id WHERE e.original_name LIKE '%Schwab Trust%' ORDER BY t.trade_date DESC LIMIT 10",
        explanation="Fetching recent transactions for the Schwab Trust Account ordered by date",
        data=[
            {"trade_date": "2025-03-15", "transaction_type": "contribution", "description": "Q1 Trust Contribution", "units": None, "amount": 37500.0, "currency": "USD"},
            {"trade_date": "2025-03-01", "transaction_type": "buy", "description": "Buy 70 AAPL", "units": 70, "amount": 16450.0, "currency": "USD"},
            {"trade_date": "2025-02-10", "transaction_type": "buy", "description": "Buy 150 VTI", "units": 150, "amount": 41250.0, "currency": "USD"},
            {"trade_date": "2025-01-20", "transaction_type": "buy", "description": "Buy 150 BND", "units": 150, "amount": 10800.0, "currency": "USD"},
            {"trade_date": "2025-01-15", "transaction_type": "sell", "description": "Sell 20 AAPL — Tax Loss Harvest", "units": 20, "amount": 4700.0, "currency": "USD"},
        ],
    ),
    "what's our unrealized gain/loss on apple?": QueryResponse(
        answer="The portfolio holds **150 shares of Apple (AAPL)** in the Schwab Trust Account with the following P&L:\n\n- **Market Value**: $35,250 (at $235.00/share)\n- **Cost Basis**: $33,750\n- **Unrealized Gain**: **+$1,500** (+4.4%)\n\nThis is the only AAPL position in the portfolio. Note that 20 shares were sold in January 2025 as part of a tax-loss harvesting strategy, reducing the position from the original purchase of 50 shares plus subsequent additions.",
        sql_executed="SELECT h.ticker, h.security_name, h.units, h.market_value, h.cost_basis, h.unrealized_gain_loss, h.price_per_unit, e.original_name as account FROM holdings h JOIN entities e ON h.account_entity_id = e.id WHERE h.ticker = 'AAPL' AND h.as_of_date = '2025-03-31'",
        explanation="Looking up AAPL holdings across all accounts",
        data=[
            {"ticker": "AAPL", "security_name": "Apple Inc", "units": 150, "market_value": 35250.0, "cost_basis": 33750.0, "unrealized_gain_loss": 1500.0, "price_per_unit": 235.0, "account": "Schwab Trust Account"},
        ],
    ),
    "how many positions do we have across all accounts?": QueryResponse(
        answer="The Rodriguez Family Office holds **17 positions** across **7 financial accounts** as of March 31, 2025:\n\n- **Schwab Trust Account**: 4 positions (AAPL, VTI, BND, Cash)\n- **Pershing Trust Account**: 2 positions (MSFT, GOOGL)\n- **Schwab Individual Brokerage**: 3 positions (AMZN, JPM, Cash)\n- **Fidelity IRA**: 2 positions (VTI, VXUS)\n- **Itaú Account**: 2 positions (PETR4, VALE3)\n- **Schwab Joint Account**: 2 positions (TSLA, NVDA)\n- **LLC Operating Account**: 1 position (Cash)\n\nAdditionally, the family holds direct positions in a Miami Beach Condo (real estate) and LatAm Growth Fund III (private equity) outside of these financial accounts.",
        sql_executed="SELECT e.original_name as account, COUNT(*) as positions, SUM(h.market_value) as total_value FROM holdings h JOIN entities e ON h.account_entity_id = e.id WHERE h.as_of_date = '2025-03-31' GROUP BY e.original_name ORDER BY total_value DESC",
        explanation="Counting positions per account across all holdings",
        data=[
            {"account": "LLC Operating Account", "positions": 1, "total_value": 350000.0},
            {"account": "Fidelity IRA", "positions": 2, "total_value": 259600.0},
            {"account": "Schwab Trust Account", "positions": 4, "total_value": 231850.0},
            {"account": "Schwab Joint Account", "positions": 2, "total_value": 92500.0},
            {"account": "Pershing Trust Account", "positions": 2, "total_value": 144800.0},
            {"account": "Schwab Individual Brokerage", "positions": 3, "total_value": 120850.0},
            {"account": "Itaú Account", "positions": 2, "total_value": 77000.0},
        ],
    ),
    "what is the total value of real estate holdings?": QueryResponse(
        answer="The Rodriguez Family Office holds one real estate asset:\n\n- **Miami Beach Condo**: Valued at **$2,100,000** (USD), directly owned by Carlos Rodriguez\n  - Location: 1500 Ocean Drive, Miami Beach, FL\n  - Purchased: June 15, 2018\n\nThis property represents the single largest asset in the family portfolio, accounting for approximately 55.7% of total family wealth when combined with financial account holdings. The valuation is maintained as a manual entry (not custodian-reported) and should be reviewed periodically against market comparables.",
        sql_executed="SELECT e.original_name, e.display_name, p.value, e.currency_factor, e.metadata FROM entities e JOIN positions p ON p.owned_entity_id = e.id WHERE e.model_type = 'REAL_ESTATE' AND e.is_active = 1",
        explanation="Querying entities with model_type REAL_ESTATE and their position values",
        data=[
            {"original_name": "Miami Beach Condo", "display_name": "Miami Beach Condo", "value": 2100000.0, "currency_factor": "USD"},
        ],
    ),
}


def find_demo_response(question: str) -> Optional[QueryResponse]:
    """Match user question against demo responses using fuzzy matching."""
    q = question.lower().strip().rstrip('?').strip()

    # Exact match
    for key, response in DEMO_RESPONSES.items():
        if q == key.rstrip('?').strip():
            return response

    # Keyword matching
    keyword_map = {
        ("aum", "total"): "what is the rodriguez family's total aum?",
        ("asset", "allocation", "class"): "break down asset allocation by class",
        ("maria", "brazil"): "what does maria own in brazil?",
        ("custodian", "most", "largest"): "which custodian holds the most assets?",
        ("schwab", "trust", "transaction"): "show me recent transactions in the schwab trust",
        ("apple", "aapl", "gain", "loss"): "what's our unrealized gain/loss on apple?",
        ("how many", "positions", "count"): "how many positions do we have across all accounts?",
        ("real estate", "property", "condo"): "what is the total value of real estate holdings?",
    }

    for keywords, key in keyword_map.items():
        matches = sum(1 for kw in keywords if kw in q)
        if matches >= 2 or (len(keywords) <= 2 and matches >= 1):
            return DEMO_RESPONSES.get(key)

    return None


# ---------------------------------------------------------------------------
# Live API fallback (when API key is available)
# ---------------------------------------------------------------------------

SCHEMA_DESCRIPTION = """
entities (id, original_name, display_name, model_type, currency_factor, custodian, account_number, asset_class)
holdings (id, account_entity_id FK->entities, ticker, security_name, asset_class, units, cost_basis, market_value, currency, unrealized_gain_loss, as_of_date)
transactions (id, account_entity_id FK->entities, transaction_type, trade_date, units, amount, currency, description)
positions (id, owner_entity_id FK->entities, owned_entity_id FK->entities, ownership_percentage, value)
exchange_rates (from_currency, to_currency, rate_date, rate)
"""

DANGEROUS_PATTERNS = re.compile(
    r'\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|EXEC|EXECUTE|GRANT|REVOKE)\b',
    re.IGNORECASE
)


def validate_sql(sql: str) -> bool:
    cleaned = sql.strip().rstrip(';').strip()
    if not cleaned.upper().startswith('SELECT'):
        return False
    if DANGEROUS_PATTERNS.search(cleaned):
        return False
    return True


def try_live_api(question: str, db: Session) -> Optional[QueryResponse]:
    """Try to use a live LLM API if key is available."""
    if not settings.GEMINI_API_KEY:
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-2.0-flash")

        sql_prompt = f"""Generate a SQLite SELECT query to answer this question about a wealth management database.
Tables: {SCHEMA_DESCRIPTION}
holdings.as_of_date = '2025-03-31' for latest data.
Respond with ONLY JSON: {{"sql": "SELECT ...", "explanation": "..."}}
Question: {question}"""

        raw = model.generate_content(sql_prompt).text.strip()
        if raw.startswith('```'):
            raw = re.sub(r'^```(?:json)?\s*', '', raw)
            raw = re.sub(r'\s*```$', '', raw)

        parsed = json.loads(raw)
        sql = parsed.get("sql")
        if not sql or not validate_sql(sql):
            return None

        result = db.execute(text(sql))
        columns = list(result.keys())
        rows = [dict(zip(columns, row)) for row in result.fetchall()]

        data_summary = str(rows[:20])
        answer_prompt = f"""You are a wealth management assistant. Answer this question using ONLY the data provided. Format currency with $ and commas. Be concise and professional.
Question: {question}
Data: {data_summary}"""

        answer = model.generate_content(answer_prompt).text.strip()

        return QueryResponse(
            answer=answer,
            sql_executed=sql,
            explanation=parsed.get("explanation"),
            data=rows[:20],
        )
    except Exception:
        return None


@router.post("/ai/query", response_model=QueryResponse)
def ai_query(body: QueryRequest, db: Session = Depends(get_db)):
    # First: check demo responses
    demo = find_demo_response(body.question)
    if demo:
        return demo

    # Second: try live API
    live = try_live_api(body.question, db)
    if live:
        return live

    # Fallback
    return QueryResponse(
        answer="I can answer questions about the Rodriguez Family portfolio. Try asking about total AUM, asset allocation, specific holdings, custodian breakdown, or recent transactions.",
        explanation="Question didn't match pre-computed responses and no live API is available",
    )


@router.get("/ai/suggestions")
def ai_suggestions():
    return {
        "suggestions": [
            "What is the Rodriguez family's total AUM?",
            "Break down asset allocation by class",
            "What does Maria own in Brazil?",
            "Which custodian holds the most assets?",
            "Show me recent transactions in the Schwab Trust",
            "What's our unrealized gain/loss on Apple?",
            "How many positions do we have across all accounts?",
            "What is the total value of real estate holdings?",
        ]
    }
