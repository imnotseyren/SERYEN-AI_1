"""Model generation defaults."""
from config.settings import settings

MODEL_NAME = settings.model_name
GENERATION_CONFIG = {
    "max_new_tokens": settings.max_new_tokens,
    "temperature": settings.temperature,
    "top_p": settings.top_p,
    "do_sample": settings.temperature > 0,
    "repetition_penalty": 1.08,
}
