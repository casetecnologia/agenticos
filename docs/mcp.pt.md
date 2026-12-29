---
source_sha: "6f1c1db1925f"
---

# MCP — as ferramentas que ninguém aqui precisa escrever { #mcp-the-tools-nobody-here-has-to-write }

Os servidores do [Model Context Protocol](https://modelcontextprotocol.io) são a
resposta desta plataforma a "você não consegue escrever um conector para tudo".

Uma organização aponta para um servidor, as ferramentas dele aparecem no Builder
(construtor) e nenhum código muda do nosso lado.

Tudo no [catálogo de capacidades](reference/capabilities.md) é código que
escrevemos e mantemos com 100% de cobertura. Tudo aqui é uma URL que alguém colou.

!!! info "Os dois não são alternativas"

    Uma **capacidade (capability)** é o formato certo para algo que a plataforma
    precisa garantir — uma barreira de orçamento, uma sandbox, uma recuperação
    (busca) que cita suas fontes.

    O **MCP** é o formato certo para as dezenas de produtos SaaS que uma empresa
    por acaso usa, em que a garantia que importa é só "as ferramentas são as que
    o fornecedor publicou".

## Uma conexão { #a-connection }

Uma linha apontando para um servidor remoto. O transporte — HTTP em fluxo
(streamable HTTP) ou eventos enviados pelo servidor (server-sent events) — é
inferido a partir da URL, de modo que um servidor só SSE, como o Atlassian,
funciona ao lado de um de HTTP em fluxo sem nada para configurar.

|  |  |
| --- | --- |
| `name` | Também o prefixo da ferramenta. Veja [Colisões de nomes](#name-collisions) |
| `url` | Validada contra SSRF antes de fazermos qualquer requisição a ela |
| `auth_token` | Selado no [cofre (vault)](secrets.md), nunca devolvido por nenhum endpoint |
| `allowed_tools` | Uma lista de permissões, ou nulo para "tudo o que o servidor oferece". Um vínculo estreita dentro dela — veja abaixo |
| `is_enabled` | Desligado sem perder a credencial |
| `include_instructions` | Enviar as instruções `initialize` do próprio servidor ao modelo. Elas vão como informação, com autoridade `none`, nunca como instruções ([autoridade de instruções](security.md#instruction-authority)). Uma [chamada de voz](voice.md#what-a-call-can-use) as deixa de fora. Desligado por padrão — são o texto do operador do servidor — e ligado na caixa de diálogo Editar da conexão |
| `mcp_apps` | Mostrar a página com que uma ferramenta vem ([MCP Apps](#pages-a-tool-comes-with)) abaixo da resposta no chat web e deixá-la chamar as ferramentas deste servidor. Desligado por padrão — a página é código do operador do servidor — e ligado na caixa de diálogo Editar da conexão |
| `last_status` | O que a última sondagem encontrou, e quando |

!!! warning "Um endereço a que esta implantação não deve ter acesso é recusado, e a recusa diz isso"

    Uma URL que resolve para um endereço de loopback, privado, link-local ou
    CGNAT compartilhado, uma que não resolve de forma alguma, uma que carrega
    credenciais no seu userinfo, uma num esquema diferente de `http`/`https`,
    ou uma que é simplesmente malformada, volta como um **400** referenciando `url`
    como o campo com problema — na criação, na edição e ao iniciar um fluxo
    OAuth, seja pessoal ou de toda a organização.

    O que ela referencia além disso é o **host**, nunca a URL: uma URL carrega uma
    chave na sua query string, e a frase que explica a recusa é uma escrita
    neste repositório, e não o que quer que o analisador de URL tivesse a dizer
    sobre o texto que você enviou.

    Antes era um 500 sem detalhes e um traceback no registro, o que parece
    a plataforma quebrando, e não como um endereço a corrigir
    ([#861](https://github.com/vstorm-co/agenticos/issues/861)) — hospedar na
    própria infraestrutura e colar uma URL `localhost` é o caso comum, não o
    exótico.

    Um operador pode deixar uma conexão ter acesso a um servidor na própria rede da
    implantação, como um serviço do compose ou um servidor numa VPN ou tailnet.
    Para fazer isso, liste o host dele em
    [`OUTBOUND_PRIVATE_ALLOWLIST`](configuration.md#project-settings): um host
    exato, um sufixo com um ponto inicial, como `.corp.example` (que não
    corresponde ao próprio `corp.example`), um endereço IP ou um intervalo CIDR
    como `10.1.2.0/24`. A configuração também cobre etapas HTTP de fluxo de
    trabalho (workflow), conectores e A2A.
    `MCP_ALLOWED_HOSTS` aceita as mesmas formas, mas só tem acesso ao MCP, então
    use-a quando nada mais pode ter acesso ao host. Um host listado pode resolver
    para um endereço privado, mas respostas de loopback, link-local e metadados
    são recusadas, e um nome listado que ainda não resolve pode mesmo assim ser
    salvo. A URL ainda precisa de `http` ou `https`.

    As pessoas também podem entrar num servidor listado com OAuth. Um servidor
    assim muitas vezes roda o próprio login, de modo que suas requisições de
    descoberta, registro de cliente e token podem ter acesso aos hosts listados, e
    nenhum outro endereço privado. Cada requisição continua fixada no endereço
    em que foi conferida, e um nome listado que responde um endereço de
    loopback, link-local ou de metadados de nuvem é recusado. A lista se aplica
    só a uma cadeia que começa num host listado: o login de um servidor público
    nunca tem acesso a um host listado, mesmo quando seus metadados referenciam um.

    Toda conta na implantação pode então ter acesso a toda porta naquele host. Então
    liste só um servidor que confere um token, e nunca `localhost` ou um serviço
    desta stack, como `app`, `db` ou `redis`. A lista é lida quando uma
    conexão é salva e a cada login e renovação de token. Remover um host não
    desconecta uma conexão salva, mas uma conexão OAuth com ele para de renovar
    seu token.

    Um servidor que fala só stdio não pode ser conectado, porque uma conexão
    é uma URL. Rode uma ponte de stdio para HTTP em fluxo na rede privada,
    liste o host da ponte e conecte-se a ela. A ponte precisa conferir um token
    ela mesma, já que toda conta pode acessá-la.

### Pessoal ou de toda a organização { #personal-or-organization-wide }

Dois tipos, e a diferença é o ponto. A caixa de diálogo de conexão pergunta isso
como uma escolha em palavras simples: **One shared account** (Uma conta
compartilhada) — configurada uma vez, geralmente por um administrador com uma
conta de serviço, e usada por todo agente — ou **My own account** (Minha própria
conta), usada por você e por agentes configurados para agir como cada pessoa. Um
servidor do catálogo em que as pessoas entram (Notion, Linear, Gmail) recomenda
a própria conta de cada pessoa; um que aceita uma chave recomenda a compartilhada.

**Pessoal** (servidores MCP → Você) tem escopo de um membro e é acessada pelo
próprio assistente dele, e por um agente vinculado à própria conta de cada pessoa
quando ela é quem está falando com ele.

Sua credencial é selada para o _membro_, não para uma organização — uma conexão
pessoal não tem nenhuma, e seu proprietário pode pertencer a várias, de modo que
vinculá-la à que estivesse ativa quando ele a adicionou tornaria o token ilegível
no momento em que ele trocasse.

**Organização** tem escopo da organização, é controlada por `mcp:manage`, e é o
único tipo que a especificação (spec) de um agente publicado pode nomear _por id_.

Um servidor da organização pode pertencer a um departamento. Em **Who can use it** (Quem pode usá-lo), a caixa de diálogo de conexão oferece **Everyone** (Todos), o
padrão, ou **Some people** (Algumas pessoas), encontradas digitando; o servidor é
então privado e compartilhado com cada uma delas em `use`. Elas e quem o conectou
o veem e o vinculam; proprietários (Owner) e administradores (Admin) veem todo
servidor. Seu botão **Who can use it** muda isso depois. Um agente já vinculado a
ele continua funcionando para todos que podem executar o agente: a escolha decide
quem pode escolher o servidor, não quem é respondido por meio dele, de modo que o
Builder o marca em
[de onde vem o conhecimento de um agente](departments.md#where-an-agents-knowledge-comes-from).

Um agente publicado que tivesse acesso a ferramentas diferentes dependendo da sessão de
quem o construiu não poderia ser revisado nem analisado, que é todo o motivo da
restrição. Uma conexão pessoal ainda tem acesso a um agente, de uma maneira: um vínculo
com a [própria conta de cada pessoa](#whose-account-a-binding-speaks-through)
referencia o serviço, e quem está falando com o agente fornece sua própria conexão
com ele.

```
GET  /api/v1/me/mcp-connections     personal
GET  /api/v1/mcp-connections        organization, requires mcp:manage; each server
                                    narrowed to groups only for them
GET  /api/v1/workflows/{id}/mcp-connections   the servers a step of this workflow may
                                    bind - for whoever may edit it (role or grant); name,
                                    tools, no URL or credential
POST /api/v1/mcp-connections/{id}/test   probe it, list its tools, store the status
GET  /api/v1/mcp-connections/{id}/sharing   who it is narrowed to, and the same
                                            grant routes as an agent's
```

### Dois nomes, e eles respondem a perguntas diferentes { #two-names-and-they-answer-different-questions }

Uma conexão carrega um **nome** e um **prefixo de ferramenta**, e só o segundo é
restrito. O prefixo são letras minúsculas, dígitos e hífens, único entre os
servidores da organização, porque é isso que um nome de ferramenta pode carregar
e o que o modelo lê antes de chamar uma. O nome é texto livre, opcional, e é o
que uma pessoa vê.

A distinção ganha seu lugar no momento em que uma organização conecta um serviço
duas vezes. Duas contas do Notion têm de ser `notion` e `notion-2`, e nenhuma diz
qual workspace (espaço de trabalho) cada uma acessa; `Marketing workspace` e
`Engineering handbook` dizem.

!!! info "O prefixo nunca desaparece"

    Onde quer que um nome seja mostrado, o prefixo é mostrado ao lado dele. As
    chamadas de ferramenta de uma execução (run) são registradas sob o prefixo,
    de modo que um nome que o substituísse deixaria "por que isto chamou
    `notion-2_search`" sem resposta a partir da página que referencia a conta. Limpe
    o nome e a conexão volta a ser lida pelo seu prefixo, que é o que ela fazia
    antes de você definir um.

Uma spec referencia conexões da organização em `mcp_servers`, uma entrada por vínculo.
Excluir uma conexão que um agente ainda referencia perde esse servidor para o agente,
não a execução.

### Quais ferramentas, e quem decide { #which-tools-and-who-decides }

Duas listas de permissões, e nenhuma prevalece sobre a outra.

**Na conexão**, `allowed_tools` é a decisão de um administrador para todos os
vinculados a ela — as ferramentas que esta organização está disposta a acessar
naquele servidor, de qualquer forma. **No vínculo**, ela estreita dentro disso,
por agente. Assim, um servidor pode atender a um agente só de leitura e a um de
edição sem conectá-lo duas vezes.

Elas se cruzam em tempo de execução. Um agente não pode ter acesso a uma ferramenta
que a conexão exclui, inclusive uma excluída depois que o agente foi publicado —
o vínculo perde essa ferramenta, em vez de o agente perder o servidor. Nulo em
qualquer um dos lados significa nenhum estreitamento dali, de modo que um vínculo
que não referencia nada recebe o que quer que a conexão permita, que é o que todo
vínculo fazia antes de isto existir.

Assim, o nulo de um vínculo também aceita toda ferramenta que o servidor ganhar
depois. No Builder, **Add tools the server gains later** (Adicionar ferramentas
que o servidor ganhar depois) diz qual um vínculo é: ligado, ele é nulo; desligado,
ele lista as ferramentas de hoje e uma ferramenta adicionada depois fica de fora.
Marcar de volta toda ferramenta depois de estreitar dá a lista de hoje, nunca
nulo, e o toggle liga só com toda ferramenta marcada — um vínculo não pode
dizer "estas, e o que quer que venha".

O Builder lista as ferramentas de um servidor a partir da sua **última sondagem
bem-sucedida**, registrada na conexão. Sondar disca para um terceiro e é controlado
por `connections:manage`; um autor de agente detém `agents:edit` e precisa da lista
para escolher, de modo que a lista é lida, e não buscada.

Uma conexão que nada sondou ainda não tem catálogo a oferecer, e o seletor diz
isso e aponta para a página de servidores, que é onde uma conexão é conferida.
Um vínculo que já referencia ferramentas mostra essas, de modo que aquilo a que ele
está vinculado continua visível e ainda pode ser restringido.

Com [Tool search](reference/capabilities.md#tool-search), ferramentas MCP elegíveis
ficam ocultas até o agente procurá-las. Suas configurações deixam você adiar
ferramentas MCP, ferramentas de capacidade ou ambas, e manter namespaces de
servidor selecionados ou ferramentas individuais visíveis desde a primeira
requisição. Essas exclusões mudam quando o esquema de uma ferramenta é mostrado;
as listas de permissões da conexão e do vínculo ainda decidem se ela está disponível.

Novos modelos AgenticOS e Architect também adiam ferramentas de capacidade, mantendo
ferramentas de perguntas e de sandbox visíveis imediatamente, e usam busca BM25 local
com até cinco resultados. Agentes publicados existentes mantêm sua configuração;
atualize suas configurações de Tool search para adotar esses padrões. A Tool search
não remove instruções nem histórico de conversa, e os totais de tokens de entrada
somam toda requisição ao modelo.

A disponibilidade do navegador segue adicionalmente o estado ao vivo das abas:
abrir, ler e listar abas continuam disponíveis para iniciar ou restaurar uma sessão.
Fechar ou trocar precisa de uma aba aberta; ações de página precisam de uma aba
ativa. A busca não pode revelar uma ação que não está disponível no estado atual.
Mudanças de disponibilidade podem afetar o cache de prompt do provedor, de modo que
menos esquemas de ferramenta, sozinhos, não estabelecem custo menor.

### Quais chamadas esperam por uma pessoa { #which-calls-wait-for-a-person }

Para um servidor externo, `approval: none` deixa as chamadas rodarem, `writes`
pergunta antes de ferramentas sem `readOnlyHint: true`, e `all` também pergunta
antes de leituras. O servidor fornece essa dica; use `all` quando você não confiar
na classificação dele. Um cliente MCP externo, como o Claude Code, aplica suas
próprias configurações de confirmação. O próprio servidor do AgenticOS marca
`destructiveHint: true` em toda chamada que sempre pergunta a uma pessoa dentro do
AgenticOS, em toda escrita de tarefa ou registro de tabela que possa iniciar trabalho
de agente, e em toda exclusão, descarte, encerramento ou publicação, e suas
instruções dizem ao cliente para confirmar essas com sua pessoa primeiro.

Um vínculo que não declara `approval` pergunta antes de escritas. O Builder escreve
`writes` para um servidor que ele vincula, e uma spec versão 16 que deixa a chave de
fora a lê como `writes`. Uma spec salva na versão 15 ou anterior mantém `none` para
um vínculo que não declarou nada, de modo que um agente armazenado roda como rodava.
No Builder, um cartão de servidor mostra **Changes run unasked** (Mudanças rodam sem
perguntar) enquanto seu vínculo é `none` e uma ferramenta permitida muda algo sem
perguntar. Revise esses vínculos e escolha **Perguntar antes** (Perguntar primeiro) onde
uma mudança deve esperar por uma pessoa, ou mova todos eles com
[`agenticos cmd mcp-approvals`](commands.md#moving-mcp-bindings-to-ask-before-writes).

As versões que ele publica são registradas como publicadas pelo primeiro proprietário
da organização, com uma nota de que o comando do operador as fez.

O vínculo da plataforma impõe pelo menos `writes`. Seus padrões confiáveis deixam
leituras autorizadas, preparação de rascunho, mudanças comuns de tarefa e de registro
de tabela, bases de conhecimento vazias, projetos, conversas, Skills, arquivos de
Context e casos de conjunto de dados (dataset) rodarem sem confirmação. As escritas
ainda anunciam `readOnlyHint: false`; isto muda a aprovação, não as permissões nem os
efeitos colaterais. `prepare_solution` prepara um plano; instalá-lo com
`install_solution` ainda exige confirmação.

Escritas de tarefa ainda perguntam quando podem iniciar ou reagendar trabalho de
agente: uma tarefa ativa com um agente atribuído e uma próxima etapa Agent. Tarefas
Human, concluídas, canceladas, bloqueadas e em espera não adquirem esse piso.
Atualizações genéricas de registro do quadro de tarefas usam a mesma conferência e a
mutação ainda exige a revisão de leitura. Um upsert do quadro de tarefas pergunta, a
menos que seus valores selecionem explicitamente Person ou um status terminal/de
espera, porque ele pode recriar um registro excluído concorrentemente. Escritas comuns
de tabela não perguntam de novo só porque uma automação já aprovada as escuta.

Toda atualização de esquema, exclusão, publicação, restauração de um agente, App ou
fluxo de trabalho arquivado, mudança de versão ativa, promoção, link público de App,
liquidação da Inbox, execução ou operação paga exige uma resposta nova.
Isto inclui testes, avaliações e etapas de melhoria, ingestão/sincronização, testes
de conexão, definições de automação e execuções imediatas de rotina, ambientes de
agente, mudanças de perfil/modelo/embedding, convites e configurações
administrativas/de proatividade. No chat web, **Aprovar tudo**
fornece sua decisão para cada chamada que você pode aprovar, inclusive importações de
arquivo de projeto. Decisões de ferramenta lembradas e consentimento de rotina não
podem fazer isto. Preferências de idioma e interface só de si mesmo continuam sem
controle.

No Builder, use o escudo de cada ferramenta ou o controle de grupo para exigir
aprovação para uma operação livre por padrão. `tool_approval`, indexado pelo nome
original da ferramenta do servidor, mantém essas escolhas: `required` pergunta e
`never` dispensa o controle comum do vínculo. Um vínculo definido como `all` pergunta
para toda operação que, de outro modo, seria padrão, inclusive leituras; pisos de
execução obrigatórios e condicionais ainda vencem `never`. Um grupo misto mostra
**Per tool** (Por ferramenta). Ferramentas recém-descobertas seguem a política do
vínculo; escritas desconhecidas da plataforma perguntam conservadoramente até serem
explicitamente classificadas.

Essas regras também se aplicam a execuções de canal e ações de rotina. Elas não
concedem uma identidade vinculada, uma conexão, acesso a recurso ou escopos OAuth
mais amplos. Só o catálogo confiável no processo da plataforma fornece exceções
livres por padrão; um servidor remoto não pode obtê-las anunciando metadados
correspondentes.

### Quem vê as chamadas de uma ferramenta { #who-sees-a-tools-calls }

A ferramenta de um servidor pode devolver o que o agente precisa e as pessoas que o
usam não deveriam ler. Seu vínculo oculta essas chamadas do jeito que o
[**Shown in chat**](governance.md#hidden-tool-calls) de uma ferramenta de capacidade
faz. No Builder, o olho ao lado do escudo da ferramenta escolhe **Everything** (Tudo), **Name and arguments, no result** (Nome e argumentos, sem resultado) ou
**Nothing** (Nada). A spec mantém a escolha no `tool_ui_visibility` do vínculo,
indexado pelo nome que o servidor dá à ferramenta, e armazena só as ferramentas
ocultas:

```yaml
mcp_servers:
  - account: organization
    connection_id: 7b1e…
    tool_ui_visibility:
      get_balance: redacted
      lookup_customer: private
```

Uma ferramenta que o mapa não referencia é pública. Uma pessoa que pode ver a
configuração do agente ainda vê toda chamada. A configuração é do vínculo, não do
servidor: o que quer que um servidor escreva na sua própria definição de ferramenta
é substituído, de modo que um servidor não pode nem ocultar suas próprias chamadas
nem mostrar as que um autor ocultou. Só um vínculo da organização a carrega. Um
vínculo pessoal e o próprio servidor da plataforma não, porque suas chamadas agem
com a conta da pessoa que pergunta, que deveria ver o que foi feito em seu nome. Uma
proposta de melhoria nunca a muda.

### Por qual conta um vínculo fala { #whose-account-a-binding-speaks-through }

Um vínculo é de um de dois tipos, e o Builder pergunta qual nas configurações do
servidor, que também listam suas próprias contas no serviço.

**A conta da organização** (`account: organization`) referencia uma das conexões da
organização e responde por todos, em toda superfície. É o padrão e a resposta contra
a qual um agente é revisado.

**A própria conta de cada pessoa** (`account: personal`) referencia o serviço do
catálogo em vez disso — `catalog_key: notion` — e nenhuma conexão. Quem fala com o
agente conecta seu próprio Notion, em servidores MCP → Você, e o agente fala com o
Notion como essa pessoa: no painel, numa mensagem direta e num canal, igualmente. A
trilha de auditoria no Notion diz então quem fez o quê, o que uma conta de serviço
compartilhada nunca pode.

A conta é a do autor _desta mensagem_, nunca a da conversa. Ania pergunta em
`#ops` e recebe uma resposta do Notion dela; Bartek faz a mesma pergunta na mesma
conversa e recebe a dele, ou é informado para conectar uma. Uma conversa não é uma
fronteira que as credenciais de ninguém deveriam cruzar — se a primeira pessoa a se
conectar respondesse por todos depois dela, vincular um Notion num canal o entregaria
ao canal.

!!! info "Onde ninguém está falando, as ferramentas estão ausentes — e o agente diz isso"

    Uma chave de API sem [delegação pessoal explícita de MCP](api.md#explicit-personal-mcp-delegation), o widget incorporado, um agendamento, um gatilho e um remetente de canal
    que não vinculou sua conta de chat não têm conta por meio da qual falar. A
    execução prossegue sem esse servidor, todo outro vínculo intacto, e uma linha
    é adicionada às suas instruções dizendo qual serviço está faltando e por quê — de modo que,
    quando alguém pede o Notion, o agente responde com o link que o conecta
    (`/mcp-servers?connect=notion`), ou com "envie `/link` para este bot
    primeiro", onde a conta de chat é a peça que falta.

    O chat do painel pergunta quando o agente precisa do serviço, não antes. Um
    serviço que a pessoa não conectou ou precisa autorizar de novo é oferecido ao
    modelo como `connect_account` em vez disso: quando uma pergunta
    precisa do Notion, a execução pausa num cartão com o botão de conectar, e uma vez que a
    conta é conectada, a mesma execução continua com as ferramentas do Notion. Pulado,
    ela continua sem elas. Os controles do chat também listam os serviços pessoais do agente
    com seu status, de modo que um novo membro vê o que conectar
    antes de perguntar. Veja [a página do console](console.md#chat).

O prefixo de ferramenta de um vínculo pessoal é a chave do catálogo, seja qual for o
nome que cada pessoa deu à sua conexão, de modo que o agente apresenta
`notion_search` para todos. `allowed_tools` no vínculo é o teto do administrador; a
própria conexão da pessoa pode estreitar mais, e as duas se cruzam.

!!! warning "Três coisas que a publicação recusa"

    Um vínculo pessoal a uma chave que o catálogo não detém — nada poderia jamais
    corresponder uma conexão de membro a ela. Dois vínculos pessoais a um serviço —
    as mesmas ferramentas duas vezes sob um nome. E um vínculo pessoal cuja chave é
    também o nome de uma conexão da organização vinculada ao mesmo agente, o que
    colocaria dois servidores sob um prefixo; o Pydantic AI recusa os nomes de
    ferramenta duplicados e o turno aborta.

!!! note "Uma colisão que chega a uma execução é restringida, não perdida"

    A publicação é um ponto no tempo e o nome de uma conexão é editável depois, de modo que
    um agente publicado antes desta conferência ou um cuja conexão foi renomeada para um
    nome colidente ainda pode chegar a uma execução com dois servidores sob um prefixo. Essa
    execução mantém o primeiro deles que responde à sua sondagem, descarta o resto, e
    diz ao modelo qual servidor está indisponível neste turno — e, quando ambos carregam
    um nome, por qual vínculo ela está falando — em vez de perdê-la para uma
    linha de registro que ninguém lê. Renomear uma das duas conexões é a correção do
    autor.

Um agente pode vincular um serviço das duas maneiras — o Notion do manual da
organização _e_ o próprio de cada pessoa — desde que a conexão da organização não seja nomeada
pela chave do catálogo, que é o prefixo que a própria conta de cada pessoa assume.

### Várias contas de um servidor { #several-accounts-of-one-server }

Um agente pode ler a caixa de correio da empresa e `info@` ao mesmo tempo. Uma pessoa que detém
várias das suas próprias contas num serviço é acessada por meio de **cada uma
delas**: a que ela marca como sua conta principal em servidores MCP → Você (senão a
que ela conectou primeiro) mantém o prefixo simples, `outlook_send`, e cada
outra conta adiciona seu rótulo, `outlook_info_send` (dois rótulos que se leem parecido
como nome de ferramenta, `Sales US` e `Sales-US`, são diferenciados pelo id curto da
conta na segunda). Quais contas são essas é
a escolha da pessoa, feita pelo que ela conecta — o vínculo não estreita
isso.

As contas da organização se vinculam lado a lado da mesma maneira: cada uma de suas
conexões a um servidor é seu próprio vínculo sob seu próprio nome, com suas próprias
ferramentas. No Builder, as configurações de um servidor listam suas contas vinculadas com **Add
another account** (Adicionar outra conta). Em **Tools** (Ferramentas), escolha a conta cujas ferramentas e aprovações
você quer editar. Essa edição deixa as outras contas inalteradas. Onde quer que uma execução
tenha acesso a um serviço por meio de mais de uma
conta, uma linha das suas instruções informa cada conta ao lado do seu prefixo
e diz ao modelo para perguntar quando não estiver claro a qual delas a pessoa se refere.

Uma segunda conta num serviço tem de ser nomeada: seu rótulo é o que diferencia as duas
em todo seletor e aprovação, de modo que o formulário pede um antes de conectar,
e a API recusa uma segunda conta sem nome em `label`.

A aprovação diz então qual conta está agindo. Uma chamada por meio de uma conexão
rotulada, ou por meio de uma de várias contas num serviço, carrega o nome dessa
conta: o chat, Atividade e o painel o mostram ao lado da ação,
uma mensagem do Slack ou Telegram pergunta "to _send in Gmail_ as _Work_" (enviar no Gmail como Work), e o
e-mail de aprovação o lista depois da ferramenta. Uma única conta sem rótulo não tem nada
para diferenciar, de modo que nada é adicionado.

A caixa de diálogo Tools (Ferramentas) da conexão mostra **read-only** (somente leitura) só para um `readOnlyHint: true` explícito, **may change data** (pode mudar dados) para um false explícito, e **not declared** (não declarado) quando a anotação estava ausente ou uma sondagem mais antiga não a registrou. Metadados faltantes são tratados conservadoramente pela política `writes`; isso não prova que a ferramenta escreve. Teste de novo uma conexão mais antiga para atualizar suas declarações. Esta classificação é separada de se avaliações isoladas confiam nas dicas do servidor.

## Autenticação { #authentication }

Três modos, que é a única coisa que realmente varia entre servidores.

=== "None"

    Servidores públicos de documentação, em sua maioria — o servidor de documentação do Cloudflare não precisa de
    credencial alguma.

=== "Token"

    Um token bearer colado uma vez e selado.

    Cada entrada do catálogo carrega sua própria dica sobre onde obter um, porque
    instruções genéricas são o principal motivo pelo qual a configuração de token falha.

    `PATCH` com `auth_token: ""` o limpa.

    Se você gerencia MCP para a organização, escolha **Personal servers** (Servidores pessoais) na
    lista de servidores. Insira um nome, prefixo de ferramenta e endpoint HTTPS. Adicione cada variável
    com seu cabeçalho e rótulo, depois escolha **Publicar**. Os membros se conectam a partir
    da galeria. Insira só definições de campo aqui. Uma edição ou retirada
    revoga concessões existentes mesmo se você publicar a mesma definição de novo.

    Para um servidor que exige vários cabeçalhos, o administrador da implantação
    pode adicionar `personal_fields` a uma entrada de token em
    `backend/app/core/catalog/mcp_servers.json`. Defina uma URL HTTPS fixa para
    HTTP em fluxo. Cada item define uma variável e seu cabeçalho de destino.
    Você também pode definir `description`, `type` (`text` ou `password`), `required` e
    `sensitive`. Os campos são por padrão obrigatórios, senhas mascaradas. Defina até
    doze campos únicos e exija pelo menos um.

    Para o Atlassian, mapeie `JIRA_PAT` para `X-Atlassian-Jira-Personal-Token` e
    `CONFLUENCE_PAT` para `X-Atlassian-Confluence-Personal-Token`. Use nomes de cabeçalho
    da forma `X-<namespace>-<name>` com letras ASCII ou dígitos em cada segmento,
    hífens únicos entre segmentos, e no máximo 80 caracteres. Os nomes são comparados
    sem levar em conta maiúsculas/minúsculas. Nomes e prefixos reservados incluem `X-Forwarded-*`,
    `X-Real-IP`, `X-Original-*`, `X-Rewrite-*`, `X-HTTP-Method*`,
    `X-Method-Override`, `X-Accel-*`, `X-Envoy-*` e `X-AgenticOS-*`. Cabeçalhos padrão como
    `Authorization`, `Host` e `Cookie` também estão indisponíveis.

    Cada membro insere seus próprios valores. O console envia `auth_fields` e
    o `field_revision` do catálogo. O cofre criptografa o conjunto inteiro, inclusive
    campos de texto. Substituí-lo exige todos os valores obrigatórios de novo. Um novo endpoint
    ou mapeamento invalida a concessão anterior. As requisições não podem redirecionar esses
    cabeçalhos para outro caminho ou host.

=== "OAuth 2.1"

    A maioria dos servidores de negócios — Notion, Linear, Atlassian, Asana — devolve `401` com um
    cabeçalho `WWW-Authenticate` apontando para metadados de recurso protegido da RFC 9728,
    e o fluxo roda a partir daí.

    1. **Descobrir** — sondar o servidor, resolver seu servidor de autorização, buscar
       metadados da RFC 8414.
    2. **Registrar** — registro dinâmico de cliente da RFC 7591. O AgenticOS registra um
       cliente PKCE público se o servidor de autorização anunciar `none` e
       não suportar `client_secret_post`. Um servidor que não publica nenhum
       endpoint de registro — o do HubSpot é um — recusa aqui, e
       o único caminho além disso é um cliente que você registrou no provedor à mão:
       a caixa de diálogo de conexão aceita seu ID de cliente e, se exigido, seu segredo em
       *Your own client* (Seu próprio cliente). Registre a URL de redirecionamento exibida exatamente como mostrada.
    3. **Consentimento** — uma URL de autorização PKCE com `state` e um indicador de recurso da RFC 8707; o navegador vai para lá.
    4. **Trocar** — o callback troca o código por tokens, depois redireciona o
       navegador de volta à página de servidores MCP, que diz se funcionou. Esse é
       o único lugar em que o resultado pode ser dito: a pessoa está olhando para uma página
       para a qual ela mesma não navegou.
    5. **Renovar** — quando o token de acesso expira.

```mermaid
sequenceDiagram
    participant O as An operator
    participant P as AgenticOS
    participant S as The MCP server
    participant A as Its authorization server
    P->>S: connect
    S-->>P: 401 + WWW-Authenticate (RFC 9728)
    P->>S: fetch protected-resource metadata
    P->>A: fetch RFC 8414 metadata, then register (RFC 7591)
    P-->>O: a PKCE consent URL
    O->>A: consents in a browser
    A-->>P: callback with the code
    P->>A: exchange for tokens, refresh later
    P-->>O: back to the MCP servers page, with the outcome
```

### Toda URL nesse fluxo é conferida, não só a que você digitou { #every-url-in-that-flow-is-checked-not-just-the-one-you-typed }

!!! danger "Descoberta significa que o servidor remoto escolhe a maioria dos endereços que chamamos"

    Conectar um único servidor hostil costumava bastar: um nome podia responder um
    endereço público à conferência e um privado à requisição que se seguia
    ([#860](https://github.com/vstorm-co/agenticos/issues/860)).

    O endereço que passou na conferência é agora o endereço ao qual se conecta.

A requisição vai para o IP resolvido com o host original no cabeçalho `Host` e
no SNI de TLS, de modo que o certificado ainda é verificado contra o nome e nada
o resolve uma segunda vez.

Essa segunda metade importa aqui mais do que em qualquer outro lugar do produto. O endereço
que um operador digita é só o primeiro salto — o servidor de autorização, o endpoint de token, o endpoint de registro e todo redirecionamento depois deles são nomeados pelos próprios documentos de descoberta do servidor remoto. Ninguém na sua organização precisava ser o
atacante.

Os redirecionamentos são seguidos um salto de cada vez, limitados a cinco, cada um com sua própria conferência.
Um `302` para um novo host é resolvido de novo, não confiado.

Onde um nome responde com vários endereços, cada um deles é conferido e mantido,
e um endereço que recusa a conexão é seguido pelo próximo — o que um
cliente comum recebe do resolvedor, sem perguntar ao DNS uma segunda vez. Um nome
respondendo com um endereço público e um privado é recusado **por inteiro**, em vez de
restringido à sua metade pública.

Duas bordas permanecem, ambas estreitas e ambas deliberadas:

- A **URL de consentimento** é conferida e depois entregue ao navegador de alguém, que
  a resolve ele mesmo. Não há fixação a fazer.
- A **própria URL da conexão** é conferida ao salvar e resolvida de novo quando um agente
  roda — digitada pelo operador, de modo que fazer rebinding dela significa ser o operador. Um host listado
  (`OUTBOUND_PRIVATE_ALLOWLIST` ou `MCP_ALLOWED_HOSTS`) também é resolvido e
  toda resposta é conferida: uma resposta privada passa só para um host que a lista admite,
  uma resposta de loopback ou metadados nunca passa, e um host listado por nome que ainda não
  resolve pode mesmo assim ser salvo. As requisições OAuth de uma conexão cujo próprio host
  está listado podem ter acesso aos hosts listados, fixadas como todo outro salto.

Nada que um _modelo_ escolhe chega a esta conferência de forma alguma, e nada deveria: uma URL que um
agente escolheu quer o `safe_download` do Pydantic AI.

!!! info "Atrás de um proxy de saída, o proxy faz a conexão"

    `HTTP_PROXY` e `HTTPS_PROXY` são respeitados, porque uma implantação que obriga
    um proxy de saída perderia de outro modo o OAuth MCP por completo — e esse proxy é um
    controle de saída por si só.

    Nesse caminho, o endereço fixado é o que se *pede* ao proxy para acessar
    (`CONNECT 93.184.216.34:443`, ou uma linha de requisição de forma absoluta para HTTP puro),
    em vez daquilo a que este processo se conecta, de modo que a garantia termina no proxy.
    O TLS ainda é de ponta a ponta, de modo que o certificado ainda é verificado contra o
    nome original.

    Um proxy de política que recusa um endereço nu recusará essas requisições; a linha de registro
    escrita quando um proxy é configurado está lá para que essa falha seja legível.

### Quando uma etapa falha { #when-a-step-fails }

Uma etapa que falha diz **qual etapa desistiu e que classe de coisa levantou**, nunca
o que o cliente upstream escreveu.

O `httpx2` coloca a requisição que falhou na sua mensagem, e as duas requisições aqui são um
registro de cliente e uma concessão de token — de modo que citá-la carregaria um endpoint de token,
acessado com credenciais, para dentro do navegador. Um erro do pydantic sobre uma resposta de token
ilegível ecoa a carga que ele rejeitou, que são os tokens. Ambos ficam no
registro do servidor, que é onde um operador já olha.

**Um documento de descoberta referenciando uma URL que não pode ser requisitada de forma alguma é o mesmo
tipo de resposta**: um **400** dizendo qual endpoint era inutilizável, e que ele é
malformado.

Essa é uma recusa distinta de "este servidor apontou o fluxo para um endereço
bloqueado". Uma diz que o servidor nos mirou para algum lugar aonde esta implantação não irá, a
outra que ele escreveu um endereço que nada pode discar, e relatar qualquer uma como a outra
seria uma afirmação confiante sobre de quem foi a culpa por uma falha.

Uma dica `WWW-Authenticate` inutilizável encerra esse _candidato_ de descoberta, em vez do
fluxo, porque as URIs bem conhecidas depois dela são derivadas da URL que um operador
digitou e podem muito bem responder.

Isto era um 500 com corpo vazio até
[#889](https://github.com/vstorm-co/agenticos/issues/889): `httpx2.InvalidURL` não
deriva de `httpx2.HTTPError`, de modo que nenhuma das capturas do fluxo o via — e nenhuma
conferência aqui poderia ter visto, porque a URL é recusada enquanto a requisição está sendo construída,
acima tanto da conferência SSRF quanto do cliente fixado. O que o analisador não pôde ler
(`Invalid port: 'client_secret=…'`) é o próprio texto do servidor remoto e fica no
registro com todo o resto.

!!! warning "A conexão OAuth de uma organização ainda é a concessão de alguém"

    `POST /mcp-connections/oauth/start` produz uma conexão que a organização
    detém, que é para o que uma conta de serviço compartilhada serve. Mas a concessão continua sendo da
    *pessoa que consentiu* no provedor: revogar o acesso dela lá faz o servidor da organização
    parar de funcionar até ser autorizado de novo.

    Consinta com uma conta que a organização controla.

### Três regras sobre tokens { #three-rules-about-tokens }

**Um token nunca segue uma URL movida.** Editar a URL de uma conexão descarta sua carga OAuth,
fluxo pendente e escopos espelhados — conexões pessoais e da organização
igualmente — de modo que a conexão lê "precisa de reautorização", em vez de enviar um
token emitido para um host para um diferente.

Numa linha da organização, isto também é uma fronteira entre administradores: um
detentor de `mcp:manage` reapontando uma conexão que outro autorizou não deve ter a
plataforma entregando esse token ao novo host.

Um token estático de integração também fica com seu host. Mover uma conexão para
outro host precisa do seu token de novo no mesmo salvamento, ou de um vazio para limpá-lo;
um novo caminho no mesmo host o mantém.

**Uma conexão desativada não entrega tokens em lugar nenhum.** O caminho de ferramenta do agente a pula,
e os portais de gatilho também — um chamador que manteve o `connection_id` de um gatilho
não pode continuar enumerando repositórios ou registrando hooks com uma credencial que um
administrador desligou.

**Excluir uma conexão libera o que foi registrado por meio dela.** Qualquer
[gatilho de evento](triggers.md) cujo webhook do provedor foi registrado automaticamente com o token desta
conta tem esse hook desregistrado — melhor esforço, enquanto o token ainda
existe — e volta à entrega manual. A URL e o segredo do gatilho ainda
valem, de modo que reapontar um provedor para ele à mão continua funcionando.

O fluxo de conexão do portal do GitHub também é ciente de atualização na outra direção: uma
organização que conectou a entrada do catálogo do GitHub como uma conexão bearer simples
antes de o fluxo OAuth existir tem essa mesma linha reautorizada no lugar — encontrada pela
sua chave do catálogo, seja qual for o nome que ela tinha — em vez de recusada ou duplicada, e o
token bearer continua funcionando até o novo consentimento chegar.

### Verificar a identidade do membro { #verify-member-identity }

Nas configurações de uma conexão da organização, habilite **Tell the server who is
asking** (Dizer ao servidor quem está perguntando) para enviar o cabeçalho opcional `X-AgenticOS-Identity`. Esta configuração começa
desligada e se aplica à URL HTTPS exata configurada, por
HTTP em fluxo ou SSE. Mudar
essa URL exige consentimento novo. O cabeçalho acompanha a autenticação normal da conexão e carrega um JWT ES256 novo em cada requisição.

A asserção identifica um membro com um endereço de e-mail verificado. Ela carrega
o ID estável do membro (`sub`), `email` verificado, `name` de exibição opcional,
ID da organização (`org`), ID e nome do agente (`agent`), ID da execução raiz (`run`), e
`surface` (`dashboard`, `channel`, `api`, ou `page`). Um canal vinculado usa
o autor da mensagem. Execuções de API usam o membro conectado ou o emissor de uma chave de API
com delegação `mcp:personal:use`. Requisições de MCP Apps usam o visualizador atual.
Chamadas que um agente faz numa [sala](console.md#rooms) não referenciam ninguém, porque a
resposta vai para todos nela. Requisições sem identidade de membro elegível carregam
só a autenticação usual da conexão.

Autentique a credencial da conexão em toda requisição. Confira o JWT
contra o JWKS público em
`<PUBLIC_BASE_URL>/.well-known/agenticos/identity-jwks.json`. Configure o emissor confiável
(`PUBLIC_BASE_URL`), a URL exata do endpoint como audiência, e a
organização para a conexão autenticada. Fixe o algoritmo em ES256,
exija `typ=agenticos-identity+jwt`, selecione a chave por `kid`, e valide
`iat`, `nbf`, e `exp`.

Permita até 30 segundos de desvio de relógio e recuse
tempos de vida mais longos que cinco minutos. Depois da validação, reserve atomicamente
`(iss, jti)` num armazenamento de replay compartilhado até a expiração mais o desvio de relógio.
Recuse repetições e falhe fechado se a verificação ou o armazenamento de replay falhar.
Associe contas locais pelo `(iss, org, sub)` verificado e aplique a
própria autorização do servidor. Quando uma ferramenta exige identidade do membro, recuse
requisições sem uma asserção.

Os exemplos usam PyJWT com seu extra de criptografia, ou jose, e uma instância Redis
compartilhada. Implemente `authenticate_connection` / `authenticateConnection`
com a validação de credencial bearer ou OAuth do seu servidor e vincule o
emissor e a organização configurados a essa credencial.

```python
# fmt: off
import time
import jwt
ISSUER = "https://agenticos.example.com"
AUDIENCE = "https://mcp.example.com/mcp"
ORG = "27d291dd-b5ab-489d-be27-f72eba90aac0"
SKEW = 30
jwks = jwt.PyJWKClient(
    f"{ISSUER}/.well-known/agenticos/identity-jwks.json", lifespan=3600, timeout=5
)
def verify_identity(headers, redis):
    authenticate_connection(headers)  # Application code. Raises on failure.
    token = headers["X-AgenticOS-Identity"]
    header = jwt.get_unverified_header(token)
    if header.get("typ") != "agenticos-identity+jwt" or header.get("alg") != "ES256":
        raise ValueError("Unexpected assertion type or algorithm")
    if not isinstance(header.get("kid"), str) or not header["kid"]:
        raise ValueError("Missing key ID")
    claims = jwt.decode(
        token,
        jwks.get_signing_key(header["kid"]),
        algorithms=["ES256"],
        issuer=ISSUER,
        audience=AUDIENCE,
        leeway=SKEW,
        options={
            "strict_aud": True,
            "require": ["iss", "aud", "sub", "org", "iat", "nbf", "exp", "jti"],
        },
    )
    if (
        claims["org"] != ORG
        or not claims["sub"]
        or not claims["jti"]
        or not all(type(claims[k]) is int for k in ("iat", "nbf", "exp"))
        or not claims["iat"] <= claims["nbf"] < claims["exp"] <= claims["iat"] + 300
    ):
        raise ValueError("Invalid member assertion")
    ttl = max(1, claims["exp"] + SKEW - int(time.time()) + 1)
    if not redis.set(f"mcp:identity:{ISSUER}:{claims['jti']}", "1", nx=True, ex=ttl):
        raise ValueError("Replayed member assertion")
    return claims
```

```typescript
import { createRemoteJWKSet, jwtVerify } from "jose";
import type { RedisClientType } from "redis";
const issuer = "https://agenticos.example.com";
const audience = "https://mcp.example.com/mcp";
const org = "27d291dd-b5ab-489d-be27-f72eba90aac0";
const skew = 30;
const jwks = createRemoteJWKSet(
  new URL(`${issuer.replace(/\/+$/, "")}/.well-known/agenticos/identity-jwks.json`),
  { cacheMaxAge: 3_600_000, timeoutDuration: 5_000 },
);
async function verifyIdentity(headers: Headers, redis: RedisClientType) {
  await authenticateConnection(headers); // Application code. Throws on failure.
  const token = headers.get("X-AgenticOS-Identity");
  if (!token) throw new Error("Missing member assertion");
  const { payload, protectedHeader } = await jwtVerify(token, jwks, {
    algorithms: ["ES256"],
    typ: "agenticos-identity+jwt",
    issuer,
    audience,
    clockTolerance: skew,
    maxTokenAge: 300,
    requiredClaims: ["sub", "org", "iat", "nbf", "exp", "jti"],
  });
  const { aud, sub, iat, nbf, exp, jti } = payload;
  if (
    !protectedHeader.kid || aud !== audience || payload.org !== org ||
    typeof sub !== "string" || !sub || typeof jti !== "string" || !jti ||
    typeof iat !== "number" || typeof nbf !== "number" || typeof exp !== "number" ||
    ![iat, nbf, exp].every(Number.isInteger) || iat > nbf || nbf >= exp || exp - iat > 300
  ) {
    throw new Error("Invalid member assertion");
  }
  const ttl = Math.max(1, exp + skew - Math.floor(Date.now() / 1000) + 1);
  if (!(await redis.set(`mcp:identity:${issuer}:${jti}`, "1", { NX: true, EX: ttl }))) {
    throw new Error("Replayed member assertion");
  }
  return payload;
}
```

Rode `agenticos keys rotate-identity` na implantação para rotacionar a chave de
assinatura. A primeira chave ativa imediatamente. Chaves posteriores são publicadas uma hora
antes da ativação, para que os verificadores possam atualizar seus caches. Mantenha o cache do JWKS
em uma hora ou menos. A chave anterior continua publicada durante a sobreposição.

## O que acontece num turno { #what-happens-on-a-turn }

Cada servidor é sondado com um curto handshake `tools/list` antes de o turno começar,
e as sondagens rodam concorrentemente. Um servidor recebe 3 segundos para aceitar a conexão
e 10 segundos para o handshake inteiro, porque um que confere o token de toda requisição no
seu provedor de identidade é lento sem estar fora do ar. Um servidor que respondeu à sua sondagem nos
últimos dois minutos, com a mesma credencial, não é sondado de novo: o próximo turno de uma
conversa o anexa imediatamente. Se ele caiu no
meio-tempo, esse turno segue sem suas ferramentas e o próximo o sonda de novo.

O nome de uma ferramenta chega ao modelo como o prefixo e o próprio nome do servidor juntos -
e os provedores recusam um nome com mais de 64 caracteres, ou um com qualquer coisa além de letras,
dígitos, `_` e `-`, recusando a requisição inteira. Um nome assim é ajustado: os
caracteres recusados substituídos, o fim cortado e oito dígitos hexadecimais de um hash adicionados, de modo que
dois nomes longos continuam duas ferramentas. O servidor ainda é chamado pelo seu nome real.

!!! warning "Um servidor inacessível é pulado com um aviso, não levantado"

    A inicialização é tentada de novo uma vez antes de qualquer ferramenta executar. Esta proteção cobre servidores recém-sondados, conexões em cache e o MCP da plataforma embutido. Uma falha de descoberta deixa as ferramentas restantes disponíveis. Uma falha de transporte durante uma requisição de ferramenta é relatada ao modelo como uma requisição falhada com resultado desconhecido; escritas nunca são repetidas automaticamente. A inicialização local da plataforma tem um prazo de 15 segundos para autenticação e configuração a frio, enquanto conexões remotas mantêm seu prazo de 3 segundos.

    O Pydantic AI entra em todo conjunto de ferramentas quando uma execução começa, de modo que um servidor morto
    abortaria de outro modo o turno inteiro: um token expirado numa conexão derrubaria
    todo agente que a referencia, inclusive os que nunca precisaram dela.

    O modelo então responde **sem** essas ferramentas, e é informado disso: uma nota da plataforma
    ao lado da mensagem da pessoa informa o servidor, diz que ele não respondeu ou
    recusou a conexão, e pede ao modelo para dizer que ele não pôde ser acessado,
    em vez de relatar um resultado vazio. Isso vale para um servidor que respondeu um
    momento atrás e falha quando o turno se conecta. É certo para um turno de chat,
    errado se você presumiu que uma ferramenta sempre estava lá.

    A nota fica fora do prompt de sistema e da conversa salva, de modo que uma
    conferência perdida deixa o prompt de sistema como estava. As ferramentas do servidor de fato deixam
    a requisição para esse turno, de modo que o cache de prompt do provedor ainda pode falhar. Uma
    chamada ouve a nota nas suas instruções.

Essa é uma troca deliberada. O endpoint `/test` e `last_status` são como você descobre,
e a [trilha de auditoria](governance.md#audit) registra o que realmente rodou.

### Num ambiente de teste, e numa avaliação { #in-a-test-environment-and-in-an-eval }

Um [ambiente](environments.md#test-connections) nomeado pode responder a um
vínculo da organização com uma conexão de teste — um CRM de sandbox em `staging`. O
turno então tem acesso ao servidor de teste sob o nome da conexão de produção, de modo que o
modelo vê as mesmas ferramentas; se a conexão de teste sumiu ou está desativada, o
vínculo está desligado para esse turno e a produção nunca é acessada em vez disso.

Numa avaliação, toda chamada a uma conexão de produção é retida e registrada com seus
argumentos, em vez de executada. A única exceção é uma ferramenta que o servidor marca tanto
`readOnlyHint: true` quanto `openWorldHint: false` — ela só lê, e não acessa
nada além daquele servidor — numa conexão definida para confiar nessas marcas. Uma ferramenta
que só lê, mas deixa `openWorldHint` de fora, ou o define como true, é retida com o
motivo `external`: uma ferramenta de mundo aberto, como uma busca web, passa seus argumentos
para o que quer que ela acesse, e uma avaliação roda texto que ninguém revisou ainda.

Ambas as marcas são a própria alegação do servidor, e **confiar nelas é a decisão do operador**:
está desligado em toda conexão, e nada deste lado confere o que
um servidor diz sobre si mesmo. Ligue só para um servidor que você sabe que tem acesso a seu próprio
sistema e nada mais. Para ligá-lo, abra a caixa de diálogo **Tools** (Ferramentas) da conexão.
A caixa de diálogo diz quantas ferramentas alegam ser somente leitura, e a mudança é auditada
com essa contagem.

### Páginas com que uma ferramenta vem { #pages-a-tool-comes-with }

Alguns servidores respondem a uma chamada de ferramenta com uma página, além de dados:
[MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview), a extensão oficial
`io.modelcontextprotocol/ui`. Uma ferramenta referencia uma página `ui://` no seu
`_meta.ui.resourceUri`, e um host que mostra páginas a desenha com o resultado — um
gráfico, um painel, um diagrama com o qual alguém pode trabalhar.

Numa conexão com `mcp_apps` ligado:

- A conexão diz ao servidor que ela mostra páginas, e uma chamada a uma ferramenta assim é
  armazenada com o que a página precisa: seu endereço, a entrada da chamada e o
  resultado inteiro do servidor (imagens e blobs deixados de fora). Um resultado com mais de 1 MiB é
  mostrado só como texto.

- O **chat web** desenha a página abaixo da resposta uma vez que o turno é salvo, e
  de novo quando a conversa é reaberta. Canais, a API, o embed e
  a voz mostram o resultado em texto, como antes.

- A página é lida do servidor cada vez que é mostrada, por meio de um endereço assinado
  que dura cinco minutos, com a credencial da conexão. Nada da
  página é armazenado aqui.

- Uma página é o resultado da sua chamada. Quando o autor do agente oculta a chamada,
  redigida ou privada, só uma pessoa que pode ver a configuração do agente
  recebe a página, suas chamadas de ferramenta e seus recursos; todos os outros são informados de que ela
  sumiu. Veja [Quem vê as chamadas de uma ferramenta](#who-sees-a-tools-calls).

- Uma página é anexada à mensagem armazenada exata e à chamada de ferramenta, de modo que um provedor
  reutilizando um ID de chamada de ferramenta num turno posterior não pode substituir uma página mais antiga. Toda
  carga de endereço assinado confere novamente o acesso atual do leitor. Reapontar a
  conexão ou autorizar uma conta diferente invalida suas páginas mais antigas.
  O canal ponte pertence àquele documento: navegar o frame para longe não pode
  dar ao próximo documento seu acesso de retransmissão ou uma resposta em andamento.

Com `mcp_apps` desligado, nada muda: o registro de página que o Pydantic AI anexa a um resultado assim
é descartado no conjunto de ferramentas, de modo que nenhuma superfície o vê.

!!! warning "Uma página é o código do operador do servidor, rodado no navegador do leitor"

    A página tem uma origem opaca e não pode ler os cookies, o armazenamento
    ou o DOM do console, nem abrir caixas de diálogo nativas (`alert`, `confirm`, `prompt`). Recursos externos
    e requisições de rede são negados por padrão. A caixa de diálogo Editar da conexão
    pode aprovar até 32 origens HTTPS exatas em `mcp_app_domains`.
    Só origens requisitadas no `_meta.ui.csp` do recurso **e** aprovadas naquela
    conexão são concedidas: `resourceDomains` para scripts, estilos, fontes,
    imagens e mídia, e `connectDomains` para requisições fetch. Curingas, literais de IP
    privado, origens da implantação, frames aninhados e URLs base personalizadas são
    recusados. Aprovar uma origem deixa aquele servidor receber os dados que a página
    envia para lá; revise-a antes de conceder acesso. Um link pergunta à pessoa primeiro.

    Um diagrama draw.io autossuficiente pode renderizar sem origens externas. Se
    sua página precisar de fontes opcionais ou ativos externos, aprove só as origens exatas
    que seu recurso atual declara, como `https://viewer.diagrams.net`.
    Metadados em nível de conteúdo prevalecem sobre metadados da lista de recursos; uma declaração vazia explícita
    não concede nada. Remover uma origem se aplica quando a página carrega
    de novo.

O console retransmite as requisições MCP da página para o seu servidor:
`tools/call` e `resources/read` (só recursos `ui://`). Uma chamada retransmitida é mantida
no que a execução que fez a chamada original podia fazer, e no que o vínculo do agente
a deixa fazer agora:

- Ela vai para a própria conexão da chamada, e uma própria conexão de uma pessoa só para
  essa pessoa. O leitor tem de poder participar da conversa; ler
  uma transcrição compartilhada não deixa uma página agir.

- A ferramenta precisa ser oferecida às páginas (`_meta.ui.visibility`). Ferramentas visíveis ao modelo
  são conferidas pelo seu próprio nome contra as listas do vínculo registrada e atual
  e a lista atual da conexão.

- Um auxiliar só de app com o mesmo `resourceUri` desta página exige a
  ferramenta de página original em toda lista. Um URI explicitamente diferente ou malformado é
  recusado. Um auxiliar só de app compartilhado pelo servidor sem `resourceUri` exige **tanto
  a ferramenta de página original quanto o próprio nome do auxiliar** em toda lista restritiva;
  `null` significa sem restrição. Ter permissão para mostrar uma página nunca concede um auxiliar compartilhado
  não listado. As chamadas continuam na própria conexão de servidor desta página.

- Ela é mantida também no vínculo do agente como ele está agora, a partir da sua versão publicada:
  tirar uma ferramenta da lista do vínculo ou pedir aprovações lá
  se aplica de uma vez às páginas já em conversas. Um agente arquivado, ou
  sem aquele vínculo mais, deixa suas páginas sem nada para chamar. Afrouxar o
  vínculo desde então não afrouxa o da execução.

- Uma chamada que exige aprovação **espera na fila de aprovações existente**. Sob
  `writes`, isto inclui ferramentas não explicitamente marcadas `readOnlyHint`. Revise a
  ferramenta exata, os argumentos e a conexão/conta MCP antes de decidir. Só um membro
  que atualmente tem `approvals:decide` pode aprová-la; outro membro pode deixar
  a página esperando enquanto um aprovador decide na fila.

- A decisão é vinculada a esta chamada de origem armazenada, membro requisitante, ferramenta e
  argumentos exatos. Ela autoriza um despacho, não consentimento permanente. O acesso atual à
  conversa, a identidade da conexão, as listas de ferramentas e a autoridade de aprovação
  são conferidos de novo antes da execução. A execução do agente de origem é só proveniência:
  aprovar uma ação de página não a retoma nem inicia uma chamada ao modelo.

- Uma ação pendente expira depois de `APPROVAL_EXPIRY_HOURS`, como outras aprovações de ferramenta.
  Decisões rejeitadas, expiradas, incompatíveis ou já consumidas não podem
  liberar uma chamada. Fechar a página não aprova nada silenciosamente; reabra-a
  para enviar uma nova ação quando necessário.

- O despacho é registrado duravelmente antes de contatar o servidor, e seu resultado é
  registrado separadamente como concluído, erro do servidor ou desconhecido. Um timeout ou resposta perdida
  pode deixar o efeito remoto desconhecido: confira o sistema remoto antes de
  enviar uma nova ação. O console nunca repete automaticamente esse despacho.

- A [trilha de auditoria](governance.md#audit) registra pedidos de aprovação de página, decisões,
  consumo e tentativas/resultados de ferramenta, sem argumentos ou resultados de ferramenta naquelas
  entradas de auditoria. A própria aprovação retém os argumentos exatos para seu
  revisor. As páginas de uma pessoa compartilham 300 requisições de retransmissão por minuto, inclusive
  leituras de status de aprovação. Cada frame admite no máximo quatro requisições concorrentes e
  consulta aprovações pendentes a cada cinco segundos. Cargas de página reservam 8 MiB antes de
  buscar: 64 MiB por chamada salva e membro por minuto, 128 MiB por membro por
  minuto. Endereços assinados novos compartilham esses orçamentos. Uma carga por membro/chamada
  e 16 por processo de API podem rodar concorrentemente; limites locais continuam impostos
  durante uma queda do Redis. HTML upstream decodificado, respostas JSON e eventos SSE individuais
  são limitados a 8 MiB. O cliente requisita respostas não comprimidas
  e recusa compressão não solicitada antes de decodificar.

O que o host não oferece a uma página, ele responde como não encontrado: enviar uma mensagem
como a pessoa, mudar o que é dito ao modelo, e modos de exibição diferentes de
inline. Servidores acessados por SSE não recebem páginas.

!!! warning "Aplique ambas as migrações de MCP Apps antes de habilitar páginas"

    Pare processos de API e workers antigos antes de aplicar `0391_mcp_apps.py`, depois
    `0392_mcp_app_approvals.py`, depois de `0390_event_delivery_history_idx.py`.
    A primeira adiciona o toggle por conexão e a lista de origens, além de registros de página
    armazenados. Conexões existentes continuam desligadas, sem origens aprovadas. A segunda
    vincula aprovações a uma chamada de origem e requisitante e registra despacho de uso único.

    Faça backup do banco de dados antes de atualizar. O downgrade é recusado enquanto existir histórico de aprovação de ação de página, porque código mais antigo o leria como aprovações comuns de execução. Restaure um backup pré-MCP-Apps para reverter; uma reversão só de código
    através desta fronteira não é suportada. Nomes de ferramenta com mais de 64 caracteres
    também recusam o downgrade da migração de aprovação, em vez de serem truncados.

#### Exemplos de Excalidraw e Figma { #design-mcp-apps }

**Excalidraw:** escolha sua entrada existente do catálogo e conecte sem credenciais.
Habilite **Show the server's own pages in the chat** (Mostrar as próprias páginas do servidor no chat). O endpoint público é
`https://mcp.excalidraw.com/mcp`. Aprove `https://esm.sh` em **Allowed page origins** (Origens de página permitidas)
só se o recurso ainda a declarar: a página atual carrega dependências lá.
Nenhuma origem é aprovada automaticamente.

Vincule a conexão ao seu agente, publique-o e peça um pequeno diagrama de arquitetura
no chat web. A prévia inline suporta seus controles de visualização e reabre
a partir da conversa salva. Ferramentas de checkpoint e exportação ainda seguem a lista de ferramentas e a política de aprovação do vínculo; `readOnlyHint` faltante exige aprovação sob `writes`.

Isto é **suporte a prévia inline**, não o editor em tela cheia. O host não
oferece tela cheia nem `ui/update-model-context`, que o editor upstream usa para
passar edições ao modelo. Abrir o aplicativo externo passa pela sua ferramenta de exportação
e pela confirmação de link do console. Veja a [documentação oficial do servidor Excalidraw](https://github.com/excalidraw/excalidraw-mcp).

Se você restringir `allowed_tools` na conexão ou no vínculo do agente, inclua
`create_view` e cada auxiliar compartilhado que você pretende usar: `export_to_excalidraw`,
`save_checkpoint` ou `read_checkpoint`. Inclua `read_me` quando o modelo precisar das
instruções de desenho do servidor. Auxiliares só de app continuam ocultos do modelo;
a permissão de uma ferramenta de página não os adiciona a uma lista restritiva.

**Figma:** a entrada existente do catálogo usa `https://mcp.figma.com/mcp` com OAuth.
Siga a [configuração do servidor remoto do Figma](https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/):
o Figma exige um cliente MCP aprovado e uma conta Figma. A entrada do catálogo
não registra nem aprova o AgenticOS junto ao Figma. Para credenciais de cliente emitidas pelo provedor,
use os campos de cliente OAuth da caixa de diálogo de conexão e registre sua URL de callback exata.

O Figma é documentado sem uma alegação de compatibilidade autenticada: uma requisição anônima
devolve `401`, o que não verifica nem ferramentas nem páginas de Apps. Habilite páginas
só para ferramentas que anunciam MCP Apps; contexto de design comum ou um link não é
uma página interativa.

### Conectar um a partir do Builder { #connecting-one-from-the-builder }

A aba **Servidores MCP** de um agente lista o catálogo inteiro, não só o que tem
credenciais. Um servidor sem nenhuma não é uma caixa de seleção — não há id de conexão
para a spec deter — de modo que o cartão abre a caixa de diálogo de conexão **no lugar**.

Um servidor de token ou sem credencial é conectado sem sair da página, e a
nova conexão é marcada para o agente assim que ela existe. Conectar confere o
servidor, e suas ferramentas surgem imediatamente a partir dessa conferência, de modo que escolher um servidor,
conectá-lo e escolher o que o agente pode chamar é um caminho. Uma conferência que
falha diz por quê no toast, e a conexão é mantida para corrigir.

!!! info "OAuth abre uma aba"

    A tela de consentimento é do provedor, de modo que não há onde ficar — mas
    há uma maneira de não perder o agente que você estava editando. Termine na aba
    que abre e volte; o servidor aparece na lista uma vez que ele é
    autorizado.

### Um servidor, conectado várias vezes { #one-server-connected-several-times }

Uma organização pode conectar o mesmo servidor mais de uma vez — um Notion com
acesso somente leitura a um workspace, outro com escopo de um único banco de dados, um terceiro
detendo uma credencial de administrador. Esse é um formato suportado, não uma gambiarra: nomes
são únicos por organização, e não por entrada do catálogo, e o nome é o
prefixo de ferramenta, de modo que o modelo vê `notion_readonly_search` e
`notion_admin_search` como ferramentas diferentes.

Vincule o que quer que o agente deva ter, ou vários lado a lado — veja
[várias contas de um servidor](#several-accounts-of-one-server). O Builder
mantém um cartão por servidor e lista suas contas nas configurações do servidor,
cada uma sob seu rótulo e seu nome.

!!! tip "O nome é toda a distinção"

    `notion` e `notion-2` não dizem nada a ninguém. Nomeie uma conexão pelo que
    ela pode acessar — `notion-handbook`, `notion-admin` — porque essa string é
    o que o modelo lê quando decide qual ferramenta chamar.

### Colisões de nomes { #name-collisions }

!!! note "Ferramentas são prefixadas com o nome da conexão"

    `github-work` vira `github_work_*`, porque dois servidores expondo o mesmo
    nome de ferramenta fazem o Pydantic AI levantar em duplicatas, o que aborta o turno.

    Uma lista de permissões filtra *antes* de prefixar, de modo que ela compara com os nomes sem prefixo
    escolhidos na UI.

Duas conexões cujos nomes se reduzem ao mesmo prefixo são deduplicadas — a primeira
vence, com um aviso informando a perdedora. Servidores gerenciados pela implantação são ordenados primeiro,
de modo que eles vencem uma conexão de usuário que por acaso escolhe o mesmo nome.

Um prefixo mantém as ferramentas de um servidor separadas das de outro, mas não das outras ferramentas do agente.
Uma conexão chamada `request` cujo servidor oferece `capability`
apresenta `request_capability`, que quase todo agente já tem, e `create`
com `chart` cai no `create_chart` da capacidade de gráficos.

A publicação recusa um vínculo assim, comparando as ferramentas que a última conferência da conexão listou com as ferramentas de capacidade do agente e as próprias da plataforma. Onde uma ainda chega a uma execução — um servidor
que adicionou a ferramenta, uma conexão renomeada desde então — o servidor inteiro é deixado de fora
daquele turno e o modelo é informado por quê, como numa colisão de prefixo. Renomeie a
conexão ou estreite suas ferramentas.

### Saúde, usuários e chamadas { #health-users-and-calls }

O cartão de um servidor na página de servidores MCP mostra onde ele está como um anel ao redor
do seu logo: verde quando suas contas respondem, âmbar quando uma delas não respondeu à
sua última conferência ou precisa de autorização, tracejado quando elas estão todas desligadas, e
nenhum para um servidor que ninguém conectou. Um leitor de tela lê o estado em palavras.
**Manage** (Gerenciar) no cartão abre sua lista de contas, que diz qual conta e
o que ela disse; quem gerencia servidores MCP pode conferi-lo de novo lá.
Uma conta OAuth cujo login não pôde ser renovado é mostrada como precisando de
autorização, em vez de inacessível, com **Authorize** (Autorizar) para entrar de novo.

A cada quinze minutos, a implantação confere cada um dos servidores da organização,
e cada execução confere os servidores aos quais seu agente está vinculado antes do turno. Quando um
servidor para de responder, os administradores e os proprietários de agentes vinculados a ele
recebem uma notificação **MCP server not answering** (Servidor MCP não respondendo) para aquela queda, não importa quantas
conferências ou execuções o encontrem fora do ar, e **MCP server answering again** (Servidor MCP respondendo de novo) quando ele volta.
A próxima queda alerta de novo. Ambas são no aplicativo e por e-mail, e cada pessoa pode
desligar qualquer uma em **Configurações → Notificações**. A própria conexão de um membro
não envia nenhuma, e um login que precisa de renovação não é contado como queda.

Na página MCP, cada uma das contas da organização informa os agentes vinculados a
ela, e **What agents asked it** (O que os agentes pediram a ela) lista as chamadas mais recentes que agentes fizeram às suas
ferramentas: qual ferramenta, qual agente, como foi e a execução da qual ela fez parte. O que foi
pedido e respondido não é mostrado — fica na conversa. Cada chamada registra a conexão que a atendeu, de modo que a
própria conexão de um membro com o mesmo nome não é listada, e chamadas de antes de
isso ser registrado não são listadas de forma alguma. API: `used_by` em `GET /api/v1/mcp-connections`, e
`GET /api/v1/mcp-connections/{id}/calls`.

**Adicionar a um agente** vincula uma conta no rascunho de um agente escolhido, e conectar
uma com uma chave, ou terminar seu login, oferece o mesmo.

## O catálogo { #the-catalog }

Um seletor que começa vazio e pede uma URL é um seletor que ninguém usa, de modo que os servidores comuns
são entregues com os metadados necessários para conectá-los: a URL, como ele
autentica, o que dizer a quem está colando uma credencial.

Esta é uma lista mantida à mão, **não** um espelho do registro público. Cada entrada
é uma pequena promessa — que alguém olhou o servidor, que o fluxo de autenticação funciona,
que a descrição é honesta — e um registro espelhado não pode fazer essa promessa.

!!! info "O que espelhar realmente adicionaria"

    O registro oficial foi lido por inteiro em agosto de 2026: 20.100 registros, 7.127
    deles a versão atual de um servidor ativo, 5.824 carregando um endpoint HTTPS
    hospedado, em 5.141 hosts distintos. De modo que os "milhares de servidores" que um
    registro anuncia são reais.

    Cruzados com este catálogo, **quatro** daqueles hosts pertenciam a uma
    empresa que a maioria dos leitores reconheceria e estavam faltando aqui — CircleCI, New
    Relic, Statsig e Lusha, todos os quatro agora listados. O resto dos hosts não cobertos
    são servidores de projeto único, proxies em `workers.dev`, ferramentas de SEO e
    jogos: alfabeticamente, os primeiros poucos são uma consulta de preço de terra, uma ferramenta de
    licitação de empreiteiro e um serviço húngaro de orçamento de janelas.

    Ambos os fatos valem a pena manter ao mesmo tempo. O catálogo não está curto de entradas
    porque ninguém olhou; ele tem o comprimento que tem porque uma lista conferida à mão de
    coisas que uma empresa realmente usa converge em cerca de cem.

Cada conferência agendada pega no máximo 64 servidores da organização habilitados, conferência mais antiga primeiro, e roda no máximo oito sondagens de uma vez. Credenciais inutilizáveis também avançam o horário da conferência, sem criar uma queda. Implantações maiores, portanto, cobrem todos os servidores em conferências sucessivas.

### O registro está na mesma lista, e no banco de dados { #the-registry-is-in-the-same-list-and-in-the-database }

De modo que o espelho também é entregue, e **/mcp é uma lista de todos eles** — o
catálogo curado primeiro, depois o registro espelhado, paginado: 4.700+ servidores, a
contagem que a galeria mostra. Não uma grade curada
com uma busca que vai mais longe: uma lista, um paginador, uma contagem.

Isso precisava de uma tabela. `mcp_registry_servers` é de toda a implantação e não tem
`organization_id`, que é todo o motivo pelo qual ela é uma tabela, em vez de cinco
mil linhas por tenant (organização) — a galeria de skills resolveu a pergunta vizinha
do outro jeito, e a diferença é que um catálogo não é dado de tenant. Ela é
preenchida por `agenticos cmd mcp-registry-sync`, a partir do snapshot embutido ou, com
`--fetch`, a partir do registro ao vivo.

Mantida no banco de dados porque um arquivo não pode ser paginado. Milhares de entradas na memória
poderiam responder "servidores correspondendo a 'linear'" e não poderiam responder "a quarta página de
todos eles" sem carregar o lote e fatiá-lo. A classificação se moveu para SQL
com ela, pelo mesmo motivo: classificar uma página é classificar o que quer que aquela página
por acaso contivesse. Três faixas — o servidor _chamado_ Linear, depois nomes meramente
contendo isso, depois descrições que o mencionam — nome mais curto primeiro dentro de uma
faixa, de modo que `Stripe` vence `Sweden Payments (Stripe)`.

É uma lista com um fato em algumas linhas, em vez de duas listas. Uma linha do registro
carrega um selo **Registry** (Registro) onde uma curada carrega seu tipo de autenticação, porque
a diferença vale a pena saber antes de alguém colar uma credencial: ninguém aqui
a revisou, a descrição é do publicador, e não há dica de token —
o registro não tem esse campo para espelhar.

Três coisas decorrem do tamanho, e cada uma é por que ela é uma busca, em vez de uma
listagem:

- **Paginada pelo servidor, não filtrada pelo navegador.** Cinquenta por página, e a
  consulta, a categoria e a página são todas requisições. Uma fronteira de página cai dentro
  da junção — 99 linhas curadas contra um tamanho de página de 50 — de modo que a aritmética vive
  em `mcp_listing.page` com um teste na fronteira, porque um erro de um ali
  pula um servidor ou o mostra duas vezes numa lista onde ninguém notaria qual.

  **Connected** (Conectados) inclui todo serviço acessível com uma conta salva da organização ou
  pessoal, inclusive servidores personalizados e entradas do catálogo ou registro em
  outras páginas. Várias contas compartilham um cartão de servidor. Contas desativadas e
  contas precisando de atenção continuam visíveis para gerenciamento. Filtros de busca, categoria,
  login e estado de conexão se aplicam antes de contar e paginar os
  resultados.

  Links salvos de servidor reabrem a caixa de diálogo da conta mesmo quando uma conferência de registro falhada ou duplicada
  oculta o servidor de **All** (Todos). A correspondência de URL preserva as maiúsculas/minúsculas
  de caminhos e valores de consulta, de modo que endpoints distintos continuam separados. Reautorizar
  uma conta usa a URL salva daquela conta.

  Buscas de conectados e do registro priorizam chaves exatas de servidor sobre resultados relacionados, de modo que um
  link salvo resolve mesmo quando outras descrições mencionam a mesma chave. Entradas do registro com
  nomes idênticos mantêm uma ordem estável entre páginas.

  Se uma entrada do registro for removida durante a sincronização, sua chave salva do catálogo ainda abre as contas existentes.
  Voltar do login em popup atualiza ambas as páginas de servidor e contas marcadas.

- **Uma categoria chega ao espelho também.** O registro não tem categorias, de modo que cada
  listagem recebe uma na sincronização a partir do seu próprio nome e descrição, contando as
  palavras pelas quais cada categoria é conhecida; uma listagem que não referencia nenhuma delas é arquivada
  sob _other_ (outra), em vez de adivinhada num título. O filtro **Sign-in** (Login) pede
  o que um servidor quer — OAuth, um token, nada — que, para uma listagem espelhada,
  é o que a conferência do catálogo encontrou.
- **Ícones locais.** Serviços curados usam marcas de marca embutidas. Linhas do registro sem um logo conhecido usam pictogramas de serviço ou categoria, em vez de buscar um favicon para cada servidor. Conexões privadas, não classificadas, retêm um monograma. Navegar pelo catálogo funciona offline e não divulga os domínios de servidor visualizados a um serviço de favicon de terceiros.
- **Um instantâneo, não um proxy.** Uma instalação não deve parar de funcionar porque o registro de outra pessoa
  está fora do ar, e um nome que resolveu ontem resolvendo para
  nada hoje é pior do que um que nunca esteve lá.

  `make platform-bootstrap` o carrega, de modo que uma nova implantação o tem sem
  ninguém ler isto. `agenticos cmd mcp-registry-sync` o atualiza, e
  `--fetch` lê o registro ao vivo, em vez do snapshot embutido. Numa
  implantação que antecede a tabela, a lista é a centena curada até a
  sincronização rodar — que é o que ela era antes de tudo isto, de modo que nada regride
  enquanto alguém arranja tempo para isso.

Um servidor em nenhuma das listas ainda é acessível: **Custom server** (Servidor personalizado) aceita qualquer URL e
não precisa de entrada alguma no catálogo.

!!! info "Quatro destes são gateways, e eles são uma promessa diferente"

    Composio, Pipedream, Activepieces e Smithery não são a API de um produto -
    cada um é um endpoint para centenas ou milhares de outros, com as
    credenciais mantidas do lado deles. De modo que a entrada do catálogo responde pelo
    *gateway*, e aquilo a que o agente pode realmente ter acesso é decidido no próprio console daquele
    gateway, por quem o configurou lá.

    Vale a pena saber antes de comparar tamanhos de catálogo com um fornecedor anunciando
    milhares de integrações: esse número é quase sempre um endpoint deste
    tipo, não milhares de servidores que alguém revisou. Ambos os formatos são úteis, e
    eles não são a mesma alegação.

### Impor acesso ao servidor { #enforce-server-access }

Preferências da galeria controlam a descoberta. Para restringir o uso real, defina `MCP_SERVER_POLICY_FILE` em todo processo de API e worker. Monte o mesmo diretório somente leitura e substitua atomicamente o arquivo JSON dentro dele. A próxima conferência lê as novas regras, inclusive num chat aberto. Um arquivo faltante, inválido ou grande demais (mais de 1 MiB) bloqueia o acesso. Deixar a configuração não definida preserva o comportamento existente.

```json
{
  "deployment": {"mode": "allow-list", "keys": ["notion", "linear"]},
  "personal": {"mode": "allow-list", "keys": []},
  "organizations": {
    "5faca47a-18d2-4856-a476-07359600fa43": {"mode": "allow-list", "keys": ["notion"]}
  }
}
```

Toda conexão precisa passar por `deployment`. O UUID da organização pode estreitar essa regra. Workspaces pessoais sem sua própria regra e requisições sem uma organização usam `personal` quando presente. Aqui, a organização nomeada pode usar só o Notion. Outras organizações compartilhadas também podem usar o Linear. Workspaces pessoais não podem usar nenhum dos dois.

Cada regra aceita `mode` de `all` (padrão) ou `allow-list` com `keys` do catálogo. Endereços personalizados são bloqueados, a menos que listados exatamente em `custom_urls` ou permitidos por `allow_custom: true`. Este último com `all` permite todo servidor. Conexões restritas do catálogo precisam corresponder exatamente à URL do catálogo. Para entradas variáveis ou privadas, defina um mapa `endpoints` de nível superior da chave do catálogo para URL exata. Mantenha credenciais fora deste arquivo.

A conferência cobre criação, login, sondagens, publicação de agente, chamadas de fluxo de trabalho, MCP Apps e ferramentas de agente em execuções de chat e API. Uma conexão bloqueada mantém suas credenciais e ainda pode ser removida. Permissões existentes e conferências de rede de saída ainda se aplicam. O servidor da plataforma no processo e contas conectadas nativas são separados.

### Como o catálogo é mantido { #how-the-catalog-is-kept }

A promessa decai. O servidor de referência oficial do Postgres foi arquivado para fora de
`modelcontextprotocol/servers` em 2025 e este catálogo continuou ligando para ele, de modo que
a única coisa que a entrada oferecia a um leitor era um 404. Em outubro de 2026, o Linear tinha
saído de `/sse`, o Pipedrive para um novo host, e doze entradas curadas tinham um servidor hospedado
que ninguém tinha anotado. De modo que todo servidor listado é agora chamado, do jeito que uma
primeira conexão o chama, por um comando:

```bash
uv run agenticos cmd mcp-catalog-check --report catalog-check.md
```

Ele envia a cada servidor o handshake MCP sem uma credencial e registra o que
aconteceu: ele respondeu e listou suas ferramentas (**open** (aberto), com quantas só leem),
ele recusou e publica metadados OAuth (**sign in** (entrar)), ele recusou sem esses
metadados (**token**), ou ele não respondeu como um servidor MCP de forma alguma
(**unreachable** (inacessível), **broken** (quebrado), ou **refused** (recusado) para um endereço dentro de uma rede).
Duas listagens do registro num endereço são um servidor, e o nome mais curto é
mantido. Nada entra em lugar nenhum: se as ferramentas funcionam uma vez conectado é o
próprio teste da conexão.

O que ele encontrou aparece nos cartões. Um servidor que respondeu diz **Checked** (Conferido) com
a data, e suas contagens de ferramentas onde ele as listou. Um servidor curado que não
respondeu diz isso em vermelho e continua listado, porque alguém o escolheu; uma listagem espelhada
que não respondeu, ou que repete outra, não é mais oferecida. Uma
entrada curada que promete OAuth e não publicou os metadados para isso não é
marcada como conferida, porque seu **Connect** (Conectar) é o botão que falharia.

A conferência roda antes de cada release com `--snapshot`, que escreve
`app/core/catalog/mcp_checks.json`; `make platform-bootstrap` o semeia, de modo que uma nova
implantação começa a partir daquilo contra o que a release foi conferida. Rode o comando numa
implantação para conferir de novo; seus próprios resultados são mantidos sobre os embutidos.
`--source catalog` confere só a lista curada em cerca de dez segundos; o registro inteiro
leva alguns minutos. O relatório lista cada entrada curada com o que ela
declara, o que foi encontrado e por que uma não passou.

`(auto-hospedado)` abaixo significa que a entrada descreve o servidor, mas você fornece a URL:
ou porque ele roda na sua própria infraestrutura, ou porque o fornecedor emite um
endpoint por conta.

### Desenvolvimento { #development }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| GitHub | token | `https://api.githubcopilot.com/mcp/` |
| Cloudflare docs | nenhuma | `https://docs.mcp.cloudflare.com/mcp` |
| battle.training | nenhuma | `https://api.battle.training/mcp` |
| GitLab | token | auto-hospedado |
| Postman | token | `https://mcp.postman.com/mcp` |
| Vercel | oauth | `https://mcp.vercel.com/` |
| Netlify | oauth | `https://mcp.netlify.com/mcp` |
| Railway | token | `https://mcp.railway.app/mcp` |
| Floo | token | `https://api.getfloo.com/mcp` |
| Replit | oauth | `https://mcp.replit.com/server/mcp` |
| Hugging Face | token | `https://huggingface.co/mcp` |
| Buildkite | oauth | `https://mcp.buildkite.com/mcp` |
| Semgrep | token | `https://mcp.semgrep.ai/mcp` |
| Clerk | oauth | `https://mcp.clerk.com/mcp` |
| WorkOS | oauth | `https://mcp.workos.com/mcp` |
| Render | token | `https://mcp.render.com/mcp` |
| CircleCI | oauth | `https://mcp.circleci.com/v1/mcp` |

### Gerenciamento de projetos { #project-management }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| Linear | oauth | `https://mcp.linear.app/mcp` |
| Jira & Confluence | oauth | `https://mcp.atlassian.com/v1/sse` |
| Asana | oauth | `https://mcp.asana.com/sse` |
| ClickUp | oauth | `https://mcp.clickup.com/mcp` |
| Trello | oauth | `https://mcp.trello.com/v1` |
| Todoist | oauth | `https://ai.todoist.net/mcp` |
| monday.com | oauth | `https://mcp.monday.com/mcp` |

### Dados e análises { #data-and-analytics }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| PostgreSQL | token | auto-hospedado |
| Supabase | token | `https://mcp.supabase.com/mcp` |
| Elasticsearch | token | auto-hospedado |
| Airtable | token | `https://mcp.airtable.com/mcp` |
| Snowflake | token | auto-hospedado |
| Databricks | token | auto-hospedado |
| Google BigQuery | oauth | `https://bigquery.googleapis.com/mcp` |
| PostHog | token | `https://mcp.posthog.com/mcp` |
| Mixpanel | token | `https://mcp.mixpanel.com/mcp` |
| Google Analytics 4 | token | auto-hospedado |
| Neon | oauth | `https://mcp.neon.tech/mcp` |
| Amplitude | token | `https://mcp.amplitude.com/mcp` |
| Firecrawl | token | `https://mcp.firecrawl.dev/mcp` |
| Exa | token | `https://mcp.exa.ai/mcp` |
| Tavily | token | `https://mcp.tavily.com/mcp` |
| Bright Data | token | `https://mcp.brightdata.com/mcp` |
| Qdrant | nenhuma | `https://mcp.qdrant.tech/mcp` |
| Statsig | token | `https://api.statsig.com/v1/mcp` |

### Comunicação, suporte, conhecimento { #communication-support-knowledge }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| Slack | oauth | `https://mcp.slack.com/mcp` |
| Microsoft Work IQ | oauth | `https://workiq.svc.cloud.microsoft/mcp` |
| Google Workspace (auto-hospedado) | oauth | auto-hospedado |
| Microsoft 365 (auto-hospedado) | oauth | auto-hospedado |
| Zoom | oauth | auto-hospedado |
| Intercom | oauth | `https://mcp.intercom.com/sse` |
| Notion | oauth | `https://mcp.notion.com/mcp` |
| GitBook | token | `https://mcp.gitbook.com/mcp` |
| Sanity | token | `https://mcp.sanity.io/mcp` |
| DeepWiki | nenhuma | `https://mcp.deepwiki.com/mcp` |
| Health Vietnam | nenhuma | `https://healthvietnam.com/mcp` |
| Supermemory | token | `https://mcp.supermemory.ai/mcp` |
| Contentful | token | `https://mcp.contentful.com/mcp` |
| Storyblok | token | `https://mcp.storyblok.com/mcp` |
| Vapi | token | `https://mcp.vapi.ai/mcp` |

### Finanças, vendas, comércio { #finance-sales-commerce }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| Stripe | token | `https://mcp.stripe.com` |
| PayPal | oauth | `https://mcp.paypal.com/sse` |
| Xero | oauth | `https://mcp.xero.com/mcp` |
| HubSpot | oauth | `https://mcp.hubspot.com/` |
| Shopify | oauth | auto-hospedado |
| Attio | oauth | `https://mcp.attio.com/mcp` |
| Pipedrive | oauth | `https://mcp.pipedrive.ai/mcp` |
| Lusha | oauth | `https://mcp.lusha.com` |

### Observabilidade { #observability }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| Sentry | oauth | `https://mcp.sentry.dev/mcp` |
| [LogBrew](https://docs.logbrew.co/guides/mcp) | oauth | `https://logbrew.co/mcp` |
| Grafana | token | `https://mcp.grafana.com/mcp` |
| PagerDuty | oauth | `https://mcp.pagerduty.com/mcp` |
| Datadog | token | `https://mcp.datadoghq.com/api/unstable/mcp-server/mcp` |
| Pydantic Logfire | token | `https://logfire-us.pydantic.dev/mcp` |
| LangSmith | token | `https://api.smith.langchain.com/mcp` |
| Honeycomb | token | `https://mcp.honeycomb.io/mcp` |
| New Relic | token | `https://mcp.newrelic.com/mcp` |

### Marketing e design { #marketing-and-design }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| Mailchimp | oauth | `https://ai-inc.mailchimp.com/claude/mcp/v2` |
| Resend | token | `https://mcp.resend.com/mcp` |
| Webflow | oauth | `https://mcp.webflow.com/mcp` |
| Wix | oauth | `https://mcp.wix.com/mcp` |
| WordPress.com | oauth | `https://public-api.wordpress.com/wpcom/v2/mcp/v1` |
| Semrush | oauth | `https://mcp.semrush.com/v1/mcp` |
| Meta Ads | oauth | `https://mcp.facebook.com/ads` |
| Google Ads | token | auto-hospedado |
| Similarweb | token | `https://mcp.similarweb.com/mcp` |
| Figma | oauth | `https://mcp.figma.com/mcp` |
| Miro | oauth | `https://mcp.miro.com/mcp` |
| Lucid | oauth | `https://mcp.lucid.app/mcp` |
| Excalidraw | nenhuma | `https://mcp.excalidraw.com/mcp` |
| Canva | oauth | `https://mcp.canva.com/mcp` |
| Mint | oauth | `https://mcp.mint.gg/mcp` |
| Klaviyo | oauth | `https://mcp.klaviyo.com/mcp` |

### Automação, armazenamento, produtividade, mídia { #automation-storage-productivity-media }

| Servidor | Autenticação | URL |
| --- | --- | --- |
| Zapier | oauth | `https://mcp.zapier.com/api/mcp/mcp` |
| Make | token | auto-hospedado |
| n8n | token | auto-hospedado |
| Box | oauth | `https://mcp.box.com/mcp` |
| Dropbox | oauth | `https://mcp.dropbox.com/mcp` |
| Calendly | oauth | `https://mcp.calendly.com/` |
| Typeform | oauth | `https://api.typeform.com/mcp` |
| SurveyMonkey | oauth | `https://mcp.surveymonkey.com/mcp` |
| QuestionPunk | oauth | `https://app.questionpunk.com/api/v1` |
| DeepL | oauth | `https://mcp.deepl.com/v1/mcp` |
| ElevenLabs | oauth | `https://api.elevenlabs.io/v1/mcp` |
| Magic Hour | token | `https://mcp.magichour.ai/?profile=core` |
| Fireflies | token | `https://mcp.fireflies.ai/mcp` |
| Egnyte | oauth | `https://mcp-server.egnyte.com/mcp` |
| Apify | token | `https://mcp.apify.com` |
| Tally | token | `https://api.tally.so/mcp` |
| Pipedream | oauth | `https://mcp.pipedream.net/v2` |
| Composio | token | auto-hospedado |
| Activepieces | token | `https://mcp.activepieces.com/mcp` |
| Cal.com | token | `https://mcp.cal.com/mcp` |


### Qualquer outra coisa { #anything-else }

**Smithery** — token — `https://mcp.smithery.ai/mcp`. Um gateway de registro: os
servidores acessados por meio dele são o que quer que aquela conta tenha instalado no Smithery,
de modo que o que o agente pode fazer é decidido lá, e não aqui.

**Custom server** — qualquer servidor MCP acessível por URL. Suas ferramentas são introspectadas ao
conectar, e nada sobre ele precisa estar no catálogo primeiro. O catálogo poupa
alguém de uma busca de URL; ele não é uma trava.

Digitar o endereço de um servidor personalizado pergunta a ele se as pessoas podem entrar: a mesma
descoberta que um fluxo OAuth roda (RFC 9728, depois RFC 8414), não registrando nada,
por meio de `POST /api/v1/me/mcp-connections/probe`. Quando ele pode, **OAuth** é escolhido
para você e Connect (Conectar) abre seu login; quando ele não registra aplicativos ele mesmo, a
caixa de diálogo pede um ID de cliente e segredo feitos no provedor; quando ele não publica nenhum
metadado OAuth, um token ou nenhuma credencial é deixado como a escolha.

Para adicionar uma entrada à lista, veja
[Adicionar um servidor ao catálogo MCP](howto/add-mcp-server.md).

<a id="outlook-setup"></a>

### Microsoft 365 e Outlook { #microsoft-365-and-outlook }

Duas entradas do catálogo têm acesso ao Microsoft 365, e elas fazem trabalhos diferentes.

**Microsoft 365 (auto-hospedado)** é
[`softeria/ms-365-mcp-server`](https://github.com/softeria/ms-365-mcp-server), um
servidor que você roda com `--http` e um aplicativo registrado no Microsoft Entra. Ele busca
e lê e-mail do Outlook, cria rascunhos de resposta numa conversa, os envia, e gerencia
eventos de calendário. Adicione `--org-mode` para ter acesso a caixas de correio compartilhadas e o Teams. Insira seu
endereço, terminando em `/mcp`; cada conexão entra como uma conta Microsoft. Um
host na sua própria rede precisa de `OUTBOUND_PRIVATE_ALLOWLIST` ou `MCP_ALLOWED_HOSTS`,
como acima. Esta é a entrada que um fluxo de trabalho usa para responder e-mail: veja
[responder e-mail com um rascunho aprovado](howto/answer-mail-with-approved-draft.md).

**Microsoft Work IQ** é o próprio servidor hospedado da Microsoft, para perguntar entre e-mail,
reuniões, chats e arquivos numa chamada. Ele difere no que permite:

- Ele bloqueia mudanças — criar, atualizar, enviar — até um administrador do tenant as permitir
  por política.
- Ele é cobrado em Copilot Credits e responde 25 resultados por padrão.
- Ele entra nas pessoas só com Microsoft Entra, como a pessoa que conecta: registre
  um aplicativo com a permissão Work IQ e a URL de redirecionamento deste
  console, que a caixa de diálogo de conexão mostra, depois insira seu ID de cliente
  quando você conectar. O Entra não registra nenhum cliente na hora, de modo que o ID de cliente
  não é opcional.

Os servidores Work IQ por aplicativo — Mail, Calendar, Teams, SharePoint, OneDrive
e Word — não estão mais no catálogo, porque a Microsoft os mantém só para
compatibilidade. Uma conexão já feita a um continua funcionando, pelo seu endereço. Um
agente que vincula um como o serviço próprio de cada pessoa é recusado na sua próxima publicação:
vincule **Microsoft 365 (auto-hospedado)** ou **Microsoft Work IQ** em vez disso.

### Gmail e Google Workspace { #gmail-and-google-workspace }

### Escolher MCP ou capacidades Google embutidas { #choose-mcp-or-built-in-google-capabilities }

Para operações de Gmail, Calendar, Drive, Docs, Sheets e Slides já cobertas pelo AgenticOS, comece com as [capacidades embutidas](integrations.md). Elas chamam APIs comuns do Google e não exigem o Developer Preview hospedado de MCP do Google nem um cliente OAuth de agente de IA. Um administrador configura o Google uma vez em **Cofre → Integrations**; cada pessoa então conecta contas em **Controles do chat → Preferences → Your accounts** ou **Integrations** (Integrações) (`/mcp-servers`), onde serviços embutidos aparecem primeiro. Agentes podem, em vez disso, usar contas da organização explicitamente selecionadas. Várias contas podem ser conectadas.

Os servidores MCP hospedados do Google Workspace são outra opção, mas a integração tem pré-requisitos extras: associação ao Developer Preview, APIs de produto e MCP, um cliente OAuth marcado para um agente movido a IA, e o callback correto. Admissão à prévia e aprovações de administrador podem atrasar a configuração; não prometa acesso imediato nem um tempo de espera fixo. Servidores MCP do Workspace auto-hospedados ou de terceiros têm sua própria configuração e não são o mesmo serviço de prévia. Veja [os requisitos de configuração de MCP do Google](https://developers.google.com/workspace/guides/configure-mcp-servers).

A verificação OAuth é separada da admissão ao MCP. Aplicativos externos usando escopos sensíveis ou restritos podem precisar de revisão do Google; exceções incluem uso interno, pessoal e de teste elegível. Escopos restritos também podem exigir uma avaliação de segurança. Esses requisitos podem se aplicar também a capacidades nativas: elas não são um desvio de verificação. Veja [verificação de escopo sensível](https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification) e [verificação de escopo restrito](https://developers.google.com/identity/protocols/oauth2/production-readiness/restricted-scope-verification). Confira o status real do aplicativo, em vez de alegar que toda conexão precisa esperar por revisão.

Ao ajudar alguém a conectar o Google, identifique a operação e de quem são as contas que ela deveria usar. Prefira uma capacidade nativa existente quando ela cobre aquela operação; proponha MCP para ferramentas adicionais, um servidor já configurado ou uma preferência por MCP. Confira os vínculos reais do agente e o acesso à conta antes de prometer uma ação. Se o acesso estiver faltando, direcione o administrador à configuração do provedor ou a pessoa a conectar sua própria conta. Uma capacidade entregue no AgenticOS não significa que ela está habilitada ou conectada para aquele agente.

### Servidores remotos oficiais do Google { #official-google-remote-servers }

O catálogo inclui os servidores hospedados do Google Workspace: Gmail, Calendar, Drive,
Docs, Sheets, Slides, Chat, People, Classroom e Universal Search. Estes são
serviços Developer Preview, separados da integração auto-hospedada do Workspace.
Entre no programa de prévia do Google, habilite a API do produto e o serviço MCP, e crie
um cliente OAuth web marcado para um agente movido a IA. Registre o callback exato
mostrado na caixa de diálogo de conexão e insira o ID de cliente e o segredo lá. O Chat
também exige um aplicativo Chat configurado; o Classroom exige uma turma de teste e um aluno.
Veja [o guia de configuração do Workspace do Google](https://developers.google.com/workspace/guides/configure-mcp-servers).

Conexões MCP hospedadas pelo Google abrem a configuração de cliente exigida antes do login, inclusive a URL de callback e um link para o guia de configuração do Google. Tanto o ID de cliente quanto o segredo são exigidos; o AgenticOS não tenta registro automático de cliente no Google. Outros provedores que rejeitam o registro devolvem instruções de recuperação, em vez de uma rejeição genérica.

Entradas de nuvem incluem BigQuery, Cloud Storage, Cloud Run, Compute Engine, GKE,
Firestore, Cloud SQL, Spanner, Logging, Monitoring e mais. Habilite as APIs de cada serviço
e conceda à conta MCP Tool User, além dos seus papéis IAM específicos do produto.
Consulte o guia vinculado para disponibilidade, cobrança e restrições regionais.
O Secure Source Manager é por padrão revisão de código US Central, e o Gemini Enterprise
Agent Platform, seu conjunto de ferramentas generate; edite o endpoint para outra região ou conjunto de ferramentas documentado. [O diretório do Google](https://docs.cloud.google.com/mcp/supported-products)
também lista serviços cujos endpoints ou autenticação ainda não estão incluídos aqui.

O OAuth do Google requisita acesso offline e consentimento novo para que a conta possa receber
um token de renovação. Reconecte uma conta Google existente se ela não tiver um. Handshake público
e descoberta de ferramentas não significam que ferramentas podem acessar dados da conta anonimamente:
a auditoria do catálogo confere metadados OAuth também. Entradas do catálogo aparecem em instalações existentes
depois de atualizar e reiniciar; contas são conectadas explicitamente,
e URLs e credenciais de conexão existentes são preservadas.

| Servidor | Endpoint oficial |
| --- | --- |
| Gmail | `https://gmailmcp.googleapis.com/mcp/v1` |
| Google Calendar | `https://calendarmcp.googleapis.com/mcp/v1` |
| Google Chat | `https://chatmcp.googleapis.com/mcp/v1` |
| Google Classroom | `https://classroommcp.googleapis.com/mcp/v1` |
| Google Docs | `https://docsmcp.googleapis.com/mcp/v1` |
| Google Drive | `https://drivemcp.googleapis.com/mcp/v1` |
| Google People API | `https://people.googleapis.com/mcp/v1` |
| Google Sheets | `https://sheetsmcp.googleapis.com/mcp/v1` |
| Google Slides | `https://slidesmcp.googleapis.com/mcp/v1` |
| Google Workspace Universal Search | `https://workspacemcp.googleapis.com/mcp/v1` |
| Google API keys | `https://apikeys.googleapis.com/mcp` |
| Google Agent Registry | `https://agentregistry.googleapis.com/mcp` |
| Google Agent Search | `https://discoveryengine.googleapis.com/mcp` |
| Google AlloyDB for PostgreSQL | `https://alloydb.googleapis.com/mcp` |
| Google Android Management API | `https://androidmanagement.googleapis.com/mcp` |
| Google Apigee API hub | `https://apihub.googleapis.com/mcp` |
| Google App Lifecycle Manager | `https://saasservicemgmt.googleapis.com/mcp` |
| Google App Topology | `https://apptopology.googleapis.com/mcp` |
| Google Audit Manager | `https://auditmanager.googleapis.com/mcp` |
| Google Backup and DR Service | `https://backupdr.googleapis.com/mcp` |
| Google BigQuery Data Transfer Service | `https://bigquerydatatransfer.googleapis.com/mcp` |
| Google BigQuery Migration Service | `https://bigquerymigration.googleapis.com/mcp` |
| Google Bigtable | `https://bigtableadmin.googleapis.com/mcp` |
| Google Capacity Planner | `https://capacityplanner.googleapis.com/mcp` |
| Google Cloud Asset Inventory | `https://cloudasset.googleapis.com/mcp` |
| Google Cloud CLI | `https://cloudcli.googleapis.com/mcp` |
| Google Cloud Location Finder | `https://cloudlocationfinder.googleapis.com/mcp` |
| Google Cloud Logging | `https://logging.googleapis.com/mcp` |
| Google Cloud Monitoring | `https://monitoring.googleapis.com/mcp` |
| Google Cloud NetApp Volumes | `https://netapp.googleapis.com/mcp` |
| Google Cloud Quotas | `https://cloudquotas.googleapis.com/mcp` |
| Google Cloud Run | `https://run.googleapis.com/mcp` |
| Google Cloud SQL | `https://sqladmin.googleapis.com/mcp` |
| Google Cloud Storage | `https://storage.googleapis.com/storage/mcp` |
| Google Cloud Support API | `https://cloudsupport.googleapis.com/mcp` |
| Google Cloud Trace | `https://cloudtrace.googleapis.com/mcp` |
| Google Compute Engine | `https://compute.googleapis.com/mcp` |
| Google Database Center | `https://databasecenter.googleapis.com/mcp` |
| Google Database Migration Service | `https://datamigration.googleapis.com/mcp` |
| Google Dataform | `https://dataform.googleapis.com/mcp` |
| Google Datastream | `https://datastream.googleapis.com/mcp` |
| Google Developer Connect | `https://developerconnect.googleapis.com/mcp` |
| Google Developer Knowledge API | `https://developerknowledge.googleapis.com/mcp` |
| Google Error Reporting | `https://clouderrorreporting.googleapis.com/mcp` |
| Google Filestore | `https://file.googleapis.com/mcp` |
| Google Firebase SQL Connect | `https://firebasedataconnect.googleapis.com/mcp` |
| Google Firestore | `https://firestore.googleapis.com/mcp` |
| Google GKE | `https://container.googleapis.com/mcp` |
| Google Gemini Cloud Assist | `https://geminicloudassist.googleapis.com/mcp` |
| Google Gemini Enterprise Agent Platform | `https://aiplatform.googleapis.com/mcp/generate` |
| Google Home Developer | `https://homedevelopers.googleapis.com/mcp` |
| Google Identity and Access Management | `https://iam.googleapis.com/mcp` |
| Google Knowledge Catalog | `https://dataplex.googleapis.com/mcp` |
| Google Managed Service for Apache Kafka | `https://managedkafka.googleapis.com/mcp` |
| Google Managed Service for Apache Spark | `https://dataproc.googleapis.com/mcp` |
| Google Maps Grounding Lite | `https://mapstools.googleapis.com/mcp` |
| Google Memorystore | `https://redis.googleapis.com/mcp` |
| Google Network Intelligence Center | `https://networkmanagement.googleapis.com/mcp` |
| Google Oracle Database@Google Cloud | `https://oracledatabase.googleapis.com/mcp` |
| Google Organization Policy Service | `https://orgpolicy.googleapis.com/mcp` |
| Google Pay and Wallet | `https://paydeveloper.googleapis.com/mcp` |
| Google Personalized Service Health | `https://servicehealth.googleapis.com/mcp` |
| Google Policy Assist | `https://policyassist.googleapis.com/mcp` |
| Google Policy Troubleshooter | `https://policytroubleshooter.googleapis.com/mcp` |
| Google Pub/Sub | `https://pubsub.googleapis.com/mcp` |
| Google Recommender | `https://recommender.googleapis.com/mcp` |
| Google Resource Manager | `https://cloudresourcemanager.googleapis.com/mcp` |
| Google Secure Source Manager | `https://securesourcemanager.us-central1.rep.googleapis.com/mcp/code_review` |
| Google Security Command Center Management | `https://securitycentermanagement.googleapis.com/mcp/manage-services` |
| Google Service Metadata API | `https://cloud.googleapis.com/mcp` |
| Google Spanner | `https://spanner.googleapis.com/mcp` |
| Google Stitch | `https://stitch.googleapis.com/mcp` |
| Google Unified Maintenance | `https://maintenance.googleapis.com/mcp` |


Serviços do catálogo usam marcas de marca embutidas, inclusive ícones distintos de aplicativo Workspace. Entradas do registro sem um logo fornecido usam um pictograma de serviço ou categoria, como um calendário para CalendarMCP. Conexões privadas, não classificadas, retêm um monograma. Renderizar esses ícones não requisita favicons de terceiros.

**Google Workspace (auto-hospedado)** é
[`taylorwilsdon/google_workspace_mcp`](https://github.com/taylorwilsdon/google_workspace_mcp),
rodado com `--transport streamable-http` e `MCP_ENABLE_OAUTH21=true`, usando seu próprio
cliente OAuth do Google. Ele busca e lê Gmail, rascunha e envia e-mail numa
conversa, e trabalha com Calendar, Drive e Sheets. Insira seu endereço, terminando em
`/mcp`; cada conexão entra como uma conta Google. [Responder e-mail com um rascunho aprovado](howto/answer-mail-with-approved-draft.md)
o mostra respondendo e-mail a partir de um fluxo de trabalho.

O Outlook também está disponível por meio de serviços MCP de terceiros. O registro embutido
inclui entradas Mintive (antes MintMCP) para e-mail e calendário:

| Entrada do registro | URL do servidor |
| --- | --- |
| `com.mintmcp/outlook-email` | `https://outlook-email.mintmcp.com/mcp` |
| `com.mintmcp/outlook-calendar` | `https://outlook-calendar.mintmcp.com/mcp` |


Busque no catálogo MCP a entrada ou adicione sua URL como um servidor personalizado. Siga
as [instruções de configuração do provedor](https://mintive.com/servers), configure
a conta e a autorização, depois teste a conexão e selecione as ferramentas
que o agente pode usar. Disponibilidade, permissões e quaisquer cobranças de serviço dependem
daquele provedor. Uma listagem do registro não é um teste de ponta a ponta do AgenticOS do
serviço. Revise os modos de aprovação abaixo antes de habilitar ferramentas de escrita.

## AgenticOS como um servidor MCP { #agenticos-as-an-mcp-server }

Tudo acima é a plataforma chamando outros servidores. Ela também é um: **`/mcp`**
no host da API fala MCP por HTTP em fluxo, de modo que Claude Code, Claude Desktop
ou qualquer cliente MCP pode operar a organização — listar e criar agentes, executá-los,
ler execuções e seu custo, preencher e buscar bases de conhecimento, convidar membros.

O servidor é construído sobre [FastMCP](https://gofastmcp.com): ele atende o protocolo
e os endpoints OAuth 2.1, e o AgenticOS fornece as ferramentas e toda decisão
atrás de um login.

O cliente entra pelo navegador: ele se registra, abre a
página de consentimento do console, onde você escolhe a organização e o que ele pode fazer,
e recebe um token que dura uma hora e se renova. Nenhuma chave é colada em
lugar nenhum.

O registro não precisa de credencial, de modo que ele é limitado por endereço como o login,
e um cliente com o qual ninguém concluiu o login é esquecido depois de um dia.

No console, **Configurações → MCP clients** mostra a URL deste servidor e o comando ou configuração exato para Claude Code, Codex, Claude Desktop, Cursor e VS Code, para ambas as maneiras de entrar.

```bash
claude mcp add --transport http agenticos https://<your-deployment>/mcp
```

Ou conecte com uma [chave de API da organização](api.md#organization-api-keys), para um
cliente que não pode abrir um navegador:

```bash
claude mcp add --transport http agenticos https://<your-deployment>/mcp \
  --header "Authorization: Bearer $AGENTICOS_KEY"
```

A conexão age como o membro que emitiu a chave, dentro das permissões da chave.
Cada ferramenta é uma chamada à [API pública](api.md) feita com aquela chave,
de modo que ela é recusada, limitada por taxa e auditada exatamente como a mesma requisição por HTTP
seria; uma recusa esperada devolve um envelope de erro explícito informando a permissão faltante.

Aprovar rotinas e vigias pessoais exige o escopo explícito `personal:consent`, selecionado em **Custom** (Personalizado) ao emitir uma chave ou autorizar um cliente MCP. Ele é excluído de toda predefinição, inclusive **Full access** (Acesso total). A confirmação permite que a credencial aprove rotinas e vigias persistentes usando suas conexões e dados pessoais; escopos comuns `agents:run` e `runs:view` não. Chaves e autorizações MCP existentes não ganham consentimento pessoal automaticamente.

Conferências de conexão atualizam ferramentas descobertas e status. `test_my_connection`, portanto, exige uma confirmação nova em toda chamada.

| Ferramenta | Precisa |
| --- | --- |
| `whoami` | — |
| `list_agents`, `get_agent`, `list_capabilities`, `get_capability`, `list_models`, `search_mcp_servers` | `agents:view` |
| `create_agent_draft` | `agents:create` |
| `update_agent_draft`, `test_agent_draft` | `agents:edit` |
| `list_sandbox_connections`, `list_sandbox_runtimes`, `get_sandbox_policy` | `connections:view` |
| `list_org_connections` | `mcp:manage` |
| `list_mcp_connection_tools`, `get_mcp_connection_tool` | `mcp:manage` (organização); próprias conexões pessoais (chave: `agents:run`) |
| `publish_agent` | `agents:publish` naquele agente |
| `discard_agent_draft` | `agents:edit`, num rascunho seu que nunca foi publicado |
| `run_agent` | `agents:run` |
| `list_routines` | `agents:view` |
| `create_routine`, `run_routine_now` | `agents:run` no agente; na própria execução de um agente, `create_routine` pode deixar `agent_id` de fora para significar aquele agente |
| `update_routine`, `delete_routine` | o criador da rotina, ou `agents:edit` no seu agente |
| `list_runs`, `get_run`, `read_run_transcript`, `read_run_tool_call`, `read_conversation`, `read_conversation_tool_call`, `list_conversations`, `get_spend` | `runs:view` |
| `report_run_outcome` | `runs:view`, `agents:run`; roda sem perguntar só numa conversa com a pessoa para quem o agente roda, e pergunta para toda chamada em qualquer outro lugar, um projeto ou chat compartilhado incluído, já que um rótulo vira evidência de avaliação |
| `create_conversation` | `agents:run` |
| `update_proactivity_settings` | `org:settings`, `budgets:manage` |
| `list_knowledge_bases`, `search_knowledge` | `collections:view` |
| `list_embedding_models` | — |
| `create_knowledge_base` | `collections:create` Para uma base de conhecimento ou agente privado, passe `visibility="private"` para `create_knowledge_base` ou `create_agent_draft`. Ambos são por padrão de visibilidade da organização. |
| `import_project_files_into_knowledge_base` | Ler o projeto e editar a base. Passe até 25 caminhos para copiar os originais. Confira `get_knowledge_ingestion` e estados individuais de documento para falhas. |
| `inspect_project_csv`, `import_project_csv_batch` | Use `inspect_project_csv` num chat privado ou a ferramenta de Projetos `inspect_current_project_csv` num chat de projeto. Inspecione o cabeçalho e o resumo, depois mapeie colunas e crie até 200 linhas por chamada com acesso de edição à tabela. O modelo recebe contagens e números de linhas rejeitadas. Siga `next_offset` até nulo. O inspetor detecta um delimitador ponto e vírgula. Para também usar uma coluna obrigatória como a chave do registro, mapeie seu ID e passe o mesmo ID como `external_id_from`. |
| `add_document` | `collections:edit` |
| `list_skills` | `skills:view` |
| `create_skill` | `skills:create` |
| `get_skill`, `list_skill_versions`, `get_skill_version` | `skills:view`; agentes que o chamador não pode ver são só contados |
| `update_skill`, `add_skill_resource` | `skills:edit` |
| `list_skill_improvements`, `get_skill_improvement` | `skills:view` e `runs:view` |
| `estimate_skill_improvement`, `start_skill_improvement`, `estimate_next_skill_improvement_step`, `run_next_skill_improvement_step`, `retry_skill_improvement_step`, `accept_skill_improvement`, `end_skill_improvement` | acesso de edição à skill e `runs:view`; fixar os agentes piores também `agents:publish` em cada um |
| `change_skill_version` | acesso de edição ao agente; entrar no ar também `agents:publish` |
| `list_skills_behind_main` | `skills:view` |
| `estimate_skill_update_check`, `start_skill_update_check`, `estimate_skill_catch_up`, `start_skill_catch_up` | acesso de edição à skill e `runs:view`; uma conferência de atualização também acesso ao agente |
| `return_skill_fork_to_main` | acesso de edição a cada agente; entrar no ar também `agents:publish` |
| `list_context_files`, `get_context_file` | `context:view` |
| `create_context_file` | `context:create` |
| `update_context_file` | `context:edit` |
| `list_projects` | `projects:view` |
| `get_project` | acesso àquele projeto |
| `create_project` | `projects:create` |
| `list_members` | `members:view` |
| `invite_member` | `members:manage` e `roles:manage` |
| `list_pending_approvals` | — (as próprias chamadas de plataforma do chamador); a fila da organização com `approvals:decide`. Não oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `propose_plan` | — (mostra um plano e não muda nada; ele sempre pergunta, e sua aprovação cobre as chamadas listadas do plano, veja [governança](governance.md#plan-approval)) |
| `decide_approval` | `approvals:decide`, numa conexão conectada como uma pessoa; nunca na própria execução de um agente |
| `create_virtual_table_view`, `update_virtual_table_view`, `delete_virtual_table_view` | `tables:edit` na tabela; a visualização de outro membro, também `tables:edit` para toda tabela |
| `set_default_virtual_table_view`, `archive_virtual_table`, `restore_virtual_table`, `import_virtual_table_records` | `tables:edit` na tabela |
| `estimate_column_fill`, `get_column_fill`, `list_cells_to_review` | `tables:view` na tabela; uma estimativa precisa de acesso de edição à tabela da coluna. `get_column_fill` informa quem iniciou o preenchimento, quanto custou e por que parou, de modo que ele não é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `start_column_fill` | acesso de edição à tabela e `agents:run` no agente da coluna; sempre pergunta, e nenhum plano aprovado o cobre, já que cada célula é uma execução paga de agente |
| `stop_column_fill`, `keep_filled_cell` | acesso de edição à tabela |
| `list_record_revisions` | `tables:view` na tabela. Informa quem mudou um registro para o quê, de modo que ele não é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `restore_record_revision` | acesso de edição à tabela e a revisão que o chamador leu; sempre pergunta |
| `preview_column_type_change` | acesso de edição às colunas da tabela; não muda nada, e seu `losses` volta com `update_virtual_table_schema` para esvaziar o que não converte |
| `import_project_file_into_table`, `get_table_import`, `stop_table_import` | acesso ao arquivo de projeto e `tables:edit` na tabela; a importação sempre pergunta e roda em segundo plano. `get_table_import` cita as linhas que o arquivo recusou, de modo que ele não é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `get_sprint`, `read_calendar_view`, `read_timeline_view` | `tables:view` na tabela, cada camada e link lidos com o próprio acesso do chamador. As camadas de um calendário detêm as próprias tarefas e execuções de agente do chamador, de modo que `read_calendar_view` não é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `complete_sprint` | acesso de edição à tabela; sempre pergunta, e cada registro se move contra a revisão lida |
| `list_record_comments`, `comment_on_record` | `tables:view` na tabela; as menções de um comentário notificam só pessoas que podem abri-lo. `list_record_comments` não é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `delete_task` | acesso de edição ao quadro da tarefa |
| `repeat_task` | acesso à tarefa e `agents:run` no agente cuja rotina faz cada cópia; sempre pergunta. A rotina referencia a tarefa só pelo seu id e chama `copy_task`, de modo que o texto da tarefa nunca vira seu prompt. Cada ocorrência faz uma cópia, uma horária incluída, e uma ocorrência tentada de novo encontra a cópia que ela fez |
| `copy_task` | acesso de edição ao quadro da tarefa; o servidor copia a tarefa e devolve só o id da cópia; pergunta quando a cópia entrega trabalho a um agente |
| `list_project_files`, `read_project_file` | acesso ao projeto. Não oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `list_project_resources` | acesso ao projeto. Não oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro, já que leitores podem não ver todos os mesmos recursos vinculados. |
| `update_project`, `write_project_file`, `link_project_resources`, `unlink_project_resource` | acesso de edição ao projeto |
| `get_sharing`, `share_resource`, `unshare_resource`, `set_resource_visibility` | o direito de compartilhar aquele recurso; nunca um segredo, uma conexão MCP ou uma fonte de evento. `get_sharing` informa quem detém acesso, de modo que ele não é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `list_apps`, `get_app`, `list_app_versions` | acesso ao app. `list_apps` e `get_app` respondem com o link público de um app e `list_app_versions` com suas execuções e consentimentos, de modo que nenhum deles é oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `archive_app`, `restore_app` | acesso de edição ao app. A resposta deixa de fora o link público. |
| `archive_agent`, `restore_agent`, `set_agent_budget` | `agents:edit` no agente |
| `archive_workflow`, `restore_workflow` | `workflows:edit` no fluxo de trabalho |
| `remove_knowledge_document`, `remove_knowledge_source` | acesso de edição à base de conhecimento |
| `list_groups` | `members:view` |
| `create_group` | `members:manage` |
| `add_group_member`, `remove_group_member` | `members:manage`, ou liderar aquele grupo |
| `change_member_role` | `roles:manage`; nunca para owner |
| `start_mcp_connection` | `agents:view`; o login acontece na própria sessão de console da pessoa |
| `list_chat_apps` | `channels:manage`. Não oferecido num chat em grupo, um chat de projeto, um chat compartilhado ou uma conversa de registro. |
| `list_my_chat_accounts`, `get_my_agenda` | — (os próprios do chamador; não oferecido num chat em grupo, um chat de projeto ou um chat compartilhado, nem a uma execução iniciada com uma chave de API ou para o visitante de um chat publicado, onde nenhuma pessoa está ouvindo) |
| `list_my_connections`, `test_my_connection`, `set_my_language`, `set_my_profile` | — (os próprios do chamador; uma chave precisa de `agents:run` para `test_my_connection`) |
| `list_improvements`, `get_improvement` | `runs:view`, e acesso de leitura ao agente |
| `estimate_improvement`, `start_improvement`, `use_attempt`, `accept_improvement`, `estimate_next_improvement_step`, `run_next_improvement_step`, `estimate_improve_again`, `improve_again`, `end_improvement` | acesso de edição ao agente e `runs:view`; iniciar também `datasets:run`, publicar `agents:publish` |
| `list_datasets` | `datasets:view` |
| `get_eval_run` | `runs:view` |
| `estimate_knowledge_draft`, `draft_knowledge_topic` | `runs:view` e acesso de edição à base de conhecimento do tópico |
| `list_watches`, `delete_watch` | as próprias vigias do chamador |
| `create_watch`, `update_watch` | a própria pessoa — conectada, por meio de uma chave ou token MCP que ela emitiu, ou no seu chat privado; `agents:run` ao selecionar um agente |

A ferramenta `read_conversation` da plataforma omite turnos recusados por barreira de proteção (guardrail) e trechos de resposta citada. `list_conversations` omite conversas contendo turnos recusados,
de modo que um título gerado não pode repetir seu texto para um modelo. O console mantém a
transcrição completa para seu leitor autorizado.

As ferramentas Improve e de avaliação chamam rotas que ainda não fazem parte da API pública:
elas respondem ao Architect no aplicativo e a um cliente MCP conectado com OAuth, e
recusam uma chave de API da organização como uma rota do console faz. Elas são as
próprias ações do [assistente Improve](authoring.md#the-improve-wizard), de modo que suas conferências
se aplicam, e o Architect usa as que mudam algo só quando pedido.
Um cliente MCP pode iniciar, aceitar, publicar e encerrar sessões também; lá, o
próprio prompt de aprovação do cliente fica onde o cartão do Architect fica.

A descoberta de projeto com `list_projects` devolve só ids e nomes de projeto.
Leia as instruções e a configuração de um projeto selecionado com `get_project`.
Esta é uma operação somente leitura e roda sem aprovação sob `writes`, sujeita
ao acesso existente do chamador ao projeto.

Um agente pode ser construído de ponta a ponta aqui: rascunhado, editado, tentado como o rascunho não publicado
com `test_agent_draft` — uma execução de teste, orçada e registrada, recusada com o
motivo quando o rascunho não publicaria — e publicado com `publish_agent`,
que roda as conferências que o botão **Publicar** do console roda. O
`cron_expression` de uma rotina é avaliado em UTC. `set_my_language` troca o idioma do console
para o chamador (`en`, `pl` ou `de`) em todo dispositivo em que ele entra, e
`set_my_profile` salva seu papel e aquilo em que ele trabalha, o que é dito a todo agente
daí em diante. `create_skill` salva um procedimento que funcionou como uma
[skill (habilidade)](skills.md), para "make a skill of this" (faça uma skill disto).

Deliberadamente ausente: tocar numa credencial, e excluir um agente, uma tabela ou um
projeto. O que pode ser excluído é um rascunho de agente que seu chamador criou e nunca
publicou — o desfazer para um rascunho feito por engano — uma rotina, uma visualização salva, uma
tarefa, e o documento ou fonte de uma base de conhecimento; agentes, fluxos de trabalho, tabelas e
apps são arquivados e restaurados em vez disso.
Aplicativos conectados são listados em **Configurações → MCP clients**, onde
desconectar um encerra seu acesso e todo token que ele detém. Chamadas que mudam
algo esperam por aprovação, como [abaixo](#which-calls-wait-for-a-person) explica.

Ferramentas de rascunho aceitam vínculos de capacidade configurados, além de ids simples. Por
exemplo, `capabilities: [{id: sandbox, config: {backend: service,
include_execute: true}}]` dá a um agente de código um shell no host de sandbox padrão da organização. `list_capabilities` devolve cada `config_schema`;
`list_sandbox_connections`, `list_sandbox_runtimes` e `get_sandbox_policy`
identificam hosts disponíveis, aliases de runtime e limites de host antes de escolher configurações.
Uma sandbox só de arquivos (`state`) não pode executar comandos.

`update_agent_draft.add_capabilities` faz upsert de vínculos: campos omitidos retêm
seus valores, enquanto um `config` explicitamente fornecido substitui aquela configuração inteira.
Leia o rascunho atual primeiro para preservar configurações de que você ainda precisa. Ambas as ferramentas de rascunho
aceitam `mcp_servers`: ids de conexão da organização de
`list_org_connections`, ou chaves pessoais do catálogo de `search_mcp_servers`.
Um id de conexão pessoal nunca pertence a uma spec compartilhada. A lista de vínculos MCP é
substituída como um todo; `[]` desconecta todos. A criação também aceita `skill_ids` e
`collection_ids`. Testar e publicar retêm as mesmas regras de validação e aprovação.

### Dar isso a um agente { #giving-it-to-an-agent }

O mesmo servidor também é um vínculo MCP que qualquer agente pode ter, de modo que um agente pode responder
"o que falhou ontem" ou "quais agentes usam esta base de conhecimento" a partir dos
próprios registros da plataforma. No Builder, ele é o primeiro cartão em **Servidores MCP**,
nomeado por esta implantação; ligá-lo o vincula como
`mcp_servers: [{account: platform, approval: writes}]`.

- **Ele age como quem quer que o agente rode por.** Uma execução cunha uma credencial de curta duração
  detendo as permissões daquela pessoa, de modo que o agente de um Viewer (Leitor) pode ler o que o Viewer
  pode ler e criar nada. Nada novo é concedido, e onde ninguém está atrás
  da execução — um widget público, um agendamento agindo por ninguém — o vínculo está ausente.
- **Mudanças usam padrões confiáveis da plataforma.** Rascunhos e registros comuns rodam sem
  confirmação; ações consequentes e trabalho de tarefa de agente potencialmente novo perguntam.
  `set_my_language` e `set_my_preferences` não têm controle. Autores podem exigir
  confirmação para operações livres por padrão. Veja [as regras de aprovação](#which-calls-wait-for-a-person).

- **As ferramentas podem ser restringidas** nas configurações do cartão, que as agrupam pelo que
  elas trabalham — tabelas, tarefas, fluxos de trabalho, agentes, bases de conhecimento, skills,
  projetos, automações, apps, execuções, conexões e a conta — e marcam cada
  ferramenta que muda algo com um ícone que diz isso ao passar o mouse.
- **Cada ferramenta roda livremente ou pergunta primeiro.** O controle de um grupo define todas as suas
  ferramentas, e o escudo ao lado de uma ferramenta define aquela. A spec mantém a própria configuração de uma ferramenta
  no `tool_approval` do vínculo, indexada pelo nome da ferramenta; publicar
  recusa um nome que a plataforma não oferece. Deixar uma mudança rodar livremente é uma
  decisão sobre aquela ferramenta sozinha: o padrão do vínculo continua em `writes`, ou
  `all` uma vez que toda leitura pergunta, de modo que uma leitura que a plataforma adicionar depois também pergunta.
- **Algumas ferramentas sempre perguntam.** `invite_member` e `update_proactivity_settings`
  mudam quem tem autoridade na organização, e elas rodam com a autoridade
  da pessoa por quem o agente roda, não do seu autor — de modo que um agente que um Builder
  publica não pode convidar um Admin por meio da execução de um Owner sem perguntar. O escudo delas
  não pode ser desligado, e publicar recusa `never` em qualquer uma. Cada chamada
  aceita sua escolha explícita **Aprovar tudo** no chat web. Uma decisão de ferramenta lembrada, sozinha, não pode autorizá-la.
- **Algumas dessas podem rodar livremente numa conversa.** Uma ferramenta que a pessoa pode ver
  e desfazer — suas próprias rotinas e vigias, testes, arquivos de projeto, importações,
  sincronizações, uma edição a uma skill ou um arquivo Context, rodar um agente ou um fluxo de trabalho -
  pode ser definida para rodar livremente, e publicar aceita `never` nela. Ela então roda
  sem perguntar só numa conversa com a pessoa por quem o agente roda: seu próprio
  chat ou uma mensagem direta. Uma rotina, um gatilho, uma etapa de fluxo de trabalho, um chat em grupo,
  um chat de projeto, um chat compartilhado para edição, uma chave de API e um delegado ainda perguntam
  toda vez. Excluir uma rotina roda sem perguntar
  só para a própria da pessoa; a de qualquer outra pessoa pergunta. Publicação, compartilhamento, visibilidade,
  papéis, a organização, avaliações e melhoria nunca estão entre elas.

O modelo **AgenticOS** o vincula desta maneira, com aquelas ferramentas definidas para rodar livremente,, e assim faz todo agente criado do
zero, de modo que um agente pode consultar a plataforma — e configurar uma rotina, ou trocar o
idioma do console quando pedido — de fábrica.

Na própria execução de um agente, `whoami` também devolve `run_agent_id`, o agente ao qual a execução
pertence, e `create_routine` sem `agent_id` agenda aquele agente. Uma chave de API
ou um cliente MCP não tem esse agente e referencia um. Um delegado que o deixa de fora
agenda o agente para o qual sua credencial foi emitida, aquele que iniciou a execução.

### Ambientes de desktop, celular e locais { #desktop-mobile-and-local-environments }

O servidor MCP da plataforma explica as mesmas distinções de aplicativo e ambiente que execuções de agente: o Desktop pode usar uma pasta local aprovada, navegador, modelo ou serviço MCP HTTP selecionado para a conversa. O celular não fornece execução de desktop. Uma concessão nativa ainda é exigida; o MCP não pode escolher uma pasta nem conceder acesso em nome da pessoa.

`create_project` aceita `backend` (`auto`, `state`, `service`) e um `sandbox_connection_id` opcional para o workspace de servidor compartilhado. Seu backend devolvido não descreve uma seleção pessoal de Computer. Pastas locais continuam separadas de uploads compartilhados, e respostas de chat compartilhado ainda podem divulgar conteúdo local. O guia do Architect inclui as páginas Desktop, Mobile e Sandbox; cada execução é informada sobre os recursos locais realmente selecionados depois da validação.

## O que o MCP não lhe dá { #what-mcp-does-not-get-you }

- **Uma garantia de cobertura.** Entradas do catálogo são metadados. As ferramentas são do
  fornecedor, e elas podem mudar sob você entre um turno e o próximo.
- **Aprovação que sabe o que uma ferramenta faz.** A política `writes` de um vínculo confia
  no servidor para marcar suas ferramentas somente leitura; uma ferramenta marcada somente leitura que muda
  algo roda sem perguntar. Use `all` para um servidor que você não controla, e
  estreite `allowed_tools`. Veja [quais chamadas esperam](#which-calls-wait-for-a-person).
- **Atribuição de custo.** O que um servidor faz do seu próprio lado não está no
  [orçamento](governance.md#budgets) desta plataforma. Só os tokens do modelo estão.

## Recapitulação { #recap }

- Um servidor MCP é **uma URL que alguém colou**, e suas ferramentas aparecem sem um
  deploy.
- Conexões **pessoais** têm acesso ao assistente de um membro; só conexões da **organização**
  podem ser nomeadas por uma spec publicada.
- Todo endereço num fluxo OAuth é **conferido e fixado**, inclusive os que o
  servidor remoto escolheu.
- Um token nunca segue uma URL movida, uma conexão desativada não entrega nenhum, e
  excluir uma desregistra o que ela registrou.
- Um servidor inacessível é **pulado**, não levantado — o turno responde sem aquelas
  ferramentas.

A renovação OAuth detém uma transação curta e independente: ela trava e confere novamente a conta, rotaciona a credencial e faz commit antes de devolver um token. O cancelamento espera esta unidade assentar; uma reversão posterior de execução não pode desfazê-la. Se a persistência falhar depois que o provedor rotacionar, a requisição falha explicitamente e a conta pode precisar de autorização de novo. A consulta de caixa de correio detém um bloqueio consultivo separado por conta; cada caixa de correio faz commit do seu cursor junto com disparos enfileirados, e uma resposta malformada reverte só o trabalho daquela caixa de correio.

A admissão de saúde usa sua própria data/hora indexada. Renovar credenciais OAuth ou consultar uma caixa de correio não pode adiar a próxima conferência de saúde de um servidor. Servidores existentes entram na fila como nunca conferidos depois da migração.

## Construir fluxos de trabalho e tabelas { #workflow-and-table-tools }

O servidor MCP da plataforma também fornece ferramentas de fluxo de trabalho e Virtual Tables (tabelas virtuais). Comece com `list_workflow_definitions`, `get_workflow_definition`, `list_workflow_nodes` e `get_workflow_node`. Crie e salve grafos privados com `create_workflow_draft` e `update_workflow_draft`, preservando `expected_revision`. `test_workflow_draft` aceita um `entry_node_id` opcional; inspecione `get_workflow_execution` e `get_workflow_execution_steps` antes de alegar sucesso. Testar pode chamar APIs reais e escrever dados. `publish_workflow` ativa entradas configuradas, exige as permissões de publicação existentes, e retém segredos de assinatura de uso único do modelo. A publicação não assistida ainda exige uma sessão humana; uma chave de API não pode reter a autoridade de uma pessoa.

Use `get_workflow_input_schema` antes de `run_workflow` para inspecionar o contrato de entrada publicado
sem executá-lo. Ele aceita `workflow_id` e um `version_id` opcional,
devolvendo os mesmos contratos `input_schema` por entrada que o
[endpoint HTTP de descoberta](api.md#running-a-workflow). Selecione o `entry_node_id` pretendido
e envie `fields` correspondentes. Contratos JSON Schema Draft 2020-12,
campos simples legados e entradas sem tipo compartilham este formato de descoberta; a admissão
valida contra a versão admitida para a execução.

A ferramenta MCP devolve só entradas Manual/API que seu `run_workflow` pareado
pode iniciar. Contratos Form e Called by a workflow continuam disponíveis por meio de
descoberta HTTP para suas próprias superfícies de admissão.

`get_workflow_input_schema` recusa respostas acima de 32 KiB de JSON codificado,
inclusive todas as entradas devolvidas. Ele nunca devolve um contrato parcial. Inspecione
contratos maiores por meio do endpoint HTTP fora do contexto do modelo.

Para registros operacionais, use `list_virtual_tables`, `get_virtual_table`, `create_virtual_table`, `update_virtual_table_schema`, `query_virtual_table`, `add_virtual_table_record` e `update_virtual_table_record`. Escritas de esquema e registro preservam conferências de revisão. Todas as ferramentas usam a organização, permissões e concessões de recurso do chamador; escritas comuns de rascunho/registro usam os padrões confiáveis, enquanto mudanças de esquema, execução e publicação sempre perguntam. As skills workflow-builder e virtual-tables do Architect explicam escolher gatilhos, envolver uma API HTTP documentada quando a galeria MCP não tem uma integração, e vincular um fluxo de trabalho chamável publicado a um agente. Credenciais são configuradas na UI do cofre, nunca incorporadas em grafos ou saída do modelo.

Fluxos de trabalho e Tabelas usam o servidor MCP da plataforma AgenticOS como sua interface comum de ferramentas. Permita só as ferramentas de que um agente precisa.

`run_workflow` inicia um fluxo de trabalho publicado e devolve sua execução admitida; leia o resultado com `get_workflow_execution`, ou deixe-o: por padrão, o chamador é informado nas suas notificações quando ele termina. Ferramentas de tabela incluem `get_virtual_table_record`, `virtual_table_record_exists`, `upsert_virtual_table_record`, `delete_virtual_table_record` e `list_virtual_table_views`. Atualizações e exclusões usam a revisão lida, escritas comuns de registro rodam por padrão, enquanto a exclusão sempre pergunta e a execução de tarefa retém seu piso condicional. A listagem de visualizações salvas usa a mesma API pública autenticada e conferências de acesso à tabela. Vínculos legados de Workflows continuam editáveis. A capacidade Tables é removida: concessões armazenadas de app migram para `table_bindings`, e operações de tabela exigem uma conexão MCP explícita da plataforma.

Recusas esperadas da API devolvem um envelope `error` explícito com status HTTP, código, mensagem e detalhes seguros de campo. Esta é uma operação recusada, nunca uma escrita bem-sucedida. O envelope continua visível no histórico do chat; falhas inesperadas do servidor ainda usam erros MCP mascarados. Novos rascunhos de fluxo de trabalho podem usar `prepare_workflow_draft` para revisar sua tabela e grafo juntos. O `check_workflow_draft` somente leitura valida sem executar ações. Atualizar um Architect não modificado também instala e vincula suas skills workflow-builder e virtual-tables, preservando vínculos existentes e recusando sobrescrever mudanças pendentes de rascunho.

Para Architects personalizados existentes, rode `uv run agenticos cmd refresh-assistant --org <organization-id> --workflow-support`.

## Autoria de Context e skill { #context-and-skill-authoring }

Use `get_skill` antes de `update_skill`; campos omitidos retêm seus valores.
`add_skill_resource` anexa uma referência ou modelo de texto, não um script executado.
Descubra Context com `list_context_files`, inspecione seu corpo e modo com
`get_context_file`, e use `create_context_file` ou `update_context_file` para salvar
material permanente focado. Escolha `inject` para contexto de prompt em toda execução e `link`
para acesso sob demanda. Ambas as ferramentas de rascunho de agente aceitam `context_ids`; a lista fornecida
substitui a lista completa de vínculos. Editar um arquivo Context vinculado afeta a
próxima execução; mudar um vínculo de rascunho exige publicação. Permissões normais e
aprovações de escrita continuam em vigor.

`update_skill`, `add_skill_resource` e
`update_context_file` mudam o que agentes ao vivo leem na sua próxima execução, de modo que cada
chamada precisa da sua aprovação, a menos que você tenha selecionado **Aprovar tudo**. Criar uma nova skill ou arquivo Context roda por padrão.

### Autoridade da fonte da conta conectada { #connected-account-source-authority }

Uma conta Google conectada por meio do cliente OAuth de uma organização só pode ser usada naquela organização. O uso pessoal também exige vínculo atual. Rotacionar ou remover aquele cliente invalida a concessão copiada até a pessoa reconectar. Conexões, reconexões e desconexões de conta da organização são auditadas. Exportações pessoais incluem metadados da conta, nunca tokens ou segredos de cliente.

A migração `0293_connected_account_sources.py` deixa concessões pessoais mais antigas não verificáveis desconectadas até novo consentimento. Fazer downgrade dela remove concessões pessoais de conta conectada porque versões mais antigas não podem impor seu tenant de origem; conexões MCP comuns continuam.

Pausas de aprovação Mirage fixam identidades de conta e gerações de credencial. Mudar qualquer uma enquanto uma execução espera exige uma nova execução e aprovação. Revisões de acesso de rotina vinculam as mesmas gerações, e escritas e comandos de terminal contam como mudanças para uma rotina: eles perguntam, a menos que sua revisão os deixe rodar livremente, mesmo quando aprovações de escrita por montagem estão desativadas.

Remover um membro revoga permanentemente suas concessões pessoais emitidas por meio desta organização; convidá-lo de volta exige novo consentimento.


Conexões embutidas Google, Microsoft, Slack e IMAP também funcionam aqui. Veja [integrações embutidas](integrations.md) para configuração, seleção de conta, capacidades, operações de fluxo de trabalho, sincronização de conhecimento e feeds duráveis de mudança.

## Descoberta limitada e inspeção de execução { #bounded-discovery }

A descoberta MCP da plataforma devolve resumos antes de contratos completos. `list_org_connections` e `list_my_connections` aceitam `q`, `limit` (1–50, padrão 20) e `skip`; siga `next_skip` até nulo. Elas omitem esquemas de ferramenta em cache e arrays de uso por agente. `tool_count: null` significa que nenhum catálogo foi registrado, enquanto zero significa um catálogo vazio registrado. Um `allowed_tool_count` nulo significa que a conexão não tem lista de permissões de ferramentas. `list_my_connections(include_tools=true)` continua disponível para respostas pequenas, mas recusa cargas acima de 64 KiB.

Use `list_mcp_connection_tools(connection_id, account, q, limit, skip)` para encontrar ferramentas numa conexão acessível. Ele devolve nomes, trechos limitados de descrição, status da lista de permissões e o `read_only_hint` explícito do servidor. Nulo significa que o servidor não declarou um; isso não prova uma escrita. `get_mcp_connection_tool` devolve um contrato completo em cache, inclusive seu esquema de entrada. Um esquema nulo não foi retido; isso não significa nenhum argumento. Ambas as chamadas leem o último catálogo registrado sem executar ferramentas ou sondar o servidor; confira `last_checked_at` e `tools_cached`. Leituras da organização exigem `mcp:manage`; leituras pessoais são restritas às próprias conexões do chamador.

`list_capabilities(q, limit, skip)` devolve resumos; chame `get_capability(capability_id)` antes de configurar uma para ler seu esquema, padrões e contratos de ferramenta. `list_skills` é por padrão 20 itens, encaminha `q` para a API e omite trechos de corpo. `get_skill` lê o corpo; `include_usage=true` adiciona os agentes usando uma skill. Essas respostas de descoberta têm um orçamento de 64 KiB e recusam excesso explicitamente, com orientação para estreitar a requisição. Elas não descartam silenciosamente campos de esquema exigidos. Clientes MCP existentes lendo configuração diretamente de listagens precisam trocar para essas ferramentas de detalhe e seguir a paginação. As respostas REST do console estão inalteradas.

Para diagnósticos, `list_runs` aceita filtros de status, superfície, versão congelada e data ciente de fuso horário. Falhas históricas, sozinhas, não estabelecem que a versão atual falha. `read_conversation` continua limitado aos próprios chats de quem pergunta. Use `read_run_transcript` para uma execução autorizada, inclusive a de um colega ou de canal, sob a política existente `runs:view`. Ele omite turnos recusados por barreira de proteção antes da paginação e exclui respostas citadas.

Seus índices de mensagem se referem àquela transcrição filtrada. Ele devolve janelas limitadas de texto e metadados de chamada de ferramenta, não todo argumento e resultado. Siga `next_skip`, `next_offset` e `next_tool_skip`; use `limit=1` para continuar uma mensagem longa. `read_run_tool_call` lê uma janela limitada dos `args` ou `result` de uma chamada selecionada, verifica que o id da mensagem ainda corresponde à página indexada, e nunca a executa. Um resultado registrado indisponível é nulo. Nenhum acesso adicional a conversas privadas é concedido.

A busca Improve por agente nomeado confere toda página de agente antes de selecionar uma correspondência ou relatar ambiguidade, em vez de presumir que os primeiros 100 agentes são o catálogo completo.

`read_conversation` usa as mesmas janelas limitadas de mensagem e metadados de ferramenta que a inspeção de execução, com 10 mensagens por padrão. `read_conversation_tool_call` lê uma carga registrada selecionada, inclusive mensagens mais antigas sem IDs de execução, por meio da API de conversa com escopo do proprietário inalterada. Consumidores MCP existentes precisam seguir as continuações de janela, em vez de esperar resultados completos de ferramenta inline.

## Plugin de cliente de IA e ferramentas de ciclo de vida { #ai-client-plugin-and-lifecycle-tools }

Use o [guia de cliente de IA](howto/operate-with-ai.md) para instalar o plugin, configurar
dependências, lançar agentes por meio de avaliações e ambientes, ou instalar pacotes de solução revisados. A descoberta Contract-1 distingue recursos do servidor de escopos concedidos. A descoberta de referência do cofre devolve IDs e metadados, nunca valores ou dicas;
a inserção de credencial fica no console. Novas operações só de assistente exigem OAuth.

## Resultados limitados e preferências pessoais { #bounded-results-and-personal-preferences }

O contrato MCP 2 mantém a descoberta pequena: busque primeiro, use páginas de 10 por padrão,
e siga `next_skip`. Listagens devolvem metadados; ferramentas de detalhe nomeadas leem um único
caso, corpo Context, arquivo de skill, modelo/provedor, ambiente, nó de fluxo de trabalho ou
etapa de execução. `get_authoring_schema` expõe contratos grandes de entrada sob demanda;
a API ainda valida entradas completas. Um resumo de metadados não é um grafo editável de fluxo de trabalho: leia o grafo completo e retenha vínculos antes da substituição.

Resultados bem-sucedidos são limitados a 16 KiB. Leituras grandes emitem uma `continuation` de cinco minutos,
vinculada à credencial, para `read_platform_details`. Ela pode repetir só
a leitura já autorizada com seus argumentos originais, e confere novamente o acesso à API.
Inspecione ponteiros, requisite janelas de conteúdo, siga deslocamentos de continuação e fixe
`expected_hash` em `value_hash`. Monte fragmentos JSON antes de analisá-los.
Um resultado mudado ou identificador expirado exige uma nova leitura autorizada. Escritas grandes
devolvem recibos de identidade/status; leia o recurso salvo com sua própria permissão,
em vez de repetir a escrita. Um recibo não prova que um trabalho em segundo plano terminou.

Para pacotes grandes, `prepare_solution` reserva uma revisão com escopo do principal por 24
horas; `install_solution` aceita seu `plan_id`, chave de instalação e hash de manifesto revisado. Recibos de instalação continuam duráveis depois que a revisão expira.

`get_my_console_experience` lê a apresentação de página inicial do chat e lembrete de configuração do vínculo ativo da organização: disponibilidade, padrões da organização, overrides pessoais e valores efetivos. `set_my_console_experience(update)` muda só
aqueles overrides pessoais. Escolhas de página inicial do chat são `inbox`, `starters`, `greeting`
e `feature_hints`; escolhas de lembrete são `enabled` e `snooze_days` (1, 3 ou 7).

Campos omitidos ficam inalterados; um `null` aninhado restaura a herança para aquela escolha,
e `preferences: null` ou `reminders: null` redefine o grupo inteiro. O definidor não tem controle, como outras preferências reversíveis do console. Ele não pode mudar tetos da implantação,
padrões da organização, iniciativa do agente, permissões ou aprovações, e
deixa tema, estilo e idioma da conta inalterados. Ambas as ferramentas exigem o vínculo pessoal ativo do chamador; elas não aceitam seletor de usuário ou organização.

`get_my_preferences` lê o tema, estilo e idioma do chamador.
`set_my_preferences` muda só escolhas fornecidas: tema `light`, `dark` ou
`system`; estilo `standard`, `glass`, `graphite`, `midnight` ou `paper`; idioma
do enum suportado da ferramenta. Resultados no chat se aplicam imediatamente; outros consoles abertos
sincronizam preferências em cerca de dez segundos enquanto visíveis. Configurações
escreve as mesmas escolhas de conta. Contas existentes retêm padrões do dispositivo até
uma escolha ser salva; a migração `0344_user_appearance.py` adiciona colunas anuláveis.

Uma escolha deliberada é salva mesmo quando a tela já usa aquele valor; selecione-a de novo para tentar de novo um salvamento falhado.

Recibos grandes de execução preservam `parked`, inclusive IDs de aprovação pendente. Se chamadas pendentes
não couberem, a resposta mantém até dez identidades de aprovação, `parked_total`
e um `approval_review_url` para o console. `approval_details_omitted` significa que os
argumentos estão incompletos: inspecione as chamadas completas lá antes de decidir; nunca
aprove a partir da resposta abreviada.

## Administração por meio de MCP { #administration-through-mcp }

Busque `list_administration_actions` por tarefa ou campo, depois use
`get_administration_schema` para o caminho e corpo da ação selecionada. O catálogo
cobre configurações de instalação, atualizações, diagnósticos e prontidão push, além de
configurações da organização, retenção, AI Architect, agentes de sistema, membros, grupos
e convites. Páginas contêm metadados; `read_administration` recupera configuração selecionada
com as mesmas janelas limitadas de detalhe que outras leituras MCP.

Ações da organização exigem as permissões existentes da organização e ficam vinculadas
à organização conectada. `change_organization` não pode promover um administrador da organização
a administrador da instalação. Ler a configuração do AI Architect ou de agente de sistema
não cria recursos. Instalar ou atualizar assistentes entregues é
uma escrita explícita; ela pode publicar padrões prontos.

Ações de instalação exigem tanto a marca ao vivo de administrador do aplicativo do usuário quanto uma
concessão OAuth explícita de `deployment:admin`. A tela de consentimento oferece uma caixa de seleção separada,
inicialmente desmarcada, só para administradores do aplicativo. Reautorize uma
conexão existente para adicionar este escopo. Ele está fora das permissões e predefinições da organização.
Agentes internos, rotinas e chaves comuns de API nunca o herdam;
`change_deployment` é excluído de conjuntos de ferramentas de agente interno.

Use `change_deployment` para escritas de instalação e leia de volta a ação selecionada.
Preparação, aplicação e cancelamento de atualização são ações separadas: aceitação
não significa que uma atualização terminou. A autenticação MCP continua disponível durante
a manutenção para que um cliente autorizado possa reabrir a instalação; operações comuns de API
continuam bloqueadas. Perder a marca de administrador do aplicativo bloqueia a próxima
requisição de instalação, mesmo se o token ainda listar o escopo originalmente concedido.

Inserção de chave privada APNs e uploads binários de logo/favicon devolvem entregas seguras do console.
Valores secretos e bytes de imagem ficam fora do contexto do modelo. Configurações detidas pelo ambiente
continuam somente leitura. A marca do console buscada por meio do cache do frontend
pode levar até cinco minutos para refletir uma mudança direta de MCP.


## Clientes OAuth MCP compartilhados { #shared-mcp-oauth-clients }

Para um servidor MCP OAuth sem registro dinâmico de cliente, um administrador pode adicionar um **cliente OAuth MCP** visível à organização no cofre (`mcp_oauth_client`, finalidade `custom`). Armazene a URL exata do servidor MCP, ID de cliente e segredo de cliente opcional. Só um cliente visível à organização é permitido por servidor. A identidade da URL retém o caminho do endpoint e normaliza o host, porta padrão e barra final; credenciais, query strings e fragmentos não são aceitos.

Quando um membro escolhe OAuth sem inserir um ID de cliente, a conexão usa este cliente só se o servidor não oferecer nenhum endpoint de registro. Um cliente explicitamente inserido tem precedência; o registro dinâmico continua inalterado. A sondagem de disponibilidade devolve só um booleano, nunca credenciais de cliente. Se nenhum estiver configurado, a conexão explica que um administrador precisa adicionar um no cofre.

Cada concessão pessoal resultante continua selada para seu usuário e vinculada à organização emissora, vínculo atual e geração exata do segredo. Rotacionar, excluir ou tornar o cliente compartilhado privado exige reconexão, mesmo quando um token de acesso não expirou. Uma concessão emitida por meio do cliente de uma organização não pode ser usada em outra organização.
