
from pydantic import BaseModel, Field
from typing import Literal


class JobAnalysis(BaseModel):

    job_title: str

    company_name: str

    experience_required: str

    required_skills: list[str]

    preferred_skills: list[str]

    matching_skills: list[str]

    missing_skills: list[str]

    relevant_experience: list[str]

    experience_gaps: list[str]

    match_score: int = Field(ge=0, le=100)

    recommendation: Literal[
        "APPLY",
        "CONSIDER",
        "SKIP"
    ]

    reasoning: str

    improvement_suggestions: list[str]
