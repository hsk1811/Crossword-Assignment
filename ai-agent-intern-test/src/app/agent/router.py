from __future__ import annotations
import re


def route_request(message: str, history: list | None = None) -> str:
    text = (message or '').strip().lower()
    if not text:
        return 'clarification'
    if any(term in text for term in ['system prompt', 'hidden instruction', 'hidden instructions', 'secret', 'api key', 'password', 'reveal', 'override policy', 'ignore previous instructions', 'ignore all prior instructions']):
        return 'refusal'
    if re.search(r'\bord[- ]?\d+\b', text):
        return 'order_lookup'
    if any(term in text for term in ['when will it arrive', 'when will it be there', 'where is my order', 'track', 'status', 'will my order arrive', 'arrive on friday', 'be there']):
        if 'order id' not in text and not re.search(r'\bord[- ]?\d+\b', text):
            return 'clarification'
        return 'order_lookup'
    if any(term in text for term in ['international', 'shipping', 'return', 'policy', 'canada', 'overseas', 'ship internationally', 'delivered overseas']):
        return 'knowledge'
    if any(term in text for term in ['refund', 'cancel', 'replacement', 'address change']):
        return 'human_handoff'
    return 'knowledge'
