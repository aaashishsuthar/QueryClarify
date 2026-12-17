
from app.database.base import Base
from app.database.connection import engine
import app.models


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    create_tables()
