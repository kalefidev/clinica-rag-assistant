from langchain_core.documents import Document

from src.rag.splitter import dividir


def test_divide_com_sobreposicao_e_preserva_metadados():
    doc = Document(page_content="palavra " * 400, metadata={"source": "x.md"})
    trechos = dividir([doc])
    assert len(trechos) >= 3
    assert all(len(t.page_content) <= 800 for t in trechos)
    assert all(t.metadata["source"] == "x.md" for t in trechos)
    assert trechos[0].page_content[-50:] in trechos[1].page_content
