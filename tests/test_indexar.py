from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding

from src.rag.embeddings import abrir_vectorstore, indexar


def test_indexar_zera_a_colecao_antes(tmp_path):
    vs = abrir_vectorstore(DeterministicFakeEmbedding(size=64), tmp_path)
    assert isinstance(vs, Chroma)
    chunks = [Document(page_content=f"trecho {i}", metadata={"source": "x.md"}) for i in range(5)]
    assert indexar(chunks, vs) == 5
    assert indexar(chunks, vs) == 5
    assert len(vs.get()["ids"]) == 5
