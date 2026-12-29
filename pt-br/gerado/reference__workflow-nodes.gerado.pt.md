<!-- diretiva: app.workflows.contracts.io.WorkflowInputPayload -->

### `WorkflowInputPayload` { #app.workflows.contracts.io.WorkflowInputPayload }

Com o que uma execução (run) foi iniciada, como `core.input` o entrega ao grafo.

`payload` é o que a superfície invocadora tiver fornecido — um corpo de API, uma mensagem de
chat, o JSON de um webhook, o snapshot de um registro de tabela — sem tipo aqui porque
o grafo, não o nó, decide seu formato: um vínculo lê um campo dele
por caminho e é verificado contra o alvo quando a execução despacha.
`source` é a página que iniciou a execução, quando uma página o fez; `None` caso contrário.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `payload` | `dict[str, Any]` | `` |  |
| `triggered_by` | `str` | `` |  |
| `source` | `RunSource | None` | `` | A página a partir da qual a execução foi iniciada, quando uma página a iniciou |

<!-- diretiva: app.workflows.contracts.fields.InputField -->

### `InputField` { #app.workflows.contracts.fields.InputField }

Um valor com o qual uma execução começa, pedido pelo nome no diálogo Executar.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `name` | `str` | `` | A chave na entrada da execução, e em payload para um vínculo |
| `label` | `str | None` | `` | Mostrado no formulário Executar |
| `type` | `InputFieldType` | `'text'` |  |
| `required` | `bool` | `True` |  |
| `description` | `str | None` | `` |  |
| `options` | `list[str]` | `` | O que uma escolha oferece |
| `from_link` | `FromLink` | `` | Se a página de um formulário preenche o campo a partir do parâmetro de consulta de seu link com o mesmo nome |

<!-- diretiva: app.workflows.nodes._triggers.ChatTriggerOutput -->

### `ChatTriggerOutput` { #app.workflows.nodes._triggers.ChatTriggerOutput }

A mensagem que um membro enviou no chat, e para onde a resposta vai.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `prompt` | `str` | `` |  |
| `conversation_id` | `UUID` | `` |  |
| `user_id` | `UUID | None` | `None` |  |

<!-- diretiva: app.workflows.nodes._triggers.WebhookTriggerOutput -->

### `WebhookTriggerOutput` { #app.workflows.nodes._triggers.WebhookTriggerOutput }

Uma entrega assinada: seu corpo JSON e o id que o remetente deu a ela.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `body` | `dict[str, Any]` | `` |  |
| `delivery_id` | `str` | `` |  |

<!-- diretiva: app.workflows.nodes._triggers.ScheduleTriggerConfig -->

### `ScheduleTriggerConfig` { #app.workflows.nodes._triggers.ScheduleTriggerConfig }

Com que frequência o fluxo de trabalho (workflow) executa, e com o que cada execução começa.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `schedule_kind` | `Literal['interval', 'cron']` | `'interval'` |  |
| `interval_seconds` | `int | None` | `` | Segundos entre execuções, pelo menos um minuto |
| `cron_expression` | `str | None` | `` | Cinco campos, no fuso horário do fluxo de trabalho (UTC, a menos que suas configurações nomeiem outro), como 0 9 * * 1-5 |
| `input` | `dict[str, Any]` | `` | Com o que cada execução começa, como JSON |

<!-- diretiva: app.workflows.nodes._triggers.ScheduleTriggerOutput -->

### `ScheduleTriggerOutput` { #app.workflows.nodes._triggers.ScheduleTriggerOutput }

Quando o disparo (tick) ocorreu, e a entrada com a qual o agendamento inicia cada execução.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `fired_at` | `datetime` | `` |  |
| `input` | `dict[str, Any]` | `` |  |

<!-- diretiva: app.workflows.nodes._triggers.TableRecordTriggerConfig -->

### `TableRecordTriggerConfig` { #app.workflows.nodes._triggers.TableRecordTriggerConfig }

Qual tabela, quais eventos de seus registros, e quais registros, iniciam o fluxo de trabalho.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `table` | `TableIORef` | `` | A tabela, e as colunas cuja mudança o inicia — de qualquer coluna quando nenhuma é escolhida. |
| `events` | `tuple[RecordEvent, ...]` | `` | Adicionado, alterado ou excluído. Uma mudança o inicia só quando uma das colunas escolhidas da tabela mudou, quando colunas são escolhidas. |
| `filters` | `list[RecordFilter]` | `` | Cada um deve valer no registro — como ele foi adicionado ou alterado para, ou como ele era antes de ser excluído |

<!-- diretiva: app.workflows.nodes._triggers.TableRecordTriggerOutput -->

### `TableRecordTriggerOutput` { #app.workflows.nodes._triggers.TableRecordTriggerOutput }

O registro sobre o qual o evento é: seus valores por id de coluna e por rótulo, quem o fez,
e — para uma mudança ou uma exclusão — o que ele guardava antes.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `table_id` | `UUID` | `` |  |
| `record_id` | `UUID` | `` |  |
| `event` | `RecordEvent` | `'created'` |  |
| `values` | `dict[str, Any]` | `` |  |
| `fields` | `dict[str, Any]` | `` |  |
| `before` | `dict[str, Any] | None` | `` | Os valores de uma mudança ou de uma exclusão antes dela, por id de coluna |
| `changed` | `list[str]` | `` | As colunas de uma mudança que mudaram, por rótulo |
| `author_id` | `UUID | None` | `None` |  |

<!-- diretiva: app.workflows.nodes.trigger_form._handler.FormTriggerConfig -->

### `FormTriggerConfig` { #app.workflows.nodes.trigger_form._handler.FormTriggerConfig }

A página que um formulário mostra, e os campos que ele pede.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `input_schema` | `None` | `None` |  |
| `title` | `str` | `` | O título da página |
| `description` | `str | None` | `` | Mostrado sob o título: para que o formulário serve |
| `submit_label` | `str` | `` | As palavras do botão |
| `success_message` | `str` | `` | O que a página diz uma vez que as respostas entraram |
| `appearance` | `FormAppearance` | `` |  |

<!-- diretiva: app.workflows.nodes.trigger_github._handler.GithubTriggerConfig -->

### `GithubTriggerConfig` { #app.workflows.nodes.trigger_github._handler.GithubTriggerConfig }

Qual repositório, e quais de seus eventos, iniciam o fluxo de trabalho.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `repository` | `str` | `` | O repositório, como owner/name |
| `events` | `tuple[GithubEvent, ...]` | `` | Os eventos do GitHub que o iniciam |
| `actions` | `tuple[GithubAction, ...]` | `` | Como opened ou closed; qualquer ação quando vazio. Um push não tem nenhuma |
| `register_with_account` | `bool` | `` | Registrá-lo no repositório pela conta GitHub conectada da organização, quando uma está conectada com permissão para gerenciar webhooks |

#### `takes`

Se uma entrega de `event` e `action` em `repository` inicia o fluxo de trabalho.

<!-- diretiva: app.workflows.nodes._triggers.GithubTriggerOutput -->

### `GithubTriggerOutput` { #app.workflows.nodes._triggers.GithubTriggerOutput }

Uma entrega do GitHub: qual evento e ação, onde, por quem, e tudo dela.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `event` | `str` | `` | O nome de evento do GitHub, como issues ou pull_request |
| `action` | `str | None` | `` | O que aconteceu, como opened |
| `repository` | `str` | `` | O repositório, como owner/name |
| `sender` | `str | None` | `` | O login de quem quer que o tenha feito |
| `delivery_id` | `str` | `` |  |
| `payload` | `dict[str, Any]` | `` | O corpo JSON inteiro da entrega, como o GitHub o enviou |

<!-- diretiva: app.workflows.nodes.trigger_gmail._handler.GmailTriggerConfig -->

### `GmailTriggerConfig` { #app.workflows.nodes.trigger_gmail._handler.GmailTriggerConfig }

Quais mensagens iniciam o fluxo de trabalho; cada nova quando nada está definido.

O mesmo filtro que o gatilho Gmail de um agente aplica, lido pelo mesmo combinador. Um
filtro de remetente também precisa que a mensagem passe na verificação de remetente autenticado
(DMARC, ou uma assinatura DKIM do domínio do remetente).

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `subject_contains` | `str | None` | `` | Uma palavra ou frase no assunto, ignorando maiúsculas |
| `sender_contains` | `str | None` | `` | Correspondido só contra o endereço do remetente, nunca o nome de exibição, ignorando maiúsculas: @acme.com é exatamente esse domínio (não seus subdomínios), um endereço completo é esse endereço, outro texto é parte do endereço. Precisa de e-mail que o domínio do remetente autenticou |
| `label` | `str | None` | `` | Um dos rótulos da caixa de correio, exatamente, como INBOX ou IMPORTANT. E-mail rotulado SENT, DRAFT, SPAM ou TRASH é pulado, a menos que isto nomeie esse rótulo |

<!-- diretiva: app.workflows.nodes._triggers.EmailTriggerOutput -->

### `EmailTriggerOutput` { #app.workflows.nodes._triggers.EmailTriggerOutput }

Uma mensagem que chegou na caixa de correio conectada.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `message_id` | `str` | `` | O próprio id da caixa de correio para a mensagem |
| `sender` | `str` | `` | O cabeçalho From, nome e endereço |
| `to` | `str` | `` | O cabeçalho To |
| `subject` | `str` | `''` |  |
| `text` | `str` | `` | O corpo em texto simples, até onde foi lido |
| `snippet` | `str` | `` | A pré-visualização curta da caixa de correio dele |
| `labels` | `list[str]` | `` | Os rótulos da caixa de correio nele |
| `thread_id` | `str` | `` | A própria chave de conversa da caixa de correio |
| `rfc_message_id` | `str` | `` | O cabeçalho Message-ID, com colchetes angulares |
| `in_reply_to` | `str` | `` | A mensagem que esta responde, com colchetes angulares |
| `references` | `list[str]` | `` | Os Message-IDs anteriores da conversa, mais antigos primeiro |
| `received_at` | `datetime | None` | `` | Quando a caixa de correio o recebeu |
| `html` | `str` | `` | O corpo HTML, até onde foi lido |
| `mailbox` | `str` | `` | A caixa de correio compartilhada da qual ele foi lido; vazio para a própria da conta |
| `attachments` | `list[MailAttachment]` | `` |  |

<!-- diretiva: app.workflows.nodes._triggers.MailAttachment -->

### `MailAttachment` { #app.workflows.nodes._triggers.MailAttachment }

Um anexo que a mensagem listou, e o arquivo armazenado quando o gatilho o preparou.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `attachment_id` | `str` | `` | O próprio id da caixa de correio para o anexo |
| `name` | `str` | `` |  |
| `content_type` | `str` | `` | O tipo que o remetente declarou |
| `byte_size` | `int | None` | `` | O tamanho que a caixa de correio declarou |
| `stored` | `bool` | `` | Se o gatilho o armazenou como um arquivo desta execução |
| `file` | `FileRef | None` | `` | O arquivo armazenado, quando armazenado |
| `reason` | `AttachmentSkip | None` | `` | Por que ele não foi armazenado |

<!-- diretiva: app.workflows.nodes.trigger_outlook._handler.OutlookTriggerConfig -->

### `OutlookTriggerConfig` { #app.workflows.nodes.trigger_outlook._handler.OutlookTriggerConfig }

Qual pasta é lida, e quais de suas mensagens iniciam o fluxo de trabalho.

O mesmo filtro que o gatilho Outlook de um agente aplica, lido pelo mesmo combinador:
cada chave aqui é uma que aquele gatilho aceita. Um filtro de remetente também precisa que a
mensagem passe na verificação de remetente autenticado (DMARC, uma assinatura DKIM do
domínio do remetente, ou e-mail de dentro do tenant).

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `folder` | `str` | `` | Uma pasta bem conhecida (inbox, archive, junkemail) ou o nome de exibição de uma pasta de nível superior, que é onde uma regra de e-mail arquiva o e-mail a ler |
| `mailbox` | `str | None` | `` | Uma caixa de correio compartilhada que a conta conectada pode ler; vazio para a sua própria. Nomear uma leva a permissão para gerenciar conexões |
| `subject_contains` | `str | None` | `` | Uma palavra ou frase no assunto, ignorando maiúsculas |
| `sender_contains` | `str | None` | `` | Correspondido só contra o endereço do remetente, nunca o nome de exibição, ignorando maiúsculas: @acme.com é exatamente esse domínio (não seus subdomínios), um endereço completo é esse endereço, outro texto é parte do endereço. Precisa de e-mail que o domínio do remetente autenticou |
| `has_attachments` | `bool | None` | `` | Só e-mail com (ou sem) anexos |
| `importance` | `Literal['low', 'normal', 'high'] | None` | `` | A importância que o remetente definiu |
| `category` | `str | None` | `` | Uma das categorias Outlook da mensagem, ignorando maiúsculas |

<!-- diretiva: app.workflows.nodes.trigger_channel_message._handler.ChannelMessageTriggerConfig -->

### `ChannelMessageTriggerConfig` { #app.workflows.nodes.trigger_channel_message._handler.ChannelMessageTriggerConfig }

As mensagens de qual bot iniciam o fluxo de trabalho, e quais delas.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `bot_id` | `UUID` | `` | Qual dos bots Slack, Mattermost ou Telegram da organização inicia o fluxo de trabalho |
| `chat_types` | `tuple[ChatType, ...]` | `` | Mensagens diretas, canais e grupos, ou ambos |
| `text_contains` | `str | None` | `` | Uma palavra ou frase, ignorando maiúsculas; cada mensagem quando vazio |

#### `takes`

Se uma mensagem em um chat `chat_type` dizendo `text` inicia o fluxo de trabalho.

<!-- diretiva: app.workflows.nodes._triggers.ChannelMessageTriggerOutput -->

### `ChannelMessageTriggerOutput` { #app.workflows.nodes._triggers.ChannelMessageTriggerOutput }

Uma mensagem para o bot: o que ela disse, quem a disse, e onde respondê-la.

`channel_id` e `thread_id` são o que uma etapa Enviar uma mensagem da mesma
plataforma recebe, então uma resposta volta para a conversa da qual a mensagem veio.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `platform` | `str` | `` |  |
| `bot_id` | `UUID` | `` |  |
| `channel_id` | `str` | `` |  |
| `thread_id` | `str` | `` | A conversa, ou vazio para o próprio chat |
| `chat_type` | `Literal['private', 'group']` | `` |  |
| `message_id` | `str | None` | `None` |  |
| `text` | `str` | `` |  |
| `sender` | `ChannelSender` | `` |  |

<!-- diretiva: app.workflows.nodes._triggers.WorkflowFailedTriggerOutput -->

### `WorkflowFailedTriggerOutput` { #app.workflows.nodes._triggers.WorkflowFailedTriggerOutput }

A execução que falhou: qual fluxo de trabalho, qual etapa, e com qual erro.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `run_id` | `UUID` | `` |  |
| `workflow_id` | `UUID` | `` |  |
| `workflow_name` | `str` | `` |  |
| `step_id` | `UUID | None` | `None` |  |
| `step_name` | `str | None` | `None` |  |
| `error` | `FailedRunError` | `` |  |

<!-- diretiva: app.workflows.contracts.io.WorkflowOutputPayload -->

### `WorkflowOutputPayload` { #app.workflows.contracts.io.WorkflowOutputPayload }

Com o que uma execução responde, como `core.output` o registra.

Os mesmos campos que `agent.run` produz, então o caso comum — um agente alimentando
a resposta do fluxo de trabalho — verifica tipos sem nada no meio. Cada campo é
opcional: um fluxo de trabalho que só escreve em uma tabela ainda termina, sem nada
a dizer.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `text` | `str | None` | `None` |  |
| `sources` | `tuple[SourceRef, ...]` | `()` |  |
| `artifacts` | `tuple[FileRef, ...]` | `()` |  |
| `structured` | `dict[str, Any] | None` | `None` |  |

<!-- diretiva: app.workflows.nodes.webhook_respond.WebhookRespondConfig -->

### `WebhookRespondConfig` { #app.workflows.nodes.webhook_respond.WebhookRespondConfig }

O status e os cabeçalhos com os quais a entrega é respondida.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `status_code` | `int` | `` | O status HTTP, 200 a 599. |
| `headers` | `dict[str, str]` | `` |  |

<!-- diretiva: app.workflows.nodes.data_map._handler.DataMapConfig -->

### `DataMapConfig` { #app.workflows.nodes.data_map._handler.DataMapConfig }

Os campos a construir, em ordem.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `mappings` | `tuple[FieldMapping, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.data_map._handler.FieldMapping -->

### `FieldMapping` { #app.workflows.nodes.data_map._handler.FieldMapping }

Um campo de saída: de onde seu valor vem, e em qual tipo ele se torna.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `target_field` | `str` | `` |  |
| `source_path` | `str` | `` | Uma expressão JMESPath sobre a entrada, por exemplo source.payload.email. |
| `coerce_to` | `Coercion` | `'json'` |  |
| `default` | `Any` | `None` |  |

<!-- diretiva: app.workflows.nodes.data_filter._handler.DataFilterConfig -->

### `DataFilterConfig` { #app.workflows.nodes.data_filter._handler.DataFilterConfig }

O que um item deve ser para ser mantido.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `condition` | `str` | `` | Uma expressão JMESPath sobre cada item, como item.score > `50` |

<!-- diretiva: app.workflows.nodes.data_combine._handler.DataCombineConfig -->

### `DataCombineConfig` { #app.workflows.nodes.data_combine._handler.DataCombineConfig }

Como as duas listas se tornam uma.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `mode` | `Literal['append', 'by_position', 'by_key']` | `'append'` |  |
| `key` | `str | None` | `` | O campo pelo qual os objetos das duas listas são correspondidos, para by_key |

<!-- diretiva: app.workflows.nodes.text_compare._handler.TextCompareConfig -->

### `TextCompareConfig` { #app.workflows.nodes.text_compare._handler.TextCompareConfig }

Como pontuar os dois textos e o que ignorar ao fazê-lo.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `method` | `Method` | `` | O que é contado: caracteres, palavras em comum, ou linhas inalteradas |
| `ignore_case` | `bool` | `` | Tratar maiúsculas e minúsculas como iguais |
| `ignore_whitespace` | `bool` | `` | Colapsar espaçamento dentro de uma linha, cortar cada linha e descartar linhas em branco; quebras de linha ainda contam |
| `ignore_punctuation` | `bool` | `` | Deixar a pontuação de fora |
| `strip_quoted` | `bool` | `` | Descartar linhas de resposta citadas, a atribuição e qualquer coisa depois de uma assinatura |

<!-- diretiva: app.workflows.nodes.text_compare._handler.TextCompareOutput -->

### `TextCompareOutput` { #app.workflows.nodes.text_compare._handler.TextCompareOutput }

A pontuação, quanto mudou, e o que foi contado.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `score` | `float` | `` | Quão parecidos os textos são: 1 o mesmo, 0 nada em comum |
| `changed_ratio` | `float` | `` | Quanto difere: 1 menos a pontuação |
| `method` | `Method` | `` | O método que produziu a pontuação |
| `unit` | `Unit` | `` | O que o método contou: caracteres, tokens ou linhas |
| `a_units` | `int` | `` | Quantas unidades o primeiro texto tem, depois de normalizar |
| `b_units` | `int` | `` | Quantas unidades o segundo texto tem, depois de normalizar |

<!-- diretiva: app.workflows.nodes.html_parse._handler.HtmlParseConfig -->

### `HtmlParseConfig` { #app.workflows.nodes.html_parse._handler.HtmlParseConfig }

O que retirar da página e como resolver seus links.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `selector` | `str | None` | `` | Os elementos a retirar, como em uma folha de estilo — por exemplo `table.prices td` ou `a.download`. Vazio não retira nada. |
| `max_matches` | `int` | `` | Quantos elementos retirados ele repassa |
| `base_url` | `str | None` | `` | Links relativos são resolvidos contra ela. Ela nunca é buscada. |
| `max_chars` | `int` | `` | O texto legível é cortado neste comprimento |

<!-- diretiva: app.workflows.nodes.html_parse._handler.HtmlParseOutput -->

### `HtmlParseOutput` { #app.workflows.nodes.html_parse._handler.HtmlParseOutput }

O título e o texto da página, seus links e o que o seletor retirou.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `title` | `str | None` | `` | O `<title>` da página, ou nenhum |
| `text` | `str` | `` | O texto legível como Markdown, sem scripts, estilos ou menus |
| `text_truncated` | `bool` | `` | Se o texto foi cortado no comprimento configurado |
| `links` | `list[HtmlLink]` | `` | Cada link uma vez, em ordem de documento, no máximo 500 |
| `links_truncated` | `bool` | `` | Se a página tinha mais links do que os mantidos |
| `matches` | `list[HtmlMatch]` | `` | Os elementos que o seletor retirou, em ordem de documento; nenhum sem um seletor |
| `match_count` | `int` | `` | Quantos elementos o seletor retirou antes do corte |

<!-- diretiva: app.workflows.nodes.transform._handler.EditFieldsConfig -->

### `EditFieldsConfig` { #app.workflows.nodes.transform._handler.EditFieldsConfig }

Os campos a definir e os campos a remover, em cada item.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `set` | `tuple[SetField, ...]` | `` |  |
| `remove` | `tuple[FieldPath, ...]` | `` |  |
| `only_set` | `bool` | `` | Manter só os campos definidos aqui, descartando cada outro |

<!-- diretiva: app.workflows.nodes.transform._handler.SummarizeConfig -->

### `SummarizeConfig` { #app.workflows.nodes.transform._handler.SummarizeConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `group_by` | `tuple[FieldPath, ...]` | `` |  |
| `summaries` | `tuple[Summary, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.transform._handler.DateTimeConfig -->

### `DateTimeConfig` { #app.workflows.nodes.transform._handler.DateTimeConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `operation` | `Literal['now', 'add', 'subtract', 'format']` | `'now'` |  |
| `amount` | `int` | `` |  |
| `unit` | `Unit` | `'days'` |  |
| `format` | `str` | `` | Como escrevê-lo, como %d.%m.%Y |
| `timezone` | `str | None` | `` | Um fuso horário IANA, como Europe/Warsaw. Vazio: o próprio do fluxo de trabalho |

<!-- diretiva: app.workflows.nodes.logic_if._handler.LogicIfConfig -->

### `LogicIfConfig` { #app.workflows.nodes.logic_if._handler.LogicIfConfig }

A decisão, como uma expressão JMESPath sobre `{"value": ...}`.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `condition` | `str` | `` | Uma expressão JMESPath sobre a entrada, lida por veracidade — por exemplo value.status == 'approved'. |

<!-- diretiva: app.workflows.nodes.logic_merge._handler.LogicMergeConfig -->

### `LogicMergeConfig` { #app.workflows.nodes.logic_merge._handler.LogicMergeConfig }

Como a mesclagem espera, e como cada ramo é chamado quando ela espera por todos.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `wait_for` | `Literal['one', 'all']` | `` | `one`: o ramo que executou, repassado como `value`. `all`: cada ramo, repassado pelo nome como `branches` |
| `branch_keys` | `tuple[MergeBranchKey, ...]` | `` | Um nome para cada ramo que entra. Um ramo sem nenhum é chamado pela etapa da qual ele sai, ou pelo ramo do Split |

<!-- diretiva: app.workflows.nodes.logic_merge._handler.MergeBranchKey -->

### `MergeBranchKey` { #app.workflows.nodes.logic_merge._handler.MergeBranchKey }

O nome pelo qual um ramo que entra é conhecido em `branches`.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `source_node_id` | `UUID` | `` | A etapa da qual o ramo sai |
| `source_port` | `str` | `` | A porta pela qual ele sai |
| `key` | `str` | `` | O nome do ramo em `branches` |

<!-- diretiva: app.workflows.nodes.logic_merge._handler.LogicMergeOutput -->

### `LogicMergeOutput` { #app.workflows.nodes.logic_merge._handler.LogicMergeOutput }

O que alcançou a mesclagem: o ramo que executou, ou cada ramo pelo nome.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `value` | `dict[str, Any] | None` | `None` |  |
| `branches` | `dict[str, dict[str, Any] | None] | None` | `None` |  |

<!-- diretiva: app.workflows.nodes.logic_split._handler.LogicSplitConfig -->

### `LogicSplitConfig` { #app.workflows.nodes.logic_split._handler.LogicSplitConfig }

Os ramos para os quais a execução é enviada junta.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `branches` | `tuple[SplitBranch, ...]` | `` | Os ramos, cada um uma porta de saída nomeada; pelo menos dois, cada um com seu próprio nome |

<!-- diretiva: app.workflows.nodes.logic_switch._handler.LogicSwitchConfig -->

### `LogicSwitchConfig` { #app.workflows.nodes.logic_switch._handler.LogicSwitchConfig }

As regras, tentadas em ordem; a primeira que vale vence.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `rules` | `tuple[SwitchRule, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.logic_switch._handler.LogicSwitchOutput -->

### `LogicSwitchOutput` { #app.workflows.nodes.logic_switch._handler.LogicSwitchOutput }

Qual ramo foi tomado, e o valor que o decidiu, repassado inalterado.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `branch` | `str` | `` |  |
| `value` | `Any` | `None` |  |

<!-- diretiva: app.workflows.nodes.knowledge_search._handler.KnowledgeSearchConfig -->

### `KnowledgeSearchConfig` { #app.workflows.nodes.knowledge_search._handler.KnowledgeSearchConfig }

Quais coleções pesquisar, e quantas passagens retornar.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `collection_ids` | `tuple[UUID, ...]` | `` | As coleções de conhecimento a pesquisar. |
| `top_k` | `int` | `` | O máximo de passagens a retornar. |

<!-- diretiva: app.workflows.contracts.io.SourceRef -->

### `SourceRef` { #app.workflows.contracts.io.SourceRef }

Uma passagem recuperada, como um nó a repassa em vez de como um modelo a lê.

O que `knowledge.search` produz e `agent.run`/`core.output` carregam:
campos tipados aos quais um nó posterior pode se vincular, não uma string de citação formatada.
`content` é o trecho correspondido; a página e o trecho o localizam.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `document_id` | `str | None` | `None` |  |
| `filename` | `str` | `` |  |
| `collection` | `str` | `` |  |
| `page` | `int | None` | `None` | A página ou slide em que a passagem está, ou `None` para um formato sem páginas (Markdown, texto simples, HTML, `.docx`, planilhas, imagens). |
| `chunk` | `int | None` | `None` |  |
| `score` | `float` | `` |  |
| `content` | `str` | `` |  |

<!-- diretiva: app.workflows.nodes.knowledge_add._handler.KnowledgeAddConfig -->

### `KnowledgeAddConfig` { #app.workflows.nodes.knowledge_add._handler.KnowledgeAddConfig }

Em quais coleções o documento entra.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `collection_ids` | `tuple[UUID, ...]` | `` | As coleções de conhecimento às quais adicionar o documento. |

<!-- diretiva: app.workflows.nodes.ai_classify._handler.AiClassifyConfig -->

### `AiClassifyConfig` { #app.workflows.nodes.ai_classify._handler.AiClassifyConfig }

As categorias, em ordem, e qualquer outra coisa que o modelo deva saber.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `categories` | `tuple[Category, ...]` | `` |  |
| `instructions` | `str` | `` | Qualquer outra coisa que o modelo deva ponderar, como qual categoria vence um empate. |
| `min_confidence` | `float | None` | `` | Abaixo disto a etapa sai por sua porta unsure em vez de pela categoria. Vazio, ele sempre sai pela categoria. |

<!-- diretiva: app.workflows.nodes.ai_classify._handler.AiClassifyOutput -->

### `AiClassifyOutput` { #app.workflows.nodes.ai_classify._handler.AiClassifyOutput }

A categoria escolhida, por quê, e o texto repassado inalterado.

`confidence` é preenchido só quando a etapa tem um `min_confidence`, e `unsure`
é verdadeiro quando ele caiu abaixo desse mínimo, então a etapa saiu por sua porta `unsure`.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `category` | `str` | `` |  |
| `reason` | `str` | `` |  |
| `text` | `str` | `` |  |
| `confidence` | `float | None` | `` | A própria estimativa do modelo, de 0 a 1, de que a categoria está certa. Seu relato, não uma probabilidade medida. Null quando ele não deu nenhuma. |
| `unsure` | `bool` | `` | Se a confiança estava abaixo do mínimo da etapa, então a etapa saiu por unsure. |

<!-- diretiva: app.workflows.nodes._decide.DecisionConfig -->

### `DecisionConfig` { #app.workflows.nodes._decide.DecisionConfig }

A pergunta, o modelo que a responde, e quão certo ele deve estar.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `question` | `str` | `` | O que é decidido sobre o texto, perguntado do jeito que uma pessoa perguntaria |
| `model_profile_id` | `UUID | None` | `` | Um perfil de modelo de decisão nativo. Configurações existentes com chave TypeSafe continuam suportadas. |
| `secret_id` | `UUID | None` | `` | Uma chave de API TypeSafe do cofre (vault) |
| `model` | `str` | `` | Qual Jev responde: a versão móvel, a prévia, ou uma versão fixada |
| `min_confidence` | `float` | `` | Abaixo disto a etapa desce por sua porta unsure em vez de agir sobre a resposta |

<!-- diretiva: app.workflows.nodes.decide_choose._handler.ChooseConfig -->

### `ChooseConfig` { #app.workflows.nodes.decide_choose._handler.ChooseConfig }

A pergunta, e as opções a partir das quais ela é respondida.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `options` | `list[DecisionOption]` | `` |  |

<!-- diretiva: app.workflows.nodes.decide_score._handler.ScoreConfig -->

### `ScoreConfig` { #app.workflows.nodes.decide_score._handler.ScoreConfig }

A pergunta, e o que cada nível da rubrica significa, mais baixo primeiro.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `levels` | `list[str]` | `` | O que cada nível significa, de 0 para cima — 'não urgente', 'urgente', ... |

<!-- diretiva: app.workflows.nodes._channels.ChannelBotConfig -->

### `ChannelBotConfig` { #app.workflows.nodes._channels.ChannelBotConfig }

Como qual bot a etapa age.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `bot_id` | `UUID` | `` | Como qual dos bots de canal da organização esta etapa age |

<!-- diretiva: app.workflows.nodes.channel_read._handler.ChannelReadConfig -->

### `ChannelReadConfig` { #app.workflows.nodes.channel_read._handler.ChannelReadConfig }

O bot, e quantas mensagens ler.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `limit` | `int` | `` | No máximo esta quantidade |

<!-- diretiva: app.workflows.nodes.channel_read._handler.ChannelReadOutput -->

### `ChannelReadOutput` { #app.workflows.nodes.channel_read._handler.ChannelReadOutput }

As mensagens, mais antigas primeiro.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `messages` | `tuple[ChannelMessage, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.channel_members._handler.ChannelMembersOutput -->

### `ChannelMembersOutput` { #app.workflows.nodes.channel_members._handler.ChannelMembersOutput }

As pessoas no canal.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `members` | `tuple[ChannelPerson, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.channel_find._handler.ChannelFindOutput -->

### `ChannelFindOutput` { #app.workflows.nodes.channel_find._handler.ChannelFindOutput }

Os canais que correspondem.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `channels` | `tuple[ChannelFound, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.agent_run._handler.AgentRunConfig -->

### `AgentRunConfig` { #app.workflows.nodes.agent_run._handler.AgentRunConfig }

Qual agente responde — fixado do catálogo ou configurado aqui — e como.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `agent` | `AgentVersionPin | None` | `` | Um agente do catálogo, e a versão que esta etapa executa: uma fixa ou sempre a ao vivo. |
| `inline` | `AgentSpec | None` | `` | Um agente configurado nesta etapa — modelo, instruções, capacidades, conhecimento e servidores MCP — versionado com o fluxo de trabalho. |
| `max_cost_usd` | `float | None` | `` | O máximo que uma execução desta etapa pode gastar em requisições ao modelo, em USD. Vazio deixa só os limites do agente, do fluxo de trabalho e da organização. |
| `structured_output_schema` | `dict[str, Any] | None` | `` | O JSON Schema de um objeto com o qual o agente responde, no lugar de seu próprio formato de resposta. Vazio mantém o do agente. |

<!-- diretiva: app.workflows.nodes.agent_run._handler.AgentRunOutput -->

### `AgentRunOutput` { #app.workflows.nodes.agent_run._handler.AgentRunOutput }

A resposta do agente, as fontes que lhe foram dadas, e seu valor estruturado.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `text` | `str` | `` |  |
| `sources` | `tuple[SourceRef, ...]` | `()` |  |
| `artifacts` | `tuple[FileRef, ...]` | `()` |  |
| `structured` | `dict[str, Any] | None` | `None` |  |
| `agent_run_id` | `UUID | None` | `None` |  |

<!-- diretiva: app.workflows.nodes.http_request._handler.HttpRequestConfig -->

### `HttpRequestConfig` { #app.workflows.nodes.http_request._handler.HttpRequestConfig }

Para onde enviar a requisição, como, e o que aceitar de volta.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `method` | `HttpMethod` | `'GET'` |  |
| `url` | `str` | `` | Uma URL http ou https. Pode ser vinculada de uma etapa anterior. |
| `headers` | `dict[str, str]` | `` |  |
| `auth` | `HttpAuth` | `` |  |
| `timeout_seconds` | `float` | `` |  |
| `max_response_bytes` | `int` | `` |  |
| `idempotency_key_header` | `str | None` | `` | Enviar a chave de operação estável desta etapa neste cabeçalho (ex. Idempotency-Key), então uma nova tentativa que o outro lado reconhece é segura. |
| `on_error_status` | `Literal['fail', 'complete']` | `` | Se um status não-2xx faz a etapa falhar ou é retornado como sua saída. |
| `pagination` | `HttpPagination` | `` |  |

<!-- diretiva: app.workflows.nodes.http_request._handler.HttpAuth -->

### `HttpAuth` { #app.workflows.nodes.http_request._handler.HttpAuth }

Como a requisição se autentica, com um segredo do cofre em vez de um valor.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `kind` | `Literal['none', 'bearer', 'header', 'basic', 'query']` | `'none'` |  |
| `secret_id` | `UUID | None` | `` | Uma credencial HTTP do cofre, vinculada às origens para as quais ela pode ser enviada. |
| `header_name` | `str | None` | `` | Para `header`: o cabeçalho no qual o token é enviado, ex. X-Api-Key. |
| `header_prefix` | `str | None` | `` | Esquema opcional para um cabeçalho personalizado, ex. Token, enviado antes da chave como em Authorization: Token abc123. |
| `query_name` | `str | None` | `` | Para `query`: o parâmetro de URL no qual o token é enviado, ex. api_key. |

<!-- diretiva: app.workflows.nodes.http_request._handler.HttpPagination -->

### `HttpPagination` { #app.workflows.nodes.http_request._handler.HttpPagination }

Como um `GET` busca sua próxima página, e quando ele para.

`next_url` segue uma URL que a resposta referencia, `cursor` envia de volta um cursor que ela
referencia no parâmetro de consulta `param`, e `page` conta `param` para cima a partir de
`first_page`. Cada um é lido com uma expressão JMESPath sobre o corpo da página.
Os itens que `items_path` encontra em cada página são coletados, em ordem; a paginação
para quando não há próxima página, quando uma página não tem itens, ou em
`max_pages`.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `mode` | `Literal['none', 'next_url', 'cursor', 'page']` | `'none'` |  |
| `items_path` | `str | None` | `` | Onde os itens de cada página estão, por exemplo data ou results. |
| `next_path` | `str | None` | `` | Para next_url e cursor: onde a URL ou o cursor da próxima página está, por exemplo links.next ou meta.next_cursor. |
| `param` | `str | None` | `` | Para cursor e page: o parâmetro de consulta que o carrega. |
| `first_page` | `int` | `` |  |
| `max_pages` | `int` | `` | O máximo de páginas buscadas. |

<!-- diretiva: app.workflows.nodes.http_request._handler.HttpRequestOutput -->

### `HttpRequestOutput` { #app.workflows.nodes.http_request._handler.HttpRequestOutput }

O que voltou — o da última página, quando ele paginou — e os itens de cada página.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `items` | `list[Any] | None` | `` | Os itens de cada página, em ordem; null quando ele não paginou |
| `pages` | `int` | `` | Quantas páginas foram buscadas |
| `complete` | `bool` | `` | Falso quando ele parou em max_pages com mais a buscar |

<!-- diretiva: app.workflows.nodes.mcp_call._handler.McpCallConfig -->

### `McpCallConfig` { #app.workflows.nodes.mcp_call._handler.McpCallConfig }

Qual servidor, qual ferramenta, e quando uma pessoa aprova a chamada primeiro.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `connection_id` | `UUID` | `` | Um dos servidores MCP da organização. |
| `tool` | `str` | `` | A ferramenta a chamar, como o servidor a referencia. |
| `idempotency_key_argument` | `str | None` | `` | Enviar a chave de operação estável desta etapa como este argumento de ferramenta, quando a ferramenta o declara, então uma nova tentativa que o servidor reconhece é segura. |
| `approval` | `Literal['writes', 'all', 'none']` | `` | Antes de uma ferramenta que o servidor não marca como somente leitura, antes de cada chamada, ou nunca. |
| `approvers` | `tuple[UUID, ...]` | `` | Quem pode aprovar a chamada. Qualquer um que decide aprovações quando vazio. |
| `approver_groups` | `tuple[UUID, ...]` | `` | Qualquer membro atual com permissão de aprovação pode decidir. Grupos vazios ou excluídos não concedem acesso. |
| `timeout_seconds` | `int` | `` | Quanto tempo a ferramenta pode levar para responder. |
| `on_tool_error` | `Literal['fail', 'complete']` | `` | Se um erro com o qual a ferramenta responde faz a etapa falhar ou é sua saída. |

<!-- diretiva: app.workflows.nodes.mcp_call._handler.McpCallOutput -->

### `McpCallOutput` { #app.workflows.nodes.mcp_call._handler.McpCallOutput }

O que a ferramenta respondeu.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `text` | `str` | `` | O texto da resposta, cada parte de texto unida |
| `structured` | `dict[str, Any] | None` | `` | A resposta como dados, quando a ferramenta retorna alguns |
| `is_error` | `bool` | `` | Se a ferramenta respondeu com um erro |

<!-- diretiva: app.workflows.nodes.notification_send._handler.NotificationSendConfig -->

### `NotificationSendConfig` { #app.workflows.nodes.notification_send._handler.NotificationSendConfig }

Quem avisar, a manchete, e quais canais ela pode usar.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `recipients` | `tuple[UUID, ...]` | `` | Membros da organização para notificar. |
| `subject` | `str` | `` | A manchete da notificação. |
| `channels` | `tuple[NotificationChannel, ...]` | `` | Onde ela pode alcançá-los. As preferências de cada pessoa e a adesão explícita a canal privado ainda se aplicam; um fluxo de trabalho não pode selecionar um destino de chat para elas. |

<!-- diretiva: app.workflows.nodes.email_send._handler.EmailSendConfig -->

### `EmailSendConfig` { #app.workflows.nodes.email_send._handler.EmailSendConfig }

Qual conta SMTP o envia, e para onde as respostas vão.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `smtp_secret_id` | `UUID | None` | `` | Escolha uma conta SMTP do cofre, ou deixe vazio para usar o remetente da plataforma. |
| `reply_to` | `EmailStr | None` | `` | Para onde uma resposta vai. O endereço de resposta padrão do remetente quando vazio. |

<!-- diretiva: app.workflows.nodes.email_send._handler.EmailSendInput -->

### `EmailSendInput` { #app.workflows.nodes.email_send._handler.EmailSendInput }

Para quem ele vai, e o que ele diz — digitado ou vinculado de etapas anteriores.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `to` | `list[EmailStr]` | `` | Até dez endereços. Cada um recebe sua própria cópia. |
| `subject` | `str` | `` |  |
| `body` | `str` | `` | Texto simples. |
| `attachments` | `tuple[FileRef, ...]` | `` | Até cinco arquivos desta execução, 10 MB no total. Cada destinatário recebe os mesmos anexos. |

<!-- diretiva: app.workflows.nodes.email_send._handler.EmailSendOutput -->

### `EmailSendOutput` { #app.workflows.nodes.email_send._handler.EmailSendOutput }

Para quem o provedor aceitou o e-mail, e se ele realmente sai.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `sent_to` | `tuple[str, ...]` | `` |  |
| `delivered` | `bool` | `` | Falso quando o provedor de e-mail da implantação só registra e-mail |

<!-- diretiva: app.workflows.nodes.outlook_message_mark._handler.OutlookMessageMarkInput -->

### `OutlookMessageMarkInput` { #app.workflows.nodes.outlook_message_mark._handler.OutlookMessageMarkInput }

Qual mensagem, e o que fazer com ela.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `message_id` | `str` | `` | O message_id que o gatilho Outlook repassou |
| `mailbox` | `str` | `` | A caixa de correio da qual o gatilho o leu, sua saída mailbox; vazio para a própria da conta conectada |
| `categories` | `list[Category]` | `` | Adicionadas ao lado das que ela já tem. Crie-as no Outlook primeiro para dar-lhes uma cor; uma que o Outlook não conhece aparece sem uma |
| `mark_read` | `bool` | `` |  |
| `mark_unread` | `bool` | `` | Desligue Marcar como lida primeiro. Deixe ambas desligadas para preservar o estado atual. |
| `move_to_folder` | `str` | `` | Uma pasta bem conhecida (archive, deleteditems) ou um caminho de nomes de exibição (Inbox/Done), como o gatilho referencia uma; vazio a deixa onde ela está |

<!-- diretiva: app.workflows.nodes.outlook_message_mark._handler.OutlookMessageMarkOutput -->

### `OutlookMessageMarkOutput` { #app.workflows.nodes.outlook_message_mark._handler.OutlookMessageMarkOutput }

A mensagem depois da mudança, como etapas posteriores a endereçam.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `message_id` | `str` | `` | O id da mensagem depois de qualquer movimento; etapas posteriores usam isto |
| `mailbox` | `str` | `` | A caixa de correio compartilhada, como dada; vazio para a própria da conta |
| `categories` | `list[str]` | `` | As categorias da mensagem agora |

<!-- diretiva: app.workflows.nodes.human_approval._handler.HumanApprovalConfig -->

### `HumanApprovalConfig` { #app.workflows.nodes.human_approval._handler.HumanApprovalConfig }

O que é perguntado ao aprovador, quem pode decidir, e por quanto tempo a execução espera.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `title` | `str` | `` | A pergunta que o aprovador responde, como Enviar o reembolso? |
| `approvers` | `tuple[UUID, ...]` | `` | Quem pode decidir. Se tanto pessoas quanto grupos estão vazios, use a pessoa que executou o fluxo de trabalho ou seu proprietário para uma execução sem acompanhamento, com operadores de aprovação como alternativa de contingência. |
| `approver_groups` | `tuple[UUID, ...]` | `` | Qualquer membro atual com permissão de aprovação pode decidir. Grupos vazios ou excluídos não concedem acesso. |
| `timeout_hours` | `int | None` | `` | Quanto tempo a execução espera antes que a solicitação expire. Para sempre quando vazio. |
| `editable` | `bool` | `` | Mostrar a proposta vinculada em um editor; a versão que o aprovador aprova sai como final. |
| `proposal_label` | `str | None` | `` | Como a proposta é chamada, como Resposta. Proposal quando vazio. |
| `proposal_format` | `ProposalFormat` | `` | Se a proposta é texto simples ou Markdown. |
| `choices` | `tuple[ApprovalChoice, ...]` | `` | Oferecer estas em vez de um Aprovar simples: um botão e uma porta de saída cada, nesta ordem, e a etapa não tem porta approved. Vazio, a etapa aprova ou recusa. |

<!-- diretiva: app.workflows.nodes.human_approval._handler.HumanApprovalInput -->

### `HumanApprovalInput` { #app.workflows.nodes.human_approval._handler.HumanApprovalInput }

O que o aprovador lê antes de decidir, vinculado de uma etapa anterior.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `details` | `str | None` | `` |  |
| `proposal` | `str | None` | `` | O texto que o aprovador revisa, e edita quando a etapa é editável. |

<!-- diretiva: app.workflows.nodes.human_approval._handler.HumanApprovalOutput -->

### `HumanApprovalOutput` { #app.workflows.nodes.human_approval._handler.HumanApprovalOutput }

A decisão, e quem a tomou.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `decision` | `Literal['approved', 'rejected', 'expired']` | `` |  |
| `decided_by_user_id` | `UUID | None` | `None` |  |
| `decided_at` | `datetime | None` | `None` |  |
| `note` | `str | None` | `None` |  |
| `final` | `str | None` | `` | A versão que o aprovador aprovou. None para uma recusa ou uma expiração. |
| `original` | `str | None` | `` | A proposta que foi perguntada ao aprovador. |
| `edited` | `bool` | `` | Se final difere de original. |
| `choice` | `str | None` | `` | O id da escolha que o aprovador fez. None quando a etapa não tem escolhas, para uma recusa e para uma expiração. |

<!-- diretiva: app.workflows.nodes.flow_wait._handler.FlowWaitConfig -->

### `FlowWaitConfig` { #app.workflows.nodes.flow_wait._handler.FlowWaitConfig }

Quanto tempo esperar, quando nenhum horário até o qual esperar está vinculado, e se por uma chamada.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `seconds` | `int | None` | `` | Quanto tempo depois que a etapa é atingida para seguir; no máximo trinta dias. Esperando por uma chamada, o tempo máximo de espera por ela |
| `until_called` | `bool` | `` | Seguir quando o endereço que uma etapa Link de retomada dá é chamado, repassando o que lhe foi enviado |

<!-- diretiva: app.workflows.nodes.flow_wait._handler.FlowWaitOutput -->

### `FlowWaitOutput` { #app.workflows.nodes.flow_wait._handler.FlowWaitOutput }

Quando a espera terminou, e o que uma chamada ao link de retomada enviou.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `waited_until` | `datetime` | `` |  |
| `called` | `bool` | `False` |  |
| `body` | `dict[str, Any] | None` | `None` |  |

<!-- diretiva: app.workflows.nodes.flow_await_reply._handler.AwaitReplyConfig -->

### `AwaitReplyConfig` { #app.workflows.nodes.flow_await_reply._handler.AwaitReplyConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `provider` | `MailProvider` | `` |  |
| `connection_id` | `UUID` | `` |  |
| `mailbox` | `EmailStr | None` | `` |  |
| `poll_seconds` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.flow_await_reply._handler.AwaitReplyInput -->

### `AwaitReplyInput` { #app.workflows.nodes.flow_await_reply._handler.AwaitReplyInput }

Campos de texto de um formulário de fluxo de trabalho, analisados em critérios de e-mail canônicos.

Campos de texto de fluxo de trabalho não anunciam formatos JSON Schema de e-mail/data-hora.
Esta fronteira aceita suas strings e valida os critérios completos
com o mesmo modelo que a API privada de expectativa usa.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `thread_id` | `str` | `` |  |
| `expected_sender` | `str` | `` |  |
| `not_before` | `str` | `` |  |
| `deadline` | `str` | `` |  |
| `anchor_message_id` | `str | None` | `` |  |

<!-- diretiva: app.schemas.reply_expectation.ReplyExpectationOutput -->

### `ReplyExpectationOutput` { #app.schemas.reply_expectation.ReplyExpectationOutput }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `branch` | `Literal['reply', 'deadline']` | `` |  |
| `checked_at` | `AwareDatetime` | `` |  |
| `deadline` | `AwareDatetime` | `` |  |
| `message_id` | `str | None` | `None` |  |
| `received_at` | `AwareDatetime | None` | `None` |  |
| `ignored_unverified` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.flow_resume_link._handler.ResumeLinkOutput -->

### `ResumeLinkOutput` { #app.workflows.nodes.flow_resume_link._handler.ResumeLinkOutput }

O link de retomada da execução.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `url` | `str` | `` |  |

<!-- diretiva: app.workflows.contracts.policy.NodePolicy -->

### `NodePolicy` { #app.workflows.contracts.policy.NodePolicy }

O que acontece em torno da chamada de um nó: seu limite de tempo, suas novas tentativas, sua falha.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `timeout_seconds` | `float | None` | `` |  |
| `retry` | `RetryPolicy | None` | `None` |  |
| `on_error` | `Literal['fail_run', 'route']` | `` | `route` envia uma falha que novas tentativas não resolveram para fora da porta `error` deste nó em vez de fazer a execução falhar. |

<!-- diretiva: app.workflows.contracts.policy.RetryPolicy -->

### `RetryPolicy` { #app.workflows.contracts.policy.RetryPolicy }

Quantas tentativas uma etapa que falha recebe, e quanto tempo ela espera entre elas.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `max_attempts` | `int` | `` | Tentativas no total, a primeira incluída. |
| `backoff` | `Literal['fixed', 'exponential']` | `'exponential'` |  |
| `base_delay_seconds` | `float` | `` |  |
| `max_delay_seconds` | `float` | `` |  |

#### `delay_seconds`

A espera depois da `failures`-ésima tentativa que falhou.

<!-- diretiva: app.workflows.nodes.error_handle._handler.ErrorHandleConfig -->

### `ErrorHandleConfig` { #app.workflows.nodes.error_handle._handler.ErrorHandleConfig }

Os ramos, tentados em ordem; a primeira correspondência vence.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `branches` | `tuple[ErrorBranch, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.error_handle._handler.HandledError -->

### `HandledError` { #app.workflows.nodes.error_handle._handler.HandledError }

O erro que chegou, e o ramo para o qual ele foi enviado.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `branch` | `str` | `` |  |
| `code` | `str` | `` |  |
| `message` | `str` | `` |  |
| `details` | `dict[str, Any]` | `` |  |
| `retryable` | `bool` | `False` |  |

<!-- diretiva: app.workflows.nodes.error_raise._handler.ErrorRaiseConfig -->

### `ErrorRaiseConfig` { #app.workflows.nodes.error_raise._handler.ErrorRaiseConfig }

O erro com o qual esta etapa falha.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `code` | `str` | `` | Um código em maiúsculas com o qual um ramo error.handle pode corresponder, como ORDER_REJECTED. |
| `message` | `str` | `` |  |
| `details` | `dict[str, Any]` | `` |  |
| `retryable` | `bool` | `` | Se a política de nova tentativa da etapa pode tentar de novo. |

<!-- diretiva: app.workflows.nodes.control_foreach._handler.ForeachConfig -->

### `ForeachConfig` { #app.workflows.nodes.control_foreach._handler.ForeachConfig }

O que uma iteração que falhou faz ao loop.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `item_error_policy` | `Literal['stop', 'collect']` | `` | Stop faz o loop falhar no primeiro item que falha. Collect registra o erro no lugar desse item e segue com o resto. |

<!-- diretiva: app.workflows.nodes.control_foreach._handler.ForeachOutput -->

### `ForeachOutput` { #app.workflows.nodes.control_foreach._handler.ForeachOutput }

O resultado de cada iteração, em ordem de entrada, e as que falharam.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `results` | `list[Any]` | `` | O que o loop.yield de cada iteração devolveu; null onde ela falhou. |
| `errors` | `list[ForeachItemError]` | `` |  |
| `count` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.loop_item._handler.LoopItemOutput -->

### `LoopItemOutput` { #app.workflows.nodes.loop_item._handler.LoopItemOutput }

O elemento atual, onde ele fica na lista, e quão longa a lista é.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `item` | `Any` | `None` |  |
| `index` | `int` | `` |  |
| `count` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.table_list._handler.TableListOutput -->

### `TableListOutput` { #app.workflows.nodes.table_list._handler.TableListOutput }

As tabelas encontradas, e quantas correspondem no total.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `tables` | `tuple[TableSummaryOutput, ...]` | `` |  |
| `total` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.table_describe._handler.TableDescribeOutput -->

### `TableDescribeOutput` { #app.workflows.nodes.table_describe._handler.TableDescribeOutput }

A tabela e suas colunas ao vivo, em ordem.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `table_id` | `UUID` | `` |  |
| `name` | `str` | `` |  |
| `description` | `str | None` | `None` |  |
| `schema_version` | `int` | `` |  |
| `columns` | `tuple[ColumnOutput, ...]` | `` |  |

<!-- diretiva: app.workflows.nodes.table_record_exists._handler.TableRecordExistsConfig -->

### `TableRecordExistsConfig` { #app.workflows.nodes.table_record_exists._handler.TableRecordExistsConfig }

Qual tabela, e com o que um registro deve corresponder.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `table` | `TableIORef` | `TABLE_FIELD` |  |
| `filters` | `list[RecordFilter]` | `RECORD_FILTERS_FIELD` |  |

<!-- diretiva: app.workflows.nodes._tables.TableRecordOutput -->

### `TableRecordOutput` { #app.workflows.nodes._tables.TableRecordOutput }

Um registro como uma etapa o repassa: por id de coluna para vínculos, por rótulo para ler.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `record_id` | `UUID` | `` |  |
| `external_id` | `str | None` | `None` |  |
| `revision` | `int` | `` |  |
| `values` | `dict[str, Any]` | `` | Valores de célula indexados por id de coluna |
| `fields` | `dict[str, Any]` | `` | Os mesmos valores indexados por rótulo de coluna |
| `created` | `bool` | `False` |  |

<!-- diretiva: app.workflows.nodes.table_record_get._handler.TableRecordLookup -->

### `TableRecordLookup` { #app.workflows.nodes.table_record_get._handler.TableRecordLookup }

Se o registro existe, e ele quando existe.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `found` | `bool` | `` |  |
| `record` | `TableRecordOutput | None` | `None` |  |

<!-- diretiva: app.workflows.nodes.table_record_query._handler.TableRecordQueryConfig -->

### `TableRecordQueryConfig` { #app.workflows.nodes.table_record_query._handler.TableRecordQueryConfig }

Quais registros, em qual ordem, e quantos.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `table` | `TableIORef` | `TABLE_FIELD` |  |
| `filters` | `list[RecordFilter]` | `RECORD_FILTERS_FIELD` |  |
| `sort` | `RecordSort` | `` |  |
| `limit` | `int` | `` |  |
| `skip` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.table_create._handler.TableCreateConfig -->

### `TableCreateConfig` { #app.workflows.nodes.table_create._handler.TableCreateConfig }

A nova tabela: seu nome, para que ela serve, suas colunas, quem a vê.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `name` | `str` | `` |  |
| `description` | `str | None` | `` |  |
| `columns` | `list[ColumnInput]` | `` |  |
| `visibility` | `VisibilityName` | `'private'` |  |

<!-- diretiva: app.workflows.nodes.table_create._handler.TableCreatedOutput -->

### `TableCreatedOutput` { #app.workflows.nodes.table_create._handler.TableCreatedOutput }

A tabela feita, como uma referência à qual etapas posteriores se vinculam, e suas colunas por rótulo.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `table` | `TableIORef` | `` |  |
| `table_id` | `UUID` | `` |  |
| `schema_version` | `int` | `` |  |
| `columns` | `dict[str, UUID]` | `` | O id de cada coluna, indexado por seu rótulo |

<!-- diretiva: app.workflows.nodes.http_download._handler.HttpDownloadConfig -->

### `HttpDownloadConfig` { #app.workflows.nodes.http_download._handler.HttpDownloadConfig }

O que buscar, e o que aceitar.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `url` | `str` | `` | Uma URL http ou https. Pode ser vinculada de uma etapa anterior. |
| `headers` | `dict[str, str]` | `` |  |
| `auth` | `HttpAuth` | `` |  |
| `timeout_seconds` | `float` | `` |  |
| `max_bytes` | `int` | `` | Recusar um arquivo maior que isto, seja como for que o servidor o descreva. |
| `expected_content_types` | `tuple[str, ...]` | `` | Aceitar só estes tipos de mídia, como os próprios bytes do arquivo os mostram — `application/pdf`, `image/png`. Vazio aceita qualquer um. |
| `filename` | `str | None` | `` | Como chamar o arquivo armazenado. Retirado da URL quando deixado vazio. |

<!-- diretiva: app.workflows.nodes.http_upload._handler.HttpUploadConfig -->

### `HttpUploadConfig` { #app.workflows.nodes.http_upload._handler.HttpUploadConfig }

Para onde enviar o arquivo, e como.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `method` | `Literal['POST', 'PUT']` | `'POST'` |  |
| `url` | `str` | `` | Uma URL http ou https. Pode ser vinculada de uma etapa anterior. |
| `headers` | `dict[str, str]` | `` |  |
| `auth` | `HttpAuth` | `` |  |
| `timeout_seconds` | `float` | `` |  |
| `max_response_bytes` | `int` | `` |  |
| `idempotency_key_header` | `str | None` | `` | Enviar a chave de operação estável desta etapa neste cabeçalho (ex. Idempotency-Key), então uma nova tentativa que o outro lado reconhece é segura. |

<!-- diretiva: app.workflows.nodes.file_read._handler.FileReadConfig -->

### `FileReadConfig` { #app.workflows.nodes.file_read._handler.FileReadConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `parse_as` | `Literal['text', 'json', 'csv']` | `'text'` |  |
| `max_bytes` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.text_extract._handler.TextExtractOutput -->

### `TextExtractOutput` { #app.workflows.nodes.text_extract._handler.TextExtractOutput }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `text` | `str` | `` |  |
| `source_format` | `SourceFormat` | `` |  |
| `page_count` | `int | None` | `` | Para um PDF, quantas páginas ele tem |

<!-- diretiva: app.workflows.nodes.convert_pdf_to_png._handler.ConvertPdfToPngConfig -->

### `ConvertPdfToPngConfig` { #app.workflows.nodes.convert_pdf_to_png._handler.ConvertPdfToPngConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `pages` | `tuple[int, ...]` | `` | Quais páginas renderizar, contando a partir de 1. |
| `dpi` | `int` | `` |  |
| `max_bytes` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.image_transform._handler.ImageTransformConfig -->

### `ImageTransformConfig` { #app.workflows.nodes.image_transform._handler.ImageTransformConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `crop` | `ImageCrop | None` | `None` |  |
| `resize` | `ImageResize | None` | `None` |  |
| `rotate_degrees` | `Literal[0, 90, 180, 270]` | `` | No sentido horário |
| `output_format` | `Literal['png', 'jpeg', 'webp']` | `'png'` |  |
| `quality` | `int` | `` | Para JPEG e WebP |
| `max_bytes` | `int` | `` |  |

<!-- diretiva: app.workflows.python_actions.PythonActionsConfig -->

### `PythonActionsConfig` { #app.workflows.python_actions.PythonActionsConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `use_workflow_tools` | `bool` | `` | Aceito para fluxos de trabalho mais antigos. Testes de rascunho e publicação sempre incluem ferramentas. |
| `actions` | `dict[ActionAlias, ActionBinding]` | `` | Nomes de função Python e as ações de fluxo de trabalho versionadas que elas chamam. |
| `resolved_tools` | `dict[str, ActionBinding]` | `` |  |

<!-- diretiva: app.workflows.nodes.code_python_simple._handler.PythonSimpleConfig -->

### `PythonSimpleConfig` { #app.workflows.nodes.code_python_simple._handler.PythonSimpleConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `code` | `str` | `` | Ler os valores vinculados como `args`; a última expressão é o resultado. |
| `timeout_seconds` | `float` | `` |  |
| `max_memory_mb` | `int` | `` |  |

<!-- diretiva: app.workflows.nodes.code_python_sandbox._handler.PythonSandboxConfig -->

### `PythonSandboxConfig` { #app.workflows.nodes.code_python_sandbox._handler.PythonSandboxConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `code` | `str` | `` | Ler os valores vinculados como `args`, arquivos de entrada da pasta `inputs`, e escrever arquivos em `outputs`. Definir `result` como a resposta. |
| `timeout_seconds` | `float` | `` |  |
| `connection_id` | `UUID | None` | `` | O host de sandbox no qual executar. O padrão da organização quando vazio. |
| `runtime` | `str | None` | `` | Um runtime Docker ou uma imagem OpenSandbox com Python 3. Deixe vazio para usar o padrão da conexão. |

<!-- diretiva: app.workflows.nodes.code_python_sandbox._handler.PythonSandboxOutput -->

### `PythonSandboxOutput` { #app.workflows.nodes.code_python_sandbox._handler.PythonSandboxOutput }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `result` | `Any` | `None` |  |
| `stdout_tail` | `str` | `` | O fim do que o script imprimiu |
| `log_file` | `FileRef` | `` | Tudo o que ele imprimiu, como um arquivo |
| `output_files` | `tuple[FileRef, ...]` | `()` |  |

<!-- diretiva: app.workflows.nodes.code_javascript_sandbox._handler.JavaScriptSandboxConfig -->

### `JavaScriptSandboxConfig` { #app.workflows.nodes.code_javascript_sandbox._handler.JavaScriptSandboxConfig }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `code` | `str` | `` | O corpo de uma função async: ler os valores vinculados como `args`, arquivos de entrada da pasta `inputs`, escrever arquivos em `outputs`, e `return` a resposta. |
| `timeout_seconds` | `float` | `` |  |
| `connection_id` | `UUID | None` | `` | O host de sandbox no qual executar. O padrão da organização quando vazio. |
| `runtime` | `str | None` | `` | Um runtime Docker ou uma imagem OpenSandbox com Node.js. Deixe vazio para usar o padrão da conexão. |

<!-- diretiva: app.workflows.nodes.code_javascript_sandbox._handler.JavaScriptSandboxOutput -->

### `JavaScriptSandboxOutput` { #app.workflows.nodes.code_javascript_sandbox._handler.JavaScriptSandboxOutput }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `result` | `Any` | `None` |  |
| `stdout_tail` | `str` | `` | O fim do que o script registrou |
| `log_file` | `FileRef` | `` | Tudo o que ele registrou, como um arquivo |
| `output_files` | `tuple[FileRef, ...]` | `()` |  |

<!-- diretiva: app.workflows.nodes.workflow_run._handler.WorkflowRunConfig -->

### `WorkflowRunConfig` { #app.workflows.nodes.workflow_run._handler.WorkflowRunConfig }

Qual fluxo de trabalho executar, e se esperar por ele.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `workflow_id` | `UUID` | `` | Um fluxo de trabalho publicado que começa de Chamado por um fluxo de trabalho |
| `wait` | `bool` | `` | Repassar o que ele responde. Desligado, a etapa segue assim que ele começa |

<!-- diretiva: app.workflows.nodes.workflow_run._handler.WorkflowRunOutput -->

### `WorkflowRunOutput` { #app.workflows.nodes.workflow_run._handler.WorkflowRunOutput }

A execução que ele iniciou: como ela está, e o que ela respondeu uma vez que respondeu.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(frozen=True, extra='forbid')` |  |
| `run_id` | `UUID` | `` |  |
| `status` | `str` | `` |  |
| `output` | `dict[str, Any] | None` | `None` |  |

<!-- diretiva: app.workflows.contracts.definition.NodeDefinition -->

### `NodeDefinition` { #app.workflows.contracts.definition.NodeDefinition }

Um tipo de nó, como `_registry.get()` o retorna e o catálogo o serializa.

`id` é permanente, como um id de capacidade: é o que um grafo armazena e
o que o fluxo de trabalho exportado de um cliente referencia. `version` é incrementado em uma
mudança incompatível de configuração/E/S; um grafo fixa `(id, version)`, então um grafo
publicado antigo pode ainda referenciar uma versão que esta implantação desde então
substituiu — `_registry.REGISTRY` mantém cada versão que ele já viu,
nunca só a mais recente.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `id` | `str` | `` |  |
| `version` | `int` | `` |  |
| `name` | `str` | `` |  |
| `category` | `str` | `` |  |
| `description` | `str` | `` |  |
| `kind` | `Literal['action', 'control', 'waiting']` | `` |  |
| `config_schema` | `type[BaseModel] | None` | `` |  |
| `input_schema` | `type[BaseModel] | None` | `` |  |
| `output_schema` | `type[BaseModel] | None` | `` |  |
| `ports` | `tuple[Port, ...]` | `` |  |
| `effect_kind` | `Literal['pure', 'read', 'write']` | `` |  |
| `retry_guarantee` | `RetryGuarantee` | `` |  |
| `scopes` | `frozenset[str]` | `frozenset()` |  |
| `handler` | `NodeHandler | None` | `None` |  |
| `routes` | `RouteSelector | None` | `None` |  |
| `resource_check` | `ResourceCheck | None` | `None` |  |
| `config_check` | `ConfigCheck | None` | `None` |  |
| `retry_guarantee_for` | `Callable[[BaseModel | None], RetryGuarantee] | None` | `None` | A garantia que uma chamada configurada dá, quando ela não é a do próprio tipo. `retry_guarantee` acima é o padrão conservador para o tipo; `http.request` é `at_least_once` como um tipo, mas um `GET` — ou uma escrita enviada com um cabeçalho de idempotência que o outro lado honra — é `idempotent`. Chamado com a configuração resolvida quando uma tentativa é criada, antes do handler. |
| `ports_for` | `Callable[[BaseModel | None], tuple[Port, ...]] | None` | `None` | As portas desta instância, quando sua configuração declara algumas delas. Os ramos de `error.handle` são do autor, uma porta de saída cada, então eles não podem viver em `ports`, que é fixo por tipo. Chamado com a configuração validada (`None` se ela não valida); `ports` é o que o catálogo mostra. |
| `loop_body_only` | `bool` | `False` | Se o nó existe só dentro de um corpo `control.foreach` — `loop.item` e `loop.yield`, que não significam nada fora de uma iteração. |
| `spends_budget` | `bool` | `False` | Se uma tentativa pode gastar dinheiro do orçamento da execução — uma chamada ao modelo, uma pesquisa de conhecimento, um agente, um fluxo de trabalho chamado. Tal tentativa recebe o máximo que ela pode gastar quando começa, e espera quando etapas paralelas já detêm tudo o que resta; veja `app.services.workflow_execution.budget`. |
| `exclusive_branches` | `bool` | `False` | Se `routes` sempre responde com exatamente uma porta de saída, então um `logic.merge` pode rejuntar os ramos do nó — `logic.if`, uma decisão, uma classificação. `control.foreach` também roteia, mas sai por `body` e `done` em uma execução, então ele não é exclusivo. |
