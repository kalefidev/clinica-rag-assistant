# clinica-rag-assistant

Assistente de uma clínica fictícia (Clínica Aurora) que responde com base nos documentos da clínica, **citando a fonte**, e consulta horários livres na API do [clinica-api](https://github.com/kalefidev/clinica-api). Projeto de demonstração: clínica e dados fictícios.

## Stack
Python 3.12 · FastAPI · LangChain · Google Gemini · ChromaDB

## Como rodar
```powershell
uv venv .venv --python 3.12
uv pip install -r requirements.txt --python .venv\Scripts\python.exe
copy .env.example .env      # preencha GOOGLE_API_KEY (chave grátis em aistudio.google.com)
.venv\Scripts\python.exe -m src.rag.indexar
.venv\Scripts\python.exe -m uvicorn src.main:app --reload
```
Swagger em http://127.0.0.1:8000/docs. Testes (sem rede e sem chave): `.venv\Scripts\python.exe -m pytest -q`.

## API
`POST /perguntar` com `{"pergunta": "...", "sessao_id": "opcional"}` devolve `{"resposta", "fontes", "sessao_id"}`. Mande o mesmo `sessao_id` para manter a conversa. Sem a base indexada, devolve 503. `GET /health` confere se o servidor está de pé.

## Exemplos
Respostas reais, resumidas.

| Pergunta | Resposta | Fonte |
|---|---|---|
| Quanto custa uma consulta de dermatologia? | Uma consulta de dermatologia custa R$ 250. | `perguntas-frequentes.md` |
| Se eu faltar sem avisar, pago alguma taxa? | Sim, faltar sem avisar gera uma taxa de R$ 60. | `politica-cancelamento.md` |
| Preciso de jejum para o hemograma? | Sim, jejum de 8 horas, sendo permitido beber água. | `preparo-exames.pdf (p. 1)` |
| Quais horários livres com cardiologia na próxima terça? | Terça (15/12), Dra. Carla Mendes: 13:00, 14:00, 15:00, 16:00 e 17:00. | consulta à API de agenda |
| E na quinta? (mesma sessão) | Entende que é cardiologia: quinta (17/12), mesmos horários. | consulta à API de agenda |
| Vocês fazem cirurgia? | Não encontrei isso nos documentos da clínica; indica o e-mail de contato. | — |

Na lista `fontes` a API devolve todos os trechos recuperados, não só o que sustentou a resposta.

## Arquitetura
Diagramas e decisões em [docs/arquitetura.md](docs/arquitetura.md). A memória fica em RAM e some ao reiniciar o servidor.

## Ligação com o clinica-api
A ferramenta de horários chama `GET /disponibilidade` do [clinica-api](https://github.com/kalefidev/clinica-api) (URL em `API_URL`).
