"""Testes da leitura de configuração, sem rede e sem depender do .env real."""

import pytest

from accounting_agent.config import ConfigError, get_settings

_VARIAVEIS = (
    "LLM_PROVIDER",
    "OLLAMA_BASE_URL",
    "OLLAMA_MODEL",
    "LLM_MAX_TOKENS",
    "LLM_TEMPERATURE",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
)


@pytest.fixture
def ambiente_limpo(monkeypatch):
    monkeypatch.setattr("accounting_agent.config.load_dotenv", lambda *args, **kwargs: False)
    for nome in _VARIAVEIS:
        monkeypatch.delenv(nome, raising=False)
    return monkeypatch


def test_padrao_e_provedor_ollama(ambiente_limpo):
    config = get_settings()

    assert config.provedor == "ollama"
    assert config.url_base_ollama == "http://localhost:11434"
    assert config.modelo_ollama == "llama3.2:3b"
    assert config.max_tokens == 300
    assert config.temperatura == 0.7
    assert config.chave_openai == ""
    assert config.modelo_openai == "gpt-6-luna"


def test_le_variaveis_de_ambiente(ambiente_limpo):
    ambiente_limpo.setenv("LLM_PROVIDER", "Ollama")
    ambiente_limpo.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    ambiente_limpo.setenv("OLLAMA_MODEL", "gemma4:latest")
    ambiente_limpo.setenv("LLM_MAX_TOKENS", "128")
    ambiente_limpo.setenv("LLM_TEMPERATURE", "0.2")
    ambiente_limpo.setenv("OPENAI_API_KEY", "sk-teste")
    ambiente_limpo.setenv("OPENAI_MODEL", "gpt-6-sol")

    config = get_settings()

    assert config.provedor == "ollama"
    assert config.url_base_ollama == "http://127.0.0.1:11434"
    assert config.modelo_ollama == "gemma4:latest"
    assert config.max_tokens == 128
    assert config.temperatura == 0.2
    assert config.chave_openai == "sk-teste"
    assert config.modelo_openai == "gpt-6-sol"


def test_comentario_na_mesma_linha_nao_entra_no_valor(ambiente_limpo):
    ambiente_limpo.setenv("LLM_PROVIDER", "ollama            # ollama | openai")
    ambiente_limpo.setenv("OLLAMA_MODEL", "llama3.2:3b  # local")
    ambiente_limpo.setenv("LLM_MAX_TOKENS", "300  # limite")
    ambiente_limpo.setenv("LLM_TEMPERATURE", "0.7  # criatividade")

    config = get_settings()

    assert config.provedor == "ollama"
    assert config.modelo_ollama == "llama3.2:3b"
    assert config.max_tokens == 300
    assert config.temperatura == 0.7


def test_provedor_invalido(ambiente_limpo):
    ambiente_limpo.setenv("LLM_PROVIDER", "azure")

    with pytest.raises(ConfigError, match="LLM_PROVIDER"):
        get_settings()


def test_openai_sem_chave(ambiente_limpo):
    ambiente_limpo.setenv("LLM_PROVIDER", "openai")
    ambiente_limpo.setenv("OPENAI_API_KEY", "   ")

    with pytest.raises(ConfigError, match=r"\.env"):
        get_settings()
