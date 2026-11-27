"""Fábrica do modelo de chat e checagem do Ollama local."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_ollama import ChatOllama

from accounting_agent.config import Settings, get_settings

_THINK_FECHADO = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_THINK_ABERTO = re.compile(r"<think>.*\Z", re.DOTALL | re.IGNORECASE)


class LLMError(RuntimeError):
    """Falha ao montar o cliente ou ao falar com o servidor do modelo."""


def remover_think(texto: str) -> str:
    """Remove blocos ``<think>`` que alguns modelos devolvem junto da resposta."""
    sem_fechados = _THINK_FECHADO.sub("", texto)
    return _THINK_ABERTO.sub("", sem_fechados).strip()


def texto_da_mensagem(mensagem: BaseMessage) -> str:
    """Extrai o texto visível de uma resposta de chat, sem o bloco de raciocínio."""
    conteudo = mensagem.content
    if isinstance(conteudo, str):
        bruto = conteudo
    elif isinstance(conteudo, list):
        partes: list[str] = []
        for bloco in conteudo:
            if isinstance(bloco, str):
                partes.append(bloco)
            elif isinstance(bloco, dict):
                if bloco.get("type") in {"thinking", "reasoning"}:
                    continue
                partes.append(str(bloco.get("text") or bloco.get("content") or ""))
            else:
                texto = getattr(bloco, "text", None)
                partes.append(str(texto if texto is not None else bloco))
        bruto = "".join(partes)
    else:
        bruto = str(conteudo)
    return remover_think(bruto)


def get_llm(settings: Settings | None = None) -> BaseChatModel:
    """Devolve o chat model do provedor configurado, sem chamar o modelo."""
    config = settings if settings is not None else get_settings()
    if config.provedor == "ollama":
        return ChatOllama(
            model=config.modelo_ollama,
            base_url=config.url_base_ollama,
            temperature=config.temperatura,
            num_predict=config.max_tokens,
        )
    if config.provedor == "openai":
        return _chat_openai(config)
    raise LLMError(f"Provedor de LLM não suportado: {config.provedor!r}.")


def verificar_ollama(settings: Settings | None = None) -> None:
    """Confere se o servidor Ollama responde e se o modelo configurado está instalado."""
    config = settings if settings is not None else get_settings()
    url = f"{config.url_base_ollama.rstrip('/')}/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=5) as resposta:
            corpo = resposta.read().decode("utf-8")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise LLMError(
            f"O servidor Ollama não respondeu em {config.url_base_ollama}. Rode `ollama serve`."
        ) from exc

    try:
        payload = json.loads(corpo)
    except json.JSONDecodeError as exc:
        raise LLMError(
            "O Ollama respondeu em /api/tags, mas o corpo não é JSON válido. "
            f"Confira se o servidor em {config.url_base_ollama} é o Ollama."
        ) from exc

    if not isinstance(payload, dict):
        raise LLMError(
            "A resposta de /api/tags não tem o formato esperado. "
            f"Confira o servidor em {config.url_base_ollama}."
        )

    instalados: list[str] = []
    for item in payload.get("models", []):
        if not isinstance(item, dict):
            continue
        for chave in ("name", "model"):
            valor = item.get(chave)
            if isinstance(valor, str) and valor.strip():
                instalados.append(valor.strip())

    if not _modelo_instalado(config.modelo_ollama, instalados):
        raise LLMError(
            f"O modelo '{config.modelo_ollama}' não está instalado no Ollama. "
            f"Rode `ollama pull {config.modelo_ollama}`."
        )


def _chat_openai(settings: Settings) -> BaseChatModel:
    try:
        from langchain_openai import ChatOpenAI
    except ImportError as exc:
        raise LLMError("O extra openai não está instalado. Rode: uv sync --extra openai") from exc
    return ChatOpenAI(
        model=settings.modelo_openai,
        api_key=settings.chave_openai,
        max_tokens=settings.max_tokens,
        temperature=settings.temperatura,
    )


def _modelo_instalado(pedido: str, instalados: list[str]) -> bool:
    alvo = pedido.strip()
    if not alvo:
        return False
    for nome in instalados:
        if nome == alvo:
            return True
        if ":" not in alvo and nome.split(":", 1)[0] == alvo:
            return True
    return False
