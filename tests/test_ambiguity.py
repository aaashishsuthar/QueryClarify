
import pytest

from app.services.ambiguity_service import detect_ambiguity


@pytest.mark.parametrize(
    "question, expected",
    [
        ("Show the best customers", True),
        ("Show the top customers", True),
        ("Show popular products", True),
        ("Show valuable customers", True),
        ("Show all customers", False),
        ("Show all products", False),
        ("Show the top 5 customers by revenue", False),
        ("Show popular products by units sold", False),
        ("Show best customers by total spending", False),
    ]
)
def test_detect_ambiguity(question, expected):
    result = detect_ambiguity(question)

    assert result["is_ambiguous"] is expected


def test_ambiguous_question_contains_interpretations():
    result = detect_ambiguity("Show the best customers")

    assert result["is_ambiguous"] is True
    assert result["ambiguous_term"] == "best"
    assert len(result["possible_interpretations"]) >= 2


def test_clear_question_has_no_ambiguity():
    result = detect_ambiguity("Show all customers")

    assert result["is_ambiguous"] is False
    assert result["ambiguous_term"] is None
    assert result["possible_interpretations"] == []
