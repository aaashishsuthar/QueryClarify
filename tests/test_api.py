
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


# --------------------------------------------------
# Existing question and clarification API tests
# --------------------------------------------------

def test_ambiguous_question_requires_clarification():
    response = client.post(
        "/questions",
        json={"question": "Show me the best customers"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "clarification_required"
    assert data["original_question"] == "Show me the best customers"
    assert len(data["possible_interpretations"]) >= 2


def test_clear_question_is_accepted():
    response = client.post(
        "/questions",
        json={"question": "Show all customers"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "received"


def test_valid_clarification_is_accepted():
    response = client.post(
        "/questions/clarify",
        json={
            "original_question": "Show me the best customers",
            "selected_interpretation": "Highest total spending"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "clarified"
    assert data["selected_interpretation"] == "Highest total spending"
    assert "Highest total spending" in data["clarified_question"]


def test_invalid_clarification_is_rejected():
    response = client.post(
        "/questions/clarify",
        json={
            "original_question": "Show me the best customers",
            "selected_interpretation": "Highest intelligence"
        }
    )

    assert response.status_code == 400


# --------------------------------------------------
# New SQL execution API tests
# --------------------------------------------------

@patch("app.main.execute_query")
def test_execute_valid_sql_query(mock_execute_query):

    mock_execute_query.return_value = {
        "is_successful": True,
        "columns": ["name"],
        "rows": [
            {"name": "Aadhya Verma"},
            {"name": "Myra Patel"}
        ],
        "row_count": 2,
        "error": None
    }

    response = client.post(
        "/queries/execute",
        json={
            "sql": "SELECT name FROM customers LIMIT 2"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["columns"] == ["name"]
    assert data["row_count"] == 2
    assert len(data["rows"]) == 2

    mock_execute_query.assert_called_once_with(
        "SELECT name FROM customers LIMIT 2"
    )


@patch("app.main.execute_query")
def test_reject_delete_query(mock_execute_query):

    mock_execute_query.return_value = {
        "is_successful": False,
        "columns": [],
        "rows": [],
        "row_count": 0,
        "error": "Only SELECT queries are allowed."
    }

    response = client.post(
        "/queries/execute",
        json={
            "sql": "DELETE FROM customers"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Only SELECT queries are allowed."
    )


@patch("app.main.execute_query")
def test_reject_invalid_column(mock_execute_query):

    mock_execute_query.return_value = {
        "is_successful": False,
        "columns": [],
        "rows": [],
        "row_count": 0,
        "error": (
            "Column 'imaginary_column' does not exist "
            "in the referenced tables."
        )
    }

    response = client.post(
        "/queries/execute",
        json={
            "sql": (
                "SELECT imaginary_column "
                "FROM customers LIMIT 10"
            )
        }
    )

    assert response.status_code == 400

    assert "does not exist" in response.json()["detail"]


@patch("app.main.execute_query")
def test_reject_excessive_limit(mock_execute_query):

    mock_execute_query.return_value = {
        "is_successful": False,
        "columns": [],
        "rows": [],
        "row_count": 0,
        "error": "LIMIT cannot exceed 1000 rows."
    }

    response = client.post(
        "/queries/execute",
        json={
            "sql": "SELECT * FROM customers LIMIT 5000"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "LIMIT cannot exceed 1000 rows."
    )


def test_reject_empty_sql_request():

    response = client.post(
        "/queries/execute",
        json={"sql": ""}
    )

    assert response.status_code == 422


def test_reject_missing_sql_field():

    response = client.post(
        "/queries/execute",
        json={}
    )

    assert response.status_code == 422
