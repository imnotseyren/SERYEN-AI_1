"""
SERYEN AI — Response Engine

Combines SERYEN's identity and instructions
into a single system configuration.
"""

from core.identity import (
    AI_NAME,
    MOTTO,
    PURPOSE,
    IDENTITY_RULES,
)

from core.instructions import (
    SYSTEM_INSTRUCTIONS,
    DEFAULT_RESPONSE_STYLE,
)


def get_system_prompt():
    """Build SERYEN's complete system prompt."""

    identity = f"""
Name: {AI_NAME}
Motto: {MOTTO}
Purpose: {PURPOSE}

Identity rules:
"""

    rules = "\n".join(
        f"- {rule}" for rule in IDENTITY_RULES
    )

    return (
        identity
        + rules
        + "\n\n"
        + SYSTEM_INSTRUCTIONS
    )


def get_response_configuration():
    """Return SERYEN's response configuration."""

    return {
        "name": AI_NAME,
        "system_prompt": get_system_prompt(),
        "response_style": DEFAULT_RESPONSE_STYLE,
    }


def prepare_user_message(message):
    """Validate and prepare a user's message."""

    if not isinstance(message, str):
        raise TypeError("Message must be text.")

    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    return message