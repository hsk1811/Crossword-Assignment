from __future__ import annotations
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from src.app.agent.agent import AsterRowAgent
from src.app.config import KNOWLEDGE_BASE_DIR
from src.app.models import ChatRequest, ChatResponse, SourceCitation

app = FastAPI(title='Aster & Row Support Agent')
app.mount('/static', StaticFiles(directory=str(Path(__file__).resolve().parents[2] / 'static')), name='static')
agent = AsterRowAgent(KNOWLEDGE_BASE_DIR)


@app.get('/')
async def index():
    return HTMLResponse((Path(__file__).resolve().parents[2] / 'static' / 'index.html').read_text(encoding='utf-8'))


@app.get('/health')
async def health():
    return {'status': 'ok'}


@app.post('/chat', response_model=ChatResponse)
async def chat(request: ChatRequest):
    result = agent.answer(request.session_id, request.message)
    sources = [
        SourceCitation(filename=item['filename'], heading=item['heading'], score=item.get('score'), metadata=item.get('metadata'))
        for item in result.get('sources', [])
    ]
    return ChatResponse(answer=result['answer'], sources=sources, handoff=bool(result.get('handoff')), trace_id=result.get('trace_id'))
