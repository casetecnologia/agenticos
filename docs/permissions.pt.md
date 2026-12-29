---
source_sha: "da8724af8b24"
---

# Permissões { #permissions }

Uma regra, que toda a base de código segue:

!!! quote "Permissões são definidas em código. Papéis são compostos a partir delas."

    Os locais de chamada verificam **permissões**, nunca nomes de papel — então
    adicionar ou reformular um papel nunca significa editar um endpoint.

O catálogo é [`app/core/permissions.py`](reference/permissions.md). Ele é a
única fonte da verdade, e esta página o explica.

!!! warning "Há três camadas, e elas são independentes"

    Elas não formam uma hierarquia e nenhuma implica outra. A maior parte da
    confusão sobre acesso nesta plataforma vem de presumir o contrário.

    Costumava haver uma quarta — uma coluna `users.role` de `admin` | `user`,
    herdada do modelo de projeto, com `User.has_role()`, `RoleChecker`
    e um alias `CurrentAdmin` atrás dela. Ela foi removida antes de a cadeia de
    migrações serem consolidadas (squash). Era uma terceira resposta a uma pergunta que as
    duas abaixo já respondiam, e não concordava com nenhuma: uma conta chamada
    `admin@example.com` estava em
    `role = 'user'`, o que parece uma instalação quebrada e mandava as
    pessoas corrigirem a camada errada.

    Ela não era bem inerte, e é por isso que removê-la foi uma mudança de
    comportamento:
    `GET /conversations/{id}` e seu irmão `/messages` descartavam o filtro de
    propriedade para qualquer um cujo `role` dissesse `admin`. Não há mais
    nenhuma *leitura* de conversa entre usuários em lugar nenhum: o navegador
    de toda a implantação foi removido em favor de Atividade, e
    `/admin/conversations?user_id=` lista as conversas de uma conta sem abrir
    nenhuma delas.

```mermaid
flowchart TD
    subgraph L1["Layer 1 · the deployment"]
        A["<code>users.is_app_admin</code><br/>a boolean outside every organization"]
    end
    subgraph L2["Layer 2 · the organization"]
        B["a row in <code>organization_members</code><br/>carrying a name from <code>OrgRoleName</code>"]
    end
    subgraph L3["Layer 3 · one row"]
        C["<code>resource_grants</code><br/>and a resource's own visibility"]
    end
    A -.->|"bypasses, and the audit log is what holds it"| B
    B -->|"role scope"| E{{"effective access<br/><code>max(role scope, grant)</code>"}}
    C -->|"grant on that row"| E
```

## Camada 1: `users.is_app_admin` — o superadministrador da implantação { #layer-1-usersis_app_admin-the-deployment-superadmin }

Um booleano no usuário, inteiramente fora das organizações. Dois efeitos:

1. **Uma barreira nas rotas da implantação.** `CurrentAppAdmin` protege `/admin/users`,
   `/admin/stats`, `/admin/conversations` (uma listagem, nunca uma transcrição),
   `/admin/ratings`, `/admin/announcements`, `/admin/notifications/deliveries`
   e os endpoints `/rag` em massa. Anúncios ficam aqui em vez de atrás de um
   `Perm` porque toda entrada no catálogo de permissões resolve contra uma
   organização, e nenhuma delas pode expressar "toda organização"
   ([Governança](governance.md#alerts)).
2. **Acesso administrativo ao vivo.** `PrincipalService` verifica o contexto de
   execução e a credencial. Um administrador usando uma sessão ou socket ao
   vivo pode atuar por toda a implantação onde a rota o admite. Uma chave de
   API também precisa de
   `deployment:admin` e permanece limitada aos escopos emitidos para ela. A
   admissão à organização e as verificações de propriedade ainda se aplicam.

Trabalhos enfileirados, fluxos de trabalho, execuções recorrentes e mensagens
de canal vinculadas usam o papel atual do membro. Eles não podem herdar acesso
administrativo de uma sessão passada. A flag da conta permanece disponível
para auditoria. A decisão vive
em `app.services.authz.policies.app_admin_bypass`.

```bash
# Grant, or revoke with --revoke.
agenticos cmd create-app-admin someone@example.com
```

`agenticos cmd bootstrap` também o concede ao proprietário que cria, de forma
idempotente.

!!! note "Um clone novo, um banco de dados antigo"

    Se `/admin` for recusado para a conta que a inicialização criou, o banco de
    dados quase certamente foi inicializado antes de essa concessão existir. A
    coluna usa `false` por padrão e nada a preenche retroativamente. Execute
    `create-app-admin` acima.

## Camada 2: o papel na organização { #layer-2-the-organization-role }

Uma linha em `organization_members` — uma por organização por usuário -
carregando um valor
de `OrgRoleName`. É aqui que a grande maioria das decisões é tomada.

Dois tipos de permissão, e eles se comportam de forma diferente.

**Globais**: permissões binárias e de toda a organização: `members:view`, `members:manage`, `roles:manage`,
`org:settings`, `org:delete`, `budgets:manage`, `approvals:decide`,
`promotions:override`, `connections:view`, `connections:manage`, `models:manage`, `channels:manage`,
`runs:view`, `audit:read`, `ml:invoke`, `api_keys:create`, `api_keys:view`, `api_keys:revoke`, `personal:consent`, `mcp:personal:use`, `rooms:create`.

**Criar** é uma permissão global própria para cada tipo de recurso:
`agents:create`, `collections:create`, `skills:create`, `context:create`, `tables:create`,
`workflows:create`, `secrets:create`, `artifacts:create`, `datasets:create`,
`event_sources:create` e `projects:create`. Ela não carrega escopo, porque ainda não há linha para um
escopo acessar. Ela é separada de `edit` porque uma concessão amplia `edit` em uma
linha, e um compartilhamento nunca deve se tornar a autoridade para adicionar
novas linhas. Todo papel embutido detém `<resource>:create` exatamente onde
detém `<resource>:edit` em algum
escopo, então um Operator detém `projects:create` e nenhum outro. Conexões MCP são
a exceção: `mcp:manage` cobre adicionar uma.

Preparar o agente inicial instalado do AgenticOS exige permissão para editar e publicar esse agente. Se a organização ainda não tiver um agente inicial, a instalação também exige `agents:create`.

Quando você cria um recurso, pode escolher seu público inicial, incluindo pessoas e grupos nomeados. Mudar quem pode acessá-lo depois exige acesso de edição a esse recurso.

Para salvar uma nova credencial de integração, você precisa de `secrets:create`. Você pode carregar o formulário de configuração sem `secrets:view`, que controla a lista de credenciais armazenadas. Para conectar uma aplicação que pode atuar em nome de um usuário, você também precisa de acesso de edição à credencial selecionada.

Salvar um visual de chat como um novo app exige `artifacts:create`. Atualizar um app salvo exige `artifacts:edit` nesse app. Quando um agente com
Apps habilitado publica uma nova página para um membro, o serviço verifica o
vínculo atual antes de criar a página. Um papel personalizado precisa de `artifacts:create`.
Papéis embutidos mantêm sua capacidade existente de publicar por meio de uma
execução autorizada, incluindo Operators. Atualizar uma página existente ainda
exige propriedade
ou acesso de edição.

Depois de desfazer uma sugestão de skill, um editor de agente que pode revisar execuções e ler a skill inalterada pode vinculá-la de novo sem criar uma cópia. Iniciar um conjunto de teste de skill exige tanto `datasets:create` quanto `datasets:edit`. O serviço configura a pontuação mesmo para um conjunto vazio.

A memória da organização exige `context:view` em `SHARED` ou acima. Compartilhamentos com grupo também exigem vínculo atual nesse grupo. Os mesmos limites se aplicam à recordação do agente e a notificações da Caixa de entrada. A memória pessoal permanece disponível separadamente.

Chaves de API e concessões OAuth emitidas
antes da divisão ganharam a permissão de criar para cada `edit` que detinham
(`0494_create_permissions.py`).

O escopo explícito `mcp:personal:use` permite que execuções externas de API ou OAuth usem as conexões MCP pessoais do emissor da credencial. Selecione-o em **Personalizado** e confirme essa delegação; nenhum preset, incluindo **Acesso total**, o inclui, e credenciais existentes mantêm acesso só à organização. Ele não concede memória pessoal, busca de conversas nem consentimento de rotina. Retomadas de aprovação mantêm o proprietário e a credencial originais; contas conectadas, escopos vivos da chave e acesso à raiz e a delegados descobertos são verificados novamente antes de chamadas de ferramenta pessoais.

Aprovar rotinas e watches pessoais exige o escopo explícito `personal:consent`, selecionado em **Personalizado** ao emitir uma chave ou autorizar um cliente MCP. Ele é excluído de todo preset, incluindo **Acesso total**. A confirmação permite à credencial aprovar rotinas e watches persistentes usando suas conexões e dados pessoais; escopos comuns `agents:run` e `runs:view` não permitem. Chaves e autorizações MCP existentes não ganham consentimento pessoal automaticamente.

`approvals:decide` responde à fila de aprovações da organização. Uma chamada
de plataforma que
sempre pergunta — o Architect aceitando uma melhoria ou publicando um agente — é a
exceção: ela executa com a autoridade de plataforma da pessoa por quem sua
execução atua, então
só essa pessoa, conectada como si mesma, pode aprová-la, e ela não precisa de
permissão para fazê-lo. Qualquer outra pessoa detendo `approvals:decide` pode
rejeitá-la, e uma
chave de API ou uma sessão personificada não pode aprová-la. A fila marca tal
chamada
com quem pode aprová-la.

Sem `approvals:decide`, a fila lista só as chamadas desse tipo da própria pessoa, que sua Caixa de entrada também mostra, então a chamada de uma rotina chega
a ela embora não tenha sido pedida em nenhuma conversa.

`promotions:override` promove uma versão para um
[ambiente que seus conjuntos de avaliação protegem](environments.md#guarding-a-promotion-with-evals)
embora eles não tenham passado nela, e muda quais conjuntos protegem um.
Proprietários
e administradores o detêm; promover em si ainda é `agents:publish` no agente.

`rooms:create` abre uma [sala](console.md#rooms), uma conversa que as pessoas
compartilham por
vínculo. Todo papel embutido exceto `viewer` o tem. Um papel personalizado
também pode concedê-lo. Quem lê uma sala é decidido pelo
vínculo, não pelo papel: um proprietário ou administrador que não está em uma
sala privada
não a vê, e uma sala aberta é encontrada e entrada, nunca lida de fora.

`api_keys:create` permite a um membro emitir [chaves de API](api.md#organization-api-keys)
para si mesmo, e todos veem e revogam as próprias. `api_keys:view` lista
as de todos e `api_keys:revoke` revoga as de todos — duas permissões, para que
um papel
possa revisar toda chave sem poder cortar a integração de alguém. Uma chave
detém um subconjunto das permissões aqui, nunca mais do que seu emissor detém agora.

!!! example "Por que `ml:invoke` não é `agents:run`"

    Os [serviços de ML](ml-services.md) são chamados por outro componente
    detendo uma
    chave, sem conversa e sem agente. Dobrá-los em `agents:run` entregaria a
    toda integração desse tipo a capacidade de gastar também o orçamento de
    modelo da organização, por nenhum motivo além de ambos serem "pedir à
    plataforma
    para fazer trabalho".

    Todo papel exceto `viewer` o detém, porque ler a estrutura de um documento
    não é um ato privilegiado; gastar dinheiro em um modelo é.

!!! example "Por que `connections:view` e `connections:manage` são duas"

    Observar um host de sandbox — sua lista de sessões, seu log de atividade,
    os tetos de memória e
    CPU que seu serviço impõe — é o que responde "por que aquele agente acabou
    de receber um 429", uma pergunta pela qual um operador é chamado.

    Registrar um host, apontá-lo para um endereço e anexar o segredo do cofre
    que pode iniciar contêineres lá é uma autoridade diferente.

    Recolhidas em uma, um operador só poderia obter a leitura recebendo também
    criar,
    editar e excluir. Nada aqui implica uma permissão a partir de outra, então um
    papel que gerencia conexões detém ambas.

    Perfis de modelo não fazem parte disso. Criar, mudar e excluir um é
    `models:manage`, detido por Owners, Admins e Builders. Uma edição move todo
    agente no
    perfil, incluindo agentes que o editor não pode editar, e um perfil sem
    chave pode ser apontado para qualquer host. Definir a chave de um perfil, ou mover o
    endpoint de um perfil que tem uma, também precisa de `secrets:view` nessa chave
    ([Modelos](models.md#changing-a-profiles-key-or-endpoint)).

    `connections:manage` também é o que lista as integrações de sincronização
    da organização:
    as fontes de toda base, com sua configuração, o segredo do cofre que cada
    uma
    usa e seu último erro, e as não atribuídas. `/org/integrations`
    e `GET /rag/sync/sources` retornam essa lista, e a oferta do assistente de
    base de conhecimento de reutilizar uma (`GET /kb/{kb_id}/sync-sources/org-integrations`) a retorna
    sem a base na qual está aberta. Ler uma base, ou deter uma concessão nela,
    não abre essa lista. Sem a permissão, `GET /rag/sync/sources` lista só as fontes que alimentam uma base
    que quem chama lê, e o assistente omite a oferta.

Permissões de **recurso** carregam um `Scope`, porque respondem à segunda
pergunta que um papel não pode: não "este papel pode tocar agentes?", mas
*quais* agentes.

`mcp:manage` é uma delas: um servidor MCP de uma organização pode ser restringido
para
grupos ou pessoas, como uma skill ([Departamentos](departments.md#a-departments-mcp-servers)).
Um papel que o detém em `SHARED` vê os servidores da organização, os próprios, e
os compartilhados com ele; `ALL` vê todos.

Com `OWN`, um membro pode gerenciar conexões que criou e conexões
compartilhadas com ele por uma concessão explícita. A lista de gerenciamento, as
configurações de conexão
e as exportações todas aplicam esse escopo. Um fluxo de trabalho ou gatilho
ainda pode vincular um
servidor disponível para toda a organização. Vinculá-lo não dá direito de
reconfigurá-lo.

O Cofre lista contas da organização para membros com `connections:view`. Reconectar ou desconectar uma conta exige `mcp:manage` nessa conta. A mesma verificação se aplica quando um novo consentimento substituiria uma conexão para o mesmo endereço.

Reautorizar um servidor da organização verifica o acesso à conexão existente por nome ou entrada de catálogo. Para novos fluxos OAuth da organização, o callback verifica de novo o acesso atual de quem iniciou antes de completar o consentimento.

Criar, editar ou retirar um modelo de servidor pessoal muda a galeria para toda a organização. Essas ações exigem pelo menos escopo `SHARED` em `mcp:manage`. Uma concessão em uma conexão individual não se estende ao seu modelo.

O mesmo escopo é exigido para conectar ou substituir um portal da organização, mudar um intervalo de sondagem de caixa de correio, selecionar uma caixa de correio Outlook compartilhada ou um site SharePoint, ou escrever e-mail por meio de um fluxo de trabalho. Rotinas e fluxos de trabalho verificam o acesso de novo antes de executar. Ler a própria caixa de correio ou OneDrive da conta conectada ainda funciona sem esta permissão.

### Escopo { #scope }

Ordenado `NONE < OWN < SHARED < TEAM < ALL`.

| Escopo | Acessa |
| --- | --- |
| `NONE` | nada |
| `OWN` | linhas das quais esta pessoa é proprietária |
| `SHARED` | as próprias, mais qualquer coisa visível à organização |
| `TEAM` | as próprias, mais visível à equipe e visível à organização |
| `ALL` | toda linha na organização |

!!! info "Por que os operadores de comparação são sobrecarregados"

    `Scope` é subclasse de `str`, então sem eles o Python compararia os valores
    alfabeticamente — `all < none < own`, o oposto do que significam.
    Comparações mistas levantam `TypeError` em vez de retornar uma resposta
    silenciosamente errada,
    porque uma resposta errada em uma verificação de autorização é pior que uma
    barulhenta.

`TEAM` não é usado por nenhum papel embutido hoje; ele existe para papéis
personalizados.

### Os papéis embutidos { #the-built-in-roles }

| Papel | Ideia | Agentes | Segredos | Global |
| --- | --- | --- | --- | --- |
| `owner` | é proprietário da organização | todos `ALL` | `ALL` | tudo, incluindo `org:delete` |
| `admin` | a executa no dia a dia | todos `ALL` | `ALL` | tudo **exceto** `org:delete` |
| `builder` | constrói, e aprende com toda a organização | `view`/`run` `ALL`, `edit`/`publish` `SHARED` | `view` `SHARED`, `edit` `OWN` | `mcp:manage` `SHARED`, `connections:view`+`connections:manage`, `runs:view`, `ml:invoke`, `api_keys:create`, `members:view`, `rooms:create` |
| `operator` | mantém o sistema em execução saudável | `view`/`run` `ALL`, sem edição | `view` `SHARED` | `approvals:decide`, `connections:view`, `runs:view`, `ml:invoke`, `api_keys:create`, `members:view`, `rooms:create` |
| `member` | o usuário do dia a dia | `view`/`run` `SHARED`, `edit` `OWN` | `view` `SHARED`, `edit` `OWN` | `ml:invoke`, `api_keys:create`, `members:view`, `rooms:create` |
| `viewer` | lê | `view` `SHARED` | nenhum | `members:view` |

A distinção `builder` / `admin` é a interessante: um builder vê toda a
organização para aprender com ela, mas edita só o que é seu ou foi
compartilhado com ele — então um builder não pode reescrever o agente de outro.

Os seis papéis embutidos não são editáveis pelo usuário, e nada os semeia. Um
papel embutido é uma string na linha do vínculo, e o que ele significa é
`ROLE_PERMS` em
código — então mudar um é uma edição lá, não uma migração, que é o
ponto de compor papéis a partir de permissões. Uma organização adiciona os
seus como
[papéis personalizados](#custom-roles).

O que mantém um nome de papel inventado fora é um validador nos schemas de
membro e convite,
e se um algum dia passasse, um papel desconhecido resolve para nenhuma
permissão
em vez de para as de outra pessoa.

### Quem pode distribuir qual papel { #who-may-hand-out-which-role }

Deter `roles:manage` diz que um membro pode mudar papéis; não diz *quais*.
`assignable_roles` responde isso a partir do catálogo: um papel pode atribuir
um cuja
autoridade ele excede estritamente — toda permissão que o papel oferecido
detém, detida pelo menos tão amplamente por quem atribui, mais algo que quem
atribui detém e ele
não. Duas consequências, e ambas são o ponto:

- **Ninguém atribui `owner`**, porque nenhum papel o supera. A propriedade se
  move
  por `POST /orgs/{id}/transfer-ownership`, que rebaixa o proprietário que sai
  na mesma operação; uma mudança de papel que só promove deixaria dois
  proprietários
  e uma entrada de auditoria dizendo `member.role_changed` (#672). A
  transferência precisa de um
  [login recente](api.md#confirming-its-you), como excluir a organização e
  convidar pessoas precisam, e é registrada como `organization.ownership_transferred`.
- **Ninguém atribui o próprio nível.** Um Admin pode fazer um Builder ou um
  Viewer,
  nunca um segundo Admin — promover um par ao seu próprio nível é uma decisão
  de propriedade.

Derivado do catálogo em vez de um nome de papel, então um papel personalizado é
limitado pelo que ele realmente detém. O teto que isso substituiu comparava
contra o literal `"admin"` e não conseguia ver um de forma alguma — nos
caminhos de convite bem como em `change_role`, que é o que #696 fechou.

!!! warning "A organização de uma página é a da sua URL"

    `X-Organization-Id` vai em toda requisição a partir da seleção *ativa*,
    então uma
    página atuando na organização do seu caminho enquanto lê permissões para a
    ativa decide os membros da Acme pelo papel de quem chama na Globex.

A lista de organizações abre `/orgs/{id}/members` sem trocar, então aquela
página
costumava deter duas noções de "qual tenant".

Elas são uma agora. O `ActiveOrgGuard` do painel adota a organização que um
caminho
informa, antes de a página perguntar qualquer coisa, então o que quem chama pode
fazer lá é o que pode fazer *lá* (#1032).

**Um convite é um link, e quem envia sempre recebe uma cópia dele.**

O diálogo de convite mostra o link uma vez, depois de enviar, com um botão de
copiar — e
diz se o e-mail que o carrega realmente saiu. Esses são dois fatos em vez de
um: uma implantação sem `SMTP_*` configurado não envia e-mail a ninguém, que é
toda
implantação no seu primeiro dia, e o diálogo costumava dizer "convite enviado"
mesmo assim.

O link é mostrado uma vez porque é uma credencial ao portador: nada o mantém
em cache, nenhuma
listagem o carrega, e nenhuma requisição posterior o retorna. Fechar o diálogo
é,
portanto, o momento em que ele não existe mais — o convite permanece pendente e pode ser
revogado,
mas um link novo significa um convite novo.

**O console computa a mesma relação em vez de ser informado dela.**

Todo seletor de papel — os dois diálogos de convite e o painel de detalhes do
membro — oferece o que
`assignableRoles` em `frontend/src/lib/assignable-roles.ts` responde, sobre o
catálogo de papéis que `GET /roles/catalog` já retorna com as permissões de
cada papel.

É aritmética no cliente pelo mesmo motivo que é no servidor: um seletor
detendo uma *lista* oferecia todo papel exceto `owner` a quem quer que
perguntasse, então a um Admin era
oferecido Admin e recusado depois de digitar o endereço de e-mail (#1028).

O painel de detalhes do membro oferece edição de papel só quando o servidor permite a quem chama mudar aquele membro e o catálogo contém um papel que quem chama pode atribuir. Mudar um papel atribuído por Directory ou Discord exige confirmar que o vínculo se tornará gerenciado manualmente.

Para transferir a propriedade, abra os detalhes de outro membro na página
**Membros** e
escolha **Ações da conta** → **Transferir propriedade**. Confira o nome e o
e-mail
antes de confirmar. Você se torna um Admin. Só o novo Owner pode devolver a
propriedade.

Só o Owner atuando pessoalmente pode transferir uma organização não pessoal.
`POST /orgs/{id}/transfer-ownership` exige um login recente. Se a conta do
destinatário estiver desabilitada ou tiver alcançado o limite de organizações
da implantação, você
vê o motivo e ambos os papéis permanecem os mesmos.

### Papéis personalizados { #custom-roles }

Uma organização pode definir seus próprios papéis na página **Papéis**: um nome, uma
descrição, e qualquer uma das permissões acima em qualquer escopo. Um vínculo
detendo
um carrega o papel `custom` e o id do papel, e o que o papel significa é lido
com o vínculo em toda requisição.

O editor envia só campos mudados e a versão que você abriu. Se outro administrador tiver mudado o papel, salvar retorna HTTP 409 e mantém seu rascunho aberto. Revise o papel atual antes de aplicar suas mudanças de novo. Clientes de API podem enviar a `version` do catálogo como `expected_version` em PATCH. Consoles abertos atualizam permissões e contagens de detentores após mudanças de papel e vínculo.

Busque na matriz e no editor por nome ou ID de permissão. Selecione **Só concedidas**
no editor para ver quais permissões o papel concede e em qual escopo.

- **Só Owner e Admin os definem e dão.** Criar, mudar, excluir e
  atribuir um papel personalizado leva `roles:manage`, e um papel personalizado
  nunca pode deter
  `roles:manage`, `members:manage` ou `org:delete`, então administrar papéis e
  pessoas fica com Owner e Admin.
- **Nunca mais que a pessoa que o define.** O papel, antes e depois de uma
  mudança,
  precisa ser um que o editor [supera estritamente](#who-may-hand-out-which-role). Um
  Admin define papéis abaixo de Admin; ninguém define o próprio nível.
- **Pessoalmente.** Papéis são definidos e papéis personalizados são dados por
  uma pessoa conectada
  em seu próprio nome — não por meio de uma chave de API, um cliente MCP ou sob
  personificação.
- **Uma mudança alcança todos que o detêm.** Editar um papel muda o acesso de
  todo
  detentor a partir da sua próxima requisição, e para suas chaves de API
  também, dentro das
  permissões que cada chave lista. O console mostra quantas pessoas detêm o
  papel e
  o que elas ganham ou perdem antes de você salvar. Cada mudança é auditada
  com as permissões do papel
  antes e depois.
- **Excluído só quando sem uso.** Um papel que alguém detém, um convite
  pendente oferece,
  um mapeamento de diretório ou Discord distribui, ou novas contas recebem não
  pode ser
  excluído; o banco de dados também o recusa.

A autoridade para gerenciar papéis é lida do próprio vínculo de quem pede. O
desvio de toda a implantação de um administrador da aplicação não tem acesso ao
gerenciamento de papéis
em uma organização onde seu papel não acessa.

Clientes não podem inventar permissões; um papel personalizado só recombina o
catálogo.

## Camada 3: visibilidade e concessões { #layer-3-visibility-and-grants }

Todo recurso compartilhável carrega um `owner_user_id` e uma `visibility`
(`private` | `team` | `org`). Por cima disso, `resource_grants` guarda uma
linha por
compartilhamento: um recurso, uma pessoa ou um [grupo](directory.md#groups),
um nível.

**Um agente novo é `org` a menos que seu autor diga o contrário**, e o diálogo que o cria pergunta. Um agente é uma coisa que uma empresa constrói, então a
empresa pode encontrá-lo; privado é a exceção, para aquele que alguém ainda
está elaborando. Costumava
ser a regra, o que significava que todo agente se tornava invisível e depois
compartilhado à
mão — e à segunda pessoa que fosse procurar um era dito que ele não existia. Um
rascunho não pode executar e nenhuma exposição tem acesso a ele de qualquer forma, então
o que isso decide é
quem pode vê-lo, não o que ele faz.

Os níveis ordenados a seguir se aplicam a recursos que não são agentes; veja [Perfis de agente e configuração](#agent-profiles-and-configuration) para compartilhamento de agente.

| Nível | Permite |
| --- | --- |
| `read` | ver a configuração |
| `use` | também executá-lo ou anexá-lo |
| `edit` | também mudá-lo |
| `edit_data` | também mudar quais dados a página mostra — [só páginas](#a-page-that-reads-data) |

No console isso é um diálogo, do jeito que um documento é compartilhado: o
botão **Compartilhar**
em um agente, uma skill, uma base de conhecimento ou um arquivo de contexto — a
qualquer momento
depois de ele ser feito, não só quando é criado — adiciona uma pessoa ou um
grupo em um nível, lista quem tem acesso com
o proprietário primeiro, e define **Acesso geral** — *Só pessoas com acesso* é
`private`, *Todos na organização* é `org`.

Uma concessão a um grupo dá acesso a quem quer que esteja no grupo no momento em
que o acesso é
verificado, então entrar no grupo é ganhar o acesso e sair dele é perdê-lo.
Para recursos que não são agentes, uma pessoa detendo várias concessões em uma linha — as próprias e as dos seus grupos — recebe
a maior delas. O banco de dados guarda uma concessão para exatamente um
sujeito, uma pessoa
ou um grupo, e um grupo de outra organização não dá acesso a ninguém aqui mesmo se
uma
linha nomeasse um.

A tabela é deliberadamente genérica — `resource_type` + `resource_id`, sem
chave estrangeira para o alvo — porque agentes, coleções, skills, arquivos de
contexto,
[tabelas](virtual-tables.md), fluxos de trabalho e chaves armazenadas todos
compartilham as mesmas
regras. A troca é que o banco de dados não pode excluir em cascata uma
concessão quando
seu alvo desaparece, então serviços excluem concessões ao lado do recurso.

## Como as camadas se combinam { #how-the-layers-combine }

Uma fórmula, em `app/services/access.py`:

```
effective access to one row = max(role scope, grant on that row)
```

"Concessão naquela linha" é a melhor da própria concessão da pessoa e das
concessões aos
grupos em que ela está.

!!! danger "Uma concessão amplia o que um papel permite; ela nunca o estreita"

    Compartilhar um agente com um Viewer funciona sem promovê-lo, e a
    visão de toda a organização de um Builder não é retirada pela ausência de
    uma concessão.

`resolve_access` em ordem:

```mermaid
flowchart TD
    S{"a subject in the context?"} -->|no| R1([refused])
    S -->|yes| T{"same organization<br/>as the row?"}
    T -->|no| R2([refused])
    T -->|yes| Sc{"does the role's scope<br/>reach this row?"}
    Sc -->|yes| Y([allowed — no query])
    Sc -->|no| G{"a grant on the row,<br/>at or above the level<br/>the permission needs?"}
    G -->|yes| Y2([allowed])
    G -->|no| R3([refused])
```

A tenancy é verificada antes de qualquer outra coisa, e um contexto sem
sujeito é recusado
diga seu papel o que disser.

### Trabalho que executa depois da requisição { #work-that-runs-after-the-request }

Uma verificação de lacuna de conhecimento é admitida como uma sessão conectada,
depois executada como um trabalho
para o mesmo membro. `AuthorizationService` decide ambas as perguntas a partir
de fatos
construídos por `PrincipalService` (`request_facts` / `direct_job_facts`). A
flag de administrador da aplicação da conta
é registrada de qualquer forma; só uma credencial de requisição ao vivo pode
transformá-la
em um desvio. A requisição, portanto, pré-verifica a autoridade do trabalho
antes de ela
enfileirar qualquer coisa, e cada lote do worker pergunta de novo com o vínculo
atual.

### Uma superfície sem ninguém na frente dela { #a-surface-with-nobody-in-front-of-it }

`PrincipalService.for_public_surface` (`app/services/authz/`) responde a uma
pergunta diferente: **qual papel
um turno assume quando a pessoa não pode ser nomeada?** Um widget no site de
alguém, uma
página hospedada atrás de um link, um agente vinculado a um canal do Slack — o
visitante é
anônimo, ou uma conta de chat sem usuário da plataforma atrás dela, e uma
execução ainda precisa de
um sujeito, porque o papel é o que resolve aquilo a que o agente pode ter acesso.

A resposta é **quem quer que tenha publicado a superfície**, e a alternativa de
contingência (fallback) é a parte que vale
conhecer: `viewer` quando essa pessoa não é mais membro, `viewer` quando sua
conta foi desativada, e `viewer` quando nenhum publicador foi registrado de
forma alguma. Uma
saída não deve *ampliar* silenciosamente aquilo a que uma superfície pública tem acesso,
e um widget no
site de um cliente sobrevive à pessoa que o colou.

A desativação conta porque a linha do vínculo sobrevive a ela. Ser desativado é
recusado em todo caminho pelo qual uma pessoa entra, então um papel lido só do
vínculo
deixava o widget, a página hospedada e o vínculo de canal de um Owner
desativado respondendo
com autoridade total — uma conta que não pode entrar, ainda gastando o
orçamento da organização. É uma leitura com junção (`member_repo.get_active`)
em vez de
duas, porque é respondida em todo turno que uma superfície pública assume.

Um bot do WhatsApp com sua [linha pública](channels.md#whatsapp-public-line)
ligada é a
exceção a "uma execução precisa do papel de um membro". Um estranho ali executa
**como o agente**:
a execução não tem papel algum, e aquilo a que ela pode ter acesso são as concessões
carregadas na
spec publicada do agente, nada que um membro tenha. O fallback do publicador
ainda é
registrado na execução, e a execução é marcada como atuando como o agente, para
que seja
distinguível depois.

Quem **pediu** é carregado separadamente — `channel_identity_id`, a conta de
chat que
falou. Fundir os dois faria uma execução de canal reivindicar a autoridade de
quem enviou, que
é exatamente o que um remetente não vinculado não tem.

Uma função em vez de uma por superfície, desde #640: ela foi escrita duas
vezes, contra
`agent_embeds.owner_user_id` e `agent_exposures.created_by_user_id`, e duas
cópias de uma decisão de autorização é uma que é corrigida uma vez.

### Listagens { #listings }

`visible_resource_ids` responde à mesma pergunta para uma lista, e tem uma
armadilha que
vale conhecer: ela retorna `None` quando o papel já tem acesso a tudo ("nenhuma
filtragem necessária") e uma **lista vazia** para um contexto sem sujeito.
Esses são
opostos, então confundi-los ampliaria uma listagem para toda a organização
exatamente no momento em que ela deveria ser restringida para nada.

`accessible_ids` é a contrapartida em lote de `resolve_access`: dada uma página
de
linhas já carregadas, ela retorna o subconjunto sobre o qual quem chama pode
exercer uma permissão, aplicando a mesma regra `max(role scope, grant)` por
linha, mas lendo toda
concessão em uma busca em vez de uma por linha (e nenhuma de forma alguma
quando o papel
tem acesso a tudo).

`accessible_ids` é o que preenche as flags de capacidade por linha de uma
listagem -
`AgentRead.can_run`, o piso para oferecer "novo gatilho" em um card,
`AgentRead.can_edit`, que o console lê para os controles de edição da página
do agente, testar um rascunho e parar uma execução de avaliação, e
`AgentRead.can_publish`,
para publicar — então um Viewer a quem foi concedido executar em um agente vê o
controle ali e
em nenhum outro lugar.

Um contexto sem sujeito, e uma entrada vazia, ambos resolvem para o conjunto
vazio
antes de qualquer consulta.

Listagens de contexto, skill e cofre carregam `can_edit` para cada recurso. O
console
usa esse acesso efetivo para edição, exclusão e compartilhamento, e para
rotacionar uma
chave. Um Viewer com uma concessão de edição recebe esses controles; um Builder
com só acesso de leitura
ao recurso privado de outra pessoa não recebe. A criação de coleção ainda
usa a permissão do papel. O servidor verifica o acesso de novo em toda escrita.

O cofre lista chaves visíveis mesmo quando quem chama não tem `members:view`.
Nesse caso, os IDs de proprietário e criador, endereços de e-mail e avatar do
criador
são todos `null`. A mesma regra se aplica a chaves de API com escopos limitados.

Histórico de versões, overrides de promoção, conjuntos de avaliação, workspaces e
listas de compartilhamento também exigem `members:view` para mostrar endereços
de e-mail de membros.
Sem ela, o histórico mantém os motivos das promoções e a
confirmação de compartilhamento lista destinatários por ID de conta. Pedidos
de compartilhamento omitem nomes de quem pede e endereços de destinatários.

As listagens de agentes, skills e kb também aceitam `?shared_with_me=true`: só
linhas
deliberadamente compartilhadas com quem chama — visíveis à organização ou
explicitamente concedidas, e
nunca as próprias. O estreitamento se aplica qualquer que seja o escopo do
papel, o que precisa de
um cuidado: um papel que tem acesso a tudo nunca busca suas concessões para uma
listagem simples, então o filtro as busca mesmo assim — sem isso, o
"compartilhado
comigo" de um Builder degeneraria em "toda a organização menos as minhas".
Para kb, ele
também exclui linhas pessoais (de quem chama por construção) e linhas de
escopo de app
(da implantação — nunca compartilhadas *com* ninguém).

### Execuções de fluxo de trabalho { #workflow-runs }

Uma execução não tem visibilidade própria: ela herda a do seu fluxo de
trabalho. Iniciar uma
leva `workflows:run` no fluxo de trabalho, e uma execução `test` do rascunho
não publicado
leva `workflows:edit` também. Ler uma execução e seus eventos leva
`workflows:view`, e a lista sem filtro mostra execuções dos fluxos de trabalho
que quem chama
pode ver — os próprios, os visíveis à organização e os compartilhados com ele.
Uma execução
que quem chama não pode ver responde exatamente como uma execução que não
existe.

**Cancelar é mais estreito que iniciar.** A pessoa que iniciou uma execução
pode
cancelá-la enquanto ainda puder executar o fluxo de trabalho, e qualquer um que
possa editar o
fluxo de trabalho pode cancelar qualquer uma de suas execuções. Um Member que
pode executar um fluxo de trabalho visível à organização
pode parar suas próprias execuções, não as de um colega; ver a execução sem
nenhum dos direitos é recusado com `403`. Tentar de novo uma execução cancelada
leva o mesmo direito,
então uma execução que alguém parou não é iniciada de novo por um membro que
não poderia pará-la.

**Uma execução atua como a pessoa que a iniciou, verificada de novo em cada
nó.** Um
nó pode ser despachado dias depois de a execução começar, então cada despacho
exige que a
conta ainda esteja ativa, ainda seja membro da organização — um administrador
da aplicação
incluído, como em toda requisição — e ainda tenha permissão `workflows:run` no
fluxo de trabalho, e `workflows:edit` também para uma execução `test`. Quando
qualquer uma dessas coisas tiver
mudado, a execução
falha com `PRINCIPAL_REVOKED` antes de o manipulador do nó executar. Uma execução
precisa de uma
pessoa como quem atuar, então um contexto sem sujeito não pode iniciar uma.

## Uma página que lê dados { #a-page-that-reads-data }

Uma [página publicada vinculada a dados de tabela](artifacts.md#live-data) é o
único lugar onde uma
pessoa lê uma tabela **sob a autoridade de outra pessoa**. Todo leitor recebe
os registros da página por meio das consultas da página, lidos com o acesso do
**proprietário** da página, qualquer que seja seu próprio papel ou concessões
na tabela. Então as camadas acima
decidem quem pode abrir a página, e um conjunto adicional de regras decide quem
pode ampliar isso.

**O acesso do proprietário respalda todo carregamento.** O proprietário da
página precisa ser um membro ativo e
deter `read` em toda tabela a que as consultas têm acesso, em todo atendimento;
caso contrário, os dados estão
`unavailable` (`creator_gone`, `creator_lost_access`). A pessoa que publica é
mantida
lendo toda tabela também, na publicação, então ninguém vincula o que não pode
ler.

**O consentimento o compartilha.** A concordância do proprietário em
compartilhar os dados de uma versão é por
versão, dada como si mesmo (não sob personificação, não por meio de uma chave
de API, nunca por uma
ferramenta de agente), e armazenada com o vínculo do proprietário. Um Owner ou
Admin — `artifacts:edit`
em escopo `ALL` — pode confirmar pelo proprietário, auditado como tal. Uma
concessão para editar
a página não é suficiente. Qualquer editor pode retirá-lo, já que retirar só
estreita; ele também rebaixa
toda concessão `edit_data` na página para `edit`.

**`edit_data`** é uma concessão separada para Apps. O menu de compartilhamento
oferece Ver, Comentar
e Editar. Concessões de dados existentes continuam a autorizar mudanças em
consultas na
republicação. A API exige confirmação pelo proprietário, um Owner ou um Admin.
Qualquer um com acesso de edição pode rebaixar a concessão. Confira
`grant_level` para esta permissão.
Um papel sozinho nunca a fornece.

**A propriedade é mudada, nunca reivindicada.** O proprietário, ou um Owner ou
Admin para qualquer
página, a entrega a um membro ativo como si mesmo; uma concessão para editar
não o permite.
A troca anula todo consentimento, derruba concessões `edit_data` para `edit` e
desliga o consentimento automático. Assumir uma página sem proprietário
tornando-a privada é o mesmo ato e a mesma regra.

**Ampliar é protegido.** Na frente das rotas genéricas de compartilhamento fica
uma barreira para páginas que leem
dados: uma visibilidade mais ampla, uma nova concessão ou um nível mais alto é
decisão do proprietário, ou de um Owner
ou Admin por ele, uma vez que os dados estejam confirmados. Qualquer outra
pessoa com `edit` recebe um
[pedido](artifacts.md#share-requests) no lugar de uma recusa. Estreitar é
aberto a todo
editor, e uma página que não lê dados mantém as regras genéricas.
Administradores atuam diretamente em
vez de registrar um pedido. As três permissões que uma página usa são
`artifacts:view`,
`artifacts:edit` e, para tabelas, `tables:view`; Owner, Admin, Builder e
Operator detêm
a primeira e a última em escopo `ALL`, e é por isso que fazem parte do público
de toda página.

## Onde as barreiras vão { #where-the-gates-go }

!!! danger "`require(...)` pertence a rotas de coleção, não a rotas por recurso"

    Listar, criar e ler um catálogo carregam uma barreira de papel. Qualquer
    coisa atuando em
    *um* agente, skill ou coleção não deve carregar.

    Uma barreira de papel não pode ver as concessões em uma linha, então ela
    recusaria um Viewer
    detendo uma concessão explícita `edit` antes que `resolve_access` algum dia
    ampliasse seu
    acesso — o que contradiz "uma concessão amplia o que um papel permite".
    Rotas por recurso entregam a decisão a um serviço que chama `resolve_access`.

    `tests/api/test_platform_routes.py` impõe ambas as metades.

Há um terceiro posicionamento, para uma rota cujo **parâmetro** decide a
pergunta.

`GET /stats/usage` e `GET /ratings/summary` servem dois perguntadores atrás de
um caminho.
`scope=org` lê as linhas de todos e exige `runs:view`; `scope=own` lê só
as próprias de quem chama e não exige nada além de um vínculo conectado.

Um `require(runs:view)` em nível de rota recusaria o `scope=own` de um membro
antes que o
parâmetro fosse lido. Então a rota não carrega barreira e `StatsService` toma a
decisão — o mesmo princípio das rotas por recurso, de que a camada que pode
ver
o fato decisivo decide, onde o fato é o parâmetro de escopo em vez de uma
concessão
em uma linha.

A varredura de rotas reconhece tal serviço do mesmo jeito que reconhece os
cientes de concessão, e
`tests/api/test_platform_routes.py::TestStatsScopeIsDecidedInTheService` prova
as
recusas.

!!! warning "`?group_by=user` responde com nomes, e-mails e quanto as execuções de cada pessoa custaram"

    É a mesma regra de escopo e nenhuma permissão adicional: `runs:view` é o que
    a revela, o que significa que **builder e operator a veem** bem como owner e
    admin.

    Essa é uma decisão deliberada em vez de um descuido. O card do painel
    carregando
    essas linhas diz isso na própria cópia, porque uma permissão mais ampla do
    que seus
    sujeitos esperam só é defensável se eles puderem descobrir isso. Uma
    resposta mais estreita
    seria uma permissão própria, não uma rota mais silenciosa.

### Um agente de sistema é uma configuração da organização { #system-agents }

Um [agente de sistema](concepts.md#system-agents) — um juiz, um gerador de
casos, um redator
ou classificador de lacunas, o assistente de autoria — avalia, redige ou propõe
para
todos que usam o que ele serve. Então mudar um leva `org:settings` por cima de
`agents:edit` ou `agents:publish` na linha: seu rascunho, uma importação YAML,
uma
publicação, uma restauração, arquivá-lo ou excluí-lo, seus ambientes. Um
Builder, caso contrário,
teria acesso aos semeados por meio de sua visibilidade em toda a organização.
Ler, executar e criar um mantêm suas permissões usuais; um juiz que um
Builder faz para um conjunto de dados publica de imediato, e mudanças
posteriores precisam de um
administrador.

A verificação está em `AgentRegistryService.get`, então todo caminho de escrita
a detém, e
`can_edit`/`can_publish` leem falso para quem chama sem ela.

## Delegação não é uma fronteira de privilégio { #delegation-is-not-a-privilege-boundary }

Um agente pode [delegar a outro agente](concepts.md#delegate-vs-inline-specialist),
e o modelo de autorização para isso é o que coleções e conexões MCP
já seguem: **a referência é verificada uma vez, quando o pai é publicado, e
o delegado então executa para todos que podem executar o pai.**

Concretamente, publicar um agente que referencia um delegado exige que quem publica
detenha `AGENTS_RUN` na linha desse delegado — por meio de `resolve_access`,
então uma concessão explícita
conta e um Viewer com quem um agente foi compartilhado pode fixá-lo. Em tempo
de execução, nada
é verificado novamente: a delegação atua como o mesmo usuário, na mesma organização,
nas
próprias capacidades publicadas do delegado.

Isso é deliberado, e a alternativa é pior. Reverificar por quem chama faria
um agente publicado funcionar para um colega e não para outro, na mesma versão,
com a diferença visível em lugar nenhum — e significaria que a resposta de um
agente de suporte
dependia de quais de seus delegados o *perguntador* por acaso tinha recebido.
Emprestar um delegado é emprestar o que você detém, exatamente como vincular
uma coleção é.

!!! note "Uma recusa se lê 'Agent not found'"

    Uma linha faltante, a linha de outra organização, e uma linha que este
    publicador não pode executar
    são reportadas identicamente e de propósito. Uma recusa que as distinguisse
    mapearia os agentes privados da organização um palpite de cada vez.

    A *versão* fixada é verificada quanto a pertencer ao agente nomeado, não
    meramente
    existir: um id de versão de outro agente é uma leitura entre tenants
    vestindo um
    UUID de aparência válida.

Um especialista inline recebe as mesmas verificações que os próprios vínculos
do pai recebem — escopos de capacidade,
propriedade de segredo, acesso a coleção, [acesso a skill](skills.md#access), e
seu perfil de modelo se ele indicar um — cada uma reportada com o nome do
especialista para que um
formulário do Builder possa apontar para a entrada certa. Um especialista é o
lugar tentador para
contrabandear uma coleção que ninguém compartilhou, precisamente porque
ninguém pensa nele como um
agente.

O toggle de toda a implantação é separado, e é um escopo de capacidade em
vez de uma
permissão: `agents:delegate`. Ele responde "agentes podem chamar agentes nesta
implantação de forma alguma", o que nenhuma verificação por linha pode. Veja
[Escopos](reference/capabilities.md#scopes).

## Contextos sem sujeito { #contexts-with-no-subject }

`AuthContext.user_id` é opcional, e isso é uma afirmação em vez de uma
conveniência. Toda execução nesta plataforma tem um sujeito: orçamentos,
concessões, a trilha de auditoria e a trava de aprovação todos se associam a
um.

- `AuthContext.anonymous()` é o único construtor para tal contexto, então "de
  onde
  pode vir um contexto sem sujeito" é um `grep` em vez de uma auditoria.
- Seu papel é a string `"anonymous"`, deliberadamente não um membro de
  `OrgRoleName` e não uma chave de `ROLE_PERMS`, então ele nunca pode pegar
  permissões de uma edição posterior a qualquer um dos dois.
- `.permissions` retorna `{}` quando não há sujeito — verificado no sujeito
  em vez de na string do papel, porque um contexto sem sujeito construído com
  `"owner"` teria acesso, caso contrário, a toda linha na organização.
- `.subject_id` levanta `AuthorizationError` em vez de retornar `None`: um
  caminho autenticado que chegou até aqui tem uma pessoa, e deixar a ausência
  viajar escreve uma entrada referenciando ninguém — indistinguível dos dois
  escritores
  que legitimamente fazem isso, e a essa altura a requisição já aconteceu pela
  metade. Quem chama
  sem sessão alguma lê `.user_id` e diz isso.

As superfícies abertas a pessoas que esta implantação não pode identificar não usam
esse
construtor. Uma página hospedada, um widget e um canal cada um executam o turno
sob
quem quer que o tenha *publicado* — o proprietário do embed, ou o vínculo que
colocou o agente no
bot — caindo para `viewer` quando essa pessoa saiu da organização ou
sua conta foi desativada, para que nenhum dos dois possa ampliar
silenciosamente o que uma superfície pública
acessa. O sujeito é, portanto, um real, e não é a pessoa que
digitou a mensagem.

Um remetente de canal que *vinculou* uma conta de membro executa como esse membro
— e a
mesma leitura com junção decide se ele ainda é um. A desativação deixa tanto a
linha do vínculo quanto o vínculo da conta de chat no lugar, então um papel
lido só do
vínculo mantinha um Owner desligado executando turnos do Slack como Owner. Um
remetente desativado ou que saiu é tratado como não vinculado em vez disso:
recusado em uma mensagem
direta, executado sob o vínculo em uma sala.

`AuthContext.channel_identity_id` é quem digitou, quando isso é uma conta de
chat em vez de um membro. Ele não carrega autoridade — nenhuma permissão o lê -
e
existe para que um turno de canal seja atribuível: ele é carimbado em
`agent_runs`, e
vincular aquela conta de chat depois atribui essas execuções a uma pessoa sem
reescrever como o que elas executaram. Veja
[Canais](channels.md#what-every-channel-shares).

O que tal execução tem permissão de fazer vem da **exposição** que a admitiu,
criada por alguém que tinha um papel.

Uma execução que atua como seu agente é o único caso em que o papel de nenhum
membro é lido:

- Ela detém só as concessões publicadas do agente e conexões da organização explicitamente vinculadas. Ela não pode pegar emprestadas contas pessoais nem usar o servidor MCP da plataforma, incluindo suas operações de tabela. Uma pessoa decidindo uma aprovação ainda precisa ser um membro ativo.
- Vincular um agente a um bot de linha pública precisa de `channels:manage`,
  ou um pedido que
  um detentor aprove. Um Builder que publica uma versão mais ampla de um agente
  já
  vinculado a uma linha pública não precisa de `channels:manage`; a publicação
  ainda é recusada
  quando deixaria a linha sem um teto de gastos.

## O que o frontend lê { #what-the-frontend-reads }

| Endpoint | Responde |
| --- | --- |
| `GET /me/permissions` | o papel de quem chama, `is_app_admin`, toda permissão com seu escopo, e, para a credencial de execução de um agente, `run_agent_id` |
| `GET /roles/catalog` | todo o catálogo e o que cada papel agrupa |

Ambos são **uma conveniência para a UI e nada mais**. O servidor verifica novamente
toda
permissão no endpoint que executa a ação, então um cliente que ignora
essas APIs não ganha nada.

## Resumo { #recap }

- **Três camadas, independentes.** Uma flag de superadministrador da
  implantação, um papel
  na organização, e uma concessão em uma linha. Nenhuma implica outra.
- Um papel embutido é uma **string em uma linha de vínculo**, e o que ele
  significa é
  `ROLE_PERMS` em código. Um **papel personalizado** é uma linha que a
  organização define, lida
  com o vínculo em toda requisição.
- Acesso efetivo a uma linha é `max(role scope, grant)`. **Uma concessão
  amplia; ela
  nunca estreita.**
- `require(...)` vai em rotas de **coleção**. Qualquer coisa atuando em uma
  linha entrega
  a decisão a um serviço que chama `resolve_access`.
- Uma página que lê dados de tabela é lida com o acesso do seu **proprietário**
  e compartilhada só pelo
  consentimento do proprietário; ampliá-la é do proprietário, e qualquer outra
  pessoa registra um pedido.
- Uma superfície sem ninguém na frente dela executa como **quem quer que a tenha
  publicado**, caindo
  para `viewer` quando essa pessoa saiu ou foi desativada.

## Referência { #reference }

[Catálogo de permissões (`Perm`, `Scope`, `AuthContext`)](reference/permissions.md)

A administração da instalação por meio de MCP exige a flag viva de administrador da aplicação e um escopo OAuth `deployment:admin` aprovado separadamente. Não é um `Perm`, permissão de papel nem preset. A administração da organização sozinha não pode concedê-lo. Só um cliente externo explicitamente autorizado o recebe; agentes internos, rotinas e chaves de API comuns nunca o herdam. Reautorize conexões existentes para aderir. Veja [administração por MCP](mcp.md#administration-through-mcp).

## Perfis de agente e configuração { #agent-profiles-and-configuration }

`agents:view` descobre um agente e seus metadados públicos de chat. Ele não lê instruções, specs de rascunho, vínculos de ferramenta, exportações nem histórico de versões. `GET /agents/{id}/card` retorna o nome, descrição, avatar, inícios publicados e flags de acesso específicas de quem chama. O console monta o Builder só quando o acesso à configuração é permitido; outros leitores veem o perfil público e, quando permitido, uma ação Abrir no chat.

As listas de canal e widget (`GET /agents/{id}/exposures` e `GET /agents/{id}/embeds`) mostram a leitores de descoberta só a plataforma de canal ou o tipo de widget e se cada publicação está ativa. Identidades de bot, prompts, ferramentas, configurações de observação, chaves de widget e contexto exigem acesso à configuração. Só leitores de configuração podem listar publicações de agentes arquivados.

`agents:configuration` lê a configuração armazenada. Proprietários, administradores e builders o detêm em `ALL`; outros papéis embutidos o detêm em `OWN`. A concessão só de agente `use_only` dá descoberta e chat sem configuração. Concessões `read` existentes leem configuração, `use` também permite chat, e `edit` também permite mudanças. Concessões diretas e de grupo se combinam: `read` mais `use_only` mantém ambas as ações. O diálogo de compartilhamento usa por padrão, para novos compartilhamentos de agente, Pode usar (`use_only`); Pode ver configuração usa `use`. Compartilhamentos existentes só de leitura permanecem explicitamente rotulados.

Rotas de configuração verificam novamente a autoridade no serviço, incluindo exportações, versões, alcance de conhecimento, inspeção de vínculos e detalhes de compartilhamento. Agentes arquivados estão ausentes de perfis públicos, resultados de descoberta e facetas, a menos que quem chama possa ler sua configuração. Um seletor de menção no chat expõe só identidades públicas de agente e conversas independentemente acessíveis a um leitor só de chat. A listagem mantém ids de recurso de interação pública necessários para prévias de browser/desktop, consentimento de trabalho local e controles de chat, sem expor parâmetros de vínculo.

Concessões existentes mantêm seu significado. Mude um compartilhamento `use` de agente existente para `use_only` quando o destinatário deva só conversar. Chaves de API existentes não adquirem `agents:configuration` automaticamente; clientes de configuração precisam desse escopo dentro da autoridade atual do emissor, enquanto clientes de descoberta usam o endpoint de card. A migração `0393_agent_use_only_grants.py` adiciona o novo nível sem reescrever linhas. Seu downgrade recusa enquanto concessões `use_only` existirem: um operador precisa substituí-las ou revogá-las explicitamente, porque níveis mais antigos não podem preservar autoridade só de chat.

Manifestos de execução mantêm tempos de requisição, uso e nomes de ferramentas chamadas. Leitores sem acesso à configuração não recebem prompts, schemas de ferramenta nem contexto bruto do modelo.
