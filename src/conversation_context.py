
import re
import ollama


MODEL = "qwen2.5:3b"
MAX_HISTORY_MESSAGES = 6
MAX_QUESTION_LENGTH = 500


FOLLOW_UP_PATTERNS = [
    r"\b(it|its|they|them|their)\b",
    r"\b(that|this|those|these)\b",
    r"\b(the previous|the above|the same)\b",
    r"\b(how much more|how many more|what about)\b",
    r"\b(compared to it|compare it|compare them)\b",
]


def is_likely_follow_up(question: str) -> bool:
    """Check whether a question likely depends on previous context."""

    question_lower = question.lower().strip()

    return any(
        re.search(pattern, question_lower)
        for pattern in FOLLOW_UP_PATTERNS
    )


def resolve_follow_up_question(
    question: str,
    conversation_history: list | None = None,
) -> str:
    """
    Convert a follow-up question into a standalone question
    using recent conversation history.

    Returns the original question if the context is unclear
    or the local language model cannot resolve it.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    original_question = question.strip()

    if len(original_question) > MAX_QUESTION_LENGTH:
        return original_question

    if not conversation_history:
        return original_question

    # Do not rewrite questions that appear standalone.
    if not is_likely_follow_up(original_question):
        return original_question

    recent_history = conversation_history[-MAX_HISTORY_MESSAGES:]

    formatted_history = []

    for message in recent_history:
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content", "")

        if (
            role in {"user", "assistant"}
            and isinstance(content, str)
            and content.strip()
        ):
            formatted_history.append(
                f"{role.capitalize()}: {content.strip()}"
            )

    if not formatted_history:
        return original_question

    system_prompt = """
    You are a conversation context resolver for a sales data
    analysis assistant.

    Rewrite the latest user question as a standalone question
    using the conversation history.

    Rules:
    - Resolve references only when their meaning is clear.
    - Preserve the user's exact analysis intent.
    - Preserve the requested metric, such as revenue or units sold.
    - Do not answer the question.
    - Do not invent products, regions, figures, or facts.
    - Do not add new analysis requirements.
    - If the reference is unclear, return the original question.
    - Return only one rewritten question.
    - Do not include explanations or quotation marks.
    """

    try:
        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": (
                        "Conversation history:\n"
                        + "\n".join(formatted_history)
                        + "\n\nLatest question:\n"
                        + original_question
                    ),
                },
            ],
            options={"temperature": 0},
        )

        resolved_question = (
            response.get("message", {})
            .get("content", "")
            .strip()
        )

        if (
            not resolved_question
            or len(resolved_question) > MAX_QUESTION_LENGTH
            or "\n" in resolved_question
        ):
            return original_question

        return resolved_question

    except Exception:
        return original_question
