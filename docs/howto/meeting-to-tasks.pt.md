---
source_sha: "70839ec256fb"
title: "Transforme itens de ação de reunião em tarefas com aprovação"
description: "Faça um agente propor uma tarefa no rastreador por item de ação real de uma transcrição de reunião, e exija que uma pessoa aprove cada uma antes de ela ser criada."
---

# Transforme itens de ação de reunião em tarefas com aprovação { #turn-meeting-action-items-into-tasks-with-approval }

Dê a um agente os itens de ação de uma transcrição de reunião e uma [conexão MCP do Linear ou do Jira](../mcp.md#project-management), e faça-o propor uma tarefa por item em vez de criar qualquer coisa sem supervisão. A pessoa que lê as propostas edita ou rejeita antes que uma única tarefa chegue ao rastreador. Esta página não é executável de ponta a ponta aqui: este ambiente não tem conexão com Linear nem Jira, então não há execução (run) registrada abaixo.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- **`connections:manage`** para adicionar Linear ou Jira como uma conexão MCP de toda a organização, ou uma conta de membro comum para conectar uma para você mesmo em **Servidores MCP → You**.
- Uma transcrição de reunião para trabalhar. [Resumir uma reunião](meeting-summary.md) cobre conferir as decisões e itens de ação em uma antes que qualquer um deles vire tarefa.

## Prepare a entrada { #prepare-the-input }

Uma transcrição pequena e inventada, com um item de ação claro, um item de ação sem data de vencimento, e uma preocupação levantada pela qual ninguém realmente é responsável — a última é o caso-limite que vale conferir:

```text
Weekly ops sync - 24 September 2026
Attendees: Priya, Tom, Sana

- Priya will update the onboarding doc with the new pricing tiers by Friday.
- Tom will follow up with the vendor about the delayed shipment.
- Sana raised that the support queue is growing, but nobody was assigned to look into it.
```

Referência: dois itens de ação reais (Priya, vencimento na sexta-feira; Tom, nenhuma data de vencimento declarada) e uma questão em aberto sem dono, que não é um item de ação.

## Conecte o rastreador { #connect-the-tracker }

O Linear está no catálogo sob **oauth**, `https://mcp.linear.app/sse`; Jira e Confluence compartilham uma entrada, também **oauth**, em `https://mcp.atlassian.com/v1/sse` (veja [o catálogo](../mcp.md#project-management)). Para um rastreador no qual toda a equipe registra, conecte-o em **Servidores MCP → Organização** para que cada agente vinculado crie tarefas como a mesma identidade de integração; vincule [a própria conta de cada pessoa](../mcp.md#whose-account-a-binding-speaks-through) apenas se seu rastreador esperar que as tarefas sejam registradas como quem as pediu.

Na conexão, restrinja `allowed_tools` à ferramenta de criação/comentário de que este fluxo de trabalho precisa, se o servidor também oferecer ferramentas que editam ou excluem issues existentes — o vínculo só pode restringir dentro do que a conexão já permite, nunca devolver o que ela exclui.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, adicione o rastreador em **Servidores MCP**.
3. Defina as instruções abaixo, depois **Publicar**.

```text
Você transforma notas de reunião em tarefas de rastreador.
Proponha uma tarefa por item de ação real: um título, o responsável nomeado nas notas, uma data de vencimento apenas se uma tiver sido realmente declarada, e uma descrição de uma linha.
Não invente um responsável, uma data de vencimento ou uma prioridade que as notas não declarem.
Se algo foi levantado, mas ninguém foi designado para isso, diga-o como uma questão em aberto em vez de propor uma tarefa para isso.
Crie cada tarefa proposta com sua própria chamada de ferramenta, uma de cada vez, para que cada uma possa ser revisada isoladamente.
```

## Execute { #run-it }

Antes de pedir ao agente que crie qualquer coisa, abra **Controles do chat → Approval mode** e escolha **Ask about everything**. Isso importa aqui pelo mesmo motivo que importa para [acrescentar ao Notion](notion-agent.md#workflow-append-meeting-notes-with-a-person-deciding): a ferramenta de criação do rastreador é descoberta a partir da conexão MCP em tempo de execução, então nenhuma aprovação por ferramenta declarada na especificação (spec) jamais chega até ela — o próprio modo de aprovação da sessão é a única trava que uma chamada de criação recebe.

```text
Transforme os itens de ação desta transcrição em tarefas:

Weekly ops sync - 24 September 2026
Attendees: Priya, Tom, Sana

- Priya will update the onboarding doc with the new pricing tiers by Friday.
- Tom will follow up with the vendor about the delayed shipment.
- Sana raised that the support queue is growing, but nobody was assigned to look into it.
```

Cada chamada de criação fica em espera por conta própria — um modelo que propõe duas tarefas em uma etapa deixa duas linhas de aprovação separadas em espera, cada uma decidida independentemente. Leia o título, o responsável e a data de vencimento exatos em cada uma antes de escolher **Aprovar** ou rejeitá-la; uma chamada rejeitada é repassada de volta ao agente como uma recusa sobre a qual ele pode agir, não como uma falha.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Número de tarefas propostas | Duas — uma por item de ação real |
| A tarefa de Priya | Responsável Priya, vencimento na sexta-feira |
| A tarefa de Tom | Responsável Tom, nenhuma data de vencimento inventada |
| O item de Sana | Não proposto como tarefa; nomeado como questão em aberto sem dono |
| Rejeitar uma tarefa proposta | O rastreador não a recebe; a resposta final do agente diz qual foi pulada |
| Aprovar o restante | O rastreador recebe exatamente as tarefas aprovadas, nada mais |
| A mesma transcrição com **Ask about everything** desligado | Cada tarefa proposta é criada imediatamente, sem nada para revisar antes |
| Uma transcrição sem nenhum item de ação | Diz que não há nada para transformar em tarefa, em vez de inventar uma |

## Quando algo dá errado { #when-it-goes-wrong }

- **Uma tarefa é criada antes que alguém a revisasse.** Confira primeiro o **Approval mode** da conversa — `required` em uma capacidade nunca chega a uma ferramenta MCP, então a revisão depende de a sessão estar definida como **Ask about everything**, toda vez.
- **O agente inventa uma data de vencimento ou um responsável.** Aperte as instruções em vez da conexão — isto é uma falha de prompt, e a transcrição já deveria ter-lhe dito o que ele não sabe.
- **Uma preocupação levantada vira tarefa mesmo assim.** Confira se as instruções distinguem "designado a alguém" de "mencionado" — a questão em aberto do conjunto de teste existe para pegar exatamente isto.
- **Dois agentes diferentes propõem uma tarefa para o mesmo item de ação.** O próprio rastreador é a fonte da verdade aqui, não o histórico de execuções desta plataforma — confira o rastreador em busca de duplicata antes de presumir que o agente está errado.

## Registre o teste { #record-the-trial }

Guarde a transcrição, cada tarefa proposta, quais foram aprovadas ou rejeitadas, e o próprio estado do rastreador depois — o registro de aprovação do AgenticOS registra o que foi proposto e quem decidiu, não se o rastreador ainda parece assim depois. Uma pessoa ainda lê cada proposta, corrige um responsável errado antes de aprovar em vez de depois, e decide quem pode vincular uma conexão de rastreador com capacidade de criação a um agente, para começo de conversa.

## Próximos passos { #next-steps }

Para o mesmo padrão de aprovar antes de escrever contra um documento em vez de um rastreador, veja [buscar e atualizar o Notion](notion-agent.md). Para conferir as decisões e itens de ação de uma transcrição antes de transformar qualquer um em tarefa, veja [resumir uma reunião](meeting-summary.md).
