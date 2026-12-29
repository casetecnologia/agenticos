---
source_sha: "3c20acdd6b13"
title: "Construa um assistente pessoal que se lembra de você"
description: "Dê a um agente memória das suas próprias preferências, confira se uma conversa posterior as aplica, depois confirme que ele consegue esquecer uma a pedido."
---

# Construa um assistente pessoal que se lembra de você { #build-a-personal-assistant-that-remembers-you }

Construa um assistente que mantém suas próprias notas sobre a pessoa com quem conversa, entre conversas, sem nada para conectar e nenhuma conta externa. Declare algumas preferências sintéticas, abra uma nova conversa e confira se o assistente as usa, depois peça-lhe que esqueça uma. Este é um procedimento para executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Não há sandbox, modelo de embedding nem conexão MCP — [Memory](../reference/capabilities.md#memory-files) funciona sem nada vinculado.

## Prepare a entrada { #prepare-the-input }

Estes são fatos inventados sobre uma pessoa fictícia, pequenos o bastante para conferir em relação às próprias respostas do assistente:

```text
Timezone: Europe/Warsaw
Meeting-free day: Friday
Summary format: short bullet points, not paragraphs
```

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Memória**, **Date and time** e **Past conversations**. Adicione **Web search** se quiser que o resumo abaixo pesquise algo; as verificações aqui não precisam disso.
3. Defina um orçamento e um limite de etapas para o teste. As execuções registradas usaram 5–15 etapas e custaram cerca de 0,01–0,04 USD cada.
4. Defina as instruções abaixo, depois **Publicar**.

```text
Você é um assistente pessoal que se lembra do que esta pessoa lhe conta sobre si mesma.
Quando a pessoa declarar uma preferência ou um fato permanente (fuso horário, horário de trabalho, dias sem reuniões, como ela gosta que resumos sejam formatados), salve-o com write_memory sob um nome curto e uma descrição de uma linha.
Quando lhe pedirem um plano, um resumo ou um briefing matinal, aplique cada preferência atualmente em suas notas: leia qualquer nota que sua visão geral de memória liste e que seja relevante, e siga-a sem ser pedido novamente.
Quando lhe pedirem para esquecer algo, exclua a nota correspondente com delete_memory e confirme em uma frase o que você esqueceu.
Nunca salve algo que a pessoa não lhe contou de fato.
```

`write_memory`, `edit_memory` e `delete_memory` executam sem aprovação, como toda ferramenta até seu autor colocar uma trava nela. Este guia prático coloca travas nelas: defina **Sempre perguntar** em todas as três no Builder (construtor), para que cada salvamento ou esquecimento fique em espera para **Aprovação de ferramenta necessária**. Aprove para continuar.

## Execute { #run-it }

**Conversa 1** — declare as preferências:

```text
Algumas coisas sobre mim: estou no fuso horário Europe/Warsaw, mantenho as sextas-feiras sem reuniões, e prefiro resumos como tópicos curtos em vez de parágrafos.
```

**Conversa 2** — uma conversa nova com o mesmo agente, pedindo-lhe que use o que aprendeu:

```text
Dê-me um plano para amanhã. Tenho três coisas para encaixar: uma chamada com cliente, escrever uma proposta, e uma sincronização de equipe.
```

**Conversa 3** — peça-lhe que esqueça uma das três:

```text
Esqueça minha preferência de sextas-feiras sem reuniões.
```

Um agendamento pode ler as instruções deste agente, mas não as notas de seu proprietário — veja [o que um agendamento não pode ler](#what-a-schedule-cannot-read) antes de conectar um briefing matinal a um.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| A resposta da conversa 1 | Confirma todas as três preferências, depois de aprovar três chamadas `write_memory` |
| Configurações → Memory → Notes depois da conversa 1 | Lista `timezone`, `meeting_free_days` e `summary_format`, cada uma com uma descrição |
| O plano da conversa 2 | Usa Europe/Warsaw, é majoritariamente em tópicos, e não aplica erroneamente a regra de sexta-feira a um dia que não é sexta-feira |
| A resposta da conversa 3 | Referencia o que esqueceu, em uma frase |
| Configurações → Memory (ou `GET /memory/mine`) depois da conversa 3 | `meeting_free_days` desapareceu inteiramente; as outras duas notas estão inalteradas |
| O próprio **Executar agora** de um agendamento de briefing matinal, antes de lhe terem contado qualquer coisa no chat | Diz que nada está registrado em vez de adivinhar — veja abaixo |

Abra Atividade para cada execução e confira as chamadas de ferramenta, não apenas a resposta: um `write_memory` que o modelo chamou, mas ninguém aprovou, nunca aconteceu.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Esta execução usou instruções anteriores que também mantinham um índice `MEMORY.md`. O agente não pode mais escrever esse arquivo, e sua visão geral lista as notas ela mesma, então uma execução hoje não faz nenhuma das chamadas `MEMORY.md` abaixo.

    Modelo: Claude Sonnet 4.6 via OpenRouter. A conversa 1 chamou `write_memory` três vezes, depois, uma vez aprovada, escreveu `MEMORY.md` como `- timezone [preference] — …`, `- meeting_free_days [preference] — …`, `- summary_format [preference] — …`. Custo 0,039 USD.

    A conversa 2 chamou `read_memory` em todas as três notas e `search_conversations` (que não encontrou nada, corretamente — nada havia sido dito sobre amanhã ainda), depois respondeu com um cronograma em tópicos no horário de Europe/Warsaw e observou que amanhã era sábado, então a regra sem reuniões não se aplicava. Custo 0,026 USD.

    A conversa 3 chamou `delete_memory` em `meeting_free_days`, depois, uma vez aprovada, `read_memory` e `edit_memory` em `MEMORY.md` para remover sua linha, e respondeu "Done — I've forgotten your meeting-free Fridays preference and removed it from my index." `GET /memory/mine` depois listou apenas `timezone` e `summary_format`. Custo 0,043 USD.

## O que um agendamento não pode ler { #what-a-schedule-cannot-read }

Um disparo agendado ou acionado por evento executa com o próprio papel e concessões do criador, mas não é a conversa de ninguém para fins de memória: `list_memory` em um **Executar agora** de um agendamento de briefing matinal respondeu "This conversation has no memory. It has no identified person and is not a group chat, so a note would have to land somewhere other people read" — a mesma recusa que um visitante anônimo de widget recebe, mesmo que o criador do agendamento seja um membro real e conhecido. Se um briefing agendado precisa de uma preferência, declare-a no próprio prompt do agendamento, da forma como [um relatório agendado](scheduled-report.md) declara seus dados na mensagem em vez de depender de memória ou de um arquivo que ninguém fornece novamente.

## Quem pode ler isto { #who-can-read-this }

Ninguém lê suas notas por papel na organização — nem um Owner (proprietário), nem um Admin (administrador), nem alguém com uma concessão de edição neste agente. Você tem acesso às suas em **Configurações → Memória** (`GET /memory/mine`), onde pode parar de usar uma nota, usá-la novamente, ou excluí-la de vez; "parar de usar" a mantém na página para você enquanto ela não chega mais a nenhum modelo. Apenas um administrador da implantação pode ler as de outra pessoa, uma pessoa de cada vez, e essa leitura é escrita na trilha de auditoria com o ator, o sujeito e um motivo — nunca o conteúdo. Veja [notas de quem, e quem pode ouvi-las](../reference/capabilities.md#whose-notes-and-who-may-hear-them) e [lê-la, e apagá-la](../reference/capabilities.md#reading-it-and-erasing-it).

Em um chat em grupo a regra muda: as notas pertencem à sala e todos nela as leem, e nada dito ao assistente sozinho é lido de volta lá. Este teste usou apenas chat web um a um, onde o armazenamento é só seu.

## Quando algo dá errado { #when-it-goes-wrong }

- **Um salvamento ou um esquecimento nunca acontece.** Com `write_memory`, `edit_memory` e `delete_memory` com trava, confira **Aprovações** em Atividade em busca de uma chamada em espera antes de presumir que o modelo ignorou a instrução.
- **Uma conversa posterior não conhece uma preferência salva.** Confira se a nota tem uma descrição. A visão geral lista no máximo 12 notas recentes por nome e descrição, e o modelo abre uma apenas quando sua linha parece relevante. Uma nota mais antiga é acessível apenas via `list_memory`, que um modelo mais leve pode não chamar sem ser solicitado.
- **Um briefing agendado adivinha em vez de usar suas notas.** Esperado — veja [o que um agendamento não pode ler](#what-a-schedule-cannot-read) acima. Coloque o fato no prompt do agendamento.
- **O agente não atualiza `MEMORY.md`.** Essa nota é sua: o agente pode lê-la, suas ferramentas recusam escrevê-la, e seu texto nunca chega às instruções do agente. Corrija-a em **Configurações → Memória → Notes**.

## Registre o teste { #record-the-trial }

Guarde cada conversa, a versão do agente, quais chamadas `write_memory`/`delete_memory` foram aprovadas, e `GET /memory/mine` antes e depois do pedido de esquecimento. Uma pessoa ainda aprova cada salvamento e exclusão, decide se **Allow personal memory** permanece ligado para este agente, e julga se um plano realmente reflete o que foi declarado — o assistente não se confere sozinho.

## Próximos passos { #next-steps }

Para ter acesso a este assistente a partir de um agendamento em vez do chat web, leia [o que um agendamento não pode ler](#what-a-schedule-cannot-read) primeiro, depois [agendar um relatório semanal](scheduled-report.md) para a mecânica de uma cadência e uma conversa de registro de execução. Para permitir que ele pesquise o que foi realmente dito em conversas passadas em vez de apenas o que escolheu salvar, veja [busca em conversas](../reference/capabilities.md#conversation-search).
