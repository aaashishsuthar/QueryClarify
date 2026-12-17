
import pytest
from pydantic import ValidationError

from app.schemas import SQLGenerationResponse


def test_valid_sql_response():
    response = SQLGenerationResponse(
        sql="SELECT * FROM customers LIMIT 100",
        explanation="Retrieves customer records.",
        clarification_required=False,
        clarification_question=None
    )

    assert response.clarification_required is False
    assert "SELECT" in response.sql


def test_valid_clarification_response():
    response = SQLGenerationResponse(
        sql="",
        explanation="The spending metric needs clarification.",
        clarification_required=True,
        clarification_question="Should spending include cancelled orders?"
    )

    assert response.clarification_required is True
    assert response.sql == ""


def test_rejects_empty_sql_without_clarification():
    with pytest.raises(ValidationError):
        SQLGenerationResponse(
            sql="",
            explanation="A query should be generated.",
            clarification_required=False,
            clarification_question=None
        )


def test_rejects_sql_when_clarification_is_required():
    with pytest.raises(ValidationError):
        SQLGenerationResponse(
            sql="SELECT * FROM customers",
            explanation="Clarification is required.",
            clarification_required=True,
            clarification_question="Which metric do you mean?"
        )


def test_rejects_missing_clarification_question():
    with pytest.raises(ValidationError):
        SQLGenerationResponse(
            sql="",
            explanation="More information is needed.",
            clarification_required=True,
            clarification_question=None
        )


def test_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        SQLGenerationResponse(
            sql="SELECT * FROM customers LIMIT 100",
            explanation="Retrieves customer records.",
            clarification_required=False,
            clarification_question=None,
            unexpected_field="invalid"
        )


def test_rejects_empty_explanation():
    with pytest.raises(ValidationError):
        SQLGenerationResponse(
            sql="SELECT * FROM customers LIMIT 100",
            explanation="",
            clarification_required=False,
            clarification_question=None
        )
