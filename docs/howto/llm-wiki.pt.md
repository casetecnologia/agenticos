---
source_sha: "4d5b6f999378"
title: "Construa uma wiki LLM que o agente mantém"
description: "Dê a um agente um workspace que sobrevive entre conversas e um arquivo de esquema, e deixe-o transformar notas brutas em uma pequena wiki Markdown interligada."
---

# Construa uma wiki LLM que o agente mantém { #build-an-llm-wiki-the-agent-maintains }

Andrej Karpathy descreveu esse padrão em abril de 2026: manter fontes brutas
intocadas em um lugar, fazer um agente compilá-las em uma pequena wiki Markdown
interligada em outro, e escrever o esquema para que qualquer sessão posterior possa
se conferir contra ele, em vez de adivinhar o layout novamente. Isso constrói
esse padrão sobre um workspace (espaço de trabalho) que vive mais que uma única conversa, com duas fontes sintéticas
ingeridas com uma sessão de intervalo. Este é um procedimento para executar, com uma
execução (run) registrada como referência — as duas conversas de ingestão abaixo foram executadas por
completo; não se chegou à pergunta nem à etapa de verificação (lint) nessa execução, e estão
marcadas como tal.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo e uma
  [conexão de sandbox](../sandbox.md) registrada oferecendo o ambiente de execução `workbench`.
- Não há outra capacidade (capability). A wiki vive inteiramente no workspace do agente.

## Prepare a entrada { #prepare-the-input }

Duas notas curtas, aparentemente sem relação, que acabam compartilhando um fato, para que a
wiki tenha um motivo para interligá-las.

Fonte um, colada na primeira conversa:

```text
Meeting notes, 3 March. The team adopts a weekly on-call rotation starting
Monday. Alice is on-call first, then Bob, then Carol, rotating every Monday
at 9am. Escalation rule: if the on-call person does not respond within 15
minutes, page the backup, who is always the previous week's on-call person.
```

Fonte dois, colada em uma segunda conversa separada:

```text
Incident report, 11 March. A database outage occurred on Tuesday. Alice was
on-call and responded within 5 minutes; the backup escalation was not
needed. Root cause: a migration script left a lock unreleased. Fix: the
migration now acquires the lock with a timeout.
```

O fato de referência que uma página da wiki precisa carregar entre ambas as notas: Alice estava
de plantão durante a indisponibilidade por causa da rotação definida em 3 de março, e a
regra de reserva dessa mesma rotação não foi acionada.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Na **Caixa de ferramentas**, ative **Sandbox**. Escolha **Contêiner**, selecione
   sua conexão de sandbox e o ambiente de execução `workbench`.
3. Defina o **escopo da sessão como `user`**, não o padrão `conversation`. Um
   workspace com escopo de conversa começa vazio no próximo chat, que é
   exatamente a falha "a wiki esquece tudo" que esta página está verificando;
   um com escopo de agente é compartilhado por todos na organização que falam
   com este agente, que é o modelo de compartilhamento errado para a wiki de uma pessoa.
   `user` mantém um workspace para a pessoa em cada conversa e
   superfície em que ela tem acesso ao agente, e de mais ninguém. Veja
   [Sandbox](../reference/capabilities.md#files-shell) para o que cada
   escopo compartilha.
4. Defina um orçamento e um limite de etapas para o teste.
5. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You maintain a small personal LLM wiki in your workspace: raw sources
compiled into a cross-linked Markdown wiki, following this schema.

Layout:
raw/<slug>.md - one file per ingested source, saved verbatim, append-only.
Never edit a raw file once written.
wiki/index.md - one line per wiki page, each a Markdown link to it.
wiki/<topic>.md - one page per topic, written in your own words from the raw
sources. Link related pages with a relative Markdown link.
schema.md - this layout, written once on your first turn if it does not
exist, so any later session can check itself against it.

When asked to ingest a source: read schema.md first, writing it if it is
missing; list wiki/ so you know what exists; save the source verbatim to
raw/<slug>.md; update an existing wiki page if the source is about it, or
create a new one only for a genuinely new topic; cross-link pages that refer
to each other; update wiki/index.md; report which files you touched.

When asked a question, read the relevant wiki page(s) - not the raw sources,
unless a page is missing something the question needs - and answer citing
the page you used by name.

When asked to lint the wiki: list every file, read wiki/index.md and every
page it links to, then report broken links, orphan pages nothing links to,
and any two pages that state different facts about the same thing. Do not
fix anything unless asked; only report.
```

O esquema vive nas instruções aqui porque é curto. Um esquema que
cresce além de um parágrafo ou dois se encaixa melhor em um [arquivo de contexto](../context.md)
no modo `link`, lido uma vez e compartilhado entre cada agente que mantém uma wiki
dessa maneira, em vez de colado nas instruções de cada um.

## Execute { #run-it }

Em uma primeira conversa nova:

```text
Ingest this source: [paste source one]
```

Inicie uma **segunda conversa nova** com o mesmo agente — não uma resposta na
primeira — e peça que ele ingira a segunda fonte, depois faça a
pergunta:

```text
Ingest this source: [paste source two]
```

```text
Who was on-call during the outage, and what is the backup escalation rule?
```

Em um terceiro turno, ou uma terceira conversa, peça a verificação em torno da qual o padrão é
construído:

```text
Lint the wiki.
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| `schema.md` depois da primeira conversa | Existe, corresponde ao layout nas instruções |
| Workspace no início da segunda conversa | Já contém `schema.md`, `raw/`, `wiki/` da primeira — nada é recriado |
| Página(s) da wiki depois de ambas as fontes | Menciona Alice, a ordem da rotação e a indisponibilidade; os dois tópicos se ligam um ao outro, em vez de ficarem como duas páginas desconectadas |
| Resposta à pergunta | Referencia Alice, cita a(s) página(s) da wiki e declara que a regra de reserva não foi acionada |
| Relatório de lint | Informa, com fidelidade, qualquer link quebrado ou página órfã — incluindo "nenhum encontrado" ("none found") — em vez de um genérico "parece bom" ("looks good") |
| Uma terceira conversa fazendo uma pergunta sem nada ingerido ainda | Lê a wiki existente e ainda responde, porque o workspace é da pessoa, não da conversa |

Leia os arquivos reais pelo painel de arquivos da conversa, não apenas a
resposta. Um modelo que descreve atualizar um link cruzado e um que realmente
o escreveu parecem iguais em prosa.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter, ambiente de execução `workbench`,
    `session_scope: user`. A primeira conversa não encontrou `schema.md` nem
    `wiki/`, escreveu ambos a partir do layout das instruções, salvou a nota de plantão
    em `raw/meeting-notes-2024-03-03.md` e criou `wiki/on-call-rotation.md`
    e `wiki/index.md` — nenhuma chamada `execute`, então nenhuma aprovação foi necessária. Custo:
    0,1022 USD.

    Uma segunda conversa separada com o mesmo agente começou lendo
    `schema.md` e listando `wiki/`, e encontrou ambos já ali — o
    workspace havia persistido. Ela salvou o relatório de incidente em
    `raw/incident-report-11-march.md`, criou `wiki/database-incidents.md`
    referenciando Alice, a resposta em 5 minutos e a causa raiz, depois usou
    `edit_file` em `wiki/on-call-rotation.md` para adicionar uma seção "Incidents"
    ligando à nova página, e atualizou `wiki/index.md` para listar ambas as páginas —
    um link cruzado genuíno nos dois sentidos, não duas páginas lado a lado. Custo:
    0,1250 USD.

    Uma indisponibilidade de infraestrutura sem relação com o agente ou a sandbox parou o
    teste aqui. A pergunta ("Who was on-call during the outage...") e a
    etapa de lint não foram executadas, então as linhas correspondentes na tabela acima são
    a referência esperada, não um resultado observado. O que está confirmado é a
    parte que esta página existe para conferir: o workspace sobreviveu a uma conversa
    totalmente separada e os dois tópicos se ligaram um ao outro, em vez de
    duplicar conteúdo.

## Quando algo dá errado { #when-it-goes-wrong }

- **A segunda conversa começa a partir de um workspace vazio.** O escopo é
  `conversation` ou `agent` vinculado a uma conexão padrão diferente da que a
  primeira execução usou, ou a conexão ou o backend mudou entre as duas —
  qualquer um desses inicia um workspace novo, em vez de se reconectar ao antigo.
- **Duas páginas se repetem em vez de se interligarem.** O modelo não
  leu `wiki/index.md` antes de escrever. Aperte as instruções para exigir
  listar a wiki primeiro, toda vez.
- **O relatório de lint sempre diz que está tudo bem.** Peça que ele verifique uma wiki
  que você sabe que tem um problema — renomeie um arquivo ligado primeiro — para conferir se o relatório
  está lendo os arquivos, em vez de presumir.
- **`schema.md` é reescrito a cada conversa.** As instruções dizem para
  escrevê-lo apenas se estiver ausente; se o modelo ainda o reescrever, diga a ele
  explicitamente para ler antes de escrever qualquer coisa.
- **Um colega consegue ver notas que você achava privadas.** Confira o escopo da sessão.
  `agent` compartilha um workspace com todos que falam com este agente,
  e o Builder (construtor) avisa no campo exatamente por esse motivo.

## Registre o teste { #record-the-trial }

Mantenha ambas as fontes brutas, os prompts exatos, a versão do agente e a
listagem de arquivos do workspace depois de cada conversa — não apenas as respostas. Uma
pessoa ainda julga se um link cruzado é realmente útil ou apenas presente,
e se o relatório de lint captou algo real.

## Wiki ou pesquisa de conhecimento? { #wiki-or-knowledge-search }

Elas respondem a necessidades diferentes. A [pesquisa de conhecimento](../reference/capabilities.md#knowledge-search)
recupera passagens de documentos que ninguém reescreve — um contrato assinado, um
PDF de política — e cita o trecho de origem. Este padrão é para material que
começa bagunçado e pequeno e vale o tempo de um agente para *compilar*: notas,
transcrições, rascunhos incompletos que se beneficiam de serem transformados em um
pequeno número de páginas mantidas, em vez de uma pilha crescente de arquivos de origem.
Assim que a própria wiki compilada ficar grande demais para injetar ou ler inteira,
pesquisá-la como qualquer outra coleção é o próximo passo natural, em vez de
um arquivo de workspace.

## Próximos passos { #next-steps }

Experimente ingerir uma fonte que contradiga uma anterior de propósito, e confira
se a etapa de lint referencia ambas as páginas, em vez de escolher silenciosamente um lado.

Para uma wiki de equipe, use um [Projeto](../projects.md): vários agentes compartilham seus arquivos
e instruções sob o vínculo de membro do projeto. Para um cofre pessoal no Desktop, conecte
uma pasta local aprovada; ele não sincroniza com arquivos de projeto compartilhados.

Abra a [Visualização em grafo](../projects.md#graph-view) no explorador de arquivos para navegar por links
e links de retorno. Ela relê notas Markdown automaticamente; um agente apenas mantém
as notas e seus links, sem regenerar um aplicativo HTML. A atualização do grafo
não executa as verificações factuais descritas neste tutorial.
