---
source_sha: "8318484b7f9a"
title: "Responda e-mails com um rascunho aprovado"
description: "Um fluxo de trabalho lê novos e-mails, rascunha uma resposta, pede a uma pessoa que a edite e aprove, depois deixa um rascunho no tópico ou o envia por um servidor MCP auto-hospedado do Gmail ou Microsoft 365."
---

# Responda e-mails com um rascunho aprovado { #answer-mail-with-an-approved-draft }

A [página de triagem da caixa de entrada](email-triage.md) termina com texto em um chat. Esta página vai
um passo além: um [fluxo de trabalho (workflow)](../workflows.md) lê uma nova mensagem, rascunha uma
resposta, mostra-a a uma pessoa que pode editá-la e depois a escreve na
caixa de correio — como um rascunho no mesmo tópico, ou como uma resposta enviada. A caixa de correio é
acessada por um servidor MCP que você mesmo executa.

O fluxo de trabalho do Gmail abaixo foi executado de ponta a ponta contra uma caixa de correio de teste em uma implantação
de desenvolvimento, com `workspace-mcp` 2.2.1. A receita do Microsoft 365 não foi: seus nomes de ferramenta e
argumento foram lidos do código-fonte do servidor, não de um servidor em execução.

## O que você precisa { #what-you-need }

- Um dos dois servidores, executando onde a implantação pode acessá-lo, com seu
  endereço terminando em `/mcp`: [`taylorwilsdon/google_workspace_mcp`](https://github.com/taylorwilsdon/google_workspace_mcp)
  para Gmail, com `--transport streamable-http` e `MCP_ENABLE_OAUTH21=true` e seu
  próprio cliente OAuth do Google, ou [`softeria/ms-365-mcp-server`](https://github.com/softeria/ms-365-mcp-server)
  para Outlook, com `--http` e um aplicativo registrado no Microsoft Entra (adicione
  `--org-mode` para ter acesso a caixas de correio compartilhadas). O catálogo os lista como **Google
  Workspace (auto-hospedado)** e **Microsoft 365 (auto-hospedado)**.
- Um servidor na sua própria rede é recusado até um operador listar seu host em
  `OUTBOUND_PRIVATE_ALLOWLIST` ou `MCP_ALLOWED_HOSTS`. Veja
  [servidores MCP](../mcp.md) e [Configurações](../configuration.md#project-settings).
- Com `MCP_ENABLE_OAUTH21=true`, o servidor Google Workspace se recusa a iniciar em `http` simples
  em qualquer lugar exceto `localhost`, e a implantação recusa um endereço de loopback para um
  servidor MCP. Então sirva-o por HTTPS em um nome de host a que a implantação possa ter acesso. Para experimentar o
  fluxo de trabalho em um laptop, execute o servidor com `--single-user` e sem
  `MCP_ENABLE_OAUTH21`: ele entra no Google uma vez, mantém o token dessa conta
  e responde à implantação sem uma entrada. Qualquer pessoa que possa ter acesso ao servidor pode
  então usar essa caixa de correio, então mantenha-o em uma conta de teste em uma máquina a que ninguém mais tem acesso.
- Uma conexão MCP de **organização** ao servidor, feita a partir dessa entrada do catálogo por
  alguém com `mcp:manage`. Cada conexão entra como uma conta, então ela
  responde a partir de uma caixa de correio. Um fluxo de trabalho ainda não pode usar a conexão da própria pessoa, então
  uma caixa de correio acessada dessa maneira é uma conta de serviço ou uma caixa de correio compartilhada.
- O portal do Gmail ou Outlook conectado, para o gatilho. O gatilho lê e-mails apenas com
  acesso de leitura. O direito de escrever está na conexão MCP, que é uma concessão separada:
  conecte-a como a conta que deve ser responsável pelas respostas.

## Gmail { #gmail }

O fluxo de trabalho segue um padrão comum de resposta automática do Gmail: decidir se um e-mail precisa de
uma resposta, rascunhar uma e colocá-la no tópico. Ele adiciona duas coisas. Uma pessoa revisa
cada resposta antes que ela chegue à caixa de correio, e escolhe ali se a envia ou a mantém
como rascunho. Construa-o nesta ordem.

1. Gatilho **Gmail** ([`trigger.gmail`](../reference/workflow-nodes.md#trigger-gmail))
   com **Rótulo** `INBOX`. Sua saída carrega `sender`, `subject`, `text`,
   `message_id`, `thread_id` e `rfc_message_id`. A caixa de correio é verificada a cada minuto,
   a menos que você escolha um intervalo mais longo na etapa.
2. **Ele precisa de uma resposta?** [`ai.classify`](../reference/workflow-nodes.md#model-steps)
   com três categorias, `needs_reply`, `fyi` (boletins informativos, recibos, notificações,
   agradecimentos) e `spam`, e `text` vinculado ao remetente, assunto e corpo. Defina **Confiança
   mínima**, por exemplo `0.7`: um e-mail sobre o qual o modelo está menos seguro sai por
   `unsure`, para que uma pessoa o decida em vez do modelo. A confiança do modelo é seu
   próprio relato e não é calibrada, então experimente o limite nos seus próprios e-mails com as
   [avaliações](../workflows.md#evals-for-a-model-step) da etapa.
3. **Junte os dois caminhos para uma resposta.** Conecte `needs_reply` e `unsure` a um
   [`logic.merge`](../reference/workflow-nodes.md#logic-if-and-logic-merge). `fyi`,
   `spam` e `other` terminam ali, ou levam ao que quer que os registre.
4. **Rascunhe a resposta.** [`knowledge.search`](../reference/workflow-nodes.md#knowledge-search)
   na coleção que contém suas respostas, com `query` vinculado ao assunto e
   corpo, depois [`ai.prompt`](../reference/workflow-nodes.md#model-steps) com o e-mail
   e as `sources` da pesquisa em seu prompt. Instruções que funcionam bem: responder no
   idioma do remetente, em texto simples, começar com uma saudação e terminar com uma despedida, usar
   as passagens e nunca inventar uma resposta, e escrever um espaço reservado como
   `[YOUR_ANSWER_HERE]` onde a resposta não é conhecida. O aprovador o preenche. Um
   [`agent.run`](../reference/workflow-nodes.md#agent-run) com a capacidade de conhecimento
   faz o mesmo em uma etapa.
5. **Revise-a.** [`human.approval`](../reference/workflow-nodes.md#human-approval) com
   `editable` ativado, `proposal` vinculado à resposta rascunhada, o próprio e-mail em `details`,
   e duas **escolhas**: `send` (**Enviar agora**) e `draft` (**Salvar como rascunho**). O
   aprovador edita o texto e pressiona o botão para o que deve acontecer com ele, ou
   **Rejeitar**.
6. **Escreva-a na caixa de correio.** Um
   [`mcp.call`](../reference/workflow-nodes.md#mcp-call) na conexão Google Workspace
   por escolha:

   | Escolha | Ferramenta | Argumentos |
   |---|---|---|
   | `send` | `send_gmail_message` | `thread_id`, `in_reply_to`, `body`, e `to` a partir do `sender` do gatilho |
   | `draft` | `draft_gmail_message` | `thread_id`, `in_reply_to`, `body` |

   Vincule `thread_id` a partir do `thread_id` do gatilho, `in_reply_to` a partir de seu
   `rfc_message_id`, e `body` a partir do `final` da saída da aprovação na porta dessa
   escolha. Deixe `references` de fora: o servidor deriva a cadeia por meio da
   mensagem sendo respondida. Deixe `subject` de fora e a resposta mantém o assunto do tópico.
   A ferramenta de envio recusa uma chamada sem `to` nem `reply_all` definido como `true`; a
   ferramenta de rascunho preenche `to` ela mesma. `user_google_email` é preenchido por um servidor
   executando com `MCP_ENABLE_OAUTH21=true`; no modo de usuário único, vincule-o ao
   endereço da caixa de correio.

   Escolher **Criar rascunho** ou **Enviar mensagem** do grupo Gmail do seletor de etapas abaixo do
   gatilho Gmail vincula `thread_id`, `in_reply_to` e, para um envio, `to` para você; vincule `body`
   você mesmo, e altere qualquer um deles como qualquer vínculo.

   Defina **Pedir aprovação** de ambas as etapas como **Nunca**. Uma pessoa aprovou o texto exato uma
   etapa atrás e, de outra forma, seria perguntada uma segunda vez.

Para um registro rápido, adicione um [registro rápido](../workflows.md#quick-log) a uma etapa: ele escreve uma
linha na página de Registros do fluxo de trabalho. Para manter um registro em uma tabela, adicione uma etapa de registro depois
de qualquer uma destas para escrever uma linha em uma [tabela](../virtual-tables.md), com a categoria, a
decisão e o texto enviado.

!!! warning "Um envio direto não tem proteção"

    `send_gmail_message` não aceita chave de idempotência, e o servidor a marca como uma
    escrita. Se a chamada for feita e nenhuma resposta voltar, a etapa termina **Incerta**
    e a execução aguarda uma pessoa: o e-mail pode ter saído ou não. Abra o
    tópico no Gmail e olhe antes de executar a etapa novamente. **Salvar como rascunho** não pode
    fazer isso: uma repetição só pode deixar um segundo rascunho. O servidor não tem ferramenta que envie
    um rascunho salvo, então um rascunho é enviado a partir do Gmail.

## Microsoft 365 { #microsoft-365 }

1. Gatilho **Outlook** ([`trigger.outlook`](../reference/workflow-nodes.md#trigger-outlook)).
   Sua saída carrega `message_id` e, para uma caixa de correio compartilhada, `mailbox`.
2. A mesma etapa de rascunho e a mesma `human.approval` editável acima.
3. **Faça o corpo da resposta.** Uma etapa **Mapear campos** ([`data.map`](../reference/workflow-nodes.md#data-map))
   constrói um campo, `reply_body`, do tipo `json` a partir do `final` da aprovação:

   ```text
   {Message: {body: {contentType: 'text', content: source.final}}}
   ```

   com `source` vinculado à etapa de aprovação; o resultado é `values.reply_body`.

   A própria orientação do servidor para
   `create-reply-draft` é passar o texto como `Message.body.contentType` e
   `Message.body.content`; um corpo fornecido substitui todo o corpo do rascunho, então
   o histórico citado não está nele.

   Confira os nomes de argumento no formulário da ferramenta
   no editor depois de escolher a ferramenta e atualizar suas ferramentas: o servidor
   os constrói a partir do Microsoft Graph, e eles não foram vistos em um servidor em execução.

4. [`mcp.call`](../reference/workflow-nodes.md#mcp-call) na conexão Microsoft 365,
   ferramenta `create-reply-draft`, com `messageId` vinculado a partir do
   `message_id` do gatilho e `body` vinculado a partir de `values.reply_body` da etapa acima. O Graph
   encadeia o próprio rascunho. Para uma caixa de correio compartilhada lida pelo gatilho, use
   `create-shared-mailbox-reply-draft`, adicionando `userId` vinculado a partir do
   `mailbox` do gatilho; o servidor precisa executar com `--org-mode`. O servidor registra
   seus parâmetros de caminho em camelCase e os exige.

5. *Opcional.* Para enviar o rascunho, primeiro leia seu id. O servidor responde com JSON
   dentro de seu `text`, não como dados `structured`, então uma
   etapa [`code.python.simple`](../reference/workflow-nodes.md#python) o extrai:
   vincule `args.text` ao `text` da etapa de criação e execute

   ```python
   import json
   json.loads(args['text'])['id']
   ```

   Não execute o servidor com `--toon`: sua saída então não é JSON. Depois chame
   `send-draft-message` com `messageId` vinculado ao `result` dessa etapa
   (`send-shared-mailbox-draft` para uma caixa de correio compartilhada, que também aceita `userId`
   vinculado a partir do `mailbox` do gatilho).

Defina **Pedir aprovação** de cada etapa `mcp.call` como **Nunca** depois de uma aprovação
editável. Quando nada foi aprovado antes da etapa, mantenha o padrão, **Antes de uma
ferramenta que pode alterar algo**. Essa política pergunta antes de qualquer ferramenta que o servidor não
marca como somente leitura, então ela pergunta antes de `create-reply-draft` e antes do
`draft_gmail_message` do Gmail também.

### O que uma repetição faz { #what-a-repeat-does }

Nenhum dos servidores aceita uma chave de idempotência, então deixe **Argumento de chave de idempotência**
vazio nessas etapas. As receitas abaixo tornam uma repetição inofensiva sem uma.

- **Microsoft 365: criar, depois enviar pelo id do rascunho.** Um segundo
  `send-draft-message` para o mesmo rascunho falha, porque um rascunho enviado saiu de
  Rascunhos; ele não envia um segundo e-mail. Um `create-reply-draft` repetido pode deixar um
  rascunho sobressalente e nunca um segundo e-mail enviado. Se a etapa de envio quebrar depois de ser
  chamada, ela termina **Incerta**: olhe em Itens Enviados, depois execute-a novamente. Uma reexecução de um
  envio que tinha saído falha em vez de enviar novamente.
- **Gmail: Salvar como rascunho.** Uma repetição deixa no máximo um segundo rascunho.
- **Gmail: Enviar agora** não tem tal proteção; veja o aviso acima.

Uma falha antes da chamada — o servidor fora do ar, a conexão recusada — é
repetida sozinha. Depois de uma chamada sem chave a uma ferramenta que o servidor não marca como
somente leitura, a etapa nunca é repetida sozinha. A
[referência de `mcp.call`](../reference/workflow-nodes.md#mcp-call) tem a regra.

## Segurança { #safety }

E-mail é entrada de fora, e pode carregar instruções destinadas ao modelo; a própria documentação
do servidor Google Workspace avisa disso. Mantenha a etapa de aprovação
entre a etapa de rascunho e a caixa de correio, e não dê ao agente de rascunho uma ferramenta
que possa escrever.

Anexos chegam ao fluxo de trabalho como arquivos, mas uma resposta escrita dessa maneira não carrega nenhum.

## Confira { #check-it }

- Um rascunho ou uma resposta enviada aparece no tópico original na caixa de correio; uma enviada também alcança o remetente.
- `In-Reply-To` na mensagem enviada ou rascunhada é igual ao
  `rfc_message_id` do gatilho.
- Edite o texto na aprovação e confira se o texto editado, não a proposta,
  é o que cai na caixa de correio.
- Pressione **Salvar como rascunho** uma vez e **Enviar agora** uma vez, e confira se cada um fez apenas
  o que seu botão diz.
- Envie um boletim informativo e confira se ele não inicia nenhuma aprovação.
- Rejeite a aprovação e confira se nada é escrito.

E-mail enviado à caixa de correio a partir de seu próprio endereço é rotulado SENT, e o gatilho pula
e-mail SENT, então teste com e-mail de outra conta.

## Próximos passos a partir da mesma conexão { #next-steps-from-the-same-connection }

- **Google Calendar:** `query_freebusy`, `get_events`, `manage_event`.
- **Google Drive:** `search_drive_files`, `get_drive_file_content`.
- **Google Sheets:** `append_table_rows`, `read_sheet_values`.
- **Calendário do Microsoft 365:** `list-calendar-events`, `create-calendar-event`.

Outra rota Microsoft existe: o servidor hospedado **Microsoft Work IQ** responde
perguntas entre e-mail, reuniões, chats e arquivos, mas bloqueia alterações até um administrador
de tenant (organização) permiti-las. Veja [Microsoft 365 e Outlook](../mcp.md#outlook-setup).
