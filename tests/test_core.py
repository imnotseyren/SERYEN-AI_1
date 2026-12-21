
"""
SERYEN AI — Core Tests

Tests identity, system instructions,
and user message validation.
"""

from core.identity import (
    AI_NAME,
    MOTTO,
    PURPOSE,
)

from core.instructions import SYSTEM_INSTRUCTIONS

from core.response_engine import (
    get_system_prompt,
    prepare_user_message,
)


def test_identity():
    assert AI_NAME == "SERYEN"
    assert MOTTO == "Beyond Answers. Towards Understanding."
    assert PURPOSE


def test_system_instructions():
    assert "SERYEN AI" in SYSTEM_INSTRUCTIONS
    assert "Never invent facts" in SYSTEM_INSTRUCTIONS


def test_system_prompt():
    prompt = get_system_prompt()

    assert "SERYEN" in prompt
    assert MOTTO in prompt
    assert PURPOSE in prompt


def test_valid_message():
    message = prepare_user_message("Hello SERYEN")

    assert message == "Hello SERYEN"


def test_message_removes_extra_spaces():
    message = prepare_user_message("  Hello  ")

    assert message == "Hello"


def test_empty_message():
    try:
        prepare_user_message("   ")
    except ValueError:
        return

    assert False, "Empty messages should be rejected."


def test_non_text_message():
    try:
        prepare_user_message(123)
    except TypeError:
        return

    assert False, "Non-text messages should be rejected."
