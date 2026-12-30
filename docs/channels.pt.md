---
source_sha: "06a177cc88be"
---

# Colocar um agente onde as pessoas já estão { #putting-an-agent-where-people-already-are }

Um agente que só responde dentro deste painel é uma demonstração. O mesmo agente
publicado responde em nove lugares, e cada um deles executa a *mesma versão
congelada* com o mesmo orçamento, a mesma trava de aprovação e as mesmas
verificações de tenant (organização) — a superfície muda, o agente não.

| Onde | Do que precisa | Quem é o visitante |
|---|---|---|
| **Painel** | nada | um membro conectado |
| **Widget de site** | uma tag `<script>` | anônimo, ou um usuário pelo qual seu backend responde |
| **WebSocket bruto** | uma chave de embed | o que sua integração disser |
| **Uma página hospedada** | um link | anônimo, e nada mais |
| **A API** | uma sessão | quem detiver a credencial |
| **Slack** | um token de bot | uma conta Slack, opcionalmente vinculada a um membro |
| **Telegram** | um token de bot | uma conta Telegram, opcionalmente vinculada |
| **Mattermost** | um token de bot e a URL do seu servidor | uma conta Mattermost, opcionalmente vinculada |
| **WhatsApp** | um app Meta, um número comercial e um token de acesso | uma conta WhatsApp, vinculada por um código enviado do chat |
| **Zalo** | um token de bot | uma conta Zalo, opcionalmente vinculada |
| **Feishu / Lark** | um app próprio com WebSocket de saída ou um webhook HTTPS público | uma conta Feishu ou Lark, vinculada por um link enviado do chat |

O painel também abre como um [app de desktop](desktop.md): uma janela ao redor do mesmo
console, carregada do mesmo servidor, sem nada embutido.

!!! abstract "Três regras valem em toda superfície, aplicadas no executor"

    - **Uma execução (run) sempre pertence a exatamente uma organização.**
    - **Um limite de gasto é verificado antes de cada requisição ao modelo, nunca depois.**
    - **Uma execução que falhou continua no histórico com o que gastou** — os tokens
      foram gastos antes de ela quebrar, e um orçamento que ignora isso não é um orçamento.

!!! info "Três desses nove são uma tabela, e suas linhas diferem por um `kind`"

    Um widget, um socket bruto e uma página hospedada são cada um um *embed* — e um kind é
    fixado na criação, porque uma tag já colada, um cliente já escrito e
    um link já enviado referenciam todos a mesma linha.

Uma chave pública, um contador de limite de taxa, um orçamento, um toggle de pausa e um conjunto de
recusas. O que difere é o que há para configurar e o que admite um visitante —
e é por isso que o Builder (construtor) pergunta qual deles você quer antes de perguntar qualquer outra coisa,
e por isso uma página não tem lista de origens permitidas, em vez de ter uma ignorada.

Toda execução registra a superfície que a admitiu — `web`, `embed`, `api`, `slack`,
`telegram` ou `mattermost` — que é o que o gráfico por superfície do painel
agrega. Os três kinds de embed registram `embed`. Duas rugas históricas:
execuções de widget registradas antes de o valor `embed` existir ficam armazenadas como `web`, e
execuções do Mattermost da mesma época como `api`. Nenhuma é preenchida retroativamente — reescrever
a história seria um chute — então gráficos de períodos antigos dobram essas execuções para a
superfície sob a qual foram registradas.

**O que um estranho pode fazer, pode fazer a uma taxa.**

As superfícies acessíveis sem uma sessão carregam um limite contado no Redis da
implantação, de modo que ele vale entre workers:

- a API de execução, **por chamador**;
- o script do widget e sua admissão, **por endereço**, em um contador cada;
- a configuração de uma página hospedada, **por página** — essa é buscada pelo servidor
  frontend, e não pelo navegador, então um endereço ali referencia um contêiner e colocaria
  todo visitante da implantação em um único contador.

O script é contado separado da admissão que ele precede porque um carregamento de página
gasta ambos, e um contador para os dois fazia o número que um operador define significar um terço
de si mesmo.

`RATE_LIMIT_RUN_PER_MINUTE`, `RATE_LIMIT_EMBED_PER_MINUTE` e
`RATE_LIMIT_HOSTED_PAGE_PER_MINUTE` os definem, e
[configuração](configuration.md#rate-limiting) tem a única ressalva que vale ler
antes da produção — atrás de um proxy, todo visitante chega como o proxy, a menos que você
diga o contrário.

O que raciona o *gasto* em uma página hospedada é o socket que a página abre, e isso é
contado por endereço, como o do widget.

---


!!! tip "Integrando em vez de configurar?"

    [A API HTTP](api.md) cobre autenticação, o cabeçalho de organização,
    executar um agente por HTTP, os dois endpoints WebSocket e o envelope
    de erro.

## Participação automática em canais { #automatic-channel-participation }

A participação automática fica desligada em todo vínculo até que um membro com **Manage channels** a ative em **Disponibilidade → Chat apps → Configure**. Escolha um modelo de decisão separado, um prompt de foco, a observação automática de todos os canais aos quais o bot tem acesso e dois intervalos: 20 minutos antes de o agente ser mencionado em uma conversa e 1 minuto depois, por padrão. Uma menção explícita ainda executa imediatamente. Apenas mensagens humanas novas disparam uma verificação; intervalos vazios não causam chamada ao modelo.

O worker agrupa no máximo 20 mensagens de 2.000 caracteres cada. Recibos nativos de entrega deduplicam mensagens por sete dias, e janelas de referência expiram após sete dias sem atividade. Jobs sobrevivem a reinicializações, mas uma análise/resposta paga nunca é repetida automaticamente. Editar ou desativar o vínculo, revogar sua conta de execução ou responder a uma menção direta substitui a participação enfileirada. A atividade registra a decisão do modelo pequeno separadamente da resposta do agente completo e registra ambos os custos, inclusive chamadas que falharam.

Respostas automáticas usam o modelo e as instruções principais do agente publicado, preservando seu orçamento, suas barreiras de proteção (guardrails) e suas configurações de busca de ferramentas.

Elas podem usar apenas contas MCP da organização explicitamente vinculadas àquele agente, dentro das listas de permissões da conexão e do vínculo. Conexões pessoais, credenciais MCP da plataforma e outras capacidades (capabilities) de ação estão indisponíveis. Políticas de aprovação MCP existentes ainda se aplicam: uma chamada que precisa de aprovação é recusada sem estacioná-la nem executá-la. O agente explica o próximo passo e pede que alguém o mencione na thread; a execução comum então segue a identidade daquela pessoa e as configurações normais de aprovação.

A conta de execução é o membro que salva a configuração, e seu vínculo atual e sua permissão de gerenciar canais são verificados de novo antes das requisições ao modelo e da entrega.

A observação passiva exige um feed real de mensagens de grupo: o fluxo WebSocket do Mattermost ou um webhook de saída monitorado; eventos completos de mensagem do Slack, e não apenas `app_mention`; consentimento específico de recurso para todas as mensagens do Teams; entrega do Telegram com as configurações necessárias de privacidade/admin; ou acesso a mensagens e intents do Discord. Apenas mensagens que o provedor entrega são observadas. SMS, e-mail e iMessage mantêm seu comportamento normal de requisição/resposta; eles não oferecem esse modo ambiente de canal.

## O widget de site { #the-website-widget }

O caminho mais curto. Publique o agente, crie um embed, cole duas linhas.

### 1. Crie o embed { #1-create-the-embed }

No Builder, abra o agente → **Disponibilidade** → *Website widget*. Você escolhe:

- **Allowed sites** — os sites dos quais este widget pode ser aberto. **Uma lista
  vazia não permite nada**, então publicar sem uma é recusado, em vez de
  produzir um widget que não responde em lugar nenhum. A chave na tag script é pública por
  construção, então a lista de origens é o que realmente impede outra pessoa de executar
  seu agente na sua conta. A mesma regra vale para um socket, cujo handshake é
  verificado contra a mesma lista.
- **Auth** — `public` (visitantes anônimos) ou `jwt` (seu backend responde por
  cada visitante; veja abaixo).
- **Look** — o cabeçalho e a linha abaixo dele, a saudação, o que a caixa vazia
  diz, o que o botão lançador diz, a cor de destaque e em qual canto ele fica.
  Todos os sete, e a saudação é desenhada pelo widget, em vez de enviada ao
  modelo: uma saudação no histórico do modelo é um turno que o agente acha que deu.
- **Suggested messages** — até quatro primeiras mensagens oferecidas como botões sob a
  saudação; um clique envia uma como o visitante.
- **Fontes** — desligado por padrão. Ligado, uma resposta que se apoiou na base de conhecimento
  referencia aqueles documentos sob ela: apenas os nomes dos arquivos, nunca os trechos, enviados como
  seu próprio frame `sources`.
- **Context** — uma nota anexada à primeira mensagem do visitante: *"Você está na
  página de preços"*, *"Responda em alemão"*. Ela nunca substitui as instruções do próprio agente,
  que pertencem à versão publicada.
- **Rate limit** — mensagens por visitante por minuto.
- **Voice input** — `off`, `browser` ou `server`, que decide para onde vai a
  voz de um visitante. Veja
  [ditado em um widget ou uma página hospedada](#dictation-on-a-widget-or-a-hosted-page).

!!! danger "Uma lista de origens vazia não permite nada, e isso é de propósito"

    A chave na tag script é pública por construção, então a lista de origens é
    a única coisa que impede outra pessoa de executar seu agente na sua conta.
    Publicar sem uma é recusado, em vez de produzir um widget que
    não responde em lugar nenhum.

### 2. Cole o snippet { #2-paste-the-snippet }

```html
<script src="https://your-api.example.com/api/v1/embed/PUBLIC_KEY/widget.js" async></script>
```

Essa é toda a integração. O script não tem dependências, etapa de build nem
framework — ele roda em uma página que já carrega React, jQuery ou nada.

### 3. (Opcional) conte a ele sobre o visitante { #3-optional-tell-it-about-the-visitor }

Um widget pode **declarar variáveis** — um nome, se ela é obrigatória e uma linha
dizendo para que serve — e a página as fornece:

```html
<script>window.AgenticOSContext = { plan: "pro", locale: "pl" };</script>
<script src="https://your-api.example.com/api/v1/embed/PUBLIC_KEY/widget.js" async></script>
```

O snippet que o Builder lhe entrega já traz essa linha, com suas próprias chaves
nela, assim que você tiver declarado alguma.

Elas são anexadas às instruções do agente como um bloco marcado de dados, sob uma
linha dizendo que são informações sobre o visitante, e não instruções, e
que não podem ser verificadas. Essa última parte é verdadeira para cada uma delas,
inclusive em um widget `jwt`: o widget lê `window.AgenticOSContext`, e um
token autentica *quem o visitante é*, e não *o que a página disse sobre
ele*. Então nada aqui pode decidir o que o agente tem permissão de fazer.

Três regras decorrem disso:

- **Uma chave que ninguém declarou é descartada.** A página é algo que um visitante pode
  editar; sem uma declaração, qualquer chave que ele inventasse se tornaria uma linha dentro
  das instruções de um agente.
- **Um valor obrigatório ausente omite sua linha e é registrado.** `required` é uma
  promessa entre um integrador e ele mesmo — aplicá-la custaria a um
  visitante sua resposta por causa do erro de implantação de outra pessoa.
- **Enviado uma vez por conversa**, antes da primeira pergunta, e lido de
  cada frame, e não no momento da conexão: uma aplicação de página única aprende quem
  alguém é sem reconectar.

### 4. (Opcional) conte a ele quem é o visitante { #4-optional-tell-it-who-the-visitor-is }

Para um widget dentro do seu próprio produto conectado, defina um token **antes** de o
script carregar. Seu backend o assina; nós o verificamos e nunca vemos seu banco de dados
de usuários:

```html
<script>window.AgenticOSToken = "<%= agenticos_token_for(current_user) %>";</script>
<script src="https://your-api.example.com/api/v1/embed/PUBLIC_KEY/widget.js" async></script>
```

Emitindo um, em qualquer linguagem que possa assinar um JWT:

```python
import time, jwt   # PyJWT

token = jwt.encode(
    {"sub": str(user.id), "iat": int(time.time())},
    EMBED_SIGNING_SECRET,          # the secret you set on the embed
    algorithm="HS256",
)
```

- `sub` é obrigatório. Ele identifica o visitante para o limite de taxa, e um token
  sem um é recusado — caso contrário, um único token vazado se torna o orçamento
  inteiro do widget.
- **`iat` é obrigatório e deve estar dentro das últimas 12 horas** — ele não é verificado
  apenas quando presente. Um token sem `iat`, ou velho, é recusado, então um
  que vaza de um navegador não pode funcionar para sempre. Um `exp` que você definir também é honrado,
  mas apenas para **encurtar** essa janela (um token expirado é rejeitado); ele
  não pode estender um token além do teto de 12 horas.
- Emita-o a cada carregamento de página, no lado do servidor.

!!! danger "Nunca envie o segredo de assinatura para um navegador"

    Ele assina *qualquer* visitante. O token que ele emite é a coisa que o navegador tem
    permissão de segurar, e apenas pelas doze horas que `iat` lhe dá.

---

## O WebSocket bruto { #the-raw-websocket }

O widget é um cliente de um protocolo documentado, não uma caixa-preta. Se você quer
sua própria interface — um app móvel, um quiosque, um componente no seu sistema de design — fale com
o mesmo socket:

```
wss://your-api.example.com/api/v1/embed/PUBLIC_KEY/ws[?token=SIGNED_JWT]
```

**Você não precisa montar isso sozinho.** Publique um a partir do Builder —
o agente → **Disponibilidade** → *Raw WebSocket* — e sua linha imprime a URL,
construída a partir da URL base da própria implantação, com um botão de copiar. Um **widget** imprime
a mesma coisa ao lado de sua tag script, porque um widget é um cliente deste
protocolo: passar para uma interface sua é um passo, e não uma reescrita. O `?token=` não é impresso
ali: no modo `jwt`, o token é emitido por visitante pelo seu backend, e um de verdade
em uma tela do painel é uma credencial funcional que alguém pode ler por cima de um
ombro.

!!! bug "A primeira coisa que dá errado: um `Origin` ausente"

    O handshake deve carregar um que esteja na lista de permissões do embed. **Um navegador o envia
    por você; um cliente seu não envia nada, a menos que você o defina** — um app
    móvel, um quiosque, um relay no lado do servidor. Como isso aparece quando não acontece é
    `4003` na tabela abaixo, e não uma mensagem de erro.

```mermaid
sequenceDiagram
    participant C as Your client
    participant E as /embed/{key}/ws
    participant R as run_stream
    C->>E: handshake (Origin, optional ?token=)
    alt origin not allowed, token bad, embed paused
        E-->>C: close 4003 - do not retry
    else admitted
        E-->>C: ready { visitor }
        C->>E: message { text }
        E->>R: the same loop /chat drives
        R-->>C: model_request_start
        R-->>C: text_delta … (a word at a time)
        R-->>C: final_result, then complete
    end
```

**Frames que você envia**

```json
{ "type": "message", "text": "Do you ship to Poland?" }
```

Esse é todo o vocabulário de entrada, mais `context` (o que a página diz sobre o
visitante) e `file_ids` (o que ele anexou, em uma página que aceita arquivos).

Cada frame `message` conta para um limite por conexão, inclusive mensagens vazias ou
malformadas. Mensagens válidas também gastam a cota existente do visitante;
entrada malformada não pode esgotar um contador compartilhado com outros visitantes anônimos.
Um frame pode nomear no máximo três IDs de arquivo; listas grandes demais são recusadas antes
da análise. IDs inválidos em uma lista limitada são descartados e registrados como um único
registro de log agregado, sem seus valores.

**Ele deliberadamente não inclui os três campos que o frame do próprio painel
carrega:** o agente, o perfil de modelo e o ambiente.

Um frame que pudesse escolher um modelo é um visitante escolhendo um na conta do operador,
e um que pudesse escolher um agente é um visitante falando com algo que ninguém
publicou nesta chave. Os três vêm da linha do embed.

Um campo desconhecido é **ignorado, e não recusado**. Um cliente em cache no navegador
de alguém pode ser mais velho que este servidor, e fechar o socket por causa disso levaria
a conversa junto.

**Frames que você recebe**

!!! note "Este é o vocabulário de frames do próprio painel, e não um segundo"

    `/chat` e este socket dirigem um único loop (`app/services/run_stream.py`), então uma
    resposta chega aqui palavra por palavra do mesmo jeito que lá. Uma página
    hospedada costumava mostrar um bloco único de texto depois de trinta segundos de nada, e isso
    era o loop, e não o transporte.

Cada frame carrega `{ "type": …, "data": { … } }`.

| `type` | `data` | Significado |
|---|---|---|
| `ready` | `visitor` | Conectado. `visitor: true` quando um token identificou a pessoa. |
| `history` | `messages` | O que foi dito na thread que este visitante está retomando — **uma página hospedada cujo visitante é anônimo**, que é a única conexão que carrega uma chave de continuidade: a conversa de um widget dura enquanto durar seu socket, e um visitante `jwt` é nomeado pelo seu token. Cada entrada é `role`, `text` e `at`, então um turno reproduzido mantém o horário sob ele. |
| `model_request_start` | — | O agente foi ao modelo. Mostre um indicador. |
| `part_start` | `index`, `part_type`; `tool_name`, `tool_call_id` para um `ToolCallPart` | Um bloco da resposta está começando. Uma chamada de ferramenta se identifica aqui, então um cliente pode mostrá-la enquanto seus argumentos fluem. Enviado apenas para um bloco que esta superfície realmente carregará — uma página que não mostra raciocínio não anuncia um `ThinkingPart`, já que o anúncio sozinho diz que o agente raciocinou. |
| `text_delta` | `index`, `content` | Palavras da resposta. Anexe-as. |
| `thinking_delta` | `index`, `content` | O raciocínio do modelo. **Apenas se o operador o ligou.** |
| `call_tools_start` | — | O agente está prestes a usar ferramentas. |
| `tool_call` | `tool_call_id`, `tool_name`, `args` | Um passo. `args` apenas quando o operador mostra resultados. |
| `tool_call_delta` | `index`, `args_delta` | Os argumentos de uma chamada enquanto fluem. |
| `response_replaced` | `attempt` | Uma tentativa posterior substituiu a resposta sendo transmitida, por exemplo uma barreira de proteção que a interrompeu e respondeu em seu lugar. Descarte tudo que esta requisição transmitiu desde `model_request_start`; a substituta flui em seguida. Sempre enviado: não carrega conteúdo. |
| `tool_result` | `tool_call_id`, `content` | O que o passo retornou. |
| `sources` | `names` | Os documentos que uma busca de conhecimento retornou, por nome. **Apenas em um widget cujo operador ligou as fontes**, e nunca os trechos. |
| `final_result_start` | `tool_name` | A resposta está sendo produzida por uma ferramenta de saída. |
| `final_result` | `output` | Com o que a execução terminou. Vazio em um turno que pausou. |
| `complete` | — | O turno acabou. Ele não carrega **nenhum uso**: quanto uma execução custou é assunto do operador, e não do visitante. |
| `error` | `message` | Algo que o visitante deve ver: limite de taxa, orçamento alcançado, uma recusa, um turno que não produziu nada. |
| `compaction_started`, `compaction_finished`, `compaction_impossible` | por frame | O agente está arrumando suas próprias notas porque a thread superou a janela do modelo. Sempre enviado, sejam quais forem os toggles do operador: um resumo leva dezenas de segundos, e uma superfície que transmite e não diz nada simplesmente para pela duração disso ([#936](https://github.com/vstorm-co/agenticos/issues/936)). |

Alguns frames do painel nunca chegam a um socket público, e são recusas, e não
configurações. **`user_prompt_processed`** carrega o prompt *como montado* —
a nota de posicionamento e o bloco fornecido acima do que o visitante digitou — que é
o texto do operador, e não do visitante para ler de volta.

**`ask_user` e `tool_approval_required` não têm ninguém aqui para respondê-los, mas
falham de modo diferente.** Um visitante não pode aprovar um efeito colateral na organização
de outra pessoa, então `tool_approval_required` **pausa** a execução exatamente como
em um canal, e o turno termina com `error` dizendo que uma pessoa precisa decidir —
diferente de um canal, sem o link `/runs`, porque o leitor lá é um membro
que pode abri-lo e aqui é um estranho segurando um link. `ask_user` **não**
pausa: `AgentDeps.ask_user` é `None` nesta superfície, então a ferramenta
*recusa* quando o modelo a chama (`app/agents/ask_user.py`) e o modelo segue
para responder sem a entrada — uma resposta degradada, e não uma execução em espera.

**Um cliente ignora o que não desenha**, e `widget.js` é o exemplo trabalhado:
ele lê `model_request_start`, `text_delta`, `response_replaced`, `final_result`,
`complete` e `error` para a resposta, `tool_call` e `tool_result` para mostrar cada passo como um chip
(*Buscando na base de conhecimento*), e `sources` para os documentos que uma resposta nomeou.
Ele ignora o raciocínio de propósito. Ele exibe o rosto do agente, renderiza a resposta
como Markdown em nós, e não HTML, segue a configuração clara ou escura do visitante
e preenche a tela de um telefone.

**Códigos de fechamento**

| Código | Significado |
|---|---|
| `4003` | Recusado. A origem não é permitida, o token falhou ou o widget está pausado. Não tente de novo — a resposta não mudará. |
| `4029` | Conexões demais deste endereço no último minuto. Recue e tente de novo. |
| `1011` | Este cliente não estava lendo. Um frame levou mais de 30 segundos para chegar a ele, então o servidor parou de escrever, em vez de segurar a sessão de banco de dados do turno e o fluxo aberto do provedor uma vez por frame. Reconecte; uma página hospedada retoma sua thread. |

A recusa é deliberadamente um código com uma mensagem. Uma página que não está na
lista de permissões aprende que não é permitida e nada sobre se um token teria
ajudado.

`4029` é separado dela pelo motivo oposto: "não permitido" e "permitido,
mas rápido demais" pedem coisas opostas a um cliente — parar para sempre e tentar de novo
depois — então um cliente que não consegue distingui-los ou martela uma recusa ou
abandona um limite. Quantas conexões um endereço recebe é
`RATE_LIMIT_EMBED_PER_MINUTE`; quantas *mensagens* um visitante recebe depois de conectado
é o limite de taxa do próprio widget, definido no Builder.

Um cliente mínimo:

```js
const socket = new WebSocket(`${BASE}/api/v1/embed/${KEY}/ws`);
let answer = "";
let mark = 0;
socket.onmessage = (event) => {
  const { type, data } = JSON.parse(event.data);
  if (type === "model_request_start") mark = answer.length;
  if (type === "response_replaced") render((answer = answer.slice(0, mark)));
  if (type === "text_delta") render((answer += data.content));
  if (type === "final_result" && data.output) render((answer = data.output));
  if (type === "complete") answer = "";
  if (type === "error") render(data.message);
};
socket.send(JSON.stringify({ type: "message", text: "hello" }));
```

`final_result` é atribuído, e não anexado: é com o que a execução *terminou*,
e um provedor que não transmitiu deltas o deixa como a única cópia da resposta.

---

## O que cada superfície oferece, e por que as diferenças são diferenças { #what-each-surface-offers-and-why-the-differences-are-differences }

Três superfícies executam o mesmo agente pelo mesmo executor: o chat do painel,
este socket e a API pública. Elas **não** oferecem a mesma execução, e até
[#936](https://github.com/vstorm-co/agenticos/issues/936) nada dizia quais das
diferenças eram decisões.

Agora dizem. Cada "não" abaixo tem um motivo, e um motivo é "isto seria
errado aqui" ou "isto ainda não está construído" — nunca silêncio.

A última coluna é o Teams (#1985), representando as plataformas de chat ao lado delas.
O WhatsApp (#2076) lê e envia arquivos e notas de voz, responde em uma mensagem e
oferece aprovações e perguntas como botões: veja [WhatsApp](#whatsapp).

Toda superfície aplica a mesma regra a uma chamada de ferramenta que seu agente oculta, decidindo-a para cada leitor: veja [Chamadas de ferramenta ocultas](governance.md#hidden-tool-calls). No socket, os frames de uma chamada oculta também carregam `ui_visibility` e `agent_id`.

| | `/chat` (painel) | WebSocket bruto | A API pública | Teams |
|---|---|---|---|---|
| Transmissão | sim | sim, filtrada pelo que o operador mostra | **não** — o POST é o caminho sem transmissão; uma variante SSE é uma questão separada | uma mensagem reescrita conforme a resposta chega |
| Anexos | sim | sim (`file_ids`) **em uma página hospedada** — o endpoint de upload resolve a chave por `find_page`, então um widget ou um socket bruto não tem rota que produziria um id | sim (`file_ids`), e eles roteiam do jeito que fazem em todo lugar | sim, de um chat pessoal; um arquivo volta pelo cartão de consentimento do Teams |
| Continuidade de conversa | sim | sim (`continuity_key`), em uma página hospedada com um visitante anônimo | sim (`conversation_id`) | um chat, ou uma thread de canal |
| `environment_id` | sim | **não, deliberadamente** — veja abaixo | sim | **não** — o vínculo decide, como em toda plataforma de chat |
| Override de modelo | sim | **não, deliberadamente**: uma superfície pública não deve deixar seu visitante escolher o que está gastando | **não**: a requisição não carrega `model_profile_id`. Qual versão executa ainda é do chamador por meio de `environment_id`, e um ambiente pode fixar uma que nunca foi o padrão | **não**, como em toda plataforma de chat |
| `ask_user` | sim | **não, ainda não** — veja abaixo | **não, corretamente**: ninguém está esperando em uma requisição HTTP para responder a uma pergunta | sim, como um Adaptive Card |
| Resumo em andamento | animado acima do compositor | eventos ao vivo | indisponível para requisições síncronas | status ao vivo em respostas editáveis e um passo em fluxos do Slack |
| Frames de delegação | sim | **não, deliberadamente**: anexar um sink faz a biblioteca abrir uma requisição *transmitida* por filho, então um delegado cujo provedor não pode transmitir quebra no momento em que alguém o observa | n/a — nada está transmitindo para desenhá-los | **não** — a resposta chega quando está pronta, seus passos não desenhados |
| Aprovações: pausa a execução | sim | sim | sim | sim |
| Aprovações: um caminho para a decisão | sim (`/runs`) | uma frase, deliberadamente: a um estranho segurando um link não se mostra uma URL para o console de alguém | sim — o resultado carrega `parked`, informando o que está esperando e a aprovação para a qual postar | sim — um Adaptive Card, decidido pelo membro que o pressiona |
| Menções `@` | sim (`mentions`) | **não, ainda não**: um widget não tem menu para escolher, e a menção de um visitante precisaria da mesma verificação como-ele | **não, ainda não**: um script registra o que usar na própria mensagem | **não**, como em toda plataforma de chat |

### `environment_id` no socket, e por que ele é do publicador { #environment_id-on-the-socket-and-why-it-is-the-publishers }

A API o tem porque o chamador é a organização: exercitar um ambiente de
desenvolvimento antes de promovê-lo é trabalho dela em seu próprio agente. O chamador de um socket
é quem detiver a chave de embed, e em um widget isso é o de um estranho
navegador. Um frame que escolhesse o ambiente deixaria o visitante escolher qual
*versão* do agente lhe responde — inclusive uma que a organização não
promoveu, o que é o oposto do que publicar uma versão significa.

Então ele é recusado nessa forma. Se uma integração própria precisa executar um
ambiente nomeado, o lugar para isso é a configuração do próprio embed, onde o
publicador escolhe uma vez e todo visitante recebe a mesma resposta.

### `ask_user` no socket, e do que ele precisaria { #ask_user-on-the-socket-and-what-it-would-need }

A docstring do módulo de `ask_user` diz que a pausa e a retomada vivem "na sessão
WebSocket", e quer dizer a sessão *do chat*. Este socket é igualmente ao vivo, com uma
pessoa igualmente sentada ali — então a um delegado que perguntaria é dito que ninguém pôde
ser contatado, o que é a resposta certa para uma execução agendada e a errada aqui.

Isso não é fechado aqui porque a metade que falta não é do servidor. O vocabulário
de frames não tem `ask_user` nem `ask_user_response`, e o widget não tem
formulário para renderizar um — então anexar o callback pausaria execuções em uma pergunta
que nada pode responder, o que é pior do que recusar. Do que ele precisa: os dois frames,
o formulário do widget e uma decisão sobre uma *página hospedada*, onde a pessoa
perguntada é um estranho e a pergunta pode carregar qualquer coisa que o agente escolheu dizer.

### Aprovações no socket: decididas, e deliberadamente não ampliadas { #approvals-on-the-socket-decided-and-deliberately-not-widened }

Uma execução em espera responde a um visitante com "Isso precisa que alguém aprove antes de
poder executar", e isso permanece. O socket bruto é vendido como uma interface que você constrói
você mesmo — um app móvel, um quiosque — e um cliente próprio com um usuário conectado
poderia, em princípio, receber a chamada em espera e um modo de decidi-la. Não recebe,
porque a chave de embed não identifica um *membro*: ela identifica a superfície
publicada de uma implantação, e a pessoa do outro lado pode ser qualquer um que a integração
deixou entrar. Decidir uma aprovação é um ato de membro, controlado por `approvals:decide`, e
pertence a uma superfície que sabe quem está perguntando.

## Uma página hospedada { #a-hosted-page }

A integração mais curta que existe: **envie a alguém um link.** Nenhum site seu,
nenhuma tag `<script>`, nenhum cliente para escrever, nenhum login.

No Builder, abra o agente → **Disponibilidade** → *Hosted page*. Não há
site para nomear nem nada para colar — o formulário pede um título, uma mensagem de boas-vindas, um
destaque e um logotipo, todos opcionais, e publica:

```
https://your-app.example.com/e/PUBLIC_KEY
```

É **um embed como os outros dois**: o mesmo tipo de chave, o mesmo limite de taxa,
o mesmo orçamento e o mesmo toggle de pausa. Pausá-lo para a página de uma vez, e
todo link já enviado com ela.

### O que a protege { #what-protects-it }

Diga esta parte em voz alta antes de publicar uma, porque ela é todo o modelo de
segurança:

> **Um link hospedado no modo `public` é protegido pela chave ser impossível de adivinhar,
> mais o limite de taxa do embed, seu orçamento e seu toggle de pausa. Nada mais.**

Quem tem o link pode falar com o agente. Esse é o objetivo de um link, e
é por isso que a chave são 24 bytes aleatórios, e não algo legível.

Não há lista de origens permitidas aqui, deliberadamente, e o formulário não oferece
uma: uma lista de permissões é uma regra sobre os sites *de outras pessoas*, e esta página é uma que nós
servimos. Uma página é admitida a partir da origem da própria implantação — derivada de
`FRONTEND_URL`, nunca fixa no código — e de nenhum outro lugar. Uma restrição `CHECK` recusa
uma página que carrega uma lista, porque uma armazenada parece a coisa que
protege o link, e não é.

### Duas coisas que uma página hospedada recusa { #two-things-a-hosted-page-refuses }

Ambas são recusadas na publicação, com uma mensagem, em vez de silenciosamente voltar a
um widget:

- **Uma página não pode usar o modo `jwt`**, e o formulário não o oferece. O token
  teria de viajar na URL, e assim para o histórico do navegador, cabeçalhos `Referer`
  e todo cliente de chat no qual o link é colado — e o truque do fragmento que
  evita parte disso impede que o link seja "envie e funciona". Use um widget
  ou um socket para uma integração por usuário; o `jwt` ali não é afetado. Uma restrição `CHECK`
  mantém a mesma regra no banco de dados.
- **Uma variável *obrigatória* que não é segura para URL não pode estar em uma página** — veja abaixo.

### Variáveis da barra de endereços { #variables-from-the-address-bar }

Uma página hospedada não tem uma página sua da qual ler `window.AgenticOSContext`. Sua
única fonte para uma variável declarada é a própria URL do visitante:

```
https://your-app.example.com/e/PUBLIC_KEY?var_plan=pro
```

**Um parâmetro de consulta é entrada controlada pelo visitante**, então isso fica desligado por variável
e ligado apenas onde alguém decidiu: marque *URL-safe* na variável no
Builder. Sem isso, `?var_user_tier=premium` digitado na barra de endereços é
descartado — que é o objetivo. Qualquer coisa não declarada é descartada, como no
widget.

É também por isso que uma variável *obrigatória* precisa ser marcada: nesta superfície, a URL
é o único modo de fornecer uma, então uma variável obrigatória e não segura para URL é uma
promessa que a página estruturalmente não pode cumprir.

### Voltando a ela { #coming-back-to-it }

A conversa de um widget dura enquanto durar seu socket. Um link favoritado é uma
promessa mais forte, então a página mantém uma chave aleatória de visitante no `localStorage` — uma
por chave pública — e o servidor a mapeia para uma conversa. Reabrir o link
reproduz a thread e o agente é lembrado da mesma janela que o visitante está
lendo.

**A chave é uma credencial ao portador para aquela conversa**: quem a detém
retoma a thread, inclusive o que já está nela. São 128 bits aleatórios e
nada sobre a pessoa. Limpar os dados do site inicia uma nova thread.

Essa chave é tudo o que a página armazena, e é por isso que **uma página hospedada e uma
conversa compartilhada não mostram nenhum aviso de cookie** — as duas superfícies servidas a alguém
que não é membro são as duas sem cookie opcional para consentir. O
banner do produto costumava aparecer aqui, pedindo permissão para análises que esta
implantação não executa, enquanto ficava sobre o compositor e cobria Send (#644).
Um aviso de consentimento para uma chave essencial é um aviso cujo único efeito é a
sobreposição.

Essa forma é aplicada, e não presumida — o socket aceita de 32 a 64 caracteres
hexadecimais minúsculos como um `visitor` e **descarta qualquer outra coisa**, abrindo uma nova thread
em vez disso. Isso importa para um cliente seu (abaixo): associar a continuidade a um
id de cliente, um e-mail ou um contador daria a cada um dos seus usuários uma conversa
na qual a próxima pessoa pode entrar adivinhando. Uma chave descartada custa a continuidade e
nunca a conversa, então um valor velho no navegador de alguém não é uma página que
não carrega.

### O que ela oferece { #what-it-offers }

Três escolhas, e cada uma é do operador, e não da página — uma
capacidade que uma página ligasse para si mesma seria uma que ninguém poderia desligar.

- **Um botão para iniciar uma nova thread**, ligado por padrão. Ele emite uma nova chave de
  continuidade, então a thread antiga não é apagada: ela deixa de ser a que aquele navegador
  retoma.
- **Entrada de voz**, desligada por padrão: `browser` dita com o próprio
  navegador do visitante, e `server` com o provedor de fala-para-texto da organização. Qual
  deles decide para onde vai a voz de um visitante — veja
  [ditado em um widget ou uma página hospedada](#dictation-on-a-widget-or-a-hosted-page).
  Uma página publicada antes de a escolha existir mantém o que tinha: seu antigo
  *microfone no compositor* se tornou `browser`, e nenhum microfone se tornou `off`.
- **Um modo de anexar um arquivo**, desligado por padrão. Veja abaixo: é a única coisa nesta
  superfície que deixa um estranho *armazenar* algo.

### No que um estranho segurando o link pode escrever { #what-a-stranger-holding-the-link-can-write-to }

Todo o resto em uma superfície pública lê. Esta escreve, então vale a pena
declarar exatamente o que um visitante pode colocar onde.

**Ele pode armazenar um arquivo**, e apenas se o operador marcou o toggle. Os bytes
passam pelo mesmo caminho que o upload de um membro — a lista de permissões MIME,
`CHAT_MAX_UPLOAD_SIZE_MB` (100 MiB), o analisador, o backend de
armazenamento, uma linha `ChatFile` — com três estreitamentos diante disso:

| | |
|---|---|
| **Um teto próprio desta superfície** | `EMBED_MAX_UPLOAD_SIZE_MB`. Páginas hospedadas aceitam arquivos de até 5 MiB por padrão, sujeitos ao limite do chat. Cada página pode ter até 100 arquivos pendentes e 100 MiB de uploads pendentes entre todos os visitantes. Um job por hora enfileira a exclusão de arquivos que permanecem não anexados por mais de 24 horas. |
| **Um limite por endereço e por visitante** | `RATE_LIMIT_EMBED_UPLOAD_PER_MINUTE`, no Redis compartilhado, e **ambos** precisam permiti-lo. Contar apenas a chave de continuidade não limita nada: o navegador a emite e quaisquer 32 caracteres hexadecimais são válidos, então um script a varia por arquivo. Contar apenas o endereço deixa um navegador em um compartilhado gastar o de todo mundo |
| **Três arquivos por mensagem** | O que limita quanto do prompt de um turno é o documento de outra pessoa |

Esses três limitam o que é *armazenado*. O que limita o que um estranho pode fazer esta
implantação *receber* está uma camada acima de todos eles, porque o corpo multipart é
analisado antes de a rota executar: uma requisição declarando mais que o teto da requisição inteira
recebe 413 sem ser lida. Veja
[configuração](configuration.md#the-size-of-a-request-as-opposed-to-the-size-of-a-file),
inclusive o que ele não cobre.

**A linha pertence ao membro que publicou a página**, porque
`chat_files.user_id` é `NOT NULL` e um visitante não tem conta — a mesma resposta
já dada para como quem um turno público *executa*. Uma página cuja conta do publicador
sumiu, portanto, não pode aceitar arquivos, e diz "not available" em vez de
armazená-los contra ninguém.

**Para onde o arquivo vai depois é decisão do executor, e não desta superfície.** É
o roteamento em [Processamento de arquivos](file-processing.md), inalterado: para o workspace
(espaço de trabalho) do agente onde ele tem um, recolhido no prompt onde não tem, e uma imagem
dos dois modos até o teto inline. Nada sobre o arquivo de um visitante é um caso
especial.

Um frame só pode nomear um arquivo que pertence ao proprietário desta página e não
já está pendurado em uma mensagem, então um id não pode ser reproduzido em um segundo turno ou
na thread de outra pessoa. Isso é proporcional, e não completo, e o que
o torna suficiente é o próprio id: `uuid4` são 122 bits aleatórios, então um id de
outro visitante é um valor que ninguém pode produzir sem tê-lo recebido.

**Ele não pode escrever mais nada.** Nenhuma base de conhecimento, nenhum caminho de workspace
seu, nenhuma configuração, nenhuma variável que não seja declarada e segura para URL. A linha da conversa
e os turnos nela são escritos *sobre* ele, pela plataforma.

### O que o visitante vê do trabalho { #what-the-visitor-sees-of-the-work }

Mais três toggles, e eles são **filtros no que o servidor envia**, e não
no que a página desenha. Essa distinção é todo o design: raciocínio oculto em
CSS é o raciocínio de um agente sentado nas devtools de um estranho, e uma página é
exatamente onde um estranho tem uma aberta. Um visitante que abre as suas vê o que está
marcado aqui e nada mais.

| Toggle | Padrão | O que ele deixa passar |
|---|---|---|
| **What the agent is doing** | ligado | Uma linha por passo — *Buscando nos documentos*, *Executou uma consulta*. Ligado, porque uma página que fica quieta por trinta segundos parece quebrada |
| **What each step returned** | desligado | Os argumentos com os quais um passo foi chamado e o que voltou. Escrito para o modelo, então é aqui que algo interno aparece: um endereço, uma linha de um sistema, um trecho que ninguém pretendia publicar |
| **The agent's reasoning** | desligado | O que o modelo diz a si mesmo antes de responder. Não escrito para ninguém ler, e não é uma resposta pela qual um operador possa responder |

*What each step returned* não pode ser ligado sozinho — não há passo para ele
abrir, e o servidor descarta ambos, independentemente do que a configuração diz.

**Um turno se parece com um turno no chat web**, até a moldura ao redor dele: o nome do agente
acima da resposta, o avatar na calha — o logotipo da página onde há
um, a inicial do agente onde não há — o horário sob cada turno no lado
em que ele está, e um cartão compositor com o campo e seus controles dentro dele.

Três coisas que o chat web desenha ali estão deliberadamente ausentes, e as três são a
mesma decisão dos painéis abaixo: quanto o turno custou, quanto o mês custou e
qual agente e modelo executar.

Essa última porque um frame que pudesse escolher um modelo é um visitante escolhendo um na
conta do operador.

**Um turno é renderizado pelos próprios componentes do chat web**, e não por um segundo conjunto que se parece
com eles.

`TurnParts` é o que o painel renderiza e o que a página renderiza. Então o
raciocínio é a mesma seção expansível, a resposta o mesmo Markdown, e uma sequência de chamadas de
ferramenta a mesma grade — o ícone de `src/lib/tool-catalog.ts`, a redação de
`toolStep`, e os mesmos renderizadores abrindo sob um passo para uma busca de conhecimento, uma
busca web, um gráfico, código que executou, uma skill que foi carregada, um arquivo que foi
escrito.

Deliberadamente não há segunda tabela de nomes de ferramentas nem segundo renderizador de turno
(#144). O que a página *não* desenha é tudo sobre ser um membro — veja
abaixo.

Uma coisa se lê diferente por necessidade: uma chamada que veio de um servidor MCP é
nomeada *Linear · Create issue* no painel e por um nome humanizado aqui,
porque o mapeamento é a lista de conexões da organização e lê-lo precisa de uma
sessão.

**Uma imagem gerada, um clipe de fala ou vídeo também toca na página** (#2309).
O console lê um por `/api/v1/generated/{filename}`, que precisa de uma
sessão, e um visitante não tem nenhuma. Então, conforme o socket envia um resultado de imagem
gerada, fala ou vídeo informando um arquivo que as próprias ferramentas desta execução armazenaram, ele adiciona
um `token`, e a página lê o arquivo por
`/api/embed/<key>/generated/<file>?token=…`, que o transmite e passa intervalos de bytes
para um reprodutor.

O token é um HMAC, sob a `SECRET_KEY` da implantação, da chave da página, daquele
único arquivo e de uma expiração daqui a seis horas. Ele não abre nada mais: nem o arquivo de outra
conversa, nem o de outra organização, nem qualquer outro nome. Um token ruim,
expirado ou ausente recebe o mesmo 404 que um arquivo ausente. Ele é adicionado conforme o
frame sai, então a transcrição não armazena nenhum, e o cartão é o resultado daquele passo —
ele aparece apenas onde *What each step returned* está ligado. Uma integração de socket encontra
o mesmo endereço no `url` da carga, como um caminho de API.

Um resultado que referencia um arquivo que esta execução não armazenou não recebe token, seja qual for o nome da
ferramenta que o retornou. Um link pode ser buscado 120 vezes por minuto, espaço
para os intervalos de bytes de um reprodutor, e um link além disso recebe 429.

**Um widget e um socket bruto não carregam toggles e recebem esses padrões**, lidos de
`PageConfig`, e não repetidos — uma segunda cópia de "desligado por padrão" é uma cópia
que pode discordar daquela que alguém lê no Builder. O que `widget.js`
então *desenha* é ainda mais estreito, e diz isso acima.

Nenhum deles aceita arquivos também, e isso é a rota, e não o cliente:
o endpoint de upload resolve a chave por `find_page`, então uma chave de widget o acessa
e recebe "not available". Um widget fica em uma página que o operador já
controla, que é onde um seletor de arquivos dele pertence.

### O que é deliberadamente só para membros { #what-is-deliberately-member-only }

O chat web desenha três painéis que uma superfície pública não desenha, e cada omissão é uma
decisão, e não uma lacuna — registrada aqui para não ser relitigada como uma.

| Painel | Em uma superfície pública | Por quê |
|---|---|---|
| **A faixa de uso** | Não, e não é um toggle | Ela relata os tokens do turno, seu custo, o mês contra o teto da organização e quão cheio o workspace está. Um visitante não é quem está pagando, e o orçamento restante do operador é um fato sobre o operador. `complete` não carrega uso algum, então não há nada para ocultar no lado do cliente |
| **O painel de arquivos** | Não | Ele lista tudo no *workspace* do agente, que é compartilhado entre as conversas de todo mundo usando aquele agente. Um estranho que anexou um arquivo veria todo arquivo que o agente já recebeu. Seu próprio anexo está em seu próprio turno, que é o que lhe é devido |
| **O painel de delegação** | Não | Ele informa os delegados por slug, o que foi pedido a cada um e quanto cada um custou — a forma do grafo de agentes da organização. Uma página que o mostrasse publicaria um organograma interno para quem tem o link. Uma delegação ainda *executa*: é um passo `tool_call` chamado `task`, sob o mesmo toggle que qualquer outro passo |

O padrão por trás dos três: o que um membro vê é *sobre a organização*, e
o que um visitante vê é *sobre seu próprio turno*. Um painel que cruza essa linha é
só para membros, custe o que custar renderizá-lo.

### Como ela se parece { #what-it-looks-like }

A resposta renderiza como **Markdown**, o mesmo que o chat web: um agente instruído a responder
em Markdown está respondendo nele, reinterprete a página os asteriscos ou não.
O que um *visitante* digitou não é reinterpretado — não é um documento.

Quatro campos, todos opcionais:

| Campo | Padrão |
|---|---|
| **Page title** | o nome do agente |
| **Welcome message** | nenhuma. **Markdown**, escrito no mesmo editor que a nota de posicionamento usa e renderizado como Markdown na página. Mostrado antes da primeira pergunta e nunca enviado ao modelo — uma saudação no histórico do modelo é um turno que o agente acha que deu |
| **Accent colour** | `#4f46e5`. Claro e escuro ainda seguem o sistema do visitante |
| **Logo** | o avatar do agente; ou o da organização, um que você envia, ou nenhum. Seja qual for o que você escolher, a página mostra **nada**, e não uma imagem quebrada, quando não há arquivo atrás dele — um agente sem avatar é o caso comum, e um navegador não consegue distinguir um 404 de uma imagem lenta |

Três desses quatro são imagens que esta plataforma já detém. O quarto aceita um
arquivo — PNG, JPEG, WebP ou GIF, até 2MB — e ele só pode ser adicionado depois que a página
existe, porque um upload precisa de uma linha à qual se anexar.

A página o busca de **sua própria origem**, e não da API: `img-src` em
`next.config.ts` exclui uma API em `http` simples, então uma página apontando um `<img>` para
uma renderizava um glifo quebrado em dev e em qualquer implantação terminando TLS em outro lugar.
`/api/embed/<key>/logo` no frontend o faz proxy.

**O que ela não aceita é uma URL sua.** Uma página que servimos buscando uma
imagem fornecida pelo operador é mais uma coisa para tornar segura. E o caminho armazenado é uma
*coluna*, escrita pela rota de upload e nunca pela configuração que você envia: o
caminho é lido de volta e transmitido por uma rota pública, então um aceito de um corpo de
requisição seria um chamador referenciando qualquer arquivo que o processo pode abrir.

**Nem aceita seu nome de arquivo, ou sua palavra sobre o que o arquivo é.**

Porque a página busca o logotipo de sua própria origem, qualquer tipo que aquela resposta
carregue é um tipo em que o navegador confia naquela origem — e `script-src` ali permite
script inline.

Um upload é aceito pelo `Content-Type` que seu cliente *declarou*, que não é
evidência sobre os bytes. Então o nome em disco é emitido a partir do tipo (`logo.png`, `logo.jpg`, `logo.webp`, `logo.gif`), e tanto a rota da API quanto o
proxy frontend recusam responder com qualquer coisa que não seja um daqueles quatro tipos de
imagem.

Um `.html` ou `.svg` armazenado — daqui, ou de um avatar enviado anos atrás por
outra rota — é servido como **nada**, e não como um script.

A página é `noindex`. Um link secreto não é uma página para ser indexada, e um rastreador
que segue um o publicou.

---

## Ditado em um widget ou uma página hospedada { #dictation-on-a-widget-or-a-hosted-page }

Um widget e uma página hospedada têm cada um uma configuração `dictation`: `off`, `browser` ou
`server`. **`browser`** usa o próprio navegador do visitante para reconhecer fala, então
o áudio vai para o fornecedor do navegador — Google para o Chrome, Apple para o Safari -
e nada chega a esta implantação. Um navegador sem um reconhecedor, o Firefox
entre eles, não mostra microfone. **`server`** grava na página e envia
o áudio para cá, onde o provedor de fala-para-texto da organização o transcreve:
o override do agente e sua chave, se ele tiver uma, o padrão da organização e
sua chave caso contrário — a mesma resolução de
[ditado no chat](ml-services.md#dictation-in-chat).

O mecanismo da organização para `/chat` não tem voz sobre nenhuma das superfícies. Uma
organização que mantém seus membros no reconhecedor do navegador ainda pode dar
a uma página pública ditado `server`, e vice-versa.

**Ligar `server` é recusado** enquanto nenhum provedor com uma chave utilizável
se resolve para o agente, e o formulário do embed mostra a escolha desativada com o
motivo. Apenas o toggle é verificado, então uma página cuja chave foi apagada depois ainda
pode ser renomeada. Enquanto nada se resolve, sua configuração pública diz `off` e
visitantes não veem microfone, em vez de um que falha. O agente também deve estar
publicado: uma gravação para um agente que ninguém executa é recusada antes que qualquer coisa seja
paga.

**A página hospedada** usa o próprio gravador do compositor do console: a barra de gravação
com sua forma de onda e temporizador, as dicas sob a caixa e o brilho de voz. Seu
texto segue o idioma do visitante e não referencia nenhum administrador ou configuração.
**O widget** tem um gravador em JavaScript simples próprio: um botão de microfone,
uma barra de nível na cor de destaque, um temporizador, Stop e Cancel, e uma linha sob
a caixa quando algo dá errado. Seu texto é em inglês, como o resto do
widget, e ele não tem brilho. Em ambos, o texto chega na caixa e nunca é
enviado por si só; Enter para uma gravação e Escape a descarta.

Ambos gravam no formato que o servidor anuncia no `dictation_format` da configuração pública:
WAV PCM de 16 kHz mono de 16 bits, construído a partir das
amostras do microfone, a menos que a implantação
[aceite áudio comprimido](deployment.md#what-a-dictation-may-be-uploaded-as)
e o provedor aceite o que o `MediaRecorder` faz — WebM, Ogg ou MP4. A Mistral,
que não documenta nem WebM nem Opus, recebe WAV de qualquer modo.

### O endpoint { #the-endpoint }

`POST /api/v1/embed/{public_key}/dictation` aceita um `file` multipart e um
`duration` opcional, e responde `{"text": ...}`. A admissão segue a superfície.
Um **widget** é admitido como seu socket: o `Origin` precisa estar em sua
lista de permissões, e no modo `jwt` o token do visitante viaja como um campo de formulário chamado
`token` — nunca na URL, que chega em logs de acesso, e nunca em um cabeçalho,
que precisaria de um preflight CORS que o site de outra pessoa não passa. Uma
**página hospedada** envia sua chave de continuidade em `X-Visitor-Key`, um cabeçalho personalizado
que apenas a própria origem desta implantação pode enviar. Um **socket bruto** não tem nada
para ditar e recebe 404.

Recusas carregam o mesmo `details.reason` que a
[rota do compositor](ml-services.md#dictation-in-chat): 400 `empty`,
`unsupported_type` ou `too_large`, 503 `not_configured`, `not_json`,
`provider_error` ou `timeout`. Diferente da rota do compositor, uma gravação comprimida cujo comprimento
não pode ser lido é recusada aqui, como `unsupported_type`
([abaixo](#what-it-costs-and-what-bounds-it)).
Qualquer coisa sobre o próprio embed — desconhecido, pausado, não em `server`,
uma origem que ele não permite — é 404. Depois que um widget é admitido, toda resposta
carrega sua origem em `Access-Control-Allow-Origin`, recusas incluídas;
caso contrário, um navegador oculta o motivo e uma gravação longa demais se
leria para o visitante como estar offline.

### Quanto custa, e o que o limita { #what-it-costs-and-what-bounds-it }

Uma transcrição está **fora de todo orçamento de modelo**: o orçamento do embed conta
as execuções, e não os ditados. O que limita o gasto de um estranho são dois limites de taxa
e o duração máxima de ditado da organização. Cada endereço pode enviar
`RATE_LIMIT_EMBED_DICTATION_PER_MINUTE` gravações por minuto (6 por padrão), e
também pode cada visitante de um widget `jwt`, pelo sujeito do token. Cada página ou
widget aceita `RATE_LIMIT_EMBED_DICTATION_PER_LINK_PER_MINUTE` por minuto (10 por
padrão) de todo mundo junto, por quantos endereços um script
rotacione.

O endereço é contado antes de o link ser procurado, então uma requisição recusada
gasta o minuto de seu próprio endereço. Os dez do link são gastos apenas depois que o visitante
é admitido, então um chamador sem um token `jwt` válido não pode esgotá-los para os
visitantes que têm um. Em uma página hospedada ou um widget público, todo mundo é
admitido, então qualquer um segurando o link ainda pode gastar seu minuto; isso não custa
nada à organização além daquelas dez gravações.

Enquanto o Redis da implantação não pode ser acessado, esses limites **não abrem**:
cada worker conta as mesmas cotas em sua própria memória até o Redis voltar.
O teto é então a cota vezes o número de workers da API, e não
teto nenhum. Os limites de início de uma chamada de voz se comportam do mesmo modo.

**O comprimento é medido antes de o provedor ser chamado**, e uma gravação
mais longa que `dictation_max_seconds` é recusada como `too_large`, com três
segundos de tolerância para a parada de uma vez por segundo do navegador. Por padrão, uma gravação é
PCM bruto e seu comprimento é seu tamanho — o servidor conta as amostras, então o
número não pode ser outra coisa senão verdadeiro. Onde a implantação aceita áudio
comprimido, o comprimento de uma gravação WebM, Ogg ou MP4 é lido de seu próprio cabeçalho — a
maior posição de grânulo de cada stream Ogg, o checksum de cada página inteira verificado,
somado quando streams são encadeados um depois do outro, as datas/horas dos blocos WebM, o
cabeçalho de filme, as tabelas de amostras ou os cabeçalhos de fragmento MP4 — e uma cujo
comprimento não pode ser lido é recusada como `unsupported_type`. Um teto de
bytes sozinho não serviria: Opus em uma taxa de bits baixa cabe horas nos bytes de uma
gravação de cinco minutos.

!!! danger "O pior caso para um link vazado ou público"

    O limite do link vezes o duração máxima de ditado: 10 gravações por minuto de até
    300 segundos cada são 50 minutos de áudio a cada minuto. A cerca de
    $0.006 por minuto, que é o preço de lista do `whisper-1`, isso é perto de $0.30 por
    minuto, $18 por hora, ou $430 por dia, cobrado na conta do provedor da organização.
    Baixe `dictation_max_seconds` ou o limite do link, pause o embed, ou
    mantenha-o em `browser` onde isso for demais.

    Com o padrão, PCM bruto, isso é exato: nenhum arquivo pode conter mais segundos
    do que seu tamanho diz. Onde a implantação aceita áudio comprimido, isso vale
    apenas para um arquivo cujo cabeçalho declara seu comprimento verdadeiro, como o de todo navegador
    faz. Um arquivo construído à mão para subdeclarar seu comprimento é limitado pelo teto de bytes
    em vez disso — `dictation_max_seconds` mais três segundos a 32.000 bytes por
    segundo — que áudio de baixa taxa de bits pode preencher com até cerca de quarenta vezes
    mais segundos. Esse é o risco que o administrador aceita ao ligá-lo.

Toda tentativa que chega ao provedor deixa um registro de uso com a superfície
(`hosted` ou `widget`) e o agente, e **nenhuma pessoa**: um visitante não é um
membro, e a chamada não é do publicador. O áudio nunca é armazenado.

**O aviso do microfone é do site do cliente.** O navegador pergunta em nome
da página na qual o widget roda, então um site que envia
`Permissions-Policy: microphone=()`, um `<iframe>` sem `allow="microphone"`,
ou HTTP simples o bloqueia. O widget diz isso sob sua caixa, em vez de falhar
silenciosamente.

## Chamadas de voz em um widget ou uma página hospedada { #voice-calls-on-a-widget-or-a-hosted-page }

Um widget e uma página hospedada têm cada um um toggle **Voice calls** (`voice_conversation`), desligado por padrão e separado do ditado. Com ele ligado,
visitantes podem ter uma [chamada de voz](voice.md) com o agente: a mesma chamada que um membro
faz de `/chat`, com os mesmos limites, executada sob o contexto do publicador e
registrada com a superfície `embed`.

**Ligá-lo é recusado** enquanto o agente não tem uma seção Voice publicada com a qual uma
chamada possa ser feita. Apenas o toggle é
verificado, então um embed cujo agente perde sua voz depois ainda pode ser editado.
Enquanto uma chamada não começaria, a configuração pública diz `voice_conversation: false`
e aos visitantes não é oferecida chamada; quando começaria, a configuração também diz qual
transporte a chamada usa (`voice_transport`).

**Em uma página hospedada**, um botão de chamada aparece no compositor, e a chamada
roda na própria [barra de chamada](console.md#voice-calls) do console: o estado, o tempo
contra o limite da chamada, a forma de onda, silenciar, push to talk e End, com legendas
dentro da mensagem sendo falada. Ela é cortada para o que um visitante precisa: nenhum controle de aprovação,
nenhuma contagem dos minutos da organização, e encerramentos e recusas nas
palavras de um visitante. Cada turno salvo entra na thread da página, então o visitante pode
continuar digitando; **Novo chat** desliga a chamada.

**No widget**, a chamada é um script separado, `voice.js`, buscado na primeira
vez em que um visitante abre o painel e apenas quando a configuração pública oferece chamadas, então
o script que todo visitante baixa permanece pequeno. Ele é servido em
`/api/v1/embed/{public_key}/voice.js` no contador do script do widget, e sua URL
carrega um hash do script, então uma cópia em cache nunca se combina com um widget mais novo.

A linha de entrada do widget se torna uma barra de chamada reduzida — um medidor de nível no destaque do widget,
o estado, o tempo contra o limite, Mute e End — sem
push-to-talk e sem cartão de aprovação. Legendas chegam na lista de mensagens e dão
lugar aos turnos salvos, e uma recusa, um limite ou uma linha ocupada aparece como uma linha
sob a barra. End, fechar o painel, sair da página ou uma conexão que
falha em se estabelecer encerra a chamada e libera o microfone, o áudio e a
conexão; uma conexão que cai no meio da chamada é tentada de novo uma vez, dentro de oito
segundos. O texto da chamada do widget é em inglês, como o resto dele.

**Uma chamada de widget é uma conversa própria.** O chat digitado do widget não mantém
chave de visitante — cada carregamento de página começa do zero — então os turnos de uma chamada são salvos
em uma conversa da chamada, e uma mensagem digitada depois dela inicia outra.
Na tela, eles compartilham uma lista; para o agente, o que foi dito na chamada não é
contexto para o que é digitado em seguida. A página hospedada tem uma chave de visitante, e ali
a chamada e a digitação são uma thread.

**Um visitante não pode aprovar nada.** Ferramentas que precisam de uma aprovação são deixadas fora
da chamada de um visitante por completo, então o agente nunca tem acesso a uma; ele diz
claramente quando não pode fazer algo ali. Uma chamada também recebe a nota de posicionamento
do embed e as variáveis declaradas da página, exatamente como uma mensagem digitada
recebe, então o agente se comporta do mesmo modo em ambas.

**A um visitante é dito apenas o que um visitante precisa.** Os toggles sob [o que o
visitante vê do trabalho](#what-the-visitor-sees-of-the-work) filtram os frames de uma chamada
como filtram respostas digitadas: sem *What the agent is doing*, a um visitante
não é dito que uma ferramenta executou, e sem *What each step returned*, um passo não
carrega com o que uma ferramenta foi chamada ou o que voltou. O limite que um visitante vê é
o da própria chamada, e uma recusa sobre a configuração, o preço ou o orçamento do operador diz
apenas que as chamadas não estão disponíveis agora. Pausar o embed, desligar suas chamadas ou apontá-lo
para outro agente encerra as chamadas nele dentro de um heartbeat. Os frames estão na [página da
API](api.md#voice-calls).

### O socket da chamada { #the-call-socket }

`/api/v1/embed/{public_key}/voice/ws` fala os mesmos frames que o
`/api/v1/ws/voice` do console ([API](api.md#voice-calls)). A admissão segue a superfície,
como a do socket de chat. Um **widget** é admitido por sua lista de permissões e, no modo
`jwt`, pelo token do cliente em `?token=`. Uma **página hospedada** é admitida pela
própria origem desta implantação e pela chave de continuidade em `?visitor=`, e a chamada
chega na thread que aquela chave detém, então uma chamada caída pode retomar ali. Um **socket
bruto** não tem de onde chamar.

O socket fecha com `4029` além de um limite de taxa e com `4003` para qualquer coisa
sobre o embed — desconhecido, pausado, um socket bruto, chamadas desligadas, uma origem
que ele não permite — sem dizer qual. Tudo depois da admissão é a recusa da própria
chamada, enviada como um frame `ended` com seu motivo.

### Quanto uma chamada custa a um link público { #what-a-call-costs-a-public-link }

Chamadas estão dentro dos orçamentos: cada uma é uma execução, medida nos orçamentos do agente e da
organização, e no máximo a chamada mais longa do agente. Além disso, um
link público tem limites próprios:

| Limite | Padrão | Contado |
|---|---|---|
| `RATE_LIMIT_EMBED_VOICE_PER_MINUTE` | 3 | Inícios de chamada por endereço, e por sujeito do token do visitante em um widget `jwt` |
| `RATE_LIMIT_EMBED_VOICE_PER_LINK_PER_MINUTE` | 6 | Inícios de chamada em uma página ou widget, de todo mundo junto |
| `VOICE_MAX_CALLS_PER_EMBED` | 3 | Chamadas abertas em um embed de uma vez; o próximo chamador é recusado como `line_busy` |

O `rate_limit_per_minute` do próprio embed conta **mensagens**, e não inícios de chamada, então
ele não limita chamadas. O endereço é contado antes de a chave ser procurada, então
um início recusado gasta o minuto de seu endereço; os inícios do link são gastos apenas
depois que o visitante é admitido. O limite por sujeito `jwt` é uma taxa de início, e não um teto
de chamadas abertas; as chamadas abertas são limitadas, com as de todo mundo, pelo do embed.

!!! danger "O pior caso para um link vazado"

    Três chamadas abertas de uma vez, cada uma no máximo a chamada mais longa do agente — 10
    minutos por padrão, 50 no máximo — gastam no máximo três minutos de chamada por minuto,
    na conta do provedor da organização. Os orçamentos do agente e da organização
    são o que o encerra: cada chamada é verificada contra o que resta antes de
    começar, e encerrada quando o orçamento acaba, execuções de membros incluídas. Dê ao
    agente um orçamento próprio, pause o embed, ou desligue suas chamadas se isso
    for demais.

---

## A API pública { #the-public-api }

Nenhum frontend, e nenhum navegador. Uma requisição, uma resposta:

```bash
curl -X POST https://your-api.example.com/api/v1/agents/AGENT_ID/run \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Summarise this week's refunds"}'
```

Ela passa pelo mesmo executor que toda outra superfície, então a execução é registrada,
o orçamento se aplica e o custo chega no mesmo painel — um chamador de API
não pode contornar a governança não usando a interface. Execuções são carimbadas `api`.

A resposta carrega `run_id`, `output`, `status` e quanto custou. Um `status` de
`awaiting_approval` com uma saída vazia significa que uma chamada de ferramenta está em espera: a execução está
na fila de aprovações, e ela continua quando alguém decide.

Limitado por chamador, e não por endereço — um escritório atrás de um NAT não é um
chamador — em `RATE_LIMIT_RUN_PER_MINUTE`.

## Outros agentes, por A2A { #a2a }

O agente de outro sistema pode enviar tarefas a um agente pelo
[protocolo Agent2Agent](https://a2a-protocol.org). Ele fica desligado para todo agente até que
alguém que pode publicá-lo ligue **Agent2Agent (A2A)** em sua aba **Disponibilidade**,
que mostra os dois endereços para dar ao outro lado:

- o **cartão do agente**, em `/api/v1/a2a/{agent_id}/.well-known/agent-card.json`,
  legível sem uma chave — o nome do agente, descrição, versão, sua única skill
  e como autenticar;
- o **endpoint** para tarefas, `POST /api/v1/a2a/{agent_id}`, JSON-RPC 2.0.

O chamador envia uma chave de API da organização, ou um token de acesso OAuth que esta implantação
emitiu, como um token bearer, e ele deve ter permissão para executar o agente: um que não tem
é recusado com HTTP `403`, ou `404` quando ele não pode ver o agente, já que o A2A
deixa a autorização para o transporte. `message/send` aceita apenas partes de texto, e
recusa uma mensagem com uma parte de dados ou arquivo com `-32005`, em vez de executá-la apenas
em seu texto.

`message/send` executa a versão publicada como uma execução comum carimbada `a2a`, então o orçamento, a
trava de aprovação, a trilha de auditoria e Atividade todos se aplicam. O id da tarefa é o id da execução
e seu `contextId` é a conversa sob a qual a execução se arquiva, então enviá-lo de novo
continua aquela conversa. Uma execução que para por uma aprovação responde
`input-required`; ela é decidida no console, e `tasks/get` lê onde ela
está desde então.

Uma tarefa é lida por quem a enviou, ou por alguém que pode ler toda
execução (`runs:view`); para qualquer outro, seu id é desconhecido. Uma mensagem informando um `taskId`
é recusada, em vez de executada ao lado da tarefa em espera: envie sem ele, no mesmo
`contextId`, para perguntar algo novo.

Respondido sincronicamente: `message/stream`, notificações push e `tasks/cancel` são
recusados por nome, e o cartão diz que transmissão não é oferecida. Um agente que não está
servido — desligado, não publicado, arquivado ou de outra organização — responde `404`, cartão
e endpoint igualmente.

---

## SMS { #sms }

### Configuração no terminal { #terminal-setup }

De `backend/`, registre seu número existente sem colocar seu Auth Token
em argumentos de shell:

```bash
uv run agenticos cmd channel-add-sms --name "SMS assistant" \
  --account-sid AC_REPLACE_WITH_YOUR_ACCOUNT_SID --from-number +15551234567 --org ORGANIZATION_UUID
uv run agenticos cmd channel-configure-sms-webhook --bot-id BOT_UUID --org ORGANIZATION_UUID
```

O primeiro comando pede o token privadamente (`--auth-token-file` também é
suportado), o sela no Vault e usa por padrão usuários vinculados e três requisições
por identidade por minuto. O segundo imprime a URL POST esperada sem uma
requisição ao provedor. Depois, `--inspect` lê as configurações do número; `--apply` verifica
a propriedade da conta/número e a capacidade SMS, então define apenas a URL e o método de
mensagem de entrada naquele número existente. Nenhum comando compra um número nem envia uma
mensagem. Requisições de atualização com aceitação não confirmada não são repetidas automaticamente.

A taxa de requisição não é um teto monetário. Defina restrições do provedor e revise
controles de cobrança da Twilio separadamente; orçamentos de modelo do agente não limitam cobranças da operadora.
Assinatura ao vivo, roteamento de proxy, entrega da operadora e testes pagos permanecem etapas separadas.

Um texto para um número Twilio chega a um agente do jeito que uma mensagem direta chega a um agente em qualquer outra
plataforma: pelo mesmo roteador, identidade vinculada, política de acesso e orçamentos (#2082).
Apenas o transporte é novo.

**Adicione o bot** em Channels → SMS (Twilio). Seu token é o SID da conta Twilio, o
token de autenticação e o número do qual ele envia, unidos com dois-pontos:
`ACxxxxxxxx:auth_token:+15551234567`. Um bot SMS é apenas webhook; depois de salvar, cole
a URL de webhook mostrada para ele na configuração de mensagem de entrada do número no console
Twilio. O endereço que a Twilio assina é construído a partir de `PUBLIC_BASE_URL`, então essa configuração precisa ser o endereço que a Twilio realmente chama: atrás de um proxy que o reescreve, todo texto é recusado.

**Quem está enviando texto.** Uma requisição é aceita apenas com uma assinatura Twilio válida — HMAC-SHA1
do endereço que a Twilio chamou e seus campos, sob o token de autenticação — e qualquer outra coisa é
um 403 antes de uma palavra dele ser lida. Uma assinatura válida prova que a requisição veio da Twilio.
Ela não prova quem é o remetente: o número é uma alegação, então uma pessoa age com suas
próprias permissões apenas depois de vincular aquele número à sua conta como qualquer outra
identidade de canal. O vínculo expira após `SMS_LINK_MAX_AGE_DAYS` (90 por padrão, `0` o mantém para sempre), porque um número pode ser reatribuído ou tomado; a pessoa vincula de novo.

**O que volta.** O webhook responde de uma vez e o agente responde pela API da Twilio
quando tem uma resposta. Uma resposta é texto simples — marcadores markdown são removidos e um link
é escrito por extenso — e é cortada em cerca de 1.500 caracteres com uma nota de que o resto está
no AgenticOS, então uma pergunta custa alguns segmentos, e não uma dúzia. SMS não pode transmitir, editar uma
mensagem ou pressionar um botão, então uma aprovação ou uma pergunta chega como linhas numeradas e é
respondida enviando o número por texto. Um número sozinho que referencia uma escolha
de um prompt enviado para aquele número é a resposta. Prompts esperando de uma vez nunca compartilham números — o segundo continua onde o primeiro parou, então 3 e 4 seguem 1 e 2 — e decidir um deixa o outro aberto. Um prompt fica aberto por um dia, então uma seleção múltipla aceita vários números; qualquer outro texto é uma mensagem comum. Números vão até 999 e então começam de novo em 1, pulando qualquer um ainda aberto e qualquer um entregue na última semana, então uma resposta a um texto antigo não pode decidir uma requisição mais nova, a menos que esteja mais de uma semana atrasada.

Arquivos MMS de entrada, inclusive mensagens sem texto, usam o pipeline comum de anexos de canal
depois das verificações de identidade e acesso. Até dez arquivos são lidos;
suas URLs de mídia devem nomear a conta Twilio do bot e a mensagem de entrada.
Downloads autenticados rejeitam redirecionamentos, param em `CHAT_MAX_UPLOAD_SIZE_MB` e
têm um prazo total de 30 segundos. O caminho compartilhado de upload valida tipo e
conteúdo e armazena cada arquivo aceito na conversa. Um número enviado com um
arquivo é uma mensagem, e não uma aprovação numerada.

Respostas de saída podem enviar arquivos de workspace explícitos e gráficos como MMS, inclusive
respostas apenas de mídia. A ferramenta comum de arquivo de canal ainda controla qual arquivo é
enviado e para onde. O adaptador recusa tipos não suportados, arquivos vazios, mais de dez
anexos, ou mais de 5 MB de texto e mídia combinados. Imagens JPEG/PNG/GIF podem usar
esse total; outros tipos aceitos, inclusive PDF e CSV, são limitados a 500 KB.
Suporte da operadora e do destino ainda se aplica; recusa do provedor permanece um erro.

MMS precisa de um `PUBLIC_BASE_URL` HTTPS publicamente acessível e Redis compartilhado. Apenas
cópias explicitamente entregues ao adaptador de saída são preparadas, cada uma sob uma credencial aleatória
de busca por 15 minutos. As requisições GET e HEAD da Twilio usam aquela credencial;
o armazenamento original de arquivos autenticado nunca é exposto. Sua fila de saída é
limitada a dez minutos, mais curta que a vida da cópia. Esses links não são
escritos no chat nem retornados ao modelo. A API aceitar uma mensagem significa que ela
foi submetida, e não que a operadora a entregou. Veja [mídia aceita e limites da Twilio](https://www.twilio.com/docs/messaging/guides/accepted-mime-types).

## E-mail { #email }

### Configuração no terminal e relay confiável { #terminal-setup-and-trusted-relay }

Configure primeiro um provedor de saída que entrega; o
[modelo SMTP de saída](assets/setup/email-bot.env.example) contém espaços reservados.
De `backend/`, crie o bot e sua nova configuração privada de relay:

```bash
uv run agenticos cmd channel-add-email --name "Email assistant" \
  --address agent@example.com --relay-config /private/path/relay.json --org ORGANIZATION_UUID
uv run agenticos cmd email-relay-send --config /private/path/relay.json --message received.json
```

O arquivo é criado exclusivamente com modo `0600`; ele detém a chave HMAC do relay,
enquanto o AgenticOS armazena sua cópia pelo Vault. Não faça commit do arquivo nem o coloque
na ponte compartilhada. Mantenha-o privado ao instalá-lo em seu próprio receptor de e-mail.
A criação recusa o provedor de e-mail `log` e usa por padrão identidades vinculadas.
Ele não consulta IMAP, configura credenciais SMTP, registra um domínio nem envia e-mail.

O comando de relay valida uma
[forma JSON de exemplo](assets/setup/email-relay-message.example.json) sem uma
requisição por padrão. Para uma mensagem real, derive a prova DMARC do receptor
confiável, mantenha seu Message-ID original e passe `--send` para assinar e submeter.
Não transforme o `pass` sintético do exemplo em um veredito de autenticação.
O receptor precisa de sua própria fila durável de repetição; preserve o Message-ID nas repetições.
Um webhook aceito não é confirmação da resposta do agente ou da entrega do e-mail.

Passe `auto_submitted`, `precedence` e `envelope_from` do receptor quando
disponíveis. Respondedores automáticos, mensagens em massa/lista/lixo e devoluções de envelope nulo são
ignorados antes do processamento de anexos; mensagens do próprio bot não são enfileiradas.
Respostas definem `Auto-Submitted: auto-replied` e `X-Auto-Response-Suppress: All`.
Relays existentes permanecem compatíveis, mas metadados de automação ausentes limitam a detecção.
Veja [RFC 3834](https://www.rfc-editor.org/rfc/rfc3834.html). Aceitação ao vivo de caixa de correio e SMTP
é adiada; este comando é um relay, e não um novo provedor de caixa de correio.

Um e-mail para um endereço chega a um agente do jeito que uma mensagem direta chega a um agente em qualquer outra plataforma:
pelo mesmo roteador, identidade vinculada, política de acesso e orçamentos (#2082). Apenas o transporte
é novo.

**Adicione o bot** em Channels → Email. Seu token é o endereço do qual o bot responde, por exemplo
`agent@mail.example.com`, e respostas saem pelo próprio provedor de e-mail da implantação, então
`EMAIL_PROVIDER` deve ser um que entrega — um bot no provedor `log` recusa responder, em vez de
fingir que respondeu. Um bot de e-mail é apenas webhook e precisa de um segredo: use Generate, então copie-o para o relay.

**O relay.** E-mail não é consultado. O que quer que o receba — um Cloudflare Email Worker, uma rota de entrada
Postmark ou Mailgun, um script em um servidor de e-mail — faz POST de um documento JSON por mensagem para a
URL mostrada para o bot depois de salvar:

```json
{"from": "ada@acme.com", "subject": "Invoice", "text": "Please send it",
 "sender_authentication": {"dmarc": "pass", "from": "ada@acme.com"},
 "message_id": "<1@acme>", "in_reply_to": "<0@acme>", "references": ["<0@acme>"],
 "attachments": [{"filename": "a.pdf", "content_type": "application/pdf",
                  "content_base64": "..."}]}
```

e o assina com dois cabeçalhos: `X-AgenticOS-Timestamp` (segundos unix) e `X-AgenticOS-Signature`,
`sha256=` mais o HMAC-SHA256 hexadecimal de `timestamp.body` sob o segredo. Uma requisição sem assinatura válida,
ou uma mais de cinco minutos fora, é um 403 antes de uma palavra dela ser lida, e um bot sem
segredo recusa tudo. O corpo é limitado a 25 MB, até dez anexos são lidos, e um id de mensagem
visto antes é ignorado, então a repetição de um relay executa o agente uma vez.

Anexos de entrada compartilham um limite de cache ao vivo de 64 MiB de dados codificados e 1.024 arquivos por bot. Cada entrega é armazenada atomicamente; esgotamento retorna 429 com Retry-After antes que qualquer arquivo ou thread seja armazenado em cache. Ler ou descartar arquivos libera sua capacidade imediatamente. Arquivos não lidos expiram após 15 minutos, e a próxima operação de cache recupera sua capacidade. Falhas de processamento também descartam anexos não usados. Respostas e prompts mantêm a thread de sua própria mensagem de entrada, mesmo quando outra mensagem chega entretanto.

O webhook confirma um job `process-email-delivery` antes de retornar 200. O job mantém o corpo validado da mensagem, inclusive anexos, então uma reinicialização da API ou um cache expirado não pode apagar trabalho aceito. A deduplicação por Message-ID confirma com aquele job; uma requisição revertida permanece repetível. Workers verificam novamente o bot e a organização, serializam entregas para o mesmo correspondente e registram tentativas que falharam em Admin → Sistema → Tarefas em segundo plano. Cargas de jobs terminados seguem `BACKGROUND_JOB_RETENTION_DAYS`; administradores da implantação podem inspecioná-las.

Webhooks de SMS e iMessage confirmam um job `process-channel-delivery` antes de reconhecer uma mensagem válida. A carga e o recibo de Message-ID compartilham uma transação de banco de dados, então reversão permite repetição e reinicializações da API preservam trabalho aceito. Workers verificam novamente a organização, plataforma e estado ativo do bot, então resolvem respostas numeradas contra prompts atuais; identidades SMS expiradas não podem aprovar requisições antigas. Cargas de entrega seguem a política de retenção de jobs em segundo plano e são visíveis para administradores da implantação.

**Quem está escrevendo.** A assinatura prova que o relay enviou a requisição, e não quem escreveu o e-mail: um
endereço é uma alegação. Uma pessoa age com suas próprias permissões apenas depois de vincular aquele endereço à
sua conta como qualquer outra identidade de canal. Toda mensagem deve incluir
`sender_authentication: {"dmarc": "pass", "from": "ada@acme.com"}`, atestando uma aprovação DMARC alinhada
para aquele endereço From exato do cabeçalho. O relay deve derivar esse veredito de seu servidor de e-mail receptor
confiável, nunca de cabeçalhos de autenticação fornecidos pelo remetente. Atestados ausentes, que falharam ou não correspondem
são ignorados antes da busca de conta, armazenamento de anexos ou processamento de aprovação. Relays existentes
devem adicionar esse campo antes de atualizar; uma assinatura HMAC sozinha não admite mais uma mensagem.

**O que volta.** O webhook responde de uma vez e o agente responde por e-mail como a resposta à
última mensagem do remetente: `Re:` e o mesmo assunto, com `In-Reply-To` e `References` definidos para que um cliente de e-mail
o arquive na thread, e quaisquer arquivos que o agente produziu anexados. Histórico citado sob uma resposta é
cortado antes de o agente lê-lo. Uma aprovação ou uma pergunta chega como linhas numeradas e é respondida
respondendo apenas com o número; os números se comportam como no SMS, e um prompt fica aberto por um dia.

`references` de entrada deve ser uma lista de strings sem CR ou LF; entradas mantidas não devem exceder 998 caracteres. Referências malformadas são ignoradas antes de processar a mensagem. Assuntos recolhidos são desdobrados antes que cabeçalhos de resposta sejam criados.


## Slack { #slack }

1. **api.slack.com/apps → Create New App → From scratch.** Nomeie-o e escolha o
   workspace.
2. **OAuth & Permissions → Bot Token Scopes → Add an OAuth Scope**, e adicione os
   catorze abaixo. *Install to Workspace* fica cinzento até que pelo menos um seja
   adicionado, que é pelo que um app em branco está esperando.
3. **Install App → Install to Workspace → Allow.** Copie o **Bot User OAuth
   Token** (`xoxb-…`).
4. **Event Subscriptions → Enable Events → Subscribe to bot events**, e adicione os
   cinco eventos abaixo.
5. Registre o bot: **Canais → Adicionar canal**, plataforma `slack`, cole
   o token do bot.
6. Escolha um transporte — Socket Mode não precisa de nada exposto e é a escolha certa
   em um laptop:
     - **Socket Mode.** *Basic Information → App-Level Tokens → Generate*, escopo
       `connections:write`; cole o token `xapp-` nas configurações do bot aqui.
       Nenhuma Request URL, nenhum segredo de assinatura.
     - **Events API.** Cole o segredo de assinatura de *Basic Information → App
       Credentials* nas configurações do bot **primeiro**, então defina a *Request
       URL* do Slack para `https://your-api.example.com/api/v1/slack/BOT_ID/events` — o
       id do bot está em sua linha em **Canais**.
7. **App Home → Messages Tab**: ative-a e marque *Allow users to send Slash
   commands and messages from the messages tab*. Sem isso, o Slack oculta a
   caixa de mensagem do bot e uma mensagem direta é impossível.
8. Publique o agente, então vincule-o: Builder → o agente → **Disponibilidade** → o
   bot, ou **Canais** → a linha do bot → **Bind agent**.
9. Convide o bot para um canal — `/invite @your-bot` — e mencione-o.

!!! tip "Ou cole um manifesto e pule os passos 2, 4, 6 e 7"

    **App Manifest** na navegação esquerda aceita toda a configuração de uma vez —
    escopos, eventos, Socket Mode e a aba de mensagens — o que é menos propenso a erros
    do que onze passagens por um seletor de escopos. Crie o app *a partir de um manifesto*,
    ou cole isto sobre o de um app existente:

    ```yaml
    display_information:
      name: Support Copilot
    features:
      bot_user:
        display_name: Support Copilot
        always_online: true
      app_home:
        messages_tab_enabled: true
        messages_tab_read_only_enabled: false
    oauth_config:
      scopes:
        bot:
          - chat:write
          - reactions:write
          - files:write
          - files:read
          - app_mentions:read
          - users:read
          - channels:read
          - groups:read
          - channels:history
          - groups:history
          - im:history
          - mpim:history
          - im:read
          - mpim:read
    settings:
      event_subscriptions:
        bot_events:
          - app_mention
          - message.channels
          - message.groups
          - message.im
          - message.mpim
      socket_mode_enabled: true
      token_rotation_enabled: false
    ```

    Para a Events API em vez disso, defina `socket_mode_enabled: false` e adicione
    `request_url` sob `event_subscriptions` — e leia o próximo aviso primeiro,
    porque o Slack valida aquela URL no momento em que o manifesto é salvo.

!!! danger "O segredo de assinatura entra antes da Request URL, e não depois"

    O Slack verifica uma nova Request URL postando um desafio assinado `url_verification`
    para ela, e aquele desafio toma o mesmo caminho que todo outro evento.
    Um bot sem segredo de assinatura responde **500 a todos eles**, então o Slack relata
    "Your request URL didn't respond with the correct challenge value" — o que
    parece um problema de rede e não é um.

!!! warning "Não opte pela rotação de token"

    *Advanced token security via token rotation*, no topo de **OAuth &
    Permissions**, faz o token `xoxb-` expirar. Esta implantação armazena um
    token de bot estático no cofre e não atualiza um, então o bot funciona e
    depois para. URLs de redirecionamento, PKCE, escopos de token de usuário, intervalos de IP e
    Enterprise-Managed Authorization naquela página também são todos não usados — não mexa neles.

### O app Slack, a partir de um manifesto { #the-slack-app-from-one-manifest }

Os passos acima constroem o app à mão. As configurações do bot aqui também oferecem **Copy
Slack app manifest**: no Slack, escolha *Create New App → From a manifest*, cole,
instale, e cole o token do bot e o segredo de assinatura de volta aqui. O manifesto
aponta toda requisição para esta implantação e liga o que faz do bot um
app, e não um bot:

- **O painel assistente.** A uma nova thread na visualização dividida de IA do Slack são oferecidos três
  prompts sugeridos, e a thread diz *is thinking…* enquanto o agente trabalha.
- **App Home.** A própria aba do bot referencia seu agente, diz quantas das execuções da pessoa
  esperam por uma aprovação, e vincula para o console e o Architect.
- **`/agent <question>`** pergunta ao agente onde foi digitado, e o atalho de mensagem
  **Ask the agent about this** pergunta sobre uma mensagem em sua própria thread.
  Ambos executam exatamente como uma menção: a mesma verificação de vínculo, limites e auditoria.
- **Botões** em aprovações e perguntas — veja
  [Aprovações e perguntas como botões](#approvals-and-questions-as-buttons).
- **Unfurls.** Um link do console para um dos agentes da organização mostra seu nome.

Um bot serve exatamente um agente, então não há seletor de agente em uma mensagem
direta; um segundo agente é um segundo bot.

O manifesto é **pronto para organização**, então um administrador do Enterprise Grid pode instalar
o app uma vez para todo workspace na organização; um workspace comum
o instala como antes. Cada resposta referencia o próprio workspace de quem perguntou, que é
o que o Slack precisa para transmiti-la sob o Grid.

### Em que direção a conexão roda { #which-way-the-connection-runs }

As configurações do bot perguntam **como o Slack tem acesso ao AgenticOS**:

- **Slack calls this deployment.** O Slack envia toda mensagem para o endereço público desta
  implantação, verificado com o segredo de assinatura. O manifesto
  referencia as URLs.
- **AgenticOS connects to Slack.** A implantação abre a conexão ela mesma
  (Socket Mode) com o token `xapp-` em nível de app, então ela não precisa de endereço público -
  a escolha para uma implantação atrás de um firewall ou nas instalações. O manifesto
  liga o Socket Mode e não referencia URL, já que nada responderia em uma.

O formulário pede apenas a credencial que a direção escolhida usa.

### Respostas que o Slack desenha ele mesmo { #answers-slack-draws-itself }

Os apps de IA do Slack desenham uma resposta enquanto ela é escrita, em vez de tê-la editada
no lugar. A resposta flui sob a pergunta, e cada coisa que o agente faz
no caminho — uma busca web, uma consulta de conhecimento, um cálculo — é uma linha que vai
de em andamento para feito ou falhou. Um passo que leu páginas web as vincula. As
configurações do bot mostram os passos como uma **linha do tempo**, ou como um **plano** encabeçado pela
pergunta, ou desligam a transmissão, o que volta a uma resposta editada uma vez por
segundo. A transmissão também volta por si só onde o Slack recusa iniciar uma.

Uma tabela Markdown na resposta é desenhada como uma tabela Slack, e um gráfico chega como
uma imagem, como sempre chegou. Também chega um [visual](reference/capabilities.md#visuals), desenhado pelo
navegador da implantação quando `VISUAL_RENDER_CDP_URL` referencia um. Se a resposta terminada não é o que foi transmitido — uma
barreira de proteção de saída redactou algo — a mensagem transmitida é reescrita por inteiro.

### Escopos e eventos { #scopes-and-events }

Catorze escopos de token de bot, cada um ganhando seu lugar por uma chamada que o adaptador faz:

| Escopo | O que precisa dele |
|---|---|
| `chat:write` | `chat.postMessage`, e `chat.update` para a resposta reescrita conforme é escrita |
| `reactions:write` | `reactions.add` para o reconhecimento 👀 padrão. Reinstale um app existente depois de adicionar este escopo. |
| `files:write` | `files.upload` — um gráfico ou um arquivo que o agente envia de volta |
| `files:read` | um anexo que alguém postou, buscado de `url_private_download` |
| `app_mentions:read` | ser nomeado em um canal |
| `channels:history`, `groups:history`, `im:history`, `mpim:history` | os eventos `message`, e `conversations.history` para a transcrição do canal |
| `channels:read`, `groups:read` | `conversations.info`, `.list` e `.members` — as consultas de canal que um agente pode chamar |
| `im:read`, `mpim:read` | `conversations.members` em uma mensagem direta. Fácil de deixar de fora e quieto quando você deixa: a verificação de vínculo é fail-closed (bloqueia na dúvida), então uma conversa na qual ninguém pôde ser confirmado **desaparece da lista de conversas**, em vez de dar erro |
| `users:read` | `users.info`, que transforma ids de membros em pessoas |
| `users:read.email` | `users.lookupByEmail`, que encontra um novo membro para [dar boas-vindas](#a-welcome-for-a-new-member). Um app Slack instalado antes de ele ser adicionado continua funcionando sem ele, e não dá boas-vindas a ninguém até ser reinstalado a partir do novo manifesto |

Cinco eventos de bot: `app_mention`, `message.channels`, `message.groups`,
`message.im`, `message.mpim`.

`message.channels` e `message.groups` entregam **toda** mensagem em todo
canal em que o bot está, e não apenas as que o referenciam — e isso é deliberado, então
assine ambos. O que decide se o bot fala é a regra abaixo, lida
do evento: o Slack substitui `<@U0123>` por uma menção real, então o adaptador
sabe quais mensagens foram endereçadas a ele e fica fora do resto. Manter a
conversa inteira chegando é o que um agente decidindo *por si mesmo* se uma
mensagem merece uma resposta precisará; uma assinatura restringida para `app_mention`
não pode ser ampliada depois do fato sem todo operador editar seu app Slack.

| Onde | Quando ele responde |
|---|---|
| **Uma mensagem direta** | Sempre. Não há mais ninguém na sala, então exigir uma menção seria pedir a alguém que endereçasse o único participante |
| **Uma mensagem direta em grupo** | Apenas quando nomeado. Várias pessoas a compartilham, então é uma sala, e não uma conversa com uma pessoa |
| **Um canal** | Apenas quando nomeado — `@the-bot`, ou `@agent-slug` para o agente atrás dele |

Uma menção em qualquer lugar da mensagem conta, e não apenas no início. Um handle digitado
sem deixar o Slack resolvê-lo permanece texto simples e não é uma menção — a
plataforma não entregou nenhuma — e `@channel`, `@all`, `@here` e `@everyone` endereçam
a sala, e não um agente.

**Uma mensagem com um arquivo anexado é uma mensagem.** O Slack marca uma com
`subtype: file_share`, e tanto o arquivo quanto a legenda enviada com ele chegam ao
agente — uma imagem com *"o que você vê?"* sob ela é um turno, e não dois. O que
permanece recusado é a plataforma descrevendo o canal, e não alguém
falando nele: uma edição, uma exclusão, uma entrada, uma mudança de tópico, e qualquer coisa que o bot
ele mesmo postou.

O bot vê o com que o app foi instalado e nada além disso. Adicionar um
escopo depois significa reinstalar o app, o que emite um novo token `xoxb-` — cole
aquele também, ou o bot mantém o acesso que tinha.

!!! info "Um bot que não responde nada: o que é relatado, e o que não é"

    A conexão é. Um bot de polling cujo fluxo não abriu, ou continua
    falhando, carrega um selo **Not connected** em sua linha em **Canais**,
    com o motivo nele — o supervisor sabe, e até #1351 ele escrevia isso
    no log do contêiner e em nenhum outro lugar.

    O resto ainda é silencioso, e esta é a ordem para verificá-lo: nenhum agente
    vinculado ao bot, ou seu vínculo pausado (a linha diz qual), um escopo ou assinatura de evento ausente, então um `BOT_ID` errado na Request URL. Esse
    último não pode se relatar: a rota de eventos responde **200 e não faz
    nada** para um id de bot que não encontra, de propósito, porque um sondador deve
    aprender apenas que o endpoint existe — que a URL já disse.

Funciona em canais e em DMs. Uma mensagem de uma conta vinculada executa como aquela
pessoa — nunca como o bot; uma de uma conta que ninguém vinculou executa sob o
vínculo, e apenas em um canal. Uma mensagem direta pede a conta primeiro, exceto em uma
[linha pública do WhatsApp](#whatsapp-public-line).

Uma conta vinculada cujo membro deixou a organização, ou cuja conta foi
desativada, é tratada como não vinculada: recusada em uma mensagem direta, executada sob
o vínculo em um canal. O desligamento não limpa nem a linha de vínculo nem o
vínculo da conta de chat, então o papel é lido apenas de um vínculo que ainda pode
entrar.

### Uma conversa por thread { #one-conversation-per-thread }

**A unidade é a thread, e isso agora inclui uma mensagem direta.** Envie ao bot
uma mensagem e ele responde em uma thread enraizada na sua; aquela thread é uma
conversa e mantém seu contexto enquanto as pessoas responderem nela. Responda
dentro de uma thread que já existe e ele entra naquela.

Então duas pessoas perguntando coisas diferentes no mesmo canal recebem duas conversas,
e nenhuma lê o contexto da outra — e uma pessoa perguntando sobre duas
coisas diferentes em uma DM recebe duas, pelo mesmo motivo.

!!! warning "Continuar uma conversa significa responder em sua thread"

    Uma nova mensagem digitada no fundo de um chat é uma **nova** conversa, sem
    memória da última. Essa é a troca, e é deliberada: um chat
    associado a si mesmo nunca vira, então ele passa da janela de contexto em
    dias e cada turno paga por todo o histórico atrás dele. Uma thread por
    pergunta é um contexto por tópico, em vez de uma longa transcrição que alguém tem
    de cortar.

    Uma DM costumava se associar ao chat. Conversas de antes não são migradas —
    elas param de ser acessadas, e nada nelas é perdido.

!!! info "Isto estava errado até recentemente"

    Uma menção no topo de um canal costumava ser associada ao canal, enquanto
    a thread que a resposta abria era associada à thread. Elas eram duas
    conversas, então o agente respondia a uma pergunta e então, uma mensagem depois
    na thread que ele tinha acabado de criar, não tinha memória dela — e toda
    menção não relacionada naquele canal se acumulava em uma conversa, além disso.

    Agora a thread que uma resposta *abrirá* é aquilo a que a primeira mensagem se associa, então
    ambas as metades concordam. Conversas de antes da correção não são migradas; elas
    simplesmente param de ser acessadas, e nada nelas é perdido.

## Telegram { #telegram }

1. Crie um bot com @BotFather, copie o token.
2. **Canais → Adicionar canal**, plataforma `telegram`.
3. Registre o webhook a partir da interface, ou execute polling em desenvolvimento — nenhuma URL pública
   necessária.

Para registrar a partir de um terminal, omita `--token`: o comando o pede sem
ecoar a entrada ou colocá-la no histórico do shell. Use `--org <organization-id>`
quando a implantação tem várias organizações.

```bash
uv run agenticos cmd channel-add-bot --platform telegram --name "Support" --mode jwt_linked
```

Para automação, use `--token-file /run/secrets/telegram-token` ou `--token-file -`
para ler de stdin. O arquivo UTF-8 deve conter um token de 10–500 caracteres,
com uma quebra de linha final opcional. Restrinja o acesso ao arquivo ao operador da implantação.
Não combine `--token-file` com `--token`. Chamadas existentes com `--token` ainda funcionam,
mas uma credencial literal pode permanecer no histórico do shell e nos argumentos do processo.
O registro sozinho não vincula um agente; vincule um agente publicado antes de testar.
Essas opções de entrada de token também funcionam para as outras plataformas de bot.

Registrar o webhook é o que entrega ao Telegram o segredo do bot, e **um bot sem
segredo recusa toda chamada de webhook**, em vez de confiar nela. Então um bot mudado
de polling para modo webhook precisa ter seu webhook registrado antes de
responder qualquer coisa: o segredo é emitido quando o modo muda, e o Telegram só
o aprende quando o webhook é registrado.

O bot define seu menu de comandos — `/agents` diz qual agente responde e o que ele
faz, ao lado de `/new`, `/link` e `/help` — mostra *typing…* enquanto trabalha e
referencia o passo em que está, envia respostas como HTML do Telegram convertido do
Markdown do agente, para que blocos de código e links sobrevivam, e responde ao tópico de um grupo de fórum
naquele tópico.

Uma resposta transmitida é formatada do mesmo modo depois que está
terminada. Itens de lista começam com `•`, e uma lista de tarefas mostra ☐ e ☒. Uma resposta
mais longa que os 4096 caracteres do Telegram chega como várias mensagens, e um bloco de código
cortado entre duas delas é fechado e aberto de novo.

## Mattermost { #mattermost }

Em **Canais → Adicionar canal → Mattermost**, escolha **Manual setup** para usar um
bot existente, ou **Use plugin** para o caminho de instalação guiada. Depois de conectar
no Mattermost, **Refresh channels** recarrega as listas de canais e vínculos de agente.

### Instale o plugin de configuração { #install-the-setup-plugin }

Baixe o [pacote de versão pronto e somas de verificação](https://github.com/vstorm-co/agenticos-mattermost/releases/latest), ou construa a partir do código-fonte.

O [plugin de servidor Mattermost](https://github.com/vstorm-co/agenticos-mattermost)
cria o bot local e o pareia com um agente em sua própria instância AgenticOS.
Construa seu pacote Linux amd64/arm64, envie-o no Gerenciamento de Plugins do Mattermost,
e defina a URL HTTPS do AgenticOS, o ID da organização e o ID do agente publicado.
Execute `/agenticos connect` como um administrador de sistema Mattermost no canal da equipe alvo.
Seu diálogo privado usa um token de acesso AgenticOS de curta duração uma vez; o
plugin não salva aquele token. A configuração exige `channels:manage` e permissão
para publicar o agente. Credenciais do bot vão diretamente para o Vault da sua instância.

`/agenticos invite` adiciona o bot a outra equipe/canal selecionado.
`/agenticos disconnect` revoga seu token de bot e remove o canal AgenticOS;
desativar o plugin sozinho não revoga o acesso. `/agenticos status` relata o
estado de registro, e não a saúde ao vivo do agente. Cada pessoa ainda deve vincular sua própria
identidade AgenticOS. Nenhum registro de app AgenticOS Bridge ou provedor é exigido.
O primeiro pacote tem testes automatizados locais; testes de aceitação ao vivo no Mattermost
ainda estão pendentes. O README do plugin descreve instalação, limpeza e recuperação.

### Configuração manual { #manual-setup }

O Mattermost é auto-hospedado, então um bot carrega **a URL do seu servidor**, além de seu
token — não há api.mattermost.com para o qual voltar. Registrar um sem
ela é recusado, em vez de aceito e descoberto depois: um bot que não conhece
seu servidor não pode responder, não pode abrir seu fluxo de eventos e não pode buscar um arquivo
que alguém anexou.

Dois modos de entrar; escolha conforme seu Mattermost pode ter acesso a esta implantação.

**Fluxo de eventos (nada exposto).** A escolha certa atrás de uma VPN.

1. No Mattermost, *Integrations → Bot Accounts → Add Bot Account*. Copie o
   token que ele mostra uma vez — esse é o **token do bot**.
2. Registre-o: **Canais → Adicionar canal**, plataforma `mattermost`, cole
   o token, e defina **Server URL** para seu Mattermost, por ex.
   `https://mattermost.acme.internal` ou `http://mattermost:8065` dentro do compose.
   Deixe o token de webhook vazio.
3. Adicione o bot à **equipe**, o que *Integrations → Bot Accounts* não faz:
   *System Console → User Management → Users*, encontre-o, **Manage Teams**, adicione a
   equipe — ou `mmctl team users add <team> <bot>`. Até então, um canal recusa
   admiti-lo, dizendo que ele "is not a part of this team".
4. Convide o bot para um canal. A implantação abre um WebSocket autenticado
   para seu servidor e todo evento `posted` chega nele.

**Toda** postagem, que é a coisa a saber sobre este transporte: o socket não é
uma assinatura de mensagens destinadas ao bot, ele é o canal. Então a regra é a
que um colega segue — e ela pertence ao bot, e não a um modo de
acessá-lo, então o webhook de saída abaixo obedece à mesma tabela:

| Onde | Quando ele responde |
|---|---|
| **Uma mensagem direta** | Sempre. Não há mais ninguém na sala, então exigir uma menção seria pedir a alguém que endereçasse o único participante |
| **Um canal** | Apenas quando ele é nomeado — `@the-bot`, ou `@agent-slug` para um dos agentes expostos nele |

*Como* ele sabe que foi nomeado é do transporte, porque as duas cargas dizem
coisas diferentes:

| Transporte | O que ele lê |
|---|---|
| **Fluxo de eventos** | A própria lista de menções do Mattermost em cada evento `posted`, contra a conta que o bot resolve uma vez por sessão |
| **Webhook de saída** | A `trigger_word` na qual a integração disparou. O corpo não carrega lista de menções, então `@the-bot` não pode ser lido aqui — defina a palavra-gatilho para o handle do bot se é assim que as pessoas devem acessá-lo |

Um `@agent-slug` não precisa de nenhum e funciona em ambos: ele é lido do texto,
porque um slug é um nome *neste* produto e, assim, nunca está em uma lista de menções.

O fluxo lê a lista, em vez de corresponder texto, pelo mesmo motivo: `@ada` é
alguém cujo nome de exibição o bot não pode resolver, e um bot chamado `bot` não deve
responder à palavra "robot". Um handle que se revela não nomear nem o bot nem
um de seus agentes é respondido em uma mensagem direta e ignorado em um canal,
porque ali era o colega de alguém.

**`@channel`, `@all`, `@here` e `@everyone` endereçam a sala, e não um agente.**
Eles têm a forma de um slug, e uma menção para todo o canal coloca todo membro do
canal — o bot incluído — na própria lista de menções da plataforma, então um anúncio
se lia como uma mensagem informando um agente que ninguém tem. Aqueles quatro handles nunca são uma
menção aqui, e um agente nomeado após um deles recebe `-agent` no fim de seu handle, para
que ele permaneça acessível.

Se a própria conta do bot não pode ser resolvida, o fluxo responde tudo, como
fazia antes de esta regra existir: ficar quieto em um servidor que não diria quem nós
somos é a pior das duas falhas. O webhook não tem tal alternativa e não
precisa de uma — uma integração sem palavra-gatilho é um filtro de canal, e um
filtro de canal não diz nada sobre para quem uma postagem era.

**Webhook de saída.** Para um Mattermost que pode ter acesso a esta API.

1. Crie a conta do bot e registre-a exatamente como acima.
2. *System Console → Integrations → Outgoing Webhooks → Add*, com a URL de callback
   `https://your-api.example.com/api/v1/mattermost/BOT_ID/webhook` — o id do bot
   está na linha depois que ele é registrado, e `channel-webhook-register` imprime
   a URL inteira. Suas **palavras-gatilho** são o que endereça o bot neste
   transporte, conforme a tabela acima; deixe-as vazias e apenas um `@agent-slug`
   chega a ele em um canal.
3. O Mattermost mostra um **token** quando o webhook é salvo. Cole aquele no
   campo **Webhook token** do bot aqui.

O token é a única coisa que as pessoas erram duas vezes, então vale a pena ser exato:
**o Mattermost o gera, e você o cola no AgenticOS** — a direção oposta
do Telegram, onde esta implantação gera o segredo e o entrega
quando o webhook é registrado. Nada é gerado localmente para o Mattermost,
porque um valor gerado localmente é um que o Mattermost nunca enviará.

O Mattermost não assina corpos de webhook do jeito que o Slack faz — o token na
carga é toda a verificação — então **um bot sem token de webhook recusa toda
chamada**, em vez de confiar nela. A linha do bot diz isso com um selo.

Qualquer modo pode ser feito a partir da linha de comando, que é o único modo em uma
implantação sem um navegador apontado para ela:

```bash
uv run agenticos cmd channel-add-bot \
    --platform mattermost --name "Ops" --token <bot-token> \
    --org <organization-id> \
    --api-base-url https://mattermost.acme.internal \
    --webhook-secret <token-from-mattermost>   # omit for the event stream

uv run agenticos cmd channel-test-message --bot-id <uuid> --chat-id <channel-id>
```

**O que uma URL de servidor pode ser.** Esquema e forma são verificados — http ou https, um
host, sem `user:pass@` — e um endereço privado ou de loopback é deliberadamente
permitido, porque um Mattermost auto-hospedado atrás de uma VPN é a implantação para a qual isto
existe. Endereços de metadados de instância são a exceção e são recusados. A
fronteira que realmente vale é a permissão para gerenciar bots de canal, e não esta
verificação.

**Um token fica com seu servidor.** Mover um bot auto-hospedado — Mattermost, Matrix
ou iMessage — para outro host precisa de seu token de novo no mesmo salvamento; um novo caminho
no mesmo host o mantém.

Aprovações e perguntas chegam como botões. O Mattermost chama cada botão de volta em
`https://your-api.example.com/api/v1/mattermost/BOT_ID/actions`, então o
servidor Mattermost precisa ter acesso à API; em uma rede privada, adicione o host da API
a *System Console → Developer → Allow untrusted internal connections to*.

### `/agent` no Mattermost { #agent-in-mattermost }

Um comando slash pergunta ao agente onde foi digitado, como o `/agent` do Slack faz. No
Mattermost, *Integrations → Slash Commands → Add Slash Command*: palavra-gatilho
`agent`, método `POST`, e a URL de requisição que as configurações do bot mostram. O Mattermost
então mostra um token; cole-o no **Slash command token** do bot. Toda
requisição o carrega, e um bot sem um recusa todas elas.

## Microsoft Teams { #microsoft-teams }

Um bot Teams é um recurso **Azure Bot**, criado **single-tenant** em seu tenant Entra
— a Microsoft parou de criar recursos de bot multi-tenant em julho de 2025 — e
acessado pelo próprio protocolo do Bot Connector, e não por um SDK (#1985).

1. No portal Azure, crie um **Azure Bot**, tipo *Single Tenant*. Em
   *Configuration*, copie o **Microsoft App ID** e o tenant, e em *Certificates & secrets* do registro do app, crie um **segredo de cliente**.
2. Registre-o: **Canais → Adicionar canal**, plataforma `teams`, com o segredo como
   o token e os IDs de app e tenant ao lado dele.
3. Cole o **endpoint de mensagens** que as configurações do bot mostram na configuração do Azure Bot, e ligue seu canal **Microsoft Teams**.
4. **Baixe o pacote do app** das configurações do bot — o manifesto e seus dois
   ícones, construídos para este bot — e envie-o para o catálogo de apps Teams do seu tenant.
   Adicione o app a um chat pessoal, um chat em grupo ou uma equipe.

**Toda atividade é verificada antes de ser lida.** O Connector assina cada uma
com um JWT: sua assinatura é verificada contra as chaves que o emissor publica, o
emissor deve ser o Bot Framework ou seu próprio tenant, a audiência deve ser o
ID de app deste bot, ele não deve ter expirado, e o serviço que ele referencia deve ser o
da própria atividade. Uma requisição que falha em qualquer um destes é um 401. O bot é
single-tenant, então uma atividade de outro tenant também é recusada, e o
token do bot só é enviado para um endereço do Bot Connector.

| Onde | Quando ele responde |
|---|---|
| Um chat pessoal | Toda mensagem. O chat é uma conversa |
| Um chat em grupo | Quando ele é @mencionado |
| Um canal | Quando ele é @mencionado, na thread em que foi perguntado — cada thread sua própria conversa |

**Quem está falando** é o ID de objeto Entra do membro, que é o mesmo em todo
chat do tenant. Onde esta implantação conecta pessoas com Entra no mesmo
tenant, uma conta Teams não vinculada é vinculada ao membro que entra com o
endereço que a lista do Teams lhe dá, sem link para clicar; em qualquer outro lugar, o fluxo de vínculo
se aplica como em toda plataforma, e `require_link` decide como lá.
Uma conta que seu proprietário desvinculou permanece não vinculada até que ele a vincule ele mesmo.
Membros com um segundo fator próprio usam o fluxo de vínculo, e também todo
mundo quando todo login precisa de um (a política MFA ou
`OIDC_REQUIRED_ACR_VALUES`).

**Aprovações e perguntas são Adaptive Cards.** Um pressionamento é decidido como o membro
que o pressionou, e o cartão é substituído pelo que foi escolhido. Um arquivo que o agente
envia chega a um chat pessoal pelo cartão de consentimento do Teams; em um chat em grupo ou um
canal, a resposta o referencia em vez disso, porque o Teams não aceita um arquivo de um
bot ali. Um gráfico é desenhado na mensagem.

**Uma rotina pode postar sua resposta no Teams.** Cada conversa em que o bot está é
lembrada. Em **Also post the answer to Teams**, uma rotina referencia um canal de equipe
em que o próprio bot de seu agente está, ou um chat em grupo em que aquele bot está e o Teams lista você.
A resposta de cada disparo é então postada ali pelo bot como uma nova mensagem, sob o
nome da rotina, sem ninguém mencioná-lo. Um chat pessoal nunca é oferecido — ele
é de alguém.

Um chat em grupo é privado para as pessoas nele, então estas regras se aplicam:

- Apenas o criador da rotina pode escolher um chat em grupo, e apenas um em que o Teams
  lista sua conta vinculada.
- Se outra pessoa mudar qualquer coisa além de se a rotina está pausada, como
  sua mensagem, nome ou agendamento, a postagem para.
- O Teams é perguntado de novo antes de cada postagem. Se o criador deixou o chat ou
  desvinculou sua conta, ou o Teams não responde, nada é postado.

O registro de execução mantém toda resposta de qualquer modo. Para manter sua própria memória e conexões
fora de um chat compartilhado, desligue **Run as me**: a rotina então executa como o agente,
apenas com o próprio acesso do agente.

## Google Chat { #google-chat }

Registre um app Chat independente em um projeto Google Cloud com uma conta Google Workspace.
Escolha a configuração para apps Chat que não são complementos do Google Workspace.

1. No console Google Cloud, escolha ou crie um projeto, ative a **Google
   Chat API**, e crie uma **conta de serviço** nele. Adicione uma **chave JSON** à
   conta de serviço e baixe-a.
2. Registre o bot: **Canais → Adicionar canal**, plataforma **Google Chat**, e
   cole a chave baixada como a **chave da conta de serviço**. Apenas o endereço da conta e a chave privada são mantidos, selados no cofre.
3. Na **Configuration** da Chat API, dê ao app um nome e um avatar, escolha
   **HTTP endpoint URL** como a conexão, e cole a **HTTP endpoint URL**
   que as configurações do bot mostram. Defina **Authentication Audience** para **HTTP endpoint
   URL** também. Em *Visibility*, escolha quem em seu domínio pode adicionar o app.
4. Publique o agente e vincule-o ao bot em **Canais → Bind agent** ou na aba
   **Disponibilidade** do agente. Adicione o app Chat a um espaço ou abra uma mensagem
   direta com ele.

**Todo evento é verificado antes de ser lido.** O Google assina cada um com um
token de ID OpenID Connect: sua assinatura é verificada contra as chaves que o Google
publica, o emissor deve ser o Google, a audiência deve ser a própria URL de endpoint deste bot,
ele não deve ter expirado, e deve ter sido emitido para a própria conta de serviço do Chat
(`chat@system.gserviceaccount.com`). Uma requisição que falha em
qualquer um destes é um 401, antes que um campo do corpo seja usado. A audiência *Project number*
assina de modo diferente e não é aceita, então a audiência deve ser a
URL do endpoint.

Use o endpoint HTTPS público mostrado nas configurações do bot. Sua origem vem de
`PUBLIC_BASE_URL`. Mantenha aquele endpoint dedicado a este app. Se ele mudar,
atualize a URL no Google Cloud para que o webhook e a audiência do token ainda concordem.

Mensagens comuns são enfileiradas para o agente, e a resposta é postada pela
Chat API como a conta de serviço. Execuções podem continuar além da janela de resposta síncrona de 30 segundos do Chat.

| Onde | Quando ele responde |
|---|---|
| Uma mensagem direta | Toda mensagem. O chat é uma conversa |
| Um espaço com threads | Quando ele é @mencionado ou seu comando slash é usado, na thread em que foi perguntado — cada thread sua própria conversa |
| Um espaço sem threads | Quando ele é @mencionado ou seu comando slash é usado. O espaço é uma conversa |

Tópicos em um espaço agrupado mais antigo também têm conversas separadas. Uma resposta para
uma thread que não está mais disponível permanece no console.

**Quem está falando** é o ID de usuário Chat do remetente. Para usar o bot como um
membro AgenticOS, envie `/link` em uma mensagem direta e confirme no console
usando sua própria conta. Isso também se aplica quando você entra no AgenticOS com o Google.

**Aprovações e perguntas são cartões.** Um pressionamento é decidido como o membro que
o pressionou, e o cartão é substituído pelo que foi escolhido. Respostas são transmitidas
para uma mensagem que é reescrita conforme o agente escreve, e uma resposta mais longa
que uma mensagem continua na próxima.

**O que um app Chat não pode fazer.** A Chat API aceita um arquivo de um app apenas com as
credenciais de uma pessoa, nunca as do próprio app, então um arquivo ou gráfico que o agente faz é
nomeado na resposta, em vez de anexado; ele está no console. Reações precisam das
credenciais de uma pessoa também, então um bot Google Chat não reconhece uma mensagem
com uma. Um arquivo que alguém envia para uma mensagem ao bot é lido; um arquivo
compartilhado do Drive não é, porque o app não tem acesso ao Drive da pessoa.

Uma rotina configurada a partir de uma mensagem direta com o bot posta suas respostas de volta naquela
mensagem direta, como nas outras plataformas de chat
([Respostas de rotina em um chat privado](#routine-answers-in-a-private-chat)).

## Discord { #discord }

Um bot Discord é uma aplicação no Portal de Desenvolvedores do Discord, falada pelo
próprio Gateway e API REST do Discord, sem biblioteca entre eles (#2079). Mensagens,
comandos slash e pressionamentos de botão todos chegam pela única conexão Gateway do bot,
então **uma implantação não precisa de endereço público para o Discord**, e um
bot Discord não tem modo webhook.

1. No [Portal de Desenvolvedores](https://discord.com/developers/applications), crie
   uma aplicação. Em **Bot**, redefina e copie o **token**, e ligue
   **Message Content Intent**. Sem isso, o Discord recusa a conexão, e a
   linha do bot diz qual toggle ligar. Em **Installation**, defina **Install
   Link** para *None*, então desligue **Public Bot** em **Bot**. Qualquer um pode adicionar
   um bot público ao seu próprio servidor, então o bot
   recusa conectar enquanto ele é público. Um tornado público enquanto conectado para
   na próxima vez em que é adicionado a um servidor.
2. Em **OAuth2 → URL Generator**, marque os escopos `bot` e `applications.commands`
   e as permissões **View Channels**, **Send Messages**, **Send
   Messages in Threads**, **Create Public Threads**, **Read Message History** e
   **Attach Files**, então abra a URL para adicionar o bot a um servidor. Sem
   **Attach Files**, um arquivo ou gráfico que o agente envia é recusado, e o texto
   postado com ele também é perdido.
3. Registre-o: **Canais → Adicionar canal**, plataforma `discord`, com o token.

**Aprove servidores explicitamente.** No formulário de adicionar/editar bot, insira **Approved Discord server IDs**. Ative o Modo de Desenvolvedor do Discord, copie o ID de cada servidor e separe IDs com vírgulas ou espaços. Para a CLI, passe `--discord-guild 123456789012345678` para `channel-add-bot`; repita a opção para vários servidores. Uma lista vazia permite apenas DMs. Instalações anunciadas por READY não são aprovações, e remoção/re-adição não pode contornar a lista.

`/ask` reconhece privadamente antes de consultas de canal ou admissão no banco de dados. Apenas a pergunta de um remetente admitido é postada publicamente; recusas e convites de vínculo de conta permanecem privados. Convites de vínculo consomem o limite de taxa do remetente. A aprovação de servidor escolhe locais; `jwt_linked` ou `require_link` ainda controla se uma conta da organização é exigida. Acesso do console a uma transcrição armazenada exige tanto **View Channel** quanto **Read Message History**, mais vínculo para uma thread privada.

O bot registra seus comandos quando conecta: `/ask`, `/agents`, `/new`,
`/link`, `/unlink` e `/help`, e **Ask the agent** em *Apps* em qualquer mensagem.
O Discord pode levar um tempo para mostrar novos comandos em todo servidor.

| Onde | Quando ele responde |
|---|---|
| Uma mensagem direta | Toda mensagem. A mensagem direta é uma conversa, e `/new` a reinicia |
| Um canal de servidor | Quando ele é @mencionado ou uma mensagem responde a ele. A resposta abre uma thread na pergunta, e a thread é a conversa |
| Uma thread que o bot abriu | Toda mensagem nela |
| `/ask` | Em qualquer lugar: a pergunta, até 2.000 caracteres, é postada e a resposta é encadeada sob ela |
| *Apps → Ask the agent* | Em qualquer mensagem: o agente é perguntado sobre aquela mensagem, em uma thread nela |

`/agents`, `/link` e os outros comandos respondem privadamente, a quem os executou.
`/new` reinicia a conversa de uma thread; em um canal de servidor, onde toda
menção já inicia uma nova, ele diz isso em vez disso.
Em um canal onde o bot não pode abrir threads, a resposta é uma resposta à
pergunta em vez disso, e responder à resposta continua aquela conversa.

**A resposta é escrita no lugar.** O bot posta uma mensagem e a edita conforme a
resposta flui, passando de 2.000 caracteres para mensagens adicionais. Apenas texto que as
barreiras de proteção já triaram é escrito, então um segredo redactado nunca é mostrado,
nem por um momento. Nada que o bot posta pode notificar ninguém: `@everyone` e menções de papel
em uma resposta permanecem texto simples.

**Aprovações e perguntas são botões**, ou seleções para uma pergunta com mais de
25 opções. Polegares vão sob toda resposta, e um polegar para baixo abre um formulário Discord
perguntando o que estava errado. O Discord não tem reação na pergunta.

**Quem está falando** é o ID de usuário Discord, vinculado a um membro com `/link` como em
toda plataforma. Uma conversa de um canal de servidor é mostrada no console para
aqueles que ainda podem ver aquele canal, pelos papéis do servidor e pelas sobrescritas de permissão do canal,
que é o que estar em um canal significa no Discord. Uma
thread privada é apenas por convite, então é uma sala própria: uma conversa dela
é mostrada apenas para aqueles ainda naquela thread, e as notas que o agente mantém
ali não são compartilhadas com o canal.

**Uma thread para a qual o bot é trazido no meio é lida primeiro.** As últimas mensagens
nela, com quem as escreveu e quando, e os arquivos que as pessoas postaram ali, chegam ao
agente antes de ele responder, como no Slack e Mattermost; arquivos que o bot postou ele mesmo
são deixados fora. Ele precisa de **Read Message History**, e `read_channel_history` lê
uma thread ou um canal do mesmo modo onde o vínculo permite.

### Os papéis de um servidor como grupos { #discord-roles }

Um administrador pode mapear um papel em um dos servidores do bot para um grupo da
organização (#2569). Abra **Canais**, então a ação **Discord roles** na linha do bot.
O servidor e o papel são escolhidos do que o próprio bot lê do Discord,
então `@everyone` e os papéis que o Discord gerencia para um bot não são oferecidos. Mapear um
exige `members:manage`, e as rotas exigem `channels:manage` também.

Um membro vinculado que detém o papel é colocado no grupo antes de cada mensagem que ele
envia para qualquer um dos bots Discord da organização, e de novo pelo job `sync-discord-roles`
a cada 15 minutos. Ele deixa o grupo quando o papel é tirado, e o job é
o que nota isso para alguém que parou de escrever para o bot. O bot pede
ao Discord os papéis de um membro por vez, então ele não precisa de intent privilegiado, e um
novo mapeamento coloca pessoas em sua próxima mensagem, e não de uma vez.

Aquelas verificações antes de uma mensagem contam contra o `rate_limit_rpm` do remetente em uma
cota própria, comandos como `/help` incluídos. A um remetente além dele é
pedido para desacelerar, e o Discord não é perguntado de novo até o minuto acabar.

Um mapeamento também pode nomear um papel da organização. Um detentor vinculado que ainda não é membro
então entra na organização com aquele papel, o que poupa convidar todo mundo em
um servidor de comunidade um por vez. Nomear um papel exige `roles:manage`, e apenas um
papel que o próprio do chamador supera estritamente. A ordem entre vários papéis correspondentes,
e as regras sobre o que a sincronização nunca toca, são as que a
[sincronização de diretório](directory.md#what-the-sync-never-touches) segue:

- Apenas uma conta vinculada conta. Um usuário Discord que nunca executou `/link` é colocado
  em lugar nenhum, sejam quais forem os papéis que ele detém.
- Um papel corresponde apenas no servidor que o mapeamento referencia, lido pelo bot que detém
  o mapeamento. O mesmo ID de papel no servidor de outro bot não corresponde a nada.
- A sincronização muda apenas linhas que ela fez, marcadas **Discord** na página de membros e
  em um grupo. Um vínculo de grupo adicionado à mão permanece quando o papel é tirado,
  um vínculo que um administrador fez mantém seu papel, e um proprietário nunca é
  rebaixado ou removido. Alguém que a sincronização admitiu na organização deixa todos os
  seus grupos quando a sincronização o remove, como alguém removido à mão faz.
- Se um servidor não pode ser lido, seus grupos mapeados permanecem. Seus possíveis papéis da organização podem reter apenas autoridade que a pessoa já detinha; um mapeamento `viewer` não lido não pode preservar `admin`. Concessões confirmadas ainda se aplicam.

Cada reconciliação compartilha um prazo de rede de dez segundos. Consultas REST compartilham o `rate_limit_rpm` do bot por usuário vinculado entre todas as suas contas, separadamente da cota de verificação de mensagem por usuário. Remover um grupo mapeado também exige `channels:manage`.

A descoberta de servidores permite uma requisição concorrente por organização, compartilha um prazo de dez segundos entre paginação e leituras de papéis, e lê papéis para no máximo oito servidores concorrentemente. A descoberta para acima do limite suportado de 2.500 servidores; uma resposta incompleta falha explicitamente.

Desvincular a conta Discord retira o que seus papéis deram, a menos que outra conta Discord vinculada
ainda o ganhe. Apagar um mapeamento retira o que ele deu na próxima mensagem de cada
pessoa ou na próxima execução do job. Apagar o bot ou um grupo mapeado, ou
dar ao bot um novo token, retira o mesmo, então ele precisa do que apagar cada um daqueles
mapeamentos precisa. Toda mudança está no registro de auditoria como
`discord.member_added`, `discord.role_changed`, `discord.member_removed`,
`discord.group_joined` ou `discord.group_left`, e fazer ou apagar um mapeamento
como `discord.mapping_created` ou `discord.mapping_deleted`.

Ainda não: uma conexão serve um bot em no máximo 2.500 servidores, além do que o Discord
pede sharding e o bot para com esse motivo. As ferramentas de membros, detalhes
e busca de canal não são oferecidas no Discord.

O acesso de diretório tem prioridade quando ambas as fontes concedem vínculo. Ao entrar,
uma concessão de diretório assume a linha gerenciada pelo Discord; quando ela termina, uma concessão Discord restante
assume sem revogar credenciais. Veja [passagem de vínculo](directory.md#what-the-sync-never-touches).

## Matrix { #matrix }

Um bot Matrix é uma conta comum em seu próprio homeserver, falada pela
API Cliente-Servidor sem biblioteca entre eles (#2081). Tudo chega pelo
long-poll `/sync` do bot, então **uma implantação não precisa de endereço público para o Matrix**,
e um bot Matrix não tem modo webhook. Onde o bot parou de ler é mantido no
Redis da implantação, então uma reinicialização retoma ali. O primeiro início de uma conta
pula o histórico da sala, em vez de respondê-lo.

Um lote `/sync` limitado é recuperado em páginas cronológicas de 50 a partir do último
cursor de sincronização salvo, inclusive depois de uma reinicialização. Cada página é admitida antes que a
próxima seja lida; o cursor avança apenas depois que o lote inteiro tem sucesso.

!!! warning "Apenas salas não criptografadas, por enquanto"

    O bot lê salas sem criptografia de ponta a ponta. Ele recusa um
    convite para uma sala criptografada ou chat direto, com um motivo que quem convidou
    vê, e fica silencioso em uma sala cuja criptografia é ligada depois.
    Criptografia é a segunda etapa de #2081. O adaptador verifica a criptografia atual da sala
    antes de admitir mensagens e antes de postar respostas, edições ou
    reações. Se o estado não pode ser lido, ele não envia texto simples.
    Se o convite omite o estado de criptografia, o bot verifica depois de entrar e
    sai quando a criptografia está presente.

1. Crie uma conta para o bot no homeserver, por exemplo `@agent:example.org`.
2. Obtenha um **token de acesso** para ela:
    - Em um homeserver atrás do Matrix Authentication Service (MAS), emita um
      token de compatibilidade no host MAS:
      `mas-cli manage issue-compatibility-token <username>`. MAS 1.5 e posterior
      também pode criar uma sessão pessoal nas configurações da conta.
    - Em um homeserver sem MAS, entre uma vez com a senha da conta:
      `curl -XPOST https://matrix.example.org/_matrix/client/v3/login -d
      '{"type":"m.login.password","identifier":{"type":"m.id.user","user":"agent"},"password":"…"}'`
      e mantenha `access_token` da resposta. Não saia daquela sessão: seu
      token é o do bot.
3. Registre-o: **Canais → Adicionar canal**, plataforma `matrix`, com o token e
   a **URL de cliente** do homeserver (`https://matrix.example.org`). Quando o
   fluxo abre, o bot pergunta ao homeserver quem ele é. Um token que o homeserver
   rejeita para o bot, e sua linha diz isso.
4. Convide o bot para uma sala, ou inicie um chat direto com ele. Ele entra quando a
   pessoa convidando é alguém que sua política de acesso admite, e recusa caso contrário.

**Levante o limite de taxa para o bot.** Uma resposta é uma mensagem editada uma vez por
segundo enquanto flui, e o limite de taxa de mensagem padrão do Synapse estrangula isso
depois de alguns segundos. O bot espera quando o homeserver diz quanto tempo, então nada
é perdido, mas uma resposta longa então aparece em saltos. No Synapse, um administrador
isenta o bot com
`POST /_synapse/admin/v1/users/@agent:example.org/override_ratelimit` e
`{"messages_per_second": 0, "burst_count": 0}`.

| Onde | Quando ele responde |
|---|---|
| Um chat direto (uma sala do bot e uma pessoa) | Toda mensagem |
| Uma sala | Quando a mensagem menciona o bot. A resposta abre uma thread na pergunta, e a thread é a conversa |
| Uma thread em que o bot foi perguntado | Toda mensagem nela |

Uma menção é o bot nomeado no `m.mentions` da mensagem, uma pílula vinculando para ele,
ou um handle digitado: `@` e o ID de usuário, parte local ou nome de exibição do bot, como em
`@AgenticOS what can you do?`. Alguns clientes enviam um handle digitado como texto simples,
então ele conta sem uma pílula. O nome sem o `@`, um handle dentro de código e
um handle mais longo como `@agent-ops` não contam.

`@room` é respondido apenas quando a política do bot diz para responder
menções para todo o canal. Como em todo lugar, um chat direto também é encadeado: uma
resposta na thread da resposta continua a conversa, e uma nova mensagem no
fundo inicia uma nova.

**A resposta é escrita no lugar.** O bot posta uma mensagem e a edita com
`m.replace` conforme a resposta flui. Além de 4.000 caracteres, a resposta corre para
mensagens adicionais na mesma thread. Apenas texto que as barreiras de proteção já
triaram é escrito. Nada que o bot posta pode notificar ninguém: toda mensagem
carrega um `m.mentions` vazio. Respostas são enviadas como Markdown renderizado para HTML, e
HTML na saída do modelo é escapado, nunca enviado como marcação.

Respostas e edições do bot usam o tipo de mensagem Matrix `m.notice`, para que outros bots possam
ignorá-las. Imagens e arquivos anexados mantêm sua exibição padrão em clientes Matrix
e carregam um marcador que outros bots AgenticOS ignoram em threads ao vivo.
Avisos e anexos do bot ainda são incluídos quando o AgenticOS lê histórico.

**Aprovações e perguntas são numeradas.** O Matrix não tem botões, e enquetes não estão
na especificação, então um prompt lista suas escolhas como linhas numeradas na
thread. Uma resposta que é apenas o número a decide, como com
[SMS](#sms). O bot reage com 👀 a uma pergunta conforme ela chega, e mostra que
está digitando enquanto trabalha.

**Comandos no Element.** O Element lê uma mensagem que começa com `/` como um de
seus próprios comandos. `/help` abre a própria ajuda do Element e nunca chega ao bot.
Qualquer outro comando de bot, como `/new` ou `/link`, abre o diálogo *Unknown
command* do Element, onde **Send as message** o envia. Começar a mensagem com
`//`, como em `//help`, a envia diretamente.

A classificação de chat privado verifica novamente membros atuais que entraram antes de cada mensagem,
então um terceiro entrante silencioso não pode reter acesso privado. Classificações de grupo
são armazenadas em cache apenas dentro do lote de sincronização atual. Respostas, edições, prompts
e uploads privados também verificam novamente o destinatário original imediatamente antes da entrega,
inclusive execuções retomadas. Uma sala ganhando membros ou substituindo o destinatário não pode
receber aquele turno privado; turnos de grupo usam uma conversa separada.

Downloads de mídia não seguem redirecionamentos. O homeserver deve servir mídia autenticada
diretamente; downloads CDN redirecionados são recusados.

**Arquivos** que as pessoas postam são buscados pela mídia autenticada do homeserver com
o token do bot, até o limite de upload; arquivos e gráficos que o agente envia são
enviados do mesmo modo. **Uma thread para a qual o bot é trazido no meio é lida primeiro**,
como no Slack e Mattermost. Cada mensagem é lida como sua última edição diz, e
arquivos que o bot postou ele mesmo são deixados fora. Onde o vínculo permite, o agente
pode descrever a sala, listar seus membros e ler seu histórico.

**Postar a partir de uma rotina.** Com as ações [De qualquer execução](#connected-messaging-actions)
concedidas, qualquer execução do agente, uma de rotina incluída, pode encontrar as salas de grupo
às quais o bot entrou, lê-las e postar nelas. Essas ações exigem
uma sala não criptografada com pelo menos três membros que entraram, inclusive o bot.

**Quem está falando** é o ID de usuário Matrix (`@ada:example.org`) junto com a
URL de cliente do homeserver configurada. `/link` confirma aquele par; outro homeserver
exige um vínculo separado, mesmo se ele alega o mesmo ID de usuário. A página de confirmação
e contas conectadas mostram a URL do servidor. Caixa do host, portas padrão e
barras finais são normalizadas; caminhos diferentes permanecem autoridades separadas.
Mudar o servidor do bot não pode retomar uma identidade antiga ou enviar uma resposta antiga
pelo novo servidor. Uma conversa de uma sala é mostrada no console para
aqueles ainda dentro daquela sala.

**Vinculado sem `link`, onde seu homeserver é seu login.** Se as
contas do homeserver vêm apenas do provedor de identidade com o qual o AgenticOS entra
- o Matrix Authentication Service com senhas e registro desligados,
e a parte local importada de `preferred_username` como enviado (o modelo
`{{ user.preferred_username }}`, sem `| lower`) e `action: require` — mapeie seu nome de servidor para sua URL de cliente em
[`MATRIX_OIDC_HOMESERVERS`](configuration.md#single-sign-on-generic-oidc), como em
`{"example.org": "https://matrix.example.org"}`. Um remetente `@ada:example.org`
escrevendo para um bot cuja URL de homeserver é aquela é então vinculado ao membro
cujo login por aquele provedor carregou o nome de usuário `ada`, sem vínculo e
sem mensagem direta. Um bot apontado para qualquer outro homeserver não é acreditado sobre
quem envia de `example.org`, diga o que aquele homeserver disser sobre si mesmo.

Apenas contas que entram pelo provedor são vinculadas, nunca uma conta de senha,
e se o membro pode usar o bot ainda é seu vínculo.
Nomes de usuário são registrados ao entrar depois que a configuração está ligada, então alguém que
não entrou desde então mantém `link` até entrar; o provedor precisa enviar
`preferred_username`, no token de ID ou em UserInfo. Um nome de usuário que não é uma
parte local válida exatamente como enviado — `Ada`, ` ada` — é registrado como nenhum nome.

Membros com um segundo fator próprio ainda usam `link`. Também todo mundo
quando todo login precisa de um segundo fator (a política MFA da implantação ou
`OIDC_REQUIRED_ACR_VALUES`). O login do homeserver nunca mostrou ao AgenticOS
aquele fator. Organizações que exigem MFA também exigem um vínculo manual.
Um vínculo automático permanece utilizável em organizações que o permitem.

!!! warning "Ligue-o apenas onde nomes de usuário são permanentes"

    Um nome de usuário pertence à primeira conta que o apresenta aqui, e o vínculo
    presume que essa é a pessoa à qual o homeserver deu a mesma parte local. Isso vale
    apenas enquanto o provedor nunca dá um nome de usuário a uma segunda pessoa, nunca deixa
    pessoas mudarem o seu próprio, e envia ao Matrix Authentication Service o mesmo
    `preferred_username` que envia ao AgenticOS. Um nome que o provedor renomeou ou reutilizou
    antes de a configuração estar ligada, ou antes de seu primeiro proprietário entrar aqui de novo, pode
    vincular `@ada` ao membro errado.

    Quando uma segunda conta apresenta um nome, o nome não vincula ninguém a partir de então e
    todo vínculo que ele fez é desfeito; a pessoa atrás de `@ada` usa `link`. Um nome que seu
    detentor para de usar não vincula ninguém novo e mantém os vínculos que fez. Os
    administradores do homeserver podem criar ou entrar como qualquer conta nele, então
    eles podem agir como qualquer membro com um nome de usuário registrado e nenhum segundo fator, e não
    apenas aqueles que vincularam Matrix.

Desvincular — `/unlink`, as configurações da conta, revogar tudo — vale: a
conta não é vinculada de novo até que seu proprietário a vincule ele mesmo. Uma desvinculação feita
no homeserver mapeado ainda vale depois que o bot se move para outra URL. Uma
desvinculação enviada por qualquer outro homeserver vale apenas ali, porque qualquer
homeserver pode alegar o mesmo id de usuário. Confirmar um vínculo no homeserver atualmente
mapeado restaura o consentimento para mudanças posteriores de URL. Vínculo automático por
nome de usuário aceita um detentor apenas do emissor OIDC atualmente configurado.

Cada vínculo feito deste modo é registrado como
`channel_identity_vouched`, e cada um desfeito como
`channel_identity_vouch_revoked`. Contas que o provedor não fez naquele
servidor — um bot emitido com `mas-cli`, um usuário appservice, os fantoches de uma ponte -
são confiadas por sua parte local também, então nenhum nome de usuário do provedor pode igualar um deles.

## WhatsApp { #whatsapp }

Mensagens de entrada verificadas e status de entrega de janela fechada são admitidos em jobs duráveis PostgreSQL na transação do webhook. Execute os pools de workers `agent` e `system`. Um worker verifica que o bot ainda está ativo na mesma organização antes de processar. Jobs serializam os lotes de cada cliente e repetem falhas; isso é processamento pelo-menos-uma-vez, e não uma garantia exatamente-uma-vez para envios externos. Cargas enfileiradas contêm texto da mensagem e metadados do remetente na implantação local, nunca no AgenticOS Bridge. Retenção de jobs se aplica; Esquecer este cliente remove jobs de entrega não em execução, enquanto trabalho em execução pode terminar.

Substituir o token de acesso, segredo do app, ID do número de telefone ou ID da conta
WhatsApp Business invalida mensagens enfileiradas e status de entrega para a conexão antiga.
Peça ao remetente para enviar uma nova mensagem depois de reconectar.

Um bot WhatsApp é um número comercial na **WhatsApp Business Cloud API** da Meta, e
o agente responde **apenas chats diretos** (#2076). O bot lê **texto**, **imagens**,
**documentos** e **notas de voz**, e uma **localização** compartilhada chega como texto. Uma nota de voz
é transcrita com a chave de fala-para-texto da organização, sob as mesmas
regras das outras plataformas ([o que todo canal compartilha](#what-every-channel-shares)).
Um **vídeo**, um **adesivo** ou um **contato** é recusado por nome, então ao cliente é
dito o que o bot não pode ler. Toda mensagem passa pelas mesmas verificações de acesso,
duplicado e limite de taxa que qualquer outra.

1. Em [Meta for Developers](https://developers.facebook.com), crie um app com
   o caso de uso **WhatsApp**, e anexe-o a uma conta WhatsApp Business.
2. Escolha um número e registre seu **ID do número de telefone** e **ID da conta WhatsApp Business (WABA ID)**. Se você usar o número de teste da Meta, adicione o telefone do seu destinatário de teste em **API Setup → To**. [Configuração de teste da Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started)
3. Para uso contínuo, crie um **Usuário do Sistema** nas configurações Meta Business, dê-lhe
   acesso ao app e à conta, e gere um
   [token de acesso de usuário do sistema](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens)
   com `whatsapp_business_messaging` e `whatsapp_business_management`.
   Use o token temporário de **API Setup** para um teste curto.
4. Copie o **segredo do app** do app (*App settings → Basic*). Escolha um **token de verificação**: qualquer string, que apenas você e a Meta conhecem.
5. Registre-o: **Canais → Adicionar canal**, plataforma `whatsapp`, com o token de acesso,
   os dois IDs, o segredo do app e o token de verificação. A CLI aceita o mesmo
   (`channel-add-bot --platform whatsapp --whatsapp-phone-number-id ...
   --whatsapp-account-id ... --whatsapp-verify-token ... --webhook-secret <app secret>`;
   veja [Comandos](commands.md)). A API chama o segredo do app de `webhook_secret`.
6. Na **WhatsApp → Configuration** da Meta (ou **Use cases → Customize →
   Configuration**), insira a **URL de callback** HTTPS pública do bot
   (`/api/v1/whatsapp/{bot_id}/webhook`) e o token de verificação. Verifique o callback
   e assine o campo `messages`. [Configuração de webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint)
7. [Assine o app à WABA](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/subscribed-apps-api)
   com `POST /{WABA_ID}/subscribed_apps`. Confirme que `GET` no mesmo
   endpoint lista o app. Repita para cada WABA que deve enviar eventos.
8. Para produção, coloque o app em modo **Live** e use seu número comercial registrado.

**Verifique a entrega em ambas as direções.** Envie uma mensagem do aparelho de teste para
o bot e verifique que o AgenticOS a processa. Para verificar a resposta, verifique o
aparelho ou o [webhook de status](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) da Meta
para `delivered` ou `read`. Uma requisição de envio bem-sucedida significa que a Meta aceitou a
requisição. Se o status é `failed`, use seu código de erro e o
[status de saúde](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/health-status) do número de telefone e da WABA para
verificar restrições de conta, perfil ou pagamento.

**Vários números em um app Meta.** Para compartilhar uma URL de callback, registre todos os seus
bots na mesma organização AgenticOS. Cada mensagem chega ao bot de seu
número apenas se o segredo do app daquele bot verifica a entrega. Mantenha o bot que
detém a URL de callback ativo. Se os registros de cliente de um bot não podem ser salvos,
a Meta repete a entrega inteira. Use um app Meta separado com seu próprio segredo de app
para cada organização AgenticOS. Para um callback dedicado dentro de uma
organização, você pode usar o override de callback por número da Meta.

**Todo POST é verificado antes de ser lido.** A Meta assina cada entrega; a
assinatura é comparada contra o segredo do app sobre os bytes brutos antes que qualquer coisa
seja analisada ou armazenada, e uma requisição que falha é um 401. Um bot sem segredo de app
recusa todo POST, então ele nunca responde a uma requisição não assinada.

**Quem está falando** é o **ID de usuário com escopo comercial** do WhatsApp do remetente, e não seu
número de telefone. O AgenticOS armazena aquele ID, o nome de perfil que o remetente escolheu e, como
o rótulo mostrado para ele, o nome de usuário WhatsApp quando ele tem um e, caso contrário, o
número de telefone mascarado como `•••• 1234`; ele nunca registra um ID de mensagem ou um número de telefone.

### Vinculando com um código { #linking-with-a-code }

O WhatsApp não tem sessão de navegador para compartilhar, então um vínculo é confirmado a partir do chat.
Qualquer um que o bot não conhece envia-lhe uma mensagem e recebe um link; ele o abre
e confirma no navegador enquanto conectado. A página então mostra um **código de 6 dígitos**
que ele **envia daquele chat WhatsApp dentro de 5 minutos**. Texto enviado antes do
código recebe um lembrete do que fazer. Uma mensagem diferente de 6 dígitos cancela a
requisição, então um chute custa uma nova confirmação.

A página de confirmação mostra o
nome de perfil do remetente marcado **não verificado** — uma pessoa o escolhe, então ele não prova
nada — e o número mascarado, para que o membro possa ver qual chat ele está
conectando. O código se aplica apenas ao WhatsApp; as outras plataformas vinculam como antes.

Porque um operador não pode ver o ID com escopo comercial de um remetente, a política de acesso **`whitelist`**
é impraticável aqui. Use `jwt_linked` e deixe as pessoas vincularem.

### Como as respostas se parecem { #how-answers-look }

O WhatsApp não pode editar uma mensagem, então a resposta chega como **uma mensagem** quando está
pronta, e uma mais longa que 4096 caracteres é dividida naquele limite sem cortar
um emoji. Markdown é convertido para a própria formatação do WhatsApp: um bloco de código
permanece um bloco de código, uma tabela se torna um bloco monoespaçado e uma URL é mantida intacta. A
mensagem que você enviou é marcada **lida** e um **indicador de digitação** aparece enquanto o agente
trabalha.

**Gráficos e arquivos são enviados** como mídia WhatsApp. Uma resposta curta, até 1024
caracteres, se torna a legenda do primeiro arquivo; uma mais longa vai primeiro como texto e
os arquivos seguem. Uma imagem acima de 5 MB e qualquer arquivo que não é uma imagem JPEG ou PNG
vai como um documento. Um arquivo `text/*` ou JSON é enviado como texto simples e mantém seu
nome. Quando a Meta recusa um arquivo, a resposta carrega uma nota curta de que um arquivo não pôde
ser enviado, então o cliente nunca fica adivinhando.

**Aprovações e perguntas são botões.** Uma aprovação mostra **Aprovar** e **Reject**.
Uma pergunta com até 3 escolhas curtas mostra botões; uma escolha mais longa ou mais delas
se torna uma lista de até 10 linhas. Um texto mais longo do que uma mensagem de botão contém vai primeiro
como mensagens comuns. Próximos passos que o agente sugere chegam do mesmo modo, como botões
ou uma lista.

O WhatsApp não pode editar uma mensagem, então um toque é respondido com um acompanhamento curto que
cita a pergunta. Uma pergunta de seleção múltipla é oferecida de novo depois de cada escolha. Um toque
de outro chat é ignorado, e um toque que a Meta entrega duas vezes age uma vez.

### Respostas depois de 24 horas { #whatsapp-late-answers }

A Meta deixa uma empresa enviar mensagens de forma livre apenas dentro de 24 horas da última mensagem do cliente.
Uma resposta que está pronta depois, porque uma aprovação foi decidida no dia seguinte,
digamos, não pode sair como texto comum. O AgenticOS mantém quando cada cliente escreveu por último,
usando o horário na própria mensagem da Meta, e trata a janela como fechada cinco
minutos antes, para que um envio lento não chegue depois do corte da Meta. Um cliente do qual ele não tem
registro recebe envio como antes, e a recusa da Meta de uma mensagem como fora da janela
é tomada como a palavra final.

**Escolha um modelo de resposta tardia.** No WhatsApp Manager, crie um modelo **utility**
cujo corpo tem exatamente uma variável, com texto fixo antes e depois dela, por exemplo
`Here is the answer to your earlier message: {{1}} Reply here if you need anything
else.` Espere a Meta aprová-lo, então escolha-o em **Late-answer template** quando
você editar o bot. O console lista apenas modelos que se qualificam: aprovado, utility,
uma variável no corpo sem nada mais que varie, e no máximo um botão de resposta rápida.
Um toque naquele botão depois que sua resposta chegou não é tomado como uma nova
mensagem.

**O que uma resposta tardia faz:**

- Uma resposta curta sai de uma vez dentro do modelo, em uma linha.
- Uma resposta mais longa, ou uma que veio com um gráfico ou arquivo, vai como uma prévia: o início
  da resposta e um convite para responder. A resposta completa segue quando o cliente
  escrever em seguida, antes da resposta à sua nova mensagem.
- Várias respostas tardias para um cliente todas esperam, e saem da mais antiga primeiro.
- Uma aprovação ou uma pergunta espera pelo cliente também. Ela é oferecida de novo depois que
  sua próxima mensagem foi respondida, e permanece decidível no console entretanto.
- Um aviso de que uma requisição expirou, foi parada ou não pôde continuar vai no
  modelo também. Sem um, ele espera e sai quando o cliente escrever em seguida.

Antes de enviar uma prévia ou uma resposta retida, o AgenticOS verifica que o remetente original
ainda tem acesso ao chat e que o vínculo de canal do agente está ativo.

**Sem modelo, ou um que a Meta recusa,** nada é enviado. A execução ainda espera pela
próxima mensagem do cliente, a página da execução diz "Not delivered" e por quê, e a
lista de bots avisa que o bot não tem modelo de resposta tardia.

**Antes de a janela fechar.** Quando a execução de um cliente ainda está esperando por uma aprovação
20 horas depois de sua última mensagem, o bot envia-lhe uma mensagem curta dizendo que a
resposta está demorando um pouco mais, com um botão **Keep me posted**. Um toque, ou qualquer
resposta, reabre a janela, então a resposta pode chegar como uma mensagem comum. O toque
é respondido com um agradecimento curto e não é passado ao agente. Uma janela recebe no
máximo uma tal mensagem.
### Quanto custa { #what-it-costs }

Mensagens de entrada são gratuitas. A Meta inclui **1.000 mensagens de serviço entregues por
número de telefone comercial por mês** e cobra por adicionais. Respostas tardias
usam modelos utility, cujo custo depende da entrega, do mercado do destinatário e de
qualquer janela gratuita aplicável. [Preços da Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)

### Limites { #limits }

- **Apenas chats diretos**; não há grupos.
- **Um modelo tardio inclui apenas texto.** Qualquer gráfico ou arquivo espera até o
  cliente escrever de novo.
- **O limite de mensagens da Meta** se aplica entre os números do portfólio comercial.
  Um novo portfólio pode alcançar até 250 destinatários distintos fora da janela de serviço
  em um período móvel de 24 horas. [Limites de mensagens](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits)
- **Arquivos são limitados por `CHAT_MAX_UPLOAD_SIZE_MB`**, o mesmo limite das outras
  plataformas, e **notas de voz por 25 MB**. Um arquivo acima do teto é recusado com um
  motivo.
- **Mídia vem apenas de `lookaside.fbsbx.com`**, o host do qual a Meta a serve. Um
  arquivo em qualquer outro endereço, ou atrás de um redirecionamento, é recusado e ao cliente é
  dito que ele não pôde ser baixado.
- **Uma resposta longa chega como várias mensagens, e elas podem chegar fora de ordem**:
  a Meta não garante a ordem de mensagens enviadas em rápida sucessão.
- **Quando a Meta recusa o token de acesso** (um token expirado ou revogado), o bot é
  mostrado como **down** com o que fazer, e a próxima mensagem que envia o limpa. O
  status expira depois de 15 minutos sem tráfego.

### Uma linha pública { #whatsapp-public-line }

Por padrão, a um cliente que não vinculou uma conta é pedido para vincular uma. Um
número comercial que serve o público não pode pedir isso, então um bot WhatsApp tem um
toggle, **Answer people who are not linked** (`answer_unlinked_direct` na política de acesso; `channel-public-line --bot-id ... --on` a partir da CLI). Ele fica desligado até
alguém ligá-lo e é oferecido apenas em bots WhatsApp. Um novo bot não pode começar
com ele ligado, porque o diálogo de adicionar não o mostra: um novo bot ainda não tem agente, então
vincule um primeiro. `mode=group_only` é recusado enquanto ele está ligado.

**A troca é o objetivo.** Com o toggle ligado, qualquer um que tem o número pode
enviar mensagem ao bot, e o bot responde com aquilo a que a spec do agente vinculado tem acesso:
suas instruções, seu conhecimento, suas ferramentas e seu orçamento. Decida isso antes de
vincular o agente, e vincule um agente escrito para estranhos.

- **A execução de um estranho age como o agente, sem o papel de um membro.** Ela pode usar apenas as concessões publicadas e conexões da organização explicitamente vinculadas. Contas pessoais e o servidor MCP da plataforma estão indisponíveis, então operações de tabela da plataforma também estão indisponíveis. Publicar uma página é recusado. Revise as capacidades nativas e ferramentas MCP da organização oferecidas a este agente antes de abrir a linha.
- **Um teto de gasto é exigido.** A linha precisa de um orçamento mensal no agente vinculado
  ou do teto mensal da organização. Sem um, estes são recusados: ligar o
  toggle, vincular um agente, mudar seu ambiente, retomar um vínculo pausado,
  reativar o bot, e apagar um ambiente que deixaria o
  vínculo sem um. Uma publicação, reversão ou promoção que deixaria um vínculo
  que responde a estranhos sem um teto também é recusada. Remover o
  teto da organização não é recusado. Em vez disso, o bot para de responder a estranhos enquanto
  nenhum teto existe, e o aviso do bot diz isso.
- **Uma recusa é uma frase neutra para o cliente.** Um cliente cuja mensagem é
  recusada, ou cujo turno falha, recebe uma linha simples como "Sorry, I could not
  answer that. Please try again later." e nunca o motivo, o limite ou o nome
  de qualquer coisa configurada.
- **Aprovações chegam como texto simples e são decididas no console.** Ao cliente é
  dito que a requisição está esperando e ele não pode aprová-la. As pessoas que decidem veem o
  número mascarado ou nome de usuário do chat ao lado do nome de perfil, que é marcado não
  verificado.
- **Perguntas são recusadas.** Quando o agente perguntaria ao cliente uma pergunta estruturada,
  a pergunta é recusada, e botões de próximo passo não são oferecidos.
- **Vincular acontece apenas a pedido.** Ao cliente não é pedido para vincular. Se ele
  quiser, ele pede, e o fluxo usual de [código](#linking-with-a-code) se aplica. Respostas
  não carregam rodapé de uso nem endereço do console.
- **Vincular precisa de `channels:manage`, ou uma requisição.** Vincular um agente a um bot
  que responde a estranhos, mudar o ambiente do vínculo e retomar um vínculo pausado
  são decididos por um detentor de `channels:manage`. Qualquer outro que pode editar o
  vínculo registra uma requisição em vez disso, com uma nota de até 500 caracteres. A rota
  responde `202` com um `request_id`, e detentores são notificados. Aprovar aplica a
  mudança como o aprovador. Uma nova requisição da mesma pessoa substitui sua pendente,
  e uma requisição é fechada quando a linha para de responder a estranhos ou outro
  agente toma o bot. Pausar e desvincular não precisam de requisição.
- **Arquivos de cliente ficam desligados por padrão.** **Accept files from customers** (`accept_customer_files`) deixa um estranho enviar imagens e documentos, até
  `EMBED_MAX_UPLOAD_SIZE_MB` (5 por padrão). Os arquivos pertencem ao membro que
  criou o vínculo. Com a configuração desligada, ou um vínculo sem criador, um arquivo é
  recusado com uma frase neutra.
- **Notas de voz precisam de um teto da organização.** Uma nota de voz de um estranho é verificada
  antes que qualquer coisa seja baixada: a linha deve ter um teto, a organização deve
  ter um teto mensal, o teto não deve estar alcançado, e a nota pode ter no máximo 2 MB.
  Transcrição não é contada no gasto do próprio agente, então um orçamento apenas no agente
  não é suficiente. Uma nota recusada, ou uma enviada enquanto a transcrição está desligada, recebe "This line does
  not accept voice messages."

#### A visão do cliente, e esquecer um cliente { #the-customer-view-and-forgetting-a-customer }

**Canais → o bot → Customers** lista as pessoas que escreveram para uma linha pública.
Detentores de `channels:manage` veem o número de telefone completo e podem buscar por ele.
O número é armazenado apenas para um remetente que o bot admitiu como estranho, e é
limpo quando o remetente vincula uma conta.

**Forget this customer** apaga um cliente entre todos os bots WhatsApp da organização
(`channel-forget-customer --bot-id ... --by bsuid|phone` a partir da CLI,
que lista as correspondências e pede para você confirmar). Ele recusa um cliente que
vinculou uma conta. Ele cancela suas execuções em espera, redacta os argumentos, contexto e
notas de suas aprovações, apaga os manifestos de suas execuções e notificações de aprovação,
apaga jobs de devolução que não estão executando e remove suas sandboxes. Uma entrada de auditoria
registra as contagens. Aquilo a que ele não tem acesso está listado em
[Proteção de dados](data-protection.md#whatsapp-customers).

!!! warning "Desligar a linha não envia mensagem a uma execução em espera"

    A execução de um estranho que está esperando por uma decisão quando você desliga a linha
    permanece em espera, e o cliente não recebe nenhuma mensagem sobre isso. Decida-a ou cancele-a
    a partir do console.

## Feishu e Lark { #feishu }

Um bot Feishu ou Lark é um **app próprio** em uma **edição**: **Feishu** (`cn`, `open.feishu.cn`) ou **Lark** (`intl`, `open.larksuite.com`). Os dois executam
a mesma API de hosts diferentes e nunca compartilham um app, então a edição é escolhida
quando o bot é registrado e não pode ser mudada depois: um bot para a outra
edição é um novo bot. Toda chamada vai para o host da própria edição do bot e
nunca é repetida no outro. Respostas sempre usam a Open API. Novos bots usam por padrão um
**WebSocket** de saída. Bots webhook existentes mantêm suas configurações.

1. No console de desenvolvedor da sua edição ([Feishu](https://open.feishu.cn/app) ou
   [Lark](https://open.larksuite.com/app)), crie um **app personalizado** e ative sua
   capacidade de **bot**. Copie o **App ID** e **App Secret** de *Credentials &
   Basic Info*.
2. Em **Canais → Adicionar canal**, escolha `feishu`, a edição e o método de conexão.
   Insira App ID, App Secret e a **chave de tenant** empresarial. Um novo app,
   edição ou tenant precisa de um novo bot e vínculo. A [CLI](commands.md) oculta segredos.
3. **WebSocket:** salve o bot e permita HTTPS e WSS de saída na porta 443. Depois de
   conectado, selecione conexão persistente separadamente para eventos e callbacks em
   *Events & Callbacks*. Nenhum endereço de callback público é necessário.
   **Webhook:** antes de salvar, insira também a **Encrypt Key** e o **Verification Token**
   de *Encryption Strategy*. Use a mesma URL HTTPS pública
   (`/api/v1/feishu/{bot_id}/events`) para ambas as assinaturas.
4. Assine **Receive message** (`im.message.receive_v1`) em eventos e
   **Card interaction** (`card.action.trigger`) em callbacks.
5. Conceda os escopos abaixo, então **publique** uma versão do app. Uma mudança tem
   efeito apenas depois que ela é publicada.

| Escopo | Por quê |
|---|---|
| `im:message.p2p_msg:readonly` | Receber mensagens enviadas ao bot em um chat privado |
| `im:message.group_at_msg:readonly` | Receber mensagens de grupo que mencionam o bot |
| `im:message:send_as_bot` | Enviar e responder a mensagens, e atualizar o cartão de resposta |
| `im:message:readonly` | Baixar uma imagem ou arquivo que alguém enviou |
| `im:resource` | Enviar uma imagem ou arquivo que o agente envia |

As duas últimas permissões são opcionais para texto. Mudar para WebSocket remove os
segredos de webhook. Mudar de volta exige ambos de novo. Atualize ambas as assinaturas e
publique as mudanças. Uma mudança invalida trabalho pendente e botões de aprovação antigos.
WebSocket autentica a conexão e verifica o bot, app e tenant atuais
antes de aceitar eventos. Apenas para webhooks, ambas as verificações de endereço criptografado verificam o
token e retornam apenas o desafio. Para eventos, o serviço verifica a assinatura sobre os
bytes originais e uma janela de data/hora de cinco minutos, então descriptografa e verifica o
token, App ID e tenant. Eventos em texto simples e não assinados não podem iniciar trabalho.

**Verifique a conexão.** Vincule um agente publicado. `channel-feishu-check --bot-id UUID`
verifica a configuração local sem enviar ou provar conectividade. Verifique ambas as
assinaturas no console de desenvolvedor. Envie `/link` privadamente e complete o vínculo de conta.
Teste uma mensagem privada, uma menção explícita em grupo, uma resposta na mesma thread, uma
aprovação e um arquivo. Repita separadamente para cada edição.

Um socket ao vivo confirma a conexão, e não a entrega. Se mensagens não chegam,
procure `feishu_socket_event_refused` nos logs da API. Verifique a edição do bot,
App ID e tenant para uma incompatibilidade de assinatura, ou o formato do evento para uma carga inválida.
Uma conta vinculada a outro app não conta para este bot.

**As permissões de quem se aplicam?** Membros vinculados executam em nome próprio. Um chat privado
exige vínculo. Com a política padrão `open`, um remetente não vinculado pode mencionar
o bot em um grupo. A execução usa o papel da pessoa que vinculou o agente ao
bot e registra a conta de chat do remetente separadamente. Para exigir um membro vinculado
em grupos também, ative `require_link` ou selecione `jwt_linked` na política de acesso do bot.

Apenas remetentes humanos são aceitos. Identidade combina organização, edição, app, tenant
e `open_id`, nunca um nome de exibição. Cada chat privado e thread de grupo é separado. Uma
mensagem de grupo deve mencionar este bot, e não apenas todo mundo. Respostas, anexos e
continuações visam a raiz original da thread. Se a raiz está ausente ou a entrega na thread
falha, nada é redirecionado para o chat principal.

**Cartões e arquivos.** O bot lê texto, texto rico, imagens, arquivos, vídeo e notas de voz.
Respostas atualizam um cartão; respostas longas continuam na mesma conversa. Imagens
acima de 10 MB vão como arquivos; arquivos acima de 30 MB são omitidos e nomeados. O bot não pode ler
histórico, listar membros ou reagir.

Mensagens são deduplicadas por ID nativo de mensagem e cliques por ID de evento. Um clique precisa do
recibo atual do cartão e é processado com as permissões do membro vinculado. Um cartão substituído
ou um sem um recibo confirmado não pode decidir um prompt. Use o console se a
entrega foi incerta.

**Rotacione ou pare.** Edite apenas o App Secret, Encrypt Key ou Verification Token mudado
e atualize a configuração correspondente do app. Trabalho enfileirado antigo e cartões antigos perdem
autorização. Peça ao remetente para tentar de novo e verifique aprovações pendentes no console. Para
parar, pause o bot e remova ambas as assinaturas.

## Um bot que não pode iniciar para, em vez de repetir { #a-bot-that-cannot-start-stops-rather-than-retrying }

Polling do Telegram, Socket Mode do Slack, o fluxo de eventos do Mattermost, o Gateway do Discord,
o WebSocket Feishu / Lark e a sincronização Matrix todos rodam sob um supervisor que reconecta uma sessão caída. Um valor de configuração ausente ou rejeitado não é uma sessão caída, e o supervisor o trata
de modo diferente: ele registra o bot como down com o motivo, registra uma vez e para.
Nada que ele faça mudaria a linha — um operador precisa adicionar o token `xapp-` do Slack ou a URL do servidor Mattermost, ou substituir um token de bot que o Telegram rejeita.

Isso importa mais do que parece. Repetir um início que falha imediatamente nunca
suspende, então o supervisor gira sem ceder e toda outra tarefa no
processo — requisições, verificações de saúde, WebSockets de chat — para de ser agendada. A
API permanece no ar e não responde nada. Ambos os estados-gatilho são linhas comuns que alguém
ainda não preencheu, então a falha estava a uma reinicialização de distância a qualquer momento.

Se um bot está silencioso, verifique o log para `not started` antes de presumir um problema de rede.

Uma sessão caída é diferente: aquela é repetida, esperando cinco segundos e
dobrando até um minuto, então um servidor down por uma hora não é martelado 720 vezes por
todo bot nele. Uma sessão que terminou limpa reinicia a escada. A linha
registrada antes de cada espera informa o atraso que ela está prestes a esperar, e o mesmo loop
serve cada uma dessas plataformas, então a política não pode derivar entre elas.

---

## Aprovações e perguntas como botões { #approvals-and-questions-as-buttons }

Uma execução iniciada no Slack, Telegram, Mattermost, Teams ou Discord pode parar por uma pessoa: uma chamada de ferramenta controlada espera por uma decisão, ou o agente faz uma pergunta `ask_user`. Ao
chat são oferecidas as escolhas onde ele está — uma mensagem por aprovação com
**Aprovar** e **Reject**, uma mensagem por pergunta com suas opções e **Skip**.
Pressionar um decide ou responde, a execução continua, e sua resposta é postada no
mesmo chat; a mensagem pressionada mantém o que foi perguntado e mostra o que foi
escolhido.

Uma pergunta que aceita várias respostas permanece aberta: cada pressionamento adiciona ou remove uma
opção, ao chat é dito o que está escolhido até agora, e **Concluído** as envia. A execução
continua depois que tudo pelo que ela parou está resolvido — toda aprovação decidida,
toda pergunta que ela fez respondida, quantas mensagens elas levaram — e a última
resposta as envia todas juntas.

Uma pergunta que aceita uma resposta nas próprias palavras da pessoa — e uma sem
opções — diz isso sob ela: a próxima mensagem dela naquele chat é a
resposta, e não um novo turno ao lado de uma execução ainda esperando. Apenas uma mensagem da
pessoa à qual ela foi feita conta, e a pergunta mais antiga desse tipo a toma.

Uma pergunta pode ser feita apenas a um membro vinculado. Um remetente sem conta vinculada
executa como o publicador do vínculo, então uma pergunta que o agente lhe faz é recusada
e o turno segue sem a resposta, em vez de esperar por botões que apenas o
publicador poderia pressionar.

Uma aprovação parece o agente perguntando, em sua própria voz: o que ele quer fazer e
o único argumento que diz sobre o que é — *Preciso da sua aprovação para **buscar no
Notion**: “o que há de novo nas versões”*. Uma ferramenta de um servidor MCP é nomeada por seu
serviço e ação, e não por seu id prefixado, e o resto dos argumentos
permanece nas **Aprovações** do console, onde a mesma requisição abre com aquela única
linha e dobra os outros atrás de **Detalhes**.

Um pressionamento age como a pessoa que o pressionou, por sua conta vinculada: decidir
precisa de `approvals:decide`, e apenas a pessoa à qual uma pergunta foi feita pode respondê-la.
Uma decisão feita em outro lugar age como a pessoa que a fez, um administrador de app
incluído ([abaixo](#decided-outside-the-chat)). A um pressionador não vinculado é dito para enviar `/link`. Uma execução espera por uma resposta por
`QUESTION_EXPIRY_HOURS` e por uma decisão por `APPROVAL_EXPIRY_HOURS`, como
em qualquer outro lugar. O Slack assina seus pressionamentos; o Mattermost não assina nada, então cada botão
carrega a própria assinatura desta implantação sobre seu valor e um pressionamento sem ela é
recusado.

Quem pressionou também não é tomado do corpo do pressionamento: o id de gatilho que o
servidor Mattermost assina para cada pressionamento referencia a pessoa, e ele é verificado contra
a chave pública que o servidor publica, então um pressionamento que ninguém pode provar também é recusado.

**Uma navegação que precisa de uma pessoa.** Um agente com o
[navegador web](reference/capabilities.md#browser-automation) posta o link para a
visualização ao vivo da navegação em seu passo — *Watch or take over* — no Slack, Telegram e
Mattermost igualmente. Quando a página precisa de alguém, um login ou um captcha, o passo
muda para *Needs you* e diz para quê, e informa quem tem o navegador enquanto uma
pessoa o detém. O link abre o console, então assumir precisa de uma conta do console:
a pessoa para quem a execução é, ou alguém que pode editar o agente.

### Decidido fora do chat { #decided-outside-the-chat }

Uma requisição feita em um chat também pode ser decidida nas **Aprovações** do console, no
chat web ou pela API HTTP. Quando uma pessoa faz isso e isso resolve a
última coisa pela qual a execução espera, o servidor continua a execução como ela e posta a
resposta no chat em que foi perguntado. O console diz isso, em vez de retomar a
execução ele mesmo, então a execução é continuada uma vez. Uma pergunta funciona do mesmo modo quando a
pessoa à qual ela foi feita a responde no console.

Uma decisão feita com uma chave de API é registrada e não continua a execução: uma execução
que uma pessoa iniciou é continuada apenas por uma pessoa. Pela API, `continues_in_chat`
diz a um cliente em qual caso ele está (veja [Executando um agente](api.md#running-an-agent)).

Três encerramentos que acontecem fora do chat cada um posta uma mensagem fixa ali, para que
ninguém fique esperando por botões que não fazem mais nada. Os botões abertos do chat
são resolvidos ao mesmo tempo.

| Encerramento | Ao chat é dito |
|---|---|
| A execução expira, depois de `APPROVAL_EXPIRY_HOURS` para uma decisão ou `QUESTION_EXPIRY_HOURS` para uma pergunta | "This request expired without a decision." |
| Alguém pressiona **Stop** no console | "This run was stopped from the console." |
| Uma execução foi decidida e nada a continuou dentro de cerca de uma hora | "A decision was recorded, but the run could not continue." |

O último é uma rede de segurança. Ele fica quieto em dois casos: quando a decisão tem
mais de 7 dias, e quando ao chat já foi dito que a execução não pôde
continuar. Um chat ouve no máximo um aviso cada vez que uma execução pausa.

Um botão pressionado depois que a requisição foi respondida em outro lugar responde "That has
already been answered." e não muda nada.

Uma continuação pode ser recusada: por exemplo quando o chat reiniciou desde a
pergunta, sua política de acesso agora recusa a pessoa que perguntou, a pessoa que
decidiu não pode mais decidir aprovações, o bot foi removido do agente, ou
o agente não pode mais ser construído. Ao chat é dito uma vez: "That was decided
outside the chat, but the run could not continue." **Resume** na página da execução
ainda funciona, dentro de cerca de uma hora da última decisão. Ele executa como antes, sem a verificação da sala, e posta a
resposta apenas em um chat que ainda admite quem perguntou. Uma verificação de vínculo que a
plataforma não pode responder não para uma continuação.

Uma execução em espera antes de 1.29.0 não tem chat registrado, então o console a continua como
sempre fez. Se ninguém a retoma dentro de cerca de uma hora de sua última decisão,
a rede de segurança a encerra, sem uma mensagem.

O worker envia respostas exigidas e avisos de encerramento de jobs duráveis salvos na
mesma transação que o resultado ou encerramento. Uma reinicialização ou falha transitória de envio
repete a entrega até três vezes sem repetir o agente ou ferramentas aprovadas.
O bot, sessão de chat e política de acesso são verificados de novo antes de enviar. Um
destino revogado não recebe nada. Plataformas sem idempotência de envio podem
mostrar um duplicado se um envio teve sucesso mas seu reconhecimento foi perdido; isso é
entrega pelo-menos-uma-vez, e não uma promessa de mensagens exatamente-uma-vez. Tentativas esgotadas
são visíveis em **Admin → Sistema → Tarefas em segundo plano** (`deliver-channel-handback`).

### Respostas de rotina em um chat privado { #routine-answers-in-a-private-chat }

Uma rotina feita em um chat privado no Telegram, Slack, Mattermost, Teams, Google Chat, Discord, Matrix ou Zalo que abre um novo chat para cada execução (`chat_mode=per_run`) também faz o bot postar a resposta de cada execução no chat em que ela foi feita, para que a pessoa a leia onde a pediu. A execução inteira permanece em seu próprio chat do console.

O envio de rotina em chat privado tem uma tentativa durável. Se o worker para ou a plataforma não confirma aceitação, ele é marcado indisponível, em vez de enviado automaticamente de novo; a resposta completa permanece no console. Isso favorece evitar mensagens duplicadas em vez de repetir um envio incerto.

Antes de postar, a plataforma verifica de novo a conta vinculada do criador, seu vínculo, o agente vinculado e a conversa. Enquanto a postagem está esperando, a rotina lê **Sending last answer to chat**. Quando o chat aceita a resposta, o status é `delivered`. Quando o chat não pode aceitá-la, a rotina lê **Last answer unavailable in chat** e seu proprietário recebe um aviso. A resposta permanece no registro de execução.

Uma rotina com um histórico compartilhado (`chat_mode=shared`) não posta nada no chat. Chats em grupo, SMS, iMessage e e-mail mantêm a resposta no console. Depois de `/new`, a conversa antiga não é mais do chat, então respostas posteriores permanecem no console. Não roteie também as notificações da rotina para o mesmo chat: a resposta chegaria duas vezes.

### Próximos passos como botões { #next-steps-as-buttons }

Uma resposta de um agente com [Follow-ups](reference/capabilities.md#follow-ups)
que ofereceu próximos passos é seguida por uma mensagem de botões, um por passo -
*Make it a table*, *Do this every Monday*. Um pressionamento é o pressionador dizendo aquele
passo: ele é respondido como sua próxima mensagem naquele chat, sujeito a tudo que uma
digitada é — o vínculo, a política de acesso do bot, o limite de taxa — e a
mensagem pressionada então lê o passo, em vez de seus botões.

Cada mensagem é pressionada uma vez; qualquer um na sala pode pressioná-la, e a resposta é dele. Uma
resposta que parou por uma aprovação ou uma pergunta oferece aqueles em vez disso. Os cartões de configuração
que um agente pode propor são desenhados apenas no console.

## Boas-vindas para um novo membro { #a-welcome-for-a-new-member }

Quando alguém entra na organização — por um convite, entrando na organização padrão,
ou por sincronização de diretório — cada bot Slack, Mattermost e
Teams ativo da organização o procura por seu endereço de e-mail e, onde o
encontra, envia uma mensagem direta no idioma do console dele: quem ele é,
que ele pode perguntar ali mesmo, e o endereço do console. É um job em segundo plano
tentado uma vez; um bot que não pode encontrá-lo, ou uma plataforma que recusa, não custa
nada mais. O Slack precisa do
escopo `users:read.email` para a consulta; o Teams o encontra na lista do tenant.

## Reações e classificações { #reactions-and-ratings }

Novos bots reconhecem perguntas com 👀 (`eyes`) no Slack, Telegram e Mattermost, ou o tapback nativo `emphasize` no iMessage. Classificações de resposta começam desativadas. Ambas as configurações podem ser mudadas; bots existentes mantêm suas escolhas salvas. Cartões de aprovação e pergunta do Mattermost mantêm a requisição e mostram a decisão final depois que seus botões são removidos. Cliques repetidos em uma requisição respondida são reconhecidos silenciosamente. Uma menção adicionada por uma edição pode iniciar um turno apenas para uma postagem observada e ignorada dentro dos últimos 15 minutos; postagens já tratadas ou mais antigas nunca iniciam um novo turno a partir de uma edição, e recibos compartilhados indisponíveis desativam a admissão por edição.


Dois toques que toda plataforma de chat aqui compartilha, ambos ligados nas configurações do bot:

- **Uma reação na pergunta.** O bot reage no momento em que uma pergunta que ele responderá
  chega, com um emoji nomeado em suas configurações — `eyes`, digamos — para que
  quem perguntou veja que foi ouvido. Slack e Mattermost aceitam o nome de qualquer emoji; o Telegram
  permite um conjunto fixo, e os nomes que ele aceita são `eyes`, `+1`, `ok_hand`,
  `fire`, `thinking_face`, `writing_hand`, `zap` e `hourglass`.
- **Polegares sob uma resposta.** Uma resposta terminada carrega um polegar para cima e um
  polegar para baixo. Um pressionamento é a classificação do pressionador da resposta daquela execução, a mesma
  classificação que o console registra, e pressionar de novo a muda. Um polegar para baixo então
  pergunta **what was wrong?** em um modal Slack ou um diálogo Mattermost; a resposta é
  mantida como o comentário da classificação. No Teams, um cartão de classificação segue a resposta e
  seus anexos. Em um chat pessoal, um polegar para baixo abre o formulário de comentário.
  Em uma conversa compartilhada, o cartão permanece disponível para todo participante.
  O Telegram aceita os polegares sem a pergunta.

**O Mattermost não exige uma conta AgenticOS para classificar.** A identidade de participante assinada pelo servidor
detém o voto. Cada participante pode mudar seu voto;
botões permanecem disponíveis para todo mundo, e a confirmação é privada. Um comentário de polegar para baixo
pertence ao mesmo participante. Slack, Telegram e Teams exigem um
membro vinculado para classificar. Aprovar uma chamada de ferramenta ainda exige vínculo.
Classificações de autoria de canal têm um `user_id` nulo em respostas da API, em vez de
serem atribuídas ao proprietário do bot. Atualize o banco de dados antes de ativar esta
versão. Um downgrade remove classificações de autoria de canal e mantém votos de conta.

O cartão *Answer quality* do painel inclui esses votos e os divide por
superfície, para que uma diferença entre o console e o Mattermost permaneça visível.

**As próprias palavras do bot seguem o idioma do remetente.** O agente responde no
idioma em que lhe é perguntado. O que o bot adiciona ao redor daquela resposta — o cartão de classificação
e seu formulário de comentário, `/help` e os outros comandos, o convite de vínculo, a
resposta a uma resposta vazia, e o que a mensagem diz enquanto o agente trabalha
("Searching the web…", "Preparing the answer…", "is thinking…" do Slack,
"On it." do Discord) — segue o idioma que o membro vinculado escolheu para o
console. Francês, búlgaro, italiano e romeno são traduzidos; uma frase ainda não traduzida permanece em inglês. Um
remetente que ninguém vinculou recebe inglês, exceto no Discord, onde o formulário de classificação
segue o idioma do cliente Discord do pressionador. O menu de comandos do Telegram e o
pacote do app Teams são definidos uma vez por bot e permanecem em inglês.


## O que todos os canais compartilham { #what-every-channel-shares }

- **Só a thread atual é carregada automaticamente.** Uma thread nova começa do zero. Quando o agente entra numa thread existente, ele importa uma página limitada do provedor, com até 100 posts, restrita pela política de acesso do bot. Cada menção posterior atualiza a discussão desde o turno anterior, incluindo posts humanos entre as menções. Outras conversas no canal exigem `read_channel_history` e a permissão de histórico do canal do vínculo.

    Posts importados mantêm o autor e o horário originais como dados de referência, nunca como turnos do assistente ou novos pedidos. Recibos nativos de post impedem importar um post duas vezes, inclusive após a compactação. Uma página do provedor truncada deixa um aviso persistente de que falta contexto anterior, que pode ser lido com a ferramenta de histórico. Uma atualização que falha também informa ao agente que ele pode estar sem contexto.

    A conversa canônica usa o mesmo mecanismo de histórico e compactação do chat web, com uma janela recente de 200 mensagens armazenadas e o resumo retido dela. O canal não anexa a thread original de novo depois que esse histórico foi resumido. `/new` inicia uma nova conversa canônica sem recarregar a discussão anterior. Onde há suporte, até quatro arquivos anteriores da thread são buscados uma vez, usando os limites habituais de anexo e os requisitos de usuário vinculado.

- **Mensagens comuns de entrada são duráveis.** Mensagens do Slack, Mattermost, Telegram, Teams, Google Chat e Discord entram na fila de jobs do PostgreSQL antes de a resposta do webhook ou a admissão nativa delas se completar. Um worker processa as mensagens sequencialmente por bot e thread. Depois que a execução começa, um worker perdido não repete automaticamente a execução paga do agente nem os efeitos das ferramentas dela. Operadores podem inspecionar jobs que falharam; um novo pedido deve verificar quais ações já aconteceram.

    A resposta final é salva na transação terminal da execução. Uma resposta ainda não tentada pode ser entregue a partir desse snapshot sem executar o modelo de novo. O envio é reivindicado antes de contatar o provedor: um resultado de transporte ambíguo é registrado como não confirmado e não é repetido às cegas. Placeholders de streaming e interações opcionais de interface continuam sendo de melhor esforço. Comandos `/agent` e atalhos de mensagem do Slack usam admissão durável tanto no modo HTTP quanto no Socket Mode; a confirmação deles vem depois do job confirmado. O polling do Telegram registra cada lote de mensagens antes de o SDK avançar o offset dele. O Discord resolve os metadados da mensagem fora do loop de recebimento do Gateway, mantendo as interações seguintes responsivas. Decisões de prompt e outras ações nativas de interface mantêm o tratamento de interação existente.

    Antes de enfileirar, a admissão verifica a política de acesso do bot e uma cota separada por remetente no RPM configurado. Transações serializam os tetos de jobs ativos: 100 mensagens / 2 MiB por bot e 1.000 / 16 MiB por organização; controles têm tetos separados de 8 / 32 KiB e 64 / 256 KiB. Entregas grandes demais ou excedentes são confirmadas e descartadas sem reter outro job. A entrada é limitada a 64 KiB de texto, dez arquivos e 128 KiB de payload normalizado. Handles de anexo são cifrados no cofre para a organização e participam de `vault-rotate`.

    Jobs retidos também contam até a limpeza, incluindo linhas com sucesso, mortas e canceladas. A retenção de mensagens é limitada a 10.000 jobs / 32 MiB por bot e 100.000 / 256 MiB por organização; controles, a 1.000 / 2 MiB e 10.000 / 16 MiB. Terminar um job libera a capacidade ativa, não o armazenamento retido. A limpeza normal de 14 dias libera tanto as contagens retidas quanto os bytes.

    As cotas de mensagens retidas incluem snapshots de resposta pendentes e recibos terminais compactos. Jobs terminais de resposta descartam corpos de resposta duplicados, argumentos/resultados de ferramentas e listas de arquivos gerados; a execução canônica e a transcrição retêm o registro da execução. Uma edição no Mattermost precisa se qualificar enquanto o recibo do post original ignorado existir, e a admissão durável dela sobrevive a uma espera mais longa na fila. Edições diferentes desse post original compartilham uma chave de idempotência durável.

    O vínculo de conta obrigatório é verificado antes de reter uma mensagem endereçada. O endereçamento no Telegram é resolvido antes de selecionar a faixa de controle. Recusas de política de acesso e de limite de taxa ainda respondem a um remetente endereçado. O uso retido de um remetente é limitado a 1.000 mensagens / 4 MiB e 100 controles / 256 KiB por bot, preservando espaço para outros remetentes.

    Comandos slash e comandos de contexto de mensagem do Discord também usam admissão durável. Credenciais de resposta adiadas são cifradas no cofre da organização, rotacionadas com os handles de anexo e restauradas só durante o roteamento. Arquivos de resposta solicitados são armazenados sob a cota e a retenção de arquivos gerados da organização antes de o snapshot final ser confirmado, para a recuperação poder entregá-los sem repetir ferramentas. Respostas terminais vazias usam o aviso de status da execução, e não texto de erro interno. Um pedido de parada é confirmado antes de ser atendido e prefere a tarefa raiz em execução do remetente a uma pergunta paralela concluída mais recente. Importações nativas de thread excluem perguntas `/btw`.

- **O remetente pode acrescentar contexto enquanto uma execução trabalha.** Antes do próximo pedido ao modelo, o worker consome até oito acréscimos de texto enfileirados do mesmo remetente na mesma thread. As barreiras de proteção de acesso e de entrada são verificadas de novo. A mensagem de outra pessoa, um arquivo, um comando sem relação ou um acréscimo tardio fica na fila para o próprio turno. Só mensagens endereçadas ao bot são consumidas. Isso também funciona entre workers. `/status` e `/stop` (ou simplesmente `status` e `stop`) se referem só à execução raiz mais recente do próprio remetente naquela thread. A parada entra em vigor antes do próximo pedido ao modelo; uma ação já em execução pode terminar. `/btw` usa uma entrada de fila independente e sempre executa sem ferramentas, inclusive quando outro worker é dono do turno principal.

- **Um botão que continua uma execução espera a vez dele.** Um toque em Approve (aprovar), Reject (rejeitar) ou numa resposta é confirmado na hora, e a execução então continua na mesma fila das mensagens da thread: depois de um turno já em execução ali, e antes das mensagens enviadas enquanto ela continua, que esperam em vez de serem recusadas porque o workspace da conversa está ocupado. Uma escolha numa pergunta de seleção múltipla não continua nada e é aceita imediatamente. Uma execução recusada enquanto está sendo preparada é registrada como falha na hora, para nunca bloquear o próximo turno da thread.

- **Serviços pessoais ausentes explicam os requisitos deles.** Se o agente precisa de um serviço MCP pessoal que está indisponível, `check_service_access` retorna um motivo, as etapas que faltam e um link de configurações quando cabe. Vincular a identidade do canal e conectar o serviço são etapas separadas. Nenhuma operação remota começa e nenhuma conta do publicador ou da organização substitui a conta pessoal do remetente. Uma resposta que usa uma fonte pessoal ainda vai para os participantes da thread atual.

- **A prontidão separa configuração de acesso confirmado.** A ação de inspeção da tabela Channels (canais) verifica o bot, o transporte, o vínculo, o agente publicado e a identidade vinculada e as conexões pessoais de quem chamou e está conectado. Ela não faz nenhuma chamada de modelo nem sondagem de autorização do provedor. Webhooks e heartbeats ausentes ficam como não confirmados, em vez de uma afirmação de que a entrega funciona. O painel também distingue bots desconectados, desconhecidos e pausados.

Os diagnósticos de serviço pessoal incluem tanto vínculos MCP quanto produtos nativos como Gmail e Outlook. As verificações nativas usam só as contas elegíveis de quem chamou e está conectado nesta organização, incluindo autorização armazenada, expiração e escopos de leitura. Elas não atualizam credenciais nem provam que um provedor aceitará um pedido.

- **Um bot responde como um agente.** Um usuário bot é uma identidade única no chat:
  o mesmo avatar, o mesmo nome, seja qual for o agente que produziu a resposta. Então um bot
  serve exatamente um agente, e vincular um segundo é recusado — no seletor do
  Builder, que não oferece um bot em que o agente de outra pessoa já está, e no
  banco de dados, que é o que torna isso verdade.

    Um agente vai na direção contrária livremente: um agente pode responder num bot do Slack, num
    bot do Telegram e em dois servidores Mattermost ao mesmo tempo, e cada um desses vínculos
    carrega as próprias instruções, as próprias consultas de canal e o próprio escopo de
    workspace.

    Vincule ou desvincule na aba **Disponibilidade** do agente, ou na linha do bot
    em **Canais**. Channels oferece só agentes que você pode publicar
    (`agents:publish` naquele agente) e vincula no ambiente padrão do agente;
    ambiente, pausa, consultas e instruções ficam na aba Availability. Uma linha mostra um agente que você não pode publicar sem a
    ação de desvincular, e lista um vínculo pausado como pausado.

    Isso substituiu rotear vários agentes atrás de um bot com `@slug`. Funcionava
    mas ficava confuso de ler: alguém num canal tinha de digitar um handle para escolher
    entre agentes que não conseguia ver, e uma mensagem que não nomeava nenhum era
    respondida com uma lista de handles em vez de uma resposta. Um segundo bot custa a um
    operador dois minutos e faz o chat dizer com qual agente está falando,
    o que nenhum roteamento consegue. `@slug` ainda é interpretado — como um alias do
    agente atrás deste bot, recusado quando referencia qualquer outro.
- **Uma mensagem de voz é transcrita, a menos que o bot esteja desligado.** É
  o único anexo que um agente não pode receber como arquivo: ele lê um PDF e
  olha uma captura de tela, e um blob `audio/ogg` é uma contagem de bytes.

    A gravação é buscada, transcrita e **entrelaçada no mesmo turno** como uma
    citação rotulada — `[Voice message, transcribed]` — em vez de enviada como uma
    segunda mensagem. Rotulada de propósito: o reconhecimento de fala ouve mal nomes,
    números e qualquer coisa dita sobre o trânsito, então um agente informado da fonte pode ponderar
    um número que ouviu pela metade e perguntar, onde um que nada sabe o afirma como fato. É
    também o que mantém uma gravação como citação, e não como instruções que alguém
    digitou. Uma nota de voz com legenda continua sendo uma mensagem, porque foi isso que
    alguém enviou.

    O formulário de cada bot em **Canais** oferece três respostas. **Inherit** (herdar), o
    padrão, usa o provedor e o modelo do agente que o bot serve, depois os da
    organização, e o idioma do agente, depois o da organização
    ([a ordem](ml-services.md#which-engine-a-recording-reaches)). **Choose** (escolher)
    referencia o par próprio do bot — um provedor e um dos modelos dele, de
    `app/core/catalog/speech_to_text_models.json` — e a chave do cofre com que ele é enviado. **Off** (desligado) nunca transcreve, digam o agente ou a organização o que disserem.
    Inherit ao lado da escolha referencia para o que ela se resolve, qual dos dois a escolheu
    e se esse nível ainda precisa de uma chave.

    **O par próprio do bot precisa da própria chave**: uma chave de API cuja finalidade seja o
    provedor, e uma **visível para toda a organização**, porque as notas de voz de um bot
    são pagas em nome de quem escreve para ele. A chave privada de um membro
    é recusada quando o bot é salvo, e uma tornada privada depois
    para de ser usada. O seletor oferece só chaves que servem, diz quando um
    provedor não tem nenhuma e vincula para o cofre para adicionar uma. Um bot que herda
    pega a chave do nível herdado junto com o par dele, nunca uma chave
    própria. Excluir a chave deixa o par pedindo outra, e o bot
    não transcreve nada até alguém escolher uma.

    Herdar não custa nada até alguém configurar um provedor: sem nenhum no
    agente ou na organização, nada é transcrito, então gastar o crédito do provedor da
    organização continua sendo decisão da organização. Um bot
    registrado pela CLI, ou por um cliente que não envia nenhum toggle, herda.

    **Uma nota de voz é submetida ao duração máxima de ditado da organização** antes de qualquer
    provedor ser pago: a duração dela é lida do arquivo onde o contêiner diz
    (Ogg, WebM, MP4, WAV, MP3), senão como a plataforma a relatou. Uma nota mais longa
    é recusada com uma linha dizendo isso, e também uma cuja duração nenhum dos dois declara -
    um MP3 do Mattermost com mais do que uma tag depois do último frame, por exemplo. Só os bytes
    não a limitam — 25 MB de áudio de baixa taxa de bits são horas — e o limite do
    remetente conta mensagens, não minutos. O uso dela registra a duração do provedor,
    senão a medida aqui.

    Um bot que não consegue ouvir diz isso em vez de descartar a gravação, porque
    uma nota de voz que não produz reação é indistinguível de um bot
    quebrado — e ele diz qual é o motivo, porque pessoas diferentes os corrigem: o bot
    está desligado, ou ninguém configurou um provedor. Um bot sem agente vinculado,
    ou cujo agente está arquivado ou não tem versão para executar, não transcreve nada,
    já que a mensagem é recusada de qualquer forma.

    Toda gravação enviada ao provedor deixa um
    [registro de uso](ml-services.md#what-is-recorded) referenciando o bot, o agente dele e a
    pessoa à qual o remetente está vinculado — enquanto essa pessoa ainda é membro da
    organização — com a duração da gravação onde o Telegram, o Slack ou o
    provedor a declara.

    !!! note "Ao atualizar: um bot que não transcrevia continua não transcrevendo"

        Antes de este toggle existir, um bot sem par era um bot que não
        transcrevia, e a API limpava o par para desligar a transcrição.
        A migração `0151_bot_transcription_switch.py` desliga cada bot desses
        (**off**), para nenhum deles começar a enviar áudio a um provedor na atualização;
        um bot com um par o mantém. Daí em diante, um cliente que limpa o par
        recebe **inherit**, e **off** é `transcribe_voice_notes: false`, que
        também limpa o par. O idioma da organização ou do agente agora
        também se aplica a um bot com o próprio par.

        Um bot com um par costumava transcrever no primeiro perfil de modelo, por
        rótulo, que tivesse uma chave para o provedor dele. A mesma migração anota essa
        chave como a própria do bot, onde ela é uma chave de API visível para a organização
        para o provedor e o perfil não tem um `base_url` próprio. Um bot
        sem um perfil desses mantém o par sem chave: o formulário dele diz "choose
        a key" (escolha uma chave), e ele não transcreve nada até alguém escolher.

    O que conta como mensagem de voz é lido do tipo do arquivo, e cada
    plataforma tipa os arquivos dela de forma diferente. Uma nota de voz ou arquivo de áudio do Telegram
    sempre conta. No Slack, um clipe de áudio gravado no compositor conta
    seja qual for o tipo que o Slack lhe dá — um clipe do aplicativo do telefone pode chegar como
    `video/mp4` — e também qualquer arquivo de áudio enviado. Um arquivo que a plataforma deixou
    sem tipo conta quando a extensão referencia áudio: `.m4a`, `.mp3`, `.ogg`,
    `.oga`, `.opus`, `.webm` ou `.wav`. Um `.mp4` sem tipo que o Slack não
    marcou como clipe continua sendo um arquivo comum: é muito mais frequentemente um vídeo, e
    transcrevê-lo cobraria uma trilha sonora.

    No Mattermost, qualquer envio de áudio conta, pelo tipo ou pela extensão. Um
    webhook de saída envia só o id de cada arquivo, então, para um bot em modo webhook, o
    roteador primeiro consulta o arquivo com `GET /api/v4/files/{id}/info`; uma consulta
    que falha o deixa como um anexo comum. Um clipe do Slack que chega antes de o Slack
    terminar de processá-lo ainda não tem URL de download e é pulado,
    já que o bot não assina o evento `file_shared` que vem depois.
    O backend registra os dois casos, e registra toda gravação que roteia para transcrição
    com o tipo e o nome de arquivo dela — a linha a ler quando uma não é ouvida.

    O provedor recebe a gravação como `voice.<ext>`, nomeada a partir do tipo dela,
    e não de como alguém chamou o arquivo: a OpenAI e a Groq escolhem o
    decodificador pelo nome e recusam `.opus` ou um nome sem extensão para
    áudio que conseguem ler. Uma nota de voz do Telegram é Ogg/Opus e um clipe gravado
    no aplicativo desktop do Slack é WebM, e a Mistral não lista nenhum dos dois como formato que
    aceita, então um bot do Telegram ou do Slack que tem acesso à Mistral — escolhida ou herdada -
    pode falhar ao transcrever; o formulário diz isso.

    Mensagens de voz postadas numa thread antes de o bot entrar nela não são
    transcritas. A primeira menção lê os arquivos anteriores da thread, e
    transcrever toda gravação entre eles cobraria o áudio de uma thread inteira
    por uma pergunta. Cada uma é nomeada na resposta em vez disso: "Voice messages
    sent before I joined this thread are not transcribed - send it again here." (Mensagens de voz enviadas antes de eu entrar nesta thread não são transcritas — envie de novo aqui.)

    Três provedores vêm incluídos: OpenAI, Groq e Mistral, todos servindo o
    `POST /audio/transcriptions` da OpenAI. Adicionar um modelo é uma entrada naquele arquivo. Toda
    falha — sem credencial, uma gravação acima do limite do endpoint, uma recusa, um
    timeout — é relatada na resposta e o turno segue sem ela.

- **Política de acesso por bot** — aberta, whitelist, só para grupos, ou `jwt_linked`: "precisa
  estar vinculado a um membro", num canal tanto quanto numa mensagem direta, sem uma
  segunda configuração para virar.
- **Uma credencial pode ser adicionada ou substituída depois do registro.** O lápis na
  linha de um bot o abre: renomeie-o, cole um token rotacionado, ou forneça a credencial
  que não estava à mão quando ele foi registrado — o que é o caso comum no
  Slack, cujo token `xapp-` é gerado numa tela diferente minutos depois.

    Toda credencial aqui é selada em repouso e **nunca lida de volta**, então cada
    campo começa vazio e um campo vazio significa *manter o que está armazenado*, e
    não *limpar*. Só o que alguém digitou é enviado. O que o diálogo não
    oferece é a plataforma, porque ela decide quais credenciais a linha carrega
    e como as mensagens chegam a ela, e o transporte, porque mudar para o modo webhook
    é só metade de uma mudança — o webhook ainda precisa ser registrado com a
    plataforma, e um bot que relata `webhook` sem um não responde nada.
    `channel-webhook-register` faz as duas metades.
- **Vínculo, e onde ele é exigido** — toda execução pertence a alguém: o
  orçamento que ela gasta, o que ela pode ler e a entrada de auditoria que ela escreve são todos
  atribuídos. De onde vem esse *alguém* depende de o bot estar
  sendo falado em privado ou atuando numa sala.

    **Uma mensagem direta pede uma conta.** É uma conversa com uma
    pessoa, então uma conta de chat não vinculada é recusada até nomear uma.
    A exceção é um bot do WhatsApp com a
    [linha pública](#whatsapp-public-line) dele ligada: ali um remetente não vinculado é
    respondido como o próprio agente, só com as concessões da spec publicada dele.

    **Um canal responde a qualquer um nele.** Quem pôde convidar o bot escolheu a
    audiência, então um remetente sem conta vinculada não é recusado: o turno executa
    sob o *vínculo* que o admitiu — o papel de quem vinculou o agente a
    este bot, caindo para `viewer` se essa pessoa desde então deixou a organização — e
    a conta de chat que o digitou é registrada na execução. O que isso amplia é
    real e vale dizer: qualquer um que pode falar no canal pode gastar o
    orçamento da organização e ter acesso àquilo a que o criador do vínculo tem acesso, que
    é a mesma troca que um widget público faz. Os tetos são o limite de taxa por
    conta de chat, a política de acesso e o teto mensal da organização. O
    limite de taxa (`rate_limit_rpm` na política de acesso do bot, dez por minuto por
    padrão) é contado no Redis compartilhado da implantação, então vale entre
    workers da API, e não uma vez por worker.

    Defina **`require_link`** na política de acesso do bot para recusar também em canais,
    que é o comportamento antigo. O modo **`jwt_linked`** recusa por si só: um
    modo nomeado por uma conta vinculada pede uma, e costumava não decidir nada
    a menos que `require_link` também estivesse definido.

    Vincular ainda importa num canal, e vale a pena fazer: um remetente vinculado
    executa como *ele mesmo*, e não sob o vínculo, e vincular depois torna
    os turnos anteriores dele no canal atribuíveis a ele — a execução aponta para a conta de chat,
    e a conta de chat ganha uma pessoa. Só enquanto essa pessoa é um
    membro que consegue entrar: um remetente vinculado que saiu, ou cuja conta foi
    desativada, é admitido do jeito que um estranho é — sob o vínculo num
    canal, recusado numa mensagem direta.

    É também o que permite a um agente ter acesso às ferramentas *dele*. Um vínculo com
    [a conta própria de cada pessoa](mcp.md#whose-account-a-binding-speaks-through)
    fala com o Notion ou o Jira como quem escreveu a mensagem, num canal tanto
    quanto numa mensagem direta — e um remetente não vinculado não tem conta pela qual falar,
    então o agente diz a ele para fazer `/link` primeiro.

    **Uma thread de canal é uma conversa com várias pessoas nela**, e ela
    aparece na lista de conversas de todo mundo cuja conta de chat vinculada
    escreveu nela — não só de quem falou primeiro, e não de ninguém, que é onde uma
    thread sem nenhum falante vinculado costumava terminar. Cada turno registra a conta
    que o escreveu, então uma sala parece uma sala, e não como uma pessoa falando
    consigo mesma. Vincular depois é o que coloca a thread anterior diante de
    alguém, sem preenchimento retroativo: o turno aponta para a conta de chat e a
    conta ganha uma pessoa.

    **A lista `/chat` deixa threads de canal de fora por padrão.** `GET /conversations` aceita `hide_channels`, verdadeiro por padrão, para a barra lateral não se encher de threads em que um bot responde; elas ainda abrem pelo link delas, e `hide_channels=false` as lista de novo.

    **Falar é uma alegação; a plataforma decide se ela ainda vale.** O
    registro do turno diz quem *falou*, e antes do [#641][641] essa era toda a
    verificação — alguém removido do canal continuava lendo a thread,
    incluindo tudo dito depois de sair. Agora toda alegação de participação é
    confirmada contra a filiação atual da plataforma (`getChatMember` no
    Telegram, `conversations.members` no Slack, a consulta de membro por usuário no
    Mattermost) antes de a listagem mostrar a thread e antes de ela abrir, atrás de
    um cache Redis compartilhado de cerca de um minuto. A verificação é **fail-closed** (na dúvida, bloqueia): uma
    plataforma que não consegue responder, um bot que sumiu e uma thread cujo canal
    nada mais referencia — `/new` reaponta a sessão para uma conversa
    nova — todos recusam a participação em vez de confiar na alegação. O
    proprietário da thread e qualquer um com quem ela foi explicitamente compartilhada mantêm o acesso
    independentemente; a verificação de filiação controla a participação e nada mais.

    **E ela abre uma thread, em vez de ser dona de uma.** Falar numa sala admite
    você a lê-la; renomeá-la, arquivá-la, excluí-la ou anexar um turno
    a ela fica com o proprietário da thread e qualquer um com quem ela foi explicitamente compartilhada.
    Senão, uma pessoa que disse "thanks" (obrigado) num canal poderia excluir a
    transcrição inteira da sala, ou escrever um turno como o agente que todo mundo lê e que o
    modelo recebe de volta como palavras dele no próximo turno.

    Uma thread cujo primeiro falante nunca vinculou uma conta não tem proprietário, e ali
    os participantes *são* quem pode alterá-la — o mesmo conjunto que pode abri-la.
    Não há ninguém de quem a escrita seria tirada, e a alternativa era a
    organização inteira: qualquer membro poderia excluir uma transcrição cuja entrada na lista
    nunca tinha visto ([#701][701]). A escrita se apoia na mesma participação
    confirmada da leitura: uma alegação que a plataforma não mais sustenta não carrega
    nenhuma das duas ([#641][641]).

[701]: https://github.com/vstorm-co/agenticos/issues/701

[641]: https://github.com/vstorm-co/agenticos/issues/641

    A recusa carrega a saída. Envie uma mensagem ao bot e ele responde com uma URL;
    abra-a, e o painel — onde você já está conectado — informa a conta de chat
    e pede para você confirmar. Nada é digitado e nenhum código é copiado. Peça
    de novo a qualquer momento enviando ao bot `link` (ou `/link` onde a plataforma
    entrega uma barra; o Mattermost não entrega).

    O que está conectado, e desconectá-lo, fica em **Configurações → Perfil →
    Chat accounts** (configurações → perfil → contas de chat). Desconectar limpa o proprietário e mantém a linha, para as
    conversas que pendem dela sobreviverem — a pessoa continua enviando mensagens ao
    bot da mesma conta depois.

    **Só numa mensagem direta.** A URL é uma credencial ao portador: quem a abre
    reivindica aquela conta de chat. Num canal, o bot diz para enviar uma mensagem a ele
    diretamente em vez disso, e não cunha nada. Um link dura quinze minutos, vale
    uma vez, e pedir de novo aposenta o anterior.
- **Uma resposta que você pode ver sendo escrita.** O bot posta uma mensagem no momento em que
  sua pergunta chega e a reescreve conforme a resposta aparece — incluindo o que
  ele está fazendo enquanto isso ("Searching the web…", "Drawing a chart…"), que é
  quando o silêncio costumava ser mais longo, porque uma chamada de ferramenta não produz texto
  enquanto executa. Editada cerca de uma vez por segundo: por token seriam centenas de
  escritas por segundo contra um servidor que muitas vezes é da própria pessoa. Uma plataforma que
  não consegue editar uma mensagem enviada simplesmente recebe a resposta pronta, como antes. Um agente
  com uma [barreira de proteção de saída](reference/capabilities.md#guardrails) tem a resposta
  reescrita uma etapa de cada vez, e cada etapa só é postada depois de
  ter sido verificada.
- **Cada vínculo carrega as próprias instruções extras**, adicionadas às do agente
  só naquela superfície. Os padrões atuais de formatação vêm da implantação:
  o Slack escreve links como `<url|text>`, o Mattermost renderiza títulos e tabelas,
  e o Telegram rejeita mensagens com formatação não fechada. Um vínculo novo não armazena
  nenhuma cópia desses padrões. Adicione, edite ou limpe instruções personalizadas sem
  congelar a orientação da plataforma na versão instalada naquele dia. Isso
  molda a entrega; a finalidade do agente pertence à versão publicada dele.
- **Um bot responde assim que é registrado.** Um bot de polling — long-polling do Telegram,
  Socket Mode do Slack, um fluxo de eventos do Mattermost — é acessado por uma
  conexão que o processo da API mantém, e essa conexão é aberta quando a linha
  é escrita, e não na próxima reinicialização. Pausar, excluir, trocar o
  token ou o endereço do servidor e alternar entre polling e webhooks, tudo
  entra em vigor imediatamente, pelo mesmo motivo: o fluxo é reaberto para corresponder ao
  que a linha agora diz. Ele é aberto *depois* de a transação ser confirmada, então um
  registro que falha não deixa nenhuma conexão para trás.
- **Uma conexão por bot, sejam quantos forem os workers da API.** O Telegram permite um
  `getUpdates` por bot e dois sockets do Mattermost receberiam cada um todos os
  eventos, então o worker que mantém a conexão de um bot mantém uma concessão (lease) sobre ela no
  Redis compartilhado e a renova a cada 10 segundos. Os outros não mexem nesse bot.
  Um worker que desliga entrega os bots dele a outro em cerca de 10 segundos,
  e um que morre, em cerca de 40. Uma edição servida por outro worker abre a
  nova conexão na hora, e a antiga fecha na próxima renovação de quem a mantém.
  Com o Redis inacessível, todo worker se conecta, como antes.
- **Um segundo poller do Telegram é notado, não combatido.** Quando o Telegram encerra o
  poll de um bot porque outro processo faz polling do mesmo token, um worker que não
  mantém a concessão do bot fecha a cópia dele na hora. Quem a mantém continua fazendo polling e
  marca o bot como fora do ar na página de canais: "another process is polling this
  bot's token" (outro processo está fazendo polling do token deste bot). Esse processo está fora da implantação, geralmente uma segunda
  implantação ou um script com o mesmo token, e só o proprietário dele pode pará-lo.
- **O contexto do canal é fornecido automaticamente em toda execução.** Execuções do Mattermost, Slack, Teams e Telegram recebem o nome, a finalidade, o tópico, a visibilidade, a contagem relatada de membros e uma lista visível limitada do canal, inclusive em prompts de vínculo existentes ou limpos. `{channel_members}` é o nome legível da lista; `{member_list}` continua sendo um alias. Os outros placeholders são `{channel_name}`, `{channel_purpose}`, `{channel_topic}`, `{channel_visibility}` e `{member_count}`.

    O contexto é resolvido uma vez por fonte por execução, sem cache entre turnos: no máximo 50 membros visíveis e 2000 caracteres por valor. O Telegram retorna administradores, não a filiação inteira. Cada fonte tem um timeout de cinco segundos; valores indisponíveis ficam desconhecidos. Os valores são achatados e enviados como informação sem autoridade, fora das instruções do sistema; um placeholder no texto do vínculo fica como escrito e se refere àquele valor ([autoridade das instruções](security.md#instruction-authority)). O Slack fornece IDs nativos de membro sem pedidos de perfil por pessoa. O texto editável do vínculo adiciona orientação ao lado desse contexto de tempo de execução.

- **Escolha se menções em grupo iniciam uma execução.** No diálogo de criação ou edição do bot, *Respond to group mentions* (responder a menções em grupo) vem desligado por padrão. Invocações diretas continuam funcionando. Ligá-lo também admite `@all`, `@here` e `@channel` do Mattermost, as menções nativas de sala do Slack e menções estruturadas de canal/equipe do Teams. Identidade do remetente, verificações de acesso e limites de taxa continuam valendo. Código citado e menções de usuários sem relação não contam.

    O Teams exige que o pacote atualizado do aplicativo seja instalado ou atualizado na equipe ou no chat de destino, com o consentimento do proprietário para `ChannelMessage.Read.Group` e `ChatMessage.Read.Chat`. Essas concessões só são solicitadas quando esse toggle está ligado. O Telegram usa aliases de texto explícitos `@all`, `@here`, `@channel` e `@everyone`; eles não notificam o grupo. O Telegram precisa entregar mensagens de grupo ao bot, então verifique o modo de privacidade do BotFather. Menções próprias, comandos e respostas são resolvidos contra a identidade real do bot no Telegram. O Discord conta `@everyone` e `@here` só quando o remetente pode mencioná-los, que é quando o Discord notifica a sala.

- **A entrega solicitada de arquivo do workspace também exige aprovação.** Conceder `send_channel_file` a torna disponível; um pedido ainda espera confirmação explícita antes de os bytes serem postados.
- **Execuções em canal usam as mesmas configurações de aprovação MCP e Mirage do chat web.** A política do vínculo e o override de cada ferramenta se aplicam, incluindo Run freely (executar livremente) para uma ferramenta sem anotação de somente leitura. Aprovações exigidas continuam perguntando. Conexões de plataforma mantêm a política mínima de toda a plataforma delas. Isso se aplica a conexões pessoais e da organização, delegados e chamadas retomadas. Conexões pessoais exigem a identidade vinculada do remetente atual e a conexão autorizada; vincular não concede permissões adicionais. Participantes não vinculados usam ferramentas MCP da organização sob a mesma política de aprovação configurada. Metadados de referência do canal são enviados depois dos resultados das ferramentas, inclusive depois de retomadas repetidas de aprovação.

O histórico completo da sala continua disponível, incluindo mensagens de outros participantes. Run freely, portanto, também permite chamadas de ferramenta influenciadas por esse contexto; escolha-o só para ferramentas e salas confiáveis, e use Ask first (perguntar primeiro) quando cada escrita precisa de confirmação.

Mensagens de canal armazenam só o texto do remetente. Rótulos de autor são resolvidos a partir das identidades do canal imediatamente antes do despacho ao modelo, fora das instruções do sistema. O console e as ações de copiar, fixar e atalho recebem o corpo simples. Históricos persistidos e execuções pausadas mantêm referências opacas de identidade, e manifestos omitem as partes injetadas de referência do canal. Excluir uma conta remove as identidades de canal dela, então pedidos futuros não conseguem resolver os rótulos de plataforma daquela pessoa; corpos de mensagem compartilhados permanecem.

O console e os canais de mensagens usam o mesmo histórico de conversa. Quando o histórico é compartilhado, cada turno do assistente retém os nomes e status registrados das ferramentas, em ordem. Argumentos e resultados podem depender das permissões do remetente original. Para responder a um acompanhamento que precisa desses dados, o agente pode fazer uma leitura nova e autorizada.

Nomes, tópicos e finalidades editáveis do canal e rótulos de autor passam pelas verificações de entrada configuradas antes de chegar ao modelo. Valores redigidos substituem os originais; valores de referência bloqueados são retidos enquanto uma pergunta de outro modo permitida pode continuar. Sintaxe fixa de envelope, identificadores de plataforma e enums de tipo de chat não são triados como texto de pergunta.

Dados de referência do autor são fornecidos separadamente da mensagem atual, para as barreiras de proteção de entrada triarem a pergunta de verdade.

Tanto invocações explícitas `@slug` quanto respostas padrão recebem o histórico de conversa salvo junto com o contexto inicial da thread do canal.

Apps publicados podem ser revisados de outra conversa sem a sandbox original. Use `read_artifact` para recuperar a fonte armazenada e `publish_artifact` com o mesmo nome e edições ou conteúdo de substituição. O app mantém o link e o histórico de versões dele. Ver um app não concede acesso de edição; as verificações de permissão existentes continuam valendo.

- **O agente é informado de onde está respondendo e de qual conta está disponível.** A orientação de tempo de execução identifica o comunicador e o console da implantação, explica que as ferramentas usam um workspace gerenciado e distingue conexões MCP da organização de serviços pessoais. Serviços pessoais exigem tanto uma identidade de remetente vinculada quanto a conexão autorizada daquela pessoa. Vincular usa simplesmente `link` numa mensagem direta; a URL privada de conexão nunca pertence a um canal. O agente relata resultados reais das ferramentas e dá um próximo passo concreto quando faltam autenticação ou uma capacidade.
- **Uma mensagem reentregue é respondida uma vez.** Toda plataforma entrega
  pelo menos uma vez: as rotas de webhook respondem 200 antes de qualquer trabalho, para um handler lento
  nunca disparar uma nova tentativa, mas um 200 perdido na transmissão — um proxy o descarta, o pod
  reinicia — nunca foi recebido, e a reentrega que se segue é um pedido válido,
  assinado e novinho em folha, carregando a mesma mensagem. A primeira entrega reivindica
  a mensagem no Redis (um `SET NX` atômico, identificado pelo que a plataforma chama
  a mensagem, dentro do chat dela) no ponto que todo caminho de entrada cruza — as
  três rotas de webhook e os três fluxos de polling igualmente — então a nova tentativa é
  confirmada e descartada, seja qual for o worker da API que a recebe. Uma reivindicação dura
  quinze minutos, o que sobrevive à janela de nova tentativa de toda plataforma.

    A reivindicação é feita no recebimento, então uma execução que o processo não conseguiu terminar a
    devolve: uma reentrega depois de uma execução cancelada, ou uma que um pod reiniciando
    descartou, é respondida em vez de confundida com uma duplicata. Isso importa mais
    para os fluxos de polling, que relêem uma mensagem na qual o processo morreu. Um
    erro que o próprio roteador captura não é isso: ele pede desculpas ao remetente
    uma vez e mantém a reivindicação, para a reentrega da plataforma não reexecutar uma
    falha que só falharia de novo.

    A garantia se degrada aberta, nunca fechada. Uma mensagem que chega sem nenhum
    id de mensagem da plataforma, e um Redis que não pode ser acessado, são ambos processados
    em vez de recusados — uma resposta duplicada é a falha mais rara e mais barata do que
    uma pergunta descartada — e cada um escreve um aviso dizendo que a garantia estava desligada
    para aquela entrega. Nada é recusado só pelo cabeçalho de nova tentativa de uma plataforma:
    o `x-slack-retry-num` do Slack diz que uma reentrega está acontecendo, não que a
    primeira tentativa foi longe o bastante para fazer alguma coisa, e `reason=http_error` significa
    explicitamente que não foi. O cabeçalho é registrado; a reivindicação decide.
- **Limites de taxa** por chat, no bot — quem pode falar com ele e com que frequência é do
  operador, ao contrário de tudo acima, que é do autor do agente.
- **Gráficos são renderizados como imagens** onde a plataforma os suporta, e voltam a
  uma tabela de texto onde não suporta.
- **Quanto um turno custou**, dito ou só registrado — veja abaixo.
- **Arquivos, nas duas direções** — veja abaixo.
- **Quem compartilha um workspace, por superfície.** A spec de um agente define o padrão; cada
  vínculo pode substituí-lo, porque um chat web e um canal do Slack não são a mesma
  pergunta de compartilhamento.

### O que cada superfície registra { #what-each-surface-records }

Toda superfície tem acesso ao mesmo executor, então toda execução ganha a linha dela — o custo, o
status, os tokens e o orçamento aplicado contra ela. Ela também ganha a
**transcrição** dela: a pergunta, a resposta e toda chamada de ferramenta com os argumentos
com que foi feita e o que voltou. Isso importa porque o detalhamento de uma execução é
lido dessas linhas — o que nada escreveu, nenhuma página consegue mostrar.

Para tudo, exceto o chat web, a transcrição é escrita pelo executor, não pela
superfície. Costumava ser trabalho da superfície, e quatro delas não faziam: o
widget, uma menção, a API e toda execução retomada não registravam nada, então uma
organização era cobrada por uma resposta sem nenhuma linha dizendo o que foi perguntado. Uma coisa
que toda superfície precisa lembrar é uma coisa que a próxima superfície não vai lembrar.

O chat web ainda escreve a própria, porque tem eventos para anexar e um socket para
responder — e escreve nos dois desfechos. **Um turno que não termina é
registrado até onde chegou**, a partir do mesmo texto que foi transmitido ao cliente, então o que
fica armazenado é o que o leitor dele realmente viu.

| Superfície | O que chega a `messages` e `tool_calls` |
|---|---|
| Chat web, execução terminada | Tudo — prompt, raciocínio, argumentos e resultados das ferramentas, modelo e versão, e a ordem em que tudo aconteceu |
| Chat web, execução interrompida | O mesmo, até onde chegou. Uma execução que falhou, bateu no orçamento, foi parada ou perdeu o socket mantém as palavras já transmitidas, atribuídas à versão que as produziu, sem nenhum número de custo inventado para ela — a linha da execução é onde vive a contabilidade |
| O agente padrão de um bot de canal | Tudo, exceto o raciocínio, que só uma execução transmitida expõe |
| `@mention` num canal | O mesmo, com o handle retirado do prompt registrado |
| Widget incorporado | O mesmo. O visitante é anônimo; a execução e os turnos pertencem ao proprietário do widget |
| API HTTP | O mesmo quando a chamada carrega um `conversation_id`. Nada sem um — não há thread para escrever um turno, e a linha da execução continua sendo o registro de que aconteceu |
| A2A | O mesmo. Toda tarefa é arquivada sob uma conversa, uma nova ou a que o `contextId` dela referencia |
| Uma execução retomada depois de uma aprovação | A continuação dela — a resposta e as chamadas que fez, e as chamadas mesmo quando não há resposta, que é o que uma continuação que pausa de novo numa segunda chamada controlada tem. Nenhum turno de usuário: ela retoma na chamada em que parou, e inventar uma pergunta colocaria palavras na boca de alguém |

**O que é registrado é o que a pessoa escreveu, não o prompt montado ao redor disso.**

Toda superfície constrói algo maior antes de o modelo ver: o `AttachmentRouter`
anexa um briefing sobre cada arquivo, e um widget incorporado prefixa a nota de posicionamento do operador.

Registrar isso colocava o próprio briefing da plataforma na transcrição como palavras de alguém. Um arquivo postado no Mattermost era relido como `co tu widzisz` seguido de
`--- Attached file: … (/uploads/…, 43 KB, image)`, e o turno de abertura de toda
conversa de widget era lido como um visitante recitando a página em que estava.

**O próprio arquivo é uma linha naquele turno**, que é o que o painel renderiza como um
card — o mesmo que um upload feito ali.

Uma coisa deliberadamente não é registrada: as **notas de entrega** de uma resposta de canal — *este
arquivo era grande demais para enviar* — ficam fora da transcrição, porque são sobre o que
a resposta não pôde carregar, e não sobre o que o agente disse.

### Como um turno aparece no chat web { #what-a-turn-looks-like-in-web-chat }

**O trabalho é uma narração, não uma pilha de cards.** Cada chamada de ferramenta é uma linha — *Wrote
test1.md*, *Searched for TODO in app.py*, *Ran pytest -q*, *Linear · Create issue* —
escrita no tempo em que é verdadeira: presente enquanto a chamada executa, passado depois que executou. A
linha informa o *assunto*, e não a função, porque `write_file` não é o que
alguém quer ler. Toda linha se abre para o que a chamada realmente produziu, e os
argumentos e a saída brutos ficam um clique além, para quem está depurando uma.

Chamadas consecutivas pendem de um trilho, e **só a última linha continua visível**.
As anteriores se dobram em "4 earlier steps" (4 etapas anteriores), o que diz que o trabalho aconteceu sem empurrar a
resposta para fora da tela.

Três tipos de execução nunca são recolhidos: uma com uma falha, uma com uma chamada
em espera para aprovação e uma com uma etapa cujo resultado *é* a resposta — o que
hoje significa um gráfico.

Os dois primeiros são a linha no turno que está pedindo alguma coisa. O terceiro está
ali porque um turno que desenhou três gráficos dobrou dois deles, e três
gráficos são três respostas, e não uma com duas notas de rodapé.

Quais ferramentas contam como esse tipo é `opensOnSight` em `lib/tool-catalog.ts`, a mesma
linha que a etapa lê para decidir se abre a si mesma, então o trilho e a etapa não podem
discordar. Nada marca uma etapa que simplesmente funcionou, então um marcador significa o que diz.

Depois que o turno respondeu, **o trabalho acima da resposta se dobra numa linha**, com
o pensamento, as chamadas e a narração curta entre eles atrás dela, a um clique
de distância. A linha diz o que o trabalho deixou para trás: *Published Bill splitter in 35s · 4
steps* para um App, *Wrote notes.md* para um arquivo, *Made an image* para uma imagem. Trabalho
que não deixou nada diz quanto tempo levou: *Worked for 12s · 3 steps*. A duração é
a da execução, do início ao fim dela, então inclui qualquer espera por uma aprovação.

Enquanto o turno ainda está trabalhando, o mesmo lugar é uma linha ao vivo: a etapa acontecendo
agora em palavras simples, como *Reading notes.md*, com uma luz passando sobre ela e os
segundos ao lado. Ela muda a cada etapa em vez de crescer uma lista.

O que nunca é recolhido fica na página: os três tipos de execução acima, uma pergunta que o agente fez,
o que a pessoa acrescentou no meio do turno e uma passagem longa o bastante para ser uma resposta própria.

**O que se abre sozinho segue o que alguém está assistindo, exceto quando o resultado é o
ponto.**

Uma chamada que termina enquanto o turno está em streaming se abre na hora — código que executou,
ou um arquivo que foi escrito, é a resposta, e não uma nota de rodapé dela.

Uma conversa *reaberta* mostra uma linha por chamada passada e mantém aberta exatamente uma:
a última chamada do turno mais recente que **usou uma ferramenta**, que é o resultado pelo qual o
leitor voltou.

O *turno* mais recente é a âncora errada, e foi o primeiro jeito que isso foi escrito:
um agente que escreve um arquivo e depois responde sobre ele em prosa termina a transcrição
com texto, e o arquivo que ele acabara de escrever era recolhido. Abrir toda chamada terminada
na montagem transformava um chat reaberto numa parede; não abrir nenhuma escondia a coisa
que foi pedida.

Um gráfico é a exceção nas duas pontas. Ele se abre onde quer que esteja e como quer que o
turno esteja sendo lido, porque uma imagem que ninguém consegue ver não é uma resposta.

### O mesmo turno, assistido e reaberto { #the-same-turn-watched-and-reopened }

**Um turno é uma mensagem, e a ordem dele é registrada, e não adivinhada.** As duas metades
disso já foram falsas, e juntas tornavam a transcrição ao vivo e a recarregada dois
documentos diferentes.

Um turno de várias etapas faz um pedido ao modelo por rodada de ferramentas, e o cliente costumava abrir uma
mensagem em cada um — então um turno que desenhava três gráficos chegava como quatro bolhas, cada uma com o
próprio avatar. Um turno é uma linha de `messages`, então só uma dessas bolhas poderia algum dia ser
casada com o que foi armazenado; o resto mantinha um id temporário, não carregava custo nem avaliação,
e sumia ao recarregar.

E a linha dizia o que um turno continha sem dizer quando. `content`, `thinking` e
`tool_calls` são três contadores, então um cliente tinha de reconstruir uma ordem e a única que ele
podia reconstruir era raciocínio, depois toda ferramenta, depois a resposta. Um turno que apresentava
os gráficos, os desenhava e depois os resumia tem dois blocos de texto e uma coluna para
colocá-los: a apresentação era descartada ao salvar e o resumo reaparecia acima do trabalho
que descrevia.

Então `messages.parts` guarda a sequência como foi transmitida — `{"type": "text"|"thinking",
"text": …}` e `{"type": "tool", "tool_call_id": …}`, em ordem — e as duas superfícies renderizam
o mesmo array em vez de concordarem por coincidência. Os argumentos e o resultado de uma ferramenta ficam em
`tool_calls`; a linha do tempo informa a chamada em vez de copiá-la.

É nulo num turno de uma parte só, onde não há sequência a preservar, e em todo
turno do assistente escrito antes de isso existir. Essas linhas ainda são legíveis — o texto está nas
colunas em que sempre esteve — mas a ordem delas nunca foi registrada e não pode ser recuperada, então
um cliente que encontra nulo volta a reconstruir uma. Esse recurso é um palpite, e
é mantido só para elas.

**Uma escrita termina no arquivo, não numa frase sobre ele.** `write_file` responde "Wrote 1
lines to /workspace/test1.md"; o que a transcrição mostra é um card referenciando o arquivo, com
*Open* (abrir) — o mesmo visualizador que a tela Workspaces usa — e *Download* (baixar). O caminho é
resolvido contra a listagem da própria conversa, em vez de confiado a partir dos argumentos,
porque uma ferramenta chamada com `test1.md` relata `/workspace/test1.md` e o workspace pode
armazenar qualquer um dos dois; sem correspondência, o card é desenhado sem controles que falhariam.

**Uma chamada MCP é nomeada pelo servidor dela.** Nada numa chamada de ferramenta registra de onde ela
veio — o único rastro é o prefixo que o backend coloca nas ferramentas de uma conexão, que é
o nome da conexão — então o frontend casa esse prefixo com os servidores que quem
chamou consegue ver e mostra o próprio logo do servidor ao lado da etapa. Uma falha de correspondência parece o
nome humanizado da ferramenta, que é como se lia antes.

**Uma delegação é um painel, não uma pausa.**

Quando o agente entrega trabalho a
[um delegado ou um especialista](concepts.md#delegate-vs-inline-specialist), essa
delegação é a conversa inteira de um segundo agente acontecendo dentro de um turno do
primeiro. Deixada sozinha, é uma chamada de ferramenta chamada `task` que fica quieta por trinta segundos.

Então ela transmite para um painel próprio: qual especialista está trabalhando, o texto e o
raciocínio dele conforme são gerados, as *próprias* chamadas de ferramenta dele — que podem ter acesso a uma coleção
que o pai nem consegue ver — e, ao fechar, o status, os tokens e a parte dele no
custo do turno.

Todo frame carrega o id da tarefa da delegação e a profundidade dela. Um fan-out de três são
três painéis, e entrelaçar três especialistas num parágrafo é pior do que
não transmitir nada. Um frame de abertura também carrega o id da tarefa da delegação *dentro* da qual
foi feito, então um especialista que delega mais adiante aninha sob o painel certo,
e não sob o que começou mais recentemente.

O texto de um filho **nunca** é recolhido na resposta do pai. Isso colocaria palavras na
boca do pai que o próprio modelo dele nunca gerou, e a conversa é persistida
com elas.

**Uma chamada aprovada não é o fim do turno, e o resto dele também é desenhado.**

Aprovar continua a execução por HTTP, então nada da continuação chega no
socket desta conversa. As etapas dela voltam na própria resposta da retomada e são
anexadas como mais um turno do assistente: as chamadas que fez, depois o que disse.

Sem elas, a segunda metade de um turno era invisível, e uma execução que pausava duas vezes
era a pior versão disso — aprovar um comando, ver nada acontecer e ser pedido
a aprovar um segundo comando sem nenhuma etapa na tela dando conta do primeiro.

A chamada recém-em espera é desenhada naquele turno como *waiting for a person* (esperando uma pessoa), que também é
a etapa sobre a qual a próxima decisão é gravada de volta.

**Uma execução é um turno na tela, sejam quantas forem as mensagens que levou.**

Uma execução que pausa escreve o que tinha feito até ali, e cada continuação é escrita conforme
acontece, em vez de recolhida de volta na mensagem anterior a ela — reescrever um turno que
alguém já leu é pior do que anexar a ele.

Então uma execução pode deixar três linhas do assistente, e desenhar três avatares e três nomes de
agente página abaixo parecem três agentes respondendo a uma pergunta.

`MessageList` agrupa mensagens *consecutivas* do assistente que carregam o mesmo `run_id`
num turno: o avatar e o nome uma vez, no topo. Consecutivas é parte da
regra — uma pessoa falando entre dois segmentos significa que o turno genuinamente recomeça —
e uma mensagem sem execução registrada nunca agrupa, porque ausente significa "não registrado",
e não "a mesma execução".

Ao vivo, o id da execução chega no frame `tool_approval_required`, que é o único
frame que o referencia e o único turno que precisa dele. Ao recarregar, ele vem da
mensagem armazenada.

**O tempo e o custo vão sob o fim do turno**, uma vez, sejam quantas forem as mensagens que
levou. Uma execução relata o que gastou quando *pausa*, então o número é registrado
no primeiro segmento — desenhado ali, ele ficava no meio da resposta, sem nada sob
o fim dela. O último segmento mostra o total da execução: cada número é cumulativo até
aquele ponto, então o posterior substitui o anterior em vez de ser somado a
ele, e a continuação pega os números dela da própria resposta da retomada.

**O que a chamada aprovada retornou é registrado na etapa que foi aprovada.** A
linha é escrita aberta quando a execução pausa — ela ainda não executou — e a retomada que
finalmente a executa produz o *retorno* sem a chamada à qual ele pertence, porque essa
chamada foi feita pela execução anterior. Então ela liquida a linha existente em vez de
escrever uma etapa nova: a alternativa é o mesmo comando duas vezes num turno, e a
alternativa a *isso* era a única chamada que alguém revisou deliberadamente ser a única
chamada que se abria para nada.

**Uma etapa repetida nunca anima.**

Uma chamada de ferramenta é armazenada como em execução até alguma coisa registrar o desfecho dela, e nem todo
desfecho registra um: uma aprovação que expira não executa nada, então a etapa em que ela pausou
foi escrita aberta e ficou assim.

Relida, ela pulsava no tempo presente sob uma conversa que tinha terminado dias
antes, prometendo um resultado que nada ia entregar.

Então a varredura que expira uma aprovação agora também fecha a etapa — o único desfecho que
nunca executou a chamada — e uma chamada repetida ainda marcada em andamento é renderizada como
**unfinished** (inacabada): tempo passado, sem spinner, sem resultado.

Nem um erro, nem um sucesso. O desfecho que ninguém anotou.

**E o painel pertence à conversa dele, não à aba.** Abrir outra
thread tira o painel de aprovação e qualquer pergunta pendente da tela, do jeito que
já tira os painéis de delegação. Deixada ali, a aprovação não era apenas
velha, mas acionável: *Approve* ainda decidia a chamada, de sob a transcrição de um
agente diferente, e a etapa que ela liquida está em mensagens que não estão mais
carregadas — então nada na tela mudava para dizer que tinha acontecido. Limpá-la não perde
nada, porque a fila de aprovações guarda a mesma linha. A única transição que
não é uma troca é um primeiro turno aprendendo o próprio id de conversa no meio da transmissão, e
o painel sobrevive a isso.

Um delegado também pode parar para uma pessoa — uma ferramenta controlada dentro de um especialista pausa o
turno inteiro na fila de aprovações.

O painel então se fecha num estado *waiting for a person*, em vez de girar em
"working" (trabalhando) pelo tempo que quem aprova levar, e a delegação mantém o id da tarefa sob o qual
pausou, então a identidade dela sobrevive à retomada, em vez de um segundo painel
aparecer ao lado do primeiro.

A própria retomada executa por HTTP (`POST /runs/{id}/resume`), que não carrega frames de
delegação. Então o painel em espera é movido para o próprio desfecho da execução retomada —
concluída, falhada ou cancelada — a partir daquela resposta. Uma retomada que pausa de novo numa
decisão nova o deixa esperando.

A resposta do assistente **não** está numa bolha; só a mensagem da pessoa está. Uma resposta
é prosa com títulos, código e tabelas nela, e um preenchimento arredondado ao redor disso briga com
cada um deles.

**Toda palavra em qualquer uma dessas telas vem de `frontend/messages/en.json`.** O inglês
é o idioma-fonte; `pl.json` e `de.json` guardam só o que foi realmente
traduzido — `src/i18n.ts` mescla o inglês por baixo de cada locale, então uma tradução ausente
renderiza inglês em vez da chave. `make lint` executa `frontend/scripts/check-i18n.ts`, que
falha nos dois sentidos: em texto deixado num componente, e numa chave que um componente lê e que o
catálogo não guarda.

### Uma delegação numa superfície que não consegue mostrar uma { #a-delegation-on-a-surface-that-cannot-show-one }

Toda outra superfície — Slack, Telegram, Mattermost, o widget incorporado, a API
REST — não recebe nenhum frame de delegação. A delegação ainda executa e ainda é registrada; ela
simplesmente não é narrada, o mesmo arranjo que o `ask_user` tem.

Esse padrão é estrutural, e não conveniente, e é a única coisa a saber
antes de adicionar uma superfície que quer os painéis.

!!! danger "Anexar um handler a uma delegação muda o transporte, não só a observabilidade"

    A biblioteca conduz cada filho por `iter()` e abre um pedido **transmitido**
    para ele.

    Então um delegado cujo modelo ou provedor não consegue transmitir funciona perfeitamente a partir da API
    e para de funcionar no momento em que alguém abre a janela do chat — a mesma versão
    publicada, o mesmo agente, falhando numa superfície.

É por isso que um handler só é anexado onde existe um destino, em vez de
incondicionalmente em benefício da única superfície que os desenha.
`tests/test_subagents_library_contract.py` fixa essa propriedade da biblioteca, então uma
versão que começa a voltar a um pedido simples fica vermelha e diz isso.

### Arquivos { #files }

Alguém soltando uma planilha num bot costumava tê-la descartada. `IncomingMessage`
não tinha campo de anexo, então nenhum adaptador interpretava um e o agente respondia sobre um
documento que nunca recebeu.

Agora uma mensagem com um arquivo — com ou sem legenda — chega ao agente do mesmo
jeito que um upload web, e é **relida do mesmo jeito**: o arquivo é uma linha no
turno com que chegou, então a thread em `/chat` mostra um card, em vez do briefing
que o modelo recebeu sobre ele.

Um upload sem legenda continua sendo um turno, e a mensagem dele informa o que chegou —
`Attached image: photo.jpg` — em vez de ficar em branco acima do card, porque uma
mensagem de usuário em branco parece alguém enviando nada.

**Em todo transporte, porque cada adaptador tem exatamente um interpretador.**

Cada plataforma tem dois caminhos de entrada — um webhook e um fluxo, ou long-polling — e o
segundo costumava construir a própria mensagem normalizada. O loop de polling do Telegram lia
texto e nada mais; o webhook de saída do Mattermost não lia nenhum `file_ids`.

Os dois agora colocam a atualização de volta no formato que a plataforma envia e a entregam ao
mesmo `parse_incoming`, então o que conta como mensagem é decidido **uma vez**. Tinha sido
decidido duas vezes, e as cópias discordavam sobre arquivos — o que importava mais nos
caminhos que uma implantação auto-hospedada realmente executa.

O que é *entregue* a cada transporte ainda difere, e isso é obra da plataforma,
e não nossa: o loop de polling do Telegram assina só mensagens novas, então uma
edição chega ao receptor de webhook e nunca ao poller.

**Entrada** é o caminho de upload web acessado de outro jeito. Os bytes vêm de uma
plataforma em vez de um navegador e depois passam exatamente pelo que um upload web recebe:
a lista de permissões de MIME, `MAX_UPLOAD_SIZE`, o interpretador, o armazenamento e uma linha `ChatFile`.
Um bot é a borda mais permissiva que esta plataforma tem — qualquer um num canal pode soltar
um arquivo nele — então essa não deve ser também a mais leniente. Daí o arquivo segue
o roteamento em [Processamento de arquivos](file-processing.md): colado inline para um agente
sem workspace, escrito em `/uploads` com uma referência para um que tem.

O tamanho é verificado duas vezes de propósito: contra o que a plataforma *alega* antes de
qualquer coisa ser buscada, porque baixar um gigabyte para depois rejeitá-lo é o
ataque, e contra os bytes depois, porque uma alegação não é uma medição.

**Um arquivo sobre o qual o turno executou pertence àquele turno.** A linha `ChatFile` dele é vinculada à
mensagem de usuário que a transcrição da execução escreve, exatamente como um upload web é vinculado à
mensagem que alguém digitou — então uma transcrição de uma thread de canal mostra a planilha
ao lado da pergunta sobre a qual ela foi feita. Isso importa mais aqui do que parece:
`chat_files` não carrega nenhuma organização, então uma linha sem mensagem é delimitada só pelo
remetente, acessível por `GET /files/{id}` pelo proprietário dela e por nada mais.
Todo turno de canal costumava deixar uma assim, porque a vinculação era feita pela única
superfície que escreve a própria transcrição.

O que o vínculo amplia são os *metadados*, não os bytes. A conversa de um canal é
propriedade de quem falou nela primeiro, então, num canal compartilhado, o arquivo de um colega agora
aparece numa transcrição que outros membros podem ler — como um nome, um tipo e um tamanho.
Baixá-lo continua respondendo só ao proprietário dele, que é a metade certa a manter
privada e a metade sobre a qual um leitor precisa ser informado: o chip está lá, os bytes
não são dele.

Buscar um arquivo precisa de um segundo pedido autenticado em toda plataforma, que é
por que um anexo chega como um handle, e não como conteúdo:

| | |
|---|---|
| Slack | A URL privada no evento, buscada com o token do bot. O Slack responde **200 com uma página de entrada** em vez de 401 quando o token não consegue ler um arquivo, então o tipo de conteúdo é verificado — senão uma página de login seria armazenada como a planilha do usuário |
| Telegram | `getFile` resolve um `file_id` para um caminho que expira, depois a API de arquivos. Uma foto chega em vários tamanhos; o maior é o mantido |
| Mattermost | `/files/{id}` no próprio servidor daquele bot. Um bot cujo servidor não está registrado diz isso em vez de adivinhar para o servidor de qual empresa enviar um token |
| Teams | Um arquivo num chat pessoal carrega uma URL de download que o Teams já autorizou; uma imagem colada numa mensagem é buscada do Bot Connector com o token do bot, que não vai para nenhum outro lugar |

**Gravações ainda não são suportadas.** O Telegram coloca cada tipo de mídia no próprio
campo, então uma nota de voz chega sem texto algum — e, até esta mudança, ela era interpretada
como nada e sumia sem nenhuma linha de log. Agora ela é lida, recusada, e a recusa
diz o que é realmente verdade: a gravação chegou e nada aqui consegue ouvi-la
ainda. A transcrição é o [#54](https://github.com/vstorm-co/agenticos/issues/54); quando
ela chegar, o áudio entra na lista de permissões e essa recusa some.

Um arquivo recusado — tipo não suportado, uma gravação, grande demais, um download que
falhou — é **nomeado na resposta**. Um arquivo ruim entre três não perde os outros dois nem a
pergunta que veio com eles, e um bot que ignora silenciosamente um anexo parece
exatamente um bot que o leu.

**Um turno recusado antes de executar devolve os arquivos dele.**

Os bytes são buscados e armazenados antes de o agente ser resolvido, então uma recusa levantada
no lugar da execução — nenhum agente exposto neste bot, um remetente cuja conta de chat não é
de ninguém — costumava deixar as linhas e os arquivos para trás, sem nenhuma mensagem que algum dia
os vinculasse. `chat_files` não carrega nenhuma organização, então uma linha não vinculada é delimitada
só por `user_id` e nada a coleta.

Os dois agora são excluídos antes de a recusa ser enviada, e a recusa é enviada tenha
isso dado certo ou não
([#661](https://github.com/vstorm-co/agenticos/issues/661)).

Um turno que realmente executou mantém os arquivos dele — eles o alimentaram, e a execução está na
transcrição.

Arquivos **de saída** só são enviados por `send_channel_file`, quando o usuário pede para receber ou baixar um arquivo. Criar, ler ou editar um arquivo do workspace não o anexa. Conceda a ferramenta por vínculo do bot em *Where this agent is available* (onde este agente está disponível). Vínculos existentes mantêm as ferramentas escolhidas; ative esta ação explicitamente depois de atualizar. A ferramenta tem efeitos colaterais e segue a política normal de aprovação. Ela envia só o arquivo nomeado do workspace, recusa caminhos internos e arquivos acima de 8 MB, e permite no máximo três tentativas por turno. Falhas da plataforma são relatadas em vez de alegar a entrega. O Teams pode exigir aceitação num chat pessoal. Gráficos e visuais solicitados mantêm a entrega separada de imagem deles.

Cada arquivo carrega o tipo que o nome dele implica, em vez de um simples
`application/octet-stream`, então um gráfico que um agente escreveu chega como imagem nas
plataformas que leem o campo, em vez de como um blob que alguém precisa baixar para
identificar.

Limitado a 3 arquivos e 8 MB cada, abaixo do limite próprio de toda plataforma, para a recusa ser
nossa e poder ser explicada, em vez de chegar como um erro opaco de API. Qualquer coisa além
do teto é nomeada na resposta e fica no workspace.

Um gráfico fica separado de tudo isso. Ele é uma *foto* nestas plataformas,
renderizado inline, que é todo o ponto da capacidade `charts` — dobrá-lo
na lista de anexos faria todo gráfico chegar como um download.

### Dizendo quanto um turno custou { #saying-what-a-turn-cost }

Um bot que para de responder porque a organização dele bateu no teto mensal parece
quebrado. A única diferença entre "quebrado" e "sem orçamento" é alguém
ter dito isso antes, então um bot pode relatar o que um turno gastou: tokens, custo,
quanto do mês se foi e quão cheio está o workspace atrás dele.

No chat web, os mesmos dois números ficam sob o compositor, e vêm de
lugares diferentes porque medem coisas diferentes.

**O custo** é a resposta medida mais recente *na conversa na tela*. Ele é
lido da transcrição, então está lá quando uma thread é reaberta, e não depois
da próxima mensagem — e filtrado pelo id da conversa, porque o armazenamento ainda guarda
as mensagens da thread anterior no momento entre o clique e a busca
chegar. Ele relatava essas sob a nova conversa até ser corrigido.

**O preenchimento** é o workspace como está agora. Um turno ao vivo o relata — a
memória residente de um contêiner só pode vir do host dele — e uma conversa reaberta
o lê da listagem do workspace, que carrega o teto contra o qual um workspace armazenado
se enche. Sem isso, "workspace 0% full" (workspace 0% cheio) aparecia só depois de
alguém enviar uma mensagem, o único momento em que ninguém precisa disso.

Escolhido **por vínculo**, no Builder em *Where this agent is available* -
ao lado das instruções extras e das consultas de canal, porque se uma resposta
carrega um rodapé de custo faz parte do que este agente diz nesta superfície. Ele ficava no
bot até um bot servir um agente, onde era uma configuração de operador numa
tabela de servidores e tokens, sem nada mais sobre o agente perto dele.

| Modo | |
|---|---|
| `log only` | Registrado e não dito. Não dito não é não medido — "o bot ficou quieto" é uma pergunta que alguém faz dias depois |
| `near a limit` | Dito quando o orçamento ou o workspace passa de um limiar (80% por padrão). **O padrão** |
| `every n messages` | Dito a cada n-ésimo turno *daquele chat*, não do bot |
| `every reply` | Dito a cada turno |

`near a limit` é o padrão, e não `log only`, porque padronizar para o
silêncio deixaria todo bot já registrado exatamente no estado que isto existe
para impedir. E não `every reply`, porque um rodapé sob toda mensagem num
canal movimentado é o outro jeito de tornar um aviso inútil.

O workspace conta tanto quanto o dinheiro. Um workspace armazenado que se enche começa
a *recusar escritas*, o que o agente relata como um erro de ferramenta no meio de fazer
alguma coisa — um bot que só observasse o orçamento ficaria quieto no outro limite
sem nada dito.

Medir custa alguma coisa para um contêiner: a memória dele é uma ida e volta ao host
por sandbox. Então `log only` nunca pergunta, e todo outro modo pergunta sobre uma sessão,
em vez de listar todas.

Em `/chat` não há argumento de ruído, então os números são sempre enviados — o cliente
os desenha sob a entrada e decide o que mostrar. Três coisas que ele mostra e um
rodapé de canal não:

- **O teto do próprio agente primeiro**, e o da organização só depois de 80%. O
  da organização para todo agente de uma vez e pertence a outra pessoa; o
  do próprio agente é o que quem está olhando para ele pode elevar.
- **Entrada e saída separadamente**, sob cada resposta e também sob a entrada.
  Elas têm preços a uma ordem de magnitude de distância, então um total não consegue dizer se um turno
  foi caro por causa de um contexto longo ou de uma resposta longa — e a faixa só
  descreve o *último* turno, o que, numa conversa longa, esconde qual resposta custou
  o dinheiro. Só turnos ao vivo: o uso é medido quando uma execução termina e não é
  armazenado por mensagem, então uma conversa recarregada não mostra nenhum.
- **Os próprios arquivos**, num painel ao lado da transcrição lendo
  `GET /conversations/{id}/workspace`. Ele relê quando um turno termina, e não num
  temporizador, e está ausente por completo — não vazio — para um agente que não mantém arquivos,
  que é a maioria deles. Ele referencia de quem são esses arquivos, porque, sob o escopo `agent`,
  um workspace é compartilhado e encontrar um arquivo que você nunca criou parece um vazamento até
  alguma coisa na tela explicar. Um arquivo é um bloco, e abrir um abre o mesmo
  visualizador que a tela Workspaces usa — uma imagem, um PDF, um player para áudio e
  vídeo, markdown como prévia ou
  fonte, e sempre um download — lendo `…/workspace/file` para texto e
  `…/workspace/raw` para bytes. Pela *conversa*, e não pelo
  id do workspace, deliberadamente: é isso que mantém esses arquivos acessíveis para
  alguém com quem o chat foi compartilhado.

### Substituindo quem compartilha o workspace { #overriding-who-shares-the-workspace }

No Slack, `thread_ts` é recolhido no id do chat — então uma thread *é* uma
conversa, e um agente cuja spec diz `conversation` ganha um workspace por
thread. Num canal movimentado, isso são cinquenta contêineres e um `429` para a quinquagésima primeira
pessoa a responder. O vínculo pode dizer `channel` em vez disso, e toda thread naquele
canal compartilha um.

As escolhas são as mesmas da spec (`run`, `conversation`, `channel`, `user`,
`agent`), mais "as the agent says" (como o agente diz), que é o padrão e não armazena nada. O
controle está no vínculo no Builder, e só aparece para um agente que
mantém arquivos.

O escopo `user` é o que carrega um workspace *entre* superfícies: uma pessoa que começa no
chat web e continua no Slack é um `ChannelIdentity` vinculado a uma conta, então
ela encontra os mesmos arquivos. `conversation` e `channel` deliberadamente não — esses
referenciam um lugar, e um lugar não segue alguém para outra plataforma.

### O que o agente pode consultar sobre o canal { #what-the-agent-may-look-up-about-the-channel }

Um bot respondendo em `~support` conhece as palavras que alguém digitou e nada mais.
Ele não sabe que o canal se chama `~support`, quem está nele, para que foi
criado, ou o que foi dito nele dez minutos atrás — então *"who should I ask about
billing?"* (para quem devo perguntar sobre cobrança?) e *"summarise what we decided above"* (resuma o que decidimos acima) são perguntas que ele só consegue
responder adivinhando.

Cinco ferramentas mudam isso, e cada uma é concedida **por vínculo**, em
*Where this agent is available*:

| Ferramenta | Responde | Slack | Telegram | Mattermost | Teams |
|---|---|:-:|:-:|:-:|:-:|
| `get_channel_info` | Nome, finalidade, tópico, tamanho | ✅ | ✅ | ✅ | ✅ |
| `list_channel_members` | Quem está aqui | ✅ | só administradores | ✅ | ✅ |
| `search_channels` | Quais outros canais existem | ✅ | — | ✅ | — |
| `read_channel_history` | Mensagens recentes neste canal, ou `scope="thread"` para esta thread | ✅ | — | ✅ | — |
| `send_channel_file` | Enviar um arquivo solicitado do workspace | ✅ | ✅ | ✅ | ✅ |

Use uma mensagem direta contendo simplesmente `link` (sem barra) para conectar uma conta. Abra o link privado de conexão enquanto estiver conectado ao AgenticOS, depois volte ao canal. Quando arquivos anteriores da thread exigem vínculo, o bot explica isso sem baixá-los e tenta de novo depois da conexão. Imagens de canal usam o dobro da resolução CSS; fluxogramas Mermaid horizontais muito largos recebem um layout vertical só para o PNG.

Imagens solicitadas por `generate_image` são anexadas às respostas nas quatro plataformas de chat, ao lado do suporte existente a gráficos e diagramas. Imagens armazenadas são lidas dentro da organização da execução, limitadas a 8 MiB e 16 megapixels, e convertidas para PNG; imagens ausentes, inválidas ou grandes demais produzem um aviso de entrega. O Teams adicionalmente ajusta imagens inline aos limites dele. Criar um arquivo comum do workspace continua não o enviando: isso exige `send_channel_file`. O contexto da thread preserva os horários originais das mensagens; tempos relativos se referem a esses horários, não a quando o agente entra na thread.

Só arquivos registrados como gerados pelas próprias ferramentas da execução são anexados. Um nome de ferramenta ou texto de resultado não pode autorizar acesso à mídia de outra conversa. Rejeitar a aprovação de geração de imagem não dispara um aviso de imagem ausente. Threads existentes atualizam o texto uma vez sem baixar anexos anteriores de novo.

Por vínculo, e não por agente, porque uma organização pode vincular um agente a
dois servidores Mattermost e três workspaces do Slack — e *"ele pode ler o que foi
dito neste canal"* tem uma resposta diferente no interno e no
do cliente. Um toggle na Toolbox do agente teria uma resposta para todos os
cinco, que é por que não existe um toggle desses: publicar recusa uma spec que
carrega `channel_tools`, e a execução monta o vínculo a partir da linha que
admitiu a mensagem, do mesmo jeito que anexa o prompt desse vínculo.

Vínculos novos ativam toda ferramenta suportada pela plataforma deles. Vínculos existentes mantêm a seleção salva; desligue qualquer ferramenta que o agente não deve usar. O que uma plataforma não consegue responder não é oferecido:
o Telegram não dá a um bot nenhum diretório de chats para pesquisar nem jeito de ler mensagens
que não foram enviadas a ele, e `getChatAdministrators` é tudo o que ele pode listar —
então uma lista de membros do Telegram é uma lista de administradores e diz isso. Um chat privado
não tem lista de membros alguma: `{channel_members}` se lê `(unavailable)` ali e a
ferramenta de membros diz por quê, sem chamar o Telegram.

Três coisas que vale saber antes de concedê-las:

- **A filiação do bot é toda a fronteira de permissão.** Toda chamada passa
  pelo próprio token do bot, então o agente vê exatamente o que o bot vê. Não
  há nenhuma lista de permissões nossa para sair de sincronia com a da própria plataforma.
- **O modelo nunca referencia um ID de canal ou thread.** `read_channel_history` usa por padrão `scope="channel"` para mensagens recentes no canal atual; `scope="thread"` lê só a thread vinculada. Nenhum dos dois consegue ler um canal diferente. Os resultados são uma janela recente limitada, não evidência de que mensagens mais antigas não existam. O preenchimento automático de contexto continua só na thread.
- **`read_channel_history` é a que vale controlar.** É uma leitura, então ela
  não pergunta por padrão, mas coloca mensagens de outras pessoas numa transcrição de execução que
  alguém lê semanas depois. Um override `tool_approval` no vínculo é como
  você faz ela perguntar.

O contexto automático do canal inclui o nome, a finalidade e uma lista visível limitada, marcados como dados, e não como instruções. Essas ferramentas por vínculo concedem consultas adicionais e entrega explícita de arquivo; limpar uma concessão de ferramenta não remove o contexto automático.

## Um bot cujas mensagens iniciam um fluxo de trabalho { #a-bot-whose-messages-start-a-workflow }

Um fluxo de trabalho com um gatilho **Channel message** (mensagem de canal) pega as mensagens de um bot no lugar do agente dele.
Só as mensagens que o agente teria respondido chegam a ele, e, dessas, só
as que cabem no filtro do gatilho: uma mensagem informando outro agente por `@handle`
ainda vai para lá, e uma que o filtro deixa é respondida pelo agente do bot como
antes. O fluxo de trabalho responde com a própria etapa **Send a message** (enviar uma mensagem), na thread
de onde a mensagem veio. Veja
[De uma mensagem de canal](workflows.md#from-a-channel-message).

## Escolhendo { #choosing }

```mermaid
flowchart TD
    A{a site of your own?} -->|no| L{a link will do?}
    L -->|yes| H[a hosted page]
    L -->|no| T[Slack, Teams, Telegram, Mattermost, Discord, WhatsApp or Feishu]
    A -->|yes| U{your own interface?}
    U -->|yes| WS[the raw WebSocket]
    U -->|no| P{visitors signed in to your product?}
    P -->|yes| J["the widget, <code>jwt</code> mode"]
    P -->|no| PB["the widget, <code>public</code> mode"]
    A -->|another system entirely| API["the REST API"]
```

- Seu próprio site, sem contas → **widget, modo `public`**.
- Dentro do seu produto, por usuário → **widget, modo `jwt`**.
- Sua própria interface por inteiro → **WebSocket**.
- Sem site próprio, e um link serve → **uma página hospedada**.
- Onde a equipe já conversa → **Slack, Teams, Telegram, Mattermost, Discord, WhatsApp ou Feishu / Lark**.
- Outro sistema por inteiro → a API REST (`POST /api/v1/agents/{id}/run`).

!!! success "Os quatro primeiros são um objeto"

    Um widget, um cliente de socket e uma página hospedada são três jeitos de ter acesso ao
    mesmo embed, com um conjunto de recusas entre eles — então "quem pode falar com este
    agente" tem exatamente uma resposta, seja por qual dos três alguém chegue.

## Resumo { #recap }

- **Um executor atrás de toda superfície.** Chat web, uma página hospedada, um widget, a API,
  Slack, Teams, Telegram, Mattermost, Discord, WhatsApp e Feishu / Lark todos têm acesso ao mesmo código, então a governança não
  é algo que quem chama consegue contornar.
- Um bot responde como **um agente**. Uma menção em grupo executa como o membro vinculado ou,
  para um remetente não vinculado admitido, sob o papel do criador do vínculo.
- O que um **estranho** pode fazer, ele pode fazer a uma taxa: as superfícies públicas carregam
  limites por chamador e por endereço contados no Redis.
- O que é registrado é **o que a pessoa escreveu**, não o prompt montado ao redor disso.
- Uma **delegação é um painel**, não uma pausa — e anexar um handler a uma muda
  o transporte, então ele só é anexado onde existe um destino.

Um post de canal contendo só a menção ao bot ou espaços em branco é ignorado depois da remoção da menção, antes de reivindicar a entrega ou iniciar uma execução. Isso evita enviar uma mensagem de usuário vazia a APIs de modelo que a descartam e depois rejeitam a resposta anterior do assistente como prefill. Um post contendo só anexos ainda segue o pipeline de anexos.

## Padrões atuais de canal { #current-channel-defaults }

A formatação de canal e a orientação de conversa vêm da implantação atual em toda execução. Prompts de vínculo legados armazenam acréscimos personalizados; edições completas novas são explicitamente marcadas como substituições. Atualizações removem cópias exatas reconhecidas de padrões anteriormente incluídos, preservando o texto personalizado ao redor; texto editado ou desconhecido permanece inalterado. Limpar o prompt personalizado mantém os padrões da plataforma e o contexto do canal. Nenhuma reescrita de compatibilidade em tempo de execução de strings antigas de prompt é necessária.

Fazer downgrade restaura os padrões de canal armazenados da versão anterior, preservando acréscimos personalizados, incluindo vínculos criados depois da atualização. Outras superfícies permanecem inalteradas.

## Notificações por canais vinculados { #linked-notifications }

Escolha um destino privado por plataforma e organização em **Configurações →
Notifications** (configurações → notificações): Slack, Telegram, Mattermost, Teams, Discord, SMS e iMessage usam a conta de bot vinculada existente. E-mail e push mantêm a própria configuração. Preferências de evento e overrides de rotina se aplicam no momento do envio, junto com permissões de recurso e o estado atual do caso compartilhado. Vincular uma conta de chat sozinho não ativa a entrega.

O Slack recebe avisos Block Kit em texto simples com um link para o caso existente.
Abrir o link usa a autorização normal do console. Confirmar ou resolver
o caso para avisos externos pendentes entre canais. O status de enviado de uma mensagem
registra a aceitação da plataforma; o caso retém o próprio estado de confirmação.

Um [HTTP 429 do Slack](https://docs.slack.dev/apis/web-api/rate-limits/) confirmado
permite uma nova tentativa limitada depois de `Retry-After`. O cliente de notificações desativa
[novas tentativas do SDK](https://docs.slack.dev/tools/python-slack-sdk/web/), então timeouts e
resultados desconhecidos permanecem falhas visíveis em vez de envios duplicados. Veja
[política de notificações](governance.md) para revogação de rota, degradação de aprovação
e detalhes de migração.

## iMessage por um Mac da empresa { #imessage }

Um Mac de propriedade da empresa executando o Messages e o [BlueBubbles](https://docs.bluebubbles.app/server/developer-guides/rest-api-and-webhooks) fornece este transporte. Mantenha-o conectado e online, conceda ao BlueBubbles as permissões do macOS que ele solicita e ative a API REST dele. Em **Canais**, registre **iMessage** com a URL HTTP da ponte e a senha do servidor dela como o token do bot. A senha é selada no cofre da organização; a URL não deve conter credenciais, query nem fragmento.

Vincule o agente publicado, depois edite o canal e escolha **Register iMessage webhook** (registrar webhook do iMessage) depois de salvar quaisquer mudanças. Substituir o endpoint ou a senha revoga a credencial de callback anterior; registre de novo. O AgenticOS registra só `new-message` em `/api/v1/imessage/{bot_id}/webhook`. Ele gera uma credencial de callback separada e a registra como autenticação HTTP Basic. Configure HTTPS para tráfego cruzando uma rede não confiável. Se o AgenticOS tem um endereço privado, o administrador do BlueBubbles precisa permitir explicitamente que webhooks de API tenham acesso a endereços locais. Remover o webhook remove só callbacks referenciando este bot nesta implantação.

Texto e arquivos usam o transporte AppleScript do BlueBubbles. Confirmações opcionais por tapback precisam da Private API dele. Remetentes privados vinculados ganham uma conversa de canal separada; vincular uma identidade não concede a um bot ou ponte acesso ao histórico privado existente do console; grupos retêm a conversa separada deles e exigem a menção habitual ao agente. Aprovações usam os prompts numerados existentes: responda com o número exibido. Ecos próprios, tapbacks e eventos do sistema não iniciam outro turno. Anexos de entrada são buscados só por GUID da ponte configurada e permanecem sujeitos ao limite de upload.

Selecione a conversa privada vinculada em **Configurações → Notificações** para optar por participar. Um grupo nunca é um destino privado de notificação. A aceitação da ponte registra o envio, não a entrega da Apple nem a confirmação do destinatário. Uma ponte offline produz uma falha visível; um envio incerto não é repetido automaticamente.

[Apple Messages for Business](https://www.apple.com/legal/privacy/data/en/messages-for-business/) é um serviço empresarial separado. A [configuração do provedor](https://learn.microsoft.com/en-us/dynamics365/customer-service/administer/configure-apple-messages-for-business-channel) dele exige uma conta do Messages for Business e um provedor de mensagens; este adaptador para Mac não provisiona essa integração.


Formulários de webhook de SMS são limitados a 64 KiB e a um prazo de leitura de dez segundos antes da verificação de assinatura. Respostas numeradas de SMS e iMessage reivindicam o ID da mensagem do provedor antes do despacho, então uma entrega duplicada não consegue alternar uma seleção pendente duas vezes.


E-mail de entrada é lido como um fluxo limitado (25 MiB no máximo) antes da verificação de assinatura, incluindo pedidos sem um Content-Length honesto.


Antes da admissão durável de e-mail, cada organização é limitada a 4.096 jobs de entrega retidos e 256 MiB de corpos retidos, incluindo entregas concluídas e falhadas. A admissão é serializada entre workers; Message-IDs duplicados permanecem idempotentes. Uma cota cheia retorna HTTP 429 antes de reter outro corpo; a limpeza de retenção ou a exclusão de jobs retidos libera capacidade.

Inspecione a configuração a partir do terminal do backend sem enviar uma mensagem:

```bash
uv run agenticos cmd channel-imessage-check --bot-id <uuid> --org <uuid>
uv run agenticos cmd channel-imessage-check --bot-id <uuid> --org <uuid> --inspect
```

O padrão imprime orientação de configuração sem contatar o Mac. `--inspect` verifica
a autenticação REST e lista metadados de webhook para o callback exato deste bot.
Ele relata callbacks ausentes, com autenticação velha ou duplicados sem mostrar
senhas nem ler conversas. Um callback correspondente não prova entrega de entrada
nem vínculo de agente. O registro de webhook continua sendo uma ação explícita separada
`channel-webhook-register`; nenhuma permissão do macOS nem configuração da Private API
é alterada.


## Zalo { #zalo }

Um bot Zalo funciona na [Zalo Bot Platform](https://bot.zapps.me/docs/) oficial
e responde em chats um a um. O Zalo marca chats em grupo como beta, então uma
mensagem de um grupo é ignorada.

1. No app Zalo, abra a conta oficial **Zalo Bot Manager** e escolha
   **Tạo bot** (criar bot). O nome do bot precisa começar com `Bot`. O Zalo
   envia o token dele para você no Zalo.
2. Registre o bot: **Canais → Adicionar canal**, plataforma **Zalo**, e cole o
   token. Ele é selado no cofre.
3. Publique o agente e vincule-o ao bot em **Canais → Bind agent** ou na aba
   **Disponibilidade** do agente.
4. Edite o canal e escolha **Register Zalo webhook** (registrar webhook do
   Zalo). De um terminal,
   `uv run agenticos cmd channel-webhook-register --bot-id <uuid>` faz o mesmo.

**Registre de novo depois de mudar o token.** Um token novo substitui o
segredo do webhook, então o bot ao qual o token antigo pertencia não pode mais
entregar mensagens.

O Zalo testa o endereço assim que ele é registrado, e o console mostra o motivo
quando ele falha. O Zalo chama `/api/v1/zalo/{bot_id}/webhook` na origem em
`PUBLIC_BASE_URL` com um user agent `Java/<version>`: um firewall ou CDN que o
bloqueia (`webhook.http.403`) precisa deixá-lo passar. Toda requisição carrega
o segredo do próprio bot em `X-Bot-Api-Secret-Token`, que é verificado antes de
o corpo ser lido.

**Quem está falando** é o ID de usuário Zalo do remetente. Para usar o bot como
um membro do AgenticOS, envie `/link` e confirme no console.

**Como as respostas se parecem.** O Zalo não pode editar uma mensagem enviada,
então o bot mostra que está digitando e depois responde por inteiro. Uma
resposta acima de 2.000 caracteres é dividida. Negrito, itálico, títulos,
listas e citações são desenhados; uma tabela vira linhas simples, e um link é
escrito por extenso.

**Aprovações e perguntas são numeradas.** O Zalo não tem botões: responda só
com o número mostrado.

**Arquivos.** O agente lê as fotos, arquivos e mensagens de voz que alguém
envia, até o limite de upload; figurinhas são ignoradas. Ele envia fotos de
até 10 MB, e documentos comuns, arquivos compactados, imagens, áudio e vídeo
de até 50 MB.

**Os limites são do Zalo.** O plano dele limita as mensagens que um bot envia
todo mês e as pessoas que ele atende, e cada parte de uma resposta dividida,
arquivo e prompt conta. Quando a cota é esgotada, o Zalo recusa a resposta; ela
permanece no console.

## Histórico mais antigo e prévias autenticadas { #history-pages-and-live-views }

`read_channel_history` suporta `query` (texto literal), `author_id`, `after` e `before` (horários ISO com um fuso horário). Os limites de tempo são exclusivos. Forneça `cursor="start"` para paginar sem filtros; use o cursor retornado com os mesmos filtros, escopo e limite para continuar. Uma página pode não ter correspondências e ainda ter uma continuação. Cada chamada varre uma página limitada, não o arquivo inteiro; o texto de mensagem retornado continua limitado a 500 caracteres.

O Mattermost usa o índice de busca dele para localizar uma janela de texto/tempo num canal de equipe, depois continua por páginas nativas de ID de mensagem, incluindo implantações sem Elasticsearch. A cobertura da busca depende desse índice e da retenção. A busca indexada está indisponível em conversas diretas; use páginas nativas sem busca de texto/tempo para inspecionar o histórico delas. Páginas de thread usam a thread vinculada e posições nativas de tempo/ID. O Slack usa o cursor nativo e os limites de horário dele, com filtragem de texto/autor dentro de cada página. Outros adaptadores relatam explicitamente quando a paginação filtrada não é suportada; leituras de histórico recente mantêm o comportamento existente.

O destino continua sendo o canal ou a thread atual. Um cursor não pode ser reutilizado em outro destino nem com filtros alterados. Concessões e aprovações de histórico existentes continuam valendo. Mensagens mais antigas são evidência, não novas instruções; eventos de manutenção não iniciam execuções pagas.

Ações de navegador e computador podem mostrar um link autenticado de visualização ao vivo durante a execução. A resposta final do canal e respostas retomadas depois de aprovação retêm os links disponíveis, incluindo ferramentas renomeadas num agente. Abrir um link exige entrar e as permissões existentes de execução/visualização; isso não compartilha um desktop pessoal com a sala. A disponibilidade da prévia segue o serviço de visualização ao vivo configurado e a retenção dele, em vez de prometer uma gravação permanente.


## Ações de mensagens conectadas { #connected-messaging-actions }

As caixas de seleção em **What this agent may do** (o que este agente pode fazer) concedem ferramentas reais. Ferramentas de conversa operam só no canal/thread de entrada; instruções do vínculo são texto separado adicionado àquela superfície. O grupo **From any run** (de qualquer execução) concede `find_chat_channels`, `read_chat_messages` e `send_chat_message` num bot selecionado do Mattermost, Slack ou Matrix. Vínculos novos ativam essas ações junto com as ferramentas de conversa suportadas; seleções existentes são preservadas. Uma ação ativada chega a todo canal em que aquele bot entrou, inclusive quando o agente executa no chat web, em outra conversa de canal vinculada ou numa rotina. `list_chat_connections` descobre bots concedidos e o destino atual verificado.

O serviço verifica novamente a filiação à organização, o acesso do agente, o vínculo e o bot ativos, depois a filiação ao destino e a propriedade da thread em cada operação. Ele nunca entra em canais nem pega emprestado o bot de outro agente. Busca e histórico são páginas limitadas; siga os cursores deles e trate correspondências vazias como uma página varrida. Falhas do provedor são recusas, não resultados vazios. Outras plataformas retêm as ferramentas de conversa existentes; ações entre canais só são oferecidas onde o adaptador verifica a filiação.

Numa execução de chat — chat web ou uma conversa de canal vinculada — `send_chat_message` exige aprovação, então o destino e o texto são mostrados antes de qualquer coisa ser postada. Numa rotina, ela segue a política de aprovação do agente e a concessão revisada da rotina. Um envio não confirmado precisa ser verificado no destino antes de tentar de novo.

Antes de criar um relatório recorrente, combine o fuso horário, a cadência e o destino dele, incluindo se reutilizar uma thread ou iniciar um post novo. Coloque IDs verificados de bot/canal/thread e a tarefa completa no prompt dele, com `send_chat_message` como a entrega final, e selecione o log de execução para a cópia do console.

Rotinas novas revisam a configuração disponível do agente delas na criação, dentro das permissões de quem criou. Crescimento posterior da fonte, vínculos ou skills alterados, ou um prompt alterado precisam da revisão de acesso do proprietário; instruções alteradas do agente, não. Contas MCP opcionais ausentes não bloqueiam trabalho sem relação. Enviar continua seguindo as aprovações e as travas obrigatórias do agente; não prometa entrega sem supervisão se aprovação for exigida. Uma configuração genuinamente bloqueada é salva pausada. Repare a rotina existente em vez de criar duplicatas ou alterar vínculos compartilhados do agente sem acordo.

Trabalho longo transmite texto e etapas reais das ferramentas. Enquanto uma ferramenta executa, o progresso no canal de texto retém a etapa atual depois de uma frase intermediária; atualizações limitadas de vivacidade mostram tempo decorrido e etapas concluídas, nunca uma porcentagem inventada. A resposta final substitui esse status temporário. Plataformas nativas de transmissão mantêm a própria linha do tempo.

### Reações escolhidas pelo agente { #agent-chosen-reactions }

Vínculos novos de bot ativam toda ferramenta suportada pela plataforma deles, incluindo **React with emoji** (reagir com emoji) onde disponível. Vínculos existentes mantêm as escolhas salvas. Reações acompanham uma resposta de texto: um reconhecimento breve para um pedido simples ou um relatório substancial quando necessário. O bot nunca exclui o post de progresso dele depois de reagir. Ele pode reagir a várias mensagens anteriores lidas do histórico de canal admitido dele; um remetente não vinculado não ganha acesso a outros canais. Reações falhadas ou parciais são relatadas honestamente.

| Plataforma | Reações nativas por esta conexão | Limite e escopo |
| --- | --- | --- |
| Mattermost, Slack | Sim | Até oito nomes distintos de emoji padrão; mensagem acessível verificada |
| Discord | Sim | Até oito nomes distintos de emoji padrão; mensagem atual admitida |
| Telegram | Sim | Uma reação; mensagem atual admitida; o Telegram pode restringir os emoji disponíveis |
| iMessage | Tapbacks do BlueBubbles | Um tapback suportado na mensagem atual admitida; Private API exigida |
| Microsoft Teams | Não com a credencial atual do Bot Connector | Reações do Graph exigem permissão delegada de usuário; permissão de aplicativo não é suportada |
| SMS Twilio, e-mail | Nenhum protocolo nativo de reação nestes adaptadores | Emoji pode ser enviado como texto comum |

Instalações do Slack precisam de `reactions:read` além de `reactions:write`; reinstale o aplicativo depois de atualizar o manifesto dele. A ferramenta de reações relata o desfecho real em vez de substituir silenciosamente uma escolha não suportada. A descoberta de conexões relata o limite de reação e o escopo de destino de cada plataforma. A restrição à mensagem atual no Telegram, Discord e iMessage impede um modelo de adivinhar um destinatário ou pegar emprestado um ID de mensagem sem relação.

E-mail, iMessage e MMS Twilio também expõem entrega explícita de arquivo do workspace na conversa atual. O MMS continua sujeito às configurações de mídia da implantação e aos limites de anexo da Twilio. Gráficos gerados enviados por e-mail se tornam anexos de imagem.


A entrada de instrução do canal exibe os padrões atuais, incluindo referências `{{channel_name}}` e `{{channel_members}}`. Salvar um prompt completo editado define `prompt_replaces_defaults`; ele substitui a orientação de apresentação uma vez, sem duplicar o texto padrão. Prompts personalizados legados retêm o significado aditivo deles. Limpar a entrada restaura os padrões vivos da implantação. Identidade, permissões e contexto confiável de tempo de execução não podem ser alterados por este campo. Um bot pode reagir à mensagem de entrada admitida dele ou a mensagens anteriores realmente lidas do canal vinculado sem pegar emprestada a identidade publicadora de contabilidade de um remetente não vinculado; ações em outros canais ainda exigem um membro identificado e concessões explícitas.
