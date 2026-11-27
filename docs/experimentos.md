# Experimentos da Aula 1

Estes três experimentos observam um modelo de linguagem antes de existir agente,
ferramenta ou memória. Cada execução de `python -m accounting_agent.experimentos`
acrescenta um registro abaixo, com data e hora, provedor, modelo, temperatura e as
respostas brutas (blocos `<think>` removidos). O tempo de cada chamada também entra
no registro: com modelo local, a latência faz parte do dado. A seção **Minha análise**
fica em branco de propósito, para a conclusão ser escrita à mão.

## Objetivo

1. **Variabilidade probabilística.** A mesma pergunta, repetida em chamadas separadas,
   pode gerar respostas diferentes. O modelo não é uma função determinística.
2. **Alucinação com dado externo.** Sem acesso à conta bancária, o modelo não tem como
   saber o saldo. Uma cifra dita com segurança, nesse caso, é invenção.
3. **Efeito do contexto.** O mesmo pagamento de aluguel é classificado sem e com um
   plano de contas. O contexto é o que permite responder débito e crédito por código.

## Ambiente

- Provedor local: Ollama, na URL definida por `OLLAMA_BASE_URL` (em geral
  `http://localhost:11434`).
- Modelo, temperatura e limite de tokens vêm do arquivo `.env`.
- Nada é consultado fora da máquina: não há API de banco, ferramenta nem retrieval.

## Resultados
