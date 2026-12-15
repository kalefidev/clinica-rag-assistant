# clinica-rag-assistant

Assistente de uma clínica fictícia (Clínica Aurora) que responde com base nos documentos da clínica, **citando a fonte**, e consulta horários livres na API do [clinica-api](https://github.com/kalefidev/clinica-api). Projeto de demonstração: clínica e dados fictícios.

![Duas perguntas reais ao endpoint /perguntar, com a resposta e os documentos de onde ela saiu](docs/terminal.png)

## O problema

A recepção de uma clínica responde o dia todo às mesmas perguntas (preço, preparo de exame, política de falta, horários livres). A resposta está espalhada em documentos e na agenda, e um atendimento automático que inventa resposta é pior que nenhum.

## A solução

Uma API que busca nos documentos da clínica os trechos relevantes, responde a partir deles e devolve de qual arquivo (e página, no PDF) a resposta saiu. Perguntas sobre horários vão para a API de agenda do clinica-api, e o que não está nos documentos recebe "não encontrei" com o contato da clínica.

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

## Decisões e trade-offs
- **Fonte pelos metadados:** o nome do arquivo e a página vêm do trecho recuperado, não do texto gerado, então a citação não pode ser inventada.
- **Sem informação, sem invenção:** a instrução manda dizer que não encontrou e indicar o e-mail de contato.
- **Duas ferramentas:** documentos e horários livres (HTTP para o clinica-api). A data de hoje entra a cada chamada, para entender "próxima terça".
- **ChromaDB local:** o índice é uma pasta, sem servidor extra. Trechos de 800 caracteres com sobreposição de 120, para não cortar uma regra no meio.
- **Memória em RAM:** simples para a demonstração; o histórico de cada `sessao_id` some ao reiniciar.

## O que eu faria a seguir
- Memória da conversa num banco (Redis ou PostgreSQL), para sobreviver a reinício e rodar em mais de uma instância.
- Devolver em `fontes` só os trechos que sustentaram a resposta, não todos os recuperados.
- Um conjunto de perguntas com resposta esperada rodando no CI, para medir a qualidade a cada mudança de prompt ou de documento.
- Deploy com o índice num banco vetorial gerenciado.

## Ligação com o clinica-api
A ferramenta de horários chama `GET /disponibilidade` do [clinica-api](https://github.com/kalefidev/clinica-api) (URL em `API_URL`).
