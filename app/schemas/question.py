
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class QuestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        min_length=3,
        max_length=2000,
        description="Natural language question submitted by the user."
    )


class ClarificationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    original_question: str = Field(
        min_length=3,
        max_length=2000
    )

    selected_interpretation: str = Field(
        min_length=3,
        max_length=200
    )


class ClarificationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["clarification_required"] = "clarification_required"

    original_question: str

    clarification_question: str

    ambiguity_reason: str

    possible_interpretations: list[str]


class QueryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["query_result"] = "query_result"

    original_question: str

    sql: str

    columns: list[str]

    rows: list[dict[str, Any]]

    row_count: int

    explanation: str
