
import json

from app.services.sql_prompt_service import build_sql_generation_prompt


def test_prompt_contains_database_schema():
    prompt = build_sql_generation_prompt("Show all customers")

    assert "TABLE: customers" in prompt
    assert "TABLE: orders" in prompt
    assert "TABLE: products" in prompt
    assert "FOREIGN KEYS:" in prompt


def test_prompt_contains_user_question():
    question = "Show the top 5 customers by total spending"

    prompt = build_sql_generation_prompt(question)

    assert json.dumps(question) in prompt


def test_prompt_contains_sql_safety_rules():
    prompt = build_sql_generation_prompt("Show all customers")

    assert "Only generate SELECT statements" in prompt
    assert "Never generate multiple SQL statements" in prompt
    assert "LIMIT" in prompt


def test_prompt_contains_json_output_format():
    prompt = build_sql_generation_prompt("Show all customers")

    assert '"sql"' in prompt
    assert '"explanation"' in prompt
    assert '"clarification_required"' in prompt
    assert '"clarification_question"' in prompt


def test_prompt_handles_special_characters_in_question():
    question = 'Show customers named "Aarav"'

    prompt = build_sql_generation_prompt(question)

    assert json.dumps(question) in prompt
