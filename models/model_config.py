
"""
SERYEN AI — Model Configuration
"""

MODEL_NAME = "Qwen/Qwen3-0.6B"

MODEL_SETTINGS = {
    "torch_dtype": "auto",
    "trust_remote_code": False,
}

GENERATION_SETTINGS = {
    "max_new_tokens": 256,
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
