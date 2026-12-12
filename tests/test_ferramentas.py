import httpx
import pytest
from langchain_core.messages import ToolMessage

from src.agent import ferramentas
from src.agent.ferramentas import consultar_documentos, consultar_horarios_livres


class RespostaFalsa:
    def __init__(self, dados):
        self.dados = dados

    def raise_for_status(self):
        pass

    def json(self):
        return self.dados


def api_falsa(monkeypatch, dados=None, erro=None):
    chamadas = []

    def get(url, params=None, timeout=None):
        chamadas.append({"url": url, "params": params, "timeout": timeout})
        if erro:
            raise erro
        return RespostaFalsa(dados)

    monkeypatch.setattr(ferramentas.httpx, "get", get)
    return chamadas


def test_horarios_formata_profissionais(monkeypatch):
    chamadas = api_falsa(
        monkeypatch,
        {
            "data": "2026-12-14",
            "profissionais": [
                {"nome": "Dra. Ana Souza", "especialidade": "Clínica Geral", "horarios": ["08:00", "08:30"]}
            ],
        },
    )
    texto = consultar_horarios_livres.invoke({"data": "2026-12-14", "especialidade": "Clínica Geral"})
    assert "Dra. Ana Souza (Clínica Geral): 08:00, 08:30" in texto
    assert "14/12/2026" in texto
    assert chamadas[0]["url"].endswith("/disponibilidade")
    assert chamadas[0]["params"] == {"data": "2026-12-14", "especialidade": "Clínica Geral"}
    assert chamadas[0]["timeout"] == 10


def test_horarios_sem_horario_livre(monkeypatch):
    api_falsa(
        monkeypatch,
        {"data": "2026-12-14", "profissionais": [{"nome": "Dr. B", "especialidade": "Cardiologia", "horarios": []}]},
    )
    assert "Não há horários livres" in consultar_horarios_livres.invoke({"data": "2026-12-14"})


def test_horarios_sem_profissional(monkeypatch):
    api_falsa(monkeypatch, {"data": "2026-12-14", "profissionais": []})
    assert "Nenhum profissional encontrado" in consultar_horarios_livres.invoke({"data": "2026-12-14"})


@pytest.mark.parametrize("erro", [httpx.TimeoutException("lento"), httpx.ConnectError("fora")])
def test_horarios_api_fora_do_ar(monkeypatch, erro):
    api_falsa(monkeypatch, erro=erro)
    assert "Não consegui consultar a agenda agora" in consultar_horarios_livres.invoke({"data": "2026-12-14"})


def test_horarios_data_invalida_nao_chama_api(monkeypatch):
    chamadas = api_falsa(monkeypatch, {})
    texto = consultar_horarios_livres.invoke({"data": "amanhã"})
    assert "AAAA-MM-DD" in texto
    assert chamadas == []


def test_documentos_devolve_resposta_e_fontes(monkeypatch):
    monkeypatch.setattr(
        ferramentas,
        "responder_com_documentos",
        lambda pergunta: {"resposta": "Jejum de 8 horas.", "fontes": ["preparo-exames.pdf (p. 2)"]},
    )
    msg = consultar_documentos.invoke(
        {"type": "tool_call", "id": "1", "name": "consultar_documentos", "args": {"pergunta": "x"}}
    )
    assert isinstance(msg, ToolMessage)
    assert msg.content == "Jejum de 8 horas."
    assert msg.artifact == ["preparo-exames.pdf (p. 2)"]
