from datetime import datetime

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain_core.messages import HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from src.agent.ferramentas import consultar_documentos, consultar_horarios_livres
from src.config import CHAT_MODEL, FUSO

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def montar_system_prompt(agora: datetime) -> str:
    return (
        "Você é o assistente virtual da Clínica Aurora. Responda sempre em pt-BR, de forma curta e cordial.\n"
        f"Hoje é {DIAS[agora.weekday()]}, {agora:%d/%m/%Y} (ISO: {agora:%Y-%m-%d}). "
        "Use essa data para calcular 'amanhã', 'próxima segunda' etc.\n"
        "Ferramentas:\n"
        "- consultar_documentos: dúvidas sobre procedimentos, preparo de exames, cancelamento, taxas e regras.\n"
        "- consultar_horarios_livres: horários livres numa data (AAAA-MM-DD). Especialidades existentes, "
        "com o nome exato: Clínica Geral, Dermatologia, Cardiologia.\n"
        "Nunca invente preço, regra ou horário: use as ferramentas. Se não houver a informação, diga "
        "'não encontrei isso nos documentos da clínica' (nunca afirme que a clínica não faz algo) e indique o e-mail contato@clinica-aurora.example."
    )


@dynamic_prompt
def prompt_com_data(request: ModelRequest) -> str:
    return montar_system_prompt(datetime.now(FUSO))


def extrair_fontes(mensagens) -> list[str]:
    fontes = [f for m in mensagens if isinstance(m, ToolMessage) for f in (m.artifact or [])]
    return list(dict.fromkeys(fontes))


def criar_agente(modelo=None, checkpointer=None):
    return create_agent(
        model=modelo or CHAT_MODEL,
        tools=[consultar_documentos, consultar_horarios_livres],
        middleware=[prompt_com_data],
        checkpointer=checkpointer or InMemorySaver(),
    )


def perguntar(agente, pergunta: str, sessao_id: str) -> dict:
    config = {"configurable": {"thread_id": sessao_id}}
    mensagens = agente.invoke({"messages": [HumanMessage(pergunta)]}, config)["messages"]
    inicio = max(i for i, m in enumerate(mensagens) if isinstance(m, HumanMessage))
    turno = mensagens[inicio:]
    return {"resposta": turno[-1].text, "fontes": extrair_fontes(turno)}
