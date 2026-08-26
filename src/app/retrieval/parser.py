from __future__ import annotations
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Tuple
import yaml


@dataclass
class Document:
    filename: str
    path: Path
    title: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    headings: List[str] = field(default_factory=list)
    body: str = ''


def parse_front_matter(text: str) -> Tuple[Dict[str, Any], str]:
    normalized = text.replace('\ufeff', '').replace('\r\n', '\n').replace('\r', '\n')
    if normalized.startswith('---\n'):
        end = normalized.find('\n---\n', 4)
        if end != -1:
            front = normalized[4:end]
            body = normalized[end + 5:]
            try:
                return yaml.safe_load(front) or {}, body
            except Exception:
                return {}, normalized
    return {}, normalized


def parse_markdown_document(path: Path) -> Document:
    raw = path.read_text(encoding='utf-8')
    meta, body = parse_front_matter(raw)
    title = meta.get('title') or path.stem.replace('-', ' ').title()
    headings = []
    for line in body.splitlines():
        if re.match(r'^#{1,6}\s+', line):
            headings.append(re.sub(r'^#{1,6}\s+', '', line).strip())
    return Document(
        filename=path.name,
        path=path,
        title=title,
        metadata={**meta, 'source_path': str(path)},
        headings=headings,
        body=body.strip(),
    )


def parse_document_set(folder: Path) -> List[Document]:
    return [parse_markdown_document(path) for path in sorted(folder.glob('**/*.md'))]
