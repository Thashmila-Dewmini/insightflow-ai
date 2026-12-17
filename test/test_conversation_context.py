from src.conversation_context import resolve_follow_up_question


def test_empty_history_returns_original_question():
    question = "What is the total revenue?"

    result = resolve_follow_up_question(question, [])

    assert result == question


def test_none_history_returns_original_question():
    question = "Which product sells the most?"

    result = resolve_follow_up_question(question, None)

    assert result == question


def test_empty_question_raises_error():
    try:
        resolve_follow_up_question("", [])
        assert False, "Expected ValueError"
    except ValueError:
        pass



from unittest.mock import patch

import pytest

from src.conversation_context import resolve_follow_up_question


def test_empty_question_raises_error():
    with pytest.raises(ValueError):
        resolve_follow_up_question("")


def test_question_without_history():
    result = resolve_follow_up_question(
        "What is the total revenue?"
    )

    assert result == "What is the total revenue?"


def test_question_with_empty_history():
    result = resolve_follow_up_question(
        "What is the total revenue?",
        [],
    )

    assert result == "What is the total revenue?"


def test_invalid_history_messages_are_ignored():
    history = [
        "invalid message",
        {"role": "system", "content": "Ignore this"},
        {"role": "user", "content": "Which product earned the most?"},
    ]

    with patch(
        "src.conversation_context.ollama.chat"
    ) as mock_chat:
        mock_chat.return_value = {
            "message": {
                "content": "Which product earned the most revenue?"
            }
        }

        result = resolve_follow_up_question(
            "How much did it earn?",
            history,
        )

    assert result == "Which product earned the most revenue?"


def test_empty_model_response_returns_original_question():
    with patch(
        "src.conversation_context.ollama.chat"
    ) as mock_chat:
        mock_chat.return_value = {
            "message": {"content": ""}
        }

        result = resolve_follow_up_question(
            "How much did it earn?",
            [{"role": "user", "content": "Which product earned the most?"}],
        )

    assert result == "How much did it earn?"


def test_multiline_model_response_returns_original_question():
    with patch(
        "src.conversation_context.ollama.chat"
    ) as mock_chat:
        mock_chat.return_value = {
            "message": {
                "content": "The product is Laptop.\nIt earned LKR 3,500,000."
            }
        }

        result = resolve_follow_up_question(
            "How much did it earn?",
            [{"role": "user", "content": "Which product earned the most?"}],
        )

    assert result == "How much did it earn?"


def test_ollama_failure_returns_original_question():
    with patch(
        "src.conversation_context.ollama.chat",
        side_effect=Exception("Ollama unavailable"),
    ):
        result = resolve_follow_up_question(
            "How much did it earn?",
            [{"role": "user", "content": "Which product earned the most?"}],
        )

    assert result == "How much did it earn?"


def test_model_response_too_long_returns_original_question():
    with patch(
        "src.conversation_context.ollama.chat"
    ) as mock_chat:
        mock_chat.return_value = {
            "message": {"content": "A" * 501}
        }

        result = resolve_follow_up_question(
            "How much did it earn?",
            [{"role": "user", "content": "Which product earned the most?"}],
        )

    assert result == "How much did it earn?"



from src.conversation_context import (
    is_likely_follow_up,
    resolve_follow_up_question,
)


def test_standalone_question_is_not_a_follow_up():
    assert not is_likely_follow_up(
        "Which product sold the most units?"
    )


def test_standalone_question_is_not_rewritten(monkeypatch):
    def unexpected_ollama_call(**kwargs):
        raise AssertionError(
            "Ollama should not be called for a standalone question."
        )

    monkeypatch.setattr(
        "src.conversation_context.ollama.chat",
        unexpected_ollama_call,
    )

    history = [
        {"role": "user", "content": "Which product generates the most revenue?"},
        {"role": "assistant", "content": "Laptop generated the highest revenue."},
    ]

    result = resolve_follow_up_question(
        "Which product sold the most units?",
        history,
    )

    assert result == "Which product sold the most units?"


def test_follow_up_question_is_detected():
    assert is_likely_follow_up(
        "How much more did it generate?"
    )
