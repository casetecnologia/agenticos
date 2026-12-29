---
source_sha: "cfa9dcb1d5a6"
---

# Nós de fluxo de trabalho { #workflow-nodes }

Cada etapa que um fluxo de trabalho (workflow) pode conter, com o que ela é configurada, o que ela
lê, o que ela produz e o que uma falha significa. O seletor de etapas no editor
lista os mesmos nós a partir do mesmo registro. A documentação de campos abaixo é
gerada a partir do código-fonte.

Algumas regras valem para cada nó:

- **Uma conexão define a ordem, e um vínculo carrega um valor.** Os campos de entrada de um nó
  são vinculados a saídas anteriores, a um literal, ou a uma referência de arquivo ou tabela.
  Veja [Configurando um nó](../workflows.md#configuring-a-node).
- **Um caminho para dentro de um valor de forma livre é verificado quando o nó executa.** O payload de um gatilho,
  um registro mapeado e a resposta estruturada de um agente não têm forma
  fixa, então um vínculo como `payload.email` é aceito em tempo de publicação e
  validado contra seu alvo quando o nó é despachado. Um valor incompatível
  faz a execução falhar com `INVALID_BINDING`, e o manipulador nunca o vê.
- **Recursos são verificados duas vezes.** A publicação recusa uma coleção, versão de agente,
  credencial ou destinatário a que o autor do grafo não pode ter acesso. Cada
  execução verifica novamente contra o próprio principal da execução (a identidade em nome da qual ela executa), porque o acesso pode ser
  retirado entre uma e outra.
- **Tipo de efeito e novas tentativas** decidem o que o motor pode fazer após uma falha. Uma
  etapa `pure` ou `idempotent` é repetida. Uma etapa que já pode ter agido
  e não oferece garantia pausa, em vez disso, e aguarda uma pessoa. A própria
  [política](#error-handling) de um nó define com que frequência ele é repetido, quanto tempo uma chamada pode
  levar e para onde uma falha vai.

## Gatilhos { #triggers }

Um fluxo de trabalho começa a partir de um gatilho, o nó em que seu grafo começa. Publicar uma
versão liga seu gatilho; veja
[Iniciando um fluxo de trabalho de fora do console](../workflows.md#starting-a-workflow-from-outside-the-console).
Cada gatilho entrega às etapas depois dele o que sua superfície usou para iniciar a execução, congelado
quando a execução é admitida e no máximo `WORKFLOW_RUN_MAX_INPUT_BYTES`. Uma execução de teste
iniciada com uma entrada com outro formato faz o gatilho falhar com
`TRIGGER_INPUT_INVALID`. Um segundo gatilho, ou um gatilho que não está onde o grafo
começa, é recusado na publicação.

### core.input { #core-input }

**API request** (Requisição de API). Iniciado a partir de uma requisição HTTP ou por um WebSocket. Ele entrega ao grafo a entrada da execução como `payload`, o que quer que o chamador tenha enviado, e referencia a superfície em `triggered_by`. Seu id permanece `core.input`, então um grafo escrito antes de Manual e API serem separados ainda começa a partir da API.

::: app.workflows.contracts.io.WorkflowInputPayload

Seus **Input fields** (Campos de entrada) tornam a entrada um contrato. Um campo tem um nome, um tipo — texto, lista de texto,
número, número inteiro, sim ou não, data, escolha, arquivo ou arquivos — e se ele é obrigatório. Sem
campos nem um esquema, uma execução recebe qualquer objeto JSON. Com campos, **Start a run** (Iniciar uma execução) pede cada um pelo nome,
uma execução cuja entrada não tem um, envia um do tipo errado ou envia um não declarado
é recusada antes de começar com `WORKFLOW_RUN_INPUT_INVALID`, e um vínculo para
`payload.<field>` tem o tipo verificado na publicação.

**List of text** (Lista de texto) (`string_list`) aceita um array JSON de strings, por exemplo
`{"devices": ["leaf-01", "leaf-02"]}`. Escalares e itens que não são string são recusados.
A API aceita um array vazio; um campo obrigatório precisa estar presente e não pode ser
`null`, enquanto um campo opcional pode ser omitido ou `null`. Etapas posteriores leem
`payload.devices` como um array de strings.

Em **Start a run**, **Testar rascunho** e formulários públicos, insira um item por linha.
O formulário remove os espaços extras de cada linha e descarta linhas em branco, preservando ordem e duplicatas.
Uma lista obrigatória em branco precisa de um item; uma lista opcional em branco é omitida. Valores da API
são preservados exatamente, incluindo espaços em branco e strings vazias. O mesmo tipo de campo
está disponível nos gatilhos Manual, Form e Called by a workflow.

**File** (Arquivo) (`file`) e **Arquivos** (`files`, até 20) recebem arquivos que uma
[tarefa de aplicativo](../artifacts.md#app-tasks) fornece, ou arquivos enviados conforme a execução começa:
**Start a run** e **Testar rascunho** os pedem do disco, e a API os recebe com
[`POST /api/v1/workflow-runs/with-files`](../api.md#running-a-workflow). Etapas posteriores
leem cada um como uma referência de arquivo — `{kind, file_id, content_type, byte_size}` -
que etapas de arquivo e etapas de agente abrem. Um arquivo enviado vira um dos próprios
arquivos da execução, então a retenção da execução o remove. Uma referência escrita na entrada manualmente é
recusada com `file_not_supplied` antes de a execução existir. Uma nova tentativa e um fluxo de trabalho que a execução
chama recebem os mesmos arquivos. Um gatilho Form não pode declará-los.

::: app.workflows.contracts.fields.InputField

#### Contratos de entrada JSON Schema { #json-schema-input-contracts }

Para entrada aninhada, defina o `config.input_schema` do gatilho como um documento JSON Schema
Draft 2020-12. **API request**, **Manual** e **Called by a workflow** (Chamado por um fluxo de trabalho)
aceitam essa alternativa aos `fields` simples. Use um contrato de cada vez: um esquema
e uma lista `fields` não vazia não podem ser combinados. Gatilhos públicos **Form** (Formulário) mantêm
seu contrato de campos simples.

O contrato suporta objetos aninhados, arrays de objetos, `enum`, `required`,
comprimentos de string (`minLength` e `maxLength`), comprimentos de array (`minItems` e
`maxItems`) e `additionalProperties`. Reutilize definições com `$defs` e referências
locais `$ref`. Referências precisam resolver dentro do mesmo documento; referências externas
são recusadas e nunca buscadas. Um URI absoluto ou relativo é permitido
quando ele resolve para um recurso já fornecido no documento. Nenhum modelo Python definido pelo usuário ou framework
do chamador é necessário.

A entrada de fluxo de trabalho é sempre um objeto JSON. A publicação rejeita um contrato quando seu
`type` raiz explícito, `const`, `enum`, `$ref` local estático, ou
restrições `allOf`/`anyOf`/`oneOf` provam que nenhum objeto pode satisfazê-lo. Essa
verificação conservadora de compatibilidade não é uma prova geral de que um esquema é
satisfazível: restrições envolvendo `not`, condicionais ou `$dynamicRef` podem
permanecer indecididas e são verificadas contra a entrada real na admissão. Subesquemas primitivos
e de array permanecem suportados dentro de propriedades de objeto.

Coloque esta configuração em um gatilho para aceitar um cliente e uma ou mais linhas de
pedido:

```json
{
  "input_schema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
      "customer": {
        "type": "object",
        "properties": {
          "name": {"type": "string", "minLength": 1, "maxLength": 120},
          "tier": {"enum": ["standard", "priority"]}
        },
        "required": ["name"],
        "additionalProperties": false
      },
      "items": {
        "type": "array",
        "minItems": 1,
        "maxItems": 100,
        "items": {"$ref": "#/$defs/line"}
      }
    },
    "required": ["customer", "items"],
    "additionalProperties": false,
    "$defs": {
      "line": {
        "type": "object",
        "properties": {
          "sku": {"type": "string", "minLength": 1},
          "quantity": {"type": "integer", "minimum": 1}
        },
        "required": ["sku", "quantity"],
        "additionalProperties": false
      }
    }
  }
}
```

A publicação congela o esquema na versão do fluxo de trabalho. A entrada é verificada
contra o contrato daquela versão antes de uma execução ser admitida, incluindo chamadas de API,
WebSocket, MCP e fluxo de trabalho filho; testes usam o contrato do rascunho. Entrada inválida
retorna `WORKFLOW_RUN_INPUT_INVALID` com caminhos de campo e mensagens. O
esquema não converte valores nem insere padrões. Sem campos simples nem
um esquema, incluindo um objeto de esquema vazio, a entrada existente de objeto JSON
sem tipo é preservada.

Esquemas brutos são limitados a 256 KiB na publicação. Antes da admissão, a
requisição de validação JSON serializada contendo o esquema e a entrada precisa caber em
1 MiB. A validação executa em um processo isolado com um prazo de dois segundos,
incluindo a inicialização. Cada loop de eventos de API ou worker permite no máximo duas validações
concorrentes; quando ambos os slots estão ocupados, a admissão é recusada imediatamente com
`429`. Contratos existentes de campos simples continuam validando inline.

O Linux impõe adicionalmente um limite de espaço de endereço de 256 MiB e um limite de CPU.
O desenvolvimento nativo no macOS mantém os limites de CPU e de tempo real (wall-clock), mas não tem
limite de espaço de endereço porque o Darwin não suporta `RLIMIT_AS`.

Um timeout, esgotamento de memória do validador ou limite de tamanho do protocolo de validação recusa a admissão com
`422 WORKFLOW_RUN_INPUT_INVALID`, informando `input` em `error.details.fields` e
`validation_limit` como o `type` do problema legado. Falha de inicialização do validador,
saída anormal (incluindo encerramento por um limite de recurso do sistema operacional), ou saída inválida
retorna `503 WORKFLOW_INPUT_VALIDATION_UNAVAILABLE`. Nenhuma recusa cria uma
execução. Diagnósticos são limitados a 50 entradas e 4 KiB de JSON UTF-8. Quando qualquer
limite é atingido, a entrada final resume o truncamento. Diagnósticos nunca citam valores enviados.

Esquemas ou expressões regulares que excedem os limites de aninhamento ou repetição do validador
são recusados na publicação em vez de produzir um erro de servidor.

Chamadores podem inspecionar o contrato efetivo antes da execução pela
[API de esquema de entrada de fluxo de trabalho](../api.md#running-a-workflow) ou
[descoberta MCP](../mcp.md#workflow-and-table-tools). Contratos existentes de campos simples
também são expostos como JSON Schema.

A descoberta HTTP expõe apenas a primeira entrada **Called by a workflow**, com a entrada padrão primeiro, porque chamadas de fluxo de trabalho filho não podem selecionar outra entrada. A descoberta MCP da plataforma expõe apenas entradas Manual/API suportadas por sua ferramenta de execução.

Ramos `then`/`else` autônomos e ramos excluídos por um `if` booleano literal
são verificados quanto à segurança de referência, mas não criam conexões de recursão em tempo de execução.

Contratos usando `$dynamicRef` são limitados a 2048 contextos de resolvedor e
64 recursos distintos em um escopo dinâmico durante as verificações de publicação. Exceder
qualquer limite produz uma recusa explícita de configuração.

### trigger.manual { #trigger-manual }

**Manual.** Iniciado por uma pessoa — **Testar rascunho** no editor, ou **Start a run** em sua
página de execuções. Ele entrega ao grafo o que **API request** entrega e recebe os mesmos campos de
entrada ou contrato JSON Schema. O editor pede a entrada antes de a execução começar.

### trigger.chat { #trigger-chat }

**Chat message** (Mensagem de chat). Iniciado por uma mensagem no chat, com este fluxo de trabalho escolhido para
responder. Seu texto `core.output` é escrito de volta naquela conversa.

::: app.workflows.nodes._triggers.ChatTriggerOutput

### trigger.webhook { #trigger-webhook }

**Webhook.** Iniciado por uma entrega assinada ao próprio endereço do fluxo de trabalho, que a
primeira publicação do nó cria junto com seu segredo de assinatura.

Antes de ele ser publicado, **Listen for test event** (Escutar evento de teste) no painel Output (Saída) do gatilho
abre uma URL de teste para o rascunho por dois minutos. A única chamada enviada a ela, um objeto
JSON, é fixada como a saída do gatilho, para que cada etapa depois dele possa ser testada
em uma entrega real. A URL de teste não verifica nenhuma assinatura e nunca inicia uma execução.

::: app.workflows.nodes._triggers.WebhookTriggerOutput

### trigger.schedule { #trigger-schedule }

**Agendamento**. Iniciado por um relógio, no fuso horário do fluxo de trabalho e no máximo uma vez por
minuto.

::: app.workflows.nodes._triggers.ScheduleTriggerConfig

::: app.workflows.nodes._triggers.ScheduleTriggerOutput

### trigger.table_record { #trigger-table-record }

**Table record** (Registro de tabela). Iniciado por um registro de sua tabela sendo adicionado, alterado ou excluído -
o que quer que seus `events` indiquem — que corresponde a cada filtro. Uma alteração o inicia apenas quando uma
coluna escolhida para a tabela mudou, quando colunas são escolhidas. Publicá-lo precisa de acesso de leitura
à tabela.

::: app.workflows.nodes._triggers.TableRecordTriggerConfig

::: app.workflows.nodes._triggers.TableRecordTriggerOutput

### trigger.workflow_call { #trigger-workflow-call }

**Called by a workflow.** Iniciado pela etapa `workflow.run` de outro fluxo de trabalho, com
o contrato de entrada que ele declara — campos simples ou JSON Schema, como em **Manual** -
e nunca manualmente ou pela API. A entrada do chamador é verificada contra aquele
contrato antes de a execução começar.

### trigger.form { #trigger-form }

**Form.** Iniciado por alguém preenchendo a página pública do fluxo de trabalho, no link que a
primeira publicação do nó cria. A página mostra seu título, descrição e uma caixa
por campo — os mesmos campos de **Manual** — e um envio que se encaixa neles inicia uma
execução como o membro que o publicou. `triggered_by` é `form`.

::: app.workflows.nodes.trigger_form._handler.FormTriggerConfig

### trigger.github { #trigger-github }

**GitHub.** Iniciado por uma entrega que o GitHub assina para o repositório, um dos eventos
e — quando ele referencia algum — uma das ações que o nó referencia. A publicação registra o
hook pela conta GitHub conectada da organização quando pode, ou mostra o
segredo uma vez para colar. `triggered_by` é `github`.

::: app.workflows.nodes.trigger_github._handler.GithubTriggerConfig

::: app.workflows.nodes._triggers.GithubTriggerOutput

### trigger.gmail { #trigger-gmail }

**Gmail.** Iniciado por uma nova mensagem na caixa de correio Gmail conectada da organização
que se encaixa em cada filtro definido, lida no intervalo **Check for new mail every** (Verificar novos e-mails a cada) da caixa de correio (um minuto por padrão). A publicação é recusada até uma caixa de correio ser conectada.
`triggered_by` é `gmail`. **Sender contains** (Remetente contém) corresponde ao endereço do remetente, não ao
nome de exibição: `@acme.com` é aquele domínio exatamente, não seus subdomínios. Com ele definido,
a mensagem também precisa passar na verificação de remetente autenticado (DMARC, ou uma assinatura DKIM
do domínio do remetente). E-mails rotulados como `SENT`, `DRAFT`, `SPAM` ou `TRASH` são
pulados, a menos que **Label** (Rótulo) o indique.

A saída carrega a thread — `thread_id`, `rfc_message_id`, `in_reply_to`,
`references`, `received_at` — e o corpo `html`, lido até 20.000 caracteres. O
remetente escreve os campos de cabeçalho, então eles encadeiam uma resposta e não provam nada sobre quem
a enviou.

Uma execução que a caixa de correio iniciou armazena os anexos da mensagem como arquivos da execução, mas apenas
quando o fluxo de trabalho os lê: um grafo que não vincula nem os `attachments` do gatilho nem sua
saída inteira deixa cada anexo `not_fetched`. Cada arquivo armazenado conta contra a
cota de arquivos da organização, e qualquer pessoa pode enviar e-mail a um gatilho que não define **Sender contains**,
então vincule `attachments` apenas quando uma etapa precisa dos arquivos.

Uma caixa de correio lista no máximo 20 por mensagem e apenas os primeiros 10 listados são considerados, até
25 MiB juntos, cada um dentro do limite de tamanho de envio de chat e da lista de permissões de tipos de arquivo
e da cota de armazenamento da organização. Um anexo deixado de fora mantém seu lugar em
`attachments` com um `reason`: `too_many`, `too_large`, `type_not_allowed`, `quota`,
`unreadable` ou `not_fetched`. Uma execução que a caixa de correio não iniciou — uma execução de teste — não lê
nada, então cada anexo é `not_fetched`.

`unreadable` é uma resposta de 400, 401, 403 ou 404 para o anexo, ou uma concessão de caixa de correio
que está ausente, desativada ou não pode ser renovada. Qualquer outra falha do provedor
faz a etapa falhar com `MAIL_ATTACHMENT_UNREACHABLE`, que é repetida. Ambos os gatilhos de e-mail
recebem entrada externa.

::: app.workflows.nodes.trigger_gmail._handler.GmailTriggerConfig

::: app.workflows.nodes._triggers.EmailTriggerOutput

::: app.workflows.nodes._triggers.MailAttachment

### trigger.outlook { #trigger-outlook }

**Outlook.** Iniciado por uma nova mensagem em uma pasta da caixa de correio Microsoft 365
conectada da organização que se encaixa em cada filtro definido, lida no intervalo **Check for
new mail every** da caixa de correio (um minuto por padrão). A publicação é recusada até uma
caixa de correio ser conectada. `triggered_by` é `outlook`. O Microsoft Graph é lido uma pasta
de cada vez, então **Folder** (Pasta) e **Shared mailbox** (Caixa de correio compartilhada) são onde a consulta olha, além de um
filtro, e a primeira leitura de uma pasta começa no momento em que o fluxo de trabalho foi
publicado ou ligado pela última vez. Indicar uma caixa de correio compartilhada que a concessão Microsoft da organização
pode abrir exige a permissão para gerenciar conexões, como acontece com gatilhos de agente do Outlook;
cada publicação que referencia uma precisa dela, porque quem publica se torna o membro
como quem a caixa de correio é lida, e uma mensagem que chega a um fluxo de trabalho cujo publicador não a
detém mais não inicia nenhuma execução. **Sender contains** corresponde ao
endereço do remetente, como no Gmail, e precisa de e-mail que o domínio do remetente autenticou ou que veio
de dentro do tenant. Uma pasta ou caixa de correio compartilhada que o Outlook diz que não pode ser lida
desliga o fluxo de trabalho, com `mailbox_folder_unreadable` no registro de auditoria. Uma
configuração armazenada que não valida mais é pulada pela consulta. Os anexos
são preparados como em [trigger.gmail](#trigger-gmail), e `labels` contém as
categorias da mensagem. Sua saída é a de [trigger.gmail](#trigger-gmail).

::: app.workflows.nodes.trigger_outlook._handler.OutlookTriggerConfig

### trigger.channel_message { #trigger-channel-message }

**Channel message** (Mensagem de canal). Iniciado por uma mensagem a um dos bots Slack,
Mattermost ou Telegram da organização que o bot teria respondido com seu próprio agente e
que se encaixa no filtro do nó. Publicá-lo precisa de `channels:manage`, verificado novamente a cada
mensagem, e as
mensagens de um bot iniciam no máximo um fluxo de trabalho. `triggered_by` é `channel_message`.
Um bot do Teams é recusado na publicação e em uma execução de teste; um ouvinte do Teams publicado antes
disso devolve suas mensagens ao agente do bot.

::: app.workflows.nodes.trigger_channel_message._handler.ChannelMessageTriggerConfig
    options:
      show_bases: false

::: app.workflows.nodes._triggers.ChannelMessageTriggerOutput

### trigger.workflow_failed { #trigger-workflow-failed }

**On failure of a workflow** (Na falha de um fluxo de trabalho). Iniciado uma vez para cada execução real que falha de um
fluxo de trabalho cujas configurações informam este como seu fluxo de trabalho de erro, como o membro que o
escolheu. Uma execução que este gatilho iniciou nunca inicia um fluxo de trabalho de erro ela mesma.

::: app.workflows.nodes._triggers.WorkflowFailedTriggerOutput

## core.output { #core-output }

O que o fluxo de trabalho responde. Seus campos vinculados se tornam a `output` da execução, que
a API retorna e a superfície invocadora entrega. Ele tem os mesmos campos que a
saída de `agent.run`, então a resposta de um agente se vincula diretamente. Uma saída
sem nada vinculado é uma resposta vazia. Uma execução responde uma vez, então a publicação recusa
um grafo com duas dessas etapas que podem ambas executar em uma execução.

::: app.workflows.contracts.io.WorkflowOutputPayload

## webhook.respond { #webhook-respond }

**Respond to webhook** (Responder ao webhook). Responde à entrega que iniciou a execução com um status
(200 a 599), cabeçalhos e um `body` JSON vinculado a partir de uma etapa anterior. Uma entrega a
um grafo que contém esta etapa espera por ela em vez de receber `202`, por no máximo
`WORKFLOW_WEBHOOK_RESPONSE_TIMEOUT_SECONDS`. A resposta é a da primeira etapa de resposta
que concluir; uma nova tentativa da mesma entrega a recebe novamente, e a execução continua
depois dela. Uma execução que termina sem alcançar a etapa responde `202` se ela
teve sucesso e `500` se não teve. A publicação recusa um grafo com duas dessas
etapas que podem ambas executar em uma execução. Cabeçalhos que a própria resposta da API possui são
recusados na publicação: framing, `Content-Type`, `Set-Cookie`, e os cabeçalhos de CORS e
política do navegador.

::: app.workflows.nodes.webhook_respond.WebhookRespondConfig

## data.map { #data-map }

Expressões de fluxo de trabalho suportam `+`, `-`, `*`, `/` e `%` numéricos e fatias de lista como
`source[1:]`. Map expõe `source`, If e Switch expõem `value`, e Filter e Edit fields
expõem `item` e `index`. Nestas etapas, um `@` de nível superior significa o invólucro. Para verificar
resultados, use `length(value) > 0`. Em um vínculo de saída de nó, `expression` se aplica ao
valor selecionado após `field_path`.

Constrói um pequeno registro tipado a partir de saídas anteriores. Cada mapeamento lê um valor
com uma expressão JMESPath e o converte para `string`, `number`, `integer`,
`boolean`, `json`, `file_ref` ou `table_ref`. Um valor que não pode ser convertido
falha com `MAPPING_COERCION_FAILED` e referencia o campo.

::: app.workflows.nodes.data_map._handler.DataMapConfig

::: app.workflows.nodes.data_map._handler.FieldMapping

## data.value { #data-value }

**Data** (Dados) contém um valor para etapas posteriores: um objeto, uma lista, ou um único número,
texto ou booleano. Digite-o como JSON, ou vincule-o inteiro a partir de uma saída anterior. A
etapa o entrega inalterado como `value`, e uma etapa posterior se vincula ao valor inteiro
ou a um caminho para dentro dele, como `value.customer.email`.

O valor é definido uma vez por execução e nunca é sobrescrito. A saída de uma etapa é fixa
quando a etapa conclui, então nenhuma etapa posterior pode mudá-la: Data é uma constante
nomeada, não uma variável. Para mudar um valor, adicione uma etapa que constrói um novo a partir
dele. Para coletar valores dos itens de um loop, use `loop.yield`. Uma execução de rascunho
de uma etapa Data sem valor falha com `DATA_NOT_SET`.

## data.filter e data.combine { #data-filter-and-data-combine }

**Filter a list** (Filtrar uma lista) mantém os itens de uma lista vinculada para os quais uma condição JMESPath
sobre `item` e `index` vale, e diz quantos ela descartou. **Combine lists** (Combinar listas)
faz uma lista de `first` e `second`: `append` coloca uma depois da outra,
`by_position` mescla os objetos na mesma posição, e `by_key` mescla em
cada objeto da primeira o objeto da segunda com a mesma `key`. Se ambas têm
um campo, o da segunda vence; mesclar item por item precisa de objetos, e falha com
`COMBINE_NEEDS_OBJECTS` caso contrário.

::: app.workflows.nodes.data_filter._handler.DataFilterConfig

::: app.workflows.nodes.data_combine._handler.DataCombineConfig

## text.compare { #text-compare }

**Compare texts** (Comparar textos) pontua o quanto dois textos, `a` e `b`, são parecidos: 1 quando eles são os
mesmos uma vez que as diferenças ignoradas são deixadas de lado, 0 quando não têm nada em comum.
Ela não chama nenhum modelo e não custa nada, e os mesmos dois textos sempre dão os mesmos
números (pontuações são arredondadas para seis casas). O **method** (método) diz o que é contado:

- `char_ratio` (o padrão) é a parcela de caracteres que um editor não teria de
  tocar, a partir da distância de edição exata sobre caracteres.
- `token_f1` é a parcela de palavras que os dois textos têm em comum, ordem ignorada.
- `line_diff` é a parcela de linhas que estão inalteradas.

Acentos compostos e decompostos nunca são uma edição, e nem finais de linha. O
resto fica por conta da etapa. **Ignore whitespace** (Ignorar espaços em branco) vem ativado por padrão: ele colapsa o
espaçamento dentro de uma linha, remove os espaços extras de cada linha e descarta linhas em branco. Quebras de linha ainda
contam, então apenas `token_f1`, que conta palavras, ignora onde uma linha termina. **Ignore
case** (Ignorar maiúsculas/minúsculas) e **Ignore punctuation** (Ignorar pontuação) vêm desativados por padrão. As palavras de `token_f1` são
sequências de letras, dígitos e sublinhados: ele divide em apóstrofos e não
segmenta texto escrito sem espaços.

**Leave out quoted mail and signatures** (Deixar de fora e-mail citado e assinaturas) descarta cada linha cujo primeiro
caractere que não é espaço em branco é `>` (citações indentadas também), a linha de atribuição acima de
uma citação, e tudo após um separador de assinatura `-- ` ou `--` puro ou uma
linha `----- Original Message -----`. É uma heurística para e-mail em texto simples: ela
não detecta citações HTML, uma resposta cuja citação não é marcada com `>`, uma
atribuição quebrada em duas linhas (ela permanece) ou uma assinatura sem separador.

Cada texto tem no máximo 100.000 caracteres, contados antes de qualquer normalização; pontuar dois
textos desse tamanho leva alguns segundos. Um texto mais longo encerra a execução com
`INVALID_BINDING` antes de a etapa executar, então `error.handle` não pode roteá-lo. Uma etapa
sem nada vinculado a `a` e `b` falha com `TEXT_COMPARE_NOT_CONFIGURED`; um
vinculado e o outro não encerra a execução com `INVALID_BINDING`. Textos vazios são
permitidos: dois textos vazios pontuam 1, um texto vazio pontua 0. O seletor de etapas desenha a
etapa com um ícone de diff, sob as etapas de dados.

::: app.workflows.nodes.text_compare._handler.TextCompareConfig

::: app.workflows.nodes.text_compare._handler.TextCompareOutput

## html.parse { #html-parse }

Desde 1.72.0, seletores de documento e extração de links excluem conteúdos inertes de `<template>`. Selecionar o próprio `template` ainda retorna seu HTML e texto. O Soup Sieve 4 também alinha seletores de estado de formulário com o comportamento do navegador; revise fluxos de trabalho que dependem das regras de correspondência anteriores ao atualizar. A correspondência de seletores é armazenada em cache; os limites de tempo e memória do leitor permanecem em vigor.

**Parse HTML** (Analisar HTML) lê HTML em seu texto, seus links e os elementos que um seletor CSS
escolhe. É para o HTML que um fluxo encontra: um corpo de e-mail, um corpo de `http.request`, uma página que
`http.download` armazenou. `text.extract` lê documentos, não marcação — ele devolveria
as tags como o texto. Vincule `html` (no máximo 2.000.000 de caracteres) ou
`file` (no máximo 5.000.000 de bytes, verificado antes de o arquivo ser lido), não ambos. Um arquivo
é decodificado a partir de sua marca de ordem de bytes, seu `<meta charset>` ou seus bytes, com perdas se
necessário, e seu tipo declarado não é verificado: um PDF lê-se como texto embaralhado e não é
recusado. Um caractere NUL lê-se como U+FFFD.

A etapa tem três saídas, cada uma limitada:

- `text` é o texto legível como Markdown, cortado em **Most characters of text** (Máximo de caracteres de texto)
  (100.000, a menos que definido; `text_truncated` diz que ele foi cortado). Títulos, listas e código
  permanecem; scripts, estilos, menus (`nav`), rodapés e o `<head>` não. O conector web de uma coleção de
  conhecimento lê uma página da mesma forma. `title` é o `<title>` da página, cortado em 500 caracteres, ou nulo quando a página não tem nenhum (um
  `<title>` vazio também).
- `links` contém cada `a[href]` uma vez, em ordem de documento, com o texto de sua primeira
  âncora (cortado em 500 caracteres). Um link é resolvido contra **Base address** (Endereço base) quando
  um está definido, e mantido como escrito quando não. Links para endereços `javascript:`, `vbscript:` e
  `data:` são deixados de fora, para que uma etapa posterior que requisita cada link nunca receba
  um script, e também um `href` com mais de 2.048 caracteres e um que não pode ser
  lido como um endereço. No máximo 500 links são mantidos e as primeiras 5.000 âncoras são
  examinadas; `links_truncated` diz que a página tinha mais.
- `matches` contém os elementos que **CSS selector** (Seletor CSS) escolhe, em ordem de documento, no máximo
  **Most matches** (Máximo de correspondências) (20, a menos que definido, até 200); `match_count` diz quantos o
  seletor escolheu antes do corte. Cada correspondência tem seu `text` e `html` externo (ambos
  cortados em 10.000 caracteres) e seus primeiros 50 `attributes`, um multivalorado como
  `class` unido por espaços e cada valor cortado em 2.000 caracteres. Sem
  seletor, não há correspondências. Um seletor que não é CSS válido é recusado na
  publicação, referenciando o campo.

Nada é buscado e nada executa. Nenhuma imagem, folha de estilo, **Base address** ou link
é requisitado, um script é apenas texto, e o analisador é o da biblioteca padrão, não
um analisador XML, então nenhuma entidade é expandida de fora da página.

A análise executa em um processo filho com 20 segundos de tempo real (wall-clock), um limite de CPU e
um limite de memória, porque um seletor como `p div div` sobre marcação profundamente aninhada pode
levar minutos. Quando os 20 segundos passam, o filho é morto e a etapa falha com
`HTML_TOO_COMPLEX`, que não é repetido. O trabalho para cada âncora e cada correspondência é
limitado também, para que uma página não possa tornar a etapa lenta ou sua saída grande.

| O que aconteceu | Resultado |
|---|---|
| Sem configurações ou sem entrada | `HTML_PARSE_NOT_CONFIGURED` |
| `html` com mais de 2.000.000 de caracteres, ou ambos `html` e `file` vinculados | `INVALID_BINDING`, antes de a etapa executar |
| O arquivo está ausente, ou com mais de 5.000.000 de bytes | `FILE_NOT_FOUND`, `FILE_TOO_LARGE` |
| Nenhum decodificador pode ler os bytes, ou o processo leitor morre | `HTML_NOT_READABLE`, seu detalhe `reason` diz qual |
| A página leva mais de 20 segundos | `HTML_TOO_COMPLEX` |

`INVALID_BINDING` encerra a execução antes de a etapa executar, então `error.handle` não pode roteá-lo;
um arquivo grande demais é o `FILE_TOO_LARGE` com o qual a etapa falha, que ele pode.
O seletor de etapas desenha a etapa com um ícone de código, sob as etapas de dados.

::: app.workflows.nodes.html_parse._handler.HtmlParseConfig

::: app.workflows.nodes.html_parse._handler.HtmlParseOutput

## Transformar { #transform }

As etapas **Transform** (Transformar) remodelam uma lista de objetos sem uma etapa de código. Cada uma recebe
`items`, uma lista vinculada a partir de uma etapa anterior, e a maioria entrega `items`, então elas se
encadeiam.

| Etapa | Faz |
|---|---|
| `transform.edit_fields` | Define campos a partir de expressões JMESPath sobre cada `item`, remove campos, ou mantém apenas os definidos |
| `transform.sort` | Ordena por campos por vez, crescente ou decrescente |
| `transform.limit` | Mantém os primeiros ou os últimos itens |
| `transform.remove_duplicates` | Mantém o primeiro de cada conjunto de itens iguais nos campos nomeados, ou no item inteiro |
| `transform.aggregate` | Coleta os valores de cada campo entre os itens em uma lista por campo, como `values` |
| `transform.split_out` | Transforma uma lista dentro de cada item em itens próprios |
| `transform.summarize` | Conta, soma, tira média, encontra o menor ou maior, ou conta os valores distintos, por grupo |
| `transform.date_time` | Agora, ou um `value` vinculado deslocado por uma quantidade, escrito em um fuso horário — o do fluxo de trabalho, a menos que a etapa indique um |
| `transform.crypto` | Faz hash ou codifica em base64 o `text` vinculado, ou faz um UUID ou hex aleatório |

Um campo é um caminho com pontos, `customer.email`, e um item sem ele nunca é um
erro. Sort o coloca por último, Remove duplicates trata "ausente" como um valor
próprio, Aggregate e Summarize o deixam de fora, Split out mantém o item como está, e
Edit fields define `null` onde sua expressão não encontra nada. Crypto não é para
segredos: nada nele tem chave.

Encadeadas, elas respondem a perguntas comuns sem etapa de código:

- **Os melhores leads, uma vez cada** — **Remove duplicates** em `email`, **Sort** por
  `score` decrescente, **Limit** para 10, depois **Edit fields** mantendo apenas `name` e
  `score`, pronto para uma mensagem.
- **Totais por região** — **Split out** `lines`, para que cada linha de pedido seja um item, depois
  **Summarize** a `sum` de `amount` agrupada por `region`: um item por região com
  `sum_amount`.
- **Uma lista de endereços** — **Aggregate** `email` entrega `values.email`, cada
  endereço em uma lista, para qualquer configuração que recebe uma lista.

Cada etapa lê `items` da anterior. `tests/integration/test_workflow_transform_composed.py`
executa as duas primeiras como escritas.

::: app.workflows.nodes.transform._handler.EditFieldsConfig

::: app.workflows.nodes.transform._handler.SummarizeConfig

::: app.workflows.nodes.transform._handler.DateTimeConfig

## logic.if e logic.merge { #logic-if-and-logic-merge }

`logic.if` avalia uma condição JMESPath sobre seu `value` vinculado e continua
pela porta `true` ou `false`. Cada nó no ramo não tomado é
registrado como `skipped`. `value` precisa estar vinculado: a publicação, e uma execução de teste do
rascunho, recusam a etapa sem ele; uma versão publicada antes continua executando e
lê nulo.

`logic.merge` reúne ramos novamente. Por padrão, ele espera pelo **ramo que executou**: ele
executa uma vez que aquele ramo o alcança e entrega a saída do ramo como `value`.
A publicação verifica que isso é seguro, e recusa um merge cujas entradas podem executar na
mesma execução. Entradas que saem de uma etapa por portas diferentes não podem, quando a
etapa recebe exatamente uma porta por execução — um If, um Switch, uma decisão, `ai.classify`, uma
verificação de tabela, uma aprovação ou uma etapa que roteia seus erros. Braços de diferentes tais
etapas que se excluem mutuamente, como um If aninhado que compartilha seu else, também não
podem.

Um merge pode receber duas ou mais portas daquela etapa diretamente, sem nada
entre elas, como `needs_reply` e `unsure` de `ai.classify`: ele executa uma vez,
para a porta que a etapa tomou. Duas conexões da mesma porta permanecem recusadas.

Ramos que executam lado a lado, como as pernas de um [Split](#logic-split), precisam de
**Wait for** (Aguardar) definido como **All branches** (Todos os ramos) (`wait_for: all`). O merge então executa uma vez que
cada entrada se estabeleceu e entrega a saída de cada ramo sob `branches`, um
objeto por nome de ramo, em vez de `value`. Um ramo é nomeado por sua entrada `branch_keys`:
o editor preenche uma para cada conexão, a partir do nome da etapa ou do ramo do Split,
e uma etapa posterior lê `branches.<name>`. A publicação recusa um nome que
nada tem e dois ramos com um nome.

A publicação também recusa **All branches** quando uma entrada não tem certeza de chegar
sempre que o merge executa, referenciando-a, e quando apenas uma entrada pode algum dia executar, o que
precisa de **The branch that ran** (O ramo que executou). `branches` é armazenado
como o resultado de qualquer etapa: um acima do limite inline faz a etapa falhar com
`NODE_OUTPUT_TOO_LARGE`, então entregue arquivos como referências.

Um grafo armazenado mais antigo que espera por todos os ramos e é atingido por apenas alguns
deles faz a execução falhar com `JOIN_INCOMPLETE`, referenciando o merge. A publicação recusa
tal grafo; o código permanece como uma rede de segurança. `wait_for` e `branch_keys` têm
padrões, então um merge armazenado sem configuração continua esperando pelo ramo que executou.

Qualquer etapa com várias conexões de entrada é uma junção, e não precisa de merge. Ela executa uma vez que
cada etapa que leva a ela se estabeleceu, se pelo menos uma conexão está ativa, e é
pulada quando nenhuma está. Ela também é pulada quando uma fonte falhou sem rota de erro:
aquela falha já é da execução para relatar. Os vínculos de uma junção podem ler apenas etapas
com certeza de terem executado antes dela, então uma junção pode ler cada perna de um grupo paralelo, mas
não um braço de um If.

Uma regra, categoria, ramo ou escolha que você referencia se torna uma porta de saída, então ela não pode
reutilizar uma porta que sua etapa já tem: `in`, `otherwise`, `other`, `default`,
`approved` e `rejected` na etapa que os tem, `unsure` em um classificador com
uma confiança mínima, e `error` em uma etapa que roteia seus erros. O editor
marca o nome e a publicação o recusa, dizendo qual nome entra em conflito e para renomeá-lo.

Expressões podem selecionar, filtrar e comparar, e chamar um conjunto fixo de funções
puras: `abs`, `avg`, `ceil`, `contains`, `ends_with`, `floor`, `join`,
`keys`, `length`, `max`, `merge`, `min`, `not_null`, `reverse`, `sort`,
`starts_with`, `sum`, `to_array`, `to_number`, `to_string`, `type` e
`values`. Nulo, `false`, e uma string, lista ou objeto vazio são falsos, e
tudo o mais é verdadeiro, incluindo `0`. Uma expressão que não analisa, ou
chama qualquer outra coisa, não pode ser publicada.

::: app.workflows.nodes.logic_if._handler.LogicIfConfig

::: app.workflows.nodes.logic_merge._handler.LogicMergeConfig

::: app.workflows.nodes.logic_merge._handler.MergeBranchKey

::: app.workflows.nodes.logic_merge._handler.LogicMergeOutput

## logic.split { #logic-split }

**Split** (Dividir). Envia a execução por cada um de seus ramos de uma vez. Cada ramo tem um
nome, que é sua porta de saída, e há de dois a vinte. Nada é escolhido e
nenhuma condição é lida: cada ramo é sempre tomado, e as etapas depois deles executam
lado a lado. A etapa não entrega nada, então uma etapa em um ramo se vincula ao que executou
antes do Split. Um nome de ramo não pode ser `in`, ou reutilizar um nome que a etapa tem.

Um Split não pode rotear seus erros, porque um Split que falhou não iniciou nenhum ramo:
a publicação recusa `on_error: route` nele, e as próprias etapas de cada ramo roteiam
os seus. Os ramos se encontram novamente em um [`logic.merge`](#logic-if-and-logic-merge)
que espera por todos eles, ou em qualquer etapa que os tem como entradas. Qualquer outra etapa
também pode enviar uma porta para várias etapas, e aquelas etapas executam de uma vez da mesma forma;
um Split referencia os ramos e os mantém em vista.

::: app.workflows.nodes.logic_split._handler.LogicSplitConfig

## logic.switch { #logic-switch }

**Switch.** Envia a execução pelo primeiro de muitos ramos cuja regra vale. Cada
regra tem um nome, que é a porta de seu ramo, e uma condição JMESPath sobre o
`value` vinculado, tentada em ordem; `otherwise` recebe a execução quando nenhuma vale. `value`
precisa estar vinculado: a publicação, e uma execução de teste do rascunho, recusam a etapa sem ele;
uma versão publicada antes continua executando e lê nulo. Seus
ramos se reúnem em um `logic.merge` que espera pelo ramo que executou, o que a
publicação aceita porque exatamente um é algum dia tomado. Uma regra que falha em seus dados faz a etapa falhar com `CONDITION_FAILED` e
referencia a regra.

::: app.workflows.nodes.logic_switch._handler.LogicSwitchConfig

::: app.workflows.nodes.logic_switch._handler.LogicSwitchOutput

## knowledge.search { #knowledge-search }

Busca em coleções de conhecimento um `query` vinculado e retorna as passagens como
fontes tipadas, as melhores primeiro. Um resultado vazio é uma busca bem-sucedida. Uma
coleção que foi excluída, ou não é mais legível pelo principal da execução, faz
a etapa falhar com `COLLECTION_NOT_ACCESSIBLE`. A etapa nunca busca em menos
coleções do que o grafo referencia.

Coleções que compartilham um nome de coleção são buscadas juntas, cada uma sob sua
própria base. Uma que compartilha seu nome com outra de um escopo diferente — uma
coleção de todo o aplicativo e a de uma organização — não pode ser, então a publicação recusa
a etapa e uma execução a faz falhar com `COLLECTIONS_SHARE_STORAGE`; busque nelas em
etapas separadas.

Um documento mantido em várias [edições](../file-processing.md#editions-of-one-document) é buscado em sua edição atual, e `older_editions` na saída referencia as outras. Vincule o `document` opcional para buscar um documento por seu nome ou parte dele, e `edition` para outra edição dele; um valor em branco conta como ausente. Um nome que corresponde a vários documentos faz a etapa falhar com `DOCUMENT_AMBIGUOUS`, e um que não corresponde a nenhum, ou uma edição ausente, com `DOCUMENT_NOT_FOUND`. Nenhum dos dois é repetido, e `details.names` lista os nomes que funcionam.

::: app.workflows.nodes.knowledge_search._handler.KnowledgeSearchConfig

::: app.workflows.contracts.io.SourceRef

## knowledge.add { #knowledge-add }

Adiciona um texto vinculado com um `title`, ou um arquivo da execução, a uma a cinco coleções de
conhecimento, pelo mesmo envio que a página de uma coleção usa: suas próprias configurações de análise
e divisão em trechos, a verificação de orçamento da organização, e ingestão enfileirada em
vez de aguardada. Um texto é armazenado como `<title>.md`, e um documento do
mesmo nome é substituído em vez de duplicado, então uma nova tentativa o atualiza. Uma
coleção à qual o principal não pode adicionar faz a etapa falhar com
`KNOWLEDGE_ADD_REFUSED`.

::: app.workflows.nodes.knowledge_add._handler.KnowledgeAddConfig

## Etapas de modelo { #model-steps }

Quatro etapas pedem a um dos modelos da organização uma coisa, sem ferramentas. Cada uma
executa como o próprio agente da etapa — criado em sua primeira execução, republicado quando suas
configurações mudam — pelo mesmo executor de `agent.run`, então o
`max_cost_usd` da etapa, o orçamento do fluxo de trabalho e o limite da organização são verificados
antes da requisição, seu custo é contabilizado na execução, e ela aparece em Atividade.
A publicação verifica que o autor pode usar o modelo.

| Etapa | Faz | Entrega |
|---|---|---|
| `ai.prompt` | Responde a um `prompt` vinculado sob as `instructions` da etapa | `text`, e `structured` quando `structured_output_schema` pede um objeto |
| `ai.classify` | Coloca um `text` vinculado em uma das `categories` da etapa, ou `other` | Sai pela porta da categoria, com a `category`, um `reason` de uma frase, o `text` e `confidence`; abaixo de `min_confidence`, por `unsure` |
| `ai.extract` | Extrai os campos que `output_schema` referencia de um `text` vinculado, deixando de fora o que ele não diz | `data`, um objeto daquela forma |
| `ai.rewrite` | Resume (`short`, `medium`, `long`), traduz para `language`, ou reescreve um `text` vinculado em um `style` | `text` |

As categorias de um classificador são suas portas, em ordem, e o modelo só pode
responder com um de seus nomes ou `other`. Uma resposta que não é o objeto que uma
etapa pediu a faz falhar com `STRUCTURED_OUTPUT_MISMATCH`; um limite gasto a faz falhar
com `AGENT_BUDGET_EXCEEDED`.

Com `min_confidence` definido, o modelo também relata sua própria confiança na
categoria, de 0 a 1. Isso é sua palavra, não uma probabilidade, e não é
calibrado: teste um limiar em seus próprios casos com as
[avaliações](../workflows.md#evals-for-a-model-step) da etapa antes de confiar nele. O mínimo
adiciona uma porta `unsure` após `other`: abaixo dele, a etapa sai por aquela porta,
carregando a mesma saída, então a `category` ainda está lá para o fluxo de trabalho usar.

Sem um mínimo, não se pede um número ao modelo, o prompt fica inalterado,
`confidence` é nulo e a categoria sempre vence. Uma resposta sem número nunca
sai por `unsure`, e enquanto a porta existe, `unsure` não pode ser um nome de categoria.

A etapa sai por exatamente uma porta, então um `logic.merge` pode reunir seus ramos:
envie `unsure` e uma categoria por um caminho, ou duas categorias para uma etapa de log.

::: app.workflows.nodes.ai_classify._handler.AiClassifyConfig

::: app.workflows.nodes.ai_classify._handler.AiClassifyOutput

## Decisões { #decisions }

Três etapas fazem a um modelo de decisão nativo uma pergunta tipada sobre um `text` vinculado. Escolha um perfil de modelo com seu provedor, chave de cofre e endpoint. Configurações existentes usando uma chave TypeSafe e modelo Jev ainda carregam inalteradas. As capacidades do provedor determinam quais formas de pergunta são aceitas.

O modelo retorna uma resposta e confiança. Abaixo de `min_confidence`, a etapa segue `unsure`; o fluxo de trabalho pode escalar ou escolher outro caminho. Perfis nativos usam OpenAI, Google, OpenRouter, TypeSafe ou um endpoint System One personalizado pelo Pydantic AI. Veja [modelos de decisão](../models.md#decision-models) para disponibilidade de provedores e a distinção de avaliações LLM.

| Etapa | Pergunta | Sai por |
|---|---|---|
| `decide.yes_no` | uma pergunta sim ou não | `yes`, `no` ou `unsure` |
| `decide.choose` | qual de até 255 opções se encaixa | `out` com a `choice`, ou `unsure` |
| `decide.score` | onde o texto se situa em uma rubrica de 2 a 10 níveis | `out` com o `score`, ou `unsure` |

Credenciais e acesso são verificados na publicação e novamente para cada execução. Uma chave legada removida dá `SECRET_NOT_USABLE`; um perfil não nativo dá `DECISION_MODEL_REQUIRED`. Falhas do provedor dão `DECISION_FAILED` sob a política de novas tentativas da etapa. O gasto conta para os orçamentos do fluxo de trabalho e da organização. O merge pode reunir ramos de decisão.

::: app.workflows.nodes._decide.DecisionConfig

::: app.workflows.nodes.decide_choose._handler.ChooseConfig
    options:
      show_bases: false

::: app.workflows.nodes.decide_score._handler.ScoreConfig
    options:
      show_bases: false

## Canais { #channels }

Slack, Mattermost e Telegram têm cada um um grupo próprio de etapas que agem
como um dos bots da organização naquela plataforma, pelo adaptador pelo qual suas respostas
já passam, para que uma mensagem que um fluxo de trabalho envia chegue como aquele bot, e uma etapa
possa ler o que o bot pode ler. Uma plataforma tem apenas as etapas que seus bots podem realizar.

| Etapa | Slack | Mattermost | Telegram | Entrega |
|---|---|---|---|---|
| **Send a message** (Enviar uma mensagem) (`<platform>.message.send`) | sim | sim | sim | onde foi enviada |
| **Read messages** (Ler mensagens) (`<platform>.messages.read`) | sim | sim | - | `messages`, as mais antigas primeiro |
| **List members** (Listar membros) (`<platform>.members.list`) | sim | sim | administradores | `members`, com seus ids de plataforma |
| **Find channels** (Encontrar canais) (`<platform>.channels.find`) | sim | sim | - | `channels` |

Uma etapa recebe um bot apenas de sua própria plataforma, e um bot fala por toda a
organização, então agir como um precisa de `channels:manage`: o autor do grafo para
publicar, o principal da execução em cada execução. Um bot excluído, desativado ou de outra
plataforma interrompe a etapa com `CHANNEL_NOT_USABLE`. Uma plataforma que recusa uma chamada em
tempo de execução a faz falhar com `CHANNEL_UNSUPPORTED`, e uma que não responde com
`CHANNEL_CALL_FAILED`. O envio nunca é repetido por conta própria.

**Send a message** responde dentro de uma thread quando `thread_id` está definido: a data/hora de thread do Slack,
o id da publicação raiz do Mattermost ou o número do tópico de fórum do Telegram. A mensagem
é publicada na thread, nunca como uma resposta citada. Um `thread_id` vazio publica no
próprio canal. Um id de canal ou thread com um `:` nele, ou uma thread do Telegram que não é
um número, falha com `CHANNEL_TARGET_INVALID` antes de qualquer coisa ser enviada.

Um bot do Teams tem duas etapas próprias e nada com que escutar: um fluxo de trabalho pode publicar
como um bot do Teams, mas não ser iniciado por um. **Send a message** (`teams.message.send`) publica
`text` como Markdown em um canal de equipe e entrega o `message_id` que o Teams deu a ele,
com o `conversation_id` do canal e o `thread_id` em que ele respondeu, se houver.
**Update a message** (Atualizar uma mensagem) (`teams.message.update`) recebe aqueles três ids e substitui o
texto da mensagem; definir o mesmo texto duas vezes deixa a mesma mensagem, então ele é
repetido.

O canal é o id que `GET /channels/teams-conversations` lista, um canal de equipe
em que o bot da etapa está: o canal de outro bot, um chat em grupo, ou um canal que o Teams
diz que o bot deixou falha com `CHANNEL_NOT_IN_CONVERSATION`. `reply_to` responde na
thread de uma publicação de canal, dado o `message_id` daquela publicação; um id de mensagem que o Teams não
conhece falha com `CHANNEL_MESSAGE_NOT_FOUND`. Bots não podem adicionar reações emoji no Teams,
então não há etapa de reação.

Um envio nunca é repetido, porque uma segunda tentativa publica uma segunda mensagem. Quando o Teams
publica a mensagem, mas não retorna nenhum id para ela, a etapa falha com
`CHANNEL_SENT_WITHOUT_ID`; quando o Teams para de responder após a mensagem ter sido enviada, ela
falha com `CHANNEL_SEND_UNCERTAIN`. Verifique o canal antes de executar qualquer uma novamente.

Em **Send a message** para Teams, Slack, Telegram ou WhatsApp, adicione até três **Buttons** (Botões). Um link abre um endereço HTTPS. Uma resposta pausa esta etapa até a primeira pessoa no chat escolher uma opção. Vincule `choice` na próxima etapa para ler o valor, ou o rótulo se você deixou o valor em branco. Qualquer pessoa no chat pode responder. Use uma etapa de aprovação para autorização.

Links sozinhos continuam imediatamente. Esperar 24 horas sem uma resposta falha com `CHANNEL_CHOICE_TIMEOUT`. Em `whatsapp.message.send`, defina `channel_id` como o ID de usuário com escopo comercial do cliente e deixe a thread vazia. O bot precisa de uma janela de mensagens de 24 horas aberta ou a etapa falha com `CHANNEL_WINDOW_CLOSED`. Cada link chega separadamente.

**Teams Adaptive Cards.** Em qualquer etapa do Teams, insira `card_title` para colocar o `text` obrigatório em um card. Você pode vincular `card_status`, `card_subtitle`, `card_logo_url` e até três pares de `card_label_1` e `card_value_1` até `card_label_3` e `card_value_3`. Por exemplo, compare *Planned* (Planejado) (12 unidades) com *Counted* (Contado) (15 unidades). O Teams controla o estilo. Use endereços HTTPS públicos sem credenciais. O Teams carrega o logotipo.

Defina `card_details` para texto extra e opcionalmente `card_details_label` para o alternador. Todas as pessoas que recebem o card também recebem o texto oculto. Expandi-lo ou abrir um link deixa o fluxo de trabalho esperando por quaisquer botões de resposta. Mantenha informações essenciais em `text` para clientes sem o alternador.

Após uma escolha, vincule os três IDs de Send para Update. Para um recibo compacto, defina `card_completed` como verdadeiro, forneça um título e texto curtos, e omita a comparação. Update substitui a mensagem inteira e mostra ✅ ao lado do título. Vincule tanto `card_link_label` quanto `card_link_url` novamente para manter um link. Update não aceita botões de resposta. Um card com mais de 24.000 bytes serializados falha com `CHANNEL_CARD_TOO_LARGE` antes da entrega.

::: app.workflows.nodes._channels.ChannelBotConfig

::: app.workflows.nodes.channel_read._handler.ChannelReadConfig
    options:
      show_bases: false

::: app.workflows.nodes.channel_read._handler.ChannelReadOutput

::: app.workflows.nodes.channel_members._handler.ChannelMembersOutput

::: app.workflows.nodes.channel_find._handler.ChannelFindOutput

## memory.observe { #memory-observe }

Registre uma entrega Gmail verificada ou webhook assinada na memória da organização.
Esta etapa de escrita precisa de um fluxo de trabalho publicado e `context:edit` em toda a organização
na publicação e em tempo de execução. Sua configuração define o tipo de objeto, nome de exibição,
chave comercial externa e propriedade. Execuções de rascunho retornam `preview`.

Para [Gmail](#trigger-gmail), use o endereço completo do remetente no gatilho e
configure `deadline`. O manipulador lê uma linha exata `Deadline: YYYY-MM-DD` ou
`Deadline: cancelled` da mensagem admitida. Ele verifica a autorização original da
caixa de correio antes de escrever.

Para [Webhook](#trigger-webhook), o corpo JSON assinado tem `record_key`,
`object_key`, `subject`, `value`, `quote` e `effective_at`. A chave do objeto
e o assunto precisam corresponder à configuração da etapa. Use uma string, inteiro,
booleano ou nulo para o valor e uma data/hora ISO com um deslocamento.

A saída fornece `claim_id`, `status` e `changed`. Ramifique em
`changed` e use [Notify members](#notification-send) (Notificar membros) quando quiser
anunciar uma revisão. Observações duplicadas, disputadas e atrasadas relatam
seu próprio status. As regras existentes de entrega de fluxo de trabalho e novas tentativas de nó se aplicam.

Para vários objetos do mesmo tipo e propriedade, habilite **Allow a signed
webhook namespace** (Permitir um namespace de webhook assinado) e configure um prefixo como `crm:deals/`. O corpo assinado
então precisa de `object_name` e um `object_key` como `crm:deals/42`.
Sem a opção, a chave e o nome de exibição permanecem fixos no fluxo de trabalho.
O Gmail usa uma chave fixa.

## agent.run { #agent-run }

Pergunta a um agente publicado, na versão exata que a etapa fixa ou, com
`agent.follow_live`, em qualquer versão que esteja ativa quando a etapa executa, pelo mesmo
executor do chat e da API, com o orçamento, aprovações, barreiras de proteção e
histórico de execuções do agente.

Uma versão ativa que não pode executar — o agente foi arquivado, nunca
publicado, desativado, ou o principal da execução perdeu `agents:run` — faz a etapa falhar
com o motivo do registro; ela nunca volta para uma versão mais antiga. A execução do agente
registra a versão que respondeu, e a visualização da execução a mostra como "live (vN)".

A execução é registrada com a superfície `workflow`. `sources` vinculadas
são acrescentadas ao prompt como contexto numerado. Uma chamada de ferramenta controlada por aprovação
deixa a etapa em espera, e a decisão retoma a mesma execução do agente.

A ferramenta existente `ask_user_question` também deixa esta etapa em espera. O fluxo de trabalho mostra `waiting_for_user`; seu card de pergunta está disponível no chat de origem e na visualização da execução. Somente a pessoa perguntada pode responder. As respostas são salvas antes de a continuação do fluxo de trabalho ser enfileirada, e retomam a chamada de ferramenta pendente sob o orçamento atual do fluxo de trabalho. Recarregar a página não descarta a pergunta. Cancelar o fluxo de trabalho fecha suas execuções de agente em espera; perguntas não respondidas expiram após `QUESTION_EXPIRY_HOURS` (24 por padrão).

Isso se aplica ao próprio agente da etapa quando uma pessoa conectada está por trás da execução. Execuções de origem pública não têm pessoa para perguntar. Delegados ainda precisam de uma superfície de pergunta ativa. Se um modelo agrupa uma pergunta com uma chamada controlada por aprovação, a aprovação tem prioridade e aquela pergunta é tratada como recusada quando a aprovação retoma.

`inline` configura o agente na etapa em vez de `agent`, e exatamente um dos
dois está definido. A spec é da etapa, versionada com o grafo: a primeira execução
cria um agente de propriedade do fluxo de trabalho, mantido fora do catálogo e acessado
pelo acesso do fluxo de trabalho, e uma execução cuja spec difere da versão mais nova daquele agente
publica uma primeiro, verificada como a publicação de um agente é. Publicar
o fluxo de trabalho verifica a spec contra o acesso de seu autor. `max_cost_usd` limita uma
execução: o agente para antes de uma requisição de modelo além dele, e a etapa falha
com `AGENT_BUDGET_EXCEEDED`.

Um agente com um formato de resposta próprio entrega seu objeto como `structured`.
`structured_output_schema` pede outra forma em seu lugar: o agente é executado
com aquele esquema, e uma resposta que o quebra é enviada de volta ao modelo para ser
corrigida. O objeto é verificado mais uma vez antes de qualquer coisa posterior executar. Um
agente que nunca produz um que se encaixa faz a etapa falhar com `AGENT_RUN_FAILED`,
e a mensagem de erro diz que a última resposta não correspondeu ao esquema, ou que
o modelo continuou respondendo em outra forma. Ela nunca cita a resposta. Uma resposta
sem objeto onde um foi pedido faz a etapa falhar com
`STRUCTURED_OUTPUT_MISMATCH`.

A publicação recusa um esquema que o validador não pode verificar, como um padrão com um
lookaround ou uma referência anterior. Uma etapa publicada antes daquela recusa executa com
aquela palavra-chave deixada sem verificação.

Um modelo que não pode ser forçado a chamar uma ferramenta enquanto pensa, como o Claude,
que pensa por padrão a partir da família 5, recebe o esquema pela própria saída de esquema JSON de seu
provedor em vez de uma ferramenta `answer`. Um esquema que uma
gramática estrita não pode expressar, como um com um valor JSON livre ou limites
numéricos, é sempre enviado como uma ferramenta não estrita. Tal modelo pode respondê-lo em texto
e ser enviado de volta para tentar novamente.

| Execução do agente terminou | Resultado da etapa |
|---|---|
| Concluída | Concluída |
| Aguardando aprovação | Espera, depois retoma a mesma execução |
| Aguardando resposta | Espera pela pessoa, depois retoma a mesma conversa |
| Orçamento excedido | `AGENT_BUDGET_EXCEEDED` |
| Barreira de proteção bloqueou | `AGENT_GUARDRAIL_BLOCKED` |
| Caso contrário | `AGENT_RUN_FAILED`, com o motivo que a execução armazenou |

`attachments` vinculados são imagens dos arquivos da execução — um download, uma página PDF renderizada,
uma foto transformada — mostradas ao agente como imagens em vez de como um link que ele
não pode abrir. Apenas PNG, JPEG, WebP e GIF são mostrados. Qualquer outro arquivo falha com
`UNSUPPORTED_ATTACHMENT_TYPE`, então leia o texto de um documento com `text.extract` primeiro.

Ela nunca é repetida automaticamente, porque um agente pode ter chamado ferramentas com
efeitos colaterais.

::: app.workflows.nodes.agent_run._handler.AgentRunConfig

::: app.workflows.nodes.agent_run._handler.AgentRunOutput

## http.request { #http-request }

Chama uma API HTTP. Cada requisição e cada redirecionamento passa pela verificação SSRF da implantação
e é enviado ao endereço que aquela verificação aprovou. Um host privado que o operador
lista em [`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings) também é admitido,
mas apenas para uma URL que começa lá: um redirecionamento de uma URL pública nunca chega a ele.

Uma URL vinculada a partir de um gatilho público (um webhook, um formulário, um e-mail) ou dos argumentos de ferramenta de um agente pode indicar qualquer host listado, então liste apenas hosts que verificam sua própria credencial.

Uma credencial é uma
[credencial HTTP](../secrets.md#kinds) do cofre, e ela é
enviada apenas às origens que o segredo permite. A resposta é lida sob
`max_response_bytes` e devolvida sem `Set-Cookie`, os cabeçalhos de autenticação
ou o token. Uma resposta que é HTML volta como texto em `body`; vincule-a
a [`html.parse`](#html-parse) para ler seu texto, links e elementos.

A credencial vai como um token bearer, autenticação Basic, um cabeçalho que você informa
ou, com `query`, um parâmetro de URL que você referencia. **Import cURL** (Importar cURL) no editor lê um
comando colado da documentação de uma API no método, URL, cabeçalhos e corpo JSON. Uma
credencial no comando nunca é mantida na etapa: a etapa é definida para enviá-la
da mesma forma, e o formulário do cofre abre com ela preenchida.

Um `GET` pode paginar por uma lista com `pagination`: seguindo uma próxima URL que a
resposta referencia, enviando de volta um cursor, ou contando um parâmetro de página para cima. Os itens de
`items_path` de cada página são coletados em `items`, em ordem. A paginação para quando
não há próxima página, quando uma página não tem itens, ou em `max_pages`, quando
`complete` é falso. Todas as páginas juntas leem no máximo
`max_response_bytes`, e uma próxima página em outra origem não recebe credencial.

| O que aconteceu | Resultado |
|---|---|
| A URL é loopback, metadados, não http(s), ou privada e não está na [`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings) do operador | `URL_REFUSED`, nada enviado |
| A URL está fora das origens da credencial | `SECRET_ORIGIN_DENIED`, nada enviado |
| A conexão nunca abriu | `HTTP_UNREACHABLE`, repetido |
| Enviado, sem resposta, `GET` ou um cabeçalho de idempotência | `HTTP_NO_RESPONSE`, repetido |
| Enviado, sem resposta, qualquer outra escrita | Incerto: a execução pausa e aguarda uma pessoa |
| Não 2xx | `HTTP_ERROR_STATUS`, ou a resposta como saída com `on_error_status: complete` |
| Maior que o limite | `RESPONSE_TOO_LARGE` |
| O `items_path` de uma página encontra algo que não é uma lista | `PAGE_ITEMS_NOT_A_LIST` |

::: app.workflows.nodes.http_request._handler.HttpRequestConfig


::: app.workflows.nodes.http_request._handler.HttpAuth

::: app.workflows.nodes.http_request._handler.HttpPagination

::: app.workflows.nodes.http_request._handler.HttpRequestOutput

## mcp.call { #mcp-call }

**Call an MCP tool** (Chamar uma ferramenta MCP) chama uma ferramenta em um dos
[servidores MCP](../mcp.md) da organização, com `arguments` vinculados a partir de etapas anteriores. O editor
oferece os servidores com a marca de seu serviço, depois as ferramentas que o servidor listou
quando foi testado pela última vez; **Refresh tools** (Atualizar ferramentas) o testa novamente. Cada argumento que a
ferramenta recebe é então um campo próprio, digitado ou vinculado, como `arguments/<name>`. Apenas um
servidor de propriedade da organização se qualifica, nunca o próprio de um membro, e a publicação
recusa um servidor que não é da organização, está desativado, ou não listou
a ferramenta. A credencial vem do cofre, como acontece para um agente.

`approval` decide quando uma pessoa aprova a chamada primeiro: `writes`, o
padrão, antes de qualquer ferramenta que o servidor não marca como somente leitura; `all` antes de cada
chamada; `none` nunca. A solicitação vai para a aba **Aprovações**, como
[human.approval](#human-approval), para `approvers` ou para qualquer pessoa detendo
`approvals:decide`. Aprovada, a ferramenta é chamada; rejeitada, a etapa falha com
`MCP_CALL_REJECTED`. Uma marca de somente leitura é a própria afirmação do servidor, então escolha `all`
para um servidor em que você não confia para fazê-la.

A saída é o `text` da resposta, seus dados `structured` quando a ferramenta retorna
alguns, e `is_error`. Um erro com o qual a ferramenta responde faz a etapa falhar com
`MCP_TOOL_ERROR`, a menos que `on_tool_error` seja `complete`.

O MCP não tem chave de idempotência própria. Um servidor que recebe uma como argumento de ferramenta
ainda pode se tornar seguro para tentar novamente: defina **Idempotency key argument** (Argumento de chave de idempotência) (`idempotency_key_argument`) como o nome daquele argumento, e a etapa envia sua chave de operação
estável lá — a mesma em cada tentativa da etapa, e diferente para cada
iteração de um loop — qualquer que seja o valor vinculado a ele. A ferramenta precisa declarar o
argumento como texto.

A publicação recusa um argumento que o esquema registrado da ferramenta
não tem, e uma ferramenta cujo esquema não foi registrado passa, então teste o servidor
primeiro; em tempo de execução, a etapa lista as ferramentas do servidor antes de chamar e falha com
`MCP_IDEMPOTENCY_ARGUMENT_UNDECLARED`, não chamando nada, quando o esquema ao vivo não tem
tal argumento. Uma etapa com chave conta como idempotente: o motor pode executá-la novamente.

Quando a chamada se interrompe, o que acontece em seguida depende de se ela pode ter chegado
ao servidor:

- **Antes da chamada** — o servidor não pôde ser acessado, ou não respondeu à
  conexão ou à listagem de ferramentas — nada foi enviado, e a etapa falha com um
  `MCP_CALL_FAILED` que é repetido.
- **Após a chamada, uma chamada com chave ou uma ferramenta que o servidor marca como somente leitura** (na
  listagem que a etapa acabou de ler, senão na registrada quando o servidor foi
  testado) — a mesma falha repetida, porque repeti-la é seguro.
- **Após a chamada, qualquer outra ferramenta, sem chave** — a ferramenta pode ter agido e nenhuma
  resposta voltou. A etapa termina **Uncertain** (Incerta) com *The tool was called and no
  answer came back; it may have acted* (A ferramenta foi chamada e nenhuma resposta voltou; ela pode ter agido), e a execução espera por uma pessoa, que olha
  o outro sistema antes de executar a etapa novamente.

| O que aconteceu | Resultado |
|---|---|
| O servidor não existe mais ou está desativado | `MCP_SERVER_UNAVAILABLE`, nada enviado |
| Sua credencial precisa ser autorizada novamente | `MCP_SERVER_UNAUTHORIZED`, nada enviado |
| O servidor não oferece a ferramenta | `MCP_TOOL_NOT_FOUND` |
| O servidor não pôde ser acessado, ou se interrompeu, antes ou após uma chamada segura | `MCP_CALL_FAILED`, repetido |
| Ele se interrompeu após uma chamada sem chave a uma ferramenta não conhecida como somente leitura | Incerto: a execução pausa e aguarda uma pessoa |
| A ferramenta não declara o **Idempotency key argument** | `MCP_IDEMPOTENCY_ARGUMENT_UNDECLARED`, nada enviado |
| A ferramenta respondeu com um erro | `MCP_TOOL_ERROR`, ou a resposta como saída |
| A resposta estruturada tem mais de 1 MiB | `MCP_RESULT_TOO_LARGE` |
| A resposta estruturada não é JSON | `MCP_RESULT_INVALID` |
| A etapa não referencia nenhum servidor ou ferramenta | `MCP_CALL_NOT_CONFIGURED`, nada enviado |
| A ferramenta não é permitida nesta conexão | `MCP_TOOL_NOT_ALLOWED`, nada enviado |
| Um aprovador nomeado não pode mais decidir aprovações | `APPROVER_UNAVAILABLE`, nada enviado |
| A chamada não foi aprovada | `MCP_CALL_REJECTED`, nada enviado |

::: app.workflows.nodes.mcp_call._handler.McpCallConfig

::: app.workflows.nodes.mcp_call._handler.McpCallOutput

## notification.send { #notification-send }

Notifica membros da organização pelo centro de notificações: no aplicativo, e-mail,
push, Slack, Telegram, Mattermost, Microsoft Teams, SMS ou iMessage. Destinatários são membros nomeados por id. Em tempo de execução, cada
um precisa ainda ser um membro ativo que pode ver o fluxo de trabalho, e qualquer outra pessoa é
descartada. Se ninguém restar, a etapa falha com `NO_PERMITTED_RECIPIENTS`. As
preferências de cada pessoa para **Workflow notifications** (Notificações de fluxo de trabalho) ainda se aplicam. A etapa
conclui quando a notificação é escrita, e o e-mail é entregue depois.
Uma etapa repetida não escreve uma segunda notificação.

Canais de chat privados exigem a própria rota explícita de notificação do destinatário
e adesão ao canal. Selecionar um canal aqui nunca concede consentimento nem redireciona
uma notificação para um chat fornecido pelo fluxo de trabalho. A varredura de entrega verifica novamente acesso,
preferências e autoridade de rota antes de enviar. A entrega do provedor acontece após
a etapa concluir; a conclusão não prova recebimento.

::: app.workflows.nodes.notification_send._handler.NotificationSendConfig

## email.send { #email-send }

Provedores de entrega reservam cada destinatário único contra cotas compartilhadas do Redis antes de enviar o lote inteiro: `WORKFLOW_EMAIL_MAX_PER_PRINCIPAL_PER_HOUR` (100), `WORKFLOW_EMAIL_MAX_PER_ORG_PER_HOUR` (500) e `WORKFLOW_EMAIL_MAX_PER_DEPLOYMENT_PER_HOUR` (1000). O limite do principal abrange chaves e organizações do mesmo emissor. Janelas fixas de uma hora abrangem execuções e workers; seu limite pode admitir o dobro da cota. O esgotamento dá `EMAIL_DELIVERY_LIMIT`; contadores indisponíveis dão `EMAIL_ALLOWANCE_UNAVAILABLE`, sem envio. Reservas são conservadoras e não são reembolsadas após reserva parcial, falha do provedor ou cancelamento. Provedores apenas de log não consomem cota de entrega. Defina a capacidade da implantação abaixo da cota do retransmissor para deixar margem para e-mail transacional.

**Enviar um e-mail** envia para até dez endereços a partir do próprio remetente da implantação
e [provedor de e-mail](../configuration.md), uma cópia para cada um, para que nenhum destinatário
veja o endereço de outro. É para pessoas fora da organização, como um
lead ou um cliente: membros são contatados por
[notification.send](#notification-send) e suas preferências. `to`, `subject`
e o `body` em texto simples são digitados ou vinculados a partir de etapas anteriores, e
`reply_to` envia respostas para outro lugar que não o endereço de resposta da implantação.

`attachments` recebe até cinco arquivos da execução, como um PDF que uma etapa anterior
renderizou ou um arquivo que um formulário recebeu, e os envia com cada cópia, no máximo
10 MB juntos. Eles são lidos antes de qualquer coisa ser reservada ou enviada, com a mesma
verificação de cada etapa de arquivo: um arquivo que a execução não pode ler falha com
`FILE_NOT_FOUND`, mais do que a etapa carrega com `FILE_TOO_LARGE`, e ninguém
recebe e-mail.

A saída lista os endereços que o provedor aceitou. `delivered` é falso quando
o provedor apenas registra e-mail, que é o padrão de desenvolvimento, para que uma execução nunca
afirme que alcançou alguém que não alcançou. Uma cópia que o provedor recusa faz a etapa falhar
com `EMAIL_NOT_SENT`, informando o que já foi enviado. E-mail não tem chave de idempotência,
então uma etapa repetida envia novamente.

::: app.workflows.nodes.email_send._handler.EmailSendConfig

::: app.workflows.nodes.email_send._handler.EmailSendInput

::: app.workflows.nodes.email_send._handler.EmailSendOutput

## outlook.message.mark { #outlook-message-mark }

**Mark a message** (Marcar uma mensagem) dá a uma mensagem na caixa de correio Outlook da organização um status
que as pessoas podem ver e filtrar no Outlook. Ela adiciona `categories`, pode marcar a
mensagem como lida ou não lida, e opcionalmente a move para `move_to_folder`. Vincule `message_id` e
`mailbox` à saída de [trigger.outlook](#trigger-outlook). A pasta é escrita
como a pasta do gatilho: um nome conhecido ou um caminho de nomes de exibição.

Habilite `mark_read` ou `mark_unread`. Deixe ambos desativados para preservar o estado de leitura
atual. Se ambos estiverem ativados, a etapa falha na validação em tempo de execução antes de
contatar o Outlook.

A etapa lê as categorias da mensagem primeiro e adiciona apenas as ausentes, maiúsculas/minúsculas
ignoradas. Uma categoria que alguém definiu manualmente permanece, e uma nova tentativa não adiciona nada duas vezes.
A mudança registra a versão da mensagem na qual ela foi mesclada, para que uma categoria que
outra execução ou uma pessoa adiciona no mesmo momento seja lida novamente e mantida.

A pasta é procurada antes de qualquer coisa mudar, para que uma pasta ausente não mude nada. As
categorias e o estado de leitura mudam em seguida, e a movimentação vem por último. A etapa
entrega o id que o Graph retorna para a mensagem movida, para que etapas posteriores se vinculem ao
`message_id` desta etapa. Uma movimentação para uma pasta que outro gatilho Outlook observa
pode iniciar aquele gatilho, se a movimentação vier dentro de poucos minutos da chegada da
mensagem.

A etapa não cria as categorias mestras do Outlook nem define suas cores: isso
precisa de `MailboxSettings.ReadWrite`, que a conexão não pede. Crie cada
categoria uma vez no Outlook, com sua cor. Uma categoria que o Outlook não conhece ainda é
adicionada, sem cor.

Mudar e-mail precisa das permissões delegadas `Mail.ReadWrite` e `Mail.ReadWrite.Shared`,
que a conexão Outlook pede ao lado de suas permissões de leitura. Uma
conexão feita antes de ela pedi-las continua consultando, e seus gatilhos continuam
funcionando. Apenas esta etapa falha, com `OUTLOOK_WRITE_NOT_GRANTED`, até alguém com
`mcp:manage` reconectar a caixa de correio a partir do painel da etapa e aceitar a nova
permissão.

O principal da execução também precisa deter `mcp:manage`, ou a etapa falha com
`OUTLOOK_MARK_NOT_ALLOWED`. Uma mensagem excluída ou movida falha com
`OUTLOOK_MESSAGE_NOT_FOUND`, e uma pasta que a caixa de correio não tem falha com
`OUTLOOK_FOLDER_NOT_FOUND`. Se o Graph não puder ser acessado, limitar a etapa ou falhar
com um status 5xx, a etapa falha com `OUTLOOK_UNREACHABLE` e é repetida. Uma
falha carrega o status e os códigos de erro do Graph, nunca seu texto de erro. Quando a movimentação
falha após as categorias ou o estado de leitura mudarem, o `applied` da falha informa
aquelas mudanças (`categories`, `read`, `unread`).

::: app.workflows.nodes.outlook_message_mark._handler.OutlookMessageMarkInput

::: app.workflows.nodes.outlook_message_mark._handler.OutlookMessageMarkOutput

## human.approval { #human-approval }

**Ask for approval** (Pedir aprovação) interrompe a execução até uma pessoa aprovar ou rejeitar o que ela está
prestes a fazer, depois continua por `approved` ou `rejected`. O aprovador lê o
`title` da etapa e os `details` vinculados a ela, na aba **Aprovações** de
Atividade ou por `GET /api/v1/workflow-approvals`. `approvers` e
`approver_groups` informam quem pode decidir: aquelas pessoas e os membros do grupo
detendo `approvals:decide` ([grupos de aprovação](../governance.md#approval-groups)).
Eles são notificados no aplicativo. Com ambas as listas vazias, o membro ativo que
iniciou a execução recebe a solicitação. Execuções sem supervisão usam o proprietário do fluxo de trabalho
se ele for um membro ativo. Se nenhum estiver disponível, membros da organização com
`approvals:decide` a recebem. Um membro pode decidir uma atribuição pessoal a partir de
sua sessão conectada. A solicitação lidera a Inbox (Caixa de entrada) de quem pode decidi-la.
Passado `timeout_hours`, a solicitação expira e a etapa
sai por `rejected` com `decision: "expired"`. Cancelar a execução cancela o que
ela pediu, e também cancelar um fluxo de trabalho que chamou a execução. Cada execução da etapa pergunta uma vez, então uma nova tentativa ou uma iteração de loop nunca
pergunta duas vezes pela mesma coisa.

Aprovadores nomeados precisam ser membros ativos detendo `approvals:decide`. A publicação verifica isso, e a etapa verifica novamente antes de perguntar; uma pessoa que perdeu aquela permissão faz a etapa falhar com `APPROVER_UNAVAILABLE` em vez de deixar uma solicitação indecidível.

Uma etapa pode carregar uma **proposta**: texto vinculado a `proposal`, como uma resposta
redigida. O aprovador a lê ao lado da solicitação. Ative `editable` e a
fila a mostra em um editor, como `text` ou `markdown` (`proposal_format`) sob
`proposal_label` (`Proposal` quando vazio), e o aprovador pode aprovar uma versão
alterada. Uma etapa sem nada vinculado abre um editor vazio, para o caso em que a
redação não produziu nada. `details` fica inalterado e permanece curto; a proposta
pode ter até 100.000 caracteres.

A saída aprovada carrega três campos além da decisão:

- `final` é a versão que o aprovador aprovou, a própria proposta quando ele não
  mudou nada.
- `original` é a proposta como pedida, `""` quando uma etapa editável não tinha nada
  vinculado.
- `edited` é verdadeiro quando `final` difere de `original`. Finais de linha,
  espaços finais e espaço em branco ao redor do texto não são uma diferença.

Uma versão editada é armazenada com espaços em branco iniciais e finais removidos, então uma
edição que começa com um bloco de código indentado perde aquela primeira indentação.

Uma solicitação aprovada em uma etapa `editable` também registra sua proporção de edição, o quanto da
proposta o aprovador mudou, de `0` a `1`. As
[estatísticas](../workflows.md#running-a-workflow) do fluxo de trabalho a relatam com os outros resultados de
aprovação.

Uma etapa que não é `editable` mostra sua proposta somente leitura e, uma vez aprovada,
a entrega inalterada como `final` com `edited` falso, para que etapas posteriores possam vincular
`final` qualquer que seja o modo da etapa. Uma rejeição ou uma expiração não carrega
`final`. Enviar uma versão editada para uma etapa que não é `editable`, ou com uma
rejeição, é recusado com `422`. Um decisor que a etapa não referencia vê a
proposta somente leitura.

Uma etapa pode oferecer **escolhas** em vez de uma aprovação simples, cada uma uma forma de
aprovar: manter um rascunho ou enviá-lo agora, digamos. Dê até cinco, cada uma com um `id`
(letras minúsculas, dígitos e sublinhados, não `in`, `approved` ou `rejected`)
e um `label` de até 40 caracteres. A fila mostra um botão por escolha em
lugar de **Aprovar**, com o rótulo como escrito e não traduzido, e
**Rejeitar** permanece. A etapa então tem uma porta de saída por escolha, em ordem, depois
`rejected`, e nenhuma porta `approved`: uma conexão a partir de `approved` é recusada quando o
fluxo de trabalho é publicado.

A escolha do aprovador é a porta pela qual a etapa sai, e seu `id` é `choice` na
saída. Ele é nulo quando a etapa não tem escolhas, para uma rejeição e para uma
expiração. Uma etapa sem escolhas fica inalterada: ela tem `approved` e `rejected`.
Aprovar uma etapa com escolhas precisa de uma delas como `choice`, e dar `choice`
a qualquer outra decisão é recusado com `422`. As estatísticas não se dividem por escolha.

Se o fluxo de trabalho envia o `final` aprovado por [`mcp.call`](#mcp-call), defina
o `approval` daquela etapa como `none`, ou a pessoa é perguntada duas vezes.

::: app.workflows.nodes.human_approval._handler.HumanApprovalConfig

::: app.workflows.nodes.human_approval._handler.HumanApprovalInput

::: app.workflows.nodes.human_approval._handler.HumanApprovalOutput

## flow.wait { #flow-wait }

**Wait** (Esperar). Segura a execução na etapa por `seconds` após ela ser atingida, ou até um
`until` vinculado, depois continua; no máximo trinta dias. A etapa fica em espera por um temporizador
cuja linha de despacho vence então, para que a espera sobreviva a um reinício de worker sem ocupar
nenhum worker, e outros ramos continuam enquanto isso. Um momento já passado continua de
uma vez, e o prazo da execução ainda se aplica.
Um `until` vinculado mais de trinta dias após a etapa ser atingida faz a etapa falhar com `WAIT_TOO_LONG`.

Com **Wait for a call to the run's resume link** (Esperar por uma chamada ao link de retomada da execução), a etapa espera em vez disso até o
endereço que uma etapa **Resume link** (Link de retomada) deu ser chamado, no máximo `seconds` (trinta dias quando
não definido). Faça `POST` naquele endereço com um objeto JSON, ou nada: a etapa entrega o corpo como
`body`, com `called` verdadeiro, e a execução continua. Ninguém chamando a tempo, ela continua
com `called` falso. Uma chamada enquanto nada espera — antes de a etapa ser atingida, após
ela continuar, ou uma vez que a execução terminou — é recusada com `WORKFLOW_NOT_WAITING` (409), e um
link que não é da execução responde `404`.

::: app.workflows.nodes.flow_wait._handler.FlowWaitConfig

::: app.workflows.nodes.flow_wait._handler.FlowWaitOutput

## flow.await_reply { #flow-await-reply }

**Await email reply** (Aguardar resposta de e-mail). Selecione a caixa de correio Gmail ou Outlook da organização conectada,
um `thread_id` do provedor, um `expected_sender` exato, `not_before` e `deadline` com
fusos horários, e opcionalmente um `anchor_message_id` RFC original. O Outlook pode indicar uma
caixa de correio compartilhada que sua concessão pode ler. A etapa lê apenas metadados, a cada 60–3600
segundos (300 por padrão), usando o temporizador durável existente de fluxo de trabalho. Ela não segura
worker nem modelo enquanto espera. A conta e sua geração de consentimento são retidas
entre despertares; substituir a conta nunca redireciona a expectativa.

`reply` vence quando um remetente correspondente e autenticado respondeu após `not_before` e
não depois do prazo. Cabeçalhos opcionais de resposta RFC estreitam aquela correspondência; eles
nunca autorizam um remetente. E-mails enviados, rascunhos, respostas automáticas e recibos não
contam. Uma verificação final bem-sucedida sem correspondência verificada sai por `deadline`, com
`ignored_unverified` para correspondências de remetente rejeitadas. Isso significa **nenhuma resposta correspondente
verificada**, não prova de que ninguém escreveu. Caixas de correio ilegíveis, grandes demais ou revogadas
falham explicitamente e nunca tomam o ramo de prazo. A varredura limitada admite no máximo
500 mensagens e cinco páginas do Graph. Respostas que chegam antes de a etapa ficar em espera pela primeira vez
ainda são consideradas.

A aba Steps (Etapas) da execução mostra a expectativa. O principal ou um editor de fluxo de trabalho pode
pausá-la ou corrigi-la enquanto em espera (apenas editores para execuções de teste); uma verificação em execução
responde 409. Pausar mantém o prazo original e não realiza leituras de caixa de correio.
Revisar explicitamente o consentimento renovado aceita apenas a mesma conta. Uma etapa que precisa de
atenção ainda exige sua decisão separada de reexecução. Cancelar a execução fecha
seu temporizador e impede trabalho posterior. A expectativa dura no máximo trinta dias;
o próprio prazo do fluxo de trabalho pode encerrar a execução antes. Prepare acompanhamentos no
ramo `deadline` com os nós normais de notificação/aprovação; este nó não envia e-mail.

Se o prazo passar enquanto as verificações estão pausadas, a etapa falha sem ler a
caixa de correio ou afirmar que nenhuma resposta chegou. Retome-a ou corrija-a antes daquele momento.

::: app.workflows.nodes.flow_await_reply._handler.AwaitReplyConfig

::: app.workflows.nodes.flow_await_reply._handler.AwaitReplyInput

::: app.schemas.reply_expectation.ReplyExpectationOutput

## flow.resume_link { #flow-resume-link }

**Resume link.** Entrega `url`, o endereço que retoma as etapas Wait desta execução
esperando por uma chamada — para uma mensagem ou uma requisição antes do Wait, para que quem responder
possa continuar com a execução. Cada execução tem o seu, feito a partir de seu id sob o
segredo da implantação e mostrado a ninguém mais: detê-lo é o que permite a um chamador
retomar a execução, então ele é enviado apenas para onde a resposta deve vir.

Tentar novamente inicia uma execução diferente. Uma etapa Resume link, incluindo uma chamada a partir do Python, gera um link para a nova execução. Isso não redireciona um link antigo nem reenvia uma mensagem que já o entregou.

::: app.workflows.nodes.flow_resume_link._handler.ResumeLinkOutput

## Tratamento de erros { #error-handling }

Cada nó recebe uma `policy` opcional ao lado de sua configuração.

| Campo | Padrão | Efeito |
|---|---|---|
| `timeout_seconds` | nenhum | Uma chamada ainda em execução após esse tempo é cortada. Uma etapa sem escrita externa, ou uma cuja chamada é idempotente, falha com `NODE_TIMEOUT` e pode ser repetida. Uma escrita que pode ter chegado torna-se incerta, e a execução pausa e aguarda uma pessoa |
| `retry.max_attempts` | `WORKFLOW_RETRY_CEILING` | Tentativas no total, a primeira incluída. Apenas uma falha que o nó marca como repetível é repetida, e a publicação recusa mais de uma tentativa para uma etapa cuja chamada não é segura para repetir |
| `retry.backoff`, `base_delay_seconds`, `max_delay_seconds` | `exponential`, `2`, `60` | A espera entre tentativas: fixa, ou dobrando até o teto |
| `on_error` | `fail_run` | `route` envia uma falha que novas tentativas não resolveram para fora da porta `error` do nó em vez de fazer a execução falhar |

Um nó cuja política roteia seus erros tem uma porta de saída `error` extra. Ela
carrega o `WorkflowError`: `code`, `message`, `details` e `retryable`. A
saída normal do nó existe apenas em suas outras portas, então a publicação recusa um
vínculo que lê a saída no caminho de erro, ou o erro no caminho de sucesso.
A porta de erro precisa levar a algum lugar, e os dois caminhos podem se reunir em um
`logic.merge`.

Quando etapas executam em paralelo, cada ramo tem seu próprio manipulador. Um ramo que falha
sem rota de erro faz a execução falhar, e as etapas ao lado dele não iniciam nada mais:
suas aprovações e temporizadores pendentes são retirados, e também as execuções de agente nas quais elas
estão em espera. Uma etapa cujo trabalho já estava em andamento termina e é registrada como
terminada após a execução parar, com sua saída mantida. Uma nova tentativa da execução a reutiliza
em vez de fazê-la novamente, e uma etapa Output ou Respond to webhook reutilizada
relata sua resposta novamente. A publicação recusa um `error.handle` que duas etapas capazes
de falhar na mesma execução ambas alimentam.

Uma etapa que precisa de atenção pode ser resolvida na execução em que está. Marcá-la como
falha a encerra com `STEP_MARKED_FAILED`, que sai por sua porta `error` quando a
etapa roteia seus erros, ou vai para a política de erro de item de seu loop. Fazer a execução falhar
encerra a execução com aquele erro, qualquer que seja a ligação do grafo. Cancelar uma execução, ou uma execução
falhando, fecha uma etapa que precisa de atenção também.

`error.handle` recebe aquele erro em sua porta `in` e sai pelo primeiro ramo
cujo `code` e `retryable` ambos correspondem, ou por `default`, que precisa estar
conectado. `error.raise` faz seu ramo falhar com um código, uma mensagem e detalhes
que o autor define.

Algumas falhas nunca são roteadas. Acesso revogado, um orçamento gasto (o da execução ou o de um
agente), uma execução cancelada, um prazo passado, o teto de nós por execução e um
efeito de resultado desconhecido encerram a execução, qualquer que seja a ligação do grafo. Um conflito de revisão
ou um erro de validação pode ser roteado, mas nunca é repetido cegamente,
porque a mesma entrada falha da mesma forma novamente.

::: app.workflows.contracts.policy.NodePolicy

::: app.workflows.contracts.policy.RetryPolicy

::: app.workflows.nodes.error_handle._handler.ErrorHandleConfig

::: app.workflows.nodes.error_handle._handler.HandledError

::: app.workflows.nodes.error_raise._handler.ErrorRaiseConfig

## Loops { #loops }

`control.foreach` executa seu corpo uma vez para cada elemento de uma lista `items` vinculada,
um elemento de cada vez e em ordem. Ele então continua por sua porta `done`
com `results` em ordem de entrada, `errors` e `count`. O corpo são as etapas que
referenciam o loop em `scope_id`; nenhuma conexão leva para dentro dele. Ele começa em `loop.item`,
que fornece `item`, `index` e `count`, e cada etapa nele precisa ser atingida
a partir de `loop.item` pelas próprias conexões do corpo. Ele termina em `loop.yield`, cujo `value` vinculado é o resultado da iteração.

Nenhuma conexão leva de volta ao loop. Uma etapa no corpo pode se vincular a qualquer coisa
que executou antes do loop, e nada fora do corpo pode se vincular para dentro dele.

A lista é congelada quando o loop começa, então uma iteração nunca vê uma fonte
que mudou durante a execução. Uma lista mais longa que `WORKFLOW_FOREACH_MAX_ITEMS`, ou
maior que `WORKFLOW_FOREACH_MAX_MANIFEST_BYTES`, é recusada em vez de
truncada. Uma lista vazia dá `results: []` sem executar o corpo. As etapas de cada
iteração executam em seu próprio escopo, com suas próprias tentativas, chaves de idempotência
e custos. A próxima iteração é agendada na transação que encerra a
anterior, para que um reinício retome no índice correto e nunca repita uma
escrita confirmada. Uma aprovação dentro de uma iteração retoma aquela iteração.

Com `item_error_policy: stop`, o padrão, o loop falha na primeira iteração
falhada e os detalhes do erro carregam o `scope_path` daquela iteração. Com
`collect`, o resultado do item é `null`, o erro é adicionado a `errors` e o
loop continua. Loops se aninham no máximo `WORKFLOW_FOREACH_MAX_DEPTH` de profundidade, e
cada execução de nó que uma execução cria conta contra `WORKFLOW_RUN_MAX_NODE_RUNS`. Não
há loop `while` e nenhum mapa paralelo.

Um corpo pode se ramificar em pernas paralelas, que executam lado a lado dentro de sua
iteração, e uma iteração termina uma vez que nenhuma de suas etapas está ativa. Quando uma etapa falha
em uma iteração sem rota de erro, `collect` deixa suas irmãs naquela iteração
terminarem e depois avança para o próximo item. `stop` as cancela, retirando suas
aprovações, temporizadores e execuções de agente em espera, e faz o loop falhar. A próxima iteração
nunca começa enquanto uma anterior ainda tem uma etapa executando.

::: app.workflows.nodes.control_foreach._handler.ForeachConfig

::: app.workflows.nodes.control_foreach._handler.ForeachOutput

::: app.workflows.nodes.loop_item._handler.LoopItemOutput

## Virtual Tables (tabelas virtuais) { #virtual-tables }

Sete nós leem e escrevem [Virtual Tables](../virtual-tables.md) pelo mesmo
serviço que o console, a API e as ferramentas de tabela de um agente usam. Validação, conflitos de revisão,
cotas, histórico, recibos e auditoria são os mesmos em cada superfície.

| Nó | Faz | Efeito |
|---|---|---|
| `table.record.create` | Adiciona um registro | escrita |
| `table.record.upsert` | Cria ou atualiza o registro com um id externo | escrita |
| `table.record.update` | Muda algumas células de um registro | escrita |
| `table.record.delete` | Exclui um registro, mantendo seu histórico | escrita |
| `table.record.get` | Encontra um registro por id ou id externo | leitura |
| `table.record.query` | Lê uma página de registros, filtrados e ordenados | leitura |
| `table.create` | Cria uma nova tabela com um esquema tipado | escrita |

Cada nó de registro fixa sua tabela em sua configuração, verificada na publicação contra o
autor do grafo, e verificada novamente como o principal da execução em cada execução. Valores são
vinculados e indexados por id de coluna ou por rótulo de coluna. Um registro volta com seus valores
duas vezes: `values` por id de coluna, para vínculos, e `fields` por rótulo, para ler. Uma chave
que não referencia nenhuma coluna ativa falha com `UNKNOWN_COLUMN`.

Uma escrita carrega a chave de operação da etapa, então uma etapa repetida reproduz sua primeira escrita.
Uma atualização, upsert ou exclusão sem revisão vinculada escreve na revisão atual do registro,
lida sob o bloqueio do registro, e a reprodução se mantém mesmo quando a primeira
escrita já avançou aquela revisão. Uma revisão que mudou é `REVISION_CONFLICT`, que não é repetido: a mesma revisão entraria em conflito novamente, então roteie-a para uma leitura nova com `error.handle`. Um registro ausente
é `found: false` de `table.record.get`, não uma falha. `table.record.query`
lê no máximo 100 registros por página e diz `has_more`. Ele nunca lê uma tabela grande inteira
por conta própria.

`table.create` é seu próprio nó e precisa de `tables:create`. Sua saída carrega a
nova tabela como uma referência à qual a `table` de um nó posterior pode ser vinculada, e o
id de cada coluna por rótulo. Uma tabela que um fluxo de trabalho ativo lê ou escreve, ou uma coluna que ele fixa,
não pode ser arquivada enquanto a versão atual daquele fluxo de trabalho a usa.

Mais quatro etapas leem o que as tabelas da organização são, e não mudam nada.

| Etapa | Faz | Sai por |
|---|---|---|
| `table.list` | lista as tabelas que o principal vê, buscadas por nome | `out`, com `tables` e `total` |
| `table.describe` | lê o nome e as colunas de uma tabela | `out`, com `columns` |
| `table.exists` | se uma tabela com este nome exato existe | `yes`, com seu id, ou `no` |
| `table.record.exists` | se algum registro corresponde aos filtros | `yes`, com o id do primeiro, ou `no` |

`table.exists` corresponde ao nome inteiro sem considerar maiúsculas/minúsculas, para que um fluxo de trabalho possa
criar sua tabela na primeira vez que executa e reutilizá-la depois. As duas perguntas
saem por exatamente uma porta, e um `logic.merge` pode unir os ramos novamente.

`table.record.exists` e `table.record.query` aceitam rótulos de opção de seleção, bem como IDs, em filtros salvos. Eles resolvem rótulos contra a tabela atual antes de consultar; rótulos desconhecidos ou ambíguos permanecem erros de validação.

Um filtro pode receber seu valor de uma etapa anterior. Selecione a coluna e o operador,
depois escolha **Data** ao lado de **Value** (Valor). Por exemplo, para ler uma thread de e-mail,
use `eq` na coluna de ID da thread. No grafo, vincule `filters/0/value` à
porta `out` do gatilho manual com `field_path` definido como `["payload", "thread_id"]`.
A primeira linha tem índice 0. Um valor ausente interrompe a etapa antes da consulta.
Texto na configuração é literal. Filtros dentro de uma ação Python permanecem fixos.

::: app.workflows.nodes.table_list._handler.TableListOutput

::: app.workflows.nodes.table_describe._handler.TableDescribeOutput

::: app.workflows.nodes.table_record_exists._handler.TableRecordExistsConfig

::: app.workflows.nodes._tables.TableRecordOutput

::: app.workflows.nodes.table_record_get._handler.TableRecordLookup

::: app.workflows.nodes.table_record_query._handler.TableRecordQueryConfig

::: app.workflows.nodes.table_create._handler.TableCreateConfig

::: app.workflows.nodes.table_create._handler.TableCreatedOutput

## Arquivos { #files }

Um arquivo que uma etapa faz é armazenado como um arquivo de sua execução e entregue como um `FileRef`: um
id, o tipo que seus bytes acabaram sendo, e um tamanho. Uma etapa lê um arquivo apenas se
sua própria execução o fez ou a execução foi iniciada com ele — um `FileRef` vinculado no
grafo, verificado na publicação contra uma execução que o autor pode ver. Qualquer outro arquivo,
de outra organização ou de outra execução, é `FILE_NOT_FOUND`, então conhecer um id
não concede nada. Os arquivos de uma execução são listados e baixados a partir de sua página.

| Nó | Faz | Efeito |
|---|---|---|
| `http.download` | Busca um arquivo por HTTP, em streaming, e o armazena | escrita |
| `http.upload` | Envia um arquivo para um endpoint HTTP, em streaming a partir do armazenamento | escrita |
| `file.read` | Lê um arquivo como texto, um valor JSON ou linhas CSV | leitura |
| `file.write` | Armazena texto, um valor JSON ou linhas como um arquivo | escrita |
| `text.extract` | O texto de um arquivo TXT, JSON, CSV, PDF de texto ou DOCX | leitura |
| `convert.csv_to_json` | Um arquivo CSV como um arquivo JSON de linhas | escrita |
| `convert.json_to_csv` | Uma lista JSON de objetos planos como um arquivo CSV | escrita |
| `convert.text_to_file` | Texto como um arquivo TXT | escrita |
| `convert.markdown_to_email` | Markdown como um corpo de e-mail, suas imagens de tabela e documento anexadas inline | leitura |
| `convert.pdf_to_png` | Páginas PDF escolhidas como imagens PNG | escrita |
| `image.transform` | Recorta, redimensiona, gira ou converte uma imagem | escrita |

`convert.markdown_to_email` transforma uma célula de texto rico ou a resposta de um agente em um
corpo de e-mail. Cada imagem que o texto mostra de uma tabela, ou de um documento de base de conhecimento
como `picture:<id>`, é lida como o principal da execução e anexada inline,
nomeada no HTML por `cid:`; uma imagem `https://` pública é deixada como escrita.

Seu
`body` e `attachments` estão na forma que o Microsoft Graph recebe, então eles se vinculam
diretamente à `message` da etapa *Send mail* (Enviar e-mail) ou *Create draft* (Criar rascunho) do Outlook. Uma
imagem que a execução não pode ler é `EMAIL_IMAGE_NOT_FOUND`, e imagens além de 3 MiB no total
são `EMAIL_IMAGES_TOO_LARGE`, abaixo dos 4 MB que o Graph aceita em uma requisição.

Um download segue as mesmas regras SSRF e de credencial de `http.request`, até cinco
redirecionamentos. Seu corpo é contado conforme chega e recusado além de `max_bytes`, e seu
tipo é detectado a partir dos bytes, então `expected_content_types` não pode ser enganado por um
cabeçalho. `text.extract` não faz OCR: uma página escaneada faz a etapa falhar com
`TEXT_EXTRACTION_NEEDS_OCR` e referencia as páginas. Um documento corrompido é
`DOCUMENT_CORRUPT`, um documento Word que descompacta além dos limites de arquivo que um envio de chat
tem `DOCUMENT_TOO_LARGE`, e um PDF protegido por senha `DOCUMENT_ENCRYPTED`.

Uma imagem é medida antes de ser decodificada. Sua largura vezes altura, uma caixa de recorte e
um tamanho solicitado são cada um verificados contra `CHAT_IMAGE_MAX_PIXELS`, e o resultado
não carrega nenhum metadado da fonte. Cada etapa que armazena um arquivo armazena um novo
em cada tentativa, então ela é `at_least_once`.
Os arquivos de uma execução podem somar até `WORKFLOW_RUN_MAX_FILE_BYTES`, e os de uma organização até `WORKFLOW_ORG_MAX_FILE_BYTES`. Uma etapa cujo arquivo passaria de qualquer um falha com `FILE_QUOTA_EXCEEDED` e não armazena nada. Para liberar espaço, exclua execuções antigas ou defina uma retenção de execução nos fluxos de trabalho que fazem arquivos.

::: app.workflows.nodes.http_download._handler.HttpDownloadConfig

::: app.workflows.nodes.http_upload._handler.HttpUploadConfig

::: app.workflows.nodes.file_read._handler.FileReadConfig

Conversões CSV permitem no máximo 10.000 linhas, 1.000 colunas e 1.000.000 de células. Ambas as direções limitam a saída codificada pelo `max_bytes` da etapa, antes de armazená-la. A extração de texto PDF recusa mais de 2.000 páginas e para de ler páginas uma vez que `max_chars` é excedido. Arquivos literais são verificados novamente contra o acesso atual ao fluxo de trabalho de origem do principal da execução na admissão.

A saída da sandbox também é limitada enquanto é transmitida em streaming do host. Um arquivo que cresce após a medição não pode contornar o orçamento agregado restante de bytes; o JSON do resultado conta para ele. Execuções chamadas terminadas permanecem disponíveis até seu chamador terminar, para que a retenção não possa fazer o chamador em espera repetir seus efeitos colaterais.

::: app.workflows.nodes.text_extract._handler.TextExtractOutput

::: app.workflows.nodes.convert_pdf_to_png._handler.ConvertPdfToPngConfig

::: app.workflows.nodes.image_transform._handler.ImageTransformConfig

## Python { #python }

**Python with actions** (Python com ações) (`code.python.actions`) executa seu script sem um modelo. Ferramentas disponíveis podem ser chamadas diretamente com argumentos de palavra-chave.

- `mcp__github__search_issues(query="repo:org/project is:open")` chama uma ferramenta na conexão `github`. O fluxo de trabalho usa a lista de ferramentas descoberta mais recente de conexões habilitadas que o publicador pode usar, filtrada pelas ferramentas permitidas de cada conexão. Teste uma conexão para descobrir ou atualizar suas ferramentas.
- `workflow__table_record_get(table={...}, external_id="ticket-42")` e `workflow__agent_run(agent={...}, prompt="Summarize this")` chamam ações do catálogo. Passe configurações como a referência de tabela ou agente junto com as entradas da ação. Use **Insert function call at cursor** (Inserir chamada de função no cursor) para começar a partir da assinatura da ação.
- `step__save_customer(values={...})` chama uma etapa de canvas elegível chamada **Save customer** (Salvar cliente) com suas configurações fixas.

Nomes usam letras minúsculas, dígitos e sublinhados. O fluxo de trabalho adiciona um sufixo quando nomes colidiriam caso contrário. A publicação congela os nomes chamáveis e as ações. Testes de rascunho usam o catálogo atual. Cada chamada ainda verifica as permissões atuais e segue as regras de aprovação, orçamento e novas tentativas da ação. Para um recurso selecionado no script, a chamada verifica o acesso para o principal da execução e o publicador do fluxo de trabalho. Chamadas MCP diretas mantêm a aprovação de escrita habilitada.

Por exemplo, procure um registro de tabela sem vínculo manual:

```python
record = workflow__table_record_get(
    table={"table_id": args["table_id"], "schema_version": 1},
    external_id="ticket-42",
)
record["found"]
```

Escolha **Bind function** (Vincular função) para selecionar uma ação e dar a ela um nome Python. Após adicionar o vínculo, use os mesmos seletores do canvas para definir opções fixas, como uma tabela ou as pessoas e grupos que podem aprovar uma chamada MCP. Você pode editar ou remover vínculos no editor.

Chame uma função vinculada com argumentos de palavra-chave para as entradas da ação e campos de dados vinculáveis, como um nome de arquivo ou URL. A função retorna o mesmo objeto de saída que sua etapa de canvas.

Se você salvou **Compare texts** como `compare`, `compare(a=args["expected"], b=args["actual"])["score"]` passa apenas a pontuação de similaridade para a próxima etapa como `result`.

Se você salvou um vínculo de ferramenta MCP como `lookup`, chame `lookup(arguments={"hostname": "leaf-01"})` e leia seu campo `structured` ou `text`. Uma falha de ação segue a política de erro de fluxo de trabalho da etapa Python, não uma cláusula `except` do Python. Use um resultado normal, como uma decisão de aprovação, para ramos que você espera.

Chamadas executam em ordem, até 100 por script. O interpretador salva seu lugar antes de cada chamada. O interpretador comprime estados maiores que 512 KiB. Ele aceita até 4 MiB antes da compressão e armazena até 512 KiB. Em um loop de paginação, limpe a página anterior e as variáveis de loop antes de buscar a próxima página.

Uma aprovação pertence àquela chamada, não ao script inteiro. Uma escrita cujo resultado é desconhecido segue as próprias regras de recuperação da ação. Tentar novamente uma execução falhada reutiliza chamadas concluídas com argumentos correspondentes; ela não repete silenciosamente uma escrita não confirmada. Gatilhos, roteamento de grafo e ambas as etapas Finish (Terminar) permanecem no canvas.

Reproduzir um resultado armazenado não reserva orçamento. Se uma ação pura ou um HTTP GET receber argumentos diferentes na nova tentativa, a mesma ação vinculada executa novamente com os novos valores. Uma escrita falhada pode executar em uma nova tentativa se cada tentativa anterior registrou que ela parou antes de enviar. Um timeout após enviar, ou uma tentativa mais antiga sem aquela evidência, não é seguro para repetir automaticamente.

O timeout limita o tempo total de execução Python entre todos os segmentos de um script. Tempo gasto esperando por uma ação, aprovação ou resposta não conta. O limite de memória limita o heap do interpretador enquanto ele executa.

Uma etapa **Python with actions** pausada só pode retomar com a versão do Monty que a salvou. Antes de implantar uma versão que muda a versão fixada do `pydantic-monty`, deixe scripts pausados terminarem na versão antiga. Se um script ainda estava pausado na mudança, ele falha com `PYTHON_CHECKPOINT_INVALID`. Use **Retry from failed step** (Tentar novamente a partir da etapa falhada) na execução.

| O que aconteceu | Resultado |
|---|---|
| Uma chamada informa uma função não vinculada ou um método de objeto | `PYTHON_ACTION_UNKNOWN` |
| Uma chamada usa argumentos posicionais ou valores que não são JSON | `PYTHON_ACTION_ARGUMENTS` |
| Argumentos de palavra-chave não correspondem à ação vinculada | `INVALID_BINDING` |
| Várias chamadas são aguardadas de uma vez | `PYTHON_ACTION_ASYNC` |
| O script faz uma 101ª chamada | `PYTHON_ACTION_LIMIT` |
| Os argumentos da chamada excedem o limite inline de bytes | `PYTHON_ACTION_INPUT_TOO_LARGE` |
| O estado excede 4 MiB ou ainda excede 512 KiB após compressão | `PYTHON_CHECKPOINT_TOO_LARGE` |
| O interpretador não pode restaurar um checkpoint salvo | `PYTHON_CHECKPOINT_INVALID`, nunca contornado |
| Uma ação vinculada ou seus recursos não estão mais disponíveis para a execução | `SCRIPT_ACTION_UNAVAILABLE`, a execução termina |
| Uma nova tentativa não pode provar que uma escrita anterior não foi enviada | `SCRIPT_ACTION_RETRY_UNSAFE`, a execução termina |
| O script esgota seu limite de tempo ou memória Python | `PYTHON_ERROR` |

::: app.workflows.python_actions.PythonActionsConfig
    options:
      show_bases: false

`code.python.simple` executa um script curto na sandbox Monty, que não tem
sistema de arquivos, nenhuma rede e uma pequena biblioteca padrão. O script lê os valores vinculados
como `args`, e sua última expressão é o `result` da etapa, que precisa ser um
valor JSON. Ele computa e nada mais, então ele é `pure` e precisa de `code:execute`.

No editor, o script de uma etapa de código é escrito em um editor de código: Python ou
JavaScript destacado em ambos os temas, Tab e Shift+Tab para indentar, Enter mantendo
a indentação, colchetes e aspas fechados conforme são digitados, o colchete ao lado do
cursor destacado junto com seu par correspondente, e as chaves dos
`args` vinculados oferecidas conforme `args["` ou, em JavaScript, `args.` é digitado. Esc, depois
Tab, sai do editor. **Test step** (Testar etapa) executa o script sozinho no que as etapas
antes dele entregaram.

`code.python.sandbox` executa Python completo com pacotes e os arquivos da execução na
conexão Docker (`sandboxd`) ou OpenSandbox da organização. Ele precisa de
`sandbox:execute`. O script encontra seus arquivos de entrada em `inputs`, escreve arquivos
em `outputs` e define `result`. Ele é um
trabalho durável: o primeiro despacho o inicia em segundo plano, e cada um posterior
o verifica na mesma sessão, para que um worker reiniciado se reconecte em vez de
iniciá-lo novamente. Nenhuma credencial da plataforma é algum dia preparada na sandbox, e
aquilo a que o script pode ter acesso, além de seus arquivos, é a própria configuração do runtime do host
- escolha um runtime sem rede para trabalho não confiável.

Para OpenSandbox, deixe **Runtime** vazio para usar a imagem padrão da conexão,
ou defina-o como um nome de imagem. A imagem precisa de `python3`, um shell POSIX e
ferramentas padrão como `tail`, `nohup`, `find`, `wc`, `awk` e `stat`. O usuário da sandbox
precisa de acesso de escrita a `/workspace`. O OpenSandbox recebe até 120 segundos
para ficar pronto. Uma nova tentativa pode criar uma sessão apenas se a tentativa anterior
registrou que ela nunca enviou uma requisição de criação. Se a criação pode ter sido
enviada, novas tentativas apenas procuram a sessão original.

| O que aconteceu | Resultado |
|---|---|
| O resultado não é JSON | `PYTHON_OUTPUT_NOT_JSON` |
| O script levantou ou executou além de um limite | `PYTHON_ERROR` |
| O trabalho executou além de `timeout_seconds` | `PYTHON_SANDBOX_TIMEOUT`, a sessão expurgada |
| Não há conexão Docker ou OpenSandbox utilizável | `SANDBOX_UNAVAILABLE` |
| Ele escreveu mais de 20 arquivos ou 100 MB, ou imprimiu mais de 10 MB | `PYTHON_OUTPUT_TOO_LARGE`, medido na sandbox antes de qualquer coisa ser buscada, e a sessão expurgada |
| O host Docker respondeu, mas não pôde iniciar a sandbox — um diretório de workspace que ele não pode escrever, uma imagem que não construiria | `SANDBOX_START_FAILED` com um diagnóstico seguro; saída bruta do host permanece nos logs do host, repetido |
| O host não pôde ser acessado ou a sessão OpenSandbox não pôde ser recuperada | `SANDBOX_UNREACHABLE`, repetido |

::: app.workflows.nodes.code_python_simple._handler.PythonSimpleConfig

::: app.workflows.nodes.code_python_sandbox._handler.PythonSandboxConfig

::: app.workflows.nodes.code_python_sandbox._handler.PythonSandboxOutput

## JavaScript { #javascript }

`code.javascript.sandbox` executa JavaScript no Node como o mesmo trabalho durável, na
conexão Docker ou OpenSandbox da organização. Ele precisa de `sandbox:execute`.
O script é o corpo de uma função async. Ele lê os valores vinculados como
`args`, seus arquivos de entrada em
`inputs`, escreve arquivos em `outputs`, pode `await`, e o valor que ele retorna com `return` é o
`result` da etapa — `null` quando ele não retorna nada. `require` carrega os próprios
módulos do Node e o que quer que o runtime tenha instalado. Para OpenSandbox, use a
imagem padrão da conexão ou selecione uma imagem com Node.js (`node`). As
mesmas ferramentas POSIX e `/workspace` gravável são necessários.

Suas falhas são as da sandbox Python, nomeadas para JavaScript: um erro lançado é
`JAVASCRIPT_ERROR`, um resultado que não é nenhum valor JSON — uma função, um `BigInt` -
é `JAVASCRIPT_OUTPUT_NOT_JSON`, e o timeout e os limites de saída são
`JAVASCRIPT_SANDBOX_TIMEOUT` e `JAVASCRIPT_OUTPUT_TOO_LARGE`.

::: app.workflows.nodes.code_javascript_sandbox._handler.JavaScriptSandboxConfig

::: app.workflows.nodes.code_javascript_sandbox._handler.JavaScriptSandboxOutput

## workflow.run { #workflow-run }

**Run a workflow** (Executar um fluxo de trabalho). Executa a versão publicada de outro fluxo de trabalho, uma que começa
a partir de **Called by a workflow**, com a `input` vinculada, como esta execução age. A etapa
espera a execução chamada terminar e entrega sua `output`, ou falha com
`CALLED_WORKFLOW_FAILED` e o erro da execução chamada; com **Wait for it to finish** (Esperar ele terminar)
desativado, ela entrega a execução iniciada de uma vez. A execução chamada é vinculada à etapa e
à cadeia desta execução. Uma chamada para um fluxo de trabalho já executando mais acima na cadeia
falha com `WORKFLOW_CALL_LOOP`, e uma mais profunda que cinco chamadas com
`WORKFLOW_CALL_TOO_DEEP`. Uma execução de teste do rascunho chama o fluxo de trabalho publicado de
verdade.

::: app.workflows.nodes.workflow_run._handler.WorkflowRunConfig

::: app.workflows.nodes.workflow_run._handler.WorkflowRunOutput

## Adicionando um nó { #adding-a-node }

Um nó é um pacote sob `backend/app/workflows/nodes/`: `__init__.py`
registra um `NodeDefinition`, `_handler.py` o implementa, e `README.md`
explica por que ele existe. `load_builtins` importa o pacote.
`tests/test_workflow_node_layout.py` impõe o layout. Um manipulador retorna
`Completed`, `Waiting`, `Failed` ou `Uncertain` e nunca levanta. Ele lê a
execução para a qual executa a partir de `app.services.workflow_execution.context.current()`.

Um nó tipado declara três modelos Pydantic: sua configuração, definida no editor e
congelada na publicação; sua entrada, cujos campos são o que vínculos preenchem; e sua
saída, à qual etapas posteriores se vinculam. `extra="forbid"` em cada um mantém um erro de digitação fora de um
grafo publicado. Escolha `retry_guarantee` para o que uma repetição da chamada faria:
`idempotent` quando o manipulador torna uma repetição inofensiva ele mesmo — uma escrita de tabela passa
`operation_key()` — `at_least_once` quando uma repetição é aceitável, e `none` quando não
é. Um nó que lê ou escreve um recurso declara `check_resources`, que a
publicação executa contra o autor e cada execução contra seu principal.

O console desenha um nó a partir de sua definição, com seu ícone e tonalidade em
`frontend/src/components/workflows/node-visuals.ts`. Teste o manipulador diretamente para
suas recusas, e conduza-o uma vez por `tests/integration/workflow_run_support.py`
para que sua configuração, vínculos e saída sejam provados em uma execução real.

::: app.workflows.contracts.definition.NodeDefinition
