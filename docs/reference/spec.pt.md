---
source_sha: "f84c7a02189c"
---

# A especificação (spec) do agente { #the-agent-spec }

O tipo que mais sustenta a plataforma: o Builder (construtor) a edita, o banco de dados
a versiona, a fábrica a instancia, e clientes a exportam para seus próprios repositórios git
como YAML.

Gerado a partir do código-fonte, porque o raciocínio vive nas docstrings.

::: app.agents.spec.AgentSpec

## Variáveis { #variables }

`{{name}}` em `instructions` é preenchido quando cada execução (run) começa: uma variável de sistema
que a plataforma conhece (a data e hora, quem entrou e seus
[grupos](../departments.md), a organização, o agente, o canal) ou uma das próprias `variables` do agente. `time_zone` decide
qual relógio `{{current_time}}` lê. Publicar recusa um nome que não é nenhum dos dois.

`{{platform_name}}` é o nome definido em Admin → Configurações → Identidade, ou `AgenticOS`
quando nenhum está definido, e `{{channel}}` referencia o console web com ele ("the AgenticOS
console"). Veja [o que o nome da implantação alcança](../deployment.md#identity). Um agente que
define sua própria variável `platform_name` mantém seu valor: o nome se tornou uma variável de sistema
depois que agentes podiam defini-lo.

`{{language}}` é o idioma salvo na conta da pessoa da execução, escrito como um nome de idioma (English, Polish, German, Turkish, French, Dutch, Brazilian Portuguese, Ukrainian ou Bulgarian). Ele é English por padrão quando a execução não tem pessoa ou preferência suportada; execuções não supervisionadas não tomam emprestado o idioma do publicador.

O briefing da pessoa usa esse valor só como alternativa de contingência (fallback): requisitos explícitos de idioma do agente e solicitações do usuário mantêm sua prioridade de instrução; de outra forma, respostas seguem a mensagem atual do usuário, então o idioma estabelecido da conversa quando a mensagem é ambígua, e apenas então a preferência de conta. Fontes citadas e saída de ferramenta não definem o idioma de resposta. Instruções publicadas permanecem imutáveis: revise e republique uma cópia mais antiga do AgenticOS que explicitamente manda o idioma da conta se você quiser esse padrão conversa-primeiro; mantenha instruções deliberadas de idioma fixo do agente inalteradas.

Quatro variáveis de sistema leem a plataforma, e não a solicitação, e uma execução lê cada uma
apenas quando as instruções do seu próprio agente a referenciam:

| Variável | O que contém |
|---|---|
| `{{automations}}` | As rotinas (Routines) e observações deste agente que a pessoa configurou: agendamento, próxima execução, se está ligada, pausada ou parada, e o erro de uma última execução |
| `{{waiting_for_user}}` | Aprovações esperando a pessoa, seus cartões Inbox não lidos, e suas tarefas vencendo hoje ou atrasadas, em seu próprio fuso horário |
| `{{user_connections}}` | As contas conectadas e servidores MCP próprios da pessoa e da organização, e se cada um está conectado, precisa entrar ou está desligado |
| `{{user_role}}` | O papel da pessoa na organização e as permissões que ele lhe dá, restringido pelos escopos de uma chave de API |

Elas são lidas como a pessoa, sob suas permissões, e escritas apenas onde a
pessoa sozinha lê a resposta: seu próprio chat, uma mensagem direta, ou sua própria
rotina agendada. Um chat em grupo, um chat compartilhado com qualquer pessoa ou por um link, um chat de projeto,
um visitante, uma chave de API, um gatilho de evento e uma execução citando o que outros escreveram, como
um agente preenchendo uma coluna de tabela, recebem uma linha dizendo que o estado não é mostrado ali.

Uma rotina não pode ler o Inbox, portanto seu `{{waiting_for_user}}` diz isso e
lista apenas tarefas. Delegados leem os mesmos valores; uma variável de estado que o próprio agente da execução
não referencia renderiza vazia. Listas param em dez entradas e dizem quantas mais
há. Um agente que define sua própria variável de um desses nomes a mantém.

::: app.agents.spec.PromptVariableSpec

## Delegação { #delegation }

Dois formatos, e [Conceitos](../concepts.md#delegate-vs-inline-specialist) explica
qual buscar. `subagents` guarda o primeiro; o segundo vive na
própria configuração da [capacidade `subagents`](capabilities.md#delegation).

::: app.agents.spec.SubagentRef

`external_agents` referencia agentes A2A remotos registrados na organização, que
[delegação](capabilities.md#remote-agents) chama ao lado destes.

::: app.agents.spec.ExternalAgentRef

::: app.agents.spec.SpecialistSpec

## Orçamentos { #budgets }

::: app.agents.spec.BudgetSpec

## Alertas { #alerts }

::: app.agents.spec.NotificationSpec

::: app.agents.spec.AlertSpec

::: app.agents.spec.AlertAudience

## Configurações de modelo { #model-settings }

::: app.agents.spec.ModelSettingsSpec

## Observabilidade { #observability }

::: app.agents.spec.ObservabilitySpec

## Fala para texto { #speech-to-text }

O provedor, modelo, chave e idioma com os quais o ditado de um agente e notas de voz de canal herdadas
são transcritos, onde diferem dos da organização. A
chave é um id de segredo do cofre (vault), nunca a própria chave.
[Serviços de ML](../ml-services.md#which-engine-a-recording-reaches) tem a ordem
em que eles resolvem. Uma spec que carrega este bloco não pode ser importada para uma
implantação mais antiga que o bloco: sua spec recusa campos que não conhece.

::: app.agents.spec.SpeechToTextSpec

## Voz { #voice }

Como o agente conduz uma [chamada de voz](../voice.md): o modelo em tempo real, a chave do cofre,
a voz e os próprios limites da chamada. Opcional, e um bloco todo vazio se lê
como nenhum bloco, portanto specs escritas antes dele carregam inalteradas e `SPEC_VERSION` não
se moveu. Como o bloco fala-para-texto, uma spec que o carrega não pode ser importada
para uma implantação mais antiga que o bloco.

| Campo | O que contém |
|---|---|
| `provider` | Um provedor do catálogo em tempo real: `openai`, `azure`, `google` ou `xai` |
| `model` | Um modelo em tempo real desse provedor. Para Azure, deixe-o vazio e use os dois campos abaixo |
| `deployment` | Apenas Azure: o nome de implantação para o qual chamadas vão |
| `base_model` | Apenas Azure: o modelo de catálogo que essa implantação executa, que decide suas vozes e seu preço |
| `secret_id` | A chave do cofre usada nas chamadas — um id, nunca a chave |
| `voice` | Uma das vozes do modelo; vazio usa o padrão do modelo |
| `language` | Um código ISO-639-1 que o agente fala; vazio segue o chamador |
| `max_call_seconds` | A chamada mais longa, 60 a 3000; vazio é 600 (10 minutos) |
| `voice_note` | Até 1000 caracteres adicionados às instruções do agente apenas em chamadas |

Cada regra que abrange campos é verificada quando a versão é publicada, não enquanto
o rascunho é salvo, porque o Builder salva automaticamente entre escolher um provedor e
escolher seu modelo. Publicar é recusado, referenciando a seção de voz, quando:

- um provedor está faltando, ou o catálogo desta implantação não tem tal provedor;
- o modelo está faltando ou não é um modelo em tempo real que o catálogo oferece para esse
  provedor (para Azure, o modelo base), ou uma seção Azure não referencia nenhuma implantação;
- a voz não é uma das vozes do modelo;
- nenhuma chave é escolhida, ou a chave falha na verificação compartilhada: sua finalidade não é o
  provedor, seu tipo não é o do provedor (`api_key`, ou `azure_openai` para
  Azure), ela pertence a outra organização, ou o publicador não pode vê-la;
- o idioma não é um código que chamadas aceitam.

Capacidades que uma chamada não pode executar não bloqueiam publicar; elas são deixadas fora de
chamadas e o Builder as lista.

::: app.agents.spec.VoiceSpec

## Agentes de sistema { #system-agents }

Um [agente de sistema](../concepts.md#system-agent-spec) — um juiz avaliador, um gerador de casos, um
redator ou classificador de lacunas, o assistente de autoria — dele se exige mais. Salvar seu
rascunho recusa o que ele nunca pode usar; publicá-lo também recusa instruções em branco
e um `max_tokens` abaixo do piso (valor mínimo) do seu tipo. Ele executa com o que sua
versão pode carregar sozinha, e busca nas bases de conhecimento sobre as quais sua execução é.

::: app.agents.system_agents.unusable_parts

::: app.agents.system_agents.incomplete_parts

::: app.agents.system_agents.for_the_platform
