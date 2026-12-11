"""Rubric definition and score calculation."""

RUBRIC = {
    "technical": {"label": "Technical Skills", "max_score": 25},
    "communication": {"label": "Communication", "max_score": 25},
    "problem_solving": {"label": "Problem Solving", "max_score": 25},
    "presentation": {"label": "Presentation", "max_score": 25},
}


def calculate_total(scores: dict[str, int]) -> int:
    """Return the sum of criterion scores."""
    return sum(scores.values())


def get_max_score() -> int:
    return sum(item["max_score"] for item in RUBRIC.values())
