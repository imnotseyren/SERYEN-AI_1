"""Runtime settings for SERYEN AI."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = "SERYEN AI"
    version: str = "1.0.0"
    model_name: str = os.getenv("SERYEN_MODEL_NAME", "Qwen/Qwen3-0.6B")
    max_new_tokens: int = int(os.getenv("SERYEN_MAX_NEW_TOKENS", "160"))
    max_input_chars: int = int(os.getenv("SERYEN_MAX_INPUT_CHARS", "4000"))
    max_history_messages: int = int(os.getenv("SERYEN_MAX_HISTORY_MESSAGES", "12"))
    temperature: float = float(os.getenv("SERYEN_TEMPERATURE", "0.7"))
    top_p: float = float(os.getenv("SERYEN_TOP_P", "0.8"))
    host: str = os.getenv("SERYEN_HOST", "127.0.0.1")
    port: int = int(os.getenv("SERYEN_PORT", "8000"))


settings = Settings()
