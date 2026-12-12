import uuid

import pytest
from fastapi.testclient import TestClient

from src import main
from src.main import app, obter_agente


@pytest.fixture
def client(monkeypatch):
    chamadas = []

    def falso(agente, pergunta, sessao_id):
        chamadas.append((pergunta, sessao_id))
        return {"resposta": "ok", "fontes": ["a.md"]}

    monkeypatch.setattr(main, "perguntar", falso)
    app.dependency_overrides[obter_agente] = lambda: object()
    app.state.indice_pronto = True
    yield TestClient(app), chamadas
    app.dependency_overrides.clear()


def test_perguntar_cria_sessao(client):
    c, chamadas = client
    r = c.post("/perguntar", json={"pergunta": "oi"})
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["resposta"] == "ok" and corpo["fontes"] == ["a.md"]
    uuid.UUID(corpo["sessao_id"])
    assert chamadas == [("oi", corpo["sessao_id"])]


def test_perguntar_usa_sessao_informada(client):
    c, chamadas = client
    r = c.post("/perguntar", json={"pergunta": "oi", "sessao_id": "abc"})
    assert r.json()["sessao_id"] == "abc"
    assert chamadas == [("oi", "abc")]


def test_pergunta_vazia_422(client):
    c, _ = client
    assert c.post("/perguntar", json={"pergunta": ""}).status_code == 422


def test_indice_nao_pronto_503(client):
    c, _ = client
    app.state.indice_pronto = False
    r = c.post("/perguntar", json={"pergunta": "oi"})
    assert r.status_code == 503
    assert "python -m src.rag.indexar" in r.json()["detail"]


def test_health(client):
    c, _ = client
    assert c.get("/health").status_code == 200
