
import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from app.services.schema_service import get_database_schema


ALLOWED_STATEMENT_TYPES = {
    "Select",
    "Union",
    "Intersect",
    "Except",
}

FORBIDDEN_NODE_TYPES = {
    "Insert",
    "Update",
    "Delete",
    "Merge",
    "Create",
    "Drop",
    "Alter",
    "TruncateTable",
    "Command",
    "Transaction",
    "Grant",
    "Revoke",
    "Copy",
    "Use",
    "Set",
    "Pragma",
    "Attach",
    "Detach",
    "Into",
    "Lock",
}

MAX_LIMIT = 1000

ALLOWED_FUNCTIONS = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "LOWER",
    "UPPER",
    "TRIM",
    "LENGTH",
    "ROUND",
    "ABS",
    "CEIL",
    "FLOOR",
    "DATE_TRUNC",
    "EXTRACT",
    "NOW",
}


def get_allowed_schema() -> dict:
    """
    Retrieve approved tables and their columns
    from the live database schema.
    """

    schema = get_database_schema()

    return {
        table_name.lower(): {
            column["name"].lower()
            for column in details["columns"]
        }
        for table_name, details in schema.items()
    }


def validate_query_limit(statement) -> dict:
    """
    Require a numeric LIMIT between 0 and MAX_LIMIT
    on the outermost query.
    """

    limit_clause = statement.args.get("limit")

    if limit_clause is None:
        return {
            "is_valid": False,
            "reason": "Query must include a LIMIT clause."
        }

    limit_expression = limit_clause.expression

    if not isinstance(limit_expression, exp.Literal):
        return {
            "is_valid": False,
            "reason": "LIMIT must be a numeric integer."
        }

    if limit_expression.is_string or not limit_expression.is_number:
        return {
            "is_valid": False,
            "reason": "LIMIT must be a numeric integer."
        }

    try:
        limit_value = int(limit_expression.this)

    except (TypeError, ValueError):
        return {
            "is_valid": False,
            "reason": "LIMIT must be a valid integer."
        }

    if limit_value < 0:
        return {
            "is_valid": False,
            "reason": "LIMIT cannot be negative."
        }

    if limit_value > MAX_LIMIT:
        return {
            "is_valid": False,
            "reason": (
                f"LIMIT cannot exceed {MAX_LIMIT} rows."
            )
        }

    return {
        "is_valid": True,
        "reason": "Query row limit is acceptable."
    }


def validate_functions(statement) -> dict:
    """
    Reject SQL functions that are not explicitly approved.
    """

    for function in statement.find_all(exp.Func):

        if isinstance(function, exp.Anonymous):
            function_name = function.name.upper()

        else:
            function_name = function.sql_name().upper()

        if function_name not in ALLOWED_FUNCTIONS:
            return {
                "is_valid": False,
                "reason": (
                    f"SQL function '{function_name}' "
                    "is not approved."
                )
            }

    return {
        "is_valid": True,
        "reason": "All SQL functions are approved."
    }


def validate_sql(sql: str) -> dict:
    """
    Validate one read-only PostgreSQL query against
    approved tables, columns, functions and row limits.
    """

    if not isinstance(sql, str) or not sql.strip():
        return {
            "is_valid": False,
            "reason": "SQL query cannot be empty."
        }

    try:
        statements = sqlglot.parse(sql, read="postgres")

    except ParseError:
        return {
            "is_valid": False,
            "reason": "SQL syntax could not be parsed."
        }

    if len(statements) != 1 or statements[0] is None:
        return {
            "is_valid": False,
            "reason": "Exactly one SQL statement is allowed."
        }

    statement = statements[0]

    if type(statement).__name__ not in ALLOWED_STATEMENT_TYPES:
        return {
            "is_valid": False,
            "reason": "Only SELECT queries are allowed."
        }

    for node in statement.walk():
        node_type = type(node).__name__

        if node_type in FORBIDDEN_NODE_TYPES:
            return {
                "is_valid": False,
                "reason": (
                    f"Unsupported or potentially unsafe SQL "
                    f"operation detected: {node_type}."
                )
            }

    # Validate SQL functions.
    function_result = validate_functions(statement)

    if not function_result["is_valid"]:
        return function_result

    # Validate the outermost query's result-row limit.
    limit_result = validate_query_limit(statement)

    if not limit_result["is_valid"]:
        return limit_result

    try:
        allowed_schema = get_allowed_schema()

    except Exception:
        return {
            "is_valid": False,
            "reason": "Could not retrieve the database schema."
        }

    # Find every table referenced in the query.
    referenced_tables = list(statement.find_all(exp.Table))

    if not referenced_tables:
        return {
            "is_valid": False,
            "reason": "Query must reference an approved database table."
        }

    # Map table names and aliases to their real table names.
    table_aliases = {}

    for table in referenced_tables:
        table_name = table.name.lower()

        if table_name not in allowed_schema:
            return {
                "is_valid": False,
                "reason": (
                    f"Table '{table_name}' is not present "
                    f"in the approved database schema."
                )
            }

        if table.catalog:
            return {
                "is_valid": False,
                "reason": "Cross-database references are not allowed."
            }

        if table.db and table.db.lower() != "public":
            return {
                "is_valid": False,
                "reason": "Only the public schema is allowed."
            }

        table_aliases[table.alias_or_name.lower()] = table_name

    # Collect aliases defined in SELECT projections.
    output_aliases = set()

    for select in statement.find_all(exp.Select):
        for projection in select.expressions:
            if isinstance(projection, exp.Alias):
                output_aliases.add(projection.alias.lower())

    # Validate every referenced column.
    for column in statement.find_all(exp.Column):

        column_name = column.name.lower()
        qualifier = column.table.lower()

        # Handle * and table_alias.*.
        if column.is_star:
            if qualifier and qualifier not in table_aliases:
                return {
                    "is_valid": False,
                    "reason": f"Unknown table alias '{qualifier}'."
                }
            continue

        # Allow output aliases such as ORDER BY order_count.
        if not qualifier and column_name in output_aliases:
            continue

        # Validate qualified columns such as c.name.
        if qualifier:

            if qualifier not in table_aliases:
                return {
                    "is_valid": False,
                    "reason": f"Unknown table alias '{qualifier}'."
                }

            actual_table = table_aliases[qualifier]

            if column_name not in allowed_schema[actual_table]:
                return {
                    "is_valid": False,
                    "reason": (
                        f"Column '{column_name}' does not exist "
                        f"in table '{actual_table}'."
                    )
                }

        # Validate unqualified columns such as name.
        else:

            matching_tables = [
                table_name
                for table_name in set(table_aliases.values())
                if column_name in allowed_schema[table_name]
            ]

            if not matching_tables:
                return {
                    "is_valid": False,
                    "reason": (
                        f"Column '{column_name}' does not exist "
                        f"in the referenced tables."
                    )
                }

            if len(matching_tables) > 1:
                return {
                    "is_valid": False,
                    "reason": (
                        f"Column '{column_name}' is ambiguous. "
                        "Qualify it with a table name or alias."
                    )
                }

    return {
        "is_valid": True,
        "reason": (
            "SQL passed structural, table, column, "
            "function, and row-limit validation."
        )
    }


if __name__ == "__main__":

    test_queries = [
        "SELECT name FROM customers LIMIT 10",

        "SELECT COUNT(*) FROM orders LIMIT 10",

        "SELECT LOWER(name) FROM customers LIMIT 10",

        "SELECT pg_sleep(5) FROM customers LIMIT 10",

        "SELECT name FROM customers",

        "SELECT name FROM customers LIMIT 5000",

        "SELECT imaginary_column FROM customers LIMIT 10",

        """
        SELECT c.name, COUNT(o.id) AS order_count
        FROM customers c
        JOIN orders o ON c.id = o.customer_id
        GROUP BY c.id, c.name
        ORDER BY order_count DESC
        LIMIT 10
        """,
    ]

    for query in test_queries:

        result = validate_sql(query)

        print("\nQuery:", query)
        print("Valid:", result["is_valid"])
        print("Reason:", result["reason"])
