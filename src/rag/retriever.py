from langchain_core.documents import Document

from src.rag.embeddings import abrir_vectorstore


def buscar_trechos(pergunta: str, k: int = 4, vectorstore=None) -> list[Document]:
    vs = vectorstore or abrir_vectorstore()
    return vs.similarity_search(pergunta, k=k)
