from datetime import datetime

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from src.agent import ferramentas
from src.agent.agente import criar_agente, extrair_fontes, montar_system_prompt, perguntar
from src.config import FUSO


class ModeloFalso(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def test_system_prompt_traz_data_ferramentas_e_especialidades():
    prompt = montar_system_prompt(datetime(2026, 12, 9, 10, 0, tzinfo=FUSO))
    for trecho in [
        "quarta-feira, 09/12/2026",
        "consultar_documentos",
        "consultar_horarios_livres",
        "Clínica Geral",
        "Dermatologia",
        "Cardiologia",
    ]:
        assert trecho in prompt


def test_extrair_fontes_sem_repetir():
    mensagens = [
        HumanMessage("oi"),
        ToolMessage(content="x", tool_call_id="1", artifact=["a.md"]),
        ToolMessage(content="y", tool_call_id="2", artifact=["a.md", "b.pdf (p. 1)"]),
    ]
    assert extrair_fontes(mensagens) == ["a.md", "b.pdf (p. 1)"]


def test_perguntar_devolve_resposta_e_fontes_do_turno(monkeypatch):
    modelo = ModeloFalso(
        messages=iter(
            [
                AIMessage("", tool_calls=[{"id": "1", "name": "consultar_documentos", "args": {"pergunta": "jejum"}}]),
                AIMessage("Jejum de 8 horas."),
            ]
        )
    )
    monkeypatch.setattr(
        ferramentas, "responder_com_documentos", lambda p: {"resposta": "8h", "fontes": ["preparo-exames.pdf (p. 2)"]}
    )
    resultado = perguntar(criar_agente(modelo=modelo), "Preciso de jejum?", "A")
    assert resultado == {"resposta": "Jejum de 8 horas.", "fontes": ["preparo-exames.pdf (p. 2)"]}


def test_memoria_por_sessao():
    modelo = ModeloFalso(messages=iter([AIMessage("Olá, Maria."), AIMessage("Seu nome é Maria.")]))
    agente = criar_agente(modelo=modelo)

    perguntar(agente, "Meu nome é Maria.", "A")
    assert perguntar(agente, "Qual é o meu nome?", "A")["resposta"] == "Seu nome é Maria."

    assert len(agente.get_state({"configurable": {"thread_id": "A"}}).values["messages"]) == 4
    assert agente.get_state({"configurable": {"thread_id": "B"}}).values == {}
