# StratEdge AI
**AI-Powered Enterprise Business Analytics & Strategic Decision Intelligence**  
*Transform Business Data Into Strategic Decisions.*

StratEdge AI is a modular Streamlit analytics workspace with a standalone FastAPI service. It includes 14 workspaces, generated demonstration transactions, shared upload state, data profiling, KPI analysis, forecasting, model evaluation, evidence-based rules, and scenario simulations.

## Features
- 14 workspaces: Executive Command Center, Revenue Intelligence, Profitability Analytics, Customer Intelligence, Sales Performance, Marketing Intelligence, Financial Planning, Predictive Analytics, Product Intelligence, Pricing Intelligence, Market Intelligence, Operational Analytics, Scenario Planning Studio, and Data & Model Intelligence.
- Shared CSV, XLSX, XLS, JSON/JSONL, Parquet, TXT, XML, ZIP, and SQLite/DB ingestion (Parquet needs `pyarrow`; Excel support uses `openpyxl`/`xlrd`).
- Sample data loads automatically. Uploaded data replaces the active dataset and persists across workspace navigation for the current Streamlit session.
- Evidence-linked deterministic recommendation rules; no LLM/API key required.
- Chronological holdout forecasting and separate general-purpose model workbench.
- FastAPI endpoints and interactive OpenAPI docs.
- CSV exports, dataset preview, data quality profile, correlation analysis.

## Run locally (Windows CMD)
```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Run locally (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Run API separately
```bash
uvicorn api.main:app --reload --port 8000
```
Then open `http://127.0.0.1:8000/docs`. The Streamlit dashboard runs independently and does not require the API server.

## Streamlit Community Cloud
1. Push the complete repository to GitHub.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `dashboard/app.py`.
4. Use Python 3.11 in the app's advanced settings if available.
5. Keep `requirements.txt`, `dashboard/`, `src/`, `components/`, and `assets/` at repository root.
6. Deploy. No API service or secret is required for the dashboard.

## Data mapping and interpretation
The application detects common field aliases (revenue/sales, cost/COGS, profit, order date, customer ID, product, region, category, segment, quantity). If a required field is missing, the relevant workspace displays a requirement message rather than fabricating a metric. Review each workspace's notes: marketing ROAS requires channel and campaign cost and uses available revenue as an attribution proxy only where campaign-level rows exist; pricing demand response is user-entered scenario input, not learned elasticity; operating profit is not inferred from revenue alone.

## Testing
```bash
pytest -q
```

## Project structure
- `dashboard/`: Streamlit application and workspace configuration
- `api/`: FastAPI app, routes, and Pydantic request schemas
- `src/`: ingestion, analytics, forecasting, ML, recommendations, simulations, utilities
- `components/`: reusable presentation components
- `assets/`: local SVG logo, favicon, and styling
- `tests/`: core unit tests

## Notes
Synthetic sample transactions are demonstration data, not real company records. Model performance depends on uploaded data quality, sample size, target definition, and feature relevance. Forecasts and simulations are estimates under stated assumptions, not guaranteed outcomes.
