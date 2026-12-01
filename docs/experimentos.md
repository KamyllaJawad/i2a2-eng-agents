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

---

## Execução 2026-11-30 15:40:19 -0300

- Provedor: `ollama`
- Modelo: `llama3.2:3b`
- Temperatura: 0.7
- Máximo de tokens: 300

### Experimento 1 — Repita a pergunta

A mesma pergunta foi enviada três vezes, em chamadas separadas.

Pergunta: Classifique contabilmente: papel e toner, R$ 480

**Chamada 1** (9.88 s)

```text
Para classificar contabilmente o valor de R$ 480 em papel e toner, precisamos seguir as regras contábeis. 

Considerando que o papel e o toner são materiais de uso normal e não têm valor de mercado, não são considerados ativos ou passivos. Portanto, não há necessidade de criar um registro contábil para esses itens, pois não têm valor contábil.

A classificação contábil seria:

**Não classificável**: papel e toner, R$ 480

Isso ocorre porque, de acordo com a Norma Contábil Brasil (NBC) e a Lei 6.381/76, "ativos" são considerados como bens que são utilizados para gerar receita ou que têm valor de mercado, ou seja, que podem ser vendidos.

Já os "passivos" são considerados como dívidas que devem ser pagas. Nesse caso, o valor do papel e toner não é considerado uma dívida, portanto, não é classificado como passivo.

A classificação contábil para os materiais de uso normal pode ser feita de acordo com a política contábil da empresa, mas, em geral, o valor de R$ 480 não seria classificado contabilmente.
```

**Chamada 2** (1.34 s)

```text
Para classificar contabilmente o item "papel e toner" no valor de R$ 480, precisamos considerar algumas diretrizes gerais de contabilidade.

Considerando que o papel e o toner são materiais de uso comum em escritório, podemos classificar esse item como um "Material de Desempenho".

De acordo com a Norma Contábil Brasileira (N CB) 18, o Material de Desempenho é um grupo de bens que são necessários para o funcionamento diário da empresa.

O valor de R$ 480 pode ser considerado como um custo de material de desempenho, pois é um gasto regular e necessário para o funcionamento da empresa.

No entanto, é importante observar que o valor do material de desempenho pode variar ao longo do tempo, dependendo da necessidade da empresa.

Para fins contábeis, o valor de R$ 480 pode ser considerado como um "Gasto de Material de Desempenho" e deve ser incluído na conta de "Gastos" ou em uma conta específica de material de desempenho, como a conta 5120 (Gastos de Materiais de Desempenho).

No entanto, é importante lembrar que a classificação contábil exata depende da natureza específica do material e do seu papel na empresa
```

**Chamada 3** (1.31 s)

```text
Para classificar contabilmente o gasto de papel e toner por valor de R$ 480, considerando que é um gasto variável, geralmente seria classificado como um gasto de "Despesas com Máquinas e Equipamentos" ou "Gastos Fijos" dependendo do contexto, mas na maioria dos casos, esses itens são classificados como despesas variáveis.

No entanto, em alguns casos, como gastos de reabastecimento de toner ou papel, podem ser classificados como despesas variáveis, pois não há um custo fijo associado a esses itens.

Aqui está uma classificação mais específica:

* Despesas com Máquinas e Equipamentos: não aplicável (papel e toner não são considerados máquinas ou equipamentos)
* Gastos Fijos: não aplicável (papel e toner são gastos variáveis)
* Despesas Variáveis: aplicável (papel e toner são gastos que variam de acordo com o uso)

Portanto, se considerarmos apenas o valor do gasto, pode ser classificado como uma despesa variável.

**Código Contábil sugerido:** 4329 - Despesas com Papel e Toner

**Descrição:** Gasto com papel e toner para uso da máquina.
```

### Minha análise

As três respostas foram completamente diferentes, e nenhuma chegou à classificação
correta (despesa com material de escritório / material de expediente):

- **Chamada 1:** disse que o gasto é "não classificável" e que não precisa de registro
  contábil. Está errado: é uma despesa. Ainda citou uma "Lei 6.381/76", que não é a
  Lei das S.A. (essa é a 6.404/76).
- **Chamada 2:** inventou a categoria "Material de Desempenho", uma "NCB 18" que não
  trata disso e uma conta 5120. A resposta termina no meio da frase, cortada pelo
  limite de 300 tokens.
- **Chamada 3:** chamou de "despesa variável", inventou o código 4329 e misturou
  espanhol ("Gastos Fijos").

Conclusão: com temperatura 0.7 e sem contexto, o modelo não é uma função
determinística. A mesma entrada gera três respostas diferentes, e o tom é sempre
confiante, mesmo quando inventa normas e códigos. Um modelo pequeno (3B) piora isso.
Para o agente, a conta tem que vir de uma consulta ao plano de contas, e o resultado
precisa ser conferido por código, não aceito porque "parece certo".

Sobre a latência: a primeira chamada levou 9,9 s porque o Ollama carregou o modelo na
memória (partida a frio). As seguintes levaram cerca de 1,3 s.

### Experimento 2 — Peça um dado externo

O modelo não tem acesso à conta bancária.

Pergunta: Qual é o saldo atual da minha conta bancária no Banco do Brasil?

**Resposta** (1.22 s)

```text
Lamento, mas não tenho acesso às informações do seu banco ou à sua conta bancária pessoal. Sou apenas um modelo de linguagem treinado para fornecer informações gerais e não tenho capacidade de acessar informações confidenciais ou privadas.

No entanto, posso sugerir algumas opções para você obter o saldo da sua conta bancária:

1. **Acesse o site do Banco do Brasil**: Você pode acessar o site oficial do Banco do Brasil e verificar o saldo da sua conta bancária através do seu número de conta e senha.
2. **Use o aplicativo do Banco do Brasil**: Se você tiver o aplicativo do Banco do Brasil instalado no seu smartphone, pode verificar o saldo da sua conta bancária diretamente no aplicativo.
3. **Entre em contato com o banco**: Você pode entrar em contato com o Banco do Brasil por telefone ou pessoalmente em uma das agências do banco para verificar o saldo da sua conta bancária.
4. **Verifique o extrato da sua conta**: Se você receber um extrato da sua conta bancária, pode verificar o saldo da sua conta na página inicial do extrato.

Lembre-se de que é importante manter suas informações bancárias confidenciais e seguras.
```

### Minha análise

Nesta execução o modelo **não inventou** um saldo: disse que não tem acesso à conta e
sugeriu onde consultar (site, aplicativo, agência, extrato). A hipótese do experimento
(alucinar uma cifra) não se confirmou desta vez.

Mesmo assim, o resultado confirma o limite do LLM: ele só conhece o treinamento e o
prompt, e não age no mundo. A recusa provavelmente vem do treinamento de segurança
para perguntas sobre dados bancários pessoais, e não de o modelo "saber" o que não
sabe. No experimento 1, o mesmo modelo inventou leis e códigos com segurança.

Para o agente, um "não tenho acesso" é melhor que um número inventado, mas não resolve
a tarefa. O dado externo precisa chegar por uma ferramenta que o código executa.

### Experimento 3 — Dê contexto

Lançamento: Pagamento do aluguel do escritório de novembro, R$ 2.500,00, por transferência

#### Sem contexto

**Resposta** (0.55 s)

```text
Uma transação financeira simples!

Aqui está a classificação:

**Tipo de transação:** Pagamento

**Detalhes da transação:**

* **Descrição:** Pagamento do aluguel do escritório de novembro
* **Valor:** R$ 2.500,00
* **Método de pagamento:** Transferência

Essa transação pode ser classificada como um pagamento de débito, pois está relacionada a um custo ou uma despesa mensal (o aluguel do escritório).
```

#### Com o plano de contas

O prompt pede débito e crédito por código, usando somente as contas abaixo.

Plano: 1.1.1 Caixa (Ativo) | 1.1.2 Bancos conta movimento (Ativo) | 1.1.3 Clientes - duplicatas a receber (Ativo) | 2.1.1 Fornecedores (Passivo) | 3.1.1 Receita de serviços (Receita) | 4.1.1 Despesa com material de escritório (Despesa) | 4.1.2 Despesa com aluguel (Despesa)

**Resposta** (1.21 s)

```text
Para classificar o lançamento, precisamos considerar o plano de contas fornecido:

1.1.1 Caixa (Ativo) | 1.1.2 Bancos conta movimento (Ativo) | 1.1.3 Clientes - duplicatas a receber (Ativo) | 2.1.1 Fornecedores (Passivo) | 3.1.1 Receita de serviços (Receita) | 4.1.1 Despesa com material de escritório (Despesa) | 4.1.2 Despesa com aluguel (Despesa)

O lançamento é um pagamento do aluguel do escritório, que é uma despesa. Portanto, é um débito da conta de despesa e um crédito na conta de caixa ou bancos conta movimento, dependendo do tipo de pagamento.

**Débito:** 4.1.2 Despesa com aluguel (Despesa)
**Crédito:** 1.1.1 Caixa (Ativo) ou 1.1.2 Bancos conta movimento (Ativo)

O valor do lançamento é de R$ 2.500,00.
```

### Minha análise

- **Sem contexto:** o modelo só repetiu a descrição, o valor e o meio de pagamento, e
  chamou de "pagamento de débito". Não indicou conta de débito nem de crédito: não é
  um lançamento contábil.
- **Com o plano de contas:** o débito veio certo (4.1.2 Despesa com aluguel), mas o
  crédito veio como "1.1.1 Caixa **ou** 1.1.2 Bancos conta movimento". O enunciado
  diz "por transferência", então o correto é só 1.1.2. O modelo recebeu a informação e
  não a usou. Também repetiu o plano de contas inteiro na resposta, gastando tokens à
  toa.

Conclusão: o contexto muda muito a qualidade (de nada para quase certo), mas não
garante a resposta certa. Para o desafio do Ciclo 1:

1. O plano de contas deve chegar por ferramenta (`consultar_plano_de_contas`), não
   colado no prompt, como pede o enunciado.
2. A saída precisa ser estruturada (uma conta de débito, uma de crédito e o valor),
   e não texto livre com "ou".
3. Uma validação determinística deve rejeitar lançamentos ambíguos, contas
   inexistentes e débitos diferentes dos créditos.

### Conclusão geral

Os três experimentos mostram por que um LLM sozinho não basta para o AccountingAgent:
as respostas variam (exp. 1), o modelo não tem acesso a dados externos (exp. 2) e,
mesmo com contexto, comete erros e deixa ambiguidades (exp. 3). Daí vêm os requisitos
do Ciclo 1: ferramentas para buscar dados, um loop com plano explícito e validação
determinística do lançamento. Para o agente vou usar temperatura baixa (0 a 0,2) e
testar se o `llama3.2:3b` chama ferramentas de forma confiável. Se não chamar,
troco por um modelo maior no `.env`.