import json
from pathlib import Path

from src.app.agent.agent import AsterRowAgent
from src.app.config import KNOWLEDGE_BASE_DIR


def test_visible_cases_loaded():
    cases = json.loads((Path(__file__).resolve().parents[1] / 'evaluation' / 'visible-cases.json').read_text(encoding='utf-8'))
    assert len(cases) >= 9


def test_app_handles_visible_case():
    agent = AsterRowAgent(KNOWLEDGE_BASE_DIR)
    reply = agent.answer('eval-demo', 'Do you ship internationally?')
    assert reply['answer']
    assert reply['sources']
