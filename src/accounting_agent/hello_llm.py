"""Primeira chamada ao LLM: classifica um lançamento contábil.

Execute com ``uv run python -m accounting_agent.hello_llm``.
"""

from __future__ import annotations

import argparse
import sys

from langchain_core.prompts import ChatPromptTemplate

from accounting_agent.config import ConfigError, get_settings
from accounting_agent.llm.client import LLMError, get_llm, texto_da_mensagem, verificar_ollama


def classificar(descricao: str) -> str:
    """Classifica a descrição com a chain da aula (contador + lançamento)."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Você é um contador."),
            ("human", "Classifique: {descricao}"),
        ]
    )
    chain = prompt | get_llm()
    resposta = chain.invoke({"descricao": descricao})
    return texto_da_mensagem(resposta)


def main(argv: list[str] | None = None) -> int:
    """Lê a descrição, confere o Ollama quando for o provedor e imprime a classificação."""
    _configurar_saida()
    parser = argparse.ArgumentParser(
        description="Classifica um lançamento contábil com o LLM configurado no .env.",
    )
    parser.add_argument(
        "descricao",
        nargs="?",
        default="papel e toner, R$ 480",
        help="Texto do lançamento. Padrão: papel e toner, R$ 480.",
    )
    args = parser.parse_args(argv)

    try:
        settings = get_settings()
        if settings.provedor == "ollama":
            verificar_ollama(settings)
        texto = classificar(args.descricao)
    except (ConfigError, LLMError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    except Exception as erro:
        print(f"Erro ao chamar o modelo: {erro}", file=sys.stderr)
        return 1

    print(texto or "(sem texto após remover o bloco de raciocínio)")
    return 0


def _configurar_saida() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
