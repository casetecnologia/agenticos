---
source_sha: "287cc6ab95e1"
title: "Busque e atualize o Notion a partir de um agente"
description: "Conecte o Notion como um servidor MCP, deixe um agente responder a partir de uma página que ele mesmo encontra, e exija a revisão de uma pessoa antes que ele acrescente qualquer coisa."
---

# Busque e atualize o Notion a partir de um agente { #search-and-update-notion-from-an-agent }

Conecte o Notion via [MCP](../mcp.md) para que um agente possa buscar em um workspace (espaço de trabalho), responder a partir do que encontra, e acrescentar notas de reunião a uma página — com uma pessoa decidindo, a cada vez, se a escrita realmente acontece. Esta página descreve ambos os fluxos de trabalho e as escolhas exatas de conexão das quais eles dependem. Não é executável aqui: este ambiente não tem conta do Notion para conectar, então não há execução (run) registrada abaixo.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- **`connections:manage`** para adicionar o Notion para toda a organização, ou nada além de uma conta de membro comum para conectá-lo apenas para você, em **Servidores MCP → You**.
- Um workspace do Notion contra o qual você possa autorizar um app OAuth.

## Conecte o Notion { #connect-notion }

O Notion está no catálogo sob **oauth**, `https://mcp.notion.com/mcp` (veja [o catálogo](../mcp.md#communication-support-knowledge)). Duas decisões importam antes que um agente o toque:

**Organização ou pessoal.** Adicioná-lo em **Servidores MCP → Organização** (`connections:manage`) faz uma conexão do Notion responder por cada agente vinculado a ela, em cada superfície, sob um nome e identidade compartilhados no próprio registro de auditoria do Notion. Adicioná-lo em **Servidores MCP → You**, em vez disso, significa que cada pessoa conecta seu próprio acesso ao workspace, e um vínculo à *própria conta de cada pessoa* (`account: personal` na especificação) faz o agente falar com o Notion como quem está perguntando — o próprio registro do Notion diz quem fez o quê, mas um colega que não conectou seu próprio Notion recebe uma mensagem dizendo-lhe para conectar, não uma resposta do de outra pessoa. Veja [através da conta de quem um vínculo fala](../mcp.md#whose-account-a-binding-speaks-through).

**Um nome e um prefixo de ferramenta.** Conectar um segundo workspace do Notion força um segundo nome — o prefixo `notion` está ocupado, então o segundo vira `notion-2`, e o modelo lê qualquer prefixo que seu vínculo indique. Veja [dois nomes, e eles respondem a perguntas diferentes](../mcp.md#two-names-and-they-answer-different-questions).

Para uma equipe pequena apontada para um workspace compartilhado, a conta da organização é o começo mais simples; mude para a própria conta de cada pessoa quando pessoas diferentes precisarem ter acesso apenas ao que seu próprio login do Notion consegue ver.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, adicione o servidor Notion em **Servidores MCP**, vinculado à conta da organização (ou à própria de cada pessoa). Deixe suas ferramentas sem restrição para uma primeira passagem, ou restrinja `allowed_tools` no vínculo a apenas uma ferramenta de busca/leitura caso este agente nunca deva escrever.
3. Defina as instruções abaixo, depois **Publicar**.

```text
Você responde a perguntas a partir do workspace do Notion desta organização.
Busque antes de responder, e abra a página que você encontrou antes de citá-la.
Cite o título da página em sua resposta, e diga claramente se nada no Notion responder à pergunta.
Quando lhe pedirem para adicionar notas de reunião a uma página, encontre primeiro a página exata, mostre à pessoa o que você está prestes a acrescentar, e só o escreva uma vez que ela confirmar.
```

O modelo tem acesso às ferramentas do Notion sob o prefixo da conexão — `notion_search` e o que mais a última verificação encontrou, prefixado da mesma forma. Quais ferramentas existem é decidido quando a conexão é testada, não escrito na especificação à mão; veja [quais ferramentas, e quem decide](../mcp.md#which-tools-and-who-decides).

## Fluxo de trabalho: encontre uma página e responda a partir dela { #workflow-find-a-page-and-answer-from-it }

Faça uma pergunta que o workspace deva responder, em uma conversa nova:

```text
Quem é dono da lista de verificação de integração do Q3, e onde ela vive?
```

O modelo chama uma ferramenta de busca, abre a página que parece certa, e responde citando o título da página. Se nada corresponder, as instruções acima pedem-lhe que o diga em vez de adivinhar — confira essa recusa da mesma forma que conferiria uma resposta correta, no próprio teste de um agente de busca em conhecimento.

## Fluxo de trabalho: acrescente notas de reunião, com uma pessoa decidindo { #workflow-append-meeting-notes-with-a-person-deciding }

Este é o fluxo de trabalho sobre o qual vale ser exato. Uma ferramenta de escrita do Notion é descoberta quando a conexão é feita, então nenhuma capacidade a declara, e o que a faz esperar por uma pessoa é a própria política de **aprovação** do vínculo do Notion: na aba **Servidores MCP** do agente, abra **Tools** do Notion e defina **Changes things** como **Perguntar antes** (a política `writes`), e cada chamada que o servidor não marca como somente leitura espera por uma pessoa, com os argumentos exatos no cartão. Isso aceita a palavra do servidor sobre quais ferramentas apenas leem; defina **Reads** como **Perguntar antes** também (`all`) se você preferir aprovar cada chamada. Veja [quais chamadas esperam por uma pessoa](../mcp.md#which-calls-wait-for-a-person).

A conversa pode pedir mais por conta própria. Antes de pedir ao agente que escreva, quem está falando com ele abre **Controles do chat → Approval mode** e escolhe **Ask about everything** — uma configuração de sessão que "tem acesso mais amplo que o da trava da especificação, de propósito, até as ferramentas que nenhuma capacidade possui" (veja [quanto uma conversa quer ser perguntada](../governance.md#how-much-one-conversation-wants-to-be-asked)). Com isso definido:

```text
Acrescente estas notas à página da lista de verificação de integração do Q3: participantes Ana e Marek, decidiu-se mover o início para segunda-feira, item de ação para Marek atualizar o convite de calendário.
```

A ferramenta de escrita agora fica em espera da mesma forma que `execute` faz em [o teste do gráfico CSV](csv-chart.md#run-it): o chat mostra **Aprovação de ferramenta necessária** com a página e o conteúdo exatos que o modelo está prestes a enviar, e uma pessoa o lê antes de escolher **Aprovar**. Pule **Ask about everything** e a mesma escrita executa imediatamente, sem nada para revisar — então um agente vinculado a uma conexão do Notion com capacidade de escrita é apenas tão revisado quanto o modo que a pessoa falando com ele por acaso escolheu naquele turno.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Uma pergunta que o Notion responde | Cita o título da página, e a resposta bate com o que a página diz |
| Uma pergunta que nada no workspace responde | Diz isso, em vez de inventar uma página que soe plausível |
| Um acréscimo, com **Ask about everything** desligado | Executa imediatamente — confirme que é isto que você quer antes que aconteça |
| Um acréscimo, com **Ask about everything** ligado | Fica em espera como **Aprovação de ferramenta necessária**, mostrando a página e o texto exatos |
| Rejeitar a escrita em espera | A página não é alterada, e o agente pode repassar a recusa em vez de falhar |
| Alguém sem conexão pessoal do Notion, em um vínculo de conta pessoal | É orientado a conectar uma, não respondido a partir do workspace de outra pessoa |

## Quando algo dá errado { #when-it-goes-wrong }

- **O agente não tem ferramentas do Notion.** A conexão nunca foi testada com sucesso — abra **Servidores MCP**, execute a verificação, e confirme que ela mostra uma lista de ferramentas antes de vinculá-la a um agente.
- **Uma escrita executa sem ninguém revisá-la.** Confira o próprio **Approval mode** da conversa — `required` em uma capacidade não cobre uma ferramenta MCP, então uma conexão de escrita precisa da sessão definida como **Ask about everything** toda vez que a revisão importar.
- **Duas conexões do Notion colidem sob um nome.** Renomeie uma — veja [colisões de nome](../mcp.md#name-collisions) para o que uma execução faz quando não consegue distingui-las.
- **Um colega recebe "connect your account" em vez de uma resposta.** Esperado em um vínculo de conta pessoal até ele conectar seu próprio Notion em **Servidores MCP → You**.

## Registre o teste { #record-the-trial }

Guarde a pergunta e sua citação, o escopo da conexão (organização ou pessoal) e para qual workspace do Notion ela aponta, e cada escrita aprovada ou rejeitada com a página que ela mirou. Uma pessoa ainda decide quem pode vincular uma conexão do Notion com capacidade de escrita a um agente, e revisa cada acréscimo que esse modo não deixou em espera para revisão por conta própria.

## Próximos passos { #next-steps }

Para a mesma pergunta de revisão contra um rastreador de projetos em vez de um documento, veja [transformar notas de reunião em tarefas](meeting-to-tasks.md). Para restringir o que a conexão do Notion de uma organização inteira pode fazer antes que qualquer agente a vincule, veja [quais ferramentas, e quem decide](../mcp.md#which-tools-and-who-decides).
