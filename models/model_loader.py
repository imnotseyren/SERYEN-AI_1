
"""
SERYEN AI — Model Loader

Loads the language model and tokenizer,
using the configured model cache directory.
"""

import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
)

from models.model_config import (
    MODEL_NAME,
    MODEL_SETTINGS,
)

from config.settings import MODEL_CACHE_DIRECTORY


def get_device():
    """Detect available computing hardware."""

    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")


def load_model():
    """Load the tokenizer and language model."""

    device = get_device()

    print("SERYEN AI: Loading model...")
    print(f"Selected device: {device}")
    print(f"Model cache: {MODEL_CACHE_DIRECTORY}")

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        cache_dir=MODEL_CACHE_DIRECTORY,
    )

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        cache_dir=MODEL_CACHE_DIRECTORY,
        **MODEL_SETTINGS
    )

    model = model.to(device)
    model.eval()

    print("SERYEN AI: Model loaded successfully.")

    return tokenizer, model


def generate_response(
    tokenizer,
    model,
    prompt,
    generation_settings
):
    """Generate a response from the language model."""

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    inputs = {
        key: value.to(model.device)
        for key, value in inputs.items()
    }

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            **generation_settings,
            pad_token_id=tokenizer.eos_token_id,
        )

    input_length = inputs["input_ids"].shape[1]

    new_tokens = outputs[0][input_length:]

    response = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    )

    return response.strip()
