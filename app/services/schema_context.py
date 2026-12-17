
from app.services.schema_service import get_database_schema


def build_schema_context() -> str:
    """
    Convert the database schema into a structured text description.
    """

    schema = get_database_schema()

    context_parts = [
        "DATABASE SCHEMA",
        "The following tables and relationships exist in the database."
    ]

    for table_name, details in sorted(schema.items()):

        context_parts.append(f"\nTABLE: {table_name}")

        context_parts.append("COLUMNS:")

        for column in details["columns"]:
            nullable = "NULL" if column["nullable"] else "NOT NULL"

            context_parts.append(
                f"- {column['name']} "
                f"({column['type']}, {nullable})"
            )

        primary_key = details["primary_key"]

        if primary_key:
            context_parts.append(
                f"PRIMARY KEY: {', '.join(primary_key)}"
            )

        foreign_keys = details["foreign_keys"]

        if foreign_keys:
            context_parts.append("FOREIGN KEYS:")

            for foreign_key in foreign_keys:
                source_columns = ", ".join(
                    foreign_key["column"]
                )

                target_columns = ", ".join(
                    foreign_key["references_column"]
                )

                context_parts.append(
                    f"- {source_columns} references "
                    f"{foreign_key['references_table']}."
                    f"{target_columns}"
                )

    return "\n".join(context_parts)


if __name__ == "__main__":
    print(build_schema_context())
