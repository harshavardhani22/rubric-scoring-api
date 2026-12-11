# Rubric Scoring API

A standalone backend prototype for a simulated assessment environment. It validates rubric score ranges, calculates totals, returns consistent validation errors, and persists submissions in SQLite.

## Technology

- Python 3.10+
- FastAPI and Pydantic
- SQLite (Python standard library)
- Pytest and HTTPX

## Rubric used in this prototype

The assignment does not prescribe individual rubric categories, so this prototype uses four illustrative criteria. Each criterion has a maximum of 25 points (100 points total).

| Criterion | Maximum |
|---|---:|
| technical | 25 |
| communication | 25 |
| problem_solving | 25 |
| presentation | 25 |
| **Total** | **100** |

These categories are sample data and can be changed in `app/scoring.py` if the mentor provides a different rubric.

## Setup

### Windows PowerShell

```powershell
py -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run `venv\Scripts\activate.bat` in Command Prompt instead.

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is at `http://127.0.0.1:8000/docs`.

SQLite database is created automatically at `data/rubric.db` by default. Set the `DATABASE_PATH` environment variable to use another location.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/v1/rubric` | View criteria and maximum scores |
| POST | `/api/v1/submissions` | Validate, total, and save scores |
| GET | `/api/v1/submissions/{id}` | Retrieve a saved submission |

## Example request

`POST /api/v1/submissions`

```json
{
  "student_name": "Harsha",
  "scores": {
    "technical": 25,
    "communication": 20,
    "problem_solving": 25,
    "presentation": 20
  }
}
```

Example response (the generated `id` and timestamp will vary):

```json
{
  "id": 1,
  "student_name": "Harsha",
  "scores": {
    "technical": 25,
    "communication": 20,
    "problem_solving": 25,
    "presentation": 20
  },
  "total_score": 90,
  "max_score": 100,
  "percentage": 90.0,
  "status": "success",
  "created_at": "2026-12-11T10:00:00+00:00"
}
```

## Validation and error behavior

- Every required criterion must be present exactly once.
- Unknown criteria are rejected.
- Each score must be an integer from 0 through 25, inclusive.
- Student name must contain non-whitespace text and be at most 100 characters.
- Extra request fields are rejected.
- Request validation errors return HTTP 422 with a consistent `error.code`, `error.message`, and `error.details` structure.
- A submission ID that does not exist returns HTTP 404.
- Each successful POST creates a new record; repeated identical requests are separate submissions (no accidental overwrite).

## Run automated tests

```bash
pytest -v
```

The tests cover health/rubric endpoints, successful total calculation, boundary and invalid scores, missing/unknown criteria, persistence/retrieval, and not-found behavior.

## Security and configuration

This prototype does not call external services and does not require API keys or other secrets. Database configuration is read from the `DATABASE_PATH` environment variable. Do not commit `.env` files, credentials, or real student data. The `.env.example` file contains only a non-secret configuration example.

## Suggested demo sequence

1. Open `/docs`.
2. Call `GET /api/v1/rubric`.
3. Submit a valid payload using `POST /api/v1/submissions`.
4. Submit a score of `26` to demonstrate range validation.
5. Retrieve the created record using its ID.
6. Run `pytest -v` in the terminal.
