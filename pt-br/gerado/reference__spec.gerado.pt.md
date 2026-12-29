<!-- diretiva: app.agents.spec.AgentSpec -->

### `AgentSpec` { #app.agents.spec.AgentSpec }

Tudo o que define o comportamento de um agente.

Excluído deliberadamente: qualquer coisa sobre *onde* o agente executa (superfícies,
canais) e qualquer coisa sobre *quem* pode usá-lo (proprietário, compartilhamento). Esses são
fatos de implantação e de acesso; mantê-los fora significa que a mesma especificação (spec) pode ser
exportada, revisada e reutilizada entre organizações.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `spec_version` | `int` | `` | Para qual formato de spec este documento é voltado. Carimbado com a versão da própria implantação na publicação, e recusado por `from_yaml` quando é mais novo do que a implantação entende. |
| `name` | `str` | `` |  |
| `description` | `str | None` | `` |  |
| `instructions` | `str` | `` | O prompt de sistema. O comportamento do agente vive aqui, não em código. `{{name}}` é preenchido quando cada execução (run) começa, a partir de uma variável de sistema ou de uma de `variables`. |
| `skip_document_text_companions` | `bool` | `` | Pular a escrita do texto extraído ao lado de anexos em PDF, Word, planilha e apresentação ao preparar ou restaurar arquivos do workspace (espaço de trabalho). Ative isto quando o agente consegue ler os formatos originais usando suas próprias ferramentas. O original, a pré-visualização curta e o tratamento de e-mail são preservados. |
| `attachment_reader` | `AttachmentReaderSpec | None` | `` | O que lê o texto de PDFs, documentos de escritório e e-mails anexados aos chats deste agente. Null usa o padrão da organização. |
| `variables` | `list[PromptVariableSpec]` | `` | Variáveis personalizadas que as instruções podem usar como `{{name}}` |
| `starters` | `list[Starter]` | `` | Primeiras mensagens que o chat oferece a quem abre este agente sem nada dito ainda — um clique envia uma. Até quatro; nenhuma mostra as do próprio chat |
| `show_starters` | `bool` | `` | Mostrar primeiras mensagens sugeridas em um chat vazio, incluindo sugestões embutidas. |
| `starter_titles` | `StarterTitles` | `` | Títulos curtos opcionais para os cartões de abertura do chat, indexados pelo texto exato da mensagem inicial após o corte de espaços. Com um título, a mensagem inicial é mostrada embaixo como a descrição e continua sendo a mensagem exata enviada no clique. Sem um título, as mensagens iniciais existentes mantêm sua apresentação só com a mensagem. |
| `starter_icons` | `StarterIcons` | `` | Ícones opcionais de abertura do chat, indexados pelo texto exato após o corte de espaços em starters. Entradas ausentes usam o ícone de mensagem. Entradas sem uma mensagem inicial correspondente não são exibidas. As chaves seguem os limites de texto das mensagens iniciais; no máximo quatro entradas. Armazenado e publicado com a spec, incluindo a exportação em YAML. |
| `time_zone` | `str` | `` | O fuso em que `{{current_time}}` e `{{current_date}}` são informados: `system` para o da implantação, `user` para o da própria pessoa quando a superfície o conhece, ou um nome IANA como `Europe/Warsaw` |
| `model_profile_id` | `UUID | None` | `` | Qual dos perfis de modelo da organização usar para executar; null usa o padrão |
| `model_settings` | `ModelSettingsSpec` | `` | Sobrescritas por agente sobre o perfil (temperature, max_tokens...) |
| `model_credential_mode` | `Literal['organization', 'personal']` | `` | Usar a credencial da organização do perfil por padrão, ou a chave do cofre (vault) do próprio usuário conectado no chat web. O modo pessoal fixa o modelo e o endpoint, não tem alternativa de contingência (fallback) com a chave da organização, e não suporta canais, superfícies públicas, execuções automatizadas ou voz. Delegados no chat web conectado resolvem seu próprio modo de credencial configurado para o chamador original. Delegados pessoais exigem uma raiz pessoal usando exatamente esse perfil de modelo; outros destinos pessoais precisam de um fluxo de consentimento separado e não são suportados. |
| `capabilities` | `list[CapabilityBindingSpec]` | `` |  |
| `table_bindings` | `list[TableGrant]` | `` | Operações de tabela que este agente pode vincular em aplicativos publicados; não são ferramentas do agente |
| `collection_ids` | `list[UUID]` | `` | Coleções de conhecimento que este agente pode pesquisar |
| `skill_ids` | `list[UUID]` | `` | Skills (habilidades) que este agente pode ler. Verificado na publicação contra o acesso do próprio publicador: vincular uma skill entrega seu corpo e seus arquivos a cada execução do agente, então ele só pode emprestar o que o publicador poderia ler. |
| `skill_bindings` | `list[SkillBindingSpec]` | `` | Qual versão de cada skill vinculada este agente lê, quando não é a mais nova de sua linha principal: uma versão principal na qual ele permanece, ou um fork que ele segue |
| `context_ids` | `list[UUID]` | `` | Arquivos de contexto que este agente injeta em suas instruções ou expõe pela ferramenta de leitura da capacidade (capability) `context`. Verificado na publicação contra o acesso do próprio publicador, exatamente como `skill_ids`: o corpo de um arquivo chega a cada execução, então o agente só pode emprestar o que o publicador poderia ler. |
| `mcp_servers` | `list[McpServerRef]` | `` | Serviços MCP que este agente pode chamar, cada um vinculado a uma das conexões da organização ou à própria conta de cada pessoa em um serviço do catálogo. A conexão de um membro nunca é vinculada diretamente: um agente publicado referencia o serviço, e de quem é a conta que responde é o tipo do vínculo. |
| `subagents` | `list[SubagentRef]` | `` | Agentes publicados para os quais este agente pode delegar, cada um fixado em uma versão. No nível superior, em vez de dentro da configuração da capacidade de delegação, pela mesma razão que `collection_ids` e `mcp_servers`: uma referência a outra linha nesta organização é uma propriedade do agente, é o que a validação de publicação percorre, e é o que faz a verificação de `agents:run` em cada um ser irmã da verificação de coleção, em vez de algo inventado dentro de uma capacidade. A configuração da própria capacidade então carrega só a política — profundidade, fan-out, modo, e os especialistas inline, que não são referências de forma alguma. |
| `external_agents` | `list[ExternalAgentRef]` | `` | Agentes remotos para os quais este agente pode delegar via A2A, cada um um registro nesta organização. No nível superior pela razão que `subagents` está: uma referência a outra linha, percorrida na publicação. |
| `max_steps` | `int | None` | `` | Quantas requisições ao modelo uma execução pode fazer antes de ser parada. Null usa o padrão da plataforma; um loop de ferramenta é o que isto captura. |
| `output_schema` | `dict[str, Any] | None` | `` | O JSON Schema da resposta do agente, quando ele responde com dados em vez de prosa. Pede-se ao modelo um objeto deste formato e sua resposta é validada contra ele antes de a execução terminar, em toda superfície: a API o retorna como `structured`, o chat o mostra, e um passo `agent.run` o repassa. Null é uma resposta em texto livre. Os padrões são correspondidos em tempo linear, então a publicação recusa um lookaround ou uma backreference, um `$ref` fora do schema, um `$schema` abaixo de sua raiz e `unevaluatedProperties` ao lado de `patternProperties`. |
| `loop_guard` | `LoopGuardSpec` | `` | Quando uma execução que entra em loop em suas chamadas de ferramenta é avisada e depois parada. Com padrão definido, então todo agente o tem; desligue-o ou mude os limites aqui. |
| `reviewers` | `list[RunReviewerSpec]` | `` | Segundos modelos que revisam a execução enquanto ela acontece e a orientam — um por preocupação. Vazio, então um agente sem um não faz chamadas extras ao modelo. |
| `tool_call_judge` | `ToolCallJudgeSpec | None` | `` | Um segundo modelo que pode recusar chamadas de ferramenta antes de elas executarem ou esperar por uma pessoa. Ele julga as chamadas dos especialistas inline do agente como suas; um delegado publicado é julgado só pelo juiz em sua própria spec. None, então nenhuma chamada é julgada. |
| `approval_reviewer` | `ApprovalReviewerSpec | None` | `` | Um segundo modelo que pode aprovar chamadas das ferramentas listadas em nome de uma pessoa. None, então toda chamada protegida espera por uma pessoa. |
| `code_mode` | `CodeModeSpec` | `` | Se o agente chama suas ferramentas a partir de um único script `run_code` em sandbox. Com padrão desligado, então uma spec escrita antes de ele existir fica inalterada. |
| `unattended_approval` | `Literal['wait', 'continue']` | `` | O que uma chamada que precisa de aprovação faz quando ninguém está acompanhando a execução — uma rotina, um watch, um gatilho, um agendamento, uma célula de tabela. `wait` mantém a execução em espera até uma pessoa decidir, como todo agente fazia antes de isto existir. `continue` recusa a chamada de imediato e deixa o agente seguir, colocando em sua resposta o que a chamada teria enviado ou salvo. Chats, canais, a API e etapas de fluxo de trabalho sempre esperam. |
| `budget` | `BudgetSpec | None` | `None` |  |
| `notifications` | `NotificationSpec` | `` | Quais dos alertas deste agente são enviados e quem ouve cada um. Com padrão definido, então um agente publicado antes de isto existir mantém o comportamento que tinha: violações de orçamento para os administradores e o proprietário, aprovações para quem pediu mais os administradores, nenhum relatório de uso. |
| `observability` | `ObservabilitySpec | None` | `` | Enviar os traces deste agente para um projeto Logfire próprio dele |
| `speech_to_text` | `SpeechToTextSpec | None` | `` | Transcrever o ditado e as notas de voz de canal deste agente em outro motor ou idioma que o da organização. Null herda tudo isso |
| `voice` | `VoiceSpec | None` | `` | Manter conversas por voz: o modelo realtime, sua chave, a voz e os limites. Null: sem chamadas |

#### `trace_content`

Quanto de uma execução os spans deste agente podem carregar.

Nenhum bloco significa `full`, que é o que um agente publicado antes de o
modo existir pede. Lido aqui em vez de em cada local de chamada porque
todo especialista que este agente constrói o herda, e um chamador que esquece
o caso `None` entrega silenciosamente à instrumentação global da implantação um
especialista com conteúdo ligado.

#### `served_skill_ids`

As skills vinculadas que uma execução serve, como instruções ou arquivos do workspace.

None enquanto `skills` está desligado.

#### `served_context_ids`

Os arquivos de contexto vinculados que uma execução lê: nenhum enquanto `context` está desligado.

#### `served_collection_ids`

As coleções vinculadas que uma execução pesquisa: nenhuma enquanto `knowledge` está desligado.

#### `served_subagents`

Os delegados fixados para os quais uma execução pode passar trabalho: nenhum enquanto `subagents` está desligado.

#### `served_external_agents`

Os agentes remotos para os quais uma execução pode passar trabalho.

Acessíveis só por delegação, então nenhum enquanto `subagents` está desligado.

#### `bindings`

As capacidades da spec como o registro as consome.

#### `to_yaml`

Renderizar a spec para o repositório git de um cliente.

As chaves mantêm a ordem da spec em vez de serem ordenadas, então um diff reflete o que
mudou em vez de onde calha de ordenar. UUIDs viram strings para
o arquivo fazer round-trip por qualquer leitor YAML.

#### `from_yaml`

Analisar uma spec escrita ou editada à mão.

Uma `spec_version` mais nova do que esta implantação entende é recusada aqui
em vez de aceita porque seus campos por acaso analisam: um documento de
uma implantação posterior pode carregar construções que um campo protegido por `>` não consegue ver
(um tipo de vínculo, um id de capacidade) que este código leria mal como um
formato mais antigo. Só texto importado é verificado — uma spec armazenada é carregada
por `model_validate` e nunca é mais nova que o código que a escreveu,
então esta recusa não pode tornar uma linha existente ilegível.

Levanta:
    ValueError: Se o documento não é um mapping, ou é voltado a uma versão de spec
        mais nova que `SPEC_VERSION`. O Pydantic relata problemas de campo
        ele mesmo, mas uma lista ou uma string solta chega a ele como um
        erro de tipo inútil.

<!-- diretiva: app.agents.spec.PromptVariableSpec -->

### `PromptVariableSpec` { #app.agents.spec.PromptVariableSpec }

Uma variável personalizada: um nome que as instruções podem escrever como `{{name}}`, e seu texto.

Escrita uma vez e usada em quantos lugares precisar, então o valor que muda
- um endereço de suporte, uma versão de política, um nome de produto — muda em um só lugar.
O nome não pode ser o de uma variável de sistema (`app/agents/prompt_variables.py`),
o que a publicação verifica.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `name` | `str` | `` | Minúsculas, como escrito em `{{name}}` |
| `value` | `str` | `` | O texto em que `{{name}}` se torna |
| `description` | `str | None` | `` |  |

<!-- diretiva: app.agents.spec.SubagentRef -->

### `SubagentRef` { #app.agents.spec.SubagentRef }

Um agente publicado para o qual este agente pode delegar, fixado em uma versão.

Dois ids em vez de um, e o segundo é o ponto inteiro. Um delegado é um
agente de verdade — versionado, com permissão verificada na publicação, com suas próprias
capacidades, seu próprio modelo e suas próprias coleções — e uma referência que
nomeasse só o agente deixaria seu comportamento mudar sob um pai publicado
sem nada registrando que algo havia mudado. Fixar significa que uma correção em um
delegado alcança seus chamadores quando alguém diz isso, que é a mesma
garantia que publicar dá em todo o resto deste produto.

O custo de fixar é real e é pago no Builder (construtor): um pai cujo
delegado avançou está desatualizado, e desatualização que nada expõe é um bug
congelado no lugar para sempre. O rascunho compara cada fixação com a versão
atual do delegado e oferece movê-la.

Uma fixação cuja versão não existe mais **faz a execução falhar**, ruidosamente, referenciando o
delegado. Nunca uma volta silenciosa à versão atual: a razão de fixar
é que nada muda sem uma decisão, e uma atualização silenciosa é pior
que uma recusa porque ninguém descobre.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `agent_id` | `UUID` | `` | O delegado. Deve ser um agente que o publicador pode executar. |
| `agent_version_id` | `UUID` | `` | Qual versão publicada dele, fixada no momento da publicação |
| `preferred_mode` | `DelegationMode | None` | `` | Sobrescrever o modo da capacidade só para este delegado. Um especialista lento é o caso: o pai pode seguir enquanto ele trabalha. |

<!-- diretiva: app.agents.spec.ExternalAgentRef -->

### `ExternalAgentRef` { #app.agents.spec.ExternalAgentRef }

Um agente remoto para o qual este agente pode delegar via A2A (#2092).

O agente de outro fornecedor, registrado na organização pela URL de seu cartão
de agente. Nada sobre ele é versionado ou fixado aqui: seu proprietário o muda do
lado dele, e a referência cita o registro, então cada execução lê o endpoint
e a credencial atuais desse registro — um cartão atualizado que move
o endpoint se aplica a partir da próxima execução, e um registro removido recusa
a execução. Chamado pela mesma ferramenta de delegação que um delegado publicado, sob o
mesmo orçamento, e endereçado pelo handle de seu registro.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `external_agent_id` | `UUID` | `` | O agente remoto registrado. |
| `preferred_mode` | `DelegationMode | None` | `` | Sobrescrever o modo da capacidade só para este delegado. |

<!-- diretiva: app.agents.spec.SpecialistSpec -->

### `SpecialistSpec` { #app.agents.spec.SpecialistSpec }

Um especialista definido dentro de outro agente, em vez de publicado.

Vale a pena ter, e vale a pena ser honesto sobre isso. Um especialista de "resuma isto em três
tópicos" não deveria exigir que alguém publique um agente, e isto
é isso: um nome, uma descrição que o modelo do pai lê antes de delegar,
instruções, e — porque um resumidor que não consegue ler a coleção é
inútil — suas próprias capacidades, coleções e skills.

O que o torna um agente em todos os sentidos exceto um, e a exceção é a
importante: **um especialista não é versionado.** Ele não tem linha de versão, não
pode ser fixado, nada mais pode referenciá-lo, e editar o pai
o muda. Essa é a diferença entre isto e :class:`SubagentRef`, e
é por isso que o Builder deve apresentá-los como duas coisas diferentes em vez de
duas abas de uma.

O risco que este formato existe para conter é uma segunda noção paralela de
"agente" — uma que a validação de publicação não percorre e o modelo de permissão
não consegue ver. Ele é contido recusando-se a escrever um segundo formato: isto é um
*subconjunto tipado de* :class:`AgentSpec`, usando o mesmo
:class:`CapabilityBindingSpec`, validado pela mesma passagem recursiva em
`validate_spec`, e montado pelo mesmo `build_agent`. Um tipo de spec, um
validador, um construtor, um componente do Builder, cada um usado recursivamente. Se qualquer
um desses cinco ganhar uma segunda cópia para especialistas, a cópia é o bug.

Ausente deliberadamente, cada um porque só significa algo para uma coisa com uma
versão ou um proprietário:

- `budget` — dentro de uma delegação os tetos do *pai* valem. Dois guardas de orçamento
  medindo um registro compartilhado contariam cada requisição em dobro.
- `notifications` e `observability` — um especialista não é alvo de um
  alerta ou de um serviço Logfire; a execução dentro da qual ele acontece é.
- `mcp_servers` — uma conexão MCP é configuração com escopo de organização,
  e ter acesso a uma por um especialista que ninguém publicou é a porta errada.
  Deliberadamente **não há** rota para uma a partir daqui: `share_with_delegates`
  empresta *vínculos de capacidade*, e uma conexão MCP não é uma capacidade, então
  nomear uma ali não configuraria nada. Um especialista que precisa de uma
  ferramenta externa é um especialista que deveria ser um agente publicado.
- `subagents` — um especialista não delega adiante. O aninhamento é o que
  `max_depth` limita, e é limitado para delegados publicados, que são
  revisáveis.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `name` | `str` | `` | Como o modelo do pai endereça este especialista. Restrito ao que um argumento de ferramenta pode carregar, porque é nisso que ele se torna. |
| `description` | `str` | `` | O que o modelo do pai lê ao decidir se delega para cá. O prompt de maior alavancagem em uma delegação — 'pesquisa um tópico e cita fontes' é usado; 'auxiliar' não é. |
| `instructions` | `str` | `` | O prompt de sistema do especialista. Seu comportamento vive aqui, não em código. |
| `model_profile_id` | `UUID | None` | `` | Em qual perfil de modelo ele executa; null o executa no do pai |
| `model_settings` | `ModelSettingsSpec` | `` | Sobrescritas por especialista sobre seu perfil |
| `capabilities` | `list[CapabilityBindingSpec]` | `` | O que este especialista pode fazer. Validado exatamente como as do pai são, incluindo escopos e segredos, então um especialista não pode ser a rota silenciosa para uma capacidade que a organização não concedeu. |
| `collection_ids` | `list[UUID]` | `` | Coleções de conhecimento que ele pode pesquisar. Verificado na publicação contra o acesso do próprio publicador — um especialista é um lugar tentador para contrabandear uma coleção que ninguém pode ler, precisamente porque ele não parece um agente. |
| `skill_ids` | `list[UUID]` | `` | Skills que ele pode ler. Verificado na publicação contra o acesso do próprio publicador, exatamente como `collection_ids` é — uma skill é know-how que alguém escreveu, e uma privada vinculada aqui seria lida por cada execução. |
| `skill_bindings` | `list[SkillBindingSpec]` | `` | Qual versão de cada skill ele lê, quando não é a mais nova da principal |
| `context_ids` | `list[UUID]` | `` | Arquivos de contexto que ele injeta ou vincula. Verificado na publicação contra o acesso do próprio publicador, exatamente como `skill_ids` é — o corpo de um arquivo chega a cada execução, então um especialista só pode emprestar o que seu publicador poderia ler. |
| `max_steps` | `int | None` | `` | Quantas requisições ao modelo este especialista pode fazer por delegação. Null usa o padrão da plataforma. Isto é a única coisa entre uma delegação e um loop que delega para um loop. |
| `preferred_mode` | `DelegationMode | None` | `` | Sobrescrever o modo da capacidade só para este especialista |

#### `bindings`

As capacidades do especialista como o registro as consome.

#### `to_agent_spec`

Este especialista como a spec que a fábrica já sabe construir.

O único método que mantém "um tipo de spec, um validador, um construtor" verdadeiro
em vez de aspiracional. Um especialista é um subconjunto de um agente, então o jeito
de construir um é dizer qual agente ele é e entregá-lo a `build_agent` -
não escrever um segundo caminho de montagem que divergirá do primeiro no
momento em que um campo for adicionado a qualquer um dos dois.

`fallback_model_profile_id` é o do pai, usado quando o especialista
não referencia nenhum: um especialista sem modelo próprio executa no modelo do
agente que o chamou, que é tanto a resposta menos surpreendente quanto a
única que funciona quando o pai é o único agente cujo perfil o
autor escolheu.

Os campos que isto descarta são os que :class:`SpecialistSpec` deliberadamente
não tem — orçamento, notificações, observabilidade, conexões MCP,
subagentes — então eles chegam em seus padrões de `AgentSpec`: nenhum teto
próprio (os tetos da execução valem), nenhum alerta próprio, nenhum projeto Logfire
próprio, nenhuma conexão, e nenhuma delegação adiante.

`trace_content` é a única parte do bloco de observabilidade do pai que
tem de vir com ele, e o chamador passa o do pai. Um projeto é um
destino e um especialista não tem nenhum próprio; `content` é uma regra
sobre o que pode ser registrado *em qualquer lugar*, e a execução em que é registrado
pertence ao pai. Descartá-lo deixou um agente publicado com
`content="none"` exportando os prompts, as saídas e os argumentos de ferramenta de seu especialista para o próprio projeto da implantação pela instrumentação
global — a garantia valia para o agente e não para a execução
(#1699). `full` é o padrão, então um chamador sem pai para falar por ele -
promovendo um especialista a um agente em rascunho — converte como sempre fez.

<!-- diretiva: app.agents.spec.BudgetSpec -->

### `BudgetSpec` { #app.agents.spec.BudgetSpec }

Limite de gasto para este agente.

Um teto mensal, medido contra as próprias execuções deste agente. A plataforma tem
exatamente dois níveis de orçamento — o do agente e o da organização — e este
é a metade do agente. O campo numérico continua sendo USD contábil para clientes compatíveis. Termos monetários originais opcionais mantêm a unidade de entrada e a cotação;
novas declarações são somente por requisição e validadas contra a cotação do servidor.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `monthly_usd` | `float | None` | `` |  |
| `hourly_percent` | `float` | `` | Quanto de `monthly_usd` o agente pode gastar em uma hora de relógio antes que suas execuções sem acompanhamento — rotinas, watches, gatilhos, agendamentos — parem até a hora terminar. Chats continuam funcionando. Lido só com um teto mensal. |
| `monetary_inputs` | `dict[str, CurrencyAmount]` | `` |  |
| `monetary_terms` | `dict[Literal['monthly_usd'], MonetaryTerm]` | `` |  |

<!-- diretiva: app.agents.spec.NotificationSpec -->

### `NotificationSpec` { #app.agents.spec.NotificationSpec }

Quais dos alertas deste agente são enviados, e quem ouve cada um.

Por agente porque os alertas são sobre um agente. Um toggle para toda a implantação
tornou o agente barulhento e aquele que ninguém pode perder a mesma configuração, então a
única forma de silenciar o primeiro era ficar surdo para o segundo.

O que *não* está aqui: o próprio teto mensal da organização. Esse limite não é
deste agente para descrever — ele para todo agente na organização, seu
teto é definido nas configurações da organização, e o autor de um agente não pode
elevá-lo. Seu alerta vai para os administradores da organização e não é
configurável a partir de uma spec.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `budget` | `AlertSpec` | `` | O próprio teto mensal deste agente parou uma execução |
| `approvals` | `AlertSpec` | `` | Uma chamada de ferramenta entrou em espera, e a execução está aguardando uma pessoa |
| `usage` | `AlertSpec` | `` | Um relatório periódico do que só este agente gastou |

<!-- diretiva: app.agents.spec.AlertSpec -->

### `AlertSpec` { #app.agents.spec.AlertSpec }

Se um tipo de alerta é enviado para este agente, e para quem.

Cada público é resolvido e os endereços são mesclados, então nomear a mesma
pessoa duas vezes envia e-mail para ela uma vez. O próprio toggle
`/settings/notifications` de cada destinatário é aplicado por último e só pode removê-lo: um agente não pode recrutar alguém para uma caixa de entrada da qual a pessoa optou por sair.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `enabled` | `bool` | `True` |  |
| `to` | `list[AlertAudience]` | `` |  |
| `user_ids` | `list[UUID]` | `` | Membros para quem enviar e-mail quando `to` inclui `chosen`; ignorado caso contrário |
| `group_ids` | `list[UUID]` | `` | Grupos da organização para notificar quando `to` inclui `chosen`; isto não concede autoridade de aprovação. |

<!-- diretiva: app.agents.spec.AlertAudience -->

### `AlertAudience` { #app.agents.spec.AlertAudience }

Quem o alerta de um agente alcança.

Uma lista destes em vez de um valor, porque as respostas reais são uniões:
"a pessoa que pediu, e os administradores" é o padrão sensato para uma
aprovação e não pode ser dito com uma única escolha.

Deliberadamente papéis em vez de endereços, com `CHOSEN` como a única válvula de escape. Um público de ids de usuário fica desatualizado no momento em que alguém sai, e uma
spec é exportada para o repositório de um cliente — `ADMINS` ainda significa as pessoas
certas depois de uma reorganização, e significa elas em qualquer organização
para a qual a spec seja importada.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `ADMINS` | `` | `'admins'` | Os proprietários e administradores da organização, mais os administradores do aplicativo da implantação. |
| `OWNER` | `` | `'owner'` | Quem quer que seja o proprietário do agente — a pessoa que corrigiria sua configuração. |
| `INITIATOR` | `` | `'initiator'` | Quem quer que tenha iniciado a execução. Ninguém, para uma execução que nenhuma pessoa começou. |
| `CHOSEN` | `` | `'chosen'` | Exatamente os membros nomeados em `user_ids`. |

<!-- diretiva: app.agents.spec.ModelSettingsSpec -->

### `ModelSettingsSpec` { #app.agents.spec.ModelSettingsSpec }

Como este agente pede ao seu modelo para se comportar.

Uma janela deliberadamente pequena sobre o `ModelSettings` do Pydantic AI. O conjunto
completo inclui válvulas de escape para alguém depurando um provedor — corpos brutos,
cabeçalhos brutos, vieses de token — que em um Builder são um convite para colar
algo que quebra um agente publicado, e botões que só alguns provedores
implementam, que silenciosamente significam outra coisa depois de uma troca de modelo.
`_MODEL_SETTINGS_WITHDRAWN` diz por que cada chave excluída saiu. O que resta
é o que um autor de agente procura: quão variada a resposta é, quão longa ela
pode ser, quanto tempo pode levar, e se as ferramentas podem executar de uma vez.

Raciocínio não está aqui. É a capacidade `thinking`, e um segundo
controle escrevendo o mesmo parâmetro do provedor discordaria dela silenciosamente.

**Todo campo é opcional e não definido significa não definido**, que é a única propriedade
em torno da qual o resto deste modelo é organizado. `None` não é "envie o
padrão do provedor" — é "não envie este parâmetro", e a diferença
é uma execução que falha: modelos de raciocínio recusam `temperature` de imediato, então um
agente que nunca escolheu uma deve produzir uma requisição sem nenhuma chave `temperature`. Daí o serializador: um campo não definido está *ausente* da spec
armazenada em vez de armazenado como `null`, então nada a jusante — a mesclagem em
`app/agents/factory.py`, uma exportação YAML, o Builder decidindo se
mostra um campo como tocado — precisa saber que um `null` aqui significa "não".

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `temperature` | `float | None` | `` | Quão variada a resposta é: perto de 0 para análise e classificação, maior para redação. Alguns provedores limitam isto a 1, e modelos de raciocínio o recusam inteiramente — deixe-o não definido ali. |
| `top_p` | `float | None` | `` | Amostragem por núcleo: considere só os tokens mais prováveis que compõem esta quantidade de massa de probabilidade. Defina isto ou temperature, não ambos. |
| `max_tokens` | `int | None` | `` | A resposta mais longa que o modelo pode gerar, em tokens |
| `parallel_tool_calls` | `bool | None` | `` | Se o modelo pode chamar várias ferramentas em um passo. Desligar isto faz as chamadas de ferramenta de uma execução chegarem uma de cada vez, o que é mais fácil de acompanhar e de aprovar. |
| `timeout` | `float | None` | `` | Quanto tempo uma requisição ao modelo pode levar, em segundos, antes de ser abandonada. Um agente respondendo alguém em uma janela de chat tem um prazo que o próprio padrão do provedor não conhece. |

<!-- diretiva: app.agents.spec.ObservabilitySpec -->

### `ObservabilitySpec` { #app.agents.spec.ObservabilitySpec }

Para onde vão os traces deste agente.

Por agente em vez de por implantação porque o caso interessante é o
agente de um cliente cujos traces pertencem ao próprio projeto Logfire do cliente, não
ao do operador. A configuração de toda a implantação fica como está e
continua recebendo todo o resto; isto só redireciona as execuções do agente
que pede por isso.

O token é uma referência, nunca um valor — como toda outra credencial que uma spec
referencia. Uma spec é exportada como YAML para o repositório de alguém, e um token de
escrita em um arquivo versionado é um token que precisa ser rotacionado. A referência
é verificada na publicação quanto a existência, tenant (organização) e a finalidade `logfire` do
mesmo jeito que `_check_logfire_secret` protege o caminho de ambiente: um token inutilizável ou de
serviço errado ali executa o agente sem trace, o que é tarde demais para
aprender que ele nunca foi acessível.

`organization` e `project` são a outra metade desse redirecionamento, e estão
aqui em vez de nas configurações da implantação pela mesma razão que o token está:
um token é uma credencial de *escrita* e não referencia nenhum dos dois, então uma implantação sabe
para onde envia os traces de um agente e não onde lê-los. Ambos são slugs que um
cliente nos diz; nada pode derivá-los. Com nenhum dos dois definido, o id do trace da execução
ainda é registrado e nenhum link é oferecido — o que é um fato de configuração em vez de uma promessa que o schema está falhando em cumprir (#206).

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `token_secret_id` | `UUID | None` | `` | O segredo da organização que guarda um token de escrita do Logfire |
| `organization` | `str | None` | `` | O slug da organização do Logfire onde estes traces caem, para um link até eles |
| `project` | `str | None` | `` | O slug do projeto do Logfire, ao lado de `organization` |
| `service_name` | `str | None` | `` | Como este agente é chamado no Logfire; o padrão é o nome do agente |
| `environment` | `str | None` | `` | Ambiente do Logfire — produção, staging, o nome de um cliente |
| `content` | `TraceContent` | `` | Quanto de uma execução cada span carrega. 'full' registra a mensagem, a saída do modelo e cada argumento e resultado de ferramenta; 'none' registra só tempo, tokens, custo e nomes de ferramentas. Padrão 'full', então um agente que não diz nada faz trace como sempre fez. Para uma implantação cujas execuções tocam dados de saúde, jurídicos ou de RH, 'none' é o que impede uma cópia do conteúdo protegido de sair da máquina para o projeto Logfire. |

<!-- diretiva: app.agents.spec.SpeechToTextSpec -->

### `SpeechToTextSpec` { #app.agents.spec.SpeechToTextSpec }

Qual motor transforma fala em texto para este agente, onde ele difere.

Uma sobrescrita sobre as configurações de fala para texto da organização, lida onde quer que uma
gravação chegue a este agente: ditado no compositor `/chat`, e notas de
voz enviadas a um bot de canal cujo próprio par é deixado para herdar. Campos não definidos
herdam — o par da organização, o idioma da
organização e depois a própria detecção do motor — então um agente pode fixar
`language: pl` e manter o provedor da organização.

**O provedor e o modelo são um par, ambos ou nenhum.** Um provedor sem
modelo não tem nada para chamar e um modelo sem provedor não tem para onde ir.
A regra é imposta na publicação em vez de aqui, junto com as verificações de
catálogo e idioma: o Builder salva automaticamente um rascunho a cada
mudança, e um validador neste modelo recusaria o rascunho entre
escolher um provedor e escolher seu modelo.

**A chave acompanha o par.** `secret_id` referencia a chave do cofre com a qual o
par é enviado — uma `api_key` cuja finalidade é o provedor, que o
publicador deve poder ver, já que vincular uma chave a empresta a todo mundo
que pode executar o agente. Um par sem uma chave é recusado na publicação; uma chave
sem um par seria uma chave para nada. Um agente que sobrescreve só o
idioma não referencia nenhum dos dois, e mantém o par da organização *e* sua chave.
A spec carrega o id, nunca a chave, então continua segura para exportar.

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `provider` | `str | None` | `` | Um provedor do catálogo de fala para texto, ex. `openai` |
| `model` | `str | None` | `` | Um dos modelos de transcrição desse provedor |
| `language` | `str | None` | `` | Um código ISO-639-1 para fixar as gravações, ex. `pl`. Null herda o idioma da organização, e depois o motor o detecta. |
| `secret_id` | `UUID | None` | `` | A chave do cofre com a qual o par é enviado: uma chave de API cuja finalidade é o provedor. Definida com o par, e só com ele. |
| `dictation` | `bool` | `` | Enviar o ditado no compositor `/chat` para o provedor para o qual este bloco resolve. Desligado — e ligado enquanto nenhum par ou chave resolve — o próprio reconhecimento de fala do navegador o transcreve, o que não custa nada |

<!-- diretiva: app.agents.spec.VoiceSpec -->

### `VoiceSpec` { #app.agents.spec.VoiceSpec }

Como este agente mantém uma conversa falada (#54).

Uma escolha do catálogo realtime e a chave do cofre com a qual ela é mantida — o
mesmo formato A+ que fala para texto. Para o Azure, `deployment` é o nome da
implantação (texto livre) e `base_model` o modelo do catálogo que ela executa, o que decide
as vozes e o preço; o endpoint e a versão da API vêm do
segredo `azure_openai`.

**Toda regra que abrange campos é verificada na publicação, não aqui**, pela
razão que `SpeechToTextSpec` dá: o Builder salva automaticamente um rascunho entre
escolher um provedor e escolher seu modelo.

Capacidades que uma sessão realtime não consegue carregar não bloqueiam a publicação; uma
chamada as entrega ao modelo de texto do agente (`app/agents/hand_off.py`).

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `model_config` | `` | `ConfigDict(extra='forbid')` |  |
| `provider` | `str | None` | `` | Um provedor do catálogo realtime |
| `model` | `str | None` | `` | Um modelo realtime desse provedor |
| `deployment` | `str | None` | `` | Só Azure: o nome da implantação para onde as chamadas vão |
| `base_model` | `str | None` | `` | Só Azure: o modelo do catálogo que a implantação executa |
| `secret_id` | `UUID | None` | `` | A chave do cofre com a qual as chamadas são mantidas: sua finalidade é o provedor, e seu tipo o do provedor |
| `voice` | `str | None` | `` | Uma das vozes do modelo; null é seu padrão |
| `language` | `str | None` | `` | Um código ISO-639-1 que o agente fala; null segue quem chama |
| `max_call_seconds` | `int | None` | `` | A chamada mais longa, 60-3.000 s; null é 600 s (10 minutos) |
| `voice_note` | `str | None` | `` | Orientação extra de estilo falado acrescentada nas chamadas |

<!-- diretiva: app.agents.system_agents.unusable_parts -->

### `unusable_parts` { #app.agents.system_agents.unusable_parts }

O que a spec de um agente de sistema guarda que a plataforma nunca o deixa usar.

Só a plataforma executa um agente de sistema, isolado, sobre texto que ninguém revisou — a
resposta de um candidato, uma conversa, um documento — e o que ele responde chega a
pessoas que podem não ler o que ele leu. Então ele não tem acesso a nada além de seu prompt:
nenhuma ferramenta, base de conhecimento, servidor ou delegado; e nada que pertença a uma
superfície que ele nunca tem — chamadas, ditado, as mensagens iniciais de um chat, um revisor de uma
execução de vários passos, aprovações que ninguém está lá para dar.

<!-- diretiva: app.agents.system_agents.incomplete_parts -->

### `incomplete_parts` { #app.agents.system_agents.incomplete_parts }

Do que um agente de sistema de `kind` precisa antes de publicar.

Suas instruções são aquilo pelo que ele avalia, redige ou propõe, e sua resposta é
um objeto JSON que um teto baixo demais corta — então toda chamada falharia ao
ler em vez de uma.

<!-- diretiva: app.agents.system_agents.for_the_platform -->

### `for_the_platform` { #app.agents.system_agents.for_the_platform }

A spec com a qual um agente de sistema executa, independentemente do que sua versão armazenada contenha.

Sua spec armazenada é recusada no que ela não pode usar quando salva e publicada,
mas uma versão publicada antes disso ainda o guarda. Então ele executa sem:
nada chega além de seu prompt senão uma pesquisa nas próprias bases de conhecimento da execução, a memória de ninguém é lida em suas instruções — a mesma resposta é
julgada do mesmo jeito quem quer que tenha perguntado — e uma pesquisa termina dentro de seus passos.
