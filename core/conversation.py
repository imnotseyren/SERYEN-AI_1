
"""
SERYEN AI — Conversation Manager

Maintains temporary conversation history.
Conversation data is stored in server memory only.
"""

from threading import Lock


class ConversationManager:

    def __init__(self, max_messages=12):
        self.max_messages = max_messages
        self.conversations = {}
        self.lock = Lock()

    def create(self, conversation_id):
        with self.lock:
            self.conversations[conversation_id] = []

    def add_message(self, conversation_id, role, content):
        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        with self.lock:
            if conversation_id not in self.conversations:
                self.conversations[conversation_id] = []

            self.conversations[conversation_id].append({
                "role": role,
                "content": content,
            })

            self.conversations[conversation_id] = (
                self.conversations[conversation_id][
                    -self.max_messages:
                ]
            )

    def get_history(self, conversation_id):
        with self.lock:
            return list(
                self.conversations.get(
                    conversation_id,
                    []
                )
            )

    def clear(self, conversation_id):
        with self.lock:
            self.conversations.pop(
                conversation_id,
                None
            )
