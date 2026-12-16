# PRISM-SFC Dashboard User Guide

## Launch Commands
1. **Start FastAPI Backend:**
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
   ```
2. **Start React Frontend:**
   ```powershell
   cd frontend
   npm run dev
   ```
3. Open `http://localhost:5173` (API docs at `http://127.0.0.1:8000/docs`).
