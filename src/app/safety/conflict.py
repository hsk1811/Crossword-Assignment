from __future__ import annotations
import re
from typing import Any, Dict, List


def _is_relevant_conflict_evidence(passage: Dict[str, Any], query_text: str = '') -> bool:
    metadata = passage.get('metadata', {}) or {}
    if str(metadata.get('status', '')).lower() != 'current':
        return False
    if str(metadata.get('authority', '')).lower() != 'authoritative':
        return False
    if str(metadata.get('internal', '')).lower() == 'true':
        return False

    query = (query_text or '').lower()
    text = ' '.join([passage.get('heading', ''), passage.get('text', '')]).lower()

    shipping_terms = {'ship', 'shipping', 'deliver', 'delivery', 'arrive', 'arrival', 'customs', 'days', 'timeline', 'international', 'destination', 'package'}
    if not any(term in text for term in shipping_terms):
        return False

    geography_tokens = re.findall(r"[a-z]+", query)
    target_tokens = [token for token in geography_tokens if token in {'canada', 'international', 'overseas', 'abroad', 'domestic', 'us', 'usa', 'uk', 'europe'}]
    if target_tokens:
        if not any(token in text for token in target_tokens):
            return False

    return True


def detect_active_conflict(passages: List[Dict[str, Any]], query_text: str = '') -> bool:
    query = (query_text or '').lower()
    timeline_terms = {'timeline', 'delay', 'delayed', 'arrive', 'arrives', 'delivery', 'customs', 'days', 'business days'}
    if not any(term in query for term in timeline_terms):
        return False

    relevant = [p for p in passages if _is_relevant_conflict_evidence(p, query_text)]
    if len(relevant) < 2:
        return False

    supportive_terms = {'support', 'supported', 'eligible', 'available', 'ship within', 'ships within', 'delivery times vary', 'varies by'}
    delay_terms = {'delayed', 'delay', 'customs', 'may take', 'take', 'arrive in', 'business days'}

    supportive = False
    delayed = False
    for passage in relevant:
        text = ' '.join([passage.get('heading', ''), passage.get('text', '')]).lower()
        if any(term in text for term in supportive_terms):
            supportive = True
        if any(term in text for term in delay_terms):
            delayed = True

    return supportive and delayed
