
from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import query_engine
from app.services.sql_validator import validate_sql


# Maximum time allowed for one database query.
QUERY_TIMEOUT_MS = 5000


def serialize_value(value):
    """
    Convert database values into JSON-compatible Python values.

    Decimal values are converted to strings to preserve
    financial precision.
    """

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, timedelta):
        return str(value)

    if isinstance(value, UUID):
        return str(value)

    if isinstance(value, memoryview):
        return value.tobytes().hex()

    if isinstance(value, bytes):
        return value.hex()

    if isinstance(value, dict):
        return {
            key: serialize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            serialize_value(item)
            for item in value
        ]

    if value is None or isinstance(
        value, (str, int, float, bool)
    ):
        return value

    return str(value)


def execute_query(sql: str) -> dict:
    """
    Validate and safely execute a read-only SQL query.

    Execution uses the restricted database account,
    a read-only transaction, and a statement timeout.
    """

    # Step 1: Validate SQL before connecting for execution.
    validation_result = validate_sql(sql)

    if not validation_result["is_valid"]:
        return {
            "is_successful": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": validation_result["reason"]
        }

    try:
        # Step 2: Connect using the restricted read-only account.
        with query_engine.connect() as connection:

            # Step 3: Execute inside a read-only transaction.
            with connection.begin():

                connection.execute(
                    text("SET TRANSACTION READ ONLY")
                )

                # Step 4: Apply a query execution timeout.
                connection.execute(
                    text(
                        f"SET LOCAL statement_timeout = "
                        f"'{QUERY_TIMEOUT_MS}ms'"
                    )
                )

                # Step 5: Execute the validated SQL.
                result = connection.execute(text(sql))

                columns = list(result.keys())

                database_rows = result.fetchall()

                rows = [
                    {
                        column: serialize_value(value)
                        for column, value in zip(columns, row)
                    }
                    for row in database_rows
                ]

        # Step 6: Return structured results.
        return {
            "is_successful": True,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "error": None
        }

    except SQLAlchemyError:
        # Do not expose internal database errors to users.
        return {
            "is_successful": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": (
                "Query execution failed. "
                "Check the query and try again."
            )
        }
