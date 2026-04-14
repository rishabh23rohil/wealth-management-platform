from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.api import entities, portfolio, holdings, transactions, imports, audit, auth, ai_assistant
from app.seed.seed_all import run_seed

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WealthGraph Platform",
    description="Portfolio data aggregation, validation, and reporting — inspired by Addepar",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(entities.router)
app.include_router(portfolio.router)
app.include_router(holdings.router)
app.include_router(transactions.router)
app.include_router(imports.router)
app.include_router(audit.router)
app.include_router(ai_assistant.router)


@app.on_event("startup")
def startup_event():
    run_seed()


@app.get("/")
def root():
    return {
        "name": "WealthGraph Platform",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
