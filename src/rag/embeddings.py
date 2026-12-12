from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from src.config import CHROMA_DIR, EMBED_MODEL


def criar_embeddings() -> Embeddings:
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    return GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)


def abrir_vectorstore(embeddings: Embeddings | None = None, pasta: Path = CHROMA_DIR) -> Chroma:
    return Chroma(
        collection_name="clinica",
        embedding_function=embeddings or criar_embeddings(),
        persist_directory=str(pasta),
    )


def indexar(chunks: list[Document], vectorstore: Chroma) -> int:
    vectorstore.reset_collection()
    if chunks:
        vectorstore.add_documents(chunks)
    return len(chunks)
