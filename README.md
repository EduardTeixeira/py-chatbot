# py-chatbot

Chatbot de terminal em Python para aprender a integrar LLMs em aplicações.

## Como executar

Usa o [Ollama](https://ollama.com) em Docker para rodar o modelo `llama3.2:1b` localmente, sem custo e sem chave de API. Para parar: `docker compose down` (o modelo continua salvo no volume).

```powershell
# 1. Suba o Ollama no Docker e baixe o modelo (a primeira vez demora)
docker compose up -d
docker compose logs -f ollama-pull   # acompanha o download; Ctrl+C para sair

# 2. Prepare o projeto
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python chatbot.py
```

Comandos: `/reset` limpa o histórico, `/exit` sai.

## Conceitos demonstrados

- **Histórico**: a API não guarda estado. A cada chamada enviamos a lista de mensagens (`system`, `user`, `assistant`).
- **Persistência**: o histórico é salvo em `history.json` e recarregado ao iniciar.
- **Streaming**: a resposta aparece token a token.
- **Janela de contexto**: só as últimas `MAX_MESSAGES` mensagens são enviadas.
- **Provedor intercambiável**: `OPENAI_BASE_URL` e `MODEL` permitem trocar entre Ollama e a OpenAI sem mudar o código.

## Próximos passos

Resumir mensagens antigas, contar tokens, trocar o system prompt, function calling, interface web.
