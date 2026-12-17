
from unittest.mock import patch

from app.services.query_executor import execute_query


def test_execute_valid_select_query():
    result = execute_query(
        "SELECT name FROM customers LIMIT 5"
    )

    assert result["is_successful"] is True
    assert result["columns"] == ["name"]
    assert len(result["rows"]) == 5
    assert result["row_count"] == 5
    assert result["error"] is None


def test_reject_delete_query():
    result = execute_query(
        "DELETE FROM customers"
    )

    assert result["is_successful"] is False
    assert result["rows"] == []
    assert "Only SELECT" in result["error"]


def test_reject_invalid_column():
    result = execute_query(
        "SELECT imaginary_column FROM customers LIMIT 10"
    )

    assert result["is_successful"] is False
    assert result["rows"] == []
    assert "does not exist" in result["error"]


def test_reject_query_without_limit():
    result = execute_query(
        "SELECT name FROM customers"
    )

    assert result["is_successful"] is False
    assert "LIMIT" in result["error"]


def test_execute_join_and_aggregation():
    result = execute_query(
        """
        SELECT c.name, COUNT(o.id) AS order_count
        FROM customers c
        JOIN orders o ON c.id = o.customer_id
        GROUP BY c.id, c.name
        ORDER BY order_count DESC
        LIMIT 10
        """
    )

    assert result["is_successful"] is True
    assert result["columns"] == ["name", "order_count"]
    assert result["row_count"] == 10


def test_rejected_query_never_reaches_database():
    with patch(
        "app.services.query_executor.query_engine.connect"
    ) as mock_connect:

        result = execute_query(
            "DELETE FROM customers"
        )

        assert result["is_successful"] is False
        mock_connect.assert_not_called()
