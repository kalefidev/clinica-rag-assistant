# Arquitetura

Projeto de demonstração (clínica e dados fictícios).

## Indexação (offline)

```mermaid
flowchart LR
    D["data/*.md, *.txt, *.pdf"] --> L[loader]
    L --> S["splitter<br/>800 caracteres, sobreposição 120"]
    S --> E["embeddings Gemini"]
    E --> C[("ChromaDB local<br/>coleção clinica")]
```

Comando: `python -m src.rag.indexar`. Cada execução zera a coleção e reindexa tudo.

## Pergunta

```mermaid
flowchart LR
    U[Cliente] -->|POST /perguntar| F[FastAPI]
    F --> A["Agente LangChain<br/>memória por sessao_id"]
    A -->|consultar_documentos| R[Busca no ChromaDB]
    R --> G[Gemini responde com o contexto]
    A -->|consultar_horarios_livres| P["API do clinica-api<br/>GET /disponibilidade"]
    G --> A
    P --> A
    A --> F
    F -->|resposta, fontes, sessao_id| U
```

## Decisões
- **ChromaDB local:** sem servidor extra; o índice é uma pasta (`chroma_db/`, fora do git).
- **Gemini:** chat e embeddings com cota grátis.
- **Trechos de 800 caracteres com sobreposição de 120:** documentos curtos; a sobreposição evita cortar uma regra no meio.
- **Fontes pelos metadados:** o nome do arquivo (e a página, no PDF) vem do trecho recuperado, não do texto gerado pelo modelo.
- **Agente com 2 ferramentas:** documentos (RAG) e horários livres (HTTP para o clinica-api). A data de hoje entra no prompt a cada chamada, para entender "amanhã" e "próxima terça".
- **Sem informação, sem invenção:** o prompt manda dizer que não encontrou e indicar o e-mail de contato.
- **Memória em RAM:** o histórico de cada `sessao_id` some ao reiniciar o servidor (limitação assumida).
