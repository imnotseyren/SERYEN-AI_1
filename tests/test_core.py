from core.identity import SERYEN_NAME, SERYEN_MOTTO, SYSTEM_PROMPT
from core.conversation import ConversationStore


def test_identity_is_seryEN():
    assert SERYEN_NAME == "SERYEN"
    assert SERYEN_MOTTO == "Beyond Answers. Towards Understanding."
    assert "Never invent facts" in SYSTEM_PROMPT
    assert "Qwen3-0.6B is the underlying language model" in SYSTEM_PROMPT


def test_conversation_store_keeps_system_prompt_separate():
    store = ConversationStore()
    store.add_exchange("test-session", "Hello", "Hi")
    messages = store.get_messages("test-session")
    assert messages[0]["role"] == "system"
    assert messages[-2:] == [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
    ]


def test_conversation_can_be_cleared():
    store = ConversationStore()
    store.add_exchange("test-session", "Hello", "Hi")
    store.clear("test-session")
    assert len(store.get_messages("test-session")) == 1
