---
source_sha: "eaed0d094904"
title: "Monitore alterações em páginas da web de forma agendada"
description: "Busque duas páginas em horários agendados, compare cada uma com o que foi registrado da última vez e relate apenas o que mudou."
---

# Monitore alterações em páginas da web de forma agendada { #watch-web-pages-for-changes-on-a-schedule }

Construa um agente que busca um pequeno conjunto de páginas, mantém um curto resumo do que
ele viu e, na próxima execução (run), diz o que mudou — ou que nada mudou. A
cenário de teste observa duas páginas que você não controla, mas que mudam raramente: a
página de releases do GitHub de um projeto e `example.com`. Este é um procedimento para executar,
com dois disparos registrados como referência.

Dois disparos provam duas coisas diferentes. **Executar agora** prova que a lógica de comparação
funciona. Isso não prova que uma alteração *real* é capturada — apenas um disparo que
cai depois que a página realmente mudou mostra isso, e esta página não pode registrar
um sob demanda.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Não há coleção de conhecimento, conexão MCP nem conexão de sandbox: o
  workspace (espaço de trabalho) que esta receita usa não precisa de nada disso. Veja abaixo.

## Por que não arquivos de memória { #why-not-memory-files }

A capacidade (capability) óbvia para "lembrar o que vi da última vez" é
[arquivos de memória](../reference/capabilities.md#memory-files). Ela não funciona
aqui, e o motivo vale conhecer antes de recorrer a ela em um agendamento.

Um disparo de gatilho é executado com o papel e as concessões (grants) de seu criador, mas não como ele para memória: o *público* da execução — quem ouvirá a resposta — é
deliberadamente vazio na superfície `schedule`, então uma execução sem supervisão não pode ler
nem escrever as notas pessoais do criador. `write_memory` e `read_memory` respondem:

```text
This conversation has no memory. It has no identified person and is not a
group chat, so a note would have to land somewhere other people read. Answer
from what you have rather than saving.
```

O mesmo agente, com a mesma pergunta em um chat comum, salva a nota
sem problema — o armazenamento existe ali porque uma pessoa real está ouvindo.
Em um agendamento, ninguém está.

## O que usar em vez disso { #what-to-use-instead }

Um workspace de [sandbox](../sandbox.md) com escopo na **conversa** persiste
entre cada disparo de um gatilho, porque um gatilho abre uma conversa para
toda a sua vida e anexa cada disparo a ela — o `conversation_id` que serve de chave ao workspace
não depende de quem está ouvindo. O backend `state` não precisa de nenhuma
conexão de sandbox: ele é um pequeno armazenamento no próprio banco de dados desta implantação, sem
shell e sem container.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Na **Caixa de ferramentas**, ative **Ler páginas da web**. Restrinja `allowed_domains` a
   `github.com` e `example.com`, para que o agente não possa ser solicitado a buscar
   qualquer outra coisa.
3. Ative **Sandbox**. Deixe o backend em **Arquivos** (o backend `state`
   — sem shell, sem conexão de sandbox) e o escopo em **Esta
   conversa** — os padrões são exatamente o que esta receita precisa.
4. Defina um orçamento e um limite de etapas para o teste. Cada disparo registrado custou cerca de
   0.07-0.14 USD.
5. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You watch two pages for changes, once per run:
- https://github.com/vstorm-co/agenticos/releases
- https://example.com/

Each run:

1. Fetch both pages with web_fetch.
2. For the GitHub page, keep only the latest (topmost) release: its tag and
   title. For example.com, keep its heading and first paragraph. Ignore
   everything else on each page - star counts, timestamps, navigation.
3. Look for a file named watch-state.txt in your workspace.
4. If it does not exist, write it now with today's two summaries, one line
   per page, and report that you recorded a baseline - not a change.
5. If it exists, read it and compare each page's new summary to the line
   stored for it. Report, page by page, either the old and new value or
   "no change". Then overwrite watch-state.txt with the new summaries.
Never say a page changed unless the two lines you compared actually differ.
```

## Crie o agendamento { #create-the-schedule }

Abra **Routines (rotinas) → Novo agendamento**, ou a aba **Disponibilidade** do agente, escolha
o agente e defina uma cadência diária. O prompt só precisa indicar a tarefa:

```text
Run today's page check.
```

## Execute { #run-it }

Pressione **Executar agora** no agendamento duas vezes, com alguns minutos de intervalo. O primeiro disparo
não encontra `watch-state.txt` e escreve uma linha de base. O segundo o lê de volta e
compara.

!!! warning "Publicar uma correção não move um agendamento em execução para ela"

    Publicar gera uma versão, mas não reaponta o [ambiente](../environments.md)
    do qual um agendamento lê, a menos que esse ambiente acompanhe a mais recente — o que
    `production` não faz por padrão. Se você editar o agente depois de criar o
    gatilho, promova a nova versão para esse ambiente (**Promover v2 para…**,
    com seu número de versão) antes do próximo **Executar agora**,
    ou o disparo ainda executará a versão que você acabou de substituir.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Primeiro **Executar agora** | Relata uma linha de base, não uma alteração, e nenhuma página é dita como diferente |
| `watch-state.txt` depois do primeiro disparo | Existe, com uma linha por página |
| Segundo **Executar agora** | Lê o mesmo arquivo de volta e relata "no change" para ambas as páginas |
| Uma página que você editou entre dois disparos | Relata o valor antigo e o novo apenas para essa página |
| A superfície da execução em Atividade | `schedule` para ambos os disparos, mesmo gatilho, mesma conversa de registro de execução |
| Uma execução com `web_fetch` apontado para um terceiro domínio | Recusada — `allowed_domains` não o inclui |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O primeiro **Executar agora** chamou
    `web_fetch` em ambas as páginas, depois `read_file` em `watch-state.txt`, que
    falhou porque o arquivo ainda não existia, depois `write_file`. Ele relatou
    a release mais recente da página do GitHub como `v0.0.504` e o título e o parágrafo de example.com,
    e disse que isso era uma linha de base. Custo: 0,13 USD. O segundo **Executar
    agora**, cerca de um minuto depois, leu o mesmo arquivo de volta, correspondeu ambos os
    resumos e relatou "No change" para ambas as páginas, depois reescreveu o arquivo
    com o mesmo conteúdo. Custo: 0,14 USD.

    A primeira tentativa usou `memory_files` em vez de uma sandbox, exatamente como esta
    página avisa contra: ambos os disparos chamaram `read_memory` e receberam a recusa "no memory"
    acima, e o agente corretamente disse à pessoa que lia o relatório
    que ele não pôde salvar uma linha de base — em vez de afirmar que tinha.

## Quando algo dá errado { #when-it-goes-wrong }

- **Cada disparo diz "no prior state," nunca uma comparação.** O workspace não
  está persistindo. Confira se o escopo é **Esta conversa**, não **Ninguém** -
  o escopo `run` abre um workspace novo e vazio a cada disparo.
- **`read_memory` ou `write_memory` aparece na transcrição.** Arquivos de memória
  ainda estão vinculados. Remova-os; eles não podem fazer este trabalho em um agendamento.
- **Uma alteração real de página não é relatada.** Apenas um disparo que é executado depois da
  alteração e depois de um disparo que registrou o estado anterior a captura. Confira os
  dois disparos de cada lado da alteração em Atividade, não apenas o mais recente.
- **Cada disparo relata uma alteração, mesmo quando nada mudou.** O resumo é amplo
  demais — uma busca bruta de página inclui contagens de estrelas, marcas de tempo relativas ou um
  nonce mutável que difere a cada busca. Restrinja o que as instruções mantêm
  ao único fato que importa.
- **O disparo ainda se comporta como a versão antiga depois de você republicar.** Veja
  o aviso de ambiente acima.

## Registre o teste { #record-the-trial }

Mantenha as duas URLs de página, as instruções, a versão do agente, `watch-state.txt`
depois de cada disparo e cada execução em Atividade com sua superfície e custo. Uma pessoa
ainda decide o que conta como uma alteração que vale agir, e observa o primeiro
disparo que cai depois de uma edição real para confirmar que a comparação a captura — um
par **Executar agora** apenas prova a lógica, nunca esse disparo.
