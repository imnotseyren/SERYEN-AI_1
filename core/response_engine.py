"""Application-facing response engine."""
import sys


def is_model_loaded() -> bool:
    """Report model state without importing heavyweight ML dependencies."""
    loader = sys.modules.get("models.model_loader")
    return loader is not None and getattr(loader, "_model", None) is not None


def respond(messages: list[dict[str, str]]) -> str:
    # Delay PyTorch and Transformers imports until a real response is requested.
    from models.model_config import GENERATION_CONFIG
    from models.model_loader import generate_reply

    answer = generate_reply(messages, GENERATION_CONFIG)
    if not answer:
        return "I couldn't form a useful response. Please try rephrasing your question."
    return answer
