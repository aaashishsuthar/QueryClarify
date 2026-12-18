# QueryClarify

**An ambiguity-aware Natural Language to SQL system that aims to make database querying safer, more reliable, and accessible through natural language.**

QueryClarify is a Python-based backend project designed to convert natural-language questions into SQL queries while identifying ambiguous business terminology before query generation.

Instead of blindly translating questions into SQL, the system aims to understand database structure, identify missing context, request clarification when needed, and execute validated read-only queries.

> **Development status:** Backend foundation implemented. LLM integration and the complete natural-language-to-SQL workflow are planned.

## Problem Statement

Traditional text-to-SQL systems can generate incorrect queries when users ask ambiguous questions.

For example:

- "Who are our best customers?"
- "Which products are popular?"
- "Show our most valuable customers."

These questions have multiple possible interpretations.

Does "best customer" mean highest total spending, most orders, or most frequent purchases?

QueryClarify is designed to address this problem by introducing ambiguity detection and clarification before SQL generation.

## Key Features

### Implemented

- **Ambiguity detection:** Identifies predefined ambiguous business terms.
- **Database introspection:** Dynamically retrieves tables, columns, data types, primary keys, and foreign-key relationships.
- **Schema-aware prompt construction:** Builds prompts using the actual database schema.
- **SQL validation:** Uses SQLGlot to parse and inspect generated SQL.
- **Read-only query enforcement:** Allows approved SELECT queries and rejects modification statements.
- **Query safety:** Enforces table and column validation, function restrictions, and result limits.
- **Restricted database access:** Executes queries using a dedicated read-only PostgreSQL account.
- **Query execution timeout:** Configures a 5-second statement timeout.
- **REST API:** Provides endpoints through FastAPI.
- **Automated testing:** Includes tests for ambiguity detection, schema inspection, SQL validation, query execution, and API behavior.

### Planned

- LLM provider integration.
- Context-aware ambiguity detection.
- Interactive clarification conversations.
- Natural-language-to-SQL generation.
- Result explanation in natural language.
- Streamlit frontend.
- Benchmarking and evaluation of SQL accuracy and ambiguity detection.

## Architecture

```text
              User Question
                    |
                    v
             FastAPI Backend
                    |
                    v
            Ambiguity Detection
                    |
          +---------+---------+
          |                   |
       Ambiguous            Clear
          |                   |
          v                   v
    Clarification       Schema Context
                            |
                            v
                     LLM Integration
                       (Planned)
                            |
                            v
                       SQL Output
                            |
                            v
                     SQL Validation
                            |
                            v
                  Read-Only Execution
                            |
                            v
                    Query Results
```

The current implementation provides the backend foundation, including ambiguity detection, schema context preparation, SQL validation, and safe query execution. The complete LLM-driven workflow is still under development.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend API | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| SQL Parsing | SQLGlot |
| Data Validation | Pydantic |
| Configuration | python-dotenv, pydantic-settings |
| API Server | Uvicorn |
| Testing | Pytest, HTTPX |
| Frontend | Streamlit (planned) |

## Project Structure

```text
QueryClarify/
│
├── app/
│   ├── core/
│   ├── database/
│   │   ├── base.py
│   │   ├── connection.py
│   │   ├── init_db.py
│   │   └── seed.py
│   │
│   ├── models/
│   │   ├── customer.py
│   │   ├── order