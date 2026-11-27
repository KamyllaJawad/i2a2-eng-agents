"""Leitura da configuração do projeto a partir do ambiente e do .env."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

PROVEDORES = ("ollama", "openai")

# Usados somente quando a variável correspondente não está no ambiente.
# Provedor, URL e modelo do dia a dia ficam no .env, não no restante do código.
_PROVEDOR_PADRAO = "ollama"
_URL_OLLAMA_PADRAO = "http://localhost:11434"
_MODELO_OLLAMA_PADRAO = "llama3.2:3b"
_MAX_TOKENS_PADRAO = "300"
_TEMPERATURA_PADRAO = "0.7"
_MODELO_OPENAI_PADRAO = "gpt-6-luna"


class ConfigError(ValueError):
    """A configuração do ambiente está ausente ou é inválida."""


@dataclass(frozen=True)
class Settings:
    """Parâmetros validados do provedor de linguagem."""

    provedor: str
    url_base_ollama: str
    modelo_ollama: str
    max_tokens: int
    temperatura: float
    chave_openai: str
    modelo_openai: str


def get_settings() -> Settings:
    """Carrega o .env e devolve a configuração validada."""
    load_dotenv()

    provedor = _ler("LLM_PROVIDER", _PROVEDOR_PADRAO).lower()
    if provedor not in PROVEDORES:
        raise ConfigError(
            f"LLM_PROVIDER inválido: {provedor!r}. Use um destes valores: {', '.join(PROVEDORES)}."
        )

    chave_openai = _ler("OPENAI_API_KEY")
    if provedor == "openai" and not chave_openai:
        raise ConfigError(
            "LLM_PROVIDER=openai, mas OPENAI_API_KEY está vazia. Preencha a chave no arquivo .env."
        )

    max_tokens = _inteiro("LLM_MAX_TOKENS", _ler("LLM_MAX_TOKENS", _MAX_TOKENS_PADRAO))
    temperatura = _decimal("LLM_TEMPERATURE", _ler("LLM_TEMPERATURE", _TEMPERATURA_PADRAO))
    url = _ler("OLLAMA_BASE_URL", _URL_OLLAMA_PADRAO)
    modelo_ollama = _ler("OLLAMA_MODEL", _MODELO_OLLAMA_PADRAO)
    modelo_openai = _ler("OPENAI_MODEL", _MODELO_OPENAI_PADRAO)

    if provedor == "ollama" and (not url or not modelo_ollama):
        raise ConfigError(
            "Com LLM_PROVIDER=ollama, preencha OLLAMA_BASE_URL e OLLAMA_MODEL no arquivo .env."
        )
    if provedor == "openai" and not modelo_openai:
        raise ConfigError("Com LLM_PROVIDER=openai, preencha OPENAI_MODEL no arquivo .env.")

    return Settings(
        provedor=provedor,
        url_base_ollama=url,
        modelo_ollama=modelo_ollama,
        max_tokens=max_tokens,
        temperatura=temperatura,
        chave_openai=chave_openai,
        modelo_openai=modelo_openai,
    )


def _ler(nome: str, padrao: str = "") -> str:
    """Lê a variável e descarta um comentário no fim da linha.

    O seletor de kernel do Cursor injeta o ``.env`` no processo e mantém o texto
    depois do ``#``. Sem este corte, ``LLM_PROVIDER=ollama  # ollama | openai``
    vira um provedor inválido.
    """
    return _sem_comentario(os.getenv(nome, padrao))


def _sem_comentario(valor: str) -> str:
    texto = valor.strip()
    if len(texto) >= 2 and texto[0] == texto[-1] and texto[0] in {'"', "'"}:
        return texto[1:-1].strip()
    if " #" in texto:
        return texto.split(" #", 1)[0].rstrip()
    return texto


def _inteiro(nome: str, valor: str) -> int:
    try:
        numero = int(valor.strip())
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{nome} deve ser um número inteiro. Valor lido: {valor!r}.") from exc
    return numero


def _decimal(nome: str, valor: str) -> float:
    try:
        numero = float(valor.strip())
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{nome} deve ser um número. Valor lido: {valor!r}.") from exc
    return numero
