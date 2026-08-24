from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple


@dataclass
class Chunk:
    chunk_id: str
    text: str
    filename: str
    heading: str
    metadata: Dict[str, Any] = field(default_factory=dict)


def split_heading_sections(document) -> List[Tuple[str, str]]:
    sections = []
    lines = document.body.splitlines()
    current_heading = document.title
    current_lines = []
    for line in lines:
        if re.match(r'^#{1,6}\s+', line):
            if current_lines:
                sections.append((current_heading, '\n'.join(current_lines).strip()))
            current_heading = re.sub(r'^#{1,6}\s+', '', line).strip() or document.title
            current_lines = []
        else:
            current_lines.append(line)
    if current_lines:
        sections.append((current_heading, '\n'.join(current_lines).strip()))
    return sections


def chunk_document(document, max_chars: int = 700) -> List[Chunk]:
    chunks = []
    for heading, section_text in split_heading_sections(document):
        if not section_text.strip():
            continue
        pieces = re.split(r'(?<=[.!?])\s+', section_text)
        buffer = []
        current = ''
        for piece in pieces:
            candidate = f'{current} {piece}'.strip()
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    buffer.append(current)
                current = piece
        if current:
            buffer.append(current)
        for idx, snippet in enumerate(buffer):
            chunks.append(Chunk(
                chunk_id=f'{document.filename}::{heading}::{idx}',
                text=snippet,
                filename=document.filename,
                heading=heading,
                metadata={**document.metadata, 'title': document.title}
            ))
    return chunks
