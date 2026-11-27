"""Testes do cliente de LLM, sem chamar modelo nem o servidor Ollama."""

import urllib.error
import urllib.request

import pytest
from langchain_ollama import ChatOllama

from accounting_agent.config import Settings
from accounting_agent.llm.client import LLMError, get_llm, verificar_ollama


def _config_ollama() -> Settings:
    return Settings(
        provedor="ollama",
        url_base_ollama="http://localhost:11434",
        modelo_ollama="llama3.2:3b",
        max_tokens=300,
        temperatura=0.7,
        chave_openai="",
        modelo_openai="gpt-6-luna",
    )


def test_get_llm_devolve_chat_ollama():
    llm = get_llm(_config_ollama())

    assert isinstance(llm, ChatOllama)
    assert llm.model == "llama3.2:3b"
    assert str(llm.base_url).rstrip("/") == "http://localhost:11434"
    assert llm.num_predict == 300


def test_verificar_ollama_servidor_nao_responde(monkeypatch):
    def urlopen_falha(*args, **kwargs):
        raise urllib.error.URLError("conexão recusada")

    monkeypatch.setattr(urllib.request, "urlopen", urlopen_falha)

    with pytest.raises(LLMError, match="ollama serve"):
        verificar_ollama(_config_ollama())
