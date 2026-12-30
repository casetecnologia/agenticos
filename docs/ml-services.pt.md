---
source_sha: "0bfa52a4b1db"
---

# Os serviços de ML { #the-ml-services }

Quatro serviços nesta plataforma podem ser chamados por conta própria, sem iniciar uma
conversa e sem executar um agente: análise de documentos, OCR, fala para
texto e detecção de dados pessoais. Eles são as mesmas implementações que os agentes
usam, acessadas diretamente — um conjunto de analisadores, um conjunto de detectores, um
cliente de transcrição.

Eles existem porque outro componente pode precisar deles. Uma fila que tem de ler um
formulário de inscrição digitalizado, um job em lote redigindo uma exportação, um serviço que quer
uma transcrição — nenhum deles quer uma janela de chat, e nenhum deles deveria ter de
fingir ser uma.

## O que é entregue, e o que não é { #what-is-delivered-and-what-is-not }

Cada família de serviço é uma linha aqui. **served** significa que um endpoint nesta
implantação o responde com o motor nomeado ao lado dele. **dependency** significa que a
família é exigida e algo está faltando, e a nota diz o quê.
**prepared** é preparação de arquitetura: nenhum motor é entregue, e o ponto de
extensão pelo qual ele chegaria está nomeado.

`GET /api/v1/ml/services` responde com esta mesma tabela, de modo que uma integração pode
lê-la, em vez de confiar em uma página.

| Serviço | Requisitos | Endpoint | Estado | Motor |
|---|---|---|---|---|
| `document_analysis` | FA-069, FA-070 | `POST /api/v1/ml/documents/analyze` | served | LiteParse ou PyMuPDF, localmente |
| `ocr` | FA-069, FA-071 | `POST /api/v1/ml/documents/ocr` | served | OCR do LiteParse: Tesseract incluído, ou um servidor OCR registrado |
| `speech_to_text` | FA-069, FA-072 | `POST /api/v1/ml/audio/transcriptions` | served | O próprio endpoint de transcrição da organização |
| `pii_detection` | FA-069, FA-073 | `POST /api/v1/ml/privacy/pii` | served | Os detectores de padrão que as barreiras de proteção (guardrails) usam |
| `pii_named_entities` | FA-073, DA-007 | — | dependency | Nenhum nesta implantação |
| `image_analysis` | FA-074 | — | prepared | Nenhum nesta implantação |

Duas linhas dizem não, e ambas dizem por quê. **Entidades nomeadas** — o nome de uma pessoa, um
endereço postal — não têm forma de padrão, de modo que nenhuma expressão regular as encontra:
isso precisa de um modelo de entidade nomeada por idioma no escopo.
O endpoint de detecção carrega as categorias extras no dia em que um for fornecido, e
até então ele não as reivindica. **Análise de imagens** é marcada como escopo futuro
nos próprios requisitos.

## Chamando um { #calling-one }

Autenticação, o cabeçalho da organização e o envelope de erro são os próprios da
[API HTTP](api.md). Não há chave separada, nenhum host separado e nenhuma
segunda forma de entrar, o que é deliberado: uma superfície com sua própria porta da frente é uma
superfície com seus próprios erros.

Uma permissão controla todos os quatro: **`ml:invoke`**. Ela deliberadamente não é
`agents:run` — uma integração que analisa documentos não deveria, com isso, ser capaz
de gastar o orçamento de modelo da organização. Cada papel, exceto Viewer (leitor), a detém.

```bash
curl -X POST "$BASE/api/v1/ml/documents/ocr" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -F "file=@scan.pdf" \
  -F "language=deu"
```

A resposta carrega as páginas em ordem, os trechos preparados, e o tamanho e
hash do arquivo:

```json
{
  "filename": "scan.pdf",
  "filetype": "pdf",
  "byte_size": 184320,
  "content_hash": "9f2c…",
  "pages": [{"page_num": 1, "content": "Antrag auf …"}],
  "chunks": ["Antrag auf …"]
}
```

### Análise de documentos { #document-analysis }

`POST /api/v1/ml/documents/analyze` lê o que um documento já carrega. O
campo `parser` escolhe entre `liteparse`, que preserva o layout e lê
formatos de escritório onde o LibreOffice está instalado, e `pymupdf`, que lê PDFs
e `.docx` e é mais rápido. Um `.docx` é lido pelo motor escolhido, não por um
leitor incorporado separado. `chunk_size`, `chunk_overlap` e `chunking_strategy` moldam os
trechos preparados; as estratégias são `recursive`, `fixed`, `markdown` e
`structured`, e qualquer outra grafia é recusada, em vez de tratada silenciosamente como
`recursive`.

`chunk_overlap` tem de ser **menor** que `chunk_size`. Um valor igual é recusado —
e não por preciosismo: o divisor o aceita e depois avança cerca de um
separador por trecho, mantendo uma cópia quase completa do último, de modo que um
envio legal responde com um documento multiplicado muitas vezes.

Um documento sem nada legível nele é recusado, em vez de respondido com uma
lista de páginas vazia, e a recusa diz para chamar OCR em vez disso — que é o que uma digitalização
analisada por sua camada de texto sempre precisa.

### OCR { #ocr }

`POST /api/v1/ml/documents/ocr` reconhece o texto em cada página, quer
a página carregue ou não uma camada de texto. Essa é a diferença da ingestão, que
detecta automaticamente e pula o reconhecimento onde o texto já está ali: um chamador que
pediu OCR pediu que as páginas fossem lidas como imagens.

`language` é um código Tesseract, que tem três letras — `pol`, não `pl`. A
imagem entregue instala **`eng` e `pol`**, e esses são os dois que o endpoint
aceita: um código sem pacote de idioma atrás dele falha dentro da análise, de modo que é
recusado na fronteira, em vez disso. Uma implantação que instala mais pacotes amplia a
lista na mesma alteração.

`ocr_service_id` referencia um servidor OCR registrado sob
[conexões de serviço](configuration.md), de modo que uma implantação executando seu próprio sidecar de reconhecimento
envia as páginas para lá; omita-o e o motor incluído com o analisador
as lê. De qualquer forma, as páginas permanecem na própria rede da implantação.

Um `.docx` é reconhecido como qualquer outro documento: o motor escolhido o lê
(o LiteParse o converte por meio do LibreOffice), de modo que uma página digitalizada dentro de um é
reconhecida também.

Uma chamada reconhece no máximo **200 páginas** e tem **120 segundos**, ambos mais estreitos
que os da ingestão, porque um chamador está esperando por isso e ninguém espera por uma
ingestão.

### Fala para texto { #speech-to-text }

`POST /api/v1/ml/audio/transcriptions` transcreve uma gravação com uma chave do
cofre da organização. `provider` e `model` referenciam o que usar; omitir
**ambos** aceita o padrão de fala para texto da organização do
[cartão Voz](console.md#the-voice-card), ou o primeiro par oferecido da implantação
onde ela não tem nenhum, e indicar um provedor sem um modelo aceita o primeiro modelo daquele provedor.
O que ele nunca faz é recorrer ao provedor padrão quando um
provedor foi nomeado.

Uma gravação também é mantida no teto próprio de 25 MB do cliente de transcrição, mesmo
onde `ML_MAX_UPLOAD_SIZE_MB` é maior, de modo que uma gravação superdimensionada é recusada como
sendo superdimensionada, em vez de chegar ao motor e voltar como um 503 sobre uma
chave.

**A chave é nomeada, nunca consultada.** `secret_id` referencia a chave do cofre com a qual enviar
a gravação: uma chave de API cuja finalidade é o provedor, que o chamador
pode visualizar. Omita-o e a chave padrão da organização é usada, mas somente para o
provedor para o qual essa chave foi escolhida; qualquer outro provedor sem um `secret_id` é
recusado como `not_configured`. Uma chave nomeada para outro provedor, de outro tipo,
ou uma que o chamador não pode ver é recusada no campo `secret_id`. A própria
`OPENAI_API_KEY` da implantação nunca é usada.

Cada nível que configura fala para texto funciona da mesma forma: o modelo é uma escolha
do catálogo de fala para texto, e a chave é um segredo do cofre nomeado ao lado dele.
Nenhum perfil de modelo é lido — perfis são o que uma execução de texto usa — e nada escolhe
uma chave porque ela acontece de ser a única para um provedor. Com duas chaves OpenAI
no cofre, a nomeada é a que paga. A única exceção é um
[servidor auto-hospedado](#a-self-hosted-server), indicado no lugar da chave.

Uma recusa diz por quê em `details.reason`, aqui e em
[ditado](#dictation-in-chat) igualmente. O próprio texto de erro do provedor é registrado
e nunca retornado, porque um cliente de provedor coloca a URL da requisição, chave e
tudo, em sua mensagem.

| `reason` | Status | O que aconteceu |
|---|---|---|
| `not_configured` | 503 | Nenhuma chave utilizável é nomeada para o provedor — nenhuma escolhida, excluída, ou não mais uma que aquele nível pode usar — ou nenhum servidor utilizável para um auto-hospedado; para ditado, também ditado do servidor não configurado |
| `empty` | 400 | O motor não ouviu fala, ou a gravação não tem bytes |
| `unsupported_type` | 400 | Somente ditado: a gravação não é WAV PCM de 16 bits mono de 16 kHz — ou, onde a implantação aceita áudio comprimido, WebM, Ogg ou MP4 — ou, em uma página hospedada ou um widget, o comprimento de uma gravação comprimida não pode ser lido. `details.accepted` lista os tipos aceitos |
| `too_large` | 400 | Acima de 25 MB, ou acima do teto de ditado da organização em bytes ou em comprimento medido; `details.limit_seconds` referencia o limite |
| `not_json` | 503 | Um [servidor auto-hospedado](#a-self-hosted-server) respondeu algo que não é um objeto JSON — defina o `response_format` da conexão como `json`, ou verifique o endereço se o servidor nunca responde JSON |
| `provider_error` | 503 | O provedor recusou ou falhou a requisição |
| `timeout` | 503 | O provedor não respondeu dentro de 60 segundos |

#### Um servidor auto-hospedado { #a-self-hosted-server }

Um Whisper na sua própria rede, atrás de uma rota `/audio/transcriptions`
compatível com OpenAI, é uma [conexão de serviço](configuration.md) do tipo
`speech` com o provedor `openai_compatible`, registrada em
`POST /api/v1/service-connections` como um servidor de embedding ou de OCR — um
servidor whisper.cpp atrás de um adaptador compatível com OpenAI, por exemplo. A
conexão guarda o endereço, uma chave do cofre opcional — uma chave
`openai_compatible`, para um servidor que quer uma; uma conexão de toda a
implantação não tem chave — e o `response_format` a pedir: `json`,
`verbose_json` (como um servidor Whisper informa o comprimento da gravação) ou
nenhum, o padrão do servidor. O endereço segue a regra que todo endereço de
conexão segue: sem credenciais, sem query string, nunca um host link-local ou
de metadados da instância.

Deixe `response_format` sem definir só para um servidor cuja resposta padrão é
JSON: um cujo padrão é `text` faz toda gravação falhar como `not_json`, então
peça `json` a ele.

O servidor tem 60 segundos para responder a uma gravação, qualquer que seja o
comprimento dela. Teste a gravação mais longa que você aceita: em um servidor
sem GPU, baixe o limite de ditado da organização ou escolha um modelo menor,
porque uma resposta mais lenta falha como `timeout`.

O padrão de fala para texto da organização indica a conexão **no lugar de uma
chave**: `speech_to_text_provider` `openai_compatible`,
`speech_to_text_model` o nome pelo qual o servidor conhece o modelo dele — o
catálogo não lista nenhum, então qualquer nome é aceito — e
`speech_to_text_service_id` a conexão. Agentes e bots de canal que não indicam
um par próprio herdam isso, então o ditado no compositor e as notas de voz em
um canal vão para o servidor também. Indicar uma conexão que tem uma chave
exige `connections:view`, já que a chave dela então paga por toda gravação.

Escolher, mudar ou limpar o servidor é registrado no registro de auditoria da
organização como `organization.speech_server_changed`, com a conexão de antes
e a de depois.

Mover a conexão para outro endereço remove a indicação dela de toda organização
que a escolheu: quem pode editar uma conexão não é quem escolheu para onde as
gravações vão, então o par espera `org:settings` escolher o servidor de novo,
como faz quando a conexão é excluída. Uma gravação já a caminho quando a
mudança é confirmada também não a segue: a escolha da organização e o endereço
do servidor são lidos juntos quando a gravação é enviada, então ela é recusada
como `not_configured`. O registro de auditoria de cada organização registra a
remoção da indicação, por uma mudança ou uma exclusão, como
`organization.speech_server_unnamed`.

Desligue um servidor (`is_active: false`) antes de excluí-lo. Excluir a conexão
espera toda transcrição ainda sendo gravada nela — a de um turno de canal até
o turno ser confirmado, depois da última nota de voz dele, e em um servidor de
toda a implantação as de toda organização — enquanto desligá-lo não espera
nenhuma delas, e nenhuma gravação é enviada a ele depois que isso é confirmado.

Neste endpoint, `service_id` indica a conexão para `openai_compatible`;
omita-o para usar o servidor padrão da organização, que só é usado para esse
provedor. Uma conexão indicada aqui que a organização não pode ver, ou que foi
excluída, responde 404; uma de outro tipo ou provedor, ou desligada, é recusada
com 400 em `service_id`, e o nome da conexão está nessa mensagem só para um
chamador que detém `connections:view`.

`not_configured` é para o que é encontrado quando a gravação é enviada: nenhum
servidor padrão escolhido, ou o escolhido desde então excluído, movido,
desligado ou deixado sem uma chave armazenada para o endereço dele — o mesmo
motivo que uma chave de fornecedor ausente dá — ou uma conexão sem chave,
indicada por um chamador sem `connections:view`, que desde então recebeu uma
chave. A [verificação de prontidão do ditado](#dictation-in-chat) relata isso
como `no_server`.

Um servidor é aquilo para que a organização apontou, não um fornecedor, então a
resposta dele é limitada: pedida e mantida como corpo sem codificação, lida
dentro de 60 segundos e abandonada depois de 4 MB antes de ser analisada, nunca
seguida por um redirecionamento.

O comprimento da gravação que o servidor informa, que alimenta o registro de
uso, é limitado ao comprimento medido aqui — lido do contêiner da gravação ou
das amostras dela, ou como a plataforma do canal o relata — e nunca a mais de
um dia; a transcrição dele, a 30 caracteres por segundo desse comprimento, e
nunca a mais de 100.000 caracteres. A contagem de bytes não limita nenhum dos
dois: o Opus gasta quase nada com silêncio, então um minuto silencioso pode
levar menos bytes do que a taxa de bits mais baixa dele levaria. A linha de uso
dele indica a conexão, onde a de um fornecedor indica a chave.

Duas coisas ainda não estão lá. Um agente ou um bot de canal não pode indicar
um servidor próprio: um que indica `openai_compatible` é recusado com um
apontamento para as configurações da organização. E o cartão Voz do console e
o formulário de conexão não oferecem um servidor: registre-o e escolha-o pela
API. A rota do catálogo de fala para texto,
`GET /api/v1/providers/speech-to-text-models`, lista só fornecedores e os
modelos deles, então os seletores do console ficam inalterados. O cartão Voz
não chama de não pronto um par de servidor que ele não pode mostrar, e
**Conhecimento → Integrações** não lista conexões `speech`.

#### Ditado no chat { #dictation-in-chat }

`POST /api/v1/agents/{agent_id}/dictation` é o microfone no
[compositor `/chat`](console.md#dictation), quando a organização transcreve no
servidor. Ele aceita uma gravação como `file` e responde `{"text": "..."}`,
que o compositor coloca na caixa para a pessoa editar; nada é enviado
até que ela pressione Enviar. O chamador não referencia provedor, modelo ou idioma — esses
[se resolvem](#which-engine-a-recording-reaches) a partir do agente e da
organização — e a pessoa pode ditar para qualquer agente que ela pode executar, um Viewer
com uma concessão `use` nele incluído. Um agente que ela não pode executar responde 404, como
em todo outro lugar.

**O toggle é do agente.** Uma gravação é transcrita somente enquanto o toggle Ditado
publicado do agente, `speech_to_text.dictation`, está ligado; desligado, o compositor
usa o próprio reconhecimento do navegador, e uma gravação publicada mesmo assim é recusada como
`not_configured`, como é para um agente arquivado. O provedor, modelo e chave
então [se resolvem](#which-engine-a-recording-reaches) a partir do agente e da
organização. Da organização, definidos no
[cartão Voz](console.md#the-voice-card) por alguém detentor de `org:settings`, vêm
`speech_to_text_provider` e `speech_to_text_model` (um par do
catálogo de fala para texto), `speech_to_text_language` (um código ISO-639-1, ou null
para deixar o motor detectá-lo) e `dictation_max_seconds` (10 a 600, 300 por
padrão), que somente a organização define.

`GET /api/v1/agents/{agent_id}/dictation`, com o mesmo acesso, diz como o
microfone transcreverá antes de alguém gravar: `engine` (`server` ou
`browser`), `requested` (o toggle do agente), `server_available`,
`unavailable`, `max_seconds`, `provider` e `format`. `server_available`
precisa de um par que se resolve para este agente, o catálogo ainda oferecendo-o, e uma
chave utilizável nomeada ao lado do par — verificada quanto à existência, nunca aberta;
`engine` é `server` quando isso vale, o toggle está ligado e o agente não está
arquivado, e `browser` caso contrário.

Se ele for falso, `unavailable` diz qual metade está faltando:
`no_provider` (nenhum nível referencia um par), `not_offered` (o catálogo o retirou),
`no_key` (nenhuma chave utilizável é nomeada — escolha uma) ou `no_server` (nenhum
[servidor auto-hospedado](#a-self-hosted-server) utilizável é nomeado — escolha um). O formulário de embed lê
`server_available`, porque uma [página hospedada ou um widget](channels.md#dictation-on-a-widget-or-a-hosted-page)
não é controlado pelo toggle `/chat` do agente.

`provider` é aquele a que uma gravação teria acesso, e `format` em que gravar
para ele: `wav`, a menos que a implantação
[aceite áudio comprimido](deployment.md#what-a-dictation-may-be-uploaded-as)
e o catálogo de fala para texto diga que o provedor aceita o que o `MediaRecorder`
faz, caso em que `webm`. Decidido aqui, para que nenhum cliente mantenha uma lista própria.
Um agente sem nada publicado responde a partir das configurações da organização.

**Por padrão, um ditado é PCM bruto**: `audio/wav` (ou `audio/x-wav`,
`audio/wave`) contendo PCM inteiro de 16 bits, mono, 16 kHz, que cada navegador
grava a partir de Web Audio. O arquivo é lido estritamente — um trecho `fmt ` dizendo
exatamente isso, um trecho `data` de amostras inteiras, tamanhos que concordam com o arquivo -
e qualquer outro WAV, um estéreo, 48 kHz, 24 bits ou float incluído, é recusado como
`unsupported_type`. O provedor recebe as amostras contadas atrás de um cabeçalho
que o servidor constrói, nunca o cabeçalho do chamador ou qualquer outro trecho que o arquivo continha,
como `recording.wav`.

Se a implantação aceita áudio comprimido, `audio/webm`, `audio/ogg` e
`audio/mp4` também são aceitos, um sufixo de codec permitido, com `audio/x-m4a` e
`audio/m4a` lidos como `audio/mp4`, e `audio/opus` e `audio/x-ogg` como
`audio/ogg`. Eles são o que o `MediaRecorder` dos navegadores produz, e o provedor
os recebe como `recording.webm`, `recording.ogg` ou `recording.m4a`, a partir da
mesma tabela que referencia uma nota de voz de canal `voice.<ext>`.

A rota lê no máximo 25 MB do corpo; o teto de bytes da organização — os
bytes que `dictation_max_seconds` mais três segundos de PCM tomam, 32.000 por segundo,
e 4 KB para o contêiner — é aplicado ao que foi lido. Um corpo que o
limite de requisição da implantação recusa antes de a rota executar responde 413 sem um
`reason`, que o compositor lê como `too_large`.

Depois, o **comprimento é medido** antes de o provedor ser chamado, e uma gravação
mais longa que `dictation_max_seconds` é recusada como `too_large`, com três
segundos de graça, porque o compositor para em um tique de uma vez por segundo. Para PCM, o
comprimento são as amostras contadas, exatamente. O de uma gravação comprimida é lido de
seu próprio cabeçalho — a maior posição de grânulo de cada stream Ogg, o checksum de
cada página inteira verificado, somado quando streams são encadeados um depois do outro,
as datas/horas dos blocos WebM, o cabeçalho de filme, as tabelas de amostras ou os
cabeçalhos de fragmento MP4 — que um arquivo construído à mão pode subestimar. Uma cujo
comprimento não pode ser lido é aceita aqui, sob o teto de bytes; uma
[página hospedada ou um widget](channels.md#what-it-costs-and-what-bounds-it) recusa
uma.

Cada pessoa pode ditar `RATE_LIMIT_DICTATION_PER_MINUTE` vezes por minuto, 10 por
padrão, em um contador próprio, de modo que ditar não gasta a cota de ML de uma integração.
Cada ditado deixa um [registro de chamada](#what-is-recorded), sob
`speech_to_text` e contado em segundos de áudio — para PCM, o comprimento contado.
O compositor envia o comprimento que gravou como um campo de formulário `duration` ao lado de
`file`, usado somente para uma gravação comprimida para a qual nada mais declara um comprimento.

**O áudio nunca é armazenado**: ele é descartado quando a chamada retorna, e o
texto existe somente na resposta. Cancelar no navegador não cancela uma
gravação já enviada — o provedor ainda a transcreve, cobra a
conta da organização por ela, e a chamada é registrada.

!!! note "Na Mistral, o navegador grava WAV sempre, e menos idiomas são transcritos"

    A Mistral documenta entrada WAV e MP3 para Voxtral, não WebM ou Opus, que é o
    que Chrome e Firefox gravam. Então, quando o provedor para o qual uma gravação se resolve
    é Mistral, o compositor grava WAV de 16 bits mono de 16 kHz em cada navegador,
    mesmo onde a implantação aceita áudio comprimido. Um envio PCM tem cerca do
    dobro do tamanho do WebM que substitui — 32.000 bytes por segundo — e o
    limite de comprimento é o mesmo.

    A lista de idiomas é a do Whisper, que OpenAI e Groq aceitam. A Mistral declara
    13 idiomas para Voxtral, de modo que um idioma fixado que ela não aceita volta
    como `provider_error`. Na Mistral, deixe o idioma em detecção automática e tente uma
    gravação antes de confiar nela.

#### A qual motor uma gravação tem acesso { #which-engine-a-recording-reaches }

Três lugares podem indicar um motor de fala para texto: o
[cartão Voz](console.md#the-voice-card) da organização, o override
[`speech_to_text`](reference/spec.md#speech-to-text) de um agente, definida em seu próprio
[cartão Voz](console.md#an-agents-voice-card) e ao vivo uma vez publicada, e um
[bot de canal](channels.md#what-every-channel-shares). Eles se resolvem em duas metades:

| O quê | Vem do primeiro que o define |
|---|---|
| Provedor, modelo e chave, juntos | O bot, depois o agente, depois a organização |
| Idioma | O agente, depois a organização, depois o motor o detecta |

**A chave acompanha seu par.** Cada nível referencia uma chave ao lado de seu próprio
provedor e modelo, e os três se resolvem como um: um agente que define seu próprio
par o envia com sua própria chave, e nunca com a da organização. Assim, uma chave
nunca é enviada a um provedor pelo qual não foi emitida. Quais chaves um nível pode indicar:

| Nível | A chave deve ser |
|---|---|
| O padrão da organização | Uma chave de API para o provedor, **visível para a organização inteira** — a plataforma a gasta para todos. Verificado quando o cartão Voz é salvo, e novamente por gravação |
| O próprio par de um bot de canal | O mesmo: visível para a organização, porque as notas de voz de um bot são pagas em nome de quem quer que escreva para ele |
| O override de um agente | Uma chave de API para o provedor que o publicador pode visualizar, a regra que cada chave que uma spec de agente referencia segue. Verificado na publicação |

Uma chave que se torna privada depois de ter sido escolhida na organização ou em um bot para de
ser usada, em vez de continuar pagando pelas gravações de outras pessoas. Uma
chave excluída esvazia a referência naqueles dois níveis, e a spec de um agente
mantém o id até ser republicada com outra: de qualquer forma, o cartão Voz
e a verificação de prontidão dizem "escolha uma chave", e gravações são recusadas como
`not_configured` até que alguém o faça.

Assim, um agente polonês em uma organização configurada para inglês fixa `language: pl` e
mantém o provedor e a chave da organização. Um bot não tem idioma próprio; o
do agente ou da organização se aplica ao seu próprio par também. Nada se resolvendo
significa que nada é transcrito: ditado responde `not_configured`, e um bot diz que
não pode escutar.

Ditado lê a versão padrão publicada do agente, aquela que `/chat` executa. Um
bot lê o agente que seu vínculo serve — nunca um agente que alguém menciona com
`@slug`, porque uma gravação é transcrita antes de menções serem roteadas — na
versão que o ambiente desse vínculo fixa, aquela que a execução usará. Um agente em rascunho ou arquivado não tem
versão que alguém execute, e a organização responde sozinha.

### Detecção de dados pessoais { #personal-data-detection }

`POST /api/v1/ml/privacy/pii` aceita JSON, em vez de um arquivo:

```bash
curl -X POST "$BASE/api/v1/ml/privacy/pii" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -H "Content-Type: application/json" \
  -d '{"text": "write to ada@example.com", "categories": ["email"]}'
```

```json
{
  "counts": [{"category": "email", "count": 1}],
  "total": 1,
  "redacted_text": "write to [redacted:email]"
}
```

Cada categoria pedida é relatada, inclusive aquelas que não corresponderam a nada —
"procurado e ausente" e "não procurado" são respostas diferentes. As
categorias são `email`, `iban`, `credit_card`, `us_ssn` e `phone`, e cada
é correspondida por forma e depois verificada: Luhn para um cartão, ISO 7064 para um IBAN, o
plano de numeração do país e agrupamento de dígitos para um número de telefone, de modo que uma sequência de
dígitos não é relatada como uma conta ou um número.

Um número de telefone escrito com `+` é encontrado qualquer que seja seu país; um nacional,
como `415-555-0132`, é lido contra os países padrão das barreiras de proteção, `US,
GB, DE, PL`. O campo `phone_regions` que altera essa lista pertence às
barreiras de proteção de um agente, não a este endpoint.

O que volta são contagens e o texto mascarado, não as posições de cada correspondência.
Os detectores respondem com texto reescrito, e recuperar posições significaria
copiar sua tabela de padrões e seus checksums — uma cópia que silenciosamente para de
concordar com o original é pior que um contrato mais estreito.

## O que é registrado { #what-is-recorded }

Cada chamada deixa uma linha: qual serviço, qual organização, quem pediu, quantos
bytes entraram, quanto saiu, quanto tempo levou e como terminou.
`GET /api/v1/ml/calls` as lê de volta, do mais novo primeiro, e
`GET /api/v1/ml/calls/{id}` lê uma.

Uma chamada recusada também é registrada, e seu registro é confirmado antes que a recusa
desfaça a requisição — uma linha meramente adicionada àquela transação seria revertida
pela própria recusa que ela descreve, e um operador perguntando por que uma integração está
falhando seria informado de que o tenant não fez chamada alguma.

**Nenhum conteúdo é mantido.** O resultado volta na resposta e não é armazenado,
de modo que um documento analisado aqui não se torna um documento que esta implantação detém, e
texto enviado para ser escaneado em busca de dados pessoais não é retido em uma tabela que ninguém
pensou como um armazenamento de documentos. Um registro de chamada que outra organização fez não é
encontrado, da mesma forma que cada outra linha nesta API é escopada.

O uso é contado na unidade em que o serviço trabalha — páginas para uma análise,
caracteres para um escaneamento, segundos de áudio para uma transcrição — e não em dinheiro.
Os serviços entregues ou executam nas próprias máquinas do operador, onde não há
preço de fornecedor, ou na própria conta de provedor da organização, que a cobra
diretamente. Um valor que ninguém pode reconciliar contra uma fatura é pior que uma
contagem honesta de unidades. Transcrição também não é contada contra o
[orçamento](governance.md#budgets) de um agente.

### Transcrições { #transcriptions }

Fala para texto é acessada de três formas, e cada uma deixa a mesma linha: a API
(`surface: api`), [ditado](#dictation-in-chat) (`chat`) e as
[mensagens de voz de um bot de canal](channels.md#what-every-channel-shares)
(`channel`). A linha adiciona o `provider` e `model`, o `secret_id` da
chave do cofre com a qual foi enviada — como uma execução registra sua chave, de modo que "qual chave custa mais"
tem uma resposta — o `agent_id` para o qual foi — o agente para o qual se ditou, ou o agente
que o bot serve — o `channel_bot_id`, e `audio_ms`, o comprimento da gravação.

Excluir a chave deixa a linha e esvazia seu `secret_id`. O `requested_by` de uma mensagem de voz é a
pessoa à qual o remetente está vinculado enquanto essa pessoa ainda é um membro da
organização, ou ninguém. Somente uma gravação entregue ao
provedor é registrada; um bot desligado, ou um sem motor para herdar,
não pediu a ninguém.

O comprimento é o primeiro destes que é conhecido:

| Fonte | Quem o dá |
|---|---|
| A própria gravação | Somente ditado: o comprimento lido de seu contêiner, como acima |
| A resposta do provedor | OpenAI `whisper-1` (`usage.seconds`), Groq (`duration`, pedido com `response_format=verbose_json`), Mistral (`usage.prompt_audio_seconds`) |
| Os metadados da plataforma | Uma nota de voz ou arquivo de áudio do Telegram, um clipe do Slack |
| O navegador | Somente ditado: a `duration` que o compositor envia, limitada ao duração máxima de ditado da organização, porque é a palavra do cliente |

`gpt-4o-transcribe` e `gpt-4o-mini-transcribe` da OpenAI relatam tokens, não
segundos, e o Mattermost não declara comprimento, de modo que uma mensagem de voz ali nesses
modelos não tem nenhum. Uma linha bem-sucedida então conta `0` segundos com um `audio_ms` nulo
- duração não medida, não silêncio.

`GET /api/v1/ml/calls` restringe por `agent_id`, `channel_bot_id`, `surface`,
`since` e `until`, bem como `ml_service`, sempre dentro da organização do chamador:
o id de agente de outro tenant não corresponde a nada. O agente, o bot e
a superfície — como filtros e como colunas — precisam de `runs:view`, como o resumo
abaixo. Com somente `ml:invoke`, um filtro neles é recusado com 403, e os
três voltam nulos em cada linha.

`GET /api/v1/ml/calls/summary?days=30` soma as transcrições bem-sucedidas
em uma janela: `seconds` — as próprias `units` de cada linha, a gravação arredondada para cima para o
segundo, somadas, de modo que o resumo concorda com a listagem — e `count`,
`count_unknown_length` para as gravações que os segundos deixam de fora, e o mesmo por agente, por bot de canal e por superfície. Ele
precisa de `runs:view`, como [`GET /spend`](governance.md#what-the-cost-screen-shows) precisa, em vez de
`ml:invoke`: a discriminação referencia agentes e bots que um Membro pode não ver. O
[cartão Voz](console.md#the-voice-card) da organização o mostra em uma linha.

## Limites { #limits }

Uma única chamada aceita até `ML_MAX_UPLOAD_SIZE_MB` megabytes, 100 por padrão,
e somente essa quantidade de bytes é lida do corpo — um envio superdimensionado é
recusado sem ter sido copiado para a memória primeiro. Um escaneamento lê no máximo
200000 caracteres, e um escaneamento que inclui `phone` no máximo 10.000 dígitos: o
correspondedor de telefone custa dezenas de microssegundos por dígito, de modo que um texto mais longo é recusado,
em vez de lido. Um chamador pode fazer `RATE_LIMIT_ML_PER_MINUTE` chamadas por minuto,
30 por padrão, contadas por chamador, em vez de por endereço.

Um limite de taxa conta **inícios** e não pode ver o que ainda está executando, que é a
forma errada para trabalho medido em minutos. Então um worker também analisa no máximo
`ML_MAX_CONCURRENT_PARSES` documentos de uma vez, 4 por padrão, e uma chamada chegando
com cada vaga ocupada é recusada com um `Retry-After`, em vez de enfileirada: um chamador
a quem se pede que volte daqui a pouco consegue voltar; já um que espera atrás de
quatro escaneamentos já desistiu em algum ponto que ninguém aqui consegue ver.

A execução é síncrona: a resposta é o resultado, e não há fila para
consultar. Isso é honesto sobre o que está aqui, em vez de aspiracional — um modo enfileirado
adicionaria seus próprios estados ao registro de chamada, que é a forma em que ele chegaria.

## Implantando-os separadamente { #deploying-them-separately }

Os serviços escalam diferentemente do console. Uma passagem de OCR é segundos
limitados por CPU em uma thread; servir um painel não é nenhum dos dois. Então
`deploy/profiles/ml-services/` executa a imagem da API uma segunda vez como uma réplica
que responde somente estes caminhos, com seus próprios recursos e sua própria escala, e
o ingress na frente roteia `/api/v1/ml/` para ela.

É a mesma imagem e o mesmo banco de dados, que é o que mantém uma
implementação servindo tanto os agentes quanto os chamadores diretos. O que é separado
é o processo, os limites e a reinicialização — que é o que "implantado, atualizado
e escalado independentemente" pede.

Veja `deploy/profiles/ml-services/README.md` para a sobreposição e o que ela espera.

ElevenLabs Scribe também está disponível para transcrição de organização, agente e canal: `scribe_v3` e `scribe_v2`. Ele usa a mesma chave explícita do cofre ElevenLabs que outros recursos de voz, com seus próprios campos de transporte `xi-api-key`, `model_id` e `language_code`. Nenhum perfil de modelo de texto ou chave de ambiente é usado. O timeout padrão, limites de envio, seleção de idioma, verificações de tenant e registro de uso se aplicam. [API ElevenLabs](https://elevenlabs.io/docs/api-reference/speech-to-text/convert).
