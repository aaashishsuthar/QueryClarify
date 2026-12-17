
import pytest
from pydantic import ValidationError

from app.services.sql_generation_service import (
    prepare_sql_generation,
    parse_sql_generation_response
)


def test_prepare_sql_generation():
    prompt = prepare_sql_generation(
        "Show all customers"
    )

    assert isinstance(prompt, str)
    assert len(prompt) > 0
    assert "TABLE: customers" in prompt
    assert "Show all customers" in prompt


def test_parse_valid_sql_response():
    model_response = {
        "sql": "SELECT * FROM customers LIMIT 100",
        "explanation": "Retrieves customer records.",
        "clarification_required": False,
        "clarification_question": None
    }

    result = parse_sql_generation_response(model_response)

    assert result.sql == "SELECT * FROM customers LIMIT 100"
    assert result.clarification_required is False


def test_parse_valid_clarification_response():
    model_response = {
        "sql": "",
        "explanation": "The spending definition is unclear.",
        "clarification_required": True,
        "clarification_question": "Should cancelled orders be included?"
    }

    result = parse_sql_generation_response(model_response)

    assert result.clarification_required is True
    assert result.sql == ""


def test_reject_invalid_model_response():
    model_response = {
        "sql": "",
        "explanation": "Invalid response.",
        "clarification_required": False,
        "clarification_question": None
    }

    with pytest.raises(ValidationError):
        parse_sql_generation_response(model_response)


def test_reject_unexpected_model_fields():
    model_response = {
        "sql": "SELECT * FROM customers LIMIT 100",
        "explanation": "Retrieves customer records.",
        "clarification_required": False,
        "clarification_question": None,
        "extra_data": "unexpected"
    }

    with pytest.raises(ValidationError):
        parse_sql_generation_response(model_response)
