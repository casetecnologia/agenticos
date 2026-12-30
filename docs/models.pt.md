---
source_sha: "d148453c8ef8"
---

# Modelos e provedores { #models-and-providers }

!!! tip "Decidindo, e não configurando?"

    Esta página é a maquinaria. [Escolhendo um modelo](choosing-models.md) responde
    *qual* modelo um agente deve usar — pesos abertos ou fechado, o que realmente
    impulsiona a conta e por que a escolha é reversível.

O template a partir do qual esta plataforma cresceu construía um único modelo a partir de variáveis de ambiente.

Isso para de funcionar no momento em que várias organizações compartilham uma implantação: cada uma precisa
da sua própria chave, do seu próprio padrão e da capacidade de rotacionar qualquer um dos dois sem uma reimplantação.

Então um modelo é construído **por execução (run)**, a partir do banco de dados:

```
model profile → credential → unsealed secret → provider client → Model
```

Nada sobre qual modelo um agente usa vive no `.env`.

## Chaves de modelo pessoais { #personal-model-keys }

No **Acesso ao modelo** do Builder (construtor), mantenha **Usar a chave da organização** (o padrão) ou selecione **Cada usuário conecta a sua própria chave**. O modo pessoal mantém fixos o modelo e o endpoint do administrador. Ele suporta provedores de chat com chave de API, sem alternativas de contingência (fallback) de modelo nem overrides de modelo por conversa.

Um membro conectado abre o agente no chat web e conecta a sua chave pelo formulário privado acima do compositor ou nos controles do chat. As chaves nunca entram em mensagens, prompts ou instruções do agente. A mesma conexão é reutilizada entre agentes nesta organização com o mesmo provedor e endpoint. Uma chave faltante bloqueia a execução antes de uma requisição ao modelo; erros de autenticação nunca alternam para a chave da organização. Substitua a chave nas configurações do chat ou remova a conexão em **Cofre → Sua conexão de modelo**. Salvar uma chave não a testa contra o provedor.

O formulário de chave privada envia o perfil, o provedor, o endpoint e o modelo esperados mostrados ao usuário. Se esse destino mudar antes de salvar, o servidor recusa a chave com um conflito; o formulário recarrega o destino e limpa a chave digitada antes de outra tentativa.

O modo pessoal atualmente exclui canais (privados e de grupo), widgets, páginas hospedadas, execuções pela API HTTP, agendamentos, gatilhos, tópicos em segundo plano, voz, revisores e modelos de capacidade separados. Pause ou remova canais ativos, superfícies públicas e rotinas antes de publicar este modo. Criar ou reativar uma superfície incompatível é recusado, e o ambiente de execução impõe a mesma regra. Páginas hospedadas e JWTs de widget não identificam um membro conectado da instância.

A delegação é suportada no chat web conectado. Um subagente em modo pessoal deve usar exatamente o perfil de modelo selecionado em um agente raiz em modo pessoal. Pais em modo de organização não podem gastar chaves pessoais, e delegados pessoais não podem selecionar outro modelo ou endpoint. Esses limites são verificados na publicação, na admissão à superfície, na promoção e no ambiente de execução, incluindo delegações aninhadas e retomadas de aprovação.

Delegados em modo de organização mantêm as suas próprias credenciais. Especialistas inline herdam o modo do seu pai; especialistas dinâmicos em modo pessoal ficam no modelo configurado do seu pai. O acesso pessoal a MCP mantém os seus limites existentes de chamador.

Uma conexão de subagente faltante referencia o agente e a conexão de modelo. Abra as configurações de chat desse agente para conectar a sua chave; peça acesso ao seu proprietário se ele não estiver visível. O executor verifica a árvore de delegação antes das chamadas ao modelo e verifica novamente na retomada. Uma chave para outro endpoint, a chave de outro membro ou a chave de um aprovador nunca substitui a conexão faltante do chamador.

As credenciais são criptografadas para o seu proprietário no cofre e são excluídas quando o seu vínculo ou a sua conta de usuário é removida. Mudar o endpoint aprovado exige uma nova conexão. Rotacionar a chave de um membro não muda a chave de outro membro nem o perfil de modelo compartilhado.

Personificar outro membro nunca concede acesso às suas conexões de modelo pessoais: requisições para inspecionar, mudar ou usar a sua chave são recusadas antes do acesso ao cofre.

O histórico de conversa privada segue os destinos de modelo aprovados, incluindo alternativas de contingência; veja [histórico de chat](console.md#chat) para alternar conexões e retomar execuções aguardando.

## Um perfil de modelo { #a-model-profile }

Uma linha em uma organização: um rótulo, um provedor, um id de modelo, configurações padrão e
com qual [segredo do cofre](secrets.md) se autenticar.

A especificação (spec) de um agente referencia um por `model_profile_id`, e a execução o resolve.

!!! tip "O id do modelo é texto livre de propósito"

    Há um seletor para ajudar, mas o campo aceita qualquer coisa que você digite.

    Um provedor lança algo na manhã seguinte a qualquer lista aqui ter sido aquecida, e um
    campo que não consegue expressar "aquele" é um campo que as pessoas contornam editando
    a especificação à mão.

### Um perfil no qual um agente não pode ser executado { #a-profile-an-agent-cannot-run-on }

Um perfil pode indicar um modelo que não consegue manter uma conversa: um modelo de texto para fala
como `gpt-4o-mini-tts`, um modelo de voz em tempo real, um modelo de transcrição, um modelo de imagem,
um modelo de vídeo ou um modelo de embedding. Um agente em um deles falha no seu primeiro turno. Texto para fala, geração de imagem
e transcrição não usam perfis: cada recurso referencia o seu próprio
provedor e modelo.

A plataforma conhece esses modelos a partir dos seus próprios catálogos (as listas de voz em tempo real, texto para fala,
transcrição, imagem, vídeo e embedding). `GET /providers/model-profiles`
marca cada perfil com `chat_capable` e `output_modalities`, e
`GET /providers/{provider}/models` marca cada sugestão com `chat_capable`.
Esses dois campos também leem uma listagem do provedor que declara o que cada modelo emite
(OpenRouter e o roteador da Hugging Face fazem isso), quando o processo da API já
a buscou. Essa listagem só muda o que um seletor oferece. Ela nunca recusa uma
publicação, porque outro processo da API pode não a ter buscado. O console também
atualiza perfis salvos quando uma listagem é carregada posteriormente. Apelidos de provedor como
`openai_codex` e `google_cloud` usam os catálogos correspondentes do fornecedor. Então:

- O painel de modelo do Builder, os seletores de revisor e de especialista, os campos de modelo de acompanhamentos
  e de passo do navegador e o seletor de descrição de imagem da base de conhecimento não
  oferecem esse modelo. Se um agente já referencia um, o Builder ainda o mostra,
  marcado como não sendo um modelo de chat. Para um membro que pode gerenciar conexões, o
  Builder também lista os outros, marcados e não selecionáveis, para que possam ser
  removidos.
- O seletor de modelo do chat e o formulário do Builder para adicionar um modelo não
  sugerem esse modelo, e recusam um que seja digitado.
- A publicação recusa esse modelo como modelo do agente, de um revisor, de um especialista,
  modelo de passo do navegador ou modelo de acompanhamentos, e o referencia. Ela também recusa um
  perfil cujas alternativas de contingência incluam esse modelo. A mesma verificação é executada no rollback,
  na verificação do rascunho, na execução de teste do Builder e quando uma capacidade é habilitada
  a partir do chat. Uma versão armazenada nesse modelo ainda carrega, mas não pode ser
  restaurada enquanto o seu perfil indicar um modelo que não é de chat ou listar um como alternativa de contingência.
  Aponte esse perfil para um modelo de chat, ou publique uma nova versão.
- Uma execução deixa essa alternativa de contingência fora da sua cadeia, da mesma forma que uma excluída, quando
  ela foi adicionada ao perfil depois da publicação.
- Uma conversa que referencia esse modelo no lugar do próprio modelo do agente, a partir do
  chat ou pela API, é recusada antes de a execução começar.
- Um modelo que os catálogos não classificam, como um modelo Ollama ou um modelo
  lançado esta manhã, é permitido. Um modelo desconhecido não é uma recusa. Um perfil
  com o seu próprio endpoint (`base_url`) nunca é classificado, qualquer que seja o seu id de modelo:
  os catálogos descrevem a própria API do provedor, e um servidor compatível com OpenAI
  pode servir um modelo de chat sob qualquer nome.

O seletor de modelo de proatividade segue a mesma regra. A verificação estável de catálogo também
é executada quando a proatividade é configurada e sempre que um perfil é resolvido para uma
requisição de texto comum, incluindo descrição de imagem no momento da configuração e do worker.
Configurações antigas ainda carregam; substitua um modelo incompatível antes de usá-las.
Desligar continua possível. Nomes de implantação do Azure não são classificados
a partir dos IDs de modelo base do catálogo.

### O modelo no qual um novo agente começa { #the-model-a-new-agent-starts-on }

Não há modelo padrão para toda a organização. A especificação de um agente referencia o seu modelo,
e a publicação recusa uma especificação que não referencia nenhum.

Um novo agente que não referencia modelo começa no modelo da organização quando a
organização tem exatamente um modelo no qual um agente pode ser executado. Esse é um modelo de chat com uma
chave, ou um auto-hospedado salvo para ser executado sem chave, que a publicação aceita como está,
incluindo as alternativas de contingência. Isso se aplica a todas as maneiras de criar um agente: **Novo
agente** no console, `POST /agents` sem um `model_profile_id`, um modelo, uma
cópia de um rascunho que não tem modelo e um especialista promovido.

O Architect, o assistente da organização, escolhe o seu próprio modelo quando
publica: o primeiro modelo de chat que a publicação aceita, e nunca um modelo em um
[login do ChatGPT](#running-on-a-chatgpt-subscription). O Architect serve a
organização inteira, e um login é a assinatura de uma pessoa: execuções de membros que
não podem vê-lo no cofre são recusadas, e execuções daqueles que podem, como os
proprietários e administradores da organização, o gastam. Com apenas um login, o Architect aguarda
outro modelo.

Um login que alguém escolhe no seu rascunho, ou um modelo que recorre a um, fica
lá, mas só é publicado quando alguém que pode mudar as configurações da organização
o publica no Builder. Um
Architect já publicado em um login mantém esse modelo até que alguém que pode
mudar as configurações da organização escolha outro em **Build > Modelo** e
o publique.

O modelo é escrito no rascunho, de modo que o agente publica sem que ninguém abra
**Modelo**, e o seu histórico mostra em qual modelo ele foi publicado. Uma especificação que referencia
um modelo o mantém. O rascunho então conta como usando o modelo, de modo que o modelo não pode ser
excluído até que o agente passe a usar outro modelo ou seja excluído; arquivá-lo não é
suficiente. Para mudar apenas a chave ou o endpoint do modelo, edite-o diretamente
([Mudando a chave ou o endpoint de um perfil](#changing-a-profiles-key-or-endpoint)).

O rascunho fica sem modelo quando a organização não tem nenhum, ou tem mais de um.
Perfis que não podem executar um agente não contam: um perfil sem chave, um
modelo de texto para fala e os outros modelos em
[Um perfil no qual um agente não pode ser executado](#a-profile-an-agent-cannot-run-on), e nem um perfil que a
publicação recusaria, como um que recorre a esse modelo. Um modelo em
um [login do ChatGPT](#running-on-a-chatgpt-subscription) nunca é escolhido para
alguém, porque é a assinatura de uma pessoa, mas conta como um modelo.

Nem um novo agente é iniciado em um modelo cujas alternativas de contingência incluam um login entre
as três primeiras, as que uma execução tenta: quando o modelo falha, a execução de qualquer pessoa
que possa ver o login recorreria a essa assinatura. O Architect também
não escolhe esse modelo. Um autor ainda pode escolher um deliberadamente
e publicá-lo.

A publicação então recusa o rascunho com *No model selected — pick one under Build >
Model before publishing*. A recusa também marca o campo (`model_profile_id` em
`details.fields`), e o console mostra **Ir para Modelo** ao lado, que abre a
aba **Construir** no cartão **Modelo**.

### Mudando a chave ou o endpoint de um perfil { #changing-a-profiles-key-or-endpoint }

Os agentes referenciam um perfil pelo seu id. Para mover um modelo para outra chave, outro
endpoint ou a outra API da OpenAI, edite o perfil diretamente:
`PATCH /providers/model-profiles/{id}` muda `secret_id`, `base_url`, `api`,
`params` ou `label` e mantém o id. Todo agente no perfil usa a mudança
a partir da sua próxima execução. Ninguém precisa republicar nada.

No Builder, **Chave** lista as chaves do cofre que você pode usar para o provedor selecionado. Abrir a lista a atualiza. Se uma chave salva estiver indisponível, escolha uma substituta. Confirme a mudança com **Atualizar modelo** para aplicá-la a todos que usam o perfil. Para manter o perfil atual intacto, abra **Configurações do perfil**, insira um novo **Nome** e escolha **Adicionar modelo**.

Uma edição tem as mesmas regras da criação e precisa da mesma permissão `models:manage`.
Uma nova chave deve estar no cofre desta organização, ser visível para você
e estar armazenada para o provedor do perfil. Um novo endpoint verifica a chave armazenada da
mesma maneira, porque o endpoint é para onde a chave é enviada. Um provedor que precisa de
uma chave não pode perdê-la. Um provedor sem chave e sem nenhuma chave mantém um endpoint. Um rótulo
deve permanecer único.

Se você mudar o endpoint e não enviar `api`, uma API que era
apenas o padrão do endpoint antigo passa para o padrão do novo endpoint, e uma API que
alguém escolheu fica. O registro de auditoria registra `model_profile.updated` com os
nomes dos campos mudados, não os seus valores. Você não pode mudar o provedor nem
o id do modelo. Outro modelo é outro perfil.

`models:manage` é, portanto, a autoridade para mover todo agente em um modelo,
incluindo agentes que você não pode editar: um novo endpoint recebe as suas requisições a partir
da próxima execução. Proprietários (Owners), Administradores (Admins) e Builders a detêm. Um [papel personalizado](permissions.md#custom-roles)
pode dá-la às pessoas que gerenciam os modelos da organização.

### Um perfil sem chave { #a-profile-without-a-key }

Se você excluir uma chave do cofre, os seus perfis ficam com `secret_id` definido como
null, e `GET /providers/model-profiles` os marca `missing_key: true`. Um
perfil salvo sem chave de propósito é diferente: um modelo auto-hospedado ou um
gateway que não autentica nada, em um provedor sem chave com um endpoint, como
um Ollama na sua rede ou um servidor compatível com OpenAI. Ele registra isso como
`runs_without_key` e continua sendo executado. Um perfil de gateway que tinha uma chave e a perdeu
é marcado `missing_key` como qualquer outro. Então:

- Os seletores de modelo de agente e de chat não o oferecem. Se um agente já o referencia, o
  Builder o mostra com um selo **sem chave** e diz para você dar-lhe uma chave.
- A publicação o recusa e referencia o modelo. Ela também recusa um perfil cujas três primeiras
  alternativas de contingência incluam um sem chave, porque uma execução o pularia. Uma execução nele
  falha com "no key configured".
- Para repará-lo, abra um agente nesse modelo e escolha uma chave em **Modelo**, depois
  pressione **Atualizar modelo**. Todo agente no modelo volta a funcionar.

### Excluindo um perfil { #deleting-a-profile }

`DELETE /providers/model-profiles/{id}` recusa um perfil que os agentes usam. A
resposta é `409 IN_USE`, e `details.agents` lista cada agente que você pode ver, por id
e nome. `details.hidden_agents` conta os agentes que você não pode ver. Um perfil está
em uso quando o rascunho de um agente, a sua versão servida ou uma versão que um ambiente
fixa referencia o perfil em qualquer lugar: como modelo do agente, de um revisor ou de um
especialista, ou em uma capacidade, como o modelo de acompanhamentos ou o modelo de passo do navegador.

Agentes arquivados contam, porque desarquivar restaura a versão que eles
serviam. A recusa os marca `archived`: um agente arquivado não pode publicar, então
exclua-o, ou restaure-o e mova-o. Versões antigas que nada serve não
contam. Mova os outros agentes para outro modelo primeiro. Para mudar apenas a chave, edite o perfil
em vez disso.

### Alternativas de contingência { #fallbacks }

Um perfil pode listar perfis de alternativa de contingência, tentados em ordem. Apenas os três primeiros são
usados pelo executor e verificados na publicação. A interrupção de um provedor não deve
derrubar os agentes de uma organização quando ela tem uma segunda chave ou um segundo
provedor configurado.

Uma requisição passa para o próximo perfil quando o provedor a recusa — um 5xx, um limite de taxa, um tempo limite, uma conexão perdida — ou quando o modelo fosse ignorar silenciosamente uma
configuração da qual a requisição depende, como `stop_sequences` ou
`parallel_tool_calls: false`; esse é pulado antes de qualquer coisa ser enviada. Duas
respostas são mantidas, nunca repetidas em outro provedor:

- **Uma recusa** (`finish_reason` `content_filter`). O conteúdo foi julgado, não
  o provedor; enviar a mesma conversa ao próximo provedor até um
  concordar não é para o que serve uma recusa.
- **Uma resposta cortada em `max_tokens`**. Ela já custou os seus tokens, e o próximo
  perfil os pagaria novamente por uma resposta igualmente longa.

Cada perfil de alternativa de contingência recebe as suas próprias configurações — a sua temperatura, o seu limite de tokens, o seu cache — com os `model_settings` do agente por cima, como o primário
recebe. Cada execução começa no primário novamente; uma alternativa de contingência que serviu uma requisição não
é lembrada para a próxima. Uma resposta transmitida em streaming só recorre antes do seu
primeiro evento: uma vez que o texto chegou ao leitor, um erro encerra o turno.

O orçamento é verificado antes de cada perfil ser tentado, não apenas o primeiro, de modo que um
orçamento esgotado para a cadeia. Uma resposta que o provedor rejeitou depois de
contar os seus tokens também é lançada contra o orçamento. Um plano pessoal do ChatGPT
não pode estar em uma cadeia de forma alguma, e uma alternativa de contingência de login pessoal só é usada no
próprio chat do seu proprietário, nunca para trabalho agendado ou em segundo plano.

O manifesto da execução registra cada tentativa, o perfil que falhou e por quê, e a
cascata da requisição e a discriminação de custo referenciam o modelo que respondeu, precificado às
taxas do seu próprio provedor.

!!! warning "A linha da execução informa o primário"

    A linha da execução é escrita antes da primeira requisição, carregando o rótulo, o provedor e o id do segredo do perfil **primário**, e os mantém se uma alternativa de contingência serviu
    o turno. Então "qual chave está custando mais" conta o gasto de uma alternativa de contingência
    contra a chave do primário. Abra o manifesto da execução para ver qual perfil
    respondeu.

### Configurações do modelo { #model-settings }

Por perfil, e substituíveis por agente por meio dos `model_settings` da especificação:
`temperature`, `top_p`, `max_tokens`, `parallel_tool_calls`, `timeout`. Veja
[a referência da especificação](reference/spec.md#model-settings).

**O cache de prompt está ligado por padrão**, por meio da configuração neutra em relação ao provedor `cache` do Pydantic AI. Cada requisição de uma execução reenvia as instruções, os esquemas de ferramentas e todo o histórico, de modo que o prefixo estável e a conversa são
marcados como breakpoints de cache e cada requisição lê a anterior a partir do cache.
Isso se aplica onde quer que um provedor aceite cache explícito — Anthropic, os modelos Anthropic do Bedrock, os modelos Anthropic e Gemini do OpenRouter, OpenAI a partir do GPT-5.6 -
e não muda nada em um que faz cache por si só, como o Google. Os outros
modelos do Bedrock, Nova entre eles, recusam um ponto de cache dentro de uma mensagem, de modo que para eles apenas
as instruções e as ferramentas são colocadas em cache. Isso vale mesmo quando o perfil, ou um
perfil de alternativa de contingência, pede cache completo; os outros perfis na mesma cadeia
mantêm os seus. `cache: false` explícito permanece desligado; uma configuração conflitante
`bedrock_cache_messages` é desabilitada.

Um perfil o desliga com `cache: false`, ou coloca em cache apenas as instruções e
ferramentas com `cache: {"messages": false}`. Outras flags específicas de provedor que um perfil
já define, como `anthropic_cache_messages`, ainda vencem para esse perfil.

Um endpoint **Personalizado (compatível com Anthropic)** coloca a conversa em cache com um
breakpoint de cache na última mensagem, e não o automático de nível superior da Anthropic. Um
gateway como o 9router substitui cada breakpoint no prompt de sistema, nas ferramentas e nas
mensagens por quatro dos seus, mas encaminha o de nível superior, e a Anthropic
recusa uma requisição com cinco.

Briefing diário, sugestões e manutenção de memória expõem esses padrões no
seletor de modelo da organização, junto com o esforço de raciocínio. As mudanças são salvas
explicitamente no perfil de modelo compartilhado e afetam cada consumidor desse perfil.
Controles não definidos não enviam override; deixe parâmetros não suportados nos padrões do provedor.

Os agentes podem substituir o raciocínio por meio da
[capacidade `thinking`](reference/capabilities.md#thinking), que usa a configuração neutra em relação ao provedor do Pydantic AI. Papéis em segundo plano não têm especificação de agente e usam o padrão `thinking` do perfil diretamente.

### Responses ou Chat Completions { #responses-or-chat-completions }

A OpenAI publica duas APIs para os mesmos modelos, e um perfil em `openai`,
`azure`, `stav` ou `xindu` armazena para qual delas as suas requisições vão: `responses` ou `chat`. Um
perfil `google` escolhe entre geração padrão e
[a API Interactions](#googles-interactions-api). Todos os outros provedores servem uma
API e não armazenam nada aqui.

Nenhuma das duas está certa em todos os lugares. Os modelos mais novos da OpenAI são servidos apenas em Responses
e respondem ao Chat Completions com um 400, enquanto a maioria dos servidores compatíveis com OpenAI -
vLLM, LM Studio, um proxy LiteLLM — implementa apenas Chat Completions. Então a
escolha é um campo no perfil, em **Agentes → adicionar um modelo → API**, e o
formulário começa no padrão:

| Perfil | Padrão |
|---|---|
| `openai`, sem endpoint (a própria API da OpenAI) | `responses` |
| `openai` com um endpoint | `chat` |
| `xindu` | `responses` por padrão, `chat` com um endpoint personalizado |
| `azure` | `chat`, porque a API Responses precisa de um `api_version` recente e o segredo pode fixar um mais antigo |
| `stav` | a partir do modelo: `chat` onde ele é servido, caso contrário `responses` |

O padrão é apenas onde o formulário começa. Um endpoint regional da OpenAI como
`https://eu.api.openai.com/v1` é um endpoint que serve Responses, então escolha-a
lá. Uma escolha omitida é armazenada como o seu padrão, de modo que mudar o padrão
depois não move um perfil existente.

**Um perfil Responses não mantém conversas com a OpenAI.** A API Responses
armazena cada resposta no lado da OpenAI, a menos que lhe digam para não fazê-lo, enquanto o Chat
Completions não armazena nada por padrão, de modo que um modelo Responses envia
`store: false`. O raciocínio é carregado entre turnos como conteúdo criptografado, e não
por um id de resposta armazenada, de modo que nada precisa da cópia armazenada. Um perfil que
a quer define `openai_store` como `true` nas suas configurações.

### A API Interactions do Google { #googles-interactions-api }

Um perfil `google` envia as suas requisições à API de geração padrão do Gemini, a menos que
escolha `interactions` em **Agentes → adicionar um modelo → API**. Isso constrói o
`GoogleInteractionsModel` do Pydantic AI na mesma chave. É opt-in: um perfil existente
e um novo que não escolhe nada ficam em `chat`.

O AgenticOS envia a conversa completa, incluindo pensamento assinado, com
`store: false` em cada requisição Interactions. Ele repete o histórico quando
você alterna APIs e não depende de um ID de interação anterior. Esta configuração
descreve a requisição. Verifique a política de dados do provedor para os termos de retenção.

| | Geração padrão (`chat`) | Interactions (`interactions`) |
|---|---|---|
| Parâmetro de armazenamento de interação | Não aplicável | `store: false` |
| Continuação | Todo o histórico a cada requisição | Todo o histórico a cada requisição, incluindo pensamento assinado |
| Ferramentas nativas | Busca na web, obtenção na web, execução de código, busca de arquivos, geração de imagem, uso de computador | As mesmas sem uso de computador, mais servidores MCP remotos |
| Configurações que ela ignora, com um aviso | `extra_body`, `logit_bias`, `parallel_tool_calls` | `top_k`, `presence_penalty`, `frequency_penalty`, `logit_bias`, `parallel_tool_calls`, `max_retries` |
| Custo e orçamentos | Precificado por modelo | O mesmo: precificado por modelo e provedor |

Perfis do Google Vertex AI (`google_cloud`) ainda não a oferecem. Um teste mantém a
tabela alinhada ao Pydantic AI instalado, de modo que uma atualização do framework que mude uma linha falha
até esta página também ser mudada.

### Onde as requisições de um perfil Stav são executadas { #where-a-stav-profiles-requests-run }

Um perfil em `stav` armazena uma região: `eu`, `eea` ou `global`. A Stav responde apenas
a partir de endpoints que computam nessa região, faz failover apenas dentro dela e
recusa uma requisição que não pode servir lá. `global` não define limite próprio. A região apenas estreita o que a própria política do workspace da Stav permite.

Defina-a em **Agentes → adicionar um modelo → Região**. O formulário começa em `eu`, e uma
região omitida é armazenada como `eu`, de modo que um perfil nunca sai da UE a menos que tenha sido
salvo com `eea` ou `global`.

A integração usa o `StavProvider` do Pydantic AI, que dá a cada modelo o perfil do seu criador
(regras de esquema, tags de raciocínio, quais recursos exclusivos da OpenAI se aplicam), e não o da OpenAI.

A região é enviada como o cabeçalho `X-Stav-Runs-In` em cada requisição, não no
corpo, de modo que um `extra_body` nas configurações do perfil não pode substituí-la.

A lista de modelos no formulário é pedida com o mesmo cabeçalho, de modo que oferece apenas os
modelos que uma execução na região escolhida pode usar, e mudar a região lista novamente.
`global` lista todos os modelos a que a chave pode ter acesso.

Catálogos Stav personalizados usam a chave do cofre selecionada no formulário. O chamador deve ser capaz de ver essa chave; a aplicação nunca escolhe uma chave oculta da organização para uma URL personalizada. Caches de catálogo autenticados são separados por credencial. `extra_headers` em nível de requisição não podem substituir a restrição UE ou EEE do perfil.

### Gateway Otari { #otari-gateway }

Selecione **Otari** ao adicionar um modelo, salve uma chave de API Otari no cofre e selecione-a para o perfil. **Endpoint** é obrigatório: insira `https://api.otari.ai/api/v1` para o Otari hospedado. Para uma conta Otari UE, defina `https://eu.api.otari.ai/api/v1`; para um gateway auto-hospedado, use a sua raiz de API terminando em `/api/v1`, acessível a partir da API e dos workers.

Clique em **Carregar modelos** depois de escolher o endpoint e a chave. Editar qualquer um dos dois exige confirmar o destino novamente; digitar um endereço nunca envia a chave.

As sugestões de modelos vêm do endpoint autenticado `/models` daquele gateway, usando a chave selecionada. Um endpoint personalizado exige `models:manage` e acesso àquela chave. Os caches de catálogo são separados por endpoint e credencial; uma listagem personalizada que falha nunca substitui o catálogo hospedado. O campo de modelo também aceita um seletor de modelo como `anthropic:claude-sonnet-4-6`, ou um apelido/política de roteamento configurado no Otari.

A integração usa o `OtariProvider` integrado do Pydantic AI com o seu modelo Chat Completions. Um seletor `provider:model` como `anthropic:claude-sonnet-4-6` recebe o perfil de família de modelos daquele fornecedor. Um apelido de roteamento ou um seletor que referencia um host de vários fornecedores sem identificar a família do modelo usa os padrões do Chat Completions. O gateway ainda recebe o mesmo ID de modelo. Verifique opções avançadas como esforço de raciocínio ao atualizar um perfil com um desses seletores.

As requisições sempre usam Chat Completions; o formulário não oferece Responses nem os controles de região da Stav. Chaves e endpoints são passados explicitamente a partir do perfil, sem uma alternativa de contingência de ambiente `OTARI_*` ou `OPENAI_API_KEY`. Os orçamentos e o roteamento do gateway Otari são controles adicionais; o AgenticOS ainda aplica os seus próprios orçamentos e aprovações.

Seletores diretos `provider:model` usam o preço de catálogo incluído do modelo upstream para os orçamentos do AgenticOS; apelidos de roteamento puros e modelos desconhecidos permanecem explicitamente precificados parcialmente. Essas são estimativas de preço upstream: use a visão de uso do Otari para as cobranças do gateway.

## Provedores { #providers }

Provedores de chat suportados pelo Pydantic AI, a Stav com o seu roteamento regional entre eles, mais o Otari por meio do seu provedor integrado e o MiniMax por meio da sua API compatível.

Provedores padrão usam a inferência de modelo e provedor do Pydantic AI. A plataforma registra formas de credencial e integra pacotes de provedores onde necessário.

!!! info "O que URL personalizada significa"

    O SDK do provedor referencia um parâmetro de endpoint, de modo que você pode apontar um perfil para um
    gateway, um proxy LiteLLM ou um servidor de modelos na sua própria rede, em vez da
    API pública do fornecedor.

    É um campo no **perfil**, não na chave. Uma chave diz o que
    autentica, um endpoint diz para onde a requisição vai — de modo que a mesma chave pode
    ficar na frente de um proxy de homologação e de um de produção como dois perfis.

    Uma chave só é enviada a um endpoint para o qual está armazenada. Adicione o endpoint à chave
    no cofre, ou adicione a chave a partir deste formulário, que a armazena para o endpoint
    digitado aqui ([Para onde uma chave pode ser enviada](secrets.md#where-a-key-may-be-sent)).

    Defina-o em **Agentes → adicionar um modelo → Endpoint**, que aparece apenas para os
    provedores marcados abaixo. Armazenar um para um provedor que não tem nenhum é recusado,
    em vez de aceito e descartado.

### Hospedado { #hosted }

| Provedor | id | Credencial | URL personalizada |
|---|---|---|---|
| OpenAI | `openai` | Chave de API, ou nenhuma | ✓ |
| Anthropic | `anthropic` | Chave de API | ✓ |
| Google Gemini | `google` | Chave de API | ✓ |
| TypeSafe (Jev) | `typesafe` | Chave de API | ✓ |
| OpenRouter | `openrouter` | Chave de API |  ✓ |
| Otari | `otari` | Chave de API | ✓ |
| Alibaba Cloud | `alibaba` | Chave de API | ✓ |
| Cerebras | `cerebras` | Chave de API | |
| DeepSeek | `deepseek` | Chave de API | |
| Fireworks AI | `fireworks` | Chave de API | |
| GitHub Models | `github` | Chave de API | |
| GitHub Copilot | `github_copilot` | token de conta / login pessoal | |
| Groq | `groq` | Chave de API | |
| Heroku AI | `heroku` | Chave de API | ✓ |
| LLMTR | `llmtr` | Chave de API | |
| MartLLM | `martllm` | Chave de API | ✓ |
| Requesty | `requesty` | Chave de API | ✓ |
| Atlara | `atlara` | Chave de API | ✓ |
| Straitly | `straitly` | Chave de API | ✓ |
| bf16.ai | `bf16` | Chave de API | ✓ |
| WorldRouter | `worldrouter` | Chave de API | ✓ |
| Cheaper Inference | `cheaper_inference` | Chave de API | ✓ |
| Hopscotch | `hopscotch` | Chave de API | ✓ |
| Voight | `voight` | Chave de API | ✓ |
| TrustedRouter | `trustedrouter` | Chave de API | ✓ |
| Xindu | `xindu` | Chave de API | ✓ |
| Mistral | `mistral` | Chave de API | |
| MiniMax | `minimax` | Chave de API | ✓ |
| Kimi Code (plan) | `kimi_code` | Chave de API | ✓ |
| Alibaba Coding Plan | `alibaba_coding_plan` | Chave de API | ✓ |
| OpenCode Go | `opencode_go` | Chave de API | ✓ |
| Ollama Cloud | `ollama_cloud` | Chave de API | ✓ |
| Nous Portal | `nous_portal` | Chave de API | ✓ |
| Inception | `inception` | Chave de API | ✓ |
| Cline | `cline` | Chave de API | ✓ |
| Chutes | `chutes` | Chave de API | ✓ |
| Synthetic | `synthetic` | Chave de API | ✓ |
| CLIProxyAPI (subscription gateway) | `cliproxyapi` | Chave de API | ✓ |
| Moonshot AI | `moonshotai` | Chave de API | |
| Nebius AI Studio | `nebius` | Chave de API | |
| OVHcloud AI Endpoints | `ovhcloud` | Chave de API | |
| SambaNova | `sambanova` | Chave de API | ✓ |
| Stav.ai | `stav` | Chave de API | ✓ |
| Together AI | `together` | Chave de API | |
| Vercel AI Gateway | `vercel` | Chave de API | |
| Z.AI | `zai` | Chave de API | ✓ |
| xAI (Grok) | `xai` | Chave de API | ✓ (`api_host`) |
| Cohere | `cohere` | Chave de API | |
| Hugging Face | `huggingface` | Chave de API | ✓ |

O LLMTR lista apenas modelos que anunciam `CHAT_COMPLETIONS`. Um modelo sem um preço revisado no snapshot embutido só pode ser executado sem um teto ativo em dólares; o seu custo permanece marcado como incompleto. Uma execução com orçamento também recusa novas chamadas ao LLMTR quando o uso anterior tem um custo desconhecido.

Selecione **MiniMax** para a sua API Chat Completions compatível com OpenAI. Armazene a sua chave de API do M Plan como uma chave do cofre MiniMax; uma chave de API medida usa a sua própria cobrança em vez disso. Um Endpoint vazio usa `https://api.minimax.io/v1`; defina um Endpoint personalizado apenas para a região ou gateway ao qual a sua chave pertence. Insira o ID exato do modelo da sua conta, por exemplo `MiniMax-M3.1-Flash`; esta integração não enumera um catálogo específico do plano. O histórico do MiniMax tem a sua própria identidade de provedor, de modo que o raciocínio criptografado da OpenAI não é enviado a ele. Os preços de token, quando conhecidos, são estimativas de orçamento, e não a sua fatura de assinatura.

Para um **Z.AI GLM Coding Plan**, selecione **Z.AI** e defina explicitamente **Endpoint** como `https://api.z.ai/api/coding/paas/v4` (global) ou `https://open.bigmodel.cn/api/coding/paas/v4` (China), usando uma chave para esse plano e região. Deixar o Endpoint vazio mantém a API medida comum; perfis existentes não mudam.

**Chaves de plano de assinatura.** Mais quatro provedores cobram um plano de assinatura por meio de uma chave de plano para um endpoint compatível com OpenAI. Armazene a chave do plano sob a finalidade correspondente do cofre; a lista de modelos vem do próprio catálogo daquela chave, e um Endpoint vazio usa o padrão do plano.

| Provedor | Endpoint padrão | Outra região ou observação |
|---|---|---|
| Kimi Code (plan) | `https://api.kimi.ai/coding/v1` | China: `https://api.kimi.com/coding/v1` |
| Alibaba Coding Plan | `https://coding-intl.dashscope.aliyuncs.com/v1` | China: `https://coding.dashscope.aliyuncs.com/v1` |
| OpenCode Go | `https://opencode.ai/inference/go/openai/v1` | Modelos não servidos por este protocolo são recusados pelo endpoint |
| Ollama Cloud | `https://ollama.com/v1` | Modelos em nuvem da sua conta Ollama |

Uma chave de plano não é intercambiável com a chave de API medida do fornecedor. Alguns fornecedores restringem chaves de plano a ferramentas de codificação; usar uma a partir de uma plataforma de agentes é a sua decisão e pode limitar ou suspender o plano. Os orçamentos do AgenticOS tratam esse uso como uso de assinatura sem preço.

**Sessões do OpenCode Go.** O AgenticOS envia `x-opencode-session` e o seu próprio agente de usuário `agenticos/<version>` nas requisições de modelo Go. Um agente publicado usa o seu ID estável de agente dentro da conversa, de modo que renomeá-lo não muda a sessão. Especialistas inline e dinâmicos usam escopos separados de pai e nome; revisores têm o seu próprio escopo. Sem uma conversa, o ID da execução é usado; modelos construídos fora de uma execução mantêm uma sessão gerada ao longo da sua cadeia de alternativas de contingência. `extra_headers` explícitos ainda substituem qualquer um dos cabeçalhos.

O OpenCode Go é destinado ao tráfego típico de agente de codificação. Esses cabeçalhos de roteamento não mudam o uso permitido da assinatura; configurar um perfil Go não o torna inferência irrestrita de uso geral.

**Mais contas compatíveis com OpenAI.** Nous Portal, Inception, Cline, MartLLM, Requesty, Atlara, Straitly, bf16.ai, Cheaper Inference, Hopscotch, Voight, TrustedRouter, Xindu, Chutes e Synthetic recebem a chave do próprio console desse serviço. Um Endpoint vazio usa o seu padrão abaixo, e a lista de modelos vem do catálogo da chave. Assinaturas do Nous Portal, Chutes e Synthetic não têm preço. O AgenticOS precifica créditos Cline e uso Inception onde conhece o preço do modelo.

| Provedor | Endpoint padrão |
|---|---|
| Nous Portal | `https://inference-api.nousresearch.com/v1` |
| Inception | `https://api.inceptionlabs.ai/v1` |
| Cline | `https://api.cline.bot/api/v1` |
| MartLLM | `https://api.martllm.com/v1` |
| Requesty | `https://router.requesty.ai/v1` |
| Atlara | `https://api.atlara.ai/v1` |
| Straitly | `https://api.straitly.ai/v1` |
| bf16.ai | `https://api.bf16.ai/v1` |
| WorldRouter | `https://inference-api.worldrouter.ai/v1` |
| Cheaper Inference | `https://api.cheaperinference.com/v1` |
| Hopscotch | `https://api.hopscotchlabs.ai/v1` |
| Voight | `https://gateway.voight.xyz/v1` |
| TrustedRouter | `https://api.trustedrouter.com/v1` |
| Xindu | `https://xindu.xyz/v1` |
| Chutes | `https://llm.chutes.ai/v1` |
| Synthetic | `https://api.synthetic.new/openai/v1` |

**WorldRouter.** Use a sua chave de API [WorldRouter](https://www.worldrouter.ai) em um
perfil do cofre. O seletor de modelo lê o catálogo autenticado e preserva
IDs de modelo, incluindo sufixos de roteamento. Comprimentos de contexto e preços não são inferidos
a partir de nomes de modelos. Defina preços de token personalizados no perfil para execuções com um limite em dólares;
sem esses preços, execuções sem teto permanecem disponíveis e os custos ficam sem preço.

**Requesty na UE.** Defina o Endpoint como `https://router.eu.requesty.ai/v1` para manter o processamento da Requesty na UE; a inferência só fica lá com um id de modelo da UE (terminando em `@eu`).

**Preços da Requesty.** A Requesty pode cobrar uma margem sobre o seu provedor upstream. Defina preços de token personalizados no perfil para usá-la com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos Requesty ficam sem preço. Veja [preços da Requesty](https://www.requesty.ai/pricing).

**Preços da Atlara.** A Atlara pode cobrar uma taxa diferente da do criador do modelo, e a sua lista de modelos não carrega preços. Defina preços de token personalizados no perfil para usá-la com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos Atlara ficam sem preço. Veja [modelos da Atlara](https://atlara.ai/models).

**Preços da Straitly.** A Straitly cobra as suas próprias taxas por token, que podem diferir das do criador do modelo. Defina preços de token personalizados no perfil para usá-la com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos Straitly ficam sem preço. Veja [preços da Straitly](https://straitly.ai/pricing).

**Preços da bf16.ai.** A bf16.ai cobra as suas próprias taxas por token, que podem diferir das do criador do modelo, e apelidos de roteamento como `bf16/auto` selecionam um modelo por requisição. Defina preços de token personalizados no perfil para usá-la com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos bf16.ai ficam sem preço. Veja [preços da bf16.ai](https://bf16.ai/pricing) e [documentação da bf16.ai](https://bf16.ai/docs).

**Preços da Cheaper Inference.** O seletor lista modelos que suportam Chat Completions. As [taxas](https://api.cheaperinference.com/public/models) podem variar por rota. Defina preços de token de entrada e saída no perfil para usar um limite em dólares. Sem esses preços, execuções sem limite ainda estão disponíveis e não mostram estimativa de custo.

**Preços da Hopscotch.** O seletor lista os modelos Hopscotch que servem Chat Completions; modelos de embedding ficam fora dele. O mesmo filtro se aplica a um endpoint personalizado: cada modelo que ele lista precisa de `chat_completions` em `uniblock.endpoint_families`, de modo que um proxy que retorna ids de modelo sem esse campo mostra um seletor vazio mesmo quando as requisições de chat funcionam. Ids de modelo são fixados como `provider/model`, por exemplo `z-ai/glm-5.3`. Defina preços de token personalizados no perfil para usá-la com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos Hopscotch ficam sem preço. Veja a [documentação da Hopscotch](https://docs.hopscotchlabs.ai/integrations/overview).

**Preços da Voight.** A Voight cobra as suas próprias taxas por token, que podem diferir das do criador do modelo. Ids de modelo são `vendor/model`, por exemplo `qwen/qwen3.8-27b`. Defina preços de token personalizados no perfil para usá-la com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos Voight ficam sem preço. Veja [modelos e preços da Voight](https://voight.xyz/models) e a [documentação da Voight](https://docs.voight.xyz/gateway/quickstart).

**TrustedRouter.** O [TrustedRouter](https://trustedrouter.com) roteia para modelos de muitos provedores. Armazene uma chave do seu [console](https://trustedrouter.com/console/api-keys). O seletor lê a sua lista pública de modelos, de modo que ele se preenche antes de uma chave ser armazenada, e essa lista é pedida a um Endpoint seu sem a chave. As requisições carregam `X-Title: AgenticOS`, de modo que o TrustedRouter pode ver de onde vem o uso; um `X-Title` nos `extra_headers` do perfil o substitui. As taxas diferem por modelo e rota. Defina preços de token personalizados no perfil para usá-lo com um limite em dólares. Sem esses preços, execuções sem teto permanecem disponíveis e os seus custos TrustedRouter ficam sem preço. Veja a [documentação do TrustedRouter](https://trustedrouter.com/docs).

**Xindu.** [Obtenha uma chave de API](https://xindu.xyz) e salve a chave no cofre sob **Xindu**. Selecione-a para listar os modelos disponíveis para aquela chave. Deixe **Endpoint** vazio para Responses ou escolha Chat Completions no campo **API**. Defina preços de token no perfil para usar um limite em dólares. Sem preços, execuções sem teto permanecem disponíveis e o seu custo fica sem preço.

**Preços da MartLLM.** As taxas do marketplace variam por rota. O AgenticOS não infere uma fatura a partir do snapshot de um criador de modelo nem da média móvel do catálogo. Defina preços de token personalizados no perfil para execuções com um teto em dólares; sem eles, execuções sem teto permanecem disponíveis e os custos ficam sem preço. Taxas personalizadas são a sua política contábil, não uma cobrança verificada do marketplace. Veja [cobrança e limites de preço da MartLLM](https://martllm.com/docs/pricing).

**Seu próprio gateway CLIProxyAPI.** Contas cujos fornecedores não oferecem chave de plano (Antigravity, Grok Build, Devin, Muse Code, login Kimi Code e outros) também podem ser usadas por meio de um gateway [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI) que você ou o seu operador executam fora da pilha. [Contas de assinatura](#subscription-accounts) são a mesma ideia integrada, com as contas de cada pessoa mantidas separadas. Faça login nas contas no gateway com os seus próprios comandos de login, adicione uma chave de cliente em `access.api-keys`, depois crie um perfil **CLIProxyAPI (gateway de assinatura)** com o seu Endpoint (por exemplo `http://cliproxyapi:8317/v1` para um contêiner de gateway na rede da implantação) e essa chave de cliente. Cada conta que o gateway detém está disponível para quem puder usar o perfil, então execute um gateway pessoal para uma conta pessoal. Adicione o host do gateway a `OUTBOUND_PRIVATE_ALLOWLIST`; endereços de loopback nunca são acessíveis a partir do servidor. Os fornecedores podem limitar ou suspender contas usadas dessa maneira; esse risco é do proprietário da conta.

Escolha a chave do cofre e confirme o destino antes de carregar modelos. Um catálogo personalizado usa apenas essa chave e endpoint; uma listagem indisponível deixa o campo de modelo editável, em vez de substituir o catálogo geral da API. As estimativas de orçamento do AgenticOS não medem a sua cota de assinatura restante.

### Contas de assinatura { #subscription-accounts }

Se a implantação não tiver gateway de assinatura configurado, **Configurações → Assinaturas** explica que as assinaturas não estão habilitadas, em vez de mostrar uma página em branco. **Tentar novamente** atualiza a disponibilidade depois que um administrador configura o gateway; ele não inicia um login de provedor. Leituras que falham mostram um erro com uma ação de nova tentativa.

No editor de agente e no seletor de modelo do chat, comece com **Suas assinaturas**, escolha um provedor familiar como **Claude Code (Pro, Max)** ou **ChatGPT (Codex)**, depois **Conectar**. O login abre ali mesmo e retorna ao seletor de modelo; a lista vem das contas conectadas daquele fornecedor, não de um palpite baseado em nomes de modelos. Contas indisponíveis oferecem **Reconectar**. Você ainda pode gerenciar e desconectar contas em **Configurações → Assinaturas**. Chaves de API da organização são um grupo separado; gateways e endpoints configurados manualmente estão em **Avançado / endpoint personalizado**. Perfis existentes `subscription_accounts` e `cliproxyapi` mantêm os seus IDs de API.

Catálogos de chat mostram cada entrada capaz de chat, em vez de parar silenciosamente em 100. O seletor mostra o número de escolhas, se o catálogo está ao vivo ou é uma alternativa de contingência limitada, e uma ação de atualizar. O OpenRouter mostra a sua região atual de catálogo; mudá-la é explícito e preserva essa região ao salvar o novo modelo. Modelos salvos mantêm as suas próprias configurações de conexão.

Na conversa de configuração, o administrador da aplicação pode responder à pergunta de IA com **Minha assinatura** e entrar com um plano Claude ou ChatGPT que já paga. É opcional, fica oculto quando a implantação não tem gateway de assinatura, e a conta permanece pessoal: ela não configura o modelo inicial compartilhado da organização. O início de um membro não tem etapa de assinatura; os membros conectam as suas próprias contas em **Configurações → Assinaturas**.

Com `models:manage`, você pode usar o AgenticOS integrado em uma nova organização escolhendo o seu próprio modelo de chat. Isso usa padrões incluídos e deixa as configurações de modelo compartilhadas e as edições não publicadas do Builder inalteradas. Sem essa permissão, o seletor mostra o modelo em uso e diz que alguém que pode gerenciar os modelos da organização pode mudá-lo. Sem um modelo de chat ou um modelo da organização, o cartão de configuração permanece, e diz a alguém que não pode conectar um modelo que um administrador conecta um para a equipe. Outros agentes ainda exigem publicação antes do chat normal.

Quando várias contas pessoais estão conectadas, abra a aba **Conta** e escolha a conta, assim como você escolhe uma chave de API armazenada. Modelos de assinatura usam a mesma lista pesquisável que os provedores de API; selecionar um modelo o aplica imediatamente. Aplicar um modelo o vincula a essa conta usando uma rota opaca; ele não alterna silenciosamente para outra conta. Perfis específicos de conta exigem que o chamador tenha essa conta conectada. O seletor restaura a conta e o modelo ao ser reaberto, e mantém o roteamento de conta fora dos nomes de exibição.

**Configurações → Assinaturas** lista cada conta conectada separadamente, com janelas de cota, porcentagens restantes, barras de progresso e horários de redefinição. A aba **Conta** do seletor de modelo usa a mesma visão para cada conta do provedor selecionado.

Claude, Codex, Antigravity e ambas as regiões do Kimi Code leem metadados de cota sem fazer uma requisição de inferência. O Claude inclui janelas de cinco horas, semanais e de família de modelos. O Antigravity preserva grupos de modelos separados; o Kimi preserva janelas semanais e móveis. O Devin mostra snapshots diários e semanais relatados. Leituras de cota do Grok e da Meta não estão disponíveis por meio desta conexão de gateway.

O uso é atualizado a cada minuto enquanto visível, ou a cada cinco minutos para o Claude, e pode ser atualizado manualmente. Observações mais antigas são marcadas como desatualizadas. Leituras que falham permanecem explícitas; dados de cota faltantes nunca se tornam uma cota cheia. Kimi Code (kimi.com) e Kimi Code (kimi.ai) são logins regionais separados; nenhuma entrada representa um plano de chat de consumidor.

Todos os grupos de conexão ficam visíveis imediatamente. Assinaturas conectadas mostram um selo de status e a identidade da conta; adicionar outra conta é uma ação secundária. Reabrir o seletor restaura a fonte de assinatura e o modelo a partir do perfil de assinatura salvo.

Modelos de assinatura usam as instruções e ferramentas do AgenticOS no ambiente de execução do Pydantic AI. Eles não lançam o Claude Code nem outro harness de codificação. Em Capacidades, **Delegar a agentes** agrupa subagentes, **Claude Code & Codex** e **Outros agentes instalados**. O Agente de Codificação permanece habilitado no modelo padrão do AgenticOS. Os grupos seguem trabalho cotidiano, conhecimento, pesquisa, saídas, delegação, automação e canais, com ajuste avançado recolhido por último. Capacidades habilitadas aparecem primeiro dentro de cada grupo, seguidas pelas recomendadas.

As pessoas entram nas suas próprias assinaturas a partir do console, e os modelos no
provedor **Contas de assinatura** são executados nelas. Em **Configurações → Assinaturas**, cada pessoa conecta contas Claude (Pro, Max), ChatGPT (Codex),
Google Antigravity, Grok, Kimi, Devin ou Meta AI. Um login mostra um código
para inserir na página do provedor, ou pede o endereço no qual o navegador terminou
depois de aprovar.

Um perfil neste provedor recebe apenas um id de modelo, sem chave e sem endpoint.
**Adicionar modelo** lista os modelos que as suas próprias contas servem. Quando uma pessoa conversa com
um agente em tal perfil, a execução usa as contas dessa pessoa e de mais
ninguém. Uma execução iniciada por uma chave de API, um visitante de um agente publicado ou trabalho em segundo plano
não tem pessoa por trás, de modo que é recusada. Pela mesma razão, a plataforma
nunca escolhe esse modelo para um novo agente.

O serviço `subscription-gateway` vem com a pilha e executa o
[CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI) (MIT) uma vez por pessoa
por organização. Ele inicia o processo de uma pessoa no primeiro uso e o para depois de
dez minutos ocioso. Cada processo escuta em loopback com as suas próprias chaves e
diretório de login, e a API deriva a qual deles uma requisição tem acesso a partir da
organização e da pessoa; um navegador nunca o referencia. Quando um membro sai, uma
tarefa em segundo plano exclui os seus logins; excluir uma organização exclui os de cada
membro. Entrar na mesma conta em duas organizações significa entrar
duas vezes.

Os escopos também incluem o ID do vínculo: entrar novamente cria um novo escopo, de modo que
uma tarefa de limpeza antiga não pode excluir contas recém-conectadas. A exclusão de credenciais é
enfileirada mesmo enquanto o gateway está desabilitado; um gateway desabilitado ou falhando deixa uma
tarefa visível que falhou, em vez de confirmar a exclusão. Tente essa tarefa novamente depois de restaurar
o gateway. Uma leitura de status de login que falha mostra um erro e um controle Tentar novamente.

Os fornecedores podem limitar como uma assinatura é usada fora dos seus próprios aplicativos e podem
suspender uma conta por isso. O console declara esse risco, e o proprietário da conta
o aceita. Cursor e Qwen Code não têm login que o gateway suporte, de modo que
não são oferecidos. Os orçamentos do AgenticOS registram essas execuções sem preço, porque a
cota restante de uma assinatura não é medida por token. Veja
[configuração](configuration.md#subscription-accounts) para executar o gateway.

### Auto-hospedado { #self-hosted }

| Provedor | id | Credencial | URL personalizada |
|---|---|---|---|
| System One API | `system-one` | Chave de API, ou nenhuma | ✓ |
| Ollama | `ollama` | nenhuma | obrigatória |
| Proxy LiteLLM | `litellm` | nenhuma | obrigatória (`api_base`) |

Esses dois são a razão pela qual "nenhuma credencial" é um **tipo** armazenado, e não uma string vazia.
Um servidor de modelos na sua própria rede geralmente não tem nada contra o que se autenticar, e
o cofre recusa um segredo vazio — de modo que o resolvedor alterna em um conjunto total, em vez
de tratar um valor faltante como um caso especial.

**Um perfil sem chave precisa do seu endpoint, e isso é a única coisa de que ele precisa.** O
campo de chave se torna opcional assim que um é preenchido. Sem um endpoint, o
perfil é recusado: não há API pública à qual recorrer e nada com que
se autenticar. O formulário de adicionar modelo, portanto, pede ao Ollama e a um proxy LiteLLM
o endpoint, com um exemplo local. Ele não pede chave alguma ao Ollama; a um proxy LiteLLM
que verifica uma chave mestra pode ser dada uma, como opção.

!!! note "O endpoint é o que marca um perfil como auto-hospedado, não `keyless`"

    `keyless` também é verdadeiro para `openai`. Servidores compatíveis com OpenAI (vLLM, LM
    Studio, um proxy LiteLLM) falam a sua API Chat Completions, e é por isso que um
    perfil `openai` com um endpoint tem essa como padrão — veja
    [Responses ou Chat Completions](#responses-or-chat-completions).

    Então "nenhuma chave" sozinho não distingue um modelo local deliberado de um perfil
    cuja chave foi excluída — e a chave estrangeira do segredo é `ON DELETE SET NULL`,
    o que torna o segundo caso comum. Uma execução só resolve um perfil sem chave
    quando ele carrega um endpoint; caso contrário, ele é recusado com a mesma mensagem "no key
    configured" que sempre teve.

### Seu próprio endpoint { #your-own-endpoint }

| Provedor | id | Credencial | URL personalizada |
|---|---|---|---|
| Personalizado (compatível com OpenAI) | `openai_compatible` | Chave de API | ✓ |
| Personalizado (compatível com Anthropic) | `anthropic_compatible` | Chave de API | ✓ |

Esses dois são uma *forma* de API, e não um fornecedor. Você digita o endereço de um
servidor que executa ou de um gateway em que confia, e a chave que o autentica. Escolha
aquele que corresponde ao que o seu endpoint responde:

| Seu endpoint responde | Escolha | O endereço a inserir |
|---|---|---|
| `POST /chat/completions` — vLLM, LM Studio, um proxy LiteLLM, a maioria dos gateways | `openai_compatible` | a raiz `/v1`, como `https://llm.example/v1` |
| `POST /v1/messages` — a própria forma de API da Anthropic | `anthropic_compatible` | a raiz da API, como `https://llm.example` |

Ambos precisam de um endpoint e de uma chave. Não há API pública à qual recorrer, de modo que um
perfil sem um é recusado, em vez de enviado para outro lugar.

A chave é armazenada no cofre sob o próprio nome do provedor, o que diz lá
que ela autentica *aquele* endpoint, e não a API pública de um fornecedor. É por isso que
eles são entradas próprias, e não um perfil `openai` ou `anthropic`
com um endpoint: uma chave arquivada sob um fornecedor referencia esse fornecedor.

!!! info "O endereço Anthropic não carrega `/v1`"

    O SDK da Anthropic faz POST para `<endpoint>/v1/messages`, de modo que o endpoint é a
    raiz da API. Um endereço que já termina em `/v1` é cortado para você, de modo que
    qualquer grafia funciona — mas a raiz é o que a plataforma pede.

**Carregar modelos** lê a lista do mesmo endpoint, com a mesma chave, de modo que
o menu suspenso oferece o que o seu servidor realmente serve. O id do modelo continua texto livre:
um servidor que não publica lista ainda pode ser usado digitando o id.

**Ids de chamada de ferramenta são mantidos por resposta.** Alguns servidores numeram as chamadas de ferramenta em
cada resposta a partir de `call_0`, de modo que duas chamadas diferentes carregam o mesmo id. Um
perfil `openai_compatible` armazena cada id com um sufixo curto da resposta
em que veio, como `call_0_k3ZcR9aQ`, e envia ao seu servidor o id que ele escreveu.
Aprovações, desenhos e a transcrição usam o id armazenado. Outros provedores mantêm
a própria proteção da plataforma: um id reutilizado é renomeado `call_0_r2`, e esse nome é
o que é enviado de volta ao provedor.

**Anthropic e Bedrock recebem ids que aceitam.** As suas APIs recusam um id de chamada de ferramenta
com qualquer caractere além de letras, dígitos, `_` e `-`, e o Bedrock um com mais
de 64 caracteres. Um histórico que chega a eles a partir de outro provedor, por meio de uma
alternativa de contingência ou de uma execução em espera retomada em outro perfil, pode conter tal id, como
`functions.lookup:0` ou o `call_0~2` que renomeações antigas produziram. Cada requisição a
eles carrega uma cópia com esses ids substituídos por um prefixo legível e um resumo
curto, o mesmo para uma chamada e os seus resultados. O histórico armazenado mantém o
id original, e um histórico cujos ids já cabem é enviado inalterado.

**Embeddings pelo mesmo gateway.** Um gateway acessado por um perfil de chat `openai_compatible` também pode
gerar embeddings: registre-o em Conhecimento → Integrações como uma **conexão de serviço** com estilo de API
*Compatível com OpenAI* e escolha a mesma chave do cofre (a sua finalidade é `openai_compatible`). A coleção
então usa o provedor de embedding **Personalizado (compatível com OpenAI)** com um modelo que você digita, depois de um Teste
contra os seus trechos armazenados. Veja [Processamento de arquivos](file-processing.md#a-custom-openai-compatible-endpoint-and-the-test).

### Quando a credencial não é uma chave de API { #when-the-credential-is-not-an-api-key }

| Provedor | id | Credencial |
|---|---|---|
| Azure OpenAI | `azure` | chave **+** endpoint **+** versão de API fixada |
| AWS Bedrock | `bedrock` | id da chave de acesso, chave secreta, região, token de sessão opcional |
| Google Vertex AI | `google_cloud` | JSON de conta de serviço |
| ChatGPT (assinatura Codex) | `openai_codex` | um login do ChatGPT, armazenado ao entrar, e não digitado |
| ChatGPT (uso oficial do plano) | `openai_chatgpt` | uma concessão de aplicação com consentimento de plano separado, criada ao entrar |
| Contas de assinatura | `subscription_accounts` | os próprios logins de assinatura de cada pessoa, por meio do gateway incluído; nenhuma chave |

Os três primeiros são a razão pela qual um segredo tem um *tipo*. Um formulário que coletasse um
token opaco para o Azure coletaria algo preenchível corretamente que ainda
falha na primeira execução. Veja [tipos de segredo](secrets.md#kinds).

!!! note "Dois ids são reescritos a caminho do SDK"

    Um perfil `openai` é construído como `openai-chat` ou `openai-responses`, e um
    `azure` como `azure` ou `azure-responses`, pela API que ele armazena, em vez de
    receber a API Responses que o `openai` puro infere. Veja
    [Responses ou Chat Completions](#responses-or-chat-completions).

    `google_cloud` é construído como `google-cloud`. Nenhum dos dois muda o que você armazena.

### Executando em uma assinatura ChatGPT { #running-on-a-chatgpt-subscription }

`openai_codex` executa modelos OpenAI no backend Codex por meio de uma assinatura
ChatGPT, em vez de por meio de uma chave de API medida. Ele é destinado ao **uso pessoal**:
o login é a assinatura de uma pessoa, e cada execução em um perfil que
o usa conta contra os limites do ChatGPT dessa pessoa.

Ninguém pode digitar a credencial. Você entra com o ChatGPT em vez disso, por padrão
com um código curto:

1. Em **Cofre → adicionar um segredo** (ou **Agentes → adicionar um modelo**, com **ChatGPT
   (assinatura Codex)** selecionado, ou **Configurações → Contas de codificação**), escolha
   **Entrar com um código**. A página de dispositivo do ChatGPT abre em uma nova aba e o formulário
   mostra um código.
2. Insira o código nessa página e aprove o login. O formulário percebe a
   aprovação por si só e termina; nada é colado de volta.

O código funciona por 15 minutos, apenas para a pessoa que iniciou o login.
Se a sua conta não puder usar códigos de dispositivo, abra **Colar um endereço em vez disso**:
escolha **Entrar com o ChatGPT**, aprove-o e copie o endereço para o qual o ChatGPT envia
o navegador (`http://localhost:1455/...`, que não carrega) de volta ao
formulário. Esse endereço também funciona uma vez, apenas para a pessoa que iniciou o
login, e apenas dentro de 15 minutos.

O token de acesso expira e é atualizado enquanto os modelos são executados. Cada atualização gasta
o token de atualização, de modo que o novo par é selado de volta no mesmo segredo do cofre
imediatamente. Duas execuções atualizando no mesmo momento ainda podem competir. A que
perde é recusada, e a correção é **Reconectar** no segredo, que entra
novamente sem mudar o seu id.

!!! warning "O que um login do ChatGPT não é"

    - **Não é o `auth.json` da CLI Codex.** Esse arquivo detém a própria concessão da CLI.
      Tokens de atualização são de uso único, de modo que qualquer um dos dois que atualizasse
      primeiro desconectaria o outro.
    - **Verifique o público do Cofre antes de compartilhar.** Apenas um segredo `openai_codex`
      com visibilidade de organização e nenhum proprietário individual permite que um
      modelo da organização gaste a assinatura em canais abertos, execuções de API e
      MCP, execuções públicas e tarefas em segundo plano. Isso também se aplica a alternativas de contingência.
      Revise segredos compartilhados existentes antes de atualizar. Mantenha logins pessoais privados.
    - **A publicação verifica cada modelo.** Logins privados e de equipe exigem uma
      pessoa conectada que possa ver o segredo. Uma chave de API não pode tomar emprestada a concessão do seu
      emissor. A mesma verificação se aplica a rollbacks, promoção, revisores,
      especialistas, capacidades, delegados fixados e às três primeiras alternativas de contingência.
      Agentes de codificação ainda verificam o acesso pessoal antes de passar credenciais ao Codex.
    - **Ele não é oferecido a um especialista que o modelo inventa.** Sob
      [`allow_dynamic`](reference/capabilities.md#delegation), o modelo de uma execução pode
      escolher o modelo de um especialista a partir dos perfis da organização. Um perfil em um
      login, ou um cujas três primeiras alternativas de contingência têm acesso a um, só está nessa lista
      quando a especificação do agente referencia exatamente esse perfil como um dos modelos acima.
    - **O gasto mostrado não é a sua fatura.** Uma execução é precificada às taxas da API OpenAI
      para o mesmo modelo, que é sobre o que um [orçamento](governance.md#budgets)
      pode raciocinar. A assinatura em si é cobrada pela OpenAI a uma taxa fixa.
    - **Algumas configurações são ignoradas.** O backend Codex descarta `max_tokens`,
      `temperature` e `top_p`.

### Deliberadamente ausente { #deliberately-absent }

Quatro nomes que o Pydantic AI conhece não estão aqui. `sentence-transformers` e `voyageai`
são modelos de embedding, `bedrock-mantle` não é um provedor de chat para o qual um perfil possa apontar,
e `gateway` não se resolve para uma classe de provedor — é um prefixo de roteamento
sobre os outros.

`tests/test_model_profiles.py` constrói cada entrada no catálogo, de modo que um provedor
não pode ser selecionável no Builder sem ser construível no momento da execução.

## Qual lista responde a qual pergunta { #which-list-answers-which-question }

Seis coisas neste repositório sabem algo sobre modelos e provedores, e elas
**não** são seis cópias de uma lista. Cada uma responde a uma pergunta diferente, e aquela da qual
todas são derivadas é a primeira:

| Pergunte | Respondido por |
|---|---|
| Para quais provedores um perfil pode apontar, e que credencial cada um quer? | `PROVIDERS` em `backend/app/agents/model_resolver.py` — **a fonte da verdade**, e apenas para a parte que a inferência de modelo não pode saber |
| Como construo o cliente? | O próprio `infer_provider_class` / `infer_model` do `pydantic_ai`. Não é assunto desta plataforma, e deliberadamente não é reafirmado aqui |
| Como leio a lista de modelos ao vivo deste provedor? | `backend/app/core/catalog/model_listings.json` |
| O que sugiro quando o provedor não pode ser perguntado? | `backend/app/core/catalog/curated_models.json` |
| Quanto custa este modelo, e quanto contexto ele aceita? | o snapshot `genai-prices`, por meio de `model_catalog.priced_model` |
| Quais modelos desenham imagens? | `backend/app/core/catalog/image_models.json`, mais a própria resposta do SDK sobre quais provedores podem desenhar |

!!! info "Tudo abaixo da primeira linha é derivado dela"

    Uma cópia derivada que se desvia não falha nada no momento da execução. Ela mostra um seletor para um
    provedor que não existe, ou deixa de fora um que existe.

    `tests/test_model_catalog.py::TestOneAnswerPerQuestion` é o que torna isso uma
    build que falha em vez disso — e ele exige que cada provedor apareça **nesta
    página**.

Cada chave em qualquer arquivo de catálogo tem de indicar um provedor que `PROVIDERS` tem. O mesmo vale para
cada entrada no catálogo de imagens. E cada provedor tem de aparecer nesta página.
Adicionar o vigésimo nono é uma edição mais o que esse teste então pedir.

Dois cruzamentos valem a pena conhecer, porque são consultas que podem não responder
nada:

- O snapshot de preços escreve quatro provedores de forma diferente — `xai` é `x-ai`,
  `bedrock` é `aws`, `google_cloud` é `google`, e `openai_codex` é precificado como
  `openai` — e `_PRICE_PROVIDER_ALIASES` os conecta.
- O catálogo de imagens carrega o seu próprio par `provider` e `prefix`, que é um terceiro
  vocabulário novamente.

## Quais modelos um provedor oferece { #which-models-a-provider-offers }

O campo de id de modelo é populado a partir de duas fontes, nesta ordem — e de nenhuma,
para sete provedores, o que a resposta diz em voz alta.

### Ao vivo { #live }

Endpoints de catálogo ao vivo fornecem as listas atuais de modelos para estes provedores:

`anthropic`, `openai`, `google`, `openrouter`, `groq`, `mistral`, `together`,
`cohere`, `deepseek`, `xai`, `sambanova`, `vercel`, `ovhcloud`, `huggingface`,
`cerebras`, `fireworks`, `nebius`, `moonshotai`, `zai`, `alibaba`,
`kimi_code`, `alibaba_coding_plan`, `opencode_go`, `ollama_cloud`, `cliproxyapi`, `nous_portal`,
`inception`, `cline`, `martllm`, `requesty`, `atlara`, `straitly`, `bf16`, `cheaper_inference`, `hopscotch`, `voight`, `trustedrouter`, `xindu`, `chutes`, `synthetic`, `llmtr`, `otari`, `stav`.

As formas de resposta discordam — o array fica em `data`, em `models` ou na
raiz do documento; o id é `id`, `name` ou `model`; o Gemini o prefixa com
`models/` — de modo que cada uma é descrita por dados, e não por uma ramificação. Em cache no processo
por uma hora; essas listas mudam em escala de semanas.

**Seis deles não precisam de credencial alguma** — `openrouter`, `trustedrouter`, `sambanova`,
`vercel`, `ovhcloud` e `huggingface` — e é isso que faz valer a pena tê-los: o seletor
se preenche antes de alguém ter armazenado uma chave para aquele provedor. Os provedores restantes são
perguntados com a própria chave da organização quando há uma.

Cinco provedores ainda não publicam nada que isto possa ler: `github` (o seu caminho de catálogo
sumiu), `heroku`, `azure`, `google_cloud`, e um proxy `litellm` cuja lista é
o que quer que a implantação tenha colocado atrás dele. `ollama` responde na própria rede da implantação,
e não em um host fixo, de modo que também não é listado.

**O Bedrock lê metadados de disponibilidade com o par de chaves selecionado.** Um par de chaves AWS não é um token bearer. O seletor chama `ListInferenceProfiles`, `ListFoundationModels` e `GetFoundationModelAvailability` na Região da chave selecionada. Ele mantém perfis de sistema ativos retornados para essa Região de origem, incluindo perfis `au.` de Sydney, sem inferir disponibilidade a partir de um prefixo de ID. Veja [perfis de região de origem da AWS](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html).

ARNs de modelo fundamental de destino identificam o modelo de cada perfil. Identidades de perfil faltantes ou inconsistentes produzem um erro de metadados. Modelos diretos só são oferecidos quando os metadados declaram `ON_DEMAND`, nenhum perfil retido os cobre e a disponibilidade na Região local é confirmada. Uma conta não autorizada, um direito indisponível ou um acordo falhado (`ERROR`) exclui qualquer um dos tipos. Um modelo de terceiros que a conta nunca executou lê `NOT_AVAILABLE` até a sua primeira invocação criar o acordo do Marketplace, de modo que esse status, e `PENDING`, não o excluem; um perfil de sistema pode rotear para outras Regiões quando a inferência direta está indisponível localmente.

O catálogo fundamental é lido sem um filtro `TEXT`. Perfis herdam modalidades de saída apenas de metadados de modelo correspondentes. Escolhas declaradas apenas `EMBEDDING` ou apenas `IMAGE` são marcadas como não capazes de chat. Modalidades faltantes permanecem desconhecidas e não estabelecem suporte a `Converse`. Listar nunca chama `Converse` ou `InvokeModel`, envia um prompt ou cria um acordo do Marketplace.

Metadados de disponibilidade **não** provam permissões efetivas de invocação IAM/SCP,
roteamento entre Regiões, cotas ou o formulário First Time Use da Anthropic, de que modelos Claude mais antigos
ainda precisam uma vez por conta. Verifique o perfil escolhido por meio de um teste ou execução explícita de
agente antes de confiar nele. Os resultados ficam em cache por uma hora por
organização e versão completa da credencial; atualizar relê os metadados. Sem um
par de chaves selecionado, o Bedrock fica `unlisted`.

!!! warning "Uma lista de modalidades vazia significa *não declarado*, nunca 'apenas texto'"

    `openrouter` e o roteador da Hugging Face carregam
    `architecture.output_modalities`, e uma entrada de listagem pode indicar esse caminho.
    O Bedrock também lê `outputModalities` dos metadados do modelo fundamental.
    Perfis de inferência os herdam apenas quando metadados correspondentes os declaram.

    Um cliente que filtra nisso deve tratar a ausência como desconhecida, ou ele oculta modelos que
    funcionam. São metadados nos quais um cliente pode estreitar; *não* é como a capacidade de imagem
    escolhe os seus modelos, que é um arquivo de catálogo mais a própria resposta do SDK
    sobre quais provedores podem desenhar — veja
    [Geração de imagem](reference/capabilities.md#image-generation).

### Curado { #curated }

Uma lista curta por provedor, usada quando o provedor não publica nada, quando a chamada
falha ou quando não há chave para fazê-la.

Ela fica em `backend/app/core/catalog/curated_models.json`, ao lado dos outros
catálogos da implantação, de modo que adicionar um modelo é uma entrada, e não uma edição em Python — e
as próprias listagens são `model_listings.json` no mesmo diretório, que é
o que torna o endpoint de um novo provedor dados também.

Ela é deliberadamente curta, e deliberadamente **não** tirada de `genai-prices`, que
já é uma dependência e lista modelos.

Esse é um conjunto de dados de *preços*. Ele carrega `ada` e `babbage` sob OpenAI, `claude-2`
sob Anthropic, 690 linhas sob OpenRouter, e quase nada marca como obsoleto
— ordenado alfabeticamente, a primeira coisa que um seletor ofereceria para a OpenAI é `ada`.
Uma lista atual curta vence uma longa e enganosa.

O uso que se faz da biblioteca é a metade que apodrece. **Cada comprimento de contexto vem
do snapshot no momento da leitura**, de modo que nenhuma janela é escrita aqui; duas que foram
já tinham ficado desatualizadas, uma delas registrada duas vezes com dois números diferentes.

E um id curado de que o snapshot nunca ouviu falar falha no conjunto de testes, que é como
um erro de digitação ou um modelo aposentado é capturado, em vez de enviado como um menu suspenso ao qual o provedor
responde 404. Um modelo que o snapshot conhece, mas não precifica, simplesmente não tem janela,
que é o null descrito abaixo.

O seletor de assinatura lê a lista curada da implantação ao ser aberto. Ele não tem catálogo ao vivo específico de conta. Entradas GPT-6.2 foram verificadas contra o servidor do aplicativo Codex e deixam o contexto em branco até o snapshot de preços registrá-lo.

| Provedor | Ids curados |
|---|---|
| `anthropic` | `claude-opus-5`, `claude-sonnet-5`, `claude-fable-5`, `claude-haiku-4-5` |
| `openai` | `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`, `gpt-5.3-codex` |
| `openai_codex` | GPT-6.2 Sol e Astra, GPT-6.1 Sol e Terra, GPT-6 Sol, Astra e Luna, e os IDs Codex anteriores |
| `google` | `gemini-3.6-flash`, `gemini-3.5-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-pro-preview` |
| `deepseek` | `deepseek-v4-pro`, `deepseek-v4-flash` |
| `xai` | `grok-4.5`, `grok-4.3` |
| `groq` | `openai/gpt-oss-120b`, `llama-3.3-70b-versatile` |
| `openrouter` | cinco ids comuns entre provedores |

### Nenhuma das duas, e ela diz isso { #neither-and-it-says-so }

Seis provedores não publicam listagem que esta plataforma possa ler e não têm entrada curada
— `github`, `heroku`, `ollama`, `litellm`, `azure` e `google_cloud` — e o mesmo vale para
`bedrock` até um par de chaves ser selecionado.

O `source` da resposta é `unlisted` para esses, **não** `curated`. Uma lista curta vazia
não é uma lista curta, e afirmar uma é o que transforma "esta plataforma não pode
enumerar este provedor" em "este provedor não tem modelos" (#923). O seletor pede
o id em vez disso.

`ollama` e `litellm` são os que valem a pena conectar — ambos publicam um `/v1/models` em forma OpenAI
no endpoint que o perfil já armazena — e isso precisa que a
listagem receba uma URL base, o que um `ListingSpec.url` fixo não pode ser.

Nenhuma fonte é autoritativa, e é por isso que o campo continua texto livre.

## A janela que um modelo aceita é lida uma vez e mantida { #the-window-a-model-accepts-is-read-once-and-kept }

Uma listagem geralmente carrega quantos tokens o modelo aceita, e o perfil
registra isso como `context_length` quando é criado.

Esse número é aquilo em que o [gerenciamento de contexto](reference/capabilities.md#context-management)
dispara: compactar em uma fração da janela é a única configuração que continua
certa quando um agente passa a usar outro modelo.

!!! danger "Por que ele é armazenado, e não resolvido por execução"

    O caminho da requisição não deve chamar um provedor, e a única coisa que ele poderia
    consultar em vez disso é o snapshot de preços incluído — que está errado aqui na
    direção que quebra uma execução.

    Esse snapshot registra 1.000.000 para `anthropic:claude-sonnet-4-5` contra um
    real 200.000, de modo que um gatilho a 90% cai acima do teto real e a compactação
    nunca dispara antes de o provedor recusar a requisição.

Null significa **não registrado**, não zero: um perfil mais antigo que a coluna, um provedor
que não publica comprimento, uma lista curada ou uma listagem que não pôde ser acessada.
A capacidade então resolve a janela por si só, exatamente como fazia antes.

Se você souber mais do que ambos, defina `context_window` no vínculo. Um provedor
publica o máximo que um modelo *pode* ser feito para aceitar, e uma implantação com beta ou nível
restrito recebe menos.

Uma cadeia de alternativas de contingência carrega o número do **primário**. A compactação é dimensionada para
o modelo no qual uma execução começa, porque a qual modelo uma requisição tem acesso não é conhecido até
um ter recusado.

## Quanto custa uma execução { #what-a-run-costs }

Os preços vêm de um snapshot embutido
[`genai-prices`](https://github.com/pydantic/genai-prices). Nada telefona para
casa por eles, o que significa duas coisas que vale a pena saber:

- Um modelo novo demais para o snapshot fica **sem preço**, e uma execução que contém um é
  registrada como *parcialmente precificada*, e não como custando nada. Um orçamento que
  silenciosamente tratasse um modelo desconhecido como gratuito seria um orçamento com um buraco.
- Um `vendor/model` de um agregador que o snapshot não lista é precificado como o
  próprio modelo do fornecedor, com uma versão com pontos também tentada com traços:
  o `anthropic/claude-sonnet-5.5` do OpenRouter custa o que o
  `claude-sonnet-5-5` da Anthropic custa.
- Atualizar preços é um aumento de dependência.

O OpenRouter é a exceção: uma execução é cobrada pelo custo que o OpenRouter relata para cada
requisição, o que também precifica um modelo que o snapshot não lista. Veja
[Um custo que não pôde ser medido diz isso](governance.md#a-cost-that-could-not-be-measured-says-so).

Você pode substituir preços automáticos de token na seção **Preços** de um perfil de modelo.
Defina taxas de entrada e saída por milhão de tokens na moeda selecionada (USD por padrão); taxas de leitura e escrita de cache
são opcionais e herdam a taxa de entrada quando vazias. Um zero explícito é um preço.
A API expõe o mesmo documento como `custom_pricing`; omita-o para manter a configuração salva
na atualização, ou envie `null` para restaurar os preços automáticos.

Mudar ou restaurar preços exige `budgets:manage`, além do gerenciamento de conexão de modelo. Essa permissão também se aplica ao mudar a chave, o endpoint, `extra_body` ou `extra_headers` de um perfil com preços personalizados: configurações brutas de requisição podem mudar qual modelo é executado ou qual conta paga. Outras configurações de geração, como temperatura, mantêm as suas permissões existentes.

Perfis de assinatura suportam os mesmos preços de token opcionais; estes medem o uso de orçamento, não a cota de assinatura. Faturas originais do provedor permanecem disponíveis nos metadados de uso quando taxas personalizadas substituem a contabilidade.

Taxas personalizadas têm precedência sobre preços de catálogo e faturas relatadas pelo provedor.
Elas seguem o perfil que realmente responde, incluindo alternativas de contingência, delegados
e modelos sem chave. Tokens de cache são cobrados uma vez, usando uso normalizado.
Estimativas usam as taxas do perfil quando, de outra forma, usariam preços de catálogo;
estimativas baseadas em execuções históricas permanecem baseadas nesses custos registrados.

Mudar um preço afeta o uso recém-resolvido sem reescrever custos históricos de execução
ou de mensagem. Contagens de token inválidas ou uso omitido permanecem parcialmente precificados;
subtotais conhecidos são mantidos, e um orçamento ativo em dólares recusa novas requisições
depois de uso incompleto com preço personalizado. O modo automático
preserva a resolução existente de catálogo e fatura do provedor. O formulário mostra
taxas indicativas de catálogo de nível base onde disponíveis; a fatura real de um provedor só é
conhecida depois da requisição. Preços personalizados não configuram voz em tempo real nem
geração de imagem, áudio e vídeo precificada por unidade.

As requisições precificadas de um modelo sem chave contam para o gasto e os orçamentos da organização.
Elas não têm [segredo do cofre](secrets.md) ao qual atribuir um relatório em nível de chave.

O custo é verificado *antes* de cada requisição ao modelo e registrado mesmo quando a execução falha.
Veja [Orçamentos](governance.md#budgets).

Os preços personalizados carregam um código de `currency`, independentemente da organização e do
idioma da interface. Administradores da implantação configuram taxas manuais em **Moedas e
taxas de câmbio** nas configurações de administração. As taxas são unidades de moeda por USD:
com EUR a `0.9`, um custo de `9 EUR` registra `10 USD`. O uso mantém o valor original,
a moeda e a taxa aplicada; mudanças posteriores não reescrevem esse custo em USD.
Custos zero registram como `0 USD` mesmo se a taxa da moeda estiver indisponível. Um
teto de gasto exige uma taxa de câmbio configurada antes da inferência se qualquer um dos
preços de token do perfil puder incorrer em cobrança, incluindo leituras e escritas de cache.

Salvar preços personalizados em uma moeda diferente de USD exige uma taxa de câmbio configurada.
Administradores não podem remover uma taxa ainda usada por qualquer perfil de modelo, incluindo
ao redefinir as configurações da implantação para os padrões de ambiente. Mude a moeda de preços desses perfis
ou restaure os preços automáticos primeiro. Mudanças de taxa afetam custos futuros de
modelo; custos mantidos e cotações de relatório da organização ficam inalterados.

Estatísticas de fluxo de trabalho, gasto do dashboard, histórico de execuções, custos de conversa e margem de orçamento usam a cotação de relatório persistida da organização. Ela é capturada na criação da organização, em uma mudança explícita de preferência/padrão de moeda, ou na reconciliação de migração/inicialização. Edições de taxa de preços não a atualizam. Uma mudança explícita de preferência de moeda muda equivalentes exibidos, nunca recibos ou limites armazenados em USD. Cotações de relatório faltantes ficam visivelmente desconhecidas.

Formulários de limite usam a mesma cotação. Valor, moeda e cotação originais configurados são mantidos ao lado do limite contábil em USD; edições não relacionadas os preservam. Tetos de fluxo de trabalho, orçamentos do Improve e critérios de verificação de custo mantêm a sua semântica de imposição existente. Especificações legadas de agente ainda carregam um orçamento em USD de valor float e recusam um valor declarado que não pode ser representado exatamente nesse limite. Veja [moeda de limite](governance.md#limit-currency) para o contrato da API.

### Uma delegação resolve o seu próprio perfil { #a-delegation-resolves-its-own-profile }

Uma execução pode envolver vários modelos.

Um [delegado](concepts.md#delegate-vs-inline-specialist) é executado no perfil que a *sua própria*
especificação referencia, resolvido quando o executor percorre a árvore de delegação. Um especialista inline
que não referencia nenhum é executado no perfil do agente que o chamou — tanto
a resposta menos surpreendente quanto a única que funciona quando o do pai é o
único perfil que o autor escolheu.

Essas requisições são medidas contra o único registro da execução pai, mas são
**precificadas por provedor**: a proteção do delegado compartilha o registro, os tetos e as
linhas de base do mês, e recebe o seu próprio provedor.

Compartilhar o do pai por completo precificaria um delegado Anthropic contra o catálogo da OpenAI
— silenciosamente, e geralmente como sem preço, o que subnotifica a execução e sinaliza uma
perfeitamente precificável como um piso (valor mínimo).

A linha de execução filha que uma delegação escreve informa o modelo que lhe respondeu, de modo que o dashboard de custo
agrupa um turno delegado sob o modelo que realmente foi executado, e não
sob o do pai.

## Modelos em tempo real { #realtime-models }

Uma [chamada de voz](voice.md) não usa um perfil de modelo. O seu modelo é uma escolha de
um catálogo que esta implantação inclui, `backend/app/core/catalog/realtime_models.json`,
lido por `backend/app/services/realtime_models.py` e servido ao Builder em
`GET /api/v1/providers/realtime-models`. A chave é nomeada na seção Voz do agente
como um segredo do cofre, não em um perfil. Essa é a mesma forma que fala para
texto usa: uma escolha de catálogo mais uma chave explícita.

Cada entrada referencia um provedor, os seus modelos e, para cada modelo:

| Campo | O que ele decide |
|---|---|
| `transport` | `webrtc` (o navegador fala com o provedor; esta implantação detém um sideband) ou `relay` (o áudio passa pelo socket desta implantação) |
| `input_sample_rate`, `output_sample_rate` | As taxas PCM nas quais o navegador grava e reproduz, pelo relay |
| `voices`, `default_voice` | O que a seção Voz oferece, e o que uma escolha vazia significa |
| `supports_thinking` | Se a capacidade de pensamento do agente se mapeia para a própria configuração de raciocínio do modelo |
| `context_window` | Onde uma reconexão alterna de repetir os turnos para um resumo dos mais antigos |
| `pricing` | `kind` (`tokens` ou `per_minute`), `worst_case_usd_per_minute` para a verificação antes de uma chamada, e `usd_per_minute` para um modelo por minuto |

A família `gpt-realtime` da OpenAI é executada por WebRTC e é o único provedor testado
ao vivo. Azure OpenAI, Gemini Live e xAI são executados pelo relay e **não são
verificados ao vivo**. GPT-Live não está no catálogo: ele não pode receber histórico depois que uma
sessão começa, de modo que uma reconexão não poderia continuar uma chamada.

**Azure é uma implantação mais um modelo base.** O nome de uma implantação é escolhido pelo
seu proprietário e não diz nada sobre o que ela executa, de modo que a seção Voz recebe o
nome da implantação como texto livre e o modelo de catálogo que ela executa como `base_model`. O
modelo base decide as vozes e o preço: os tokens de uma chamada Azure são precificados
como esse modelo na OpenAI. O endpoint e a versão da API vêm do
segredo `azure_openai`.

**Preços.** Modelos precificados por token são precificados por resposta a partir do mesmo snapshot embutido
que as execuções de texto. Um modelo por minuto (xAI) é cobrado pelo tempo conectado à
taxa `usd_per_minute` do catálogo. Um modelo precificado por token que o snapshot não pode precificar
é recusado quando uma chamada começa, em vez de ser executado com um orçamento que não pode impor.

## Recapitulação { #recap }

- Um **perfil** é um modelo nomeado mais uma chave nomeada, e os agentes apontam para perfis para
  que rotacionar qualquer um toque uma linha.
- **28 provedores**, e a única coisa que esta plataforma sabe sobre cada um é a
  forma da credencial — a construção é trabalho do Pydantic AI.
- O id do modelo é **texto livre**, porque nenhuma lista é autoritativa.
- O **comprimento de contexto** é lido uma vez e armazenado, porque o snapshot de preços está errado
  sobre ele na direção que quebra uma execução.
- O **custo** vem de um snapshot embutido, um modelo desconhecido é registrado como sem preço,
  e não gratuito, e um provedor sem chave não registra gasto algum.
- **Modelos em tempo real** para chamadas de voz são uma escolha de catálogo mais uma chave nomeada, sem
  perfil; apenas os da OpenAI são verificados ao vivo.

## Configurando um { #setting-one-up }

O [tutorial do primeiro agente](first-agent.md) faz isso de ponta a ponta. Em resumo: armazene
uma chave de provedor em **Configurações → Segredos**, adicione um perfil de modelo referenciando-a, depois
aponte a especificação de um agente para o perfil.

```bash
make platform-bootstrap BOOTSTRAP_API_KEY=sk-...
```

faz os três para uma nova implantação.

Para uma API regional do OpenRouter, mantenha **OpenRouter** como provedor e defina **Endpoint** como `https://eu.openrouter.ai/api/v1` no formulário do modelo. O perfil mantém a sua chave do cofre OpenRouter, o tratamento nativo de modelos e os controles de cache. As sugestões de modelos vêm desse endpoint e ficam em cache separadamente; uma listagem regional que falha não recorre ao catálogo global. Para bases de conhecimento, defina o **Endpoint** de embedding separadamente ao criar a coleção ou editar o seu provedor de embedding. Configurações existentes mantêm o endpoint global. O roteamento na UE exige um plano OpenRouter Business ou Enterprise elegível; [roteamento regional](https://openrouter.ai/docs/guides/get-started/sovereign-ai) e ZDR são políticas separadas do OpenRouter.

Um endpoint regional serve menos modelos de embedding do que o global: `eu.openrouter.ai` serve `mistralai/mistral-embed-2312`, `mistralai/codestral-embed-2505` e `google/gemini-embedding-2`, e nenhum da OpenAI. O formulário de criação oferece apenas os modelos que o endpoint lista, e uma coleção cujo modelo o endpoint não serve é recusada, tanto quando é criada quanto quando é movida para lá. Os dois modelos Mistral não estão no snapshot de preços incluído, de modo que o seu gasto é registrado como parcialmente precificado.

Atualize cada processo de API e worker antes de configurar endpoints regionais. Builds anteriores ignoram o override de endpoint do OpenRouter.

Para outro endpoint com o mesmo provedor e modelo, escolha **Adicionar modelo separado** no Builder. O seu nome automático inclui o endpoint, e o perfil existente fica inalterado. **Atualizar modelo** edita o perfil compartilhado em vez disso. Downloads de catálogo personalizado são limitados a 2 MiB, 2.048 modelos e comprimentos de campo limitados, com no máximo 16 catálogos em cache por processo. Uma resposta comprimida ou grande demais deixa o ID do modelo editável sem recorrer a uma listagem global.

## Modelos de decisão { #decision-models }

Perfis de decisão usam uma API nativa `decisions` em vez de geração de texto. Selecione o provedor, o modelo e a chave do cofre no construtor de modelos. OpenAI, Google e OpenRouter oferecem APIs de chat e de decisão; TypeSafe e um endpoint System One personalizado servem decisões. Um perfil de decisão não pode ser o modelo conversacional de um agente nem uma alternativa de contingência para um modelo de chat.

Os adaptadores nativos vêm do Pydantic AI. Sugestões atuais incluem OpenAI `gpt-6-luna`, Google `gemini-decision-1` e TypeSafe `jev-1.14.0` / `jev-latest`. O OpenRouter lê o seu catálogo de modelos de decisão separadamente do seu catálogo de modelos de texto. Um endpoint System One personalizado exige a sua própria URL e identificador de modelo. Disponibilidade e acesso à conta dependem do provedor; sugestões não são garantia de acesso.

Etapas de **Modelos de decisão** de fluxo de trabalho selecionam um perfil nativo. Ids existentes `decide.*` e configurações de chave TypeSafe ainda carregam. Respostas abaixo da confiança configurada seguem a porta `unsure`. Credenciais e autorização são verificadas novamente para cada execução, e o gasto do provedor conta para os orçamentos de fluxo de trabalho e da organização.

**Entrar em conversas automaticamente** de canal pode usar um perfil de decisão nativo ou um LLM comum com saída estruturada. Uma decisão nativa sim/não retorna a probabilidade de entrar; uma saída numérica limitada preserva essa probabilidade. Um LLM retorna uma avaliação de utilidade de 0 a 100, não uma probabilidade calibrada. Ambos comparam com **Executar o agente a partir de (%)**, incluindo o próprio limite. O classificador não tem ferramentas. Entrar permanece opt-in e usa os intervalos configurados; o agente principal pode usar contas MCP da organização, nunca as credenciais privadas de um participante.

Referências do provedor: [Pydantic AI](https://pydantic.dev/docs/ai/models/decision/), [OpenAI](https://developers.openai.com/api/docs/guides/decisions), [Google](https://ai.google.dev/gemini-api/docs/decisions-api), [TypeSafe](https://docs.typesafe.ai/models), [OpenRouter](https://github.com/OpenRouterTeam/skills/tree/main/skills/openrouter-decisions).

O ElevenLabs Realtime adiciona `eleven_realtime_v1_mini` e `eleven_realtime_v1_max` pelo relay PCM de 24 kHz, usando a voz padrão `brian` e detecção semântica de turno.

O SDK não relata cobranças de token. Chamadas com um orçamento de gasto configurado são recusadas antes de conectar; chamadas sem um orçamento de gasto mantêm o teto de tempo e registram o áudio conectado como um piso de custo, não uma fatura completa. A taxa de áudio do catálogo é US$ 0,08/minuto (US$ 0,16 em rajada); cobranças de token são adicionais. O valor de contexto 16k é um orçamento conservador da plataforma para semear histórico, não uma janela de contexto publicada pelo fornecedor. A integração é testada offline contra a construção do SDK e transportes controlados, não contas ao vivo. [SDK](https://pydantic.dev/docs/ai/api/realtime/elevenlabs/), [preços da API ElevenLabs](https://elevenlabs.io/pricing/api).

## Contas GitHub Copilot { #github-copilot-accounts }

**GitHub Copilot** (`github_copilot`) usa o dialeto de modelo Copilot do Pydantic AI, distinto do GitHub Models (`github`). Ele envia credenciais explícitas do cofre ao gateway fixo `https://api.githubcopilot.com`, com identidade de integração do AgenticOS e nenhum cabeçalho de editor VS Code. Configurações de requisição não podem substituir a conta ou a identidade de integração. Gateways personalizados e Enterprise não são suportados por esta integração.

Um administrador de modelos pode configurar um perfil aprovado com um token bearer Copilot no cofre. Não use um token geral da API GitHub como evidência de acesso ao Copilot. Selecione credenciais de modelo pessoais em um agente compartilhado para permitir que cada membro conecte a sua própria conta por meio das configurações do chat. Um administrador da implantação deve primeiro definir `GITHUB_COPILOT_OAUTH_CLIENT_ID` como o ID de cliente do aplicativo OAuth GitHub do próprio AgenticOS, com fluxo de dispositivo habilitado. O membro abre a página de autorização do GitHub, aprova o código mostrado no AgenticOS e verifica a autorização. Nenhum código de dispositivo ou token aparece em uma URL. Reconectar repete esse fluxo; desconectar remove o token privado armazenado, enquanto a revogação OAuth é feita separadamente nas configurações do GitHub.

A autorização do GitHub sozinha é insuficiente: antes de salvar o token pessoal, o AgenticOS verifica que esta conta e aplicação anunciam o modelo selecionado em `/chat/completions`. Catálogos são específicos da conta, filtrados por endpoints suportados, e não têm alternativa de contingência global. As interfaces Responses, Messages, embeddings e tempo real do Copilot não são oferecidas. Conexões pessoais mantêm a restrição existente de chat web conectado e não podem recorrer a uma chave da organização ou a outro provedor.

O fluxo de dispositivo aceita concessões de aplicativo OAuth que não expiram. Concessões de aplicativo GitHub expirantes ou atualizáveis são explicitamente recusadas; a sua renovação não é implementada, e tokens de atualização nunca são silenciosamente descartados. Falhas de direito, política, revogação e cota faltantes exigem reconexão ou ação na conta. Nomes de modelos sozinhos não estabelecem uma fatura de assinatura: o uso do plano Copilot fica sem preço até um contrato de cobrança em USD ser verificado; campos de cota não são interpretados como dólares. A aceitação em conta real para a aplicação OAuth e a identidade de integração do próprio AgenticOS permanece pendente. Veja [Copilot do Pydantic AI](https://pydantic.dev/docs/ai/models/github-copilot/) e [configuração OAuth do GitHub](https://docs.github.com/en/copilot/how-tos/copilot-sdk/setup/github-oauth).

## Uso oficial do plano ChatGPT { #official-chatgpt-plan-usage }

**Uso do plano ChatGPT (oficial)** usa uma concessão específica da aplicação e a API Responses pública. **ChatGPT (assinatura Codex)** permanece a integração separada do backend Codex. Os seus logins, tipos de cofre e tokens não são intercambiáveis.

O uso oficial do plano é desabilitado por padrão. Um operador deve verificar a elegibilidade da implantação, definir `OPENAI_CHATGPT_PLAN_USAGE_ENABLED=true` e persistir um UUID em `OPENAI_CHATGPT_HOST_ID` entre reinicializações e réplicas. Aplicações pagas ou hospedadas remotamente exigem aprovação da OpenAI. Essas configurações atestam elegibilidade; elas não obtêm aprovação. Restaure o UUID de host original antes de reconectar uma instalação existente.

Escolha o provedor oficial no Cofre ou no seletor de modelo, entre e cole o endereço final `http://127.0.0.1:1455/auth/callback?...`. A concessão é armazenada privadamente. Apenas o seu proprietário pode gastá-la; perfis compartilhados, chaves de API e trabalho em segundo plano não podem emprestá-la a outra pessoa. Recusar o compartilhamento do plano salva o registro e a concessão, exibe um aviso e não pode habilitar inferência. Reconecte para pedir consentimento novamente. Registros de cliente emitidos sobrevivem a trocas de token que falham; callbacks são de uso único e vinculados ao membro e à organização iniciadores. Outro login substitui callbacks anteriores.

Selecione um modelo a partir do catálogo de conta ao vivo da concessão selecionada. Listagens não são substituídas por um catálogo global de chave de API. Tokens rotativos retornam ao cofre com verificações compare-and-swap, e cada requisição ao modelo verifica a revogação da concessão e o vínculo atual do proprietário. Exclua a concessão do cofre para desconectar localmente; revogue o acesso da aplicação nas configurações do ChatGPT para revogá-la na OpenAI. Metadados de registro permanecem para uma reconexão posterior.

O Pydantic AI impõe transmissão em streaming, `store=false`, repetição local do histórico e o dialeto de prévia suportado. Recuperação de resposta suspensa, API Batch e ferramentas hospedadas não suportadas estão indisponíveis. O uso oficial do plano não pode participar de alternativas de contingência automáticas de modelo. O uso permanece sem preço no AgenticOS; uma estimativa de preço de API não estabeleceria a cobrança do plano. Direito da conta, cota ao vivo e aceitação de cobrança exigem teste com uma conta elegível. Veja [fluxo da OpenAI](https://developers.openai.com/siwc/token-sharing-open-source) e [adaptador do Pydantic AI](https://pydantic.dev/docs/ai/models/openai-chatgpt/).
