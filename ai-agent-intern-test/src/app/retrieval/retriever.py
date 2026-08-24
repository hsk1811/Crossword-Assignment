from __future__ import annotations
from typing import Any, Dict, List

from src.app.retrieval.ranking import rank_document


class Retriever:
    def __init__(self, embedding_model, index):
        self.embedding_model = embedding_model
        self.index = index

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        query_lower = (query or '').lower()
        shipping_intent = any(term in query_lower for term in ['ship', 'shipping', 'international', 'overseas', 'abroad', 'destination', 'delivered', 'delivery', 'package'])
        effective_top_k = max(top_k, 10) if shipping_intent else top_k
        vector = self.embedding_model.embed(query)
        raw = self.index.search(vector, top_k=effective_top_k)
        results = []
        for item in raw:
            meta = item['metadata']
            score = 1.0 / (1.0 + item['distance'])
            ranked_score = rank_document({'metadata': meta.get('metadata', {}), 'score': score, 'text': meta.get('text', '')}, query)
            results.append({
                'filename': meta.get('filename'),
                'heading': meta.get('heading'),
                'text': meta.get('text'),
                'metadata': meta.get('metadata', {}),
                'score': ranked_score,
            })

        if shipping_intent:
            for result in results:
                filename = (result.get('filename') or '').lower()
                heading = (result.get('heading') or '').lower()
                text = (result.get('text') or '').lower()
                if filename == 'shipping-policy.md' or 'international shipping' in heading or 'international' in text or 'canada' in text:
                    result['score'] += 2.5
                if filename == 'returns-policy.md' and any(term in query_lower for term in ['ship', 'shipping', 'international', 'overseas', 'abroad', 'destination']):
                    result['score'] -= 1.5

        results.sort(key=lambda x: x['score'], reverse=True)
        return results
