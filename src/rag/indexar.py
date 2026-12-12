from src.rag.embeddings import abrir_vectorstore, indexar
from src.rag.loader import carregar_documentos
from src.rag.splitter import dividir


def main() -> None:
    docs = carregar_documentos()
    chunks = dividir(docs)
    total = indexar(chunks, abrir_vectorstore())
    print(f"{len(docs)} documentos, {total} trechos indexados")


if __name__ == "__main__":
    main()
