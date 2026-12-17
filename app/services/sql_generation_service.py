
from app.schemas import SQLGenerationResponse
from app.services.sql_prompt_service import build_sql_generation_prompt


def prepare_sql_generation(question: str) -> str:
    """
    Prepare the prompt for the AI SQL generation model.
    """

    return build_sql_generation_prompt(question)


def parse_sql_generation_response(
    model_response: dict
) -> SQLGenerationResponse:
    """
    Validate and parse the AI model's response.
    """

    return SQLGenerationResponse.model_validate(model_response)


if __name__ == "__main__":

    question = "Show the top 5 customers by total spending"

    prompt = prepare_sql_generation(question)

    print("SQL generation prompt prepared successfully!")
    print("Prompt length:", len(prompt), "characters")

    example_response = {
        "sql": (
            "SELECT c.name, SUM(o.total_amount) AS total_spending "
            "FROM customers c "
            "JOIN orders o ON c.id = o.customer_id "
            "WHERE o.status = 'completed' "
            "GROUP BY c.id, c.name "
            "ORDER BY total_spending DESC "
            "LIMIT 5"
        ),
        "explanation": (
            "Calculates completed-order spending for each customer "
            "and returns the five highest-spending customers."
        ),
        "clarification_required": False,
        "clarification_question": None
    }

    validated_response = parse_sql_generation_response(
        example_response
    )

    print("\nModel response validated successfully!")
    print("SQL:", validated_response.sql)
    print("Explanation:", validated_response.explanation)
