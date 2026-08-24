from pathlib import Path

from src.app.agent.agent import AsterRowAgent
from src.app.config import KNOWLEDGE_BASE_DIR
from src.app.retrieval.parser import parse_document_set
from src.app.retrieval.chunker import chunk_document


def test_metadata_parsing():
    docs = parse_document_set(Path(__file__).resolve().parents[1] / 'knowledge-base')
    assert any(doc.metadata.get('title') == 'Shipping Policy' for doc in docs)
    assert any(doc.metadata.get('authority') == 'authoritative' for doc in docs)


def test_chunking_keeps_heading():
    docs = parse_document_set(Path(__file__).resolve().parents[1] / 'knowledge-base')
    chunks = []
    for doc in docs:
        chunks.extend(chunk_document(doc))
    assert chunks
    assert any('Canada' in chunk.text or 'International Shipping' in chunk.heading for chunk in chunks)


def test_retrieval_prefers_current_shipping_policy():
    agent = AsterRowAgent(KNOWLEDGE_BASE_DIR)
    reply = agent.answer('eval-shipping', 'Do you ship internationally?')
    assert 'international' in reply['answer'].lower()
    assert 'shipping-policy.md' in {source['filename'] for source in reply['sources']}
