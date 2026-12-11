# Implementation Notes

## Objective
Build a standalone rubric-scoring service for a simulated environment, with no real company integration.

## Approach
1. Defined a small, explicit rubric in `app/scoring.py`.
2. Used Pydantic schemas to validate the incoming request structure and score values.
3. Implemented total and percentage calculation in a separate scoring module.
4. Persisted successful submissions in SQLite using parameterized SQL statements.
5. Exposed REST endpoints through FastAPI.
6. Added a consistent JSON format for request validation errors.
7. Added automated tests using pytest and FastAPI TestClient.

## Business rules
- Four sample criteria: technical, communication, problem_solving, presentation.
- Each criterion accepts integer values from 0 to 25 inclusive.
- All four criteria are mandatory; unknown criteria are rejected.
- Total score is the sum of the four scores; maximum total is 100.
- A successful submission is stored as a new record.
- A missing record returns HTTP 404.

## API contract
- `GET /health`
- `GET /api/v1/rubric`
- `POST /api/v1/submissions`
- `GET /api/v1/submissions/{submission_id}`

## Test strategy
Automated tests cover normal operation, total calculation, invalid upper and lower boundaries, missing and unknown criteria, record retrieval, and missing-record behavior.

## Assumption
The assignment specifies range validation and total calculation but does not prescribe rubric categories or maximum values. The four 25-point criteria are an illustrative prototype rubric and should be adjusted if the mentor supplies a different rubric.
