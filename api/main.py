"""
IT Sector Financial Dashboard — API
Serves cleaned financial data + summary metrics as REST endpoints,
and the static dashboard (dashboard/index.html) as the frontend.

Run locally:   uvicorn main:app --reload --port 8000
Deploy:        Render / Railway (see README.md for step-by-step)
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pandas as pd
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(
    title="IT Sector Financial Dashboard API",
    description="Consolidated financials, ratios, and forecasts for TCS, Infosys, Wipro, HCLTech (FY16-FY26)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _load_csv(name):
    path = os.path.join(BASE_DIR, name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"{name} not found")
    return pd.read_csv(path)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/companies")
def companies():
    df = _load_csv("it_sector_financials.csv")
    return sorted(df["Company"].unique().tolist())


@app.get("/api/financials")
def financials(company: str | None = None):
    """Full cleaned dataset, optionally filtered by company (TCS, Infosys, Wipro, HCLTech)."""
    df = _load_csv("it_sector_financials_enriched.csv")
    if company:
        df = df[df["Company"].str.lower() == company.lower()]
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data for company '{company}'")
    return json.loads(df.to_json(orient="records"))


@app.get("/api/summary")
def summary():
    """Pre-computed CAGR, margins, ROCE, backtested forecast MAPE, FX correlation."""
    path = os.path.join(BASE_DIR, "summary_metrics.json")
    with open(path) as f:
        return json.load(f)


@app.get("/api/correlation")
def correlation():
    df = _load_csv("correlation_matrix.csv").set_index("Company")
    return json.loads(df.to_json(orient="index"))


# Serve the dashboard at the root
dashboard_dir = os.path.join(BASE_DIR, "dashboard")
if os.path.isdir(dashboard_dir):
    app.mount("/", StaticFiles(directory=dashboard_dir, html=True), name="dashboard")
