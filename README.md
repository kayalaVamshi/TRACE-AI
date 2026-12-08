# TRACE-AI — Milestone 1

A small Windows-friendly prototype for multi-turn AI-agent testing.

## Requirements
- Windows 10/11
- Python 3.11 or 3.12 (recommended for this starter)
- Internet connection for installing dependencies
- 16 GB RAM is sufficient; no dedicated GPU is required for this milestone

## Setup (PowerShell)

```powershell
py --version
```

If Python is missing, install Python 3.12 from https://www.python.org/downloads/ and select **Add python.exe to PATH**.

From the folder containing this README:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run this once in the same terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Alternative: do not activate the environment; run:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## Test it
Open:
- http://127.0.0.1:8000/
- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs

In Swagger UI:
1. Open `POST /tests/run`.
2. Click **Try it out**.
3. Use:
   ```json
   {
     "agent_type": "mock_helpdesk",
     "suite": "starter"
   }
   ```
4. Click **Execute**.
5. Inspect the response. The context-retention test is intentionally seeded to fail so the failure detector has something reproducible to identify.

You can also use PowerShell:

```powershell
$body = @{
  agent_type = "mock_helpdesk"
  suite = "starter"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/tests/run" -Method Post -ContentType "application/json" -Body $body
```

## API endpoints
- `GET /` — service information
- `GET /health` — health check
- `GET /agents` — available prototype agents
- `POST /tests/run` — execute the starter test suite
- `GET /tests/{report_id}` — retrieve an in-memory report

## Important limitations
- Uses a deterministic mock agent, not a real LLM.
- Uses in-memory report storage; restarting the server clears reports.
- Uses simple keyword checks, not semantic evaluation.
- No external tools are called and no real service is disrupted.

These limitations are intentional for Milestone 1. The next milestone will introduce a real agent adapter, stronger scenario definitions, persistent storage and richer trace events.
