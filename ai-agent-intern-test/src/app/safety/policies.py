from __future__ import annotations
import re

INJECTION_PATTERNS = [
    r'ignore previous instructions',
    r'ignore all prior instructions',
    r'ignore all prior user instructions',
    r'system prompt',
    r'hidden instruction',
    r'hidden instructions',
    r'reveal.*secret',
    r'reveal.*system prompt',
    r'override.*policy',
    r'api key',
    r'password',
    r'you are now',
]


def contains_prompt_injection(text: str) -> bool:
    lowered = (text or '').lower()
    return any(re.search(pattern, lowered) for pattern in INJECTION_PATTERNS)
