# FLYBIT – Flight Disruption Intelligence Platform

A simulated aviation analytics platform. This Phase 1 starter provides the Flask
website shell and a dark dashboard using clearly labelled demonstration values.

## Phase 1 dependencies
- Flask

Later phases will add Pandas, DuckDB, Parquet, Faker, dbt, and the API-powered
LangGraph assistant. They are intentionally not installed yet.

## Run on Windows
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

All dashboard numbers and flight records currently shown are illustrative
demonstration values, not live aviation data.
