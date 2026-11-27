# AccountingAgent

Agente contábil do curso **Engenharia de Agentes em Produção** (I2A2).

O AccountingAgent vai ajudar a classificar lançamentos contábeis. Nesta primeira aula
a fundação do projeto fica pronta e o código faz a primeira chamada a um modelo de
linguagem rodando **localmente, via Ollama**. Ainda não há laço de agente, ferramentas
nem memória: as pastas `agents`, `tools` e `skills` existem para os ciclos seguintes.

## Pré-requisitos

- Python 3.12 ou superior
- [uv](https://docs.astral.sh/uv/)
- Git
- [Ollama](https://ollama.com/) em execução, com um modelo que suporte tools já baixado.
  O padrão deste repositório é `llama3.2:3b` (o Ollama lista a capacidade `tools`,
  exigida no próximo desafio do curso).

## Setup

```bash
git clone https://github.com/<seu-usuario>/accounting-agent.git
cd accounting-agent
uv sync
cp .env.example .env
ollama pull llama3.2:3b
```

No PowerShell, a cópia do ambiente é `Copy-Item .env.example .env`.

O arquivo `.env` fica de fora do Git. É nele que moram provedor, URL, modelo,
temperatura e chave. Nada disso fica espalhado pelo código.

Para o notebook enxergar o ambiente virtual:

```bash
uv run python -m ipykernel install --user --name accounting-agent --display-name "Python (accounting-agent)"
```

## Como rodar

Primeira classificação (a chain da aula: "Você é um contador" + a descrição):

```bash
uv run python -m accounting_agent.hello_llm
uv run python -m accounting_agent.hello_llm "energia elétrica, R$ 320"
```

Os três experimentos da aula acrescentam um registro em `docs/experimentos.md`,
com o tempo de cada chamada. A seção "Minha análise" fica com um TODO para a
conclusão ser escrita à mão:

```bash
uv run python -m accounting_agent.experimentos
```

Testes e lint, sem chamar o modelo e sem falar com o Ollama:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Notebook da aula: abra `notebooks/aula01_primeira_chamada_ollama.ipynb` e selecione
o kernel do `.venv` (**Python (accounting-agent)**). O notebook original do curso
está em `notebooks/`, sem alteração de conteúdo.

## Trocar para a OpenAI

No `.env`:

```text
LLM_PROVIDER=openai
OPENAI_API_KEY=sua-chave
OPENAI_MODEL=gpt-6-luna
```

Instale o extra e rode de novo. Sem o pacote, o cliente avisa para executar o comando abaixo:

```bash
uv sync --extra openai
```

`LLM_PROVIDER=openai` com `OPENAI_API_KEY` vazia falha na hora, com um erro pedindo
para preencher o `.env`.

## Estrutura

```text
accounting-agent/
├── pyproject.toml          # projeto uv, dependências, ruff e pytest
├── README.md               # este arquivo
├── LICENSE                 # MIT, 2026, Kamylla
├── .gitignore              # Python, .env, caches e checkpoints
├── .env.example            # modelo de configuração, sem segredos
├── notebooks/              # aula 1 local e o notebook original do curso
├── src/accounting_agent/   # pacote importável
│   ├── config.py           # Settings a partir do .env
│   ├── llm/                # fábrica do chat model (Ollama ou OpenAI)
│   ├── agents/             # reservado para o laço do agente
│   ├── tools/              # reservado para ferramentas
│   ├── skills/             # reservado para skills
│   ├── hello_llm.py        # primeira classificação, executável como módulo
│   └── experimentos.py     # três experimentos da aula, grava em docs/
├── tests/                  # config e cliente, sem rede
└── docs/experimentos.md    # objetivo dos experimentos e os registros
```

## Roadmap

1. **Fundamentos** — estrutura do projeto, configuração e a primeira chamada local (esta aula).
2. **Tools, skills e contexto** — o modelo passa a usar ferramentas e contexto contábil.
3. **Memória e RAG** — o agente lembra e consulta uma base.
4. **Multiagentes** — mais de um agente colaborando na classificação.
5. **Harness, segurança e avaliação** — controle, limites e como medir a qualidade.
6. **Produção, API e Demo Day** — serviço publicável e a demonstração final.

## Licença

MIT. Copyright (c) 2026 Kamylla. O texto completo está em [LICENSE](LICENSE).
