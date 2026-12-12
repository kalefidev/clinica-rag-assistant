from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def dividir(docs: list[Document], tamanho: int = 800, sobreposicao: int = 120) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=tamanho, chunk_overlap=sobreposicao)
    return splitter.split_documents(docs)
