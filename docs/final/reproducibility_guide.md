# PRISM-SFC — Reproducibility Guide

## 1. Environment Setup
```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
cd frontend && npm install && cd ..
```

## 2. Run Full Test Suite & Frontend Build
```powershell
.\.venv\Scripts\python.exe -m pytest -v
cd frontend && npm test && npm run build
```

## 3. Reproduce Phase 6.10 Experiments & Plots
```powershell
.\.venv\Scripts\python.exe -m experiments.phase_6_10.runners.run_all
.\.venv\Scripts\python.exe -m experiments.phase_6_10.runners.complete_evidence
.\.venv\Scripts\python.exe -m experiments.phase_6_10.runners.regenerate_plots
```

## 4. Launch Monitoring Backend & Dashboard
```powershell
.\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
cd frontend && npm run dev
```
