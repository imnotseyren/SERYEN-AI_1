"""
SERYEN AI — Models Package

Handles model configuration, loading,
and text generation.
"""

from models.model_config import (
    MODEL_NAME,
    MODEL_SETTINGS,
    GENERATION_SETTINGS,
    MODEL_INFO,
)

from models.model_loader import (
    load_model,
    generate_response,
)

__all__ = [
    "MODEL_NAME",
    "MODEL_SETTINGS",
    "GENERATION_SETTINGS",
    "MODEL_INFO",
    "load_model",
    "generate_response",
]