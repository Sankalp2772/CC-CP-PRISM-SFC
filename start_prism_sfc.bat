@echo off
setlocal
cd /d "%~dp0"

echo Starting PRISM-SFC FastAPI Backend on http://127.0.0.1:8001 ...
start "PRISM-SFC Backend" .\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8001

echo Starting PRISM-SFC React Frontend on http://localhost:5173 ...
start "PRISM-SFC Frontend" cmd /k "cd /d frontend && npm run dev"

echo Waiting for servers to initialize...
timeout /t 6 /nobreak >nul

echo Opening PRISM-SFC Dashboard in browser...
start "" "http://localhost:5173"
start "" "http://127.0.0.1:8001/docs"
