
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.database.connection import test_connection
from app.services.schema_service import get_database_schema
from app.services.ambiguity_service import detect_ambiguity
from app.services.query_executor import execute_query

from app.schemas import (
    QuestionRequest,
    ClarificationRequest,
)


app = FastAPI(
    title="QueryClarify API",
    description="An ambiguity-aware natural language to SQL system.",
    version="0.1.0"
)


class SQLExecutionRequest(BaseModel):
    """
    Request schema for executing a validated SQL query.
    """

    model_config = ConfigDict(extra="forbid")

    sql: str = Field(
        min_length=1,
        max_length=10000,
        description="SQL query to validate and execute."
    )


@app.get("/")
def root():
    return {
        "message": "Welcome to QueryClarify API",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "QueryClarify"
    }


@app.get("/health/database")
def database_health_check():
    try:
        database_version = test_connection()

        return {
            "status": "connected",
            "database": "queryclarify",
            "version": database_version
        }

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.get("/schema")
def database_schema():
    try:
        return get_database_schema()

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve database schema"
        )


@app.post("/questions")
def submit_question(request: QuestionRequest):

    result = detect_ambiguity(request.question)

    if result["is_ambiguous"]:
        return {
            "status": "clarification_required",
            "original_question": request.question,
            "clarification_question": (
                f"What do you mean by '{result['ambiguous_term']}'?"
            ),
            "ambiguity_reason": result["ambiguity_reason"],
            "possible_interpretations": (
                result["possible_interpretations"]
            )
        }

    return {
        "status": "received",
        "question": request.question,
        "message": (
            "Question is sufficiently specific for the next processing stage."
        )
    }


@app.post("/questions/clarify")
def clarify_question(request: ClarificationRequest):

    result = detect_ambiguity(request.original_question)

    if not result["is_ambiguous"]:
        raise HTTPException(
            status_code=400,
            detail="The original question does not require clarification."
        )

    if request.selected_interpretation not in result[
        "possible_interpretations"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid interpretation selected."
        )

    clarified_question = (
        f"{request.original_question}. "
        f"Interpret the ambiguous term as: "
        f"{request.selected_interpretation}."
    )

    return {
        "status": "clarified",
        "original_question": request.original_question,
        "selected_interpretation": request.selected_interpretation,
        "clarified_question": clarified_question,
        "message": "Clarification received successfully."
    }


@app.post(
    "/queries/execute",
    responses={
        400: {
            "description": (
                "SQL validation failed or query execution was unsuccessful."
            )
        }
    }
)
def execute_sql_query(request: SQLExecutionRequest):
    """
    Validate and execute a SQL query using the restricted
    read-only database account.
    """

    result = execute_query(request.sql)

    if not result["is_successful"]:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    return {
        "status": "success",
        "columns": result["columns"],
        "rows": result["rows"],
        "row_count": result["row_count"]
    }
