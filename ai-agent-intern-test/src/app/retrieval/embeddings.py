from __future__ import annotations
import re
from typing import List


_CANONICAL_WORDS = [
    'ship', 'shipping', 'international', 'internationally', 'canada', 'eligible',
    'order', 'status', 'delivery', 'deliver', 'arrive', 'arrives', 'timeline',
    'return', 'returns', 'cancelled', 'returned', 'support', 'policy', 'customs',
    'business', 'days', 'select', 'destination', 'destinations'
]


class EmbeddingModel:
    def __init__(self, model_name: str = 'local-lexical'):
        self.model_name = model_name

    @staticmethod
    def _normalize_tokens(text: str) -> List[str]:
        raw = re.findall(r"[a-z0-9]+", (text or '').lower())
        tokens = []
        for token in raw:
            if token in {'ships', 'shipping', 'shipped'}:
                tokens.append('ship')
            elif token.startswith('international'):
                tokens.append('international')
            elif token.startswith('return'):
                tokens.append('return')
            elif token.startswith('deliver'):
                tokens.append('delivery')
            elif token.startswith('arriv'):
                tokens.append('arrive')
            elif token.startswith('cancel'):
                tokens.append('cancelled')
            else:
                tokens.append(token)
        return tokens

    def embed(self, text: str) -> List[float]:
        tokens = set(self._normalize_tokens(text))
        vector = []
        for word in _CANONICAL_WORDS:
            vector.append(1.0 if word in tokens else 0.0)
        return vector

    def embed_many(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(text) for text in texts]
