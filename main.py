"""
SERYEN AI — Main Application

Starts SERYEN and provides an interactive terminal chat.
"""

from core.identity import AI_NAME, MOTTO
from core.response_engine import (
    get_system_prompt,
    prepare_user_message,
)

from models.model_loader import (
    load_model,
    generate_response,
)

from models.model_config import GENERATION_SETTINGS


def start_seryEN():
    """Start the SERYEN AI application."""

    print("=" * 50)
    print(f"Welcome to {AI_NAME}")
    print(MOTTO)
    print("=" * 50)

    print("\nInitializing SERYEN...")

    tokenizer, model = load_model()

    system_prompt = get_system_prompt()

    print("\nSERYEN is ready!")
    print("Type 'exit' to end the conversation.\n")

    conversation = [
        {
            "role": "system",
            "content": system_prompt,
        }
    ]

    while True:
        try:
            user_input = input("You: ")

            if user_input.lower().strip() in ["exit", "quit"]:
                print(f"\n{AI_NAME}: Goodbye!")
                break

            user_message = prepare_user_message(user_input)

            conversation.append({
                "role": "user",
                "content": user_message,
            })

            prompt = tokenizer.apply_chat_template(
                conversation,
                tokenize=False,
                add_generation_prompt=True,
            )

            response = generate_response(
                tokenizer,
                model,
                prompt,
                GENERATION_SETTINGS,
            )

            print(f"\n{AI_NAME}: {response}\n")

            conversation.append({
                "role": "assistant",
                "content": response,
            })

        except (ValueError, TypeError) as error:
            print(f"Input error: {error}")

        except KeyboardInterrupt:
            print(f"\n\n{AI_NAME}: Session ended.")
            break


if __name__ == "__main__":
    start_seryEN()