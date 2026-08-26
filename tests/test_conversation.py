from src.app.agent.agent import AsterRowAgent
from src.app.config import KNOWLEDGE_BASE_DIR


def test_follow_up_uses_last_order():
    agent = AsterRowAgent(KNOWLEDGE_BASE_DIR)
    first = agent.answer('sess-1', 'Where is ORD-1007?')
    second = agent.answer('sess-1', 'When will it arrive?')
    assert first['answer']
    assert 'shipped' in second['answer'].lower() or 'current order status' in second['answer'].lower()
