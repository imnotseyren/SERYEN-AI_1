
"""
SERYEN AI — Model Integration Test

Checks whether the tokenizer and model can load
and generate a basic response.
"""

from models.model_loader import (
    load_model,
    generate_response,
)

from models.model_config import GENERATION_SETTINGS


def test_model_generation():
    tokenizer, model = load_model()

    messages = [
        {
            "role": "user",
            "content": "Say hello in one short sentence.",
        }
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )

    response = generate_response(
        tokenizer,
        model,
        prompt,
        GENERATION_SETTINGS,
    )

    assert isinstance(response, str)
    assert len(response.strip()) > 0
