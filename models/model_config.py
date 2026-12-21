"""
SERYEN AI — Model Configuration

Defines the underlying language model.
"""

MODEL_NAME = "Qwen/Qwen3-0.6B"

MODEL_SETTINGS = {
    "device": "auto",
    "torch_dtype": "auto",
    "trust_remote_code": False,
}

GENERATION_SETTINGS = {
    "max_new_tokens": 512,
    "temperature": 0.7,
    "top_p": 0.9,
    "do_sample": True,
}

MODEL_INFO = {
    "display_name": "SERYEN AI",
    "architecture": "Qwen3",
    "parameters": "0.6B",
    "role": "Underlying language model",
}