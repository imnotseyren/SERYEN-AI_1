"""Run a real, end-to-end SERYEN/Qwen inference check.

Usage: python scripts/smoke_test_model.py

The first run may download the configured Hugging Face model. This test uses
the actual configured model and is intentionally separate from lightweight CI.
"""
from pathlib import Path
import sys
from time import perf_counter

# Running this file directly puts scripts/ on sys.path, not the repository
# root. Add the root so the core/, models/, and config/ packages are importable.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.identity import SYSTEM_PROMPT
from models.model_config import GENERATION_CONFIG, MODEL_NAME
from models.model_loader import generate_reply, load_model


def main():
    print(f"Model: {MODEL_NAME}")
    print("Loading tokenizer and model (first run may download model weights)...")
    started = perf_counter()
    tokenizer, model, device = load_model()
    load_seconds = perf_counter() - started
    print(f"Loaded successfully on: {device}")
    print(f"Load time: {load_seconds:.2f} seconds")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Introduce yourself in two short sentences. State your name "
                "and explain what you are designed to help people do."
            ),
        },
    ]
    print("\nGenerating a real response...")
    started = perf_counter()
    reply = generate_reply(messages, GENERATION_CONFIG)
    generation_seconds = perf_counter() - started

    if not reply:
        raise RuntimeError("The model loaded but returned an empty response.")

    try:
        output_tokens = len(tokenizer.encode(reply))
    except Exception:
        output_tokens = None

    print("\n--- SERYEN response ---")
    print(reply)
    print("-----------------------")
    print(f"Generation time: {generation_seconds:.2f} seconds")
    if output_tokens is not None:
        rate = output_tokens / generation_seconds if generation_seconds else 0
        print(f"Approx. output tokens: {output_tokens}")
        print(f"Approx. generation speed: {rate:.2f} tokens/second")
    print("\nREAL MODEL SMOKE TEST: PASSED")


if __name__ == "__main__":
    main()
