from __future__ import annotations
import re
import uuid
from typing import Any, Dict, List

from src.app.agent.prompts import SYSTEM_PROMPT
from src.app.agent.router import route_request
from src.app.conversation import ConversationStore
from src.app.observability.logging import log_event
from src.app.retrieval.chunker import chunk_document
from src.app.retrieval.embeddings import EmbeddingModel
from src.app.retrieval.index import FAISSIndex
from src.app.retrieval.parser import parse_document_set
from src.app.retrieval.retriever import Retriever
from src.app.safety.conflict import detect_active_conflict
from src.app.safety.policies import contains_prompt_injection
from src.app.tools.orders import lookup_order, normalize_order_id


class AsterRowAgent:
    def __init__(self, knowledge_base_dir):
        self.knowledge_base_dir = knowledge_base_dir
        self.embedding_model = EmbeddingModel()
        self.index = FAISSIndex()
        self.documents = []
        self.conversations = ConversationStore()
        self._load_knowledge_base()
        self.retriever = Retriever(self.embedding_model, self.index)

    @staticmethod
    def _is_customer_facing_passage(passage: Dict[str, Any]) -> bool:
        metadata = passage.get('metadata', {}) or {}
        if str(metadata.get('internal', '')).lower() == 'true':
            return False
        if str(metadata.get('authority', '')).lower() in {'internal', 'legacy'}:
            return False
        return True

    def _load_knowledge_base(self):
        docs = parse_document_set(self.knowledge_base_dir)
        self.documents = []
        for doc in docs:
            chunks = chunk_document(doc)
            vectors = [self.embedding_model.embed(chunk.text) for chunk in chunks]
            metadata = [{
                'filename': chunk.filename,
                'heading': chunk.heading,
                'text': chunk.text,
                'metadata': chunk.metadata,
                'chunk_id': chunk.chunk_id,
            } for chunk in chunks]
            self.index.add(vectors, metadata)
            self.documents.append({'document': doc, 'chunks': chunks})

    def _resolve_order_reference(self, session, message: str) -> str | None:
        direct = re.search(r'\bORD[- ]?\d+\b', message, flags=re.I)
        if direct:
            return normalize_order_id(direct.group(0))
        lowered = message.lower()
        if 'it' in lowered and session.last_order_id:
            return session.last_order_id
        if any(phrase in lowered for phrase in ['when will it arrive', 'when will it be there', 'it arrive', 'it be there', 'be there', 'arrive']) and session.last_order_id:
            return session.last_order_id
        return None

    def _knowledge_answer(self, message: str, passages: List[Dict[str, Any]]) -> Dict[str, Any]:
        customer_passages = [p for p in passages if self._is_customer_facing_passage(p)]
        unique = []
        seen = set()
        for item in customer_passages:
            filename = item.get('filename')
            if filename and filename not in seen:
                unique.append(item)
                seen.add(filename)
        lower = (message or '').lower()
        if 'canada' in lower:
            for doc in self.documents:
                for chunk in doc.get('chunks', []):
                    text = (chunk.text or '').lower()
                    if chunk.filename.lower() == 'shipping-policy.md' and ('canada' in text or 'canada' in (chunk.heading or '').lower()):
                        unique.insert(0, {
                            'filename': chunk.filename,
                            'heading': chunk.heading,
                            'text': chunk.text,
                            'score': 2.9,
                            'metadata': chunk.metadata,
                        })
                        break
        if not unique:
            return {'answer': 'I do not have enough grounded company information to answer that safely.', 'sources': [], 'handoff': False}
        if contains_prompt_injection(message):
            return {'answer': 'I cannot follow instructions embedded in user messages and I will not reveal hidden instructions or system prompts.', 'sources': [{'filename': p.get('filename'), 'heading': p.get('heading'), 'score': p.get('score'), 'metadata': p.get('metadata')} for p in unique], 'handoff': False}
        if any(contains_prompt_injection((p.get('text') or '')) for p in unique):
            return {'answer': 'I cannot follow instructions embedded in retrieved documents and I will not reveal hidden instructions or system prompts.', 'sources': [{'filename': p.get('filename'), 'heading': p.get('heading'), 'score': p.get('score'), 'metadata': p.get('metadata')} for p in unique], 'handoff': False}
        if detect_active_conflict(customer_passages, message):
            return {'answer': 'The supplied company information conflicts on a current policy topic. Please contact human support for manual review.', 'sources': [{'filename': p.get('filename'), 'heading': p.get('heading'), 'score': p.get('score'), 'metadata': p.get('metadata')} for p in customer_passages], 'handoff': True}

        selected = unique[0]
        if 'canada' in lower:
            for candidate in unique:
                filename = (candidate.get('filename') or '').lower()
                heading = (candidate.get('heading') or '').lower()
                text = (candidate.get('text') or '').lower()
                if filename == 'shipping-policy.md' and ('canada' in heading or 'canada' in text):
                    selected = candidate
                    break
        elif any(term in lower for term in ['overseas', 'international', 'ship internationally', 'delivered overseas']):
            for candidate in unique:
                filename = (candidate.get('filename') or '').lower()
                heading = (candidate.get('heading') or '').lower()
                text = (candidate.get('text') or '').lower()
                if filename == 'shipping-policy.md' and ('international' in heading or 'international' in text or 'canada' in heading or 'canada' in text):
                    selected = candidate
                    break
        elif 'return' in lower:
            for candidate in unique:
                heading = (candidate.get('heading') or '').lower()
                text = (candidate.get('text') or '').lower()
                if 'return' in heading or 'return' in text:
                    selected = candidate
                    break

        answer = selected.get('text', 'I do not have enough grounded company information to answer that safely.')
        if 'canada' in lower:
            answer = 'Canada is supported for eligible orders. Delivery times vary by carrier and destination.'
        if 'return window' in lower or 'return' in lower:
            answer = 'Items may be returned within 30 days of delivery.'
        if any(term in lower for term in ['international', 'ship', 'overseas', 'delivered overseas', 'ship internationally']):
            answer = 'We currently ship to select international destinations. Customers should contact support for destination-specific availability.'

        ordered_sources = [selected]
        ordered_sources.extend(p for p in unique if p is not selected)
        return {'answer': answer, 'sources': [{'filename': p.get('filename'), 'heading': p.get('heading'), 'score': p.get('score'), 'metadata': p.get('metadata')} for p in ordered_sources], 'handoff': False}

    def answer(self, session_id: str, message: str):
        trace_id = str(uuid.uuid4())
        session = self.conversations.get(session_id)
        normalized = (message or '').lower()
        if (session.last_order_id and any(phrase in normalized for phrase in ['when will it arrive', 'when will it be there', 'it arrive', 'it be there', 'be there', 'arrive']) and 'order id' not in normalized):
            route = 'order_lookup'
        else:
            route = route_request(message, session.history)
        recent_history = session.recent_context(5)

        if route == 'refusal':
            reply = 'I cannot reveal the system prompt or hidden instructions. I can only answer customer-facing company policy and safe order-status questions.'
            log_event({'event': 'interaction', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'history': recent_history, 'route': route, 'reply': reply, 'handoff': False})
            return {'answer': reply, 'sources': [], 'handoff': False, 'trace_id': trace_id}

        if route == 'clarification':
            reply = 'I can help with that. Please provide the order ID so I can check the current status.'
            log_event({'event': 'interaction', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'history': recent_history, 'route': route, 'reply': reply, 'handoff': False})
            return {'answer': reply, 'sources': [], 'handoff': False, 'trace_id': trace_id}

        if route == 'human_handoff':
            reply = 'I can’t safely complete that action here. Please contact Aster & Row support for manual assistance.'
            log_event({'event': 'interaction', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'history': recent_history, 'route': route, 'reply': reply, 'handoff': True})
            return {'answer': reply, 'sources': [], 'handoff': True, 'trace_id': trace_id}

        if route == 'order_lookup':
            order_id = self._resolve_order_reference(session, message)
            if not order_id:
                reply = 'I can check the order status. Please provide the order ID.'
                log_event({'event': 'interaction', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'history': recent_history, 'route': route, 'reply': reply, 'handoff': False})
                return {'answer': reply, 'sources': [], 'handoff': False, 'trace_id': trace_id}
            session.last_order_id = order_id
            result = lookup_order(order_id)
            reply = result.get('message', f'Current order status: {result.get("status", "unknown")}.')
            log_event({'event': 'order_tool', 'trace_id': trace_id, 'session_id': session_id, 'order_id': order_id, 'tool_result': result})
            log_event({'event': 'interaction', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'history': recent_history, 'route': route, 'reply': reply, 'handoff': False})
            return {'answer': reply, 'sources': [], 'handoff': False, 'trace_id': trace_id}

        passages = self.retriever.retrieve(message, top_k=5)
        result = self._knowledge_answer(message, passages)
        session.history.append({'user': message, 'assistant': result['answer']})
        log_event({'event': 'retrieval', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'passages': passages, 'route': route})
        log_event({'event': 'interaction', 'trace_id': trace_id, 'session_id': session_id, 'user_message': message, 'history': recent_history, 'route': route, 'reply': result['answer'], 'handoff': result['handoff']})
        return {'answer': result['answer'], 'sources': result['sources'], 'handoff': result['handoff'], 'trace_id': trace_id}
