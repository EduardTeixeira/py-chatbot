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

## Comandos

| Comando | Efeito |
|---------|--------|
| `/system` | Mostra o prompt de sistema atual |
| `/system <texto>` | Troca o prompt de sistema até você sair |
| `/system reset` | Volta ao prompt padrão |
| `/reset` | Limpa o histórico da conversa |
| `/exit` | Sai |

O prompt padrão pode ser definido com `SYSTEM_PROMPT` no `.env`.

## Conceitos demonstrados

- **Histórico**: a API não guarda estado. A cada chamada enviamos a lista de mensagens (`system`, `user`, `assistant`).
- **Prompt de sistema**: a primeira mensagem (`system`) define o comportamento do modelo e pode ser trocada em tempo de execução.
- **Persistência**: o histórico é salvo em `history.json` e recarregado ao iniciar.
- **Streaming**: a resposta aparece token a token.
- **Janela de contexto**: só as últimas `MAX_MESSAGES` mensagens são enviadas.
- **Provedor intercambiável**: `OPENAI_BASE_URL` e `MODEL` permitem trocar entre Ollama e a OpenAI sem mudar o código.

## Segurança

- A porta do Ollama é publicada só em `127.0.0.1`, pois a API dele não tem autenticação.
- `history.json` é texto puro. Não digite senhas, tokens ou dados sensíveis no chat. Use `/reset` para apagar.
- `.env` e `history.json` estão no `.gitignore`. Se usar a OpenAI, a chave nunca deve ir para o git.

## Solução de problemas

- **Erro de conexão**: confira se o container está rodando com `docker ps`. Se não estiver, use `docker compose up -d`.
- **Modelo não encontrado**: o download pode não ter terminado. Veja `docker compose logs ollama-pull`.
- **Respostas lentas**: o modelo roda na CPU. Use um modelo menor ou habilite GPU no Docker.

## Próximos passos

- [x] 1. System prompt configurável
- [ ] 2. Parâmetros de geração (`temperature`, `max_tokens`)
- [ ] 3. Contagem de tokens (campo `usage` da resposta)
- [ ] 4. Janela de contexto por tokens, em vez de `MAX_MESSAGES`
- [ ] 5. Resumo de mensagens antigas (memória de longo prazo)
- [ ] 6. Múltiplas conversas (um arquivo por sessão)
- [ ] 7. Function calling / tools (o `llama3.2:1b` tem suporte limitado; o de 3B é melhor)
- [ ] 8. Interface web (Streamlit ou Gradio)
- [ ] 9. RAG (responder com base nos seus documentos)
