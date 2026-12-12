from langchain_core.documents import Document
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from src.rag.chain import fonte_de, formatar_contexto, responder_com_documentos


def test_fonte_de():
    assert fonte_de(Document(page_content="x", metadata={"source": "preparo-exames.pdf", "page": 1})) == "preparo-exames.pdf (p. 2)"
    assert fonte_de(Document(page_content="x", metadata={"source": "a.md"})) == "a.md"


def test_formatar_contexto():
    d = Document(page_content="Taxa R$ 60", metadata={"source": "politica-cancelamento.md"})
    ctx = formatar_contexto([d])
    assert "[fonte: politica-cancelamento.md]" in ctx and "Taxa R$ 60" in ctx


def test_responder_com_documentos(vs_falso):
    resp = "A taxa é R$ 60 [fonte: politica-cancelamento.md]"
    r = responder_com_documentos("Qual a taxa de falta?", llm=FakeListChatModel(responses=[resp]), vectorstore=vs_falso)
    assert r["resposta"] == resp
    assert set(r["fontes"]) == {"politica-cancelamento.md", "perguntas-frequentes.md", "preparo-exames.pdf (p. 2)"}
    assert len(r["fontes"]) == len(set(r["fontes"]))
