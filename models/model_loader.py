"""
SERYEN AI — Model Loader

Loads the underlying language model and tokenizer.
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


def load_model():
    """Load the tokenizer and language model."""

    print("SERYEN AI: Loading model...")

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME
    )

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        **MODEL_SETTINGS
    )

    model.eval()

    print("SERYEN AI: Model loaded successfully.")

    return tokenizer, model


def generate_response(
    tokenizer,
    model,
    prompt,
    generation_settings
):
    """Generate a response from the model."""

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
            **generation_settings
        )

    new_tokens = outputs[0][inputs["input_ids"].shape[1]:]

    response = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    )

    return response.strip()