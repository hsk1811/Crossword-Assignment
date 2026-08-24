from pathlib import Path

from src.app.retrieval.parser import parse_document_set


def test_document_precedence():
    docs = parse_document_set(Path(__file__).resolve().parents[1] / 'knowledge-base')
    titles = {doc.title: doc.metadata.get('status') for doc in docs}
    assert titles.get('Shipping Policy') == 'current'
    assert titles.get('Legacy Shipping Policy') == 'superseded'
