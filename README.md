# WealthGraph — Portfolio Intelligence Platform

A portfolio data aggregation, validation, and reporting platform inspired by [Addepar's](https://addepar.com/) architecture. Built for wealth management firms serving high-net-worth families with complex cross-border portfolios.

> **Demo Video:** [Watch the walkthrough](https://drive.google.com/file/d/1Flh4JsblcmDRnpWbRrHCKoRqu_4IYZpu/view?usp=sharing)

## Screenshots

### Portfolio Dashboard
Hero metrics (AUM, TWR, Gain/Loss), performance chart with S&P 500 and Russell 2000 benchmark overlays, asset allocation, currency exposure, and custodian breakdown.

![Dashboard](docs/screenshots/dashboard.png)

### Analysis View (Addepar-Style Groupings)
Configurable groupings (Custodian → Asset Class → Security) with collapsible hierarchy, % of Portfolio bars, TWR per position, and Total row.

![Holdings Analysis](docs/screenshots/holdings.png)

### Ownership Explorer (Financial Graph)
Interactive tree visualization of the entity hierarchy — households, clients, trusts, LLCs, accounts, and investments with ownership percentages.

![Ownership Explorer](docs/screenshots/ownership.png)

### Data Import Center
Drag-and-drop CSV upload with dry run validation. Shows errors (non-existent accounts, future dates, settlement before trade) and warnings (currency mismatch, duplicates).

![Import Validation](docs/screenshots/import-validation.png)

### Transaction History
Filterable transaction log across all accounts and custodians, with color-coded transaction types.

![Transactions](docs/screenshots/transactions.png)

### Audit Trail
Complete log of every data change — who changed what, when, and from which source (import, API, manual).

![Audit Trail](docs/screenshots/audit-trail.png)

### Integrations Hub
Connected custodians, CRM, planning tools, and market data providers. OAuth-based partner API model.

![Integrations](docs/screenshots/integrations.png)

---

## Why This Exists

Wealth management firms need to ingest data from multiple custodians (Schwab, Fidelity, Pershing, international banks like Itau), validate and clean it, and present a unified view of a family's entire financial picture — across entities, currencies, and asset classes.

This platform simulates a Miami-based family office managing wealth for LATAM families with complex ownership structures: trusts, LLCs, joint accounts, multi-currency positions, and private investments alongside public securities.

## Key Capabilities

- **Financial Graph** — Hierarchical ownership modeling (Households → Clients → Trusts/LLCs → Accounts → Investments)
- **Multi-custodian data import** with 5-step validation pipeline, deduplication, and error reporting
- **Multi-currency portfolio aggregation** (USD, BRL, MXN) with automatic FX conversion
- **Addepar-style Analysis view** with configurable groupings (Custodian → Asset Class → Security)
- **Time-Weighted Return (TWR)** calculation with benchmark overlay (S&P 500, Russell 2000)
- **Role-based access control** for advisors, operations staff, and client viewers
- **Comprehensive audit trail** for regulatory compliance
- **Integration hub** — OAuth-based partner data sharing model

---

## Architecture

```mermaid
flowchart LR
    subgraph sources["Data Sources"]
        S1["Schwab\n(SFTP/CSV)"]
        S2["Fidelity\n(SFTP/CSV)"]
        S3["Pershing\n(API/JSON)"]
        S4["Itaú\n(Manual/CSV)"]
    end

    subgraph pipeline["Import Pipeline"]
        direction TB
        P1["CSV Parser"]
        P2["Schema\nValidator"]
        P3["Business\nRules"]
        P4["Data\nCleansing"]
        P5["Dedup\nEngine"]
        P1 --> P2 --> P3 --> P4 --> P5
    end

    subgraph db["Data Store"]
        DB[("PostgreSQL\n/SQLite")]
    end

    subgraph services["Service Layer"]
        SV1["Ownership\nGraph"]
        SV2["Portfolio\nCalculator"]
        SV3["Currency\nConverter"]
        SV4["Audit\nLogger"]
    end

    subgraph api["API Layer"]
        API["FastAPI\nREST API"]
    end

    subgraph frontend["Frontend"]
        UI["React\nDashboard"]
    end

    sources --> pipeline
    pipeline --> db
    db --> services
    services --> api
    api --> frontend

    style sources fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
    style pipeline fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
    style db fill:#243756,stroke:#c9a84c,color:#e2e8f0
    style services fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
    style api fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
    style frontend fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
```

---

## Data Model — The Financial Graph

The core concept: everything is an **Entity** connected by **Positions** (ownership relationships). Entities form a directed acyclic graph where positions carry ownership percentages, enabling accurate roll-up calculations through complex structures like trusts and joint accounts.

```mermaid
flowchart TD
    HH["🏛️ Rodriguez Family Office\n(HOUSEHOLD)"]

    C1["👤 Carlos Rodriguez\n(PERSON_NODE)"]
    C2["👤 Maria Rodriguez\n(PERSON_NODE)"]
    C3["👤 Andres Rodriguez\n(PERSON_NODE)"]

    T1["⚖️ Carlos Irrevocable Trust\n(TRUST)"]
    LLC["🏢 Rodriguez Ventures LLC\n(LLC)"]

    A1["💼 Schwab Trust Account\n(FINANCIAL_ACCOUNT)\nUSD · Schwab"]
    A2["💼 Pershing Trust Account\n(FINANCIAL_ACCOUNT)\nUSD · Pershing"]
    A3["💼 Schwab Individual\n(FINANCIAL_ACCOUNT)\nUSD · Schwab"]
    A4["💼 Fidelity IRA\n(FINANCIAL_ACCOUNT)\nUSD · Fidelity"]
    A5["💼 Itaú Account\n(FINANCIAL_ACCOUNT)\nBRL · Itaú"]
    A6["💼 Schwab Joint Account\n(FINANCIAL_ACCOUNT)\nUSD · Schwab"]
    A7["💼 LLC Operating\n(FINANCIAL_ACCOUNT)\nUSD · Schwab"]

    RE["🏠 Miami Beach Condo\n(REAL_ESTATE)\n$2.1M"]
    PE["📈 LatAm Growth Fund III\n(PRIVATE_EQUITY)\n$500K"]

    HH -->|100%| C1
    HH -->|100%| C2
    HH -->|100%| C3

    C1 -->|100%| T1
    C1 -->|100%| A3
    C1 -->|100%| RE
    C1 -->|100%| PE
    C1 -->|"50%"| A6

    T1 -->|100%| A1
    T1 -->|100%| A2

    C2 -->|100%| A4
    C2 -->|100%| A5

    C3 -->|"50%"| A6
    C3 -->|100%| LLC
    LLC -->|100%| A7

    A1 --- I1["AAPL · VTI · BND · Cash"]
    A2 --- I2["MSFT · GOOGL"]
    A3 --- I3["AMZN · JPM · Cash"]
    A4 --- I4["VTI · VXUS"]
    A5 --- I5["PETR4 · VALE3\n(BRL)"]
    A6 --- I6["TSLA · NVDA"]
    A7 --- I7["Cash ($350K)"]

    style HH fill:#c9a84c,stroke:#b8952f,color:#0a1628
    style C1 fill:#3b82f6,stroke:#2563eb,color:#fff
    style C2 fill:#3b82f6,stroke:#2563eb,color:#fff
    style C3 fill:#3b82f6,stroke:#2563eb,color:#fff
    style T1 fill:#a855f7,stroke:#9333ea,color:#fff
    style LLC fill:#f97316,stroke:#ea580c,color:#fff
    style RE fill:#ec4899,stroke:#db2777,color:#fff
    style PE fill:#f59e0b,stroke:#d97706,color:#0a1628
    style A1 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style A2 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style A3 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style A4 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style A5 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style A6 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style A7 fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style I1 fill:#111d35,stroke:#243756,color:#94a3b8
    style I2 fill:#111d35,stroke:#243756,color:#94a3b8
    style I3 fill:#111d35,stroke:#243756,color:#94a3b8
    style I4 fill:#111d35,stroke:#243756,color:#94a3b8
    style I5 fill:#111d35,stroke:#243756,color:#94a3b8
    style I6 fill:#111d35,stroke:#243756,color:#94a3b8
    style I7 fill:#111d35,stroke:#243756,color:#94a3b8
```

---

## Import Pipeline

The 5-step data import engine — the core operational workflow for ingesting custodian data:

```mermaid
flowchart LR
    subgraph input["Input"]
        CSV["📄 CSV File\n(Schwab, Fidelity,\nPershing, Itaú)"]
    end

    subgraph validation["Validation & Cleansing"]
        direction TB
        S1["1️⃣ Parse\n& Schema Check"]
        S2["2️⃣ Business\nRule Validation"]
        S3["3️⃣ Data\nCleansing"]
        S4["4️⃣ Deduplication\n(SHA-256)"]
        S1 --> S2 --> S3 --> S4
    end

    subgraph checks["Checks Performed"]
        direction TB
        CH1["Required fields present?"]
        CH2["Account exists in DB?"]
        CH3["Date not in future?"]
        CH4["Settlement ≥ Trade date?"]
        CH5["Currency matches account?"]
        CH6["Amount reasonable (<$100M)?"]
        CH7["Not a duplicate row?"]
    end

    subgraph decision["Decision"]
        DR{{"Dry Run?"}}
    end

    subgraph output_dry["Dry Run Output"]
        O1["✅ Validation Report\nErrors + Warnings\n(no DB writes)"]
    end

    subgraph output_live["Live Import Output"]
        O2["💾 Write to DB"]
        O3["📋 Audit Trail Entry\n(per row)"]
        O2 --> O3
    end

    CSV --> validation
    S2 -.- checks
    validation --> decision
    DR -->|Yes| output_dry
    DR -->|No| output_live

    style input fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
    style validation fill:#1a2a4a,stroke:#c9a84c,color:#e2e8f0
    style checks fill:#111d35,stroke:#243756,color:#94a3b8
    style decision fill:#c9a84c,stroke:#b8952f,color:#0a1628
    style output_dry fill:#22c55e,stroke:#16a34a,color:#fff
    style output_live fill:#3b82f6,stroke:#2563eb,color:#fff
```

**Data cleansing utilities:**

```mermaid
flowchart LR
    subgraph ticker["Ticker Normalization"]
        T1["' aapl '"] --> T2["AAPL"]
        T3["BRK.B"] --> T4["BRKB"]
        T5["GOOG"] --> T6["GOOGL"]
        T7["FB"] --> T8["META"]
    end

    subgraph currency["Currency Normalization"]
        C1["'US Dollar' / '$' / 'usd'"] --> C2["USD"]
        C3["'Real' / 'R$'"] --> C4["BRL"]
        C5["'Peso' / 'MX$'"] --> C6["MXN"]
    end

    subgraph dates["Date Normalization"]
        D1["2024-11-15"] --> D5["2024-11-15"]
        D2["11/15/2024"] --> D5
        D3["15-Nov-2024"] --> D5
        D4["November 15, 2024"] --> D5
    end

    subgraph amounts["Amount Cleansing"]
        A1["'$1,234.56'"] --> A5["Decimal(1234.56)"]
        A2["'(1000)'"] --> A6["Decimal(-1000)"]
        A3["'1000-'"] --> A6
    end

    style ticker fill:#1a2a4a,stroke:#c9a84c,color:#e2e8f0
    style currency fill:#1a2a4a,stroke:#3b82f6,color:#e2e8f0
    style dates fill:#1a2a4a,stroke:#22c55e,color:#e2e8f0
    style amounts fill:#1a2a4a,stroke:#a855f7,color:#e2e8f0
```

---

## Entity Relationship Diagram

```mermaid
erDiagram
    ENTITIES {
        uuid id PK
        string original_name
        string display_name
        string model_type
        string ownership_type
        string currency_factor
        string custodian
        string account_number
        string asset_class
        jsonb metadata
    }

    POSITIONS {
        uuid id PK
        uuid owner_entity_id FK
        uuid owned_entity_id FK
        decimal ownership_percentage
        decimal value
        date inception_date
    }

    TRANSACTIONS {
        uuid id PK
        uuid account_entity_id FK
        uuid investment_entity_id FK
        string transaction_type
        date trade_date
        date settlement_date
        decimal units
        decimal amount
        decimal price_per_unit
        string currency
        uuid import_batch_id FK
    }

    HOLDINGS {
        uuid id PK
        uuid account_entity_id FK
        string ticker
        string asset_class
        decimal units
        decimal cost_basis
        decimal market_value
        decimal unrealized_gain_loss
        date as_of_date
        uuid import_batch_id FK
    }

    IMPORT_BATCHES {
        uuid id PK
        string import_type
        string status
        int total_rows
        int successful_rows
        int failed_rows
        jsonb error_details
        timestamp completed_at
    }

    AUDIT_TRAIL {
        uuid id PK
        string entity_type
        uuid entity_id
        string action
        string field_changed
        string old_value
        string new_value
        string changed_by
        string change_source
        uuid import_batch_id FK
    }

    USERS {
        uuid id PK
        string email
        string full_name
        string role
        string hashed_password
    }

    ENTITIES ||--o{ POSITIONS : "owns (as owner)"
    ENTITIES ||--o{ POSITIONS : "owned by (as owned)"
    ENTITIES ||--o{ TRANSACTIONS : "has transactions"
    ENTITIES ||--o{ HOLDINGS : "holds"
    IMPORT_BATCHES ||--o{ TRANSACTIONS : "imported via"
    IMPORT_BATCHES ||--o{ HOLDINGS : "imported via"
    IMPORT_BATCHES ||--o{ AUDIT_TRAIL : "triggered"
```

---

## RBAC Model

```mermaid
flowchart TB
    subgraph roles["Role-Based Access Control"]
        direction LR
        ADMIN["🔑 ADMIN\nFull access"]
        ADVISOR["📊 ADVISOR\nRead all entities,\nholdings, transactions\nCannot import or modify"]
        OPS["⚙️ OPERATIONS\nRead all, import data,\nrun reconciliation\nCannot delete entities"]
        CLIENT["👁️ CLIENT_VIEWER\nRead own household\ndata only"]
    end

    subgraph resources["Protected Resources"]
        R1["Entities API"]
        R2["Portfolio API"]
        R3["Import API"]
        R4["Audit API"]
        R5["Admin API"]
    end

    ADMIN --> R1 & R2 & R3 & R4 & R5
    ADVISOR --> R1 & R2 & R4
    OPS --> R1 & R2 & R3 & R4
    CLIENT --> R2

    style ADMIN fill:#c9a84c,stroke:#b8952f,color:#0a1628
    style ADVISOR fill:#3b82f6,stroke:#2563eb,color:#fff
    style OPS fill:#22c55e,stroke:#16a34a,color:#fff
    style CLIENT fill:#64748b,stroke:#475569,color:#fff
    style roles fill:#111d35,stroke:#243756,color:#e2e8f0
    style resources fill:#1a2a4a,stroke:#2f4a6e,color:#e2e8f0
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, SQLAlchemy ORM |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | React 18, TypeScript, Tailwind CSS v4 |
| Charts | Recharts |
| Data Fetching | TanStack React Query |
| Auth | JWT (python-jose), bcrypt |
| Testing | pytest (44 tests) |

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

The server automatically creates tables and seeds demo data on startup.

- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the Vite proxy forwards `/api` requests to the backend.

### Run Tests

```bash
cd backend
python -m pytest tests/ -v
```

## Demo Flow

1. **Dashboard** — "Good morning, Jacob" greeting with hero AUM ($3.8M) and TWR, performance chart with benchmark overlays, asset allocation, currency exposure, custodian breakdown
2. **Analysis** — Addepar-style configurable groupings (Custodian → Asset Class → Security), collapsible hierarchy with % of Portfolio bars, TWR per position, Total row. Export to CSV
3. **Transactions** — 6 months of history across all accounts, filterable by type
4. **Ownership Explorer** — Interactive Financial Graph tree with entity types, ownership percentages, custodian labels
5. **Import Center** — Upload `sample_data/transactions_schwab_trust.csv` (dry run) to see validation pass. Upload `sample_data/transactions_with_errors.csv` to see the pipeline catch errors
6. **Audit Trail** — Complete log of all data changes, filterable by action, source, entity
7. **Integrations** — Connected custodians, CRM, planning tools, and the OAuth-based Query API

## API Endpoints

### Entity / Ownership APIs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/entities` | List entities (filter: model_type, custodian) |
| GET | `/api/v1/entities/{id}` | Get entity with relationships |
| GET | `/api/v1/entities/{id}/hierarchy` | Full ownership tree (Financial Graph) |
| GET | `/api/v1/entities/{id}/children` | Direct children |
| POST | `/api/v1/entities` | Create entity |

### Portfolio / Analysis APIs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/portfolio/summary/{id}` | Aggregated portfolio with asset allocation, currency exposure, custodian breakdown |
| GET | `/api/v1/holdings` | List holdings (filter: account, asset_class, currency) |
| GET | `/api/v1/holdings/by-entity/{id}` | Holdings rolled up through ownership tree |
| GET | `/api/v1/transactions` | List transactions (filter: account, type, date range) |
| GET | `/api/v1/prices/historical` | Historical security prices |
| GET | `/api/v1/exchange-rates` | FX rates |

### Import / Admin APIs
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/imports` | Upload CSV (multipart form, supports dry run) |
| GET | `/api/v1/imports` | List import batches |
| GET | `/api/v1/imports/{id}/results` | Detailed error/warning breakdown |
| GET | `/api/v1/audit-trail` | Audit log (filter: entity, action, source, date) |

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login` | Get JWT token |

Demo credentials:
- Admin: `admin@wealthgraph.io` / `admin123`
- Advisor: `jacob.taurel@wealthgraph.io` / `advisor123`
- Operations: `ops@wealthgraph.io` / `ops123`

## Project Structure

```
wealth-management-platform/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app + startup seed
│   │   ├── models/                    # 10 SQLAlchemy ORM models
│   │   ├── api/                       # 7 API routers
│   │   ├── services/
│   │   │   ├── import_pipeline.py     # 5-step CSV import engine
│   │   │   ├── ownership_graph.py     # Recursive graph traversal
│   │   │   ├── portfolio_calculator.py # Aggregation + roll-up
│   │   │   ├── data_cleansing.py      # Ticker/currency/date/amount normalization
│   │   │   └── currency_converter.py  # Multi-currency FX conversion
│   │   ├── auth/                      # JWT + RBAC
│   │   └── seed/                      # Rodriguez family demo data
│   └── tests/                         # 44 tests
├── frontend/
│   └── src/
│       ├── pages/                     # 7 pages
│       ├── components/                # Charts, tables, layout
│       ├── hooks/                     # React Query data hooks
│       └── api/                       # Typed API client
├── sample_data/                       # CSV files for demo
└── docs/
    └── screenshots/                   # UI screenshots
```
