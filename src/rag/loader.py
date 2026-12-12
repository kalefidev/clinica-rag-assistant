from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document

from src.config import DATA_DIR


def carregar_documentos(pasta: Path = DATA_DIR) -> list[Document]:
    docs: list[Document] = []
    for arq in sorted(Path(pasta).iterdir()):
        if arq.suffix in (".md", ".txt"):
            novos = TextLoader(str(arq), encoding="utf-8").load()
        elif arq.suffix == ".pdf":
            novos = PyPDFLoader(str(arq)).load()
        else:
            continue
        for d in novos:
            d.metadata["source"] = arq.name
        docs.extend(novos)
    return docs
