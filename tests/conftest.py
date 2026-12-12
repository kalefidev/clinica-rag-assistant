import pytest
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding


@pytest.fixture
def vs_falso(tmp_path):
    vs = Chroma(
        collection_name="teste",
        embedding_function=DeterministicFakeEmbedding(size=64),
        persist_directory=str(tmp_path),
    )
    vs.add_documents(
        [
            Document(page_content="Taxa de falta: R$ 60.", metadata={"source": "politica-cancelamento.md"}),
            Document(page_content="Atendemos de segunda a sexta.", metadata={"source": "perguntas-frequentes.md"}),
            Document(page_content="Jejum de 8 horas.", metadata={"source": "preparo-exames.pdf", "page": 1}),
        ]
    )
    return vs
