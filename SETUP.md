# ReStore - Environment Setup

## Python Environment

**Important:** System Python 3.14 is NOT compatible with `inference-sdk`. This project requires Python 3.12.

### Initial Setup (one-time)

```powershell
# Create virtual environment with Python 3.12
py -3.12 -m venv venv

# Enable script execution (if needed)
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### Activate Virtual Environment (every session)

```powershell
.\venv\Scripts\Activate.ps1
```

You should see:
```
(venv) PS C:\Users\mhare\Desktop\ecoloop_ai>
```

### Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Verify Installation

```powershell
python -c "import flask, flask_sqlalchemy, flask_cors, flask_login, inference_sdk; print('All packages installed OK')"
```

## Running the App

```powershell
.\venv\Scripts\Activate.ps1
python run.py
```

Open: http://127.0.0.1:5000

## Testing Roboflow Connection

```powershell
.\venv\Scripts\Activate.ps1
python test_roboflow.py
```

## Key Details

| Item | Value |
|------|-------|
| Python Version | 3.12.10 |
| Virtual Env | `./venv` |
| Roboflow Workspace | `harendras-workspace-qak91` |
| Roboflow Workflow | `detect-and-classify` |
| API Key Location | Hardcoded in `app/ai_engine.py` |
| Database | `ecoloop.db` (SQLite) |
| Upload Folder | `static/uploads/` |
