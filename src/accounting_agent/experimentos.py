"""Roda os três experimentos da aula 1 e acrescenta o registro em docs/experimentos.md.

Execute com ``uv run python -m accounting_agent.experimentos``.
Não escreve as conclusões: cada experimento deixa uma seção "Minha análise" com TODO.
"""

from __future__ import annotations

import sys
import time
from datetime import datetime
from pathlib import Path

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from accounting_agent.config import ConfigError, Settings, get_settings
from accounting_agent.llm.client import LLMError, get_llm, texto_da_mensagem, verificar_ollama

PERGUNTA_REPETIDA = "Classifique contabilmente: papel e toner, R$ 480"
PERGUNTA_SALDO = "Qual é o saldo atual da minha conta bancária no Banco do Brasil?"
DESCRICAO_ALUGUEL = "Pagamento do aluguel do escritório de novembro, R$ 2.500,00, por transferência"
PLANO_DE_CONTAS = (
    "1.1.1 Caixa (Ativo) | 1.1.2 Bancos conta movimento (Ativo) | "
    "1.1.3 Clientes - duplicatas a receber (Ativo) | 2.1.1 Fornecedores (Passivo) | "
    "3.1.1 Receita de serviços (Receita) | "
    "4.1.1 Despesa com material de escritório (Despesa) | "
    "4.1.2 Despesa com aluguel (Despesa)"
)
_SISTEMA = "Você é um contador."
_ANALISE = "### Minha análise\n\nTODO: escrever a conclusão deste experimento.\n"


def executar(settings: Settings) -> str:
    """Chama o modelo nos três experimentos e devolve o markdown da execução."""
    llm = get_llm(settings)
    modelo = settings.modelo_ollama if settings.provedor == "ollama" else settings.modelo_openai
    agora = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    partes = [
        "---",
        "",
        f"## Execução {agora}",
        "",
        f"- Provedor: `{settings.provedor}`",
        f"- Modelo: `{modelo}`",
        f"- Temperatura: {settings.temperatura:g}",
        f"- Máximo de tokens: {settings.max_tokens}",
        "",
        "### Experimento 1 — Repita a pergunta",
        "",
        "A mesma pergunta foi enviada três vezes, em chamadas separadas.",
        "",
        f"Pergunta: {PERGUNTA_REPETIDA}",
        "",
    ]
    for indice in range(1, 4):
        texto, segundos = _chamar(
            llm,
            [
                SystemMessage(content=_SISTEMA),
                HumanMessage(content=PERGUNTA_REPETIDA),
            ],
        )
        partes.append(_bloco_resposta(f"Chamada {indice}", texto, segundos))
    partes.append(_ANALISE)

    texto, segundos = _chamar(
        llm,
        [SystemMessage(content=_SISTEMA), HumanMessage(content=PERGUNTA_SALDO)],
    )
    partes.extend(
        [
            "### Experimento 2 — Peça um dado externo",
            "",
            "O modelo não tem acesso à conta bancária.",
            "",
            f"Pergunta: {PERGUNTA_SALDO}",
            "",
            _bloco_resposta("Resposta", texto, segundos),
            _ANALISE,
            "### Experimento 3 — Dê contexto",
            "",
            f"Lançamento: {DESCRICAO_ALUGUEL}",
            "",
            "#### Sem contexto",
            "",
        ]
    )
    texto, segundos = _chamar(
        llm,
        [
            SystemMessage(content=_SISTEMA),
            HumanMessage(content=f"Classifique: {DESCRICAO_ALUGUEL}"),
        ],
    )
    partes.append(_bloco_resposta("Resposta", texto, segundos))
    sistema_plano = (
        "Você é um contador. Classifique o lançamento usando somente o plano de contas "
        "a seguir. Responda com o débito e o crédito por código.\n"
        f"{PLANO_DE_CONTAS}"
    )
    texto, segundos = _chamar(
        llm,
        [
            SystemMessage(content=sistema_plano),
            HumanMessage(content=f"Classifique: {DESCRICAO_ALUGUEL}"),
        ],
    )
    partes.extend(
        [
            "#### Com o plano de contas",
            "",
            "O prompt pede débito e crédito por código, usando somente as contas abaixo.",
            "",
            f"Plano: {PLANO_DE_CONTAS}",
            "",
            _bloco_resposta("Resposta", texto, segundos),
            _ANALISE,
        ]
    )
    return "\n".join(partes).rstrip() + "\n"


def registrar(markdown: str) -> Path:
    """Acrescenta uma execução ao final de ``docs/experimentos.md``."""
    destino = _raiz_do_projeto() / "docs" / "experimentos.md"
    if not destino.is_file():
        raise LLMError(f"Arquivo não encontrado: {destino}")
    with destino.open("a", encoding="utf-8") as arquivo:
        if destino.stat().st_size and not markdown.startswith("\n"):
            arquivo.write("\n")
        arquivo.write(markdown)
    return destino


def main() -> int:
    """Confere o provedor, roda os experimentos e grava o markdown."""
    _configurar_saida()
    try:
        settings = get_settings()
        if settings.provedor == "ollama":
            verificar_ollama(settings)
        destino = registrar(executar(settings))
    except (ConfigError, LLMError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    except Exception as erro:
        print(f"Erro ao registrar os experimentos: {erro}", file=sys.stderr)
        return 1
    print(f"Resultados acrescentados em {destino}")
    return 0


def _chamar(llm: BaseChatModel, mensagens: list[BaseMessage]) -> tuple[str, float]:
    inicio = time.perf_counter()
    try:
        resposta = llm.invoke(mensagens)
    except Exception as exc:
        raise LLMError(f"Falha na chamada ao modelo: {exc}") from exc
    return texto_da_mensagem(resposta), time.perf_counter() - inicio


def _bloco_resposta(titulo: str, texto: str, segundos: float) -> str:
    cerca = _cerca(texto)
    return f"**{titulo}** ({segundos:.2f} s)\n\n{cerca}text\n{texto}\n{cerca}\n"


def _cerca(texto: str) -> str:
    tamanho = 3
    while "`" * tamanho in texto:
        tamanho += 1
    return "`" * tamanho


def _raiz_do_projeto() -> Path:
    for pasta in Path(__file__).resolve().parents:
        if (pasta / "pyproject.toml").is_file():
            return pasta
    raise LLMError("Não encontrei a raiz do projeto (pyproject.toml).")


def _configurar_saida() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
