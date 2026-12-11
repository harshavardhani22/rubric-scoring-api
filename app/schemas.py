"""Pydantic request and response schemas."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator, model_validator

from app.scoring import RUBRIC


class SubmissionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    student_name: str = Field(min_length=1, max_length=100)
    scores: dict[str, StrictInt]

    @field_validator("student_name")
    @classmethod
    def trim_student_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("student_name must not be blank")
        return value

    @model_validator(mode="after")
    def validate_scores(self):
        expected = set(RUBRIC)
        supplied = set(self.scores)
        missing = sorted(expected - supplied)
        unexpected = sorted(supplied - expected)

        if missing:
            raise ValueError(f"Missing score criteria: {', '.join(missing)}")
        if unexpected:
            raise ValueError(f"Unknown score criteria: {', '.join(unexpected)}")

        for criterion, score in self.scores.items():
            maximum = RUBRIC[criterion]["max_score"]
            if score < 0 or score > maximum:
                raise ValueError(
                    f"{criterion} must be between 0 and {maximum}; received {score}"
                )
        return self


class SubmissionResponse(BaseModel):
    id: int
    student_name: str
    scores: dict[str, int]
    total_score: int
    max_score: int
    percentage: float
    status: str
    created_at: datetime
