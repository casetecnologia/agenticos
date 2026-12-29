<!-- diretiva: app.core.permissions -->

Catálogo de permissões — a única fonte da verdade para o que um membro pode fazer.

A regra que o resto da base de código segue: **permissões são definidas em código,
papéis são compostos a partir delas.** Os locais de chamada verificam permissões, nunca nomes de papel,
então adicionar ou remodelar um papel nunca significa editar um endpoint.

Dois tipos de permissão, e eles se comportam de forma diferente:

Permissões *globais* são binárias e valem para toda a organização — você pode gerenciar membros, ou
não pode. Permissões de *recurso* carregam um :class:`Scope` respondendo à segunda
pergunta que um papel não consegue: não "este papel pode tocar agentes?" mas "*quais* agentes?"
Um Member (membro) cria seus próprios agentes e vê só aqueles mais o que foi compartilhado com
ele; um Builder (construtor) vê todo agente na organização, mas só pode editar os compartilhados.

O acesso efetivo a um recurso é `max(role scope, grant on that resource)`
- veja :func:`app.services.access.resolve_access`. Uma concessão (grant) pode ampliar o que um papel
permite para uma única linha; ela nunca o estreita.

### `DEPLOYMENT_ADMIN_SCOPE` { #app.core.permissions.DEPLOYMENT_ADMIN_SCOPE }

Autoridade explícita de OAuth/execução (run), nunca uma permissão ou predefinição de organização.

### `Perm` { #app.core.permissions.Perm }

Tudo o que um membro pode ter permissão para fazer.

Clientes não podem inventar permissões — um papel personalizado só pode recombinar os
valores listados aqui, e nunca os de :data:`NOT_IN_CUSTOM_ROLES`.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `AGENTS_VIEW` | `` | `'agents:view'` |  |
| `AGENTS_CONFIGURATION` | `` | `'agents:configuration'` |  |
| `AGENTS_EDIT` | `` | `'agents:edit'` |  |
| `AGENTS_CREATE` | `` | `'agents:create'` |  |
| `AGENTS_PUBLISH` | `` | `'agents:publish'` |  |
| `AGENTS_RUN` | `` | `'agents:run'` |  |
| `COLLECTIONS_VIEW` | `` | `'collections:view'` |  |
| `COLLECTIONS_EDIT` | `` | `'collections:edit'` |  |
| `COLLECTIONS_CREATE` | `` | `'collections:create'` |  |
| `SKILLS_VIEW` | `` | `'skills:view'` |  |
| `SKILLS_EDIT` | `` | `'skills:edit'` |  |
| `SKILLS_CREATE` | `` | `'skills:create'` |  |
| `CONTEXT_VIEW` | `` | `'context:view'` |  |
| `CONTEXT_EDIT` | `` | `'context:edit'` |  |
| `CONTEXT_CREATE` | `` | `'context:create'` |  |
| `TABLES_VIEW` | `` | `'tables:view'` |  |
| `TABLES_EDIT` | `` | `'tables:edit'` |  |
| `TABLES_CREATE` | `` | `'tables:create'` |  |
| `WORKFLOWS_VIEW` | `` | `'workflows:view'` |  |
| `WORKFLOWS_EDIT` | `` | `'workflows:edit'` |  |
| `WORKFLOWS_CREATE` | `` | `'workflows:create'` |  |
| `WORKFLOWS_RUN` | `` | `'workflows:run'` |  |
| `SECRETS_VIEW` | `` | `'secrets:view'` |  |
| `SECRETS_EDIT` | `` | `'secrets:edit'` |  |
| `SECRETS_CREATE` | `` | `'secrets:create'` |  |
| `ARTIFACTS_VIEW` | `` | `'artifacts:view'` |  |
| `ARTIFACTS_EDIT` | `` | `'artifacts:edit'` |  |
| `ARTIFACTS_CREATE` | `` | `'artifacts:create'` |  |
| `DATASETS_VIEW` | `` | `'datasets:view'` |  |
| `DATASETS_EDIT` | `` | `'datasets:edit'` |  |
| `DATASETS_CREATE` | `` | `'datasets:create'` |  |
| `DATASETS_RUN` | `` | `'datasets:run'` |  |
| `EVENT_SOURCES_VIEW` | `` | `'event_sources:view'` |  |
| `EVENT_SOURCES_USE` | `` | `'event_sources:use'` |  |
| `EVENT_SOURCES_EDIT` | `` | `'event_sources:edit'` |  |
| `EVENT_SOURCES_CREATE` | `` | `'event_sources:create'` |  |
| `PROJECTS_VIEW` | `` | `'projects:view'` |  |
| `PROJECTS_USE` | `` | `'projects:use'` |  |
| `PROJECTS_EDIT` | `` | `'projects:edit'` |  |
| `PROJECTS_CREATE` | `` | `'projects:create'` |  |
| `ROOMS_CREATE` | `` | `'rooms:create'` |  |
| `APPROVALS_DECIDE` | `` | `'approvals:decide'` |  |
| `PROMOTIONS_OVERRIDE` | `` | `'promotions:override'` |  |
| `CONNECTIONS_VIEW` | `` | `'connections:view'` |  |
| `CONNECTIONS_MANAGE` | `` | `'connections:manage'` |  |
| `MODELS_MANAGE` | `` | `'models:manage'` |  |
| `MCP_MANAGE` | `` | `'mcp:manage'` |  |
| `CHANNELS_MANAGE` | `` | `'channels:manage'` |  |
| `MEMBERS_VIEW` | `` | `'members:view'` |  |
| `MEMBERS_MANAGE` | `` | `'members:manage'` |  |
| `ROLES_MANAGE` | `` | `'roles:manage'` |  |
| `ORG_SETTINGS` | `` | `'org:settings'` |  |
| `ORG_DELETE` | `` | `'org:delete'` |  |
| `BUDGETS_MANAGE` | `` | `'budgets:manage'` |  |
| `RUNS_VIEW` | `` | `'runs:view'` |  |
| `AUDIT_READ` | `` | `'audit:read'` |  |
| `ML_INVOKE` | `` | `'ml:invoke'` |  |
| `API_KEYS_CREATE` | `` | `'api_keys:create'` |  |
| `API_KEYS_VIEW` | `` | `'api_keys:view'` |  |
| `API_KEYS_REVOKE` | `` | `'api_keys:revoke'` |  |
| `PERSONAL_CONSENT` | `` | `'personal:consent'` | Permitir que uma chave ou cliente explicitamente autorizado consinta com as fontes pessoais do emissor. |
| `MCP_PERSONAL_USE` | `` | `'mcp:personal:use'` | Delegar as próprias conexões MCP do emissor para execuções de agentes externos. |

### `Scope` { #app.core.permissions.Scope }

A quanto de um tipo de recurso uma permissão tem acesso.

Ordenado: `NONE < OWN < SHARED < TEAM < ALL`. A comparação é o que torna
"acesso efetivo = max(papel, concessão)" expressível, então use os operadores
em vez de comparar os valores de string.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `NONE` | `` | `'none'` |  |
| `OWN` | `` | `'own'` |  |
| `SHARED` | `` | `'shared'` |  |
| `TEAM` | `` | `'team'` |  |
| `ALL` | `` | `'all'` |  |

### `OrgRoleName` { #app.core.permissions.OrgRoleName }

Os nomes de papel que uma linha de vínculo pode guardar.

Nada semeia estes e não há tabela de papéis: um papel é uma string em
`organization_members`, e o que ele *significa* é `ROLE_PERMS` abaixo. Adicionar um
papel é uma edição aqui, não uma migração — que é o ponto de compor
papéis a partir de permissões em vez de armazená-los.

A coluna não carrega nenhuma restrição CHECK, ao contrário de `resource_grants.level`.
O que mantém um papel inventado fora é um `field_validator` nos schemas de membro e
convite; se um algum dia passasse, `ROLE_PERMS.get` responderia
sem nenhuma permissão em vez de com as de outra pessoa.

Estes seis não são editáveis pelo usuário. Uma organização adiciona os seus como papéis
personalizados (`custom_roles`): um vínculo que detém um carrega a string de papel
:data:`CUSTOM_ROLE` e o id do papel personalizado, e o que ele significa são as permissões
daquela linha em vez de uma entrada aqui.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `OWNER` | `` | `'owner'` |  |
| `ADMIN` | `` | `'admin'` |  |
| `BUILDER` | `` | `'builder'` |  |
| `OPERATOR` | `` | `'operator'` |  |
| `MEMBER` | `` | `'member'` |  |
| `VIEWER` | `` | `'viewer'` |  |

### `CUSTOM_ROLE` { #app.core.permissions.CUSTOM_ROLE }

A string de papel que um vínculo carrega enquanto detém um papel personalizado.

Deliberadamente não é uma chave de `ROLE_PERMS`: um contexto construído a partir dela sem as
permissões do papel personalizado (:attr:`AuthContext.role_perms`) não detém nada em vez da
autoridade de outra pessoa.

### `RoleGrants` { #app.core.permissions.RoleGrants }

As permissões de um papel personalizado em uma forma hashable, como :class:`AuthContext` as detém.

### `parse_role_perms` { #app.core.permissions.parse_role_perms }

As permissões de um papel personalizado armazenado, mantendo só valores do catálogo.

Uma permissão removida do catálogo depois que o papel foi salvo é descartada
em vez de levantar erro: o papel então detém menos, nunca algo desconhecido.

### `role_perms_of` { #app.core.permissions.role_perms_of }

O que um papel significa: a entrada de catálogo de um papel embutido, ou as concessões de um papel personalizado.

### `role_has` { #app.core.permissions.role_has }

Se um papel detém uma permissão, ignorando o escopo de recurso.

Para código que tem uma string de papel, mas nenhuma requisição — um serviço verificando o que a
*outra* parte pode fazer, um trabalho em segundo plano raciocinando sobre um vínculo armazenado.
Os locais de chamada verificam permissões em vez de nomes de papel pela mesma razão que
endpoints fazem: adicionar um papel nunca deveria significar editar uma verificação de
autorização. Um vínculo que detém um papel personalizado passa suas concessões como `custom`
(`OrganizationMember.role_perms`); sem elas, ele não detém nada.

### `outranks` { #app.core.permissions.outranks }

Se `holder` excede estritamente `offered`: tudo o que ele detém, pelo menos tão
amplamente, e algo mais.

A regra para toda decisão de papel — atribuir um papel, e definir, mudar ou
excluir um personalizado — então ninguém entrega ou molda autoridade que não
guarda, e ninguém cria o próprio nível.

### `covers_permissions` { #app.core.permissions.covers_permissions }

Se `holder` detém tudo o que `offered` detém, pelo menos tão amplamente.

### `assignable_roles` { #app.core.permissions.assignable_roles }

Os papéis que um membro que detém `role` pode entregar.

Um papel só pode atribuir um cuja autoridade ele excede *estritamente*: cada
permissão que o papel oferecido detém, detida pelo menos tão amplamente por quem atribui,
e algo que quem atribui detém que o papel oferecido não detém. Então ninguém
atribui o próprio nível — promover um par a ele é uma decisão de propriedade,
não de gestão — e ninguém de forma alguma atribui `owner`, já que nenhum papel
o supera. A propriedade é transferida por
:meth:`app.services.member.MemberService.transfer_ownership`, que rebaixa o
proprietário que sai na mesma operação.

Derivado do catálogo em vez de um nome de papel, que é o ponto inteiro: o
teto que isto substituiu comparava com o literal `"admin"`, então
um papel diferente de Admin guardando `roles:manage` passava por ele sem ser visto e poderia
gerar um segundo proprietário (#672). Um papel desconhecido não detém nada e assim pode atribuir
nada.

### `assignable_by` { #app.core.permissions.assignable_by }

Os papéis embutidos que um detentor de `held` supera estritamente (:func:`outranks`).

### `Credential` { #app.core.permissions.Credential }

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `SESSION` | `` | `'session'` |  |
| `API_KEY` | `` | `'api_key'` |  |
| `NONE` | `` | `'none'` |  |

### `AuthContext` { #app.core.permissions.AuthContext }

Quem está pedindo, em qual organização, e o que isso o deixa fazer.

Construído uma vez por requisição por :func:`app.api.deps.get_auth_context` e passado
para qualquer parte que precise tomar uma decisão, então uma rota nunca o re-deriva.

`user_id` é opcional, e isso é uma declaração em vez de uma conveniência.
Toda execução nesta plataforma tem um sujeito — orçamentos, concessões de recurso, a
trilha de auditoria e a trava de aprovação todos se baseiam em um, e
:mod:`app.services.channels.mentions` recusa uma identidade de chat não vinculada por
exatamente essa razão. Uma superfície aberta a visitantes anônimos quebra a
invariante, e a resposta honesta é tornar sua ausência visível no tipo
para que cada consumidor tenha de tratá-la, em vez de inventar um usuário de alternativa de contingência (fallback)
cujas execuções ninguém poderia ser responsabilizado. Aquilo pelo que tal execução *é* responsável é
a exposição que a admitiu.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `user_id` | `UUID | None` | `` |  |
| `organization_id` | `UUID` | `` |  |
| `role` | `str` | `` |  |
| `is_app_admin` | `bool` | `False` | Se a *conta* do sujeito é um administrador do aplicativo (um fato). Não a decisão de bypass. Ao vivo versus adiado e a chave `deployment:admin` são :attr:`execution` e :attr:`deployment_admin_granted`; o `app_admin_bypass` do motor decide a partir desses fatos. |
| `deployment_admin_granted` | `bool` | `False` | Se uma chave de API apresentada carrega `deployment:admin` (fato). |
| `execution` | `Literal['request', 'job', 'trigger_fire', 'workflow_dispatch', 'socket', 'channel']` | `'request'` | Como este contexto foi construído; alimenta `app_admin_bypass` pelos fatos do contexto. |
| `custom_role_id` | `UUID | None` | `None` |  |
| `role_perms` | `RoleGrants | None` | `None` | As permissões de um papel personalizado, quando `role` é :data:`CUSTOM_ROLE`. Lido com o vínculo na mesma consulta (`OrganizationMember.role_perms`), então uma edição no papel chega à próxima requisição. Ignorado para um papel embutido. |
| `channel_identity_id` | `UUID | None` | `None` | A conta de chat que pediu, quando quem pede não é uma pessoa. Ao lado de `user_id` em vez de em vez dele, porque em um chat em grupo os dois são respostas diferentes: o turno executa como o criador do vínculo, e isto é quem o digitou. Ele não decide nada — nenhuma permissão o lê — e viaja aqui só porque cada consumidor que abre uma execução já guarda este objeto (#639). |
| `subject_is_publisher_fallback` | `bool` | `False` | Se `user_id` é um substituto para quem pede não identificado, ou ausente para uma execução de agente. Em uma superfície hospedada ou embutida não há pessoa conectada, então `PrincipalService.for_public_surface` executa o turno como o publicador do agente: `user_id` é o proprietário, não quem quer que esteja realmente conversando. É assim que um consumidor distingue isso de um sujeito real (chat web, API, um membro vinculado), onde `user_id` *é* quem pede. Como `channel_identity_id`, ele não decide nenhuma permissão — ele existe para que um armazenamento de pessoa possa recusar atribuir a nota de um estranho ao proprietário em vez de vazá-la para o armazenamento do proprietário (#788). A lista completa de locais de atribuição é fixada por `tests/integration/test_publisher_standing.py::test_only_named_principals_set_the_fallback_flag`. Superfícies públicas substituem visitantes, trabalhos enfileirados substituem quem os enviou e identidades de agente substituem o próprio agente. Gatilhos sem acompanhamento usam o criador como autoridade, a menos que o criador tenha optado explicitamente por execução pessoal. Verificações de prontidão do gatilho preservam essa decisão. Avaliações agendadas executam sob a autoridade do proprietário do conjunto sem uma pessoa presente. |
| `fired_as_creator` | `Literal['schedule', 'event'] | None` | `None` | Definido quando um gatilho dispara agindo como seu criador, e qual tipo disparou (#2027). Então `user_id` é o criador como um sujeito real: a memória dele e suas próprias conexões MCP estão abertas, como em seu próprio chat. Nos termos do criador, porém, não todos eles: um agendamento pode escrever na memória dele e um evento só pode lê-la, porque o prompt de um evento carrega um e-mail ou um corpo de webhook que ninguém revisou e uma nota escrita a partir dele seria lida por cada chat posterior; e suas conversas passadas permanecem fechadas para pesquisa de qualquer forma. |
| `api_key_id` | `UUID | None` | `None` | A chave de API da organização com a qual esta requisição se autenticou, se alguma (#1794). `user_id` ainda é o membro que a emitiu — cada entrada de orçamento, concessão e auditoria se baseia em uma pessoa — e isto registra a credencial que essa pessoa entregou a um script, então uma entrada de auditoria pode dizer qual chave agiu. |
| `projected_credential` | `Credential | None` | `None` | Uma projeção de política pode conhecer o tipo de credencial sem seu identificador. |
| `key_scopes` | `frozenset[Perm] | None` | `None` | Para o que a chave foi emitida, ou `None` para uma sessão. As permissões efetivas são o papel *atual* do emissor intersectado com isto, em :attr:`permissions`, então uma chave nunca vai além do acesso que seu emissor tem hoje: rebaixar o emissor estreita cada chave que ele possui sem tocar em uma. Uma concessão em uma única linha amplia um papel, nunca uma chave — veja :meth:`key_allows`. |
| `source_run_id` | `UUID | None` | `None` | Credencial interna vinculada a uma execução; nunca fornecida pelo modelo. |
| `key_internal` | `bool` | `False` | A chave é uma credencial de execução que a plataforma emitiu para um agente, não uma que a pessoa emitiu. Uma chave emitida por pessoa ou token MCP precisa de `personal:consent` explícito para tomar decisões permanentes sobre fontes pessoais. Uma credencial de execução é um agente agindo por ela, que pode estar seguindo texto que ninguém revisou. |
| `source_conversation_id` | `UUID | None` | `None` | Um chat privado carregado por uma credencial de execução emitida pela plataforma. Serviços ainda autorizam o alvo antes de usá-lo. Chaves de API externas e tokens OAuth nunca fornecem esta dica. |
| `routine_id` | `UUID | None` | `None` | Origem confiável definida pelo worker do gatilho, nunca aceita de uma requisição de API pública. |
| `routine_source_policy_id` | `UUID | None` | `None` | Teto de fonte exato revisado admitido pelo worker do gatilho. |
| `routine_dispatch_id` | `UUID | None` | `None` | Identidade confiável de disparo do gatilho, registrada como proveniência imutável da execução. |
| `routine_activation_id` | `UUID | None` | `None` | Uma ativação de dispositivo durável, definida só por seu worker de gatilho antes da admissão da execução. |
| `routine_kind` | `Literal['trigger', 'watch']` | `'trigger'` |  |
| `principal_agent_id` | `UUID | None` | `None` | O agente que este contexto *é*, quando uma execução age como o agente e como nenhum membro. Só :meth:`app.services.authz.PrincipalService.for_agent_identity` o define. Com ele, o contexto não tem `user_id` e nenhum papel, então ele não detém nenhuma permissão própria: aquilo a que ele pode ter acesso é `agent_grants`, lido por `resolve_access` e em nenhum outro lugar. |
| `agent_grants` | `frozenset[tuple[str, UUID, str]]` | `frozenset()` | Aquilo a que um principal agente pode ter acesso: `(chave do tipo de recurso, id do recurso, nível de concessão)`. Strings em vez dos objetos de tipo de recurso e nível de concessão, para que `core` não importe os modelos. Definido só por :meth:`app.services.authz.PrincipalService.for_agent_identity`, e honrado só enquanto `principal_agent_id` está definido; em qualquer outro contexto ele é inerte. A permissão vem dele somente por `resolve_access`. |

#### `anonymous`

Um contexto para um visitante que ninguém consegue nomear.

A base de cada contexto sem sujeito, então "de onde um pode vir" é
um grep em vez de uma auditoria: `PrincipalService.for_agent_identity` começa a partir deste e
só adiciona as concessões do agente. Ele não detém nenhuma permissão e
não tem acesso a nenhuma linha; tudo o que tal execução tiver permissão para fazer vem da
exposição que a admitiu, que foi criada por alguém que *tinha*
um papel.

#### `runs_for_member`

Se `user_id` é um membro cuja própria autoridade atual esta execução carrega.

Uma pessoa no teclado, e o autor de uma rotina ou watch disparado: uma
execução sem acompanhamento é admitida sob o vínculo de seu criador, verificado de novo
em cada ferramenta (`app.services.routine_authority`), mesmo quando ela não pode
agir *como* ele. Não um publicador substituindo um visitante que ninguém consegue nomear,
cujo `user_id` empresta autoridade que ninguém escolheu emprestar a quem pede isto.

#### `acts_as_agent`

Se esta execução é o próprio agente em vez de um membro ou um visitante.

Verdadeiro só para um contexto construído por :meth:`app.services.authz.PrincipalService.for_agent_identity`.
Ele não concede nada por si só: o alcance vem de `agent_grants`.

#### `is_anonymous`

Se há uma pessoa por trás deste contexto.

#### `subject_id`

A pessoa que este contexto é, para trabalho que exige uma pessoa identificada.

A maior parte do que um serviço faz se baseia em uma pessoa: uma entrada de auditoria registra um
ator, uma aprovação informa quem a decidiu, e uma listagem de "meus mais
o que foi compartilhado comigo" não tem sentido sem um sujeito atual. Esses locais de chamada
leem isto em vez de :attr:`user_id`, o que mantém sua tipagem honesta
e — mais utilmente — torna "isto precisa de uma pessoa" algo que o código
diz em vez de assume.

Levanta:
    AuthorizationError: Se não há sujeito. Ruidosamente, e aqui: um
        caminho autenticado que chegou até aqui tem uma pessoa, e
        deixar a ausência viajar escreve uma entrada referenciando ninguém -
        indistinguível dos dois escritores que legitimamente referenciam
        ninguém, e até lá a requisição já aconteceu pela metade. Um chamador
        que genuinamente não tem sessão lê :attr:`user_id` em vez disso,
        deliberadamente.
