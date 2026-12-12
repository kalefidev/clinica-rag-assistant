import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from src.agent.agente import criar_agente, perguntar
from src.rag.embeddings import abrir_vectorstore


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.indice_pronto = abrir_vectorstore()._collection.count() > 0
    app.state.agente = criar_agente()
    yield


app = FastAPI(title="Assistente da Clínica Aurora", lifespan=lifespan)


def obter_agente(request: Request):
    return request.app.state.agente


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=1, max_length=1000)
    sessao_id: str | None = None


class Resposta(BaseModel):
    resposta: str
    fontes: list[str]
    sessao_id: str


@app.post("/perguntar", response_model=Resposta)
def post_perguntar(corpo: Pergunta, request: Request, agente=Depends(obter_agente)):
    if not request.app.state.indice_pronto:
        raise HTTPException(503, "Base não indexada: rode python -m src.rag.indexar")
    sessao_id = corpo.sessao_id or str(uuid.uuid4())
    return {**perguntar(agente, corpo.pergunta, sessao_id), "sessao_id": sessao_id}


@app.get("/health")
def health():
    return {"status": "ok"}
