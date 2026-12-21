
"""
SERYEN AI — Manual Model Test

Loads SERYEN and runs a simple conversation.
"""

from core.response_engine import get_system_prompt

from models.model_loader import (
    load_model,
    generate_response,
)

from models.model_config import GENERATION_SETTINGS


def main():
    print("=" * 50)
    print("SERYEN AI — MODEL TEST")
    print("=" * 50)

    print("\nLoading SERYEN...")

    tokenizer, model = load_model()

    messages = [
        {
            "role": "system",
            "content": get_system_prompt(),
        },
        {
            "role": "user",
            "content": "Hello! Introduce yourself briefly.",
        },
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )

    print("\nGenerating response...\n")

    response = generate_response(
        tokenizer,
        model,
        prompt,
        GENERATION_SETTINGS,
    )

    print("SERYEN:", response)

    print("\nModel test completed.")


if __name__ == "__main__":
    main()
