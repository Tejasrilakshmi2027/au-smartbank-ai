import re

PERSONAL_ACCOUNT_PATTERNS = [
    r"\bmy\b.*\b(account balance|bank balance|transactions|account details)\b",
    r"\b(check|show|get|tell me)\b.*\b(my balance|my transactions)\b",
    r"\b(account balance|bank balance)\b.*\b(my|mine)\b",
]

SENSITIVE_PATTERNS = [
    r"\b(otp|one time password|pin|password|cvv)\b",
]


def classify_question(question: str) -> str:
    normalized = question.lower().strip()

    if any(re.search(p, normalized) for p in SENSITIVE_PATTERNS):
        return "sensitive_request"

    if any(re.search(p, normalized) for p in PERSONAL_ACCOUNT_PATTERNS):
        return "personal_account_request"

    return "general_banking"