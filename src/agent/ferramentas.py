from datetime import date

import httpx
from langchain_core.tools import tool

from src.config import API_URL
from src.rag.chain import responder_com_documentos


@tool(response_format="content_and_artifact")
def consultar_documentos(pergunta: str):
    """Responde perguntas sobre a Clínica Aurora com base nos documentos internos:
    procedimentos, preparo de exames (jejum etc.), política de cancelamento, taxas,
    convênios e perguntas frequentes. Use para qualquer dúvida que não seja horário livre."""
    resultado = responder_com_documentos(pergunta)
    return resultado["resposta"], resultado["fontes"]


@tool
def consultar_horarios_livres(data: str, especialidade: str | None = None) -> str:
    """Lista os horários livres para consulta numa data, por profissional.

    Args:
        data: dia no formato AAAA-MM-DD (calcule a partir da data de hoje).
        especialidade: opcional, nome exato da especialidade (ex.: Dermatologia).
    """
    try:
        dia = date.fromisoformat(data)
    except ValueError:
        return "Data inválida: informe a data no formato AAAA-MM-DD."
    params = {"data": data}
    if especialidade:
        params["especialidade"] = especialidade
    try:
        resposta = httpx.get(f"{API_URL}/disponibilidade", params=params, timeout=10)
        resposta.raise_for_status()
        profissionais = resposta.json()["profissionais"]
    except httpx.HTTPError:
        return "Não consegui consultar a agenda agora. Tente mais tarde ou fale com a recepção."

    titulo = f"Horários livres em {dia:%d/%m/%Y}:"
    if not profissionais:
        return f"{titulo} Nenhum profissional encontrado para esse filtro."
    linhas = [
        f"- {p['nome']} ({p['especialidade']}): "
        + (", ".join(p["horarios"]) if p["horarios"] else "Não há horários livres")
        for p in profissionais
    ]
    return "\n".join([titulo, *linhas])
