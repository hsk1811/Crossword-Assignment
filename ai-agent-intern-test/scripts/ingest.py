from pathlib import Path

from src.app.retrieval.parser import parse_document_set

if __name__ == '__main__':
    docs = parse_document_set(Path(__file__).resolve().parents[1] / 'knowledge-base')
    print(f'Parsed {len(docs)} documents')
