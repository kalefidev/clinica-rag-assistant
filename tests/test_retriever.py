from src.rag.retriever import buscar_trechos


def test_busca_k_trechos_com_fonte(vs_falso):
    docs = buscar_trechos("qualquer", k=2, vectorstore=vs_falso)
    assert len(docs) == 2
    assert all("source" in d.metadata for d in docs)
