
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError


# Load environment variables from the project root
load_dotenv()


# --------------------------------------------------
# Administrator database configuration
# Used for schema inspection and database management.
# --------------------------------------------------

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


if not all([DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]):
    raise RuntimeError(
        "Missing administrator database configuration in .env file."
    )


ADMIN_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)


# Administrator engine
engine = create_engine(
    ADMIN_DATABASE_URL,
    pool_pre_ping=True
)


# --------------------------------------------------
# Read-only database configuration
# Used for executing user-generated SQL queries.
# --------------------------------------------------

QUERY_DB_USER = os.getenv("QUERY_DB_USER")
QUERY_DB_PASSWORD = os.getenv("QUERY_DB_PASSWORD")


if not all([QUERY_DB_USER, QUERY_DB_PASSWORD]):
    raise RuntimeError(
        "Missing read-only database credentials in .env file."
    )


QUERY_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=QUERY_DB_USER,
    password=QUERY_DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)


# Read-only query engine
query_engine = create_engine(
    QUERY_DATABASE_URL,
    pool_pre_ping=True
)


def test_connection():
    """
    Test the administrator database connection.
    """

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT version();")
            )

            return result.scalar_one()

    except SQLAlchemyError as error:
        raise RuntimeError(
            "Could not connect to PostgreSQL. "
            "Check your administrator configuration."
        ) from error


def test_query_connection():
    """
    Test the restricted read-only database connection.
    """

    try:
        with query_engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_user;")
            )

            return result.scalar_one()

    except SQLAlchemyError as error:
        raise RuntimeError(
            "Could not connect using the read-only database account."
        ) from error
