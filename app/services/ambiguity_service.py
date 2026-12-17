
import re


AMBIGUOUS_TERMS = {
    "best": {
        "reason": "The word 'best' can refer to multiple business metrics.",
        "interpretations": [
            "Highest total spending",
            "Highest number of orders",
            "Highest average order value"
        ]
    },
    "top": {
        "reason": "The word 'top' does not specify a ranking metric.",
        "interpretations": [
            "Highest total spending",
            "Highest number of orders",
            "Highest average order value"
        ]
    },
    "popular": {
        "reason": "Popularity can be measured in different ways.",
        "interpretations": [
            "Most frequently ordered",
            "Highest revenue",
            "Most customers purchasing the product"
        ]
    },
    "valuable": {
        "reason": "Value can refer to different customer metrics.",
        "interpretations": [
            "Highest total spending",
            "Highest average order value",
            "Most completed orders"
        ]
    }
}


METRIC_TERMS = [
    "revenue",
    "sales",
    "spending",
    "total spend",
    "total spending",
    "order count",
    "number of orders",
    "orders placed",
    "average order value",
    "average spending",
    "units sold",
    "quantity sold",
    "purchase frequency",
    "number of purchases"
]


def has_explicit_metric(question: str) -> bool:
    normalized_question = question.lower()

    return any(
        re.search(
            rf"\b{re.escape(metric)}\b",
            normalized_question
        )
        for metric in METRIC_TERMS
    )


def detect_ambiguity(question: str) -> dict:
    normalized_question = question.lower()

    for term, details in AMBIGUOUS_TERMS.items():

        pattern = rf"\b{re.escape(term)}\b"

        if re.search(pattern, normalized_question):

            if has_explicit_metric(normalized_question):
                return {
                    "is_ambiguous": False,
                    "ambiguous_term": term,
                    "ambiguity_reason": None,
                    "possible_interpretations": []
                }

            return {
                "is_ambiguous": True,
                "ambiguous_term": term,
                "ambiguity_reason": details["reason"],
                "possible_interpretations": details["interpretations"]
            }

    return {
        "is_ambiguous": False,
        "ambiguous_term": None,
        "ambiguity_reason": None,
        "possible_interpretations": []
    }
