"""Chatbot de terminal com histórico de conversa.

Conceitos principais:
1. A API de LLM é "stateless": não lembra de nada entre chamadas.
2. Para dar "memória", enviamos a lista completa de mensagens a cada chamada.
3. Cada mensagem tem um papel (role): system, user ou assistant.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.getenv("MODEL", "llama3.2:1b")
HISTORY_FILE = Path("history.json")
DEFAULT_SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Você é um assistente prestativo. Responda de forma clara e concisa.",
)
MAX_MESSAGES = 20  # limita o histórico enviado, para controlar custo e contexto

# Por padrão usa o Ollama local (gratuito). O Ollama expõe uma API compatível
# com a da OpenAI, então usamos o mesmo SDK. A chave é ignorada, mas obrigatória.
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
)


def load_history() -> list[dict]:
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def save_history(history: list[dict]) -> None:
    HISTORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def ask(history: list[dict], system_prompt: str) -> str:
    """Envia o histórico ao modelo e imprime a resposta em streaming."""
    messages = [{"role": "system", "content": system_prompt}] + history[-MAX_MESSAGES:]
    stream = client.chat.completions.create(model=MODEL, messages=messages, stream=True)

    reply = ""
    for chunk in stream:
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content or ""
        print(piece, end="", flush=True)
        reply += piece
    print()
    return reply


def main() -> None:
    history = load_history()
    system_prompt = DEFAULT_SYSTEM_PROMPT
    print(
        f"Chatbot ({MODEL}). Comandos: /reset limpa o histórico, "
        "/system [texto|reset] vê ou altera o prompt de sistema, /exit sai."
    )
    if history:
        print(f"[{len(history)} mensagens carregadas de {HISTORY_FILE}]")

    while True:
        try:
            user_input = input("\nVocê: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user_input:
            continue
        if user_input == "/exit":
            break
        if user_input == "/reset":
            history.clear()
            save_history(history)
            print("Histórico limpo.")
            continue
        if user_input == "/system" or user_input.startswith("/system "):
            arg = user_input[len("/system"):].strip()
            if not arg:
                print(f"Prompt de sistema atual: {system_prompt}")
            elif arg == "reset":
                system_prompt = DEFAULT_SYSTEM_PROMPT
                print("Prompt de sistema restaurado ao padrão.")
            else:
                system_prompt = arg
                print("Prompt de sistema atualizado (vale até você sair).")
            continue

        history.append({"role": "user", "content": user_input})
        print("Bot: ", end="")
        try:
            reply = ask(history, system_prompt)
        except Exception as e:  # erro de rede, chave inválida, etc.
            history.pop()  # remove a pergunta sem resposta
            print(f"\n[erro] {e}")
            continue
        history.append({"role": "assistant", "content": reply})
        save_history(history)


if __name__ == "__main__":
    main()
