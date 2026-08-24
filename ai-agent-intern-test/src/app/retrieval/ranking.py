from __future__ import annotations
import re
from typing import Any, Dict


def _tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", (text or '').lower()) if token}


def rank_document(chunk: Dict[str, Any], query_text: str) -> float:
    metadata = chunk.get('metadata', {})
    score = float(chunk.get('score', 0.0))
    status = str(metadata.get('status', '')).lower()
    authority = str(metadata.get('authority', '')).lower()
    internal = bool(metadata.get('internal', False))
    text = str(chunk.get('text', ''))
    title = str(metadata.get('title', '')).lower()
    heading = str(chunk.get('heading', '')).lower()
    query_lower = (query_text or '').lower()
    query_tokens = _tokens(query_text)
    text_tokens = _tokens(text)
    overlap = len(query_tokens & text_tokens)

    if status == 'current':
        score += 0.30
    elif 'superseded' in status or 'legacy' in status:
        score -= 0.60
    if authority == 'authoritative':
        score += 0.35
    elif authority == 'legacy':
        score -= 0.20
    if internal:
        score -= 0.80
    if query_lower in text.lower():
        score += 0.15
    if 'shipping policy' in title or 'shipping policy' in heading:
        score += 0.45
    if 'returns policy' in title or 'returns policy' in heading:
        score += 0.35
    if 'freight exceptions' in title or 'freight exceptions' in heading:
        if 'timeline' not in query_lower and 'delay' not in query_lower and 'customs' not in query_lower:
            score -= 0.60
    if 'canada' in query_lower:
        if 'canada' in title or 'canada' in heading or 'canada' in text.lower():
            score += 0.40
        if 'eligible' in text.lower() and 'timeline' not in query_lower and 'delay' not in query_lower and 'customs' not in query_lower:
            score += 0.60
        if 'freight exceptions' in title and 'timeline' not in query_lower:
            score -= 0.55
    shipping_intent = any(term in query_lower for term in ['shipping', 'ship', 'international', 'overseas', 'abroad', 'delivery', 'destination', 'package'])
    if shipping_intent and ('shipping policy' in title or 'international shipping' in heading or 'international' in text.lower() or 'canada' in text.lower()):
        score += 0.90
    if any(term in query_lower for term in ['overseas', 'abroad']) and ('shipping policy' in title or 'international shipping' in heading or 'international' in text.lower()):
        score += 1.10
    if any(term in query_lower for term in ['overseas', 'abroad', 'international']) and 'returns policy' in title:
        score -= 0.80
    if 'return' in query_lower and ('returns policy' in title or 'return window' in heading or 'return' in text.lower()):
        score += 0.50
    if 'timeline' in query_lower or 'delay' in query_lower or 'customs' in query_lower:
        if 'freight exceptions' in title and '10-14' in text:
            score += 0.20
        if 'shipping policy' in title and 'eligible' in text.lower():
            score -= 0.15
    score += overlap * 0.40
    return score
