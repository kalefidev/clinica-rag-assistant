from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from src.config import CHAT_MODEL
from src.rag.retriever import buscar_trechos

SYSTEM = (
    "Você é o assistente da Clínica Aurora. Responda em pt-BR usando SOMENTE o contexto fornecido. "
    "Cite a fonte de cada informação no formato [fonte: arquivo]. Nunca invente preço ou regra. "
    "Se a resposta não estiver no contexto, responda: 'Não encontrei essa informação nos documentos "
    "da clínica. Fale com a recepção pelo e-mail contato@clinica-aurora.example.'"
)
PROMPT = ChatPromptTemplate.from_messages(
    [("system", SYSTEM), ("human", "Contexto:\n{contexto}\n\nPergunta: {pergunta}")]
)


def fonte_de(doc: Document) -> str:
    nome = doc.metadata["source"]
    pagina = doc.metadata.get("page")
    return f"{nome} (p. {pagina + 1})" if pagina is not None else nome


def formatar_contexto(docs: list[Document]) -> str:
    return "\n\n".join(f"[fonte: {fonte_de(d)}]\n{d.page_content}" for d in docs)


def responder_com_documentos(pergunta: str, llm=None, vectorstore=None) -> dict:
    if llm is None:
        from langchain.chat_models import init_chat_model

        llm = init_chat_model(CHAT_MODEL)
    docs = buscar_trechos(pergunta, vectorstore=vectorstore)
    resposta = (PROMPT | llm | StrOutputParser()).invoke(
        {"contexto": formatar_contexto(docs), "pergunta": pergunta}
    )
    return {"resposta": resposta, "fontes": list(dict.fromkeys(fonte_de(d) for d in docs))}
