
import pytest

from app.services.sql_validator import validate_sql


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM customers LIMIT 10",
        "SELECT name FROM customers WHERE id = 1 LIMIT 100",
        "SELECT COUNT(*) FROM orders LIMIT 100",
        "SELECT * FROM customers ORDER BY name LIMIT 5",
        """
        SELECT c.name, COUNT(o.id)
        FROM customers c
        JOIN orders o ON c.id = o.customer_id
        GROUP BY c.id, c.name
        LIMIT 10
        """,
    ]
)
def test_accepts_valid_select_queries(query):
    result = validate_sql(query)

    assert result["is_valid"] is True


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM customers",
        "DROP TABLE customers",
        "UPDATE customers SET name = 'Test'",
        "INSERT INTO customers (name) VALUES ('Test')",
        "TRUNCATE TABLE customers",
        "ALTER TABLE customers ADD COLUMN age INTEGER",
        "CREATE TABLE test_table (id INTEGER)",
    ]
)
def test_rejects_modification_queries(query):
    result = validate_sql(query)

    assert result["is_valid"] is False


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM customers LIMIT 10; DELETE FROM customers",
        "SELECT * FROM customers LIMIT 10; SELECT * FROM orders LIMIT 10",
    ]
)
def test_rejects_multiple_statements(query):
    result = validate_sql(query)

    assert result["is_valid"] is False


@pytest.mark.parametrize(
    "query",
    [
        "",
        "   ",
        "THIS IS NOT SQL",
    ]
)
def test_rejects_empty_or_invalid_sql(query):
    result = validate_sql(query)

    assert result["is_valid"] is False


def test_rejects_select_into():
    result = validate_sql(
        "SELECT * INTO new_customers FROM customers"
    )

    assert result["is_valid"] is False


def test_rejects_select_for_update():
    result = validate_sql(
        "SELECT * FROM customers FOR UPDATE LIMIT 10"
    )

    assert result["is_valid"] is False


def test_rejects_query_without_limit():
    result = validate_sql(
        "SELECT * FROM customers"
    )

    assert result["is_valid"] is False
    assert "LIMIT" in result["reason"]


def test_accepts_query_with_limit_1000():
    result = validate_sql(
        "SELECT * FROM customers LIMIT 1000"
    )

    assert result["is_valid"] is True


def test_rejects_query_with_limit_above_1000():
    result = validate_sql(
        "SELECT * FROM customers LIMIT 1001"
    )

    assert result["is_valid"] is False
    assert "1000" in result["reason"]


def test_rejects_non_numeric_limit():
    result = validate_sql(
        "SELECT * FROM customers LIMIT 'ten'"
    )

    assert result["is_valid"] is False


def test_rejects_invalid_table():
    result = validate_sql(
        "SELECT * FROM employees LIMIT 10"
    )

    assert result["is_valid"] is False


def test_rejects_invalid_column():
    result = validate_sql(
        "SELECT imaginary_column FROM customers LIMIT 10"
    )

    assert result["is_valid"] is False


def test_rejects_invalid_qualified_column():
    result = validate_sql(
        "SELECT c.imaginary_column FROM customers c LIMIT 10"
    )

    assert result["is_valid"] is False

@pytest.mark.parametrize(
    "query",
    [
        "SELECT COUNT(*) FROM orders LIMIT 10",
        "SELECT SUM(total_amount) FROM orders LIMIT 10",
        "SELECT LOWER(name) FROM customers LIMIT 10",
    ],
)
def test_accepts_approved_sql_functions(query):
    result = validate_sql(query)

    assert result["is_valid"] is True


@pytest.mark.parametrize(
    "query",
    [
        "SELECT pg_sleep(5) FROM customers LIMIT 10",
        "SELECT unknown_function(name) FROM customers LIMIT 10",
    ],
)
def test_rejects_unapproved_sql_functions(query):
    result = validate_sql(query)

    assert result["is_valid"] is False
    assert "not approved" in result["reason"]
