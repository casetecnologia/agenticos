---
source_sha: "f34af69a7c6e"
title: "Conversas por voz"
seo_title: "Conversas por voz: fale com um agente publicado"
description: "Ligue para um agente publicado e fale com ele: modelos em tempo real, aprovações na chamada, limites de tempo e orçamentos, redes de segurança ao desligar e transcrições salvas como texto."
---

# Conversas por voz { #voice-conversations }

Uma **chamada de voz** é uma conversa falada com um agente publicado. Você fala, o
agente responde em voz alta, e você pode interrompê-lo no meio da frase. O agente mantém o que
tem no chat de texto: as ferramentas, o conhecimento, as aprovações e os orçamentos dele.
Todo turno da chamada é salvo como texto na mesma conversa, então você pode
relê-lo ou continuá-lo digitando. Nenhum áudio é armazenado, em lugar nenhum.

Chamadas são feitas de `/chat` no console, e de um widget ou uma página hospedada
quando o próprio toggle de um embed está ligado. Cada chamada é uma [execução (run)](concepts.md), com o
nome do modelo em tempo real nela, então Atividade, a tela de custo e a trilha de auditoria
a veem como qualquer outra execução.

Em `/chat`, a chamada é uma pílula flutuando acima do compositor, que não
muda: estado, tempo, uma forma de onda, silenciar, push-to-talk e End (encerrar). A chamada acontece
na conversa, cada turno exibido como a mensagem que ele se torna, com execuções de ferramentas
e cards de aprovação entre eles. Um rascunho e os anexos dele continuam no
compositor quando a chamada termina. Uma página hospedada usa uma barra de chamada sem controles de aprovação,
e o widget carrega uma menor própria. Veja
[Console](console.md#voice-calls) e
[Canais](channels.md#voice-calls-on-a-widget-or-a-hosted-page).

Trocar de organização ou entrar em outra conta encerra uma chamada do console e
cancela configurações ou reconexões pendentes. Se a permissão do microfone chega depois,
as trilhas dela são paradas sem abrir a chamada da organização antiga. Embeds públicos
mantêm o escopo separado de visitante deles.

Num telefone em `/chat`, o anel ao redor do avatar responde a quem fala.
O centro mostra a frase de legenda mais recente. Toque nas divisas para baixo para
minimizar a chamada, depois nas divisas para cima para expandi-la de novo. A mesma
conexão continua aberta. Você pode silenciar ou encerrar a chamada em qualquer uma das visões.

## Ligue { #turn-it-on }

**As chamadas são ativadas no agente.** A organização não tem configurações de chamada:
um agente publicado com uma voz recebe chamadas, limitado pela própria chamada mais longa dele e
pelos orçamentos, como qualquer execução é.

**O agente.** O card Voice (voz) dele no Builder lista **Voice calls** (chamadas de voz) e **Dictation** (ditado) verticalmente, sem abas internas. Cada um tem o próprio toggle. As configurações de transcrição continuam editáveis quando o Dictation está desligado, porque elas também se aplicam a notas de voz de canal. A seção de chamadas é escrita
no [`voice` da spec](reference/spec.md#voice). Ela referencia o provedor,
o modelo (ou, para o Azure, o nome da implantação e o modelo-base que ela executa), a
chave do cofre (vault) com que as chamadas são mantidas, a voz, um idioma opcional, uma
chamada mais longa opcional (10 minutos quando não definida, 50 no máximo) e uma nota de voz opcional. A
nota é adicionada às instruções do agente só em chamadas. A seção entra
em vigor quando o agente é publicado.

**Ouça a voz primeiro.** O botão de reproduzir ao lado do seletor de voz reproduz a
voz do rascunho dizendo uma frase, no idioma da seção ou no do console,
antes de qualquer coisa ser publicada. É uma sessão paga curta na chave da seção,
fora dos orçamentos como um ditado, então é limitada por pessoa
(`RATE_LIMIT_VOICE_PREVIEW_PER_MINUTE`) e armazenada em cache por uma semana por voz e
idioma.

**Todo agente oferece o botão.** Em `/chat`, o botão de chamada fica no lugar do Send (enviar)
enquanto a caixa está vazia, e o Send volta quando alguma coisa é digitada. Para um sem voz, ou uma chave que não consegue mais
manter uma chamada, ele aparece riscado, e o motivo dele vincula quem pode editar o agente
para a seção de chamadas do card Voice dele. A janela do Architect e o painel de teste do Builder
o oferecem do mesmo jeito; no painel de teste, a chamada executa a versão
publicada, não o rascunho sendo testado, e o botão diz isso.

**O embed.** Um widget ou uma página hospedada só oferece chamadas quando o próprio toggle "Voice
calls" dele está ligado. Salvar o toggle ligado é recusado enquanto o agente não tem nenhuma
voz publicada com que chamar. Veja
[Canais](channels.md#voice-calls-on-a-widget-or-a-hosted-page).

## Modelos e chaves { #models-and-keys }

Os modelos que uma chamada pode usar vêm de um arquivo de catálogo,
`backend/app/core/catalog/realtime_models.json`, descrito em
[Modelos](models.md#realtime-models). Não há perfil de modelo para voz nem
padrão da organização: a seção Voice do agente é o único lugar onde um modelo em tempo real
é nomeado.

| Provedor | Modelos | Transporte | Verificado |
|---|---|---|---|
| OpenAI | `gpt-realtime`, `gpt-realtime-2.1`, `gpt-realtime-2.1-mini` | WebRTC | Testado ao vivo |
| Azure OpenAI | uma implantação de `gpt-realtime` | Relay | **Não verificado ao vivo** |
| Google | Gemini Live: `gemini-2.5-flash-native-audio-latest`, `gemini-3.1-flash-live-preview` | Relay | **Não verificado ao vivo** |
| xAI | `grok-voice-latest`, cobrado por minuto | Relay | **Não verificado ao vivo** |
| ElevenLabs | `eleven_realtime_v1_mini`, `eleven_realtime_v1_max` | Relay | **Não verificado ao vivo** |

Só a OpenAI pôde ser testada contra uma conta real. Azure, Gemini, ElevenLabs e xAI são
construídos a partir da documentação dos provedores e do Pydantic AI e testados com fakes.
Espere que funcionem, e verifique-os na sua própria conta antes de confiar neles.

**A chave é um segredo explícito do cofre.** A finalidade dela precisa ser o provedor e
o tipo dela precisa corresponder: um `api_key`, ou um segredo `azure_openai` para o Azure, que
também carrega o endpoint e a versão da API. Quem publica precisa conseguir ver a
chave, como para qualquer vínculo. Veja [Segredos](secrets.md#where-they-are-used).

**O GPT-Live não é oferecido.** Ele pega o histórico da conversa só quando uma
sessão começa e não pode ser reconfigurado, então uma reconexão não conseguiria continuar a
chamada que retoma.

## Como uma chamada funciona { #how-a-call-runs }

O navegador abre um socket para esta implantação, `/api/v1/ws/voice`, e envia um
frame `start` referenciando o agente e, opcionalmente, a conversa. Tudo
sobre a chamada passa por esse socket: os frames estão listados na
[página da API](api.md#voice-calls).

**OpenAI, por WebRTC.** O navegador constrói uma conexão peer com o
microfone dele e envia a oferta SDP dentro de `start`. O servidor a responde com
o provedor, envia a resposta de volta e depois mantém uma conexão *sideband* com
a mesma chamada enquanto o socket estiver aberto. O áudio flui entre o
navegador e a OpenAI; as ferramentas, as aprovações, as transcrições e a medição
executam no servidor. O servidor lê o socket enquanto configura a chamada, então
um `end` ou uma aba fechada para a configuração antes de a sessão do provedor ser aberta.
Uma oferta já enviada ao provedor pode terminar primeiro, e a chamada
que ela criou é então desligada, para não executar até o limite do próprio provedor.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as AgenticOS
    participant P as OpenAI
    B->>S: start (agent, SDP offer)
    S->>S: refusals, run and call row, commit
    S->>P: answer the offer
    P-->>S: SDP answer, call id
    S-->>B: answer, then ready
    B->>P: audio over WebRTC
    S->>P: sideband: tools, approvals, transcripts
    B->>S: end, or the socket closes
    S->>P: hang up the call
    S-->>B: ended
```

Duas coisas são recusadas de propósito. Uma oferta que abre um **canal de dados** (uma
seção `m=application`) é recusada: o navegador nunca precisa de um, e um canal de dados
permitiria à página enviar eventos ao provedor pelas costas do servidor.
E **nenhum segredo de cliente é jamais gerado**, então o navegador nunca mantém uma credencial
que poderia abrir uma chamada própria.

**Azure, Gemini e xAI, pelo relay.** O navegador transmite áudio PCM de 16 bits
pelo mesmo socket, na taxa de entrada do modelo, e reproduz o que volta na
taxa de saída dele. Quando você fala por cima do agente, o servidor corta a resposta dele e
diz ao navegador para descartar o que ele tem na fila. Áudio que chega muito mais rápido
do que alguém fala é descartado, e uma inundação sustentada encerra a chamada.

## O que uma chamada pode usar { #what-a-call-can-use }

Uma chamada executa o agente que a spec publicada dela descreve, construído pela mesma fábrica que
uma execução de texto. As diferenças vêm da sessão em tempo real: as ferramentas dela são fixadas
quando a chamada conecta e só podem estreitar durante ela (veja
[Quando o acesso muda durante uma chamada](#when-access-changes-during-a-call)), ela não pode pausar para uma aprovação, e não pode carregar um
workspace (espaço de trabalho), um navegador, um desktop nem delegados. Esses, a chamada entrega ao próprio modelo de texto do agente.

| Por voz | Capacidades |
|---|---|
| Como estão | relógio (a hora nas instruções é fixada quando a chamada conecta), contexto, conhecimento, pesquisa na web, busca de páginas (fetch), gráficos, artefatos, execução de código, busca em conversas, arquivos de memória, planejamento, limites de saída de ferramenta, geração de imagem, texto para fala |
| Na tela | perguntar ao usuário: em `/chat`, o card da pergunta aparece na visão da chamada, lido em voz alta também, e quem chama toca numa resposta ou a diz; a chamada de um widget ou página hospedada não recebe isso |
| Adaptado | skills (habilidades): carregadas como instruções sob demanda, sem as ferramentas que uma execução de texto usa para lê-las |
| Descartado | busca de ferramentas: as ferramentas MCP que ela teria adiado são passadas diretamente à chamada |
| Mapeado | pensamento: vira a própria configuração de raciocínio do modelo em tempo real, onde o modelo tem uma |
| Entregue | sandbox, uso de navegador, uso de computador, subagentes, o agente de código, geração de vídeo, trabalho enquanto ferramentas executam: feito pelo modelo de texto do agente, veja [Entregando trabalho](#handing-work-off) |

O card Voice do Builder lista as capacidades que este agente entrega em chamadas.

### Entregando trabalho { #handing-work-off }

Quando o agente tem uma capacidade (capability) que uma chamada não pode carregar, a chamada dele ganha mais uma
ferramenta, `hand_off`. O modelo da chamada descreve a tarefa, e o mesmo agente a executa
no próprio modelo de texto dele, o que a aba Build (construir) dele referencia: com a sandbox, o
navegador e os subagentes, no mesmo workspace, sob o mesmo orçamento. Ele
responde com o que fez, e o modelo da chamada diz isso em voz alta.

- **A chamada continua enquanto isso.** O agente diz primeiro que está trabalhando nisso, e
  a barra da chamada mostra cada etapa conforme executa.
- **Cada etapa é mantida.** As etapas são salvas no turno que entregou o trabalho,
  então a conversa as mostra depois como mostra as de um chat.
- **As aprovações são da chamada.** Uma ferramenta controlada que o modelo de texto chama, ou que um dos
  subagentes dele chama, mostra o mesmo card de aprovação que uma que a chamada faz. A
  chamada de um visitante também não carrega nenhuma ferramenta controlada aqui.
- **Uma chamada que sempre pergunta é decidida em texto.** Uma ferramenta como `share_memory`
  espera alguém lendo exatamente o que ela mudaria, o que um card de voz
  não consegue mostrar. A chamada a recusa e o agente sugere pedir no chat de texto.
- **Uma entrega de cada vez.** Cada uma continua a partir do que a última fez naquela
  chamada, então "now send that file" (agora envie esse arquivo) funciona depois de "write it up" (escreva isso).
- **Uma falha é dita, não escondida.** Uma entrega que fica sem orçamento ou
  etapas, ou cujo modelo falha, volta como uma frase que o agente diz; a
  chamada continua.

Uma entrega leva o tempo que o trabalho leva, muitas vezes um minuto ou mais, e gasta no
modelo de texto além do da chamada.

**Estilo falado embutido.** Toda chamada adiciona a mesma orientação às
instruções do agente: frases curtas; nenhum markdown, listas, tabelas ou links lidos em voz alta;
números e datas ditos do jeito que uma pessoa os diz; nomes, valores, endereços e
datas lidos de volta antes de agir sobre eles; e dizer quando está esperando uma
aprovação, em vez de alegar um resultado primeiro. A chamada de um visitante não recebe nada
sobre aprovações; o agente é instruído, em vez disso, a dizer claramente o que não consegue fazer na
chamada. A própria nota de voz do agente vem depois disso.

**Texto de outros autores.** Uma execução de texto envia texto que quem publicou o agente não
escreveu num nível mais baixo (veja
[autoridade das instruções](security.md#instruction-authority)). Uma sessão em tempo real
ainda não tem canal para esse nível, então uma chamada trata esse texto de forma diferente:

- Instruções de projeto, skills, arquivos de contexto, os detalhes da pessoa e os
  rótulos de contas conectadas ficam nas instruções da chamada, com a
  autoridade de quem publicou. A chamada precisa deles para fazer o trabalho dela.
- As instruções de um servidor MCP ficam fora da chamada. As ferramentas do servidor continuam
  disponíveis. Se o agente precisa de uma regra dessas instruções em chamadas, coloque a
  regra nas próprias instruções do agente.

Por WebRTC, o agente é resolvido duas vezes, uma para responder à oferta e uma para o
sideband. Servidores MCP são conectados duas vezes e instruções dinâmicas executam
duas vezes, então uma consulta de memória é paga duas vezes; as duas são medidas na execução.

## Aprovações numa chamada { #approvals-in-a-call }

Uma sessão em tempo real não pode pausar, então uma aprovação é decidida dentro da chamada.

Quando o agente chama uma ferramenta que precisa de uma aprovação, o servidor escreve a
linha de aprovação na hora e mostra à pessoa na chamada um card: a ferramenta, **os
argumentos exatos com que ela executará** e o que se ouviu quem chamou dizer. Um
nome ouvido errado é o risco aqui ("Acme" ouvido como "Ahmad"), e o card é a
verificação disso. Aprovar executa exatamente aqueles argumentos, uma vez; a mesma ferramenta chamada
de novo precisa de uma nova aprovação. Uma segunda decisão no mesmo card, enviada antes de a
primeira chegar, não muda nada: a primeira decisão vale.

- **60 segundos** sem uma decisão expiram o pedido, sem quem decida, e
  o agente diz isso.
- Só **a pessoa na chamada** decide, e só com `approvals:decide`. A
  fila de aprovações recusa um pedido que pertence a uma chamada ao vivo, e a varredura de aprovações
  obsoletas o mantém intacto.
- Um membro **sem** `approvals:decide` mantém a ferramenta. Quando o agente acessa
  ela, a chamada mostra um aviso, a ferramenta é recusada, e o agente diz que
  isso precisa de uma aprovação que quem chamou não pode dar por voz e sugere o chat de texto.
- Um **visitante anônimo** num widget ou numa página hospedada nunca vê uma ferramenta que
  precisa de uma aprovação: essas ferramentas ficam fora da chamada por completo.

Quando o modelo chama uma ferramenta que a chamada não tem, seja uma deixada de fora para um
visitante ou um nome que ele inventou, a ferramenta não executa. O modelo é informado de que a ferramenta
não está disponível nesta chamada, o agente diz que não consegue fazer isso, e a chamada
continua.

Uma chamada terminando, por qualquer motivo, expira o que ela ainda estava esperando.

## Quando o acesso muda durante uma chamada { #when-access-changes-during-a-call }

Um modelo em tempo real recebe as ferramentas dele uma vez, quando a chamada conecta, e não
recebe uma lista nova enquanto a chamada dura. O que a chamada ainda pode fazer é verificado
pelo servidor, em vez disso, cada vez que o agente chama uma ferramenta. A verificação lê, naquele
momento, o que uma chamada começando agora teria permissão de fazer:

- o acesso de quem chamou ao agente, como o heartbeat o verifica;
- a versão publicada pela qual a chamada responde (a versão que um número de telefone
  fixa, ou a que o ambiente da chamada executa);
- cada conexão MCP da organização a que a chamada tem acesso: ainda ativada, ainda vinculada
  ao agente, permitida pela política do servidor, com o mesmo endereço e
  autorização, e uma lista de permissões que manteve toda ferramenta que tinha;
- a própria conta de quem chamou atrás de cada vínculo MCP pessoal: o vínculo ainda
  publicado, a conta ainda dela e ativada, permitida pela política do servidor,
  com o mesmo endereço e autorização, e as listas de permissões nas duas ainda
  mantendo a ferramenta;
- o próprio servidor MCP da plataforma: ainda vinculado, com uma lista de permissões que manteve a
  ferramenta.

Uma mudança só estreita a chamada:

| Desde que a chamada conectou | Quando o agente chama a ferramenta |
|---|---|
| Quem chamou perdeu o acesso ao agente | Toda ferramenta é recusada; o próximo heartbeat encerra a chamada |
| Uma capacidade foi desligada na versão publicada | As ferramentas dela são recusadas |
| Quem publicou desativou uma ferramenta de integração nativa | A chamada recusa essa ferramenta mesmo se quem publicou também a renomeou |
| Uma integração perdeu uma conta, trocou o tipo de conta ou mudou para um nome de conta pessoal diferente | A chamada recusa as ferramentas da integração. Uma chamada nova usa a seleção atualizada |
| Uma capacidade agora usa um segredo diferente, incluindo uma chave de fala herdada | A chamada recusa as ferramentas que usavam o segredo anterior |
| Um servidor MCP foi desvinculado, ou a conexão dele ou a própria conta de quem chamou nele foi desativada, excluída, movida, reautorizada ou restringida | As ferramentas dele são recusadas |
| Uma ferramenta agora precisa de uma aprovação | Ela pergunta à pessoa na chamada, como em [Aprovações numa chamada](#approvals-in-a-call); a chamada de um visitante a recusa |
| Uma capacidade ou uma ferramenta foi adicionada, ou uma aprovação removida | Nada muda até a próxima chamada |

Uma ferramenta recusada não executa. O modelo é informado de que a ferramenta foi retirada durante a
chamada, o agente diz que não consegue mais fazer isso, e a chamada continua. O próximo
heartbeat também diz ao modelo, uma vez, quais ferramentas dele foram retiradas, para ele
parar de oferecê-las. A mesma verificação se aplica ao trabalho que uma chamada entrega ao
modelo de texto do agente.

As ferramentas que toda chamada recebe, como entregar trabalho, ficam como estavam quando
a chamada conectou.

## Limites e custo { #limits-and-cost }

**Tempo.** Uma chamada executa no máximo a chamada mais longa do agente: 10 minutos quando a
seção Voice não referencia nenhuma, e nunca mais de 50. O relógio dela começa quando a chamada
está pronta, como o temporizador da visão da chamada faz, então o tempo de configuração não conta. Um minuto
antes do fim, a visão da chamada é avisada. No fim, o agente diz uma frase curta
sobre o porquê e a chamada para, como `time_limit`.

**Minutos.** Minutos de chamada são contados a partir das linhas de chamada (`voice_calls`): cada
chamada até o fim dela, ou até o último heartbeat dela enquanto ainda está executando. Não há
limite mensal de minutos; os orçamentos abaixo limitam o que as chamadas gastam. O card
"Voice minutes" (minutos de voz) do painel e `GET /api/v1/voice/usage` leem as mesmas linhas.

**Dinheiro.** Chamadas contam contra os orçamentos do agente e da organização, como
execuções de texto fazem:

- Antes de uma chamada começar, a duração mais longa possível dela vezes o
  preço por minuto no pior caso do modelo é verificada contra o orçamento restante. Uma chamada que
  não poderia ser paga é recusada, em vez de iniciada e cortada.
- Durante a chamada, cada resposta é medida conforme termina, e o orçamento é
  relido a cada heartbeat. O limite de custo da sessão pode passar em no máximo
  uma resposta (duas no Azure, cuja implantação é precificada aqui como o modelo-base
  dela).
- Todo heartbeat também escreve o custo da chamada até ali na execução dela, então as verificações de orçamento
  de outras execuções e chamadas veem o gasto de uma chamada ao vivo em 15 segundos, não
  só quando ela termina.
- Uma resposta que a sessão em tempo real deixa sem preço é precificada aqui a partir das contagens de token
  dela, e o limite de custo da sessão a conta. Uma que não pode ser precificada
  de nenhum jeito é registrada como sem preço.
- A xAI é cobrada por minuto conectado, na tarifa do catálogo.
- Um modelo cujo preço não pode ser calculado é recusado na configuração, então um orçamento
  nunca fica silenciosamente sem aplicação.
- Transcrever a fala de quem chamou não é precificado, então o custo registrado de uma chamada fica
  um pouco abaixo do que o provedor cobra.

**Concorrência.** Uma pessoa mantém uma chamada de cada vez
(`VOICE_MAX_CALLS_PER_USER`, padrão 1). Uma chamada desligada um momento atrás ainda
conta até o fim dela ser registrado, então uma chamada nova da mesma pessoa espera até
quatro segundos por ela antes de recusar como `busy`: "Call again" (ligar de novo) logo depois de End
inicia uma chamada. Um embed mantém no máximo três chamadas abertas, de todos os visitantes
juntos (`VOICE_MAX_CALLS_PER_EMBED`); um quarto chamador é recusado como
`line_busy`. Veja [Configuração](configuration.md#voice-calls).

## Encerrando uma chamada, e o que limita uma perdida { #ending-a-call-and-what-bounds-a-lost-one }

Fechar o socket não encerra uma chamada WebRTC da OpenAI: o áudio é do
navegador e do provedor, e a chamada continua falando e cobrando até ser
desligada ou alcançar o limite próprio de uma hora do provedor. Então desligar é
trabalho do servidor, em todo caminho:

1. **Um `finally` em toda saída.** Desligar, um limite, um socket perdido, um erro,
   um acesso revogado ou um desligamento, tudo termina na mesma desmontagem. Ela registra o
   fim da chamada, para uma reconexão esperando por ela não esperar também o desligamento,
   depois desliga a chamada do provedor (o endpoint de desligamento da OpenAI; uma chamada de relay termina
   quando o servidor fecha o socket upstream dela), depois termina a execução com o
   custo dela.
2. **Heartbeats.** O processo que mantém uma chamada escreve o custo e os segundos dela a cada
   15 segundos, desde o início da configuração, para um início lento não ser confundido com uma
   chamada perdida. Cada heartbeat também verifica novamente a sessão de quem chamou, a
   filiação, o acesso ao agente e o estado publicado do agente, e
   encerra a chamada quando qualquer um deles falha. Ele também diz ao modelo quais ferramentas
   dele foram retiradas desde o último heartbeat (veja
   [Quando o acesso muda durante uma chamada](#when-access-changes-during-a-call)). A chamada de um visitante também precisa do embed
   ainda ativo, com chamadas ligadas e apontado para o mesmo agente.
3. **A varredura.** Um job agendado, a cada minuto e uma vez na inicialização, desliga
   qualquer chamada cujo heartbeat é mais velho que 45 segundos, ou cujo fim foi registrado
   há mais de 45 segundos, mas cujo desligamento falhou. Ela precisa só do id da chamada
   e da chave, e fecha cada chamada por si, então uma chamada que ela não consegue fechar
   não segura as outras. Uma chamada que ela não consegue desligar, como uma cuja chave
   não pode mais ser lida, é encerrada como abandonada quando tem uma hora, altura em que
   o provedor já a encerrou.
4. **Desligamento.** Um servidor instruído a parar desliga as próprias chamadas antes de sair.
5. **O navegador** fecha a conexão peer dele quando a aba é escondida de vez
   (`pagehide`) ou o socket fecha. Isso é uma conveniência; os quatro acima são
   a garantia.

!!! danger "O pior caso para uma chamada perdida da OpenAI"

    Se toda rede de segurança falhasse, uma chamada silenciosa custa quase nada e uma
    falante, cerca de $5–15 pela hora dela. O risco maior não é o dinheiro: é
    a chave da sua organização mantida aberta sem ferramentas, sem aprovações e sem auditoria.
    A varredura fecha essa janela para cerca de um minuto.

## Reconectando { #reconnecting }

Uma conexão caída ganha **uma nova tentativa automática em 10 segundos**. A nova
conexão só é aceita para a mesma pessoa, agente e conversa, só
com o token de retomada que a conexão anterior recebeu quando foi configurada, e
só em 10 segundos do fechamento da anterior. O servidor mantém só
um hash desse token. Uma reconexão encerra a conexão anterior se ela ainda estiver
meio aberta, e a conta como terminando no último heartbeat dela.

Tempo e orçamento são carregados: uma reconexão continua o relógio da chamada em vez de
reiniciá-lo, e a visão da chamada mantém o limite de tempo inteiro da chamada. Uma chamada
já feita de 20 conexões não é retomada de novo, então o tempo dela não pode escapar
da contagem.

A nova sessão começa a partir dos turnos salvos até ali, como **texto**, então nada é
repetido, nenhuma ferramenta executa duas vezes e o áudio não é cobrado de novo. Quando esses turnos
preencheriam mais da metade da janela de contexto do modelo, os mais antigos viram um
resumo curto escrito pelo modelo de chat do agente (cobrado na execução) e os
recentes seguem palavra por palavra.

Cada conexão é a própria execução, vinculada à que ela retomou. Atividade mostra a
cadeia como uma chamada, com o tempo e o custo de toda conexão somados.

!!! note "A própria retomada do Gemini"

    O Gemini encerra as conexões dele depois de cerca de dez minutos e as retoma
    no processo, dentro de uma chamada. Uma reconexão do navegador é uma sessão nova
    semeada com texto, como para todo outro provedor.

## Transcrições { #transcripts }

Cada turno é salvo no momento em que termina, como uma mensagem comum na
conversa: as palavras de quem chamou, da transcrição de entrada; as do agente, do que
ele disse. Chamadas de ferramenta aparecem inline, como no chat de texto; uma ferramenta que pediu ao
modelo para tentar de novo é salva como falhada, com um aviso genérico em vez do
texto de erro da própria ferramenta. Uma queda perde no máximo o turno em andamento, e uma
reconexão não consegue salvar um turno duas vezes.

Quando você fala por cima do agente, a resposta dele é cortada no que você ouviu e marcada como
interrompida. Pelo relay, o servidor sabe exatamente o que foi reproduzido. Por
WebRTC, ele não sabe, então o corte é uma estimativa, feita a partir de quando você começou
a falar. As legendas ao vivo podem correr um pouco à frente do áudio.

**Barreiras de proteção (guardrails)** executam nas transcrições. Uma ocorrência nas palavras do agente o corta
no meio da frase e mostra um aviso; um acerto nas palavras de quem chamou não é anunciado.
De qualquer jeito, o acerto é contado na chamada e o turno inteiro é salvo como
`[withheld by a guardrail]`, e uma barreira de proteção que mascara em vez de bloquear
salva o texto mascarado. Palavras faladas não podem ser filtradas antes de serem ouvidas -
o card Voice diz isso.

Ferramentas são triadas no caminho de volta: o resultado de uma ferramenta é triado, e bloqueado,
antes de o agente lê-lo. A verificação antes de uma ferramenta executar é a aprovação, para
ferramentas que precisam de uma. Barreiras de proteção não triam os argumentos de uma ferramenta.

## Perguntas frequentes { #frequently-asked-questions }

### O áudio é gravado? { #is-audio-recorded }

Não. A chamada mantém só texto: a transcrição de cada turno é salva como uma mensagem na
conversa, e nenhum áudio é armazenado por esta implantação, no banco de dados,
em disco ou em memória depois da chamada. O que o provedor mantém é governado pelo
seu acordo com esse provedor.

### Por que um visitante não pode aprovar uma ferramenta? { #why-cant-a-visitor-approve-a-tool }

Um visitante num widget ou numa página hospedada é anônimo, e uma aprovação é uma
decisão pela qual alguém precisa responder. Então ferramentas que precisam de uma aprovação são
deixadas fora da chamada de um visitante por completo, e o agente diz claramente quando não consegue
fazer alguma coisa ali.

### O que acontece se minha aba fecha no meio da chamada? { #what-happens-if-my-tab-closes-mid-call }

O socket fecha, e o servidor desliga a chamada do provedor e registra o
tempo e o custo dela. Se o próprio servidor parou, a varredura desliga a chamada em
cerca de um minuto do último heartbeat dela. Os turnos ditos antes de a aba fechar já estão
salvos na conversa.


## Chamadas telefônicas { #telephone-calls }

Configure um bot de SMS Twilio existente, apoiado no cofre, em Channels, depois ative a rota telefônica dele. Use um `PUBLIC_BASE_URL` HTTPS, copie a URL de entrada exibida para o webhook Voice (POST) do número, e mantenha callbacks de status assinados acessíveis. Selecione um embed de voz público publicado para chamadas de entrada; o identificador de quem chama nunca autentica um visitante de entrada. O modelo em tempo real existente executa por um relay de áudio do servidor, com transcrições de texto e nenhuma gravação de áudio.

Em Configurações → Notifications (configurações → notificações), selecione sua identidade SMS verificada e permita explicitamente chamadas, relatórios falados e/ou transferências. Defina seu fuso horário, horários de silêncio, limite diário e idioma do relatório. Essas permissões são independentes do consentimento de notificação por SMS. Relatórios podem chegar à caixa postal; ativá-los autoriza essa possibilidade. Você pode revogar o consentimento a qualquer momento. Um administrador define duração da rota, concorrência, contagens de chamadas, contatos de transferência e o orçamento telefônico diário.

Use o discador pessoal para uma conversa ou um relatório falado. A capacidade `phone_calls` vincula uma rota: `call_me` chama só o contato que optou por participar do membro autenticado. Rotinas agendadas podem enviar relatórios falados, mas não conseguem iniciar uma conversa interativa com autoridade de fonte mais ampla. `list_phone_transfer_contacts` retorna IDs de contato permitidos; `transfer_phone_call` e `end_phone_call` afetam só a sessão telefônica confiável atual. Transferências mantêm o teto de tempo original e exigem o consentimento separado do destino.

Todo pedido de saída tem uma chave de idempotência durável. Aceitação desconhecida do provedor espera um callback assinado e nunca redisca automaticamente. Consentimento, filiação, autoridade da fonte e gerações da rota são verificados de novo antes da execução e durante chamadas ativas. Um relatório preparado não é prova de que uma pessoa o ouviu. Cards de chamada mostram estado do provedor, custo estimado e links de transcrição disponíveis; chats privados de fonte podem continuar em privado, enquanto chats compartilhados de projeto recebem um recibo sem a transcrição privada.

Insira um preço conservador por minuto cobrindo o destino, a síntese de voz e outras taxas aplicáveis. A plataforma reserva minutos arredondados, incluindo uma possível perna de transferência, antes de chamar; essas estimativas são separadas dos orçamentos de modelo de IA e não são uma fatura da Twilio. Recibos expiram depois de 30 dias; conversas mantêm a política normal de retenção delas. A exportação pessoal inclui seu consentimento e recibos sem credenciais do provedor. Valide números reais, áudio, caixa postal, transferência e cobrança do provedor na sua própria conta Twilio antes de confiar em chamadas ao vivo.


Selecione os agentes permitidos a solicitar chamadas ou relatórios agendados. Contato por caso importante precisa de uma adesão adicional e dos seus critérios escritos de importância. O agente lê esses critérios e os casos abertos da conversa atual com `get_phone_contact_policy`, depois fornece o ID de desfecho existente e a avaliação dele para `call_me`. Defina um atraso zero para contato imediato ou um atraso depois da primeira notificação não lida.

Confirmar, resolver ou silenciar esse desfecho, ou ler a notificação dele, cancela chamadas enfileiradas e solicita o encerramento de chamadas já iniciando ou ativas. Admissão de caso e mudanças de notificação compartilham travas do banco de dados; um pedido ao provedor em andamento é desligado assim que o ID da chamada dele chega. Cada caso permite uma tentativa telefônica; essa deduplicação sobrevive à expiração do recibo. Conversas de fonte e permissões atuais continuam exigidas.

A exclusão de conta e organização é recusada enquanto chamadas telefônicas permanecerem inacabadas. Encerre essas chamadas e espere o status final delas antes de tentar a exclusão de novo; isso preserva os callbacks do provedor e os limites de duração. A exportação pessoal inclui todos os desfechos, incluindo casos sem nenhuma tentativa telefônica, com o conteúdo completo contado contra o limite de tamanho da exportação.

A substituição de credencial de bot SMS também é recusada até as chamadas telefônicas dele terminarem. Cancelar enquanto um pedido de discagem ainda está em andamento registra a intenção de parar e desliga assim que o ID da chamada do provedor chega. A limpeza confirma essa intenção antes de contatar o provedor, permitindo que callbacks de status assinados liquidem o recibo concorrentemente.

O ElevenLabs Realtime adiciona `eleven_realtime_v1_mini` e `eleven_realtime_v1_max` pelo relay PCM de 24 kHz, usando a voz padrão `brian` e detecção semântica de turno.

O SDK não relata cobranças de token. Chamadas com um orçamento de gasto configurado são recusadas antes de conectar; chamadas sem um orçamento de gasto mantêm o teto de tempo e registram o áudio conectado como um piso (valor mínimo) de custo, não uma conta completa. A tarifa de áudio do catálogo é US$ 0,08/minuto (US$ 0,16 em rajada); cobranças de token são adicionais. O valor de contexto 16k é um orçamento conservador da plataforma para semear histórico, não uma janela de contexto publicada do fornecedor. A integração é testada offline contra a construção do SDK e transportes controlados, não contas ao vivo. [SDK](https://pydantic.dev/docs/ai/api/realtime/elevenlabs/), [preços da API ElevenLabs](https://elevenlabs.io/pricing/api).

Omitir o idioma em tempo real usa inglês; o seletor Voice mostra esse padrão em vez de oferecer detecção automática de idioma.
