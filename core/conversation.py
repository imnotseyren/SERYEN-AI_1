"""Small in-memory conversation store."""
from collections import defaultdict
from threading import RLock
from typing import Dict, List

from config.settings import settings
from core.identity import SYSTEM_PROMPT

Message = Dict[str, str]


class ConversationStore:
    def __init__(self) -> None:
        self._items: Dict[str, List[Message]] = defaultdict(list)
        self._lock = RLock()

    def get_messages(self, conversation_id: str) -> List[Message]:
        with self._lock:
            return [{"role": "system", "content": SYSTEM_PROMPT},
                    *[dict(m) for m in self._items[conversation_id]]]

    def add_exchange(self, conversation_id: str, user_text: str,
                     assistant_text: str) -> None:
        with self._lock:
            history = self._items[conversation_id]
            history.extend([
                {"role": "user", "content": user_text},
                {"role": "assistant", "content": assistant_text},
            ])
            self._items[conversation_id] = history[-settings.max_history_messages:]

    def clear(self, conversation_id: str) -> None:
        with self._lock:
            self._items.pop(conversation_id, None)


conversation_store = ConversationStore()
