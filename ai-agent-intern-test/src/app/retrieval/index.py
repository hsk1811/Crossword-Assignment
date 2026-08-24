from __future__ import annotations
from typing import Any, Dict, List

import faiss
import numpy as np


class FAISSIndex:
    def __init__(self, dimension: int = 25):
        self.index = faiss.IndexFlatL2(dimension)
        self.metadata: List[Dict[str, Any]] = []

    def add(self, vectors: List[List[float]], metadata: List[Dict[str, Any]]):
        if not vectors:
            return
        arr = np.asarray(vectors, dtype='float32')
        self.index.add(arr)
        self.metadata.extend(metadata)

    def search(self, vector: List[float], top_k: int = 5):
        if self.index.ntotal == 0:
            return []
        query = np.asarray([vector], dtype='float32')
        distances, indices = self.index.search(query, min(top_k, self.index.ntotal))
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if 0 <= idx < len(self.metadata):
                results.append({'index': int(idx), 'distance': float(dist), 'metadata': self.metadata[int(idx)]})
        return results
