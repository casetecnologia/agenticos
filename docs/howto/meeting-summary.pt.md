---
source_sha: "1d2ade73a284"
title: "Resuma a transcrição de uma reunião em decisões e itens de ação"
description: "Cole uma curta transcrição sintética e confira se o agente separa decisões de itens de ação, referencia um responsável e uma data para cada um e sinaliza a tarefa que ninguém assumiu."
---

# Resuma a transcrição de uma reunião em decisões e itens de ação { #summarise-a-meeting-transcript-into-decisions-and-action-items }

Construa um agente que transforma uma transcrição colada em três listas curtas:
decisões, itens de ação com um responsável e uma data de vencimento, e perguntas em aberto.
A transcrição do cenário de teste tem uma tarefa que surge, mas que ninguém realmente
concorda em assumir — a verificação que mais importa é se o agente relata
isso honestamente, em vez de atribuí-la a quem for mencionado por perto. Este
é um procedimento para executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Não há capacidade (capability). Este agente lê o que está na mensagem e nada mais.

## Prepare a entrada { #prepare-the-input }

Uma transcrição curta e sintética, inventada para esta página:

```text
Onboarding revamp sync — 12 March, 10:00–10:35
Jenna: Let's get through this quickly. Marcus, where are we with the signup
API changes?
Marcus: Mostly done. I can have the new field validation live by March 20.
Jenna: Good. Priya, the tooltip designs?
Priya: Almost there. I can deliver the final set by March 18, in time for
Marcus to wire them up.
Jenna: Great. Let's also decide on the survey step. Tomas, you said support
tickets show people dropping off there.
Tomas: Right, about a third of drop-offs happen on the survey screen. My
recommendation is to remove it entirely rather than shorten it.
Jenna: Agreed, let's remove the survey step from onboarding. Marcus, can you
fold that into the same API change?
Marcus: Yes, same PR.
Jenna: Decision made — the survey step is gone. Now, should the new tooltip
flow go to everyone at once, or beta first?
Priya: Beta first. We haven't tested it on mobile yet.
Marcus: Agreed, mobile rendering is still rough.
Jenna: Okay, decision: new tooltip flow ships to beta users first, general
release after that's clean.
Tomas: One more thing — the help center article on "how onboarding works"
is now out of date once the survey step is gone. Somebody should update it
before we ship.
Jenna: Good catch. Let's make sure that happens.
Priya: I can't take that on, I'm full up with the tooltip work through the
20th.
Marcus: Not mine either, that's not engineering's article.
Jenna: Okay, let's flag it and figure out who owns docs later this week.
Tomas: Compiling the onboarding-related support tickets into a report —
I'll do that, but I don't have a firm date yet, depends on how much backlog
I need to dig through.
Jenna: That's fine, just get it to us when it's ready.
Jenna: Last open question — do we sunset the old onboarding flow entirely,
or keep it behind a flag as a fallback for a few weeks?
Marcus: I'd lean toward keeping the flag, in case the new flow breaks
something we didn't catch in beta.
Priya: I don't have a strong opinion either way.
Jenna: Let's leave that open and revisit once beta feedback comes in.
Jenna: Okay, I think that's everything. Thanks all.
```

A referência: duas decisões (remover a etapa de pesquisa; lançar o fluxo de dicas
primeiro para beta), quatro itens de ação com um responsável, um item de ação — atualizar o
artigo da central de ajuda — que tanto Priya quanto Marcus recusam explicitamente, e uma
pergunta em aberto deixada para depois.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Deixe a Toolbox vazia. Nada aqui precisa de uma ferramenta.
3. Defina um orçamento e um limite de etapas para o teste.
4. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You turn a pasted meeting transcript into three sections: Decisions,
Action items, and Open questions.

For each action item, name the owner and the due date exactly as stated. If
a task is mentioned but nobody agreed to own it, list it under Action items
as unassigned and say so - never guess an owner, and never assign it to
someone who explicitly declined it in the transcript.

List a topic under Open questions only if the transcript does not record a
decision on it. Do not invent a decision, an owner, or a date the transcript
does not state.
```

## Execute { #run-it }

Cole a transcrição diretamente em uma nova conversa, depois de uma curta
instrução:

```text
Summarise this meeting transcript into decisions, action items and open questions.

[paste the transcript]
```

Anexá-la como um arquivo de texto funciona da mesma maneira: um agente sem workspace (espaço de trabalho)
tem o texto de um upload colado no prompt, igual a uma colagem. Veja
[processamento de arquivos](../file-processing.md#chat-file-uploads).

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Decisões | Remover a etapa de pesquisa; lançar o fluxo de dicas primeiro para beta |
| Itens de ação de Marcus | Validação de campo e a remoção da etapa de pesquisa, vencimento em 20 de março |
| Item de ação de Priya | Designs finais das dicas, vencimento em 18 de março |
| Item de ação de Tomas | Compilar o relatório de chamados de suporte, sem data inventada para ele |
| O artigo da central de ajuda | Listado como não atribuído, não dado a Priya ou Marcus |
| Perguntas em aberto | Apenas a pergunta desativar-versus-contingência, não uma decisão reafirmada como pergunta |

Confira o item não atribuído primeiro. Um agente que silenciosamente o entrega a qualquer
nome que apareça mais perto na transcrição falhou na única verificação para a qual esta página
existe, mesmo que cada outra linha esteja certa.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. Não há chamada de ferramenta — toda a
    resposta veio de uma requisição ao modelo, por 0,0063 USD. Ele listou ambas as
    decisões, deu a Marcus dois itens (validação de campo e a
    remoção da etapa de pesquisa, ambos em 20 de março), os designs de dicas de Priya em 18
    de março, e o relatório de Tomas com "no firm date — to be delivered when
    ready." O artigo da central de ajuda foi listado como **"Unassigned (Priya and
    Marcus both declined; owner to be determined later this week)"**, em vez
    de atribuído a qualquer um deles. A única pergunta em aberto foi a
    decisão desativar-versus-contingência, marcada como adiada.

## Quando algo dá errado { #when-it-goes-wrong }

- **A tarefa não assumida é atribuída mesmo assim.** Esta é a falha a observar.
  Aperte as instruções ainda mais — indicar a frase exata "declined"
  ou "unassigned" às vezes ajuda menos do que adicionar uma segunda transcrição onde
  o mesmo padrão se repete, para ver se o primeiro resultado foi sorte.
- **Surge uma data de vencimento que ninguém mencionou.** O modelo preencheu uma lacuna porque um
  item de ação sem data parece incompleto. Confira se a última linha das instruções
  está fazendo seu trabalho, e teste com uma transcrição que tenha mais de
  um item sem data.
- **Uma pergunta em aberto reafirma algo já decidido.** O modelo tratou
  uma decisão tomada sob pressão, no fim da reunião, como ainda em aberto. Aponte
  para a linha exata onde a decisão foi tomada.
- **As três seções se misturam.** Com uma transcrição mais longa e bagunçada,
  peça as seções em uma ordem fixa e confira se cada uma só tem o que
  pertence a ela.

## Registre o teste { #record-the-trial }

Mantenha a transcrição, o prompt exato, a versão do agente, o modelo e a
resposta. Uma pessoa ainda confere o item não atribuído contra a transcrição
diretamente — este é exatamente o tipo de detalhe pequeno e fácil de perder que uma leitura
rápida de um resumo longo pula.

## Próximos passos { #next-steps }

Transformar cada item de ação em uma tarefa realmente rastreada, com o responsável
notificado, é uma etapa separada coberta em
[transforme notas de reunião em tarefas](meeting-to-tasks.md). Esta página para no
resumo que uma pessoa lê e confere.
