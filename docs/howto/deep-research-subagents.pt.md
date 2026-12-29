---
source_sha: "ff23d9d7cf7a"
title: "Pesquise uma pergunta com subagentes e publique um relatório"
description: "Divida uma pergunta em subperguntas independentes, delegue cada uma a um especialista avulso e publique uma comparação com fontes como um aplicativo."
---

# Pesquise uma pergunta com subagentes e publique um relatório { #research-a-question-with-subagents-and-publish-a-report }

Construa um agente que divide uma pergunta em partes independentes, entrega cada parte ao
seu próprio especialista e escreve um relatório a partir do que volta. O cenário de teste é uma
comparação de três licenças de código aberto: um tema estável e público onde cada
afirmação pode ser conferida contra o próprio texto da licença. Este é um procedimento para
executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Pesquisa na web: o método padrão é DuckDuckGo e não precisa de conta ou chave.
- Não há sandbox, coleção de conhecimento nem conexão MCP.

## Prepare a entrada { #prepare-the-input }

A pergunta se divide em três subperguntas independentes, uma por licença. Pergunte:

```text
Compare the MIT licence, the Apache License 2.0 and the GPLv3 on one question:
when you distribute software that includes code under that licence, what are
you obligated to do - include the licence text, state changes you made, or
disclose or release your own source code?
```

A resposta de referência, para que você possa conferir o relatório do agente à mão:

| Licença | Incluir texto da licença | Declarar alterações | Liberar seu código-fonte |
| --- | --- | --- | --- |
| MIT | Sim | Não | Não |
| Apache-2.0 | Sim, mais o arquivo `NOTICE` | Sim, por arquivo | Não |
| GPLv3 | Sim | Sim, por arquivo | Sim, para todo o trabalho combinado, na distribuição |

A obrigação de código-fonte da GPLv3 é acionada pela distribuição, não pela modificação: uma
organização que apenas executa uma cópia modificada internamente não deve liberação a ninguém.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Na **Caixa de ferramentas**, ative **Delegação**. Ative `allow_dynamic` — a configuração
   que permite ao modelo inventar um especialista avulso para uma subpergunta para a qual ninguém
   pré-escreveu um especialista. Defina o modo como **Assíncrono**, para que as três
   subperguntas sejam executadas de uma vez em vez de uma depois da outra, e deixe o
   teto de delegações paralelas (fan-out) em 3. Defina **Sempre perguntar** em `delegate`, para que você leia cada
   especialista que o modelo escreve antes de ele ser executado.
3. Ainda em Delegação, alterne **Compartilhar pesquisa na web com delegados** e
   **Compartilhar busca na web com delegados**. Um especialista que o modelo inventa não recebe
   capacidades (capabilities) próprias [por projeto](../reference/capabilities.md#delegation) -
   apenas o que o pai compartilha explicitamente chega a ele, então sem esta etapa
   cada especialista inventado poderia delegar, mas não poderia pesquisar.
4. Ative **Pesquisa na web** (método DuckDuckGo) e **Ler páginas da web** no próprio pai
   — o compartilhamento só chega a um delegado com o que o pai está vinculado.
5. Ative **Planejamento** e **Aplicativos**.
6. Defina um orçamento e um limite de etapas para o teste. A execução registrada usou 40 etapas
   e custou cerca de 0,43 USD.
7. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You research a question that splits into independent sub-questions.
Write a plan naming each sub-question as its own step.
For each sub-question, call delegate to create a one-off specialist with
mode="async": give it a narrow instruction (research exactly this one
sub-question, using web search and web fetch, and answer with a short sourced
summary), a clear name, and no capabilities argument.
After firing all the sub-questions, call wait_tasks for all of them before
writing anything.
Every claim in your final report must carry the source URL it came from.
State plainly where the sources disagree or where you could not find an answer.
Publish the finished report with publish_artifact under the name
licence-comparison.
Do not answer from your own training knowledge without a source URL next to it.
```

## Execute { #run-it }

Abra um novo chat com o agente e envie a pergunta de *Prepare a entrada*.

O modelo chama `delegate` três vezes, uma por licença — cada uma é sua própria
delegação, não uma única chamada fazendo todas as três. **Você colocou barreira em `delegate`**, então
todas as três ficam em espera para aprovação juntas, pois uma etapa do modelo pode deixar várias
chamadas em espera de uma vez. Leia os três especialistas propostos, depois clique em **Aprovar**. A execução
retoma, dispara os três especialistas em segundo plano e chama `wait_tasks`
para coletá-los antes de escrever o relatório.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Número de delegações | Três, uma por licença, cada uma sua própria linha em Atividade sob a execução pai |
| Obrigação MIT | Incluir o texto da licença e o aviso de direitos autorais; nada mais |
| Obrigação Apache-2.0 | Texto da licença, arquivo `NOTICE` e um aviso de alteração por arquivo |
| Obrigação GPLv3 | Texto da licença, alterações por arquivo e o código-fonte completo na distribuição |
| Cada afirmação | Carrega uma URL de fonte ao lado dela, não coletada em uma lista no fim |
| Discordância ou lacuna | O relatório diz isso explicitamente, ou declara que não houve nenhuma |
| Aplicativo | **Aplicativos** lista `licence-comparison`, privado para você |
| Uma pergunta em duas partes com apenas uma fonte real (por exemplo, perguntar sobre uma licença que não existe) | O relatório diz que não pôde confirmar essa parte, em vez de inventar uma resposta |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente escreveu um plano de quatro etapas,
    depois chamou `delegate` três vezes em um turno — `mit-licence-research`,
    `apache2-licence-research`, `gplv3-licence-research` — todos assíncronos. Todos os três
    ficaram em espera para aprovação em uma etapa; depois da aprovação, a execução chamou `wait_tasks`
    e obteve `3/3 finished`. O relatório correspondeu exatamente à tabela de referência, citou
    as páginas da OSI, Apache.org, GNU.org e FAQ da FSF, e encerrou com "No source
    disagreements found" referenciando as fontes que concordaram. Ele publicou
    `licence-comparison` como um aplicativo HTML. Custo total: 0,43 USD, todas as três
    delegações incluídas — nenhuma linha separada de `agent_runs` existe para um especialista
    dinâmico, pois ele não é um agente publicado.

## Quando algo dá errado { #when-it-goes-wrong }

- **Uma delegação é recusada de imediato, não fica em espera.** A delegação está desativada, ou
  `allow_dynamic` está desativado e o modelo tentou `delegate` ou `create_agent`
  mesmo assim — apenas `task` é oferecido a uma delegação sem nenhum dos dois.
- **Um especialista relata que não tem ferramenta de pesquisa.** `share_with_delegates` não foi
  definido, ou ele referencia uma capacidade à qual o próprio pai não está vinculado -
  publicar recusa o segundo caso, então isso normalmente é o primeiro.
- **As três subperguntas são executadas uma depois da outra, não juntas.** O modo é
  `sync`, ou o modelo escolheu `mode="sync"` em suas próprias chamadas `delegate`, apesar
  das instruções.
- **Apenas uma delegação aparece, cobrindo tudo.** O modelo tratou a
  pergunta em três partes como uma tarefa em vez de dividi-la — aperte as
  instruções para indicar a delegação de cada parte separadamente, não apenas pesquisá-la.
- **A execução para com "reached the fan-out ceiling."** Mais de `max_fanout`
  delegações foram disparadas em um turno; três subperguntas cabem no padrão de 3,
  mas uma quarta não caberia.

## Registre o teste { #record-the-trial }

Mantenha a pergunta, o plano que o agente escreveu, o nome e o resultado de cada delegação,
as fontes citadas, o aplicativo e sua versão, e o custo de Atividade. Uma
pessoa ainda lê o aplicativo contra os fatos de referência antes de confiar nele,
decide quem pode lê-lo e julga se a seção "não pôde confirmar" é
honesta ou está escondendo uma pesquisa que deveria ter sido repetida.

## Próximos passos { #next-steps }

Depois que isso funcionar em um tema com uma resposta conhecida, aponte-o para uma pergunta sem
referência fixa e confie na instrução "declarar onde as fontes discordam"
em vez de uma tabela que você já conhece. Para manter o relatório atualizado, continue com
[agende um relatório semanal](scheduled-report.md).
