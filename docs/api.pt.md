---
source_sha: "3ff259f55dd7"
---

# A API HTTP { #the-http-api }

Tudo o que o console faz, ele faz por meio desta API. Não há superfície privada:
os mesmos endpoints estão disponíveis para você.

A referência interativa é gerada a partir do código e servida pela própria
implantação em **`/docs`**, com o esquema em
`/api/v1/openapi.json`. Ambos ficam ligados em desenvolvimento e desligados em produção —
`ENVIRONMENT` decide, de modo que uma implantação em produção não publica sua própria
lista de rotas.

## Autenticação { #authenticating }

Três formas de entrar, para três chamadores diferentes.

| | Cabeçalho | Para |
|---|---|---|
| **Chave de API da organização** | `Authorization: Bearer aos_…` | Um script, um cliente HTTP como o Postman, ou um cliente MCP. Age como o membro que a emitiu, restringida às permissões com que foi emitida |
| **JWT** | `Authorization: Bearer <access token>` | Uma pessoa, ou algo agindo como uma. De curta duração, renovado com um token de atualização |
| **Cookie de sessão** | definido pelo console | Somente o navegador — o token é HttpOnly e nunca chega ao JavaScript |

Use `Authorization: Bearer aos_…` para chaves da organização. `X-API-Key` é uma credencial
separada de serviço da implantação; enviar uma chave `aos_…` ali não autentica uma requisição da organização.
Rotas do cofre (vault), como `GET /api/v1/secrets`, e a rota de mensagens do console exigem uma sessão
autenticada. Clientes de API leem mensagens de conversas por meio de `GET /api/v1/conversations/{id}/transcript`.

### Chaves de API da organização { #organization-api-keys }

Uma chave é emitida por um membro, em uma organização, a partir de **Configurações → API**
(ou `POST /api/v1/api-keys` a partir de uma sessão autenticada, que
[confirma que é ele](#confirming-its-you) primeiro). Ela carrega a autoridade desse membro,
restringida duas vezes:

- **Às permissões com que foi emitida.** Escolha uma predefinição — *Somente leitura*,
  *Ingestão de conhecimento*, *Acesso total* — ou marque permissões do
  [catálogo](permissions.md). Você só pode conceder o que detém.
- **Ao que o emissor pode fazer agora.** Cada requisição relê o vínculo do emissor,
  de modo que rebaixá-lo restringe cada uma de suas chaves de uma vez. Removê-lo
  da organização, ou sua saída dela, revoga cada chave que ele emitiu e
  cada app que ele conectou — definitivamente: convidá-lo de volta não reativa nada disso. Uma concessão (grant)
  sobre um recurso amplia o que uma *pessoa* pode fazer a uma linha; ela nunca amplia uma chave além de suas
  permissões.

A chave é mostrada **uma vez**, na resposta que a cria. Somente um SHA-256 dela
é armazenado, e ela nunca aparece em uma linha de log, em um registro de auditoria ou em um corpo de erro.
Listas mostram seu prefixo (`aos_1a2b3c4d`), que também é como um registro de auditoria registra
a chave que agiu — cada registro gravado durante uma requisição autenticada por chave
carrega `via_api_key` em seus detalhes. Uma chave pode ter uma validade, e revogá-la
(`DELETE /api/v1/api-keys/{id}`) tem efeito em sua próxima requisição.

O console coloca suas chaves antes do guia de conexão, com as chaves ativas primeiro.
Busque por nome, prefixo ou emissor; cartões no celular mantêm validade e último uso visíveis.
Em **Criar chave**, expanda os detalhes de permissão de uma predefinição, ou escolha
**Personalizado** para buscar permissões individuais. Buscar não limpa as seleções.
Enter no campo de nome cria a chave; Enter na busca de permissões não envia.

Campos e fechamento ficam bloqueados enquanto uma chave está sendo criada. Uma recusa mantém
seu rascunho para nova tentativa. Após a criação, copie a chave antes de fechar; uma recusa da área de transferência
deixa o valor disponível para outra tentativa. Fechar limpa o
estado de criação. Uma revogação recusada mantém sua confirmação aberta para nova tentativa.

**Uma chave não é a pessoa de seu emissor.** Uma execução (run) que ela inicia pertence ao emissor, entra no orçamento dele e
é auditada em nome dele, mas não tem acesso a nada de seu estado pessoal: sem
[memória](reference/capabilities.md#whose-notes-and-who-may-hear-them), sem busca
de suas conversas passadas, sem sites em que ele permaneceu autenticado para o navegador, e
sem workspace de sandbox com escopo de usuário. Quem detém a chave é um script, não a
pessoa, de modo que a execução responde como responderia em um widget público.

Aprovar rotinas e vigias pessoais exige o escopo explícito `personal:consent`, selecionado em **Personalizado** ao emitir uma chave ou autorizar um cliente MCP. Ele é excluído de cada predefinição, inclusive **Acesso total**. A confirmação permite à credencial aprovar rotinas e vigias persistentes usando suas conexões e dados pessoais; escopos comuns `agents:run` e `runs:view` não permitem. Chaves e autorizações MCP existentes não ganham consentimento pessoal automaticamente.

**Configurar trabalho que age como você é tarefa sua, com uma chave que você emitiu.** Uma
chave que você criou, ou o token de um cliente MCP que você autorizou, pode criar e alterar
suas próprias [rotinas](triggers.md) que agem como você (`runs_as_creator`) e suas
[vigias](console.md), revisar o acesso de uma rotina, e publicar um agente sem
retirar o consentimento de rotinas que você fez para agir como você. A execução que essas
rotinas iniciam continua sendo da rotina, sob sua revisão de acesso, permissões atuais e orçamento.
A credencial de execução do próprio agente não pode fazer isso fora do seu chat privado, e
nem pode um administrador se passando por você.

Criar uma rotina revisa seu acesso dentro da autoridade do criador; isso não aprova crescimento posterior de fontes. `GET /agents/{agent_id}/triggers/{trigger_id}/access` retorna a [revisão de acesso](governance.md#routine-access) da rotina: suas fontes, a configuração de cada ferramenta e um `review_token`. Fazer `PUT` no mesmo caminho com esse token salva uma nova, e é recusado com 409 se as fontes, ferramentas ou rotina mudaram desde então. Uma chave que você emitiu com `personal:consent` pode definir `ask`, `off` e `allow` em leituras. `allow` em uma ferramenta que altera algo, `delegates: allow` e `mode: trust_agent` precisam de uma sessão do console, de modo que uma rotina criada por meio de uma chave começa com essas ferramentas definidas para perguntar. A revisão separa `required_unavailable_sources` de lacunas opcionais de MCP em `unavailable_sources`.

Conversas também são públicas: `GET /api/v1/conversations` lista os
chats do emissor (`runs:view`), e `POST /api/v1/conversations` com um `title` e
`PATCH /api/v1/conversations/{id}` abrem e renomeiam um (`agents:run`) — por
exemplo um chat de tópico em que uma rotina responde. `POST /api/v1/me/mcp-connections/{id}/test`
verifica uma de suas próprias conexões e atualiza suas ferramentas (`agents:run`).

A descoberta de conexões somente leitura também é pública: `GET /sandbox-connections`,
`GET /sandbox-connections/runtimes` e `GET /sandbox-connections/{id}/policy`
exigem `connections:view`; `GET /mcp-connections` exige `mcp:manage`.
Escopos de organização e de chave continuam se aplicando. Escritas de conexão e operações de credencial
permanecem somente via sessão.

```bash
curl "$BASE/api/v1/me/permissions" \
  -H "Authorization: Bearer $AGENTICOS_KEY"
```

Duas recusas valem conhecer:

- **`403` "API keys are not accepted on this endpoint"** — chaves são aceitas somente
  na API pública: agentes, execuções e aprovações, bases de conhecimento e RAG, skills,
  arquivos de contexto, projetos, apps, os serviços de ML, `/me/permissions`, e os
  membros, convites, grupos e configurações de uma organização. As próprias rotas do console,
  sua conta, sair ou entregar uma organização, e o próprio gerenciamento de chaves
  permanecem somente via sessão, de modo que uma chave vazada não pode gerar sua sucessora.
- **`401` "Invalid, expired or revoked API key"** — a mesma frase para cada
  caso, de modo que uma chave errada não descobre nada sobre quais chaves existem.

Cada chave também tem limitação de taxa própria, `RATE_LIMIT_API_KEY_PER_MINUTE`
requisições por minuto (600 por padrão), e uma execução ou uma chamada de ML que ela faz conta
contra esses limites para a chave, e não para seu emissor. Ambas as verificações executam
antes de a chave ser consultada, em uma requisição e em um handshake de socket: uma chave é
contada por um resumo do token inteiro — nunca por seu prefixo, que as listagens mostram -
e um endereço que enviou `RATE_LIMIT_AUTH_PER_MINUTE` chaves que não existem é
respondido com `429` sem consulta até seu minuto terminar.

### Sem um navegador { #without-a-browser }

Um script pode obter sua própria chave sem nenhum console aberto. Entre com um corpo de formulário (a
concessão de senha OAuth2, de modo que JSON responde `422`), escolha a organização, emita a
chave com o token de sessão, e revogue-a da mesma forma quando terminar:

```bash
SESSION=$(curl -s -X POST "$BASE/api/v1/auth/login" \
  -d "username=$EMAIL" --data-urlencode "password=$PASSWORD" | jq -r .access_token)

ORG_ID=$(curl -s "$BASE/api/v1/orgs" -H "Authorization: Bearer $SESSION" \
  | jq -r '[.items[] | select(.is_personal)][0].id')

curl -s -X POST "$BASE/api/v1/api-keys" \
  -H "Authorization: Bearer $SESSION" -H "X-Organization-Id: $ORG_ID" \
  -H "Content-Type: application/json" \
  -d '{"name": "nightly import", "scopes": ["collections:view", "collections:edit"]}'
# -> {"id": "...", "key": "aos_...", "prefix": "aos_1a2b3c4d", ...}

curl -s -X DELETE "$BASE/api/v1/api-keys/$KEY_ID" \
  -H "Authorization: Bearer $SESSION" -H "X-Organization-Id: $ORG_ID"
```

`GET /api/v1/api-keys/scopes` lista o que o membro autenticado pode colocar em uma chave,
e as predefinições sobre isso. Uma implantação que autentica pessoas somente por SSO não tem
senha para enviar; ali um membro emite a chave no console.

[`examples/public-api.sh`](examples/public-api.sh) é a ida e volta inteira como
um script: ele emite uma chave somente leitura, lista agentes e execuções com ela, mostra o
`403` para uma rota fora das permissões da chave, executa um agente e lê a execução
de volta quando `AGENT_ID` está definido, e revoga a chave ao sair.

```bash
BASE=http://localhost:8000 EMAIL=you@example.com PASSWORD=... bash docs/examples/public-api.sh
```

### Sessões e revogação { #sessions-and-revocation }

Um token de acesso JWT é vinculado à sessão que sua entrada abriu — o id da sessão
vai dentro do token. Sair de todos os lugares (`DELETE /sessions`) desativa
essas sessões, e um token vinculado é então recusado em seu próximo uso, em vez de
viver seus poucos minutos restantes. Isso também chega a um WebSocket de chat aberto: o
próximo quadro em uma sessão revogada fecha o socket, não somente a próxima requisição HTTP.

Renovar não inicia uma nova sessão — o token de atualização rotaciona no próprio registro da sessão e
o token de acesso continua referenciando a mesma — de modo que uma conexão de longa duração não é cortada
por uma renovação rotineira.

Um token de atualização que a sessão já rotacionou para fora encerra a sessão quando é
apresentado novamente, qualquer que seja a rotação que o gastou, a menos que tenha sido gasto dentro dos últimos
`REFRESH_REUSE_GRACE_SECONDS`. Sair com qualquer token da cadeia da sessão
a encerra. Uma sessão dura `SESSION_MAX_LIFETIME_DAYS` desde sua entrada, por mais que
renove, e o dispositivo então entra novamente. Um link de entrada funciona uma vez, o
mais novo substitui qualquer anterior, e uma troca de senha revoga um já enviado.

Sair de todos os lugares encerra sessões e nada mais. Chaves de API que uma pessoa emitiu,
aplicativos que ela conectou, contas de chat vinculadas a ela e os segredos de assinatura
de rotinas de evento que executam como ela continuam funcionando. `GET /api/v1/users/me/credentials`
os lista em cada organização, e `POST /api/v1/users/me/credentials/revoke`
os encerra juntos somente quando você solicita explicitamente. Trocar a senha
(`POST /auth/password/change`) ou redefini-la (`POST /auth/password-reset/confirm`)
encerra sessões existentes, preservando essas integrações.

O segredo substituído de uma rotina é mostrado a
ninguém: rotacione-o novamente para ler um para colar no remetente. Webhooks de fluxo de trabalho
que executam como a pessoa recebem um novo segredo da mesma forma, fontes de evento de que ela é proprietária param de
admitir entregas, e suas rotinas e fluxos de trabalho alimentados por uma fonte de que outra
pessoa é proprietária são pausados.

O lote de revogação explícita registra resumos `user.credentials_revoked` para credenciais de
organização alteradas e para a conta, depois que todas as alterações terminam. Ele
não emite registros separados de rotação, desvinculação ou sincronização do Discord a partir desse lote.
Operações manuais mantêm seus registros de auditoria normais; resumos contêm contagens,
nunca valores de credencial.

### Confirmando que é você { #confirming-its-you }

Ações sensíveis da mesma conta esperam umas pelas outras até a requisição ser confirmada. Chat comum, execuções de agente e requisições com chave de API mantêm sua concorrência existente.

Trocar o e-mail da conta, transferir a propriedade de uma organização, excluir
uma organização, convidar pessoas, emitir uma chave de API e aprovar um aplicativo
precisam de uma sessão que entrou nos últimos dez minutos. Sessões mais antigas são
recusadas com `403` e `STEP_UP_REQUIRED`:

```json
{
  "error": {
    "code": "STEP_UP_REQUIRED",
    "message": "Confirm it's you to continue",
    "details": { "method": "password", "within_minutes": 10 }
  }
}
```

Com `method` `password`, envie a senha para `POST /api/v1/auth/step-up`
(`{"password": "..."}`) e repita a requisição. Com `sign_in`, a conta não tem
senha aqui, então entre novamente. Uma renovação não conta como entrada. Um dispositivo
pareado a partir de outra sessão e uma personificação são recusados até confirmarem.
Uma chave de API não pode confirmar, então também é recusada, exceto ao convidar pessoas.

### Um endereço não confirmado { #an-unconfirmed-address }

Se a implantação [exige endereços de e-mail
confirmados](deployment.md#confirmed-email-addresses), uma conta cujo endereço
não está confirmado é recusada com `403` e `EMAIL_CONFIRMATION_REQUIRED` — na entrada,
em uma renovação, com um token de acesso e com uma chave de API que ela emitiu. Abrir o
link de entrada enviado ao endereço o confirma; as mesmas requisições então têm sucesso.
Administradores de aplicativo nunca são recusados dessa forma.

### Trabalho que executa depois da requisição { #work-that-runs-after-the-request }

Uma chave de organização não pode iniciar uma [execução de avaliação](evals.md) ou uma requisição ao [assistente de
autoria](authoring.md): essas rotas são para pessoas autenticadas, e uma chave recebe
`403` nelas. Trabalho que executa depois, em segundo plano, é mantido na autoridade de quem o iniciou
tal como está quando o trabalho começa — um papel perdido desde então o para. Se uma chave
algum dia pudesse iniciar tal trabalho, o mesmo valeria para a chave: seus escopos tal como estão
então, e uma chave revogada ou excluída desde então parando o trabalho, com um motivo na execução ou
na requisição.

A validade só limita o que uma chave pode iniciar: trabalho que ela iniciou enquanto válida continua depois que ela
expira.

### Delegação pessoal explícita de MCP { #explicit-personal-mcp-delegation }

Em **Configurações → API → Criar chave → Personalizado**, selecione `agents:run` e
`mcp:personal:use` para permitir que uma execução externa use as próprias contas MCP do emissor da chave.
Clientes OAuth usam a mesma escolha explícita de escopo. Nenhuma predefinição inclui esse escopo,
inclusive Acesso total, e credenciais existentes não ganham acesso automaticamente.

Isso afeta somente vínculos MCP publicados `account: personal`. Vínculos da
organização mantêm sua conta configurada; uma conexão pessoal ausente nunca recorre
a uma conta da organização ou do publicador. Conecte ou repare a conta pessoal
no console antes de tentar novamente uma requisição de API. Esse escopo não abre
memória pessoal, chats antigos, sessões de navegador autenticadas, terminais pessoais ou
workspaces com escopo de usuário. Credenciais internas de agente não podem delegá-lo adiante.

A credencial original, o emissor e o acesso do agente são verificados na admissão, na
retomada e antes de chamadas MCP, inclusive delegados. Expirar ou revogar essa
credencial impede chamadas subsequentes; uma requisição upstream já em andamento não é
cancelada. Desconectar, substituir ou restringir uma conta MCP vinculada também
bloqueia suas ferramentas em cache; reconecte-a e inicie uma nova execução.

Uma execução pausada permanece vinculada à credencial original, inclusive
a validade de um token de acesso OAuth, e não pode tomar emprestadas as contas de um aprovador.
Um cliente pode iniciar uma nova execução com uma credencial nova. Execuções pausadas antigas não ganham
delegação pessoal de MCP. Execuções e origens de ferramentas mantêm sua atribuição existente de usuário/chave
e identificadores de conexão; nenhuma credencial entra em prompts ou auditoria.


## O cabeçalho da organização { #the-organization-header }

**Uma chave de API age em sua própria organização**, e não precisa de cabeçalho. Enviar
`X-Organization-Id` com uma chave é permitido somente quando referencia essa mesma
organização; indicar outra responde `400` com
`details.header = "X-Organization-Id"`, em vez de trocar de tenant (organização).

**Um token de sessão obtém o tenant de `X-Organization-Id`.** Um chamador que
pertence a três organizações é um principal diferente em cada uma, com um
papel diferente e concessões diferentes, então envie o cabeçalho em cada requisição. Quando
está ausente, a requisição recorre à **organização padrão** da implantação
se o chamador pertencer a ela, depois à sua **organização pessoal**, depois à
sua única — um script que esquece o cabeçalho age ali, com quaisquer
agentes, concessões e orçamento que essa organização tenha, e não recebe erro. Um chamador que
pertence a várias e não tem nenhuma das duas recebe um `400` com
`details.header = "X-Organization-Id"`, em vez de um palpite
([onde uma nova conta começa](deployment.md#where-a-new-account-starts)). Envie
o errado e você recebe uma recusa que parece exatamente como se o recurso não
existisse — deliberadamente, para que os IDs não possam ser enumerados.

## Executando um agente { #running-an-agent }

```bash
curl -X POST "$BASE/api/v1/agents/$AGENT_ID/run" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How do I rotate a provider key?"}'
```

A resposta carrega o id da execução, a saída, o status, os tokens e o custo.
`environment_id` no corpo escolhe [qual ambiente](environments.md) responde.
Um agente com um [formato de resposta](concepts.md#spec) responde com um objeto: ele está em
`structured`, já validado contra o `output_schema` do agente, e `output`
mostra o mesmo objeto como um bloco JSON.
`"draft": true` executa o rascunho não publicado em vez disso, como o painel de teste do Builder (construtor)
faz: uma execução de teste, para uma chave cujo emissor pode editar o agente, recusada com o
motivo quando o rascunho não publicaria, e nunca com `Prefer: respond-async`.

Execuções síncronas, inclusive testes de rascunho, retornam `status: awaiting_answer` e `questions` quando o
agente pergunta à pessoa. Responda com `POST /api/v1/runs/{run_id}/answers`, usando
`{"responses":{"<tool_call_id>":[{"selected":["Choice"]}]}}`; use `answer` para texto personalizado ou
`skipped: true` para pular deliberadamente. Nenhuma resposta é tratada como recusa automaticamente. O MCP da plataforma
expõe o mesmo fluxo como `test_agent_draft` e `answer_agent_questions`.

O histórico da conversa mantém cartões de pergunta respondidos e carregamentos bem-sucedidos de capacidade (capability) adiados.
Skills registradas atuais resolvem suas instruções atuais no próximo turno; skills revogadas
não são reabilitadas. Resultados históricos de tabela não são armazenados em cache como dados atuais. `starters` de agente de nível superior
descreve a versão publicada; starters de rascunho vivem sob `draft_spec.starters`.

Uma chave também tem acesso às rotinas de um agente — `GET /api/v1/triggers` e
`GET`, `POST`, `PATCH` e `DELETE` sob `/api/v1/agents/{agent_id}/triggers`,
além de `POST .../{trigger_id}/run` para disparar uma agora — e os modelos da organização
em `GET /api/v1/providers/model-profiles`. Três rotas agem sobre o próprio emissor:
`GET /api/v1/me/mcp-connections` lista os serviços que ele conectou
com sua própria conta, `PUT /api/v1/users/me/locale` define o idioma do console
para ele em cada dispositivo, e `PATCH /api/v1/users/me/agent-context`
salva seu papel (`job_title`) e aquilo em que ele trabalha (`about`), o que é dito a cada
agente. Cada uma precisa de uma chave emitida para `agents:run`.

Uma chave também pode arquivar a resposta de um agente em um conjunto de dados (dataset):
`POST /api/v1/datasets/{dataset_id}/cases/from-message` com o
`message_id` da resposta, como **Adicionar ao conjunto de dados** faz em Atividade — por exemplo um fluxo de trabalho
agendado coletando as respostas que as pessoas avaliaram negativamente. Ela precisa de `datasets:edit` no
conjunto de dados e `runs:view`, ou acesso à conversa, para ler a resposta. A
mesma resposta duas vezes é recusada com `409`. O restante dos conjuntos de dados permanece somente via sessão.

`POST /api/v1/agents` cria um agente a partir da especificação (spec) em seu corpo, e mantém um
campo vazio vazio. Com `"from_starter": true`, ele preenche o que a spec deixa de fora -
as instruções, skills, as próprias ferramentas da plataforma e o orçamento — a partir do
agente inicial do AgenticOS, como **Novo agente** no console faz.

**Uma execução continua uma conversa.** Uma chamada sem `conversation_id` abre uma nova
conversa para o emissor da chave e retorna seu id como `conversation_id`; envie-o
com a próxima chamada e o agente lê o que foi dito antes — os turnos recentes,
ou o resumo dos mais antigos e o que veio depois. Um workspace compartilhado por
conversa, o padrão, é dessa conversa. Um id desconhecido, ou de outra
pessoa, responde `404`; uma das próprias conversas do emissor do console ou de um
canal responde `400` — uma chave que pode executar agentes não recebeu acesso aos chats da pessoa.
O mesmo acontece com uma execução em espera: uma chave retoma ou responde somente uma execução que uma chave iniciou, e
uma que a pessoa iniciou responde `403`, já que continuá-la age como ela.
A conversa é arquivada na lista de chats do emissor, rotulada **API** e oculta
até que ele ligue tais conversas ali.

Uma execução pedida em um chat é a exceção a retomá-la você mesmo. Quando uma pessoa
decide sua última aprovação pendente, ou responde suas perguntas, o servidor continua
a execução como ela e publica a resposta no chat. A decisão tomada via chave de API não retoma a execução: uma pessoa tem de retomar essa execução a partir do console dentro de cerca de uma hora da
última decisão, ou ela é encerrada.

Uma execução pedida no chat web do console também é continuada pelo servidor, quando uma
pessoa decide sua última aprovação pendente, e seu progresso chega ao chat como
um turno ao vivo. Um timeout de proxy na requisição de aprovação não interrompe o
worker uma vez que a decisão é confirmada. Quem iniciou o chat pode parar a execução continuada enquanto a acompanha. Outros leitores podem fechar sua visão ao vivo.
Uma chamada que um app MCP pediu ainda é deixada ao app. A decisão de uma chave sobre tal
execução também não a retoma; a menos que a pessoa a retome, a execução é encerrada 15
minutos após essa decisão.

`continues_in_chat` diz isso: ele está em `ApprovalRead`, em `AgentRunRead` (a leitura
única) e no resultado de uma retomada e de uma resposta. Ele é sempre falso em
`POST /agents/{id}/run`, e para uma chave de API. Na decisão de uma pessoa sobre uma execução de
chat web, ele é verdadeiro, enquanto o próprio `AgentRunRead` dessa execução o mantém falso: não há
outro chat para publicar. Quando ele é verdadeiro, não chame `/resume`. Um `/resume`
que chega em segundo recebe o `400` existente, com o `status` da execução. Veja [Decidido fora do chat](channels.md#decided-outside-the-chat).

`GET /api/v1/conversations/{id}/transcript` lê uma das conversas do emissor
turno a turno, com as ferramentas que cada turno chamou e o que custou,
para uma chave detentora de `runs:view`.

!!! info "Um chamador de API não pode contornar a governança"

    Este endpoint passa pelo mesmo executor que o console, Slack e o
    widget. A execução é registrada, o orçamento é verificado antes da requisição ao modelo,
    a trava de aprovação se aplica, e o custo cai no mesmo painel.

    Esse é o ponto de um executor único, e é por isso que não há "caminho rápido" que
    o pule.

### Sem segurar a conexão { #without-holding-the-connection }

Uma execução de minutos — uma navegação, uma longa cadeia de ferramentas — mantém a requisição aberta o
tempo inteiro, e o timeout de leitura de um proxy pode cortá-la enquanto a execução continua.
Envie `Prefer: respond-async` e a chamada responde `202` de uma vez, em vez disso, com uma
solicitação de execução para consultar:

```bash
curl -X POST "$BASE/api/v1/agents/$AGENT_ID/run" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -H "Prefer: respond-async" \
  -H "Idempotency-Key: ticket-4711" \
  -d '{"prompt": "Summarise this quarter for the board"}'
# 202, Location: /api/v1/run-requests/{id}, Preference-Applied: respond-async

curl "$BASE/api/v1/run-requests/$REQUEST_ID" -H "Authorization: Bearer $AGENTICOS_KEY"
```

A requisição lê `queued`, `running`, depois `completed` com `result` — o
mesmo corpo que a chamada síncrona responde — ou `failed` com `error`. Seu
`conversation_id` é conhecido desde a primeira resposta, de modo que um acompanhamento pode ser enviado
antes de a execução terminar. Um worker a executa por meio do mesmo executor, orçamento e
aprovações que cada outra superfície.

**Direcione um turno em execução.** Envie um acompanhamento somente texto ao mesmo endpoint com
`Prefer: respond-async`, o `conversation_id` da primeira resposta e
`"steer": true`. Dê a cada entrega de webhook sua própria `Idempotency-Key`
e reutilize-a ao tentar novamente essa entrega. Você não precisa verificar o status da execução primeiro.

```json
{
  "conversation_id": "c41652a2-3bb4-44c4-9e5c-82065e62b0d6",
  "prompt": "Use the revised forecast instead.",
  "steer": true
}
```

Antes de cada requisição ao modelo, o agente pode aceitar até oito correções, as mais antigas
primeiro. O restante permanece na fila. Uma chamada de ferramenta ou de modelo em andamento não é interrompida.

Somente uma requisição de API assíncrona em execução para a mesma conversa, agente e
ambiente pode aceitar uma correção. Ela deve usar a versão publicada atualmente selecionada
e a mesma chave de API (ou o mesmo usuário autenticado sem uma chave).
Se nenhuma execução assim aceitar a mensagem, o worker a processa como um turno separado.
Omita `steer` para sempre enfileirar um turno separado.

Consulte a própria requisição do acompanhamento. O status terminal `steered` significa que a
execução identificada por `steered_into_run_id` aceitou a correção para uma requisição ao
modelo, não que a execução foi concluída. Não há `result` separado, e uma
falha posterior dessa execução não reenfileira a correção. Um acompanhamento processado como seu próprio turno retorna o status e o resultado
usuais da execução. Use um turno comum para anexos ou uma requisição
síncrona.

O que pode ser verificado de uma vez é verificado de uma vez: uma conversa ou
anexo desconhecido é um `404` no `POST`, não uma falha para consultar. A
autoridade da chave é verificada novamente quando a execução começa, de modo que uma chave revogada enquanto sua execução
esperava não a executa; uma que apenas expirou nesse meio-tempo ainda executa. Somente a pessoa que pediu, ou uma chave dela, pode ler
uma solicitação de execução; a de qualquer outra pessoa responde `404`. Uma execução assíncrona recebe uma
tentativa — uma execução que falhou é registrada com o que gastou, e não é repetida
para gastá-lo duas vezes.

A rota carrega um **limite de taxa, em vez de uma trava de permissão**. A permissão é
decidida dentro do serviço, contra as concessões daquele agente específico — uma trava de papel
em uma rota por recurso [não pode vê-las](permissions.md).

`PATCH /api/v1/agents/{id}/metadata` define as **categorias** e **tags** de um agente
com um corpo como `{"categories": [...], "tags": [...]}`, onde uma lista vazia
limpa aquela faceta. Valores são normalizados — espaços das extremidades removidos, espaços em branco colapsados,
sem distinguir maiúsculas de minúsculas e deduplicados — e limitados: no máximo 10 categorias e 20 tags,
cada uma com no máximo 32 caracteres, um item mais longo respondendo `422`. Como a rota de execução, ela
não carrega trava de papel; a verificação `agents:edit` consciente de concessões dentro do serviço
decide, de modo que um leitor detentor de uma concessão de edição em um agente pode reetiquetá-lo.

`GET /api/v1/agents` filtra esse catálogo por meio de parâmetros de consulta repetíveis `category` e `tag`:
valores fazem **OR dentro de uma faceta** e **AND entre facetas**, correspondidos
sem distinção de caixa (um valor de consulta dobra da forma que um armazenado dobra, e um valor em branco
é ignorado). O filtro só restringe o que você já poderia ver — ele nunca
cruza um tenant ou uma fronteira de concessão.

A resposta também carrega `categories` e `tags`: cada rótulo distinto nos
agentes que você poderia listar, qualquer que seja o filtro e a página — as escolhas que um menu de filtro
oferece. Um agente privado que você não pode ver não adiciona nenhuma.

## Executando um fluxo de trabalho (workflow) { #running-a-workflow }

Chaves de API da organização podem iniciar execuções e ler seu status, grafo, etapas, arquivos e
eventos por meio de `/api/v1/workflow-runs`. Inicie com `workflows:run`; ler também precisa de
`workflows:view`, e testes de rascunho precisam de `workflows:edit`. O worker mantém o teto de escopo
admitido da chave e verifica novamente a chave e o emissor em cada etapa, inclusive
após uma aprovação ou espera. Revogação ou exclusão para novo trabalho com
`PRINCIPAL_REVOKED`; ela nunca promove uma continuação ao papel completo do emissor.

A validade não: uma chave expirada não inicia nada, mas uma execução que ela iniciou enquanto válida continua,
de modo que a hora de um token OAuth não corta uma longa espera. Execuções iniciadas por chave não têm
acesso ao estado pessoal do emissor. A autoria de fluxos de trabalho permanece somente via sessão.

Chaves de API podem listar e ler execuções de origem pública, inclusive execuções iniciadas por chaves;
execuções pessoais iniciadas por membro retornam `404`, inclusive seus endpoints de grafo, etapas, eventos,
arquivos, nova tentativa e cancelamento. Uma chave não pode importar arquivos dessas execuções.

```bash
curl -X POST "$BASE/api/v1/workflow-runs" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -H "Content-Type: application/json" \
  -d '{"workflow_id": "'"$WORKFLOW_ID"'", "input": {"question": "How long do refunds take?"}, "deadline_seconds": 3600}'
```

Isso inicia uma execução da versão publicada do fluxo de trabalho e responde `201` de uma
vez; os nós executam em segundo plano. `input` é o que o gatilho
[`core.input`](reference/workflow-nodes.md#core-input) do grafo entrega adiante, no máximo
`WORKFLOW_RUN_MAX_INPUT_BYTES` como JSON (`413` além disso). Somente uma versão que começa
daquele gatilho, ou de nenhum, é iniciada aqui: qualquer outra responde `409
WORKFLOW_TRIGGER_MISMATCH`, porque um webhook, um agendamento, uma mensagem de chat ou um
registro de tabela a inicia. `"mode": "test"` executa o rascunho atual em vez disso, a partir de qualquer
gatilho, e precisa de `workflows:edit`.

Antes de chamar, leia `GET /api/v1/workflows/{id}/input-schema` com
`workflows:view`. Ele retorna o `version_id` publicado e uma lista `entries` com
`entry_node_id`, `trigger` e `input_schema` efetivo para cada entrada Manual, API,
Chamado por um fluxo de trabalho ou Formulário. Passe `version_id` para inspecionar uma versão publicada
específica. Contratos JSON Schema são retornados inalterados; campos simples
são representados como JSON Schema, e entradas sem tipo retornam `{"type": "object"}`.
Use o contrato da entrada pretendida e passe seu `entry_node_id` ao iniciar.

Campos legados simples `integer` exigem adicionalmente tokens inteiros JSON: `1`
é aceito, enquanto `1.0` e `1e0` são recusados. A descoberta marca esses campos com
`x-agenticos-strict-integer: true`, inclusive dentro de campos anuláveis opcionais.
JSON Schema comum não pode afirmar essa distinção de token, de modo que a validação de esquema
sozinha é insuficiente para esses campos legados; a admissão do servidor permanece autoritativa.
Contratos JSON Schema brutos usam semântica inteira padrão em vez disso.

O [contrato de entrada JSON Schema](reference/workflow-nodes.md#json-schema-input-contracts) opcional
é verificado antes da admissão. Uma incompatibilidade responde `422 WORKFLOW_RUN_INPUT_INVALID`
com caminhos de campo e mensagens em `error.details.fields`; nenhuma execução é criada.
Cada entrada tem `field` e `message`; caminhos de requisição aninhados incluem índices de array,
por exemplo `input.items.0.sku`. Para chamadores existentes, `error.details.problems`
também mantém `field`, `message` e `type` com caminhos relativos ao objeto de entrada.
O contrato vem da versão publicada atual, ou do rascunho para
`"mode": "test"`. Ele se aplica igualmente por WebSocket e MCP e quando outro
fluxo de trabalho o chama.

Os campos **file** e **files** de um gatilho aceitam arquivos enviados com o início.
`POST /api/v1/workflow-runs/with-files` é multipart: `start` é o corpo JSON acima,
como uma string, e cada parte `files` tem uma parte `fields` referenciando seu campo, na mesma
ordem.

Um campo `file` aceita um, um campo `files` até 20. Cada arquivo é um documento,
planilha, texto ou imagem de até `MAX_UPLOAD_SIZE_MB`, juntos no máximo
`WORKFLOW_RUN_MAX_FILE_BYTES` (`413 FILE_QUOTA_EXCEEDED`), e se torna um dos
próprios arquivos da execução, removido com eles pela retenção de execução. Um arquivo para um campo que não aceita
nenhum, ou um a mais, responde `422 WORKFLOW_RUN_INPUT_INVALID`; uma referência escrita
em `input` para um campo de arquivo é recusada com `file_not_supplied`.

```bash
curl -X POST "$BASE/api/v1/workflow-runs/with-files" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -F "start={\"workflow_id\": \"$WORKFLOW_ID\", \"input\": {\"brief\": \"Quote it\"}}" \
  -F "fields=contract" -F "files=@contract.pdf"
```

`deadline_seconds` (até trinta dias) define
um prazo que é verificado cada vez que um nó está prestes a ser despachado: o
primeiro nó devido depois que ele passa falha a execução com `DEADLINE_EXCEEDED`, enquanto um
nó já em execução, ou uma execução aguardando uma aprovação, não é interrompido por ele. A rota tem limite de taxa por chamador como a rota de execução de agente,
respondendo `429` com `Retry-After` além da franquia.

`GET /api/v1/workflow-runs/{id}` retorna o status da execução, `spent_cost`,
`error` e, uma vez que seu nó [`core.output`](reference/workflow-nodes.md#core-output)
executou, sua `output`, e `POST /api/v1/workflow-runs/{id}/cancel` a para. `GET
/api/v1/workflow-runs/{id}/events?after=<cursor>` retorna o fluxo de eventos da execução
do mais antigo primeiro, com um `next_cursor` para devolver como `after`: ele permanece o mesmo
enquanto nada mais novo existe, de modo que consultar com ele acompanha uma execução ao vivo. Quem pode fazer cada
uma dessas coisas está em [Permissões](permissions.md#workflow-runs).

`GET /api/v1/workflow-runs/{id}/nodes` lista cada etapa que a execução deu, iterações de
loop incluídas, cada uma com seu `scope_path`, status, tentativas, custo e o erro tipado
com que ela falhou por último, e `GET /api/v1/workflow-runs/{id}/graph` retorna o
grafo que a execução executa: o de sua versão, ou o snapshot de rascunho de uma execução de teste.

### Lendo o log de um fluxo de trabalho { #reading-a-workflows-log }

As linhas que os [Quick Logs](workflows.md#the-logs-page) de um fluxo de trabalho escreveram podem ser lidas de
fora do console — por um script, uma planilha, ou uma ferramenta de painel como Grafana ou
Metabase — com uma chave de API da organização detentora de `workflows:view`.

Uma chave lê as linhas de execuções de origem pública, inclusive execuções iniciadas por chaves: aquelas
iniciadas por qualquer chave da organização, aquelas iniciadas de fora (um webhook, formulário, mensagem de
canal, evento do Gmail, Outlook ou GitHub) e qualquer execução em uma cadeia que uma dessas iniciou.
Linhas de execuções que um membro, um agendamento, um registro de tabela, um chat, um agente ou um app iniciou
não são incluídas, de modo que o log de um fluxo de trabalho agendado lê vazio por meio de uma chave e suas contagens
diferem das do console. Um fluxo de trabalho de outra organização, ou um que o membro da chave
não pode visualizar, responde `404`; uma chave sem `workflows:view` é recusada.

```bash
# The newest lines, 100 at a time (the most a page holds); test runs are left out
curl "$BASE/api/v1/workflows/$WORKFLOW_ID/logs?outcome=error&from=2026-10-01T00:00:00Z&limit=100" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID"

# How many lines each day left, by outcome, over the last 30 days in Warsaw's days
curl "$BASE/api/v1/workflows/$WORKFLOW_ID/logs/summary?days=30&tz=Europe/Warsaw" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID"
```

`GET /api/v1/workflows/{id}/logs` lista do mais novo primeiro — por `created_at`, depois por `seq`,
a posição que uma linha tomou no log conforme foi escrita. Restrinja-o com `node_instance_id`
(uma etapa), `outcome` (uma porta, ou `error`; repita-o para corresponder a qualquer uma de várias, e uma
linha que saiu por várias portas corresponde a cada uma delas), `run` (um id de execução, seus primeiros 4 ou mais
caracteres, ou `last` para a execução mais nova que escreveu uma linha), `q` (texto na mensagem) e a janela de tempo `from` (inclusiva) e `to`
(exclusiva); `include_test=true` adiciona as linhas que execuções de teste escreveram.

`skip` e `limit` paginam
por ele — `limit` é no máximo 100 — e `total` conta cada linha correspondente, de modo que um
cliente pagina até `skip` alcançá-lo.

`GET /api/v1/workflows/{id}/logs/summary` são os dados que um gráfico quer: para os últimos
`days` dias (7, 30 ou 90, hoje incluído), ele responde uma entrada por dia, do mais antigo primeiro,
com a contagem que cada resultado deixou, e um dia sem linhas ainda está presente. `tz`, um
nome IANA, define de quem são os dias contados e é UTC por padrão; os outros filtros são os
da lista. Para puxá-lo para uma ferramenta de painel, aponte uma fonte de dados JSON para a rota com a
chave como cabeçalho bearer e leia `by_day`.

```bash
# Errors and timeouts per day for a month: one JSON data source for a dashboard panel
curl "$BASE/api/v1/workflows/$WORKFLOW_ID/logs/summary?days=30&outcome=error&outcome=timeout" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID"
```

`GET /api/v1/workflow-runs/{id}/logs` lista as linhas de uma execução do mais antigo primeiro por `seq`
(`limit` até 500), e `GET /api/v1/workflow-logs` as linhas mais novas em cada
fluxo de trabalho que a chave pode visualizar, cada uma com o nome de seu fluxo de trabalho, além de quantas linhas cada
resultado deixou nas últimas 24 horas. As regras de alerta em um log não são parte da API
pública.

### Exportando e importando um fluxo de trabalho { #exporting-and-importing-a-workflow }

`GET /api/v1/workflows/{id}/export` (`workflows:view`) retorna o rascunho como um
arquivo portátil: `name`, `description`, `tags`, `settings`, `graph` e
`unresolved`, a etapa e o campo de cada pino de recurso que ele deixou de fora. Ele não carrega
id desta implantação e nenhum valor de segredo. `POST /api/v1/workflows/import`
(`workflows:create`) aceita esse arquivo e responde `201` com o novo rascunho
`workflow` e seus pinos `unresolved`; um grafo que não analisa, ou referencia uma etapa
que esta implantação não tem, é um `400` e não faz nada.

### Acompanhando uma execução por WebSocket { #following-a-run-over-a-websocket }

`/api/v1/ws/workflow-runs?organization_id=<org>` autentica como o socket do chat,
com o token de acesso como subprotocolo `access_token.<token>`. Envie
`{"type": "start", "workflow_id": ..., "input": {...}}` para iniciar uma execução, ou
`{"type": "attach", "run_id": ..., "after": <cursor>}` para acompanhar uma. O servidor
envia `{"type": "run", "run": {...}}` quando começa a acompanhar e novamente quando a
execução termina, e `{"type": "event", "event": {...}, "cursor": ...}` para cada evento
entre eles. Um quadro recusado recebe `{"type": "error", "code": ..., "message": ...}`,
e uma sessão revogada fecha o socket com `4001`. Um socket acompanha uma execução;
um novo quadro substitui a execução que ele estava acompanhando. Um quadro `start` gasta a franquia por minuto
que `POST /workflow-runs` gasta, e além dela recebe `RATE_LIMIT_EXCEEDED`.

### Webhooks e agendamentos { #workflow-webhooks-and-schedules }

IDs de entrega de webhook e GitHub sobrevivem à retenção de conteúdo de execução como registros mínimos de marcação (tombstones), pertencentes à exposição e à organização. Um duplicado ainda retorna o UUID original da execução depois que seu conteúdo é excluído; seu status e resposta anterior de webhook podem não estar mais disponíveis. Excluir a exposição ou a organização encerra essa vida útil de deduplicação. A migração `0230_webhook_delivery_tombstones.py` não pode restaurar reivindicações já excluídas por retenção mais antiga; fazer downgrade remove registros órfãos de marcação antes de restaurar a antiga chave estrangeira em cascata.

Publicação de gatilho sem supervisão e alterações de autoridade exigem uma sessão de membro (`403` para uma chave de API da organização). Chaves podem publicar fluxos de trabalho manuais, iniciar execuções dentro de seus escopos e pausar exposições, mas não podem habilitá-las, rotacionar segredos/links de formulário, reagendar agendamentos ou escolher uma nova identidade de fluxo de trabalho de erro. Essas operações mantêm a autoridade de um usuário para eventos futuros.

Envios de formulário público de fluxo de trabalho impõem o limite de bytes de entrada do fluxo de trabalho enquanto leem o fluxo da requisição, antes da análise JSON ou consulta de token. Corpos declarados ou em blocos superdimensionados retornam `413`; JSON malformado e campos de envio inválidos retornam `422`. Cada entrada de `details.problems` de um `422` é `{field, message, type}`, onde `type` é o próprio tipo de erro do validador (`missing`, `int_type`, `extra_forbidden`, ...), de modo que um formulário pode dizer por resposta o que precisava.


Um fluxo de trabalho cujo nó gatilho é um webhook ou um agendamento recebe sua exposição quando
essa versão é publicada, e a resposta de publicação a carrega como `exposure`. O
segredo de assinatura de um webhook está no `webhook_secret` da publicação na primeira vez que ele é
ligado, e em nenhum outro lugar. `GET /api/v1/workflows/{id}/exposure` o lê de volta,
ou `null` para um fluxo de trabalho que começa de outra forma. `PATCH
.../exposures/{exposure_id}` com `{"is_active": false}` o pausa, e `POST
.../exposures/{exposure_id}/rotate-secret` substitui o segredo de um webhook e retorna
o novo uma vez. Ambos precisam de `workflows:edit` e `workflows:run` no fluxo de trabalho. A
`webhook_url` de um webhook é onde o remetente entrega:

```bash
BODY='{"lead": 42}'
SIGNATURE="sha256=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | cut -d' ' -f2)"
curl -X POST "$WEBHOOK_URL" \
  -H "X-Signature-256: $SIGNATURE" \
  -H "X-Delivery-Id: lead-42" \
  -H "Content-Type: application/json" \
  -d "$BODY"
```

Ele responde `202` com `{"run_id": ..., "duplicate": false}` assim que a execução é
admitida, nunca esperando pela própria execução. Um id de entrega já admitido responde
`"duplicate": true` com o id da primeira execução, e o mesmo acontece com a mesma requisição assinada sob
outro id dentro de 24 horas. Uma assinatura que não verifica é um
`403`, uma entrega sem id ou com um corpo que não é um objeto JSON é um `400`, e
um webhook pausado ou desconhecido é um `404`.

Um grafo com uma etapa [Responder ao webhook](reference/workflow-nodes.md#webhook-respond)
responde com o status, cabeçalhos e corpo JSON dessa etapa em vez disso, e uma nova tentativa
da entrega recebe a mesma resposta. A requisição espera por ela por até
`WORKFLOW_WEBHOOK_RESPONSE_TIMEOUT_SECONDS`, depois responde `202` como acima; uma execução
que falha, é cancelada ou fica sem orçamento antes de responder é um `500`
`WORKFLOW_WEBHOOK_UNANSWERED` referenciando a execução.

Antes de publicar, `POST /api/v1/workflows/{id}/webhook-test` (`workflows:edit`)
abre uma URL de teste para o rascunho, retornada como `url` com o `test_token` nela e aberta
para uma chamada por dois minutos. A chamada não precisa de assinatura, é respondida
`{"captured": true}` e não inicia nenhuma execução. `GET .../webhook-test/{token}` lê de volta
`state` (`listening`, `caught` ou `expired`) e a `delivery` que ele capturou.

Linhas de chave interna e OAuth expiradas são retidas enquanto um fluxo de trabalho, avaliação, execução de melhoria, solicitação de autoria, verificação de skill, geração de caso ou job em segundo plano enfileirado/em execução ainda precisa delas. Uma vez que esse trabalho termina, a limpeza usual pode removê-las.

## Trabalhando com tabelas { #working-with-tables }

Os `values` de um registro são indexados por id de coluna; `GET /api/v1/tables/{id}` lista as
colunas. Cada escrita aceita uma `Idempotency-Key`: uma nova tentativa com a mesma chave e corpo
responde com o resultado da primeira escrita e `Idempotent-Replayed: true`, em vez de
escrever novamente, e a mesma chave com um corpo diferente é `422`.

```bash
curl -X POST "$BASE/api/v1/tables/$TABLE_ID/records" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -H "Idempotency-Key: lead-ada-2026-09-29" \
  -H "Content-Type: application/json" \
  -d '{"external_id": "ada@example.com", "values": {"'"$EMAIL_COLUMN"'": "ada@example.com"}}'
```

`PATCH .../records/{record_id}` altera algumas células e precisa da
`expected_revision` que você leu por último; uma obsoleta é `409 REVISION_CONFLICT`. `PUT
.../records/by-external-id/{external_id}` cria o registro ou o atualiza, com
`expected_revision` exigida uma vez que ele existe. `POST .../records/query` filtra,
busca e ordena uma página por vez, e `POST .../records/count` diz quantos
registros os mesmos filtros e busca correspondem, até 100.000.

Um fluxo de trabalho cujo nó gatilho é **Registro de tabela** executa, uma vez publicado, para
os registros de sua tabela adicionados, alterados ou excluídos — o que quer que seu gatilho indique. `GET .../triggers` lista os fluxos de trabalho que
começam de uma tabela, `PATCH .../triggers/{trigger_id}` com `{"is_active": false}`
pausa um, e `GET .../triggers/{trigger_id}/admissions` lista o que ele decidiu
sobre cada registro. Veja [Gatilhos](virtual-tables.md#triggers).
## Agentes por A2A { #agents-over-a2a }

Um agente que sua organização serve por A2A responde JSON-RPC em
`POST /api/v1/a2a/{agent_id}`, com as mesmas chaves que `/run`; seu cartão de agente está em
`GET /api/v1/a2a/{agent_id}/.well-known/agent-card.json` e não precisa de nenhuma.
`PUT /api/v1/agents/{id}/a2a` com `{"enabled": true}` o liga, para um chamador
detentor de `agents:publish` naquele agente.

```bash
curl -X POST "$BASE/api/v1/a2a/$AGENT_ID" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "message/send",
       "params": {"message": {"role": "user", "messageId": "m1",
                              "parts": [{"kind": "text", "text": "Review clause 7"}]}}}'
```

A resposta é uma `Task` cujo id é o da execução e cujo `contextId` continua a
conversa. `tasks/get` lê uma novamente. [Canais](channels.md#a2a) tem o
restante.

Agentes remotos aos quais esta organização delega são registrados em
`/api/v1/external-agents`: `GET` os lista (`agents:view`); `POST` com uma
`card_url`, um `slug` opcional e um `secret_id` de chave de API opcional lê o cartão
e o registra, e `POST /{id}/refresh` o lê novamente; `DELETE /{id}` remove
um (`agents:edit` para todos os três).

## Os serviços de ML { #the-ml-services }

Quatro dos serviços da plataforma respondem por conta própria, sem conversa e sem
agente atrás deles: análise de documentos, OCR, fala para texto e detecção de dados
pessoais. Eles são controlados por `ml:invoke`, em vez de `agents:run`, e
[Os serviços de ML](ml-services.md) é sua referência.

```bash
curl -X POST "$BASE/api/v1/ml/privacy/pii" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -d '{"text": "write to ada@example.com"}'
```

## Exemplos trabalhados { #worked-examples }

Cada um executa com uma chave de organização em `$AGENTICOS_KEY` e a origem da API
em `$BASE`. Crie a chave em **Configurações → API** com as permissões que o
exemplo referencia; o console mostra a chave uma vez.

**Coloque um documento em uma base de conhecimento e busque-o** — uma chave com
`collections:view`, `collections:edit` e `collections:create` (a predefinição *Ingestão de conhecimento*).
A ingestão executa em segundo plano, de modo que uma busca logo após o envio pode ainda não encontrar
o documento; `GET /api/v1/kb/$KB_ID/documents` mostra seu status, e
`GET /api/v1/kb/$KB_ID/ingestion` responde `complete` uma vez que nenhum ainda está processando.

```bash
# Find the knowledge base, upload a file into it, and search it.
curl "$BASE/api/v1/kb" -H "Authorization: Bearer $AGENTICOS_KEY"

curl -X POST "$BASE/api/v1/kb/$KB_ID/documents" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -F "file=@policy.pdf"

curl -X POST "$BASE/api/v1/rag/search" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"collection_name\": \"$COLLECTION_NAME\", \"query\": \"refund window\"}"
```

**Execute um agente e leia quanto custou** — `agents:run` e `runs:view`. A leitura da execução
carrega seu status, seus tokens e seu custo.

```bash
RUN_ID=$(curl -s -X POST "$BASE/api/v1/agents/$AGENT_ID/run" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Summarise this week'"'"'s tickets"}' | jq -r .run_id)

curl "$BASE/api/v1/runs/$RUN_ID" -H "Authorization: Bearer $AGENTICOS_KEY"
```

**Convide um membro** — `members:manage`. O convite é enviado por e-mail; a resposta
carrega seu token uma vez, para um convidante cujo e-mail pode não chegar.

```bash
curl -X POST "$BASE/api/v1/orgs/$ORG_ID/invitations" \
  -H "Authorization: Bearer $AGENTICOS_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "new.hire@example.com", "role": "member"}'
```

**Tente novamente o que foi limitado por taxa, e nada mais.** Um `429` carrega
`Retry-After`; cada outra recusa é final para aquela requisição, e um `401` significa que
a chave não existe mais — revogada, expirada, ou seu emissor removido — de modo que tentá-la novamente só
gasta o limite.

```python
import time

import httpx


def call(client: httpx.Client, method: str, path: str, **kwargs) -> httpx.Response:
    for _ in range(5):
        response = client.request(method, path, **kwargs)
        if response.status_code != 429:
            response.raise_for_status()
            return response
        time.sleep(int(response.headers.get("Retry-After", "60")))
    response.raise_for_status()
    return response


client = httpx.Client(
    base_url="https://agenticos.example.com/api/v1",
    headers={"Authorization": f"Bearer {KEY}"},
)
print(call(client, "GET", "/me/permissions").json())
```

## Transmissão { #streaming }

Dois endpoints WebSocket, para dois públicos.

- **`/api/v1/ws/agent`** — o autenticado que o console usa. Um quadro
  carregando `agent_id` executa aquele agente publicado; um quadro sem um recebe o
  assistente geral. O `conversation_id` de um quadro continua aquela conversa;
  `null` inicia uma nova, e deixar a chave de fora continua aquela para a qual este socket
  escreveu por último. Autentique com o subprotocolo `access_token.<token>`,
  onde o token é um JWT de sessão. Uma chave de API da organização é recusada aqui: um
  turno neste socket é uma pessoa no teclado, com suas conexões pessoais. Integrações executam agentes com `POST /api/v1/agents/{id}/run`.
- **`/api/v1/embed/{public_key}/ws`** — o público atrás de um
  [embed](channels.md), para um visitante que não tem conta.

Ambos transmitem tokens conforme chegam (um agente com uma barreira de proteção (guardrail) de saída transmite uma etapa
por vez, veja [Barreiras de proteção](reference/capabilities.md#guardrails)) e ambos produzem
uma execução comum, com os mesmos livros que tudo o mais.

Quando uma tentativa posterior substitui a resposta sendo transmitida, ambos enviam
`response_replaced`: descarte o que a requisição transmitiu desde
`model_request_start`. Os quadros estão listados sob
[os quadros do socket](channels.md#the-raw-websocket).

Um terceiro, **`/api/v1/ws/events`**, somente escuta. É como um console aberto
[acompanha alterações feitas em outro lugar](console.md#changes-made-elsewhere):
autenticado da mesma forma, com a organização em `?organization_id=`, ele
envia um quadro JSON por escrita pública bem-sucedida naquela organização —
`resource`, `id`, `action` (`created`, `updated` ou `deleted`), `surface`
(`console`, `api_key`, `mcp` ou `assistant`) e quem a fez — e somente para linhas
que o chamador pode ler. Alterações que ninguém escreveu chegam da mesma forma: `run` para uma execução
avançando por seus estados, e `system` para o próprio trabalho agendado da plataforma,
como uma passagem de agrupamento de lacunas de conhecimento.

## Chamadas de voz { #voice-calls }

Uma [chamada de voz](voice.md) tem um socket próprio, porque uma chamada não é um loop de turno:
**`/api/v1/ws/voice`** para um membro, e
**`/api/v1/embed/{public_key}/voice/ws`** para um visitante em um widget ou uma página
hospedada ([admissão](channels.md#the-call-socket)). Ambos falam os mesmos quadros,
definidos em `backend/app/schemas/voice.py`.

O socket do console autentica como `/ws/agent` faz: o token como uma
entrada `Sec-WebSocket-Protocol` `access_token.<JWT>` (ou o cookie de mesma origem),
nunca na string de consulta, e a organização como `?organization_id=`. Ele
fecha com `4001` sem uma sessão válida e `4003` quando o chamador não é um
membro ou autenticou com uma chave de API da organização: uma chamada é uma pessoa no
microfone, como um turno de chat é uma pessoa no teclado.

O socket de embed fecha com `4029` além de um limite de taxa e `4003` para qualquer
recusa sobre o embed. Cada heartbeat verifica novamente a sessão, de modo que uma chamada
não sobrevive a uma saída.

**O cliente envia** quadros JSON, e pelo relay áudio binário também:

| Quadro | Campos | Quando |
|---|---|---|
| `start` | `agent_id`, `conversation_id`, `sdp_offer` (WebRTC), `resume_of` e `resume_token` (uma reconexão), `context` (variáveis de um embed) | Primeiro, dentro de 10 segundos |
| `approval` | `id`, `decision` (`approve` ou `deny`) | Decidindo uma aprovação pela qual a chamada está esperando |
| `mute` | `muted` | O relay: o microfone silenciado |
| `played` | `bytes` | O relay: quanto do áudio do agente foi reproduzido |
| `end` | - | Desligando |
| *binary* | PCM de 16 bits na taxa de entrada do modelo | O relay: o áudio do chamador |

**O servidor envia:**

| Quadro | Campos | Significa |
|---|---|---|
| `answer` | `sdp` | WebRTC: a resposta do provedor para a conexão peer do navegador |
| `ready` | `call_id`, `run_id`, `conversation_id`, `transport`, `input_sample_rate`, `output_sample_rate`, `cap_seconds`, `resume_token` | A chamada está configurada. `resume_token` é enviado somente aqui, para este chamador; uma reconexão o envia de volta |
| `state` | `state`: `connecting`, `listening`, `user_speaking`, `thinking`, `agent_speaking`, `interrupted`, `tool_running`, `awaiting_approval` | Quem está falando, ou o que o agente está fazendo |
| `caption` | `role`, `turn_id`, `part`, e um de `delta` (anexar), `text` (substituir pelo texto triado até agora) ou `final` | Uma legenda ao vivo |
| `turn_saved` | `message` | Um turno terminado, como a mensagem como a qual foi salvo; ele substitui as legendas carregando seu `turn_id` |
| `tool` | `name`, `status` (`running` ou `done`) | Uma ferramenta que o agente está executando |
| `approval_required` | `id`, `tool`, `args`, `said`, `timeout_seconds` | Uma aprovação para a pessoa na chamada: os argumentos exatos, e o que foram ouvidos dizer |
| `approval_unavailable` | `tool`, `args` | Uma chamada de ferramenta que este chamador não pode aprovar por voz |
| `approval_settled` | `id`, `outcome` (`approved`, `denied` ou `expired`) | Como uma aprovação terminou |
| `notice` | `kind`, `message` (opcional) | Algo para dizer em palavras: uma barreira de proteção atingida, um limite sendo alcançado |
| `limit` | `seconds_left` | O tempo da chamada está quase acabando |
| `clear_playback` | - | O relay: descarte o áudio enfileirado do agente |
| `ended` | `reason`, `message` | A chamada acabou |
| *binary* | PCM de 16 bits na taxa de saída do modelo | O relay: o áudio do agente |

**Um visitante em um widget ou uma página hospedada recebe menos informações.** `ready` deixa de fora
`run_id`; seu `cap_seconds` é o limite da chamada — a chamada mais longa do agente, ou
o tempo restante de uma chamada retomada. Os quadros de ferramenta seguem os toggles `show_tool_steps` e `show_tool_results` do
embed, como os de uma resposta digitada
fazem. Sem etapas de ferramenta, nenhum quadro `tool` é enviado e `tool_running` é enviado como
`thinking`. Sem resultados de ferramenta, `approval_unavailable` é enviado com `args` vazios.
O `turn_saved` de um visitante carrega somente o `id`, `role`,
`content`, `interrupted` e `turn_id` da mensagem, quaisquer que sejam os toggles: nunca seus ids de execução,
agente ou versão, seu custo ou suas chamadas de ferramenta.

**Uma reconexão prova que é a titular da chamada.** Um `start` com `resume_of` também deve
carregar o `resume_token` do `ready` dessa conexão. Sem ele, ou com um
errado, a reconexão é recusada como `resume_refused` e a chamada que ela referencia
não é tocada. O servidor mantém somente um hash do token. Uma chamada já feita
de 20 conexões não é retomada novamente: sua próxima reconexão é recusada como
`resume_refused` também.

Um socket que não envia `start` dentro de 10 segundos recebe `ended` com `no_start`.
Uma chamada que não iniciará responde com `ended` e um `reason` estável:
`no_agent`, `forbidden`, `not_configured`, `bad_offer`, `data_channel`,
`resume_refused`, `call_limit`, `not_priced`, `budget`, `busy` ou `line_busy`,
com uma `message` segura para mostrar. `busy` só é respondido depois que uma chamada que a mesma pessoa
desligou há um momento teve até quatro segundos para concluir o encerramento. Um início que
falha por qualquer outro motivo responde `ended` com `error`.

Um visitante recusado como `not_configured`, `not_priced` ou `budget`, ou a
chamada de um visitante que termina como `budget`, recebe `unavailable` em vez disso,
com a mensagem "Calls are not available right now.": o código e a mensagem completa
são para o operador do agente saber. Uma chamada para uma conversa arquivada
é recusada como `forbidden`, como uma mensagem digitada para uma é recusada.

Uma chamada que executou termina com `user`, `time_limit`, `budget`, `disconnected`,
`revoked`, `guardrail`, `shutdown` ou `error`; `time_limit` quando a chamada mais longa do agente
foi alcançada. A chamada de um visitante termina como `revoked` quando seu embed é
pausado, tem suas chamadas
desligadas ou é apontado para outro agente. Nenhum quadro jamais carrega uma credencial de provedor.

Cinco rotas HTTP vão com ela:

| Rota | Trava | Responde |
|---|---|---|
| `GET /api/v1/agents/{agent_id}/voice` | `agents:run` naquele agente, uma concessão incluída; `404` caso contrário | Se uma chamada iniciaria, por que não (`no_voice`, `not_offered` ou `no_key`), o transporte e a chamada mais longa |
| `POST /api/v1/agents/{agent_id}/voice/preview` | `agents:edit` naquele agente, uma concessão incluída; `404` caso contrário | A voz de uma seção Voz de rascunho dizendo uma frase fixa, como `audio/wav`. Armazenado em cache por voz e idioma; `RATE_LIMIT_VOICE_PREVIEW_PER_MINUTE` por pessoa |
| `GET /api/v1/providers/realtime-models` | `agents:view` | O catálogo em tempo real do qual a seção Voz escolhe |
| `GET /api/v1/voice/usage?start=…&end=…` | `runs:view` | Segundos de chamada e chamadas para chamadas iniciadas em ou após `start` e antes de `end`, por agente (chamadas de um agente excluído como uma linha sem id ou nome). Um `end` não após `start` é recusado com `422` |
| `GET /api/v1/runs?modality=voice` | `runs:view` | Somente chamadas (`text` para somente execuções digitadas); uma chamada que reconectou é uma linha carregando `voice_chain`, cada conexão somada |

Uma aprovação que pertence a uma chamada ao vivo é decidida na chamada:
`POST /api/v1/approvals/{id}` a recusa com `400`.

## Erros { #errors }

Um envelope, em todo lugar:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Agent not found",
    "details": { "agent_id": "..." }
  }
}
```

`details` carrega valores, em vez de linhas, de modo que referencia o campo que explica uma
recusa e nunca um registro de banco de dados. Quando uma recusa é sobre algo que o
chamador enviou, `details.fields` é uma lista de `{field, message}` — o que
permite a um formulário marcar a entrada, em vez de mostrar uma frase para a qual alguém tem de
revarrer a página.

Um `401` carrega `WWW-Authenticate: Bearer`. Uma leitura entre tenants responde `404`,
não `403`, pelo motivo acima. Um `403` com `STEP_UP_REQUIRED` pede à pessoa para
[confirmar que é ela](#confirming-its-you) e tentar novamente.

**Uma execução que começou e depois falhou referencia a si mesma.** `POST /agents/{id}/run`
responde `502` com `MODEL_CALL_FAILED` quando o provedor do modelo recusou ou falhou
a requisição — cada modelo de uma cadeia de fallback incluído — e `500` com
`RUN_FAILED` para qualquer outra falha uma vez que a execução começou. Ambos carregam
`details.run_id` e `details.status`, e `details.conversation_id` quando a execução
escreveu para uma, de modo que uma nova tentativa continua aquele tópico em vez de abrir outro; e `message` diz por quê
nas palavras da plataforma, em vez de na resposta bruta do provedor. A execução é
registrada como falhada com o que gastou, de modo que `GET /api/v1/runs/{run_id}` a lê;
enviar a requisição novamente inicia uma nova execução.

## Novas tentativas, idempotência e revisões { #retries-idempotency-and-revisions }

v1 não tem pré-condições de revisão: sem `ETag`, sem `If-Match`. Uma escrita é aplicada
quando chega, e a última vence. `Idempotency-Key` é honrada em uma
rota, a execução assíncrona.

- **`GET`, `PUT` e `DELETE` são seguros para repetir.** Ler duas vezes lê duas vezes;
  excluir o que já foi excluído responde `404`, que uma nova tentativa pode tratar como feito.
- **`PATCH` é seguro para repetir com o mesmo corpo**, e somente então: dois clientes
  aplicando patch em um campo sobrescrevem um ao outro, em vez de conflitarem.
- **`POST` não é.** Um `POST /agents/{id}/run` repetido inicia uma segunda execução e
  é cobrado como uma; uma criação repetida faz uma segunda linha. Após um timeout ou uma
  conexão caída, olhe antes de tentar novamente: `GET /api/v1/runs?agent_id=…&surface=api`
  lista as execuções do mais novo primeiro, e uma leitura de lista encontra uma linha que a primeira tentativa
  criou.
- **Uma execução assíncrona é, com uma `Idempotency-Key`.** Envie
  `Prefer: respond-async` e uma chave de sua escolha, no máximo 255 caracteres,
  e uma nova tentativa com a mesma chave e o mesmo corpo responde a mesma solicitação de execução,
  em qualquer estado em que esteja. A mesma chave com um corpo diferente é um `409`,
  nunca uma segunda execução. Chaves são por organização. Uma chamada síncrona carregando
  o cabeçalho é recusada com um `400`, em vez de deixar um chamador acreditar que uma
  nova tentativa é segura.
- **`429` é a única recusa para tentar novamente**, após o `Retry-After` que ele carrega. Cada
  outro `4xx` é final para aquela requisição.

## Convenções { #conventions }

| | |
|---|---|
| Prefixo | `/api/v1` |
| Criar | `POST`, `201` |
| Atualização parcial | `PATCH` |
| Excluir | `DELETE`, `204`, sem corpo |
| Paginação | parâmetros de consulta `skip` (≥ 0) e `limit` (1–100); respostas de lista carregam `items` e `total` |
| Caminhos | kebab-case |

## Estabilidade, honestamente { #stability-honestly }

**A API pública tem uma promessa escrita de compatibilidade; o restante de `/api/v1` não
tem.** As rotas que uma chave de API pode chamar estão listadas em seu próprio documento OpenAPI em
**`/api/v1/public/openapi.json`**, servido em cada ambiente. Dentro de v1, uma alteração
em uma delas é aditiva — uma nova rota, um novo campo opcional, um novo campo de resposta
ou valor de enum — e um cliente deve ignorar campos de resposta que não conhece.
Remover ou renomear algo ali acontece somente depois que foi marcado
`deprecated` naquele documento por pelo menos 90 dias e listado nas
[notas de versão](release-notes.md); uma alteração que não pode ser feita dessa forma vai para
`/api/v2`, ao lado de v1.

O console lê o mesmo documento como uma página: **Configurações → API → Referência da API** lista cada endpoint com seus parâmetros, corpo, respostas e uma chamada `curl` pronta.

A primeira renomeação sob essa regra é apps (#2071): o que eram artefatos são servidos em
`/api/v1/apps` e `/api/v1/public/apps`, e os antigos caminhos `/api/v1/artifacts` e
`/api/v1/public/artifacts` respondem da mesma forma, marcados `deprecated`, até
os 90 dias acabarem. Nomes de permissão (`artifacts:view`, `artifacts:edit`), os nomes de ferramenta
e os endereços a partir dos quais uma página publicada é servida mantêm seus nomes.

As próprias rotas do console não carregam tal promessa e mudam com o console; uma chave
não pode chamá-las. Ainda não há biblioteca de cliente.

O que a API pública ainda não faz, para que um cliente não seja construído sobre isso:

- **Virtual Tables (tabelas virtuais)** não estão nela; ler e escrever uma tabela com uma chave é
  [#1795](https://github.com/vstorm-co/agenticos/issues/1795).
- **Sem transmissão para uma chave.** O socket de chat aceita somente a sessão de uma pessoa.
- **Sem chaves de idempotência e sem revisões**, como acima.

A [spec do agente](reference/spec.md) carrega sua própria promessa: ela é versionada e
só avança.

## Resumo { #recap }

- **`/docs`** na implantação é a referência gerada; ela fica desligada em
  produção por design.
- Três formas de entrar: **uma chave de API da organização, um JWT, ou o cookie do console**.
- Uma chave carrega a autoridade de seu emissor **restringida às suas permissões e ao
  papel atual do emissor**, é mostrada uma vez, e funciona somente na API pública.
- **Uma chave age em sua própria organização; uma sessão lê `X-Organization-Id`**
  e recorre à organização padrão, pessoal ou única sem ele. A
  errada parece um recurso ausente.
- Executar um agente por HTTP é o **mesmo executor** — orçamento, aprovação e auditoria
  todos se aplicam.
- Um script obtém sua própria chave **sem um navegador** — entrar, emitir, revogar — e
  `examples/public-api.sh` executa essa ida e volta.
- **Somente `429` vale tentar novamente**; um `POST` não é idempotente, então olhe antes de
  repetir um — exceto uma execução assíncrona enviada com uma `Idempotency-Key`.
- **`Prefer: respond-async`** transforma uma execução em um `202` e uma solicitação de execução para
  consultar, de modo que uma longa execução não mantém uma conexão aberta.
- **A API pública está em `/api/v1/public/openapi.json`** e muda somente
  aditivamente dentro de v1, com 90 dias de descontinuação; ainda não há SDK.


Skills cujo carregamento exige aprovação devem ser aprovadas novamente em cada turno; carregamentos históricos nunca contornam essa trava.
