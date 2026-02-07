# Campus Events & Facilities AI Agent (Prototype)

This project is a complete prototype for an AI agent that supports campus events, facilities queries, and booking workflows.

Files & Structure

- `design/architecture.md` — Agent architecture, components, decisions, and libraries.
- `design/flow.mmd` — Mermaid flow diagram (intent detection, retrieval, validation, confirmation, response).
- `backend/main.py` — FastAPI prototype implementing a simple NLU, availability checks, provisional bookings, and confirmation endpoint.
- `backend/requirements.txt` — Python dependencies.
- `backend/run.ps1` — PowerShell script to create a venv, install dependencies, and start the server.
- `data/events.json` & `data/facilities.json` — Mock campus systems data.

Quick run (Windows PowerShell)

```powershell
cd "c:\Users\ASUS\OneDrive\Desktop\ass"
powershell -NoProfile -ExecutionPolicy Bypass -File .\backend\run.ps1
```

API Endpoints

- `POST /query` — Send JSON payload `{ "user":"alice", "text":"I want to book Lab 101 tomorrow 10am-12pm", "confirm": false }`.
- `POST /confirm` — Finalize a provisional booking by posting the provisional booking object.

Submission Note

Once you're ready, push the folder to a public GitHub repository and paste the link here.
