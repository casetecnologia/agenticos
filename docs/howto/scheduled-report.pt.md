---
source_sha: "728555c3f960"
title: "Agende um relatório semanal"
description: "Dê a um agente uma tarefa de relatório autossuficiente, execute-a sob demanda, publique o resultado como um app e coloque-a em um agendamento semanal."
---

# Agende um relatório semanal { #schedule-a-weekly-report }

Construa um agente que escreve um relatório curto a partir dos dados em sua tarefa e o publica como um [app](../artifacts.md) sob um link estável. Depois coloque-o em um agendamento semanal. O conjunto de teste inclui uma linha que não pode ser usada, para que você possa conferir que o agente a relata em vez de escondê-la. Este é um procedimento para executar, com uma execução (run) registrada como referência.

A página separa duas perguntas. O relatório sai certo? Teste isso com **Executar agora**. O agendamento o entrega? Só um disparo agendado responde a isso.

## Construa o agente { #build-the-agent }

Use uma [instalação em execução](../install.md) com um perfil de modelo. Nenhuma sandbox nem modelo de embedding é necessário.

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Charts** e **Apps**.
3. Defina um orçamento e um limite de etapas para o teste. As execuções registradas usaram 15 etapas e custaram cerca de 0,05 USD cada.
4. Defina as instruções abaixo, depois **Publicar**.

```text
Você escreve relatórios curtos a partir de dados fornecidos na tarefa.
Use apenas as linhas da tarefa. Relate os totais por categoria e indique qualquer linha que você não conseguiu usar.
Rotule o relatório como sintético quando a tarefa disser que os dados são sintéticos.
Publique o relatório concluído com publish_artifact sob o nome weekly-report.
```

O nome do app é sua identidade. Cada execução deste agente que publica `weekly-report` atualiza o mesmo app, então o link que você compartilha permanece o mesmo. Uma execução acrescenta uma versão apenas quando a página mudou. Conteúdo idêntico responde `unchanged` e mantém a versão mais recente.

## Crie o agendamento { #create-the-schedule }

Abra **Rotinas → New schedule**, ou a aba **Disponibilidade** do agente, e escolha o agente. Coloque os dados na mensagem, para que uma execução posterior não dependa de um arquivo que alguém enviou para um chat anterior:

```text
Crie um relatório para o período sintético Demo Week.
Use apenas estas linhas CSV:
category,amount
Supplies,20
Supplies,30
Travel,15
Travel,abc
Relate os totais por categoria em uma moeda fictícia de demonstração e desenhe um gráfico de barras.
Rotule o relatório como sintético e indique qualquer linha que você não conseguiu usar.
```

Para a cadência, escolha **Weekly** em **How often**, marque **Mon** e defina **Time (UTC)** como 09:00. A expressão cron equivalente é `0 9 * * 1`. O agendador trabalha em UTC, então converta a partir do seu horário local. Salve, depois confira o próximo horário de disparo que o agendamento mostra.

O agendamento executa como o membro que o criou, com o acesso desse membro, e suas execuções são cobradas do orçamento do agente como qualquer outra. [Conceitos](../concepts.md#trigger) explica o porquê.

## Execute agora { #run-it-now }

Pressione **Executar agora** no agendamento. Ele dispara uma vez extra e deixa a cadência semanal inalterada. A requisição retorna assim que o worker aceita o disparo. A execução então aparece na própria conversa do agendamento, sob **Rotinas** na barra lateral do chat.

| Verificação | Referência |
| --- | --- |
| Totais | Supplies 50, Travel 15 |
| A linha `Travel,abc` | Nomeada como inutilizável, e não contada |
| Rótulo | O relatório diz que os dados são sintéticos |
| App | **Apps** lista `weekly-report`, privado para você |
| A execução em Atividade | Superfície `schedule`, status concluído |
| Run now uma segunda vez | O mesmo app e link: uma nova versão se a página mudou, ou `unchanged` se o conteúdo for idêntico |

Abra a página do app e leia o relatório lá, não apenas a resposta do chat. A página é o que as pessoas vão abrir. Ela permanece privada até você compartilhá-la ou criar um link público.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agendamento relatou seu próximo disparo como Monday 28 September, 09:00 UTC. Run now foi aceito com `202`, e a execução foi concluída na superfície `schedule` cerca de 30 segundos depois, por 0,044 USD.

    O agente chamou `publish_artifact` com o nome `weekly-report` e obteve a versão 1, privada. Depois chamou `create_chart`. O app mostrou Supplies 50 e Travel 15, um rótulo de dados sintéticos e "Rows excluded (could not be used): Travel, abc". Um segundo Run now acrescentou a versão 2 ao mesmo app e link.

    O gráfico apareceu na conversa da execução, não no app. A página do app não tem acesso à rede, e o agente escreveu o relatório sem um gráfico embutido.

## O que o agendamento não decide por você { #what-the-schedule-does-not-decide-for-you }

- **De onde vêm os dados.** Este conjunto de teste é fixo na mensagem. Um relatório real precisa de uma fonte a que o agente consiga ter acesso em cada execução, como uma [coleção de conhecimento](set-up-knowledge-base.md), uma [conexão MCP](../mcp.md) ou um workspace de sandbox. Um agendamento não pode adivinhar qual arquivo recém-enviado substitui o da semana passada.
- **O período do relatório.** Informe-o na mensagem ou faça o agente ler a data. Um arquivo chamado "weekly" não diz ao modelo quais datas incluir.
- **Quem o lê.** Um novo app é privado para a pessoa para quem a execução foi feita. Compartilhe-o, ou crie um link público, na página do app. [Apps](../artifacts.md) cobre visibilidade e concessões.
- **Aprovações.** Nenhuma das ferramentas usadas aqui precisa de uma. Se você acrescentar uma ferramenta que precise, uma execução agendada fica em espera até alguém decidir, então indique quem vigia a [fila de aprovações](../governance.md#approvals).

## Observe um disparo real { #watch-a-real-fire }

Run now prova a tarefa, não o agendamento. Depois da primeira segunda-feira às 09:00 UTC, confira se uma nova execução apareceu em Atividade por conta própria, se o app ganhou uma versão e se as pessoas que deveriam lê-lo conseguem abri-lo. O cartão do painel **Rotinas** mostra o último resultado de cada rotina, então um agendamento que começa a falhar fica visível.

Um agendamento cujo criador não consegue mais executar o agente desativa-se e registra o porquê. Veja [conceitos](../concepts.md#it-runs-as-a-person).

## Quando algo dá errado { #when-it-goes-wrong }

- **Nada acontece no Run now.** O agendamento está pausado, ou o worker em segundo plano não está executando. O worker executa cada disparo agendado e de Run now.
- **O relatório não tem app.** Confira se **Apps** está habilitado e se as instruções referenciam `weekly-report`. As chamadas de ferramenta da execução em Atividade mostram se `publish_artifact` foi chamado e o que retornou.
- **Cada execução cria um novo app.** O nome mudou entre execuções. Mantenha-o fixo nas instruções.
- **Um total está errado ou a linha ruim desapareceu.** Aperte as instruções antes de agendar qualquer coisa. Um agendamento repete um erro toda semana.

## Registre o teste { #record-the-trial }

Guarde a mensagem, a versão do agente, o perfil de modelo, a expressão cron, cada execução em Atividade e cada versão do app. Registre quais disparos foram Run now e quais foram agendados. Uma pessoa confere os totais, decide quem pode ler o app e observa o primeiro disparo real.
