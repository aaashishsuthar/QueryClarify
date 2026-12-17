
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SQLGenerationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sql: str = Field(
        description="Generated PostgreSQL query."
    )

    explanation: str = Field(
        min_length=5,
        max_length=1000,
        description="Explanation of the generated query."
    )

    clarification_required: bool

    clarification_question: str | None = None

    @model_validator(mode="after")
    def validate_clarification_state(self):

        if self.clarification_required:

            if self.sql.strip():
                raise ValueError(
                    "SQL must be empty when clarification is required."
                )

            if not self.clarification_question:
                raise ValueError(
                    "A clarification question is required."
                )

        else:

            if not self.sql.strip():
                raise ValueError(
                    "SQL cannot be empty when clarification is not required."
                )

            if self.clarification_question is not None:
                raise ValueError(
                    "Clarification question must be None when clarification is not required."
                )

        return self
