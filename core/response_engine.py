"""Application-facing response engine."""
from models.model_config import GENERATION_CONFIG
from models.model_loader import generate_reply


def respond(messages: list[dict[str, str]]) -> str:
    answer = generate_reply(messages, GENERATION_CONFIG)
    if not answer:
        return "I couldn't form a useful response. Please try rephrasing your question."
    return answer
