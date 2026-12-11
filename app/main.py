"""Rubric Scoring API."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import create_submission, get_submission, init_db
from app.schemas import SubmissionCreate, SubmissionResponse
from app.scoring import RUBRIC, calculate_total, get_max_score


def create_app(database_path: str | None = None) -> FastAPI:
    db_path = database_path or os.getenv("DATABASE_PATH", "data/rubric.db")
    app = FastAPI(
        title="Rubric Scoring API",
        description=(
            "A standalone prototype that validates rubric scores, calculates totals, "
            "and stores submissions in SQLite."
        ),
        version="1.0.0",
    )

    @app.on_event("startup")
    def startup() -> None:
        init_db(db_path)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        details = []
        for error in exc.errors():
            details.append({
                "field": ".".join(str(part) for part in error.get("loc", [])),
                "message": error.get("msg", "Invalid value"),
            })
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed",
                    "details": details,
                }
            },
        )

    @app.get("/health", tags=["System"])
    def health():
        return {"status": "ok"}

    @app.get("/api/v1/rubric", tags=["Rubric"])
    def read_rubric():
        return {
            "criteria": RUBRIC,
            "max_total_score": get_max_score(),
        }

    @app.post(
        "/api/v1/submissions",
        response_model=SubmissionResponse,
        status_code=201,
        tags=["Submissions"],
    )
    def submit_scores(payload: SubmissionCreate):
        total = calculate_total(payload.scores)
        maximum = get_max_score()
        created_at = datetime.now(timezone.utc).isoformat()

        submission_id = create_submission(
            db_path,
            payload.student_name,
            json.dumps(payload.scores, sort_keys=True),
            total,
            maximum,
            created_at,
        )

        return {
            "id": submission_id,
            "student_name": payload.student_name,
            "scores": payload.scores,
            "total_score": total,
            "max_score": maximum,
            "percentage": round((total / maximum) * 100, 2),
            "status": "success",
            "created_at": created_at,
        }

    @app.get(
        "/api/v1/submissions/{submission_id}",
        response_model=SubmissionResponse,
        tags=["Submissions"],
    )
    def read_submission(submission_id: int):
        row = get_submission(db_path, submission_id)
        if row is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "SUBMISSION_NOT_FOUND",
                    "message": f"Submission {submission_id} was not found",
                },
            )
        scores = json.loads(row["scores_json"])
        total = row["total_score"]
        maximum = row["max_score"]
        return {
            "id": row["id"],
            "student_name": row["student_name"],
            "scores": scores,
            "total_score": total,
            "max_score": maximum,
            "percentage": round((total / maximum) * 100, 2),
            "status": "success",
            "created_at": row["created_at"],
        }

    return app


app = create_app()
