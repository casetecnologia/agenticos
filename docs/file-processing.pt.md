---
source_sha: "0433734b0bb3"
---

# Processamento de arquivos { #file-processing }

Este documento cobre como arquivos são tratados em dois contextos: uploads de arquivo no chat,
que pertencem à pessoa que os fez, e ingestão de documentos RAG, que
pertence a uma coleção e é controlada por
[quem pode acessá-la](#who-may-reach-a-collection).

## Uploads de arquivo no chat { #chat-file-uploads }

Quando um usuário faz upload de um arquivo na interface de chat, o seguinte pipeline é executado:

### Fluxo { #flow }

```mermaid
flowchart TD
    U["Upload<br/><code>POST /api/v1/files/upload</code>"] --> V["Validate<br/>MIME against the allowed list, size limit"]
    V --> C["Classify<br/>image · pdf · docx · spreadsheet · document · presentation · email · text"]
    C --> P["Parse<br/>extract text — images skip this"]
    P --> S["Store<br/><code>media/{user_id}/</code>"]
    S --> R["Record<br/>a <code>ChatFile</code> row"]
    R --> L["Link<br/>attached to the message by <code>message_id</code>"]
    L --> D["Display<br/>a card per attachment: name, excerpt, type, size"]
```

A resposta do upload carrega um `preview` — as primeiras três linhas do texto extraído,
limitadas a 240 caracteres — para que o cartão possa mostrar o que está *no* arquivo
em vez de somente como ele se chama. O navegador não pode derivá-lo: um PDF é bytes
até que este serviço o tenha analisado, e o cliente contém um id e um nome de arquivo uma vez
que o upload respondeu. É `null` para uma imagem e para um arquivo que nenhum parser pôde
ler, e um cartão sem trecho mostra sua miniatura ou somente seu nome.

### O trabalho bloqueante executa fora do loop de requisição, em seu próprio pool { #the-blocking-work-runs-off-the-request-loop-on-its-own-pool }

Analisar um upload — PyMuPDF em cada página, openpyxl em cada célula, uma decodificação de
todo o arquivo — e ler ou escrever seus bytes são bloqueantes sem ponto de suspensão.
Então eles executam numa thread em vez do loop de requisição; um upload grande, caso contrário,
congelaria cada outra requisição e fluxo de agente no worker.

Eles executam num pool **dedicado, limitado** (`app/core/blocking.py`, dimensionado por
`FILE_IO_MAX_WORKERS`), não no executor padrão compartilhado do `asyncio`. Aquele executor também
carrega hashing de senha `bcrypt` e DNS de host fixado, e uma rajada de uploads não deve
ocupar cada worker ali e deixar entrada e requisições de saída enfileiradas atrás de
um acúmulo ilimitado de buffers de upload
([#1108](https://github.com/vstorm-co/agenticos/issues/1108)).

A escrita também é **segura para cancelamento**. Um executor não pode interromper um
`write_bytes` em execução, então um upload cancelado espera a escrita terminar e exclui o arquivo que ele
criou — o chamador nunca recebe um caminho de armazenamento, então, caso contrário, ele não poderia
registrar nem limpar o órfão.

### Toda a página é o alvo de soltura { #the-whole-page-is-the-drop-target }

Um arquivo arrastado sobre o chat é aceito **em qualquer lugar dele**, não no
compositor. O compositor era o único alvo, o que tornava anexar algo um jogo
de acertar uma faixa de alguns centímetros de altura — e errá-la não era um não-fazer-nada: o
padrão do navegador para um arquivo solto é *abri-lo*, então a aba navegava para longe
da conversa e do que quer que estivesse meio digitado nela. O mesmo
`preventDefault` que permite à página aceitar o arquivo é o que impede o navegador de aceitá-lo,
então escutar na janela corrige ambas as metades de uma vez.

Enquanto um arquivo está sobre a página, uma sobreposição a cobre: o fundo desfocado, um cartão tracejado
no meio, e o limite de tamanho por arquivo escrito nele — um vídeo de 60MB
recusado *depois* do arrasto é uma ida e volta que ninguém precisava fazer. Ela é portalizada para
o corpo em vez de posicionada a partir do compositor, porque `fixed` é medido
contra o ancestral transformado mais próximo e um `backdrop-blur` num wrapper
acima encolheria silenciosamente a sobreposição para um canto.

Duas coisas que ela deliberadamente não faz. Um arrasto carregando qualquer coisa **além** de
arquivos — texto selecionado, um link, uma das próprias linhas arrastáveis do app — é mantido
inteiramente intacto, nem mesmo impedido. E nada é aceito enquanto o compositor está
desativado: uma conversa arquivada, uma execução esperando uma aprovação. A sobreposição não
aparecer é o que diz isso.

### Uma colagem longa é um arquivo { #a-long-paste-is-a-file }

Colar mais de **2000 caracteres** no compositor faz upload do texto como
`pasted-<date>.txt` em vez de inseri-lo. A área de texto é deixada intocada, então
a pergunta é digitada ao lado da coisa sobre a qual ela é, e a transcrição contém um
anexo em vez de uma bolha enorme. Enviado sem nada digitado ao lado dele,
a colagem é a solicitação: ao agente é dito para fazer o que o texto colado pede,
em vez de analisar um arquivo anexado.

O limiar é todo o design. Alguém que cola um parágrafo e
pressiona enter pretendia que aquilo *fosse* a mensagem, então ele fica acima de qualquer coisa que uma pessoa
colaria como uma pergunta — aproximadamente 350 palavras — e abaixo de qualquer documento. Abaixo dele,
nada mudou: o texto cai na área de texto como sempre caiu.

Depois disso, é um anexo `text/plain` comum e tudo abaixo se aplica
a ele inalterado, que é o ponto: um agente com um workspace (espaço de trabalho) obtém a colagem como
um arquivo que ele pode abrir, e um sem obtém o texto em seu prompt.

### Tipos de arquivo suportados { #supported-file-types }

| Categoria | Tipos MIME | Extensões | Processamento |
|----------|-----------|------------|------------|
| **Imagens** | image/jpeg, image/png, image/webp, image/gif | .jpg, .png, .webp, .gif | Armazenado como está. Enviado ao LLM como `BinaryContent` para análise de visão. |
| **TIFF** | image/tiff | .tiff, .tif | Armazenado como está; convertido para página(s) PNG no ponto em que é mostrado ao modelo, limitado a `CHAT_TIFF_MAX_INLINE_PAGES`. Não mostrado inline no navegador — servido como um download. |
| **PDF** | application/pdf | .pdf | Texto extraído por meio do parser PDF configurado. Anexado ao prompt como contexto. |
| **DOCX** | …wordprocessingml.document | .docx | Parágrafos extraídos por meio de `python-docx`. Anexado ao prompt como contexto. |
| **DOC** | application/msword | .doc | Convertido para texto por meio de um subprocesso LibreOffice (`soffice`) gerenciado. Precisa de LibreOffice na imagem; ausente, o texto é relatado como indisponível. |
| **Planilha** | …spreadsheetml.sheet, …ms-excel.sheet.macroEnabled.12, application/vnd.ms-excel, …opendocument.spreadsheet | .xlsx, .xlsm, .xls, .ods | Cada folha lida, nomeada, linhas separadas por tabulação — `openpyxl` para OOXML, `xlrd` para `.xls` legado, `odfpy` para `.ods`. Anexado ao prompt como contexto. |
| **Apresentação** | …presentationml.presentation, …opendocument.presentation | .pptx, .odp | Texto de forma, células de tabela e notas de slide por meio de `python-pptx` (`.pptx`) ou `odfpy` (`.odp`). Anexado ao prompt como contexto. |
| **Documento (OpenDocument)** | …opendocument.text | .odt | Parágrafos por meio de `odfpy`. Anexado ao prompt como contexto. |
| **E-mail** | application/vnd.ms-outlook | .msg | Cabeçalhos e corpo lidos dos fluxos OLE/MAPI por meio de `olefile` (BSD); anexos incorporados listados por nome, não recursados. Anexado ao prompt como contexto. |
| **Texto** | text/plain, text/markdown, text/csv, text/html, text/xml, application/xml, application/json | .txt, .md, .csv, .html, .xml, .json | UTF-8 decodificado diretamente (XML por seu BOM/codificação declarado). Anexado ao prompt como contexto. |
| **Arquivo compactado** | application/zip, application/x-zip-compressed, application/gzip, application/x-gzip | .zip, .tar.gz, .tgz | Lido inteiro no upload e recusado se inseguro (veja [Arquivos compactados](#archives)). Seu texto é a lista do que ele contém. Descompactado para o workspace; recusado por um agente sem um. |
| **Código e logs** | qualquer tipo declarado; classificado por extensão | .log, .jsonl, .ndjson, .tsv, .ini, .cfg, .conf, .properties, .c, .h, .cpp, .hpp, .cs, .go, .rs, .java, .kt, .swift, .rb, .php, .lua, .r, .scala, .dart, .sql, .sh, .bash, .zsh, .ps1, .bat, .tf, .hcl, .proto, .graphql, .vue, .svelte, .tex, .bib, .rst, .adoc, .srt, .vtt, .diff, .patch, .lock e outros | UTF-8 decodificado como texto, como a linha acima. |
| **Listado pelo operador** | armazenado como `application/octet-stream` | o que quer que `CHAT_EXTRA_UPLOAD_EXTENSIONS` nomeie | Armazenado sem texto (tipo de arquivo `binary`). Escrito para o workspace; a um agente sem um é dito que ele não pode abri-lo. |

### Para onde um anexo vai depende do agente { #where-an-attachment-goes-depends-on-the-agent }

A coluna "anexado ao prompt" acima é o que acontece a um agente sem
workspace, e é todo o arquivo, em cada turno. Um relatório de duzentas páginas
custa todo o seu peso em tokens quando o usuário faz a primeira pergunta e de novo quando
ele pergunta "e quanto a março"; um CSV de cinquenta megabytes não pode ser anexado de forma alguma.

Um agente com a [capacidade (capability) `sandbox`](reference/capabilities.md#files-shell)
obtém o arquivo em vez do texto:

| Anexo | Sem workspace | Com um workspace |
|---|---|---|
| texto, csv, md, json, xml | texto analisado colado inline | escrito para `uploads/`, mensagem carrega uma referência e um cabeçalho de 20 linhas |
| pdf, docx, planilha, documento, apresentação, e-mail | texto analisado colado inline | escrito para `uploads/`, com o texto extraído ao lado dele, a menos que o runtime possa lê-lo (`email` sempre o obtém — `lit` não pode ler `.msg`); referência e um cabeçalho de 20 linhas |
| imagem | `BinaryContent` | `BinaryContent` **e** escrito; referência cita o caminho |
| tiff | Página(s) PNG como `BinaryContent`, limite de página anotado | `.tiff` original escrito; página(s) PNG mostradas, limite de página anotado |
| arquivo compactado (`.zip`, `.tar.gz`) | recusado: ao modelo é dito que o agente não tem workspace para descompactá-lo, e nada dele é colado | descompactado para `uploads/<id>-<name>/`; referência cita a pasta e lista o topo da árvore |

Se o workspace estiver indisponível quando uma imagem for anexada, o modelo ainda recebe a imagem diretamente dentro dos limites de bytes por imagem e por turno. O prompt explica que o workspace está indisponível.

### Arquivos compactados { #archives }

Um `.zip` ou `.tar.gz` é como um repositório, ou qualquer pasta de arquivos, é dado a um
agente. A plataforma o descompacta no servidor, antes que o agente execute, em vez de
dar o arquivo compactado ao agente para descompactar. Um workspace armazenado não tem shell para executar
`unzip`, uma imagem sandbox não tem certeza de ter um, e um arquivo compactado é um conhecido
forma de escrever fora de uma pasta. Uma verificação no servidor pode ser testada; um agente
executando `tar -xf` no que lhe foi dado não pode.

O arquivo compactado é lido inteiro quando é enviado. O upload é recusado com um 400,
e nada é armazenado, quando:

- o caminho de um membro leva para fora do arquivo compactado (`../`), começa na raiz (`/etc/x`)
  ou numa unidade (`C:/`), contém uma barra invertida ou um caractere de controle;
- um membro é um symlink, um link físico, um arquivo de dispositivo ou um FIFO;
- o mesmo caminho está nele duas vezes, ou como um arquivo e uma pasta;
- um membro é criptografado, ou o arquivo não é o arquivo compactado que seu nome diz;
- ele contém mais de `WORKSPACE_ARCHIVE_MAX_ENTRIES` arquivos e pastas (5000),
  descompacta para mais de `WORKSPACE_ARCHIVE_MAX_BYTES` (200 MiB), ou descompacta para mais
  de `WORKSPACE_ARCHIVE_MAX_RATIO` vezes seu próprio tamanho (100) — uma bomba de descompressão.
  Tamanhos são medidos enquanto os membros são lidos, não tirados dos
  cabeçalhos do arquivo compactado, que podem ser falsos;
- um arquivo nele descompacta para mais de `WORKSPACE_ARCHIVE_MAX_MEMBER_BYTES`
  (100 MiB), já que uma descompactação mantém um arquivo na memória por vez.

O limite de upload, `CHAT_MAX_UPLOAD_SIZE_MB`, se aplica ao próprio arquivo compactado.

Para um agente com um workspace, os membros são escritos sob
`uploads/<first 8 hex of the file id>-<archive name without .zip>/`, com suas
pastas mantidas — `repo.zip` contendo `repo/src/app.py` se torna
`uploads/3f2a1b9c-repo/repo/src/app.py`. A referência cita aquela pasta e
começa com as primeiras linhas da lista de membros. Os membros são escritos um
por vez, então somente um membro está na memória de uma vez. Se o workspace recusar uma
escrita no meio do caminho, ou o turno for parado durante a descompactação, a
pasta é removida: ao modelo é dito que o arquivo compactado não pôde ser escrito, e uma
árvore meio descompactada nunca é tomada por uma inteira.

Um agente sem um workspace não tem onde descompactá-lo. Ao modelo é dito que ele
não pode abrir o arquivo compactado e não lhe é dada a lista de membros, porque uma lista de
caminhos permitiria a ele responder perguntas sobre código que ele não pode ler.

Para tirar arquivos de novo, o painel **Arquivos** do chat oferece cada pasta, e todo
o workspace, como um `.zip` — veja
[Sandbox: baixar uma pasta](sandbox.md#downloading-a-folder-as-a-zip).

**Um turno posterior ainda tem o arquivo.** O que o anexo adicionou ao prompt -
a colagem, ou a referência e seu cabeçalho — é mantido ao lado da mensagem e
reproduzido com o histórico, então "e quanto a março" chega a um modelo que ainda
sabe que o arquivo está ali. Uma imagem é nomeada naquele histórico em vez de enviada
de novo; um agente que precisa olhar para ela mais uma vez a pede, ou a abre a partir de
`uploads/` quando ele tem um workspace.

**Um arquivo cujo turno parou é recolocado pelo próximo.** Um arquivo é vinculado à
mensagem com a qual ele veio antes que a execução comece, então ele não pode ser anexado de novo. Se a
execução que responde àquela mensagem terminou sem completar — falhou, foi cancelada, ou foi parada
por um orçamento ou pela proteção de loop — o próximo turno do mesmo agente para aquela pessoa naquela
conversa escreve o arquivo de volta para `uploads/` (com seu texto extraído, onde o
workspace não pode ler o original, e somente aquele texto se somente ele estiver ausente)
antes que ele primeiro use o workspace: de imediato para um workspace armazenado, no primeiro uso para
uma sandbox. À execução é dito para listar `uploads/` antes de dizer que um arquivo está ausente, e
para dizer que um arquivo não pôde ser recolocado se ele ainda não estiver ali.

Somente os próprios arquivos da pessoa são recolocados, somente a partir dos turnos interrompidos daquele agente,
os 50 mais recentes no máximo, e somente até que aquele agente complete um turno para a mesma
pessoa que começou depois que o interrompido terminou e realmente acessou a configuração de anexo em seu workspace.
Um turno completado sem um workspace, ou sem usar sua sandbox, deixa esta janela aberta. Um turno executado com uma chave de API, para
um visitante de widget ou liberado de uma aprovação por outra pessoa não termina aquele
período. Um arquivo removido depois disso permanece removido.

Alguns arquivos não são recolocados: aqueles de um turno que uma barreira de proteção (guardrail) bloqueou, já que a
barreira de proteção de entrada recusou o que aquele turno carregava; aqueles de um prompt cuja execução nunca foi
aberta, que não pertence a nenhum agente; arquivos num turno executado com uma chave de API ou para um
visitante de widget.

Quando o agente tem uma barreira de proteção de entrada, cada arquivo também é triado antes de ser recolocado,
sobre o que a barreira de proteção leria dele: seu nome, seu caminho e suas primeiras
linhas. Um turno pode parar antes que a barreira de proteção leia sua entrada, por exemplo num
orçamento, então um arquivo que a barreira de proteção recusa não é escrito, e o registro informa somente seu id.
Quando cada arquivo é recusado, à execução não é dito que algum pode estar de volta.
Sem uma barreira de proteção de entrada, nada muda.

**O texto extraído vem com ele somente onde nada pode ler o original.** Um
`.txt` da análise costumava ser escrito ao lado de cada PDF, `.docx` e planilha,
com o raciocínio de que um shell não tem biblioteca para nenhum deles — `read_file` num
`.xlsx` retorna mojibake, e `run_python` não tem sistema de arquivos de forma alguma. Num runtime
carregando `lit`, esse raciocínio está obsoleto: `lit parse q3.xlsx -o q3.md` é um
comando, com OCR para uma digitalização e LibreOffice para os formatos legados
(`sandbox.md`), então o irmão é uma segunda cópia do conteúdo do arquivo em disco para
economizar uma chamada de ferramenta.

Por padrão, ele é escrito em todo outro lugar. A supressão automática depende do runtime: um
workspace `state` é arquivos sem shell algum, uma sandbox Daytona e o
próprio runtime de uma implantação carregam o que quer que sua imagem carregue, e nenhum deles tem
`lit`. A condição é se esta implantação *descreveu* o runtime ao
modelo — o mesmo briefing que a execução anexa às suas instruções. Dito que ele tem `lit`,
nenhum irmão; qualquer outra coisa, o texto vai ao lado do arquivo.

No construtor de agente, abra **Caixa de ferramentas → Sandbox → Configurações**. Com **Contêiner** ou
**Computer** selecionado, ative **Skip extracted text files for documents** abaixo de
**Shell commands** se o agente pode ler originais com suas próprias ferramentas. Em YAML,
defina `skip_document_text_companions: true`. Então publique o agente.

Isso pula novos acompanhantes de texto ao preparar ou restaurar anexos PDF, Word, planilha e
apresentação, incluindo chats de Projeto que processam originais sob
`PROJECT_DIR`. Arquivos existentes são deixados no lugar. E-mail mantém seu texto extraído.

A análise ainda acontece no lado do servidor de qualquer forma, porque o *texto* é o que um agente
sem workspace obtém e de onde o cabeçalho de 20 linhas na mensagem vem.
Aceitar o upload sem analisar chegaria a um agente com um workspace como
bytes ilegíveis e um agente sem um como nada de forma alguma.

**Limitações.** Um PDF ou TIFF digitalizado produz uma imagem, não texto OCR — o caminho do chat
não tem OCR (a base de conhecimento tem, por meio do LiteParse). Tabelas Office e DOCX
são achatadas para texto separado por tabulação ou nova linha. DOC precisa de LibreOffice na imagem;
sem ele, o texto é relatado como indisponível. Os anexos incorporados de um `.msg` são
listados por nome, não extraídos. Um TIFF de várias páginas mostra até
`CHAT_TIFF_MAX_INLINE_PAGES` páginas ao modelo; um agente com um workspace abre o
resto a partir do original em disco. O texto extraído é limitado a
`CHAT_PARSED_TEXT_MAX_CHARS`, e orçamentos de prompt por arquivo e por turno limitam o que um
agente sem workspace recebe colado.

**O limite é um orçamento que os leitores gastam, não um corte depois da análise.** Um PDF é
carregado uma página por vez e para na página que cruza o limite, ou depois de 2.000
páginas. Um `.xlsx` transmite suas linhas, para na linha e lê no máximo um milhão de
células, então uma folha que declara um intervalo vazio enorme não custa nada extra, e uma
parada por aquela contagem termina com uma nota dizendo isso. DOCX, PPTX,
ODT e ODP param de extrair texto no parágrafo ou slide, mas suas bibliotecas
descomprimem e analisam todo o arquivo primeiro, dentro dos limites de tamanho de arquivo compactado. Texto simples,
`.msg` e `.doc` são lidos inteiros. Texto que vai além do limite termina com um marcador
dizendo que o resto do documento é deixado de fora.

**Uma escrita recusada é dita uma vez, sobre o workspace.** Uma execução cujo workspace não
aceitará um arquivo é uma execução cujas ferramentas de shell e arquivo também falharão, e uma linha por arquivo
não pode dizer isso: um turno leu cada falha como um problema com o comando que ele
tinha acabado de escrever e continuou tentando — `ls`, então um `curl` de um URI `data:`, então
três soluções alternativas oferecidas à pessoa, em dois turnos. Uma frase agora diz que
o workspace está indisponível e que outra tentativa falhará da mesma forma.

**Um turno que a barreira de proteção de entrada bloqueia não escreve nada.** A referência e seu cabeçalho
são triados pela borda de entrada do agente antes que o arquivo seja escrito, então um arquivo num
turno bloqueado nunca tem acesso a `uploads/` e um turno posterior não pode abri-lo. Veja
[Barreiras de proteção](reference/capabilities.md#guardrails).

A referência é o que o modelo realmente lê:

```
Attached file: raport.csv (/uploads/3f2a1b9c-raport.csv, 2.4 MB, text)
First 20 lines:
month,total
jan,10
...
```

O suficiente para distinguir uma exportação de vendas de um log e para ver os nomes das colunas — que é
o que o modelo precisa para decidir se ler o resto vale uma chamada de ferramenta.
O arquivo parou de ser contexto e se tornou dados.

Quatro coisas sobre isso são deliberadas:

- **Imagens vão nos dois sentidos.** O modelo ainda deve *ver* a imagem — é para isso que
  um modelo multimodal serve, e uma string de caminho não é um substituto — e ele também deve
  ser capaz de redimensioná-la ou cortá-la, o que precisa de bytes num sistema de arquivos. Acima de
  `SANDBOX_INLINE_IMAGE_MAX_BYTES`, somente o arquivo é mantido, porque além daquele ponto
  pagar pelos bytes duas vezes para de valer a pena.
- **Um PDF obtém ambas as metades.** Os bytes são o que uma pessoa pediu para receber; o
  texto que esta plataforma já extraiu é a metade que um shell pode realmente ler.
- **O mesmo arquivo é escrito uma vez.** O caminho é derivado do id `ChatFile`,
  então reanexá-lo no turno cinco resolve para o caminho que ele já tem — um upload
  custa uma escrita, não uma por turno pelo resto da conversa.
- **O nome do arquivo não é confiável.** `../../etc/passwd` se torna `etc_passwd`; dois
  arquivos chamados `report.csv` não podem sobrescrever um ao outro.

Um arquivo que não pode ser armazenado — um workspace cheio — recorre ao caminho inline
em vez de desaparecer, e um que o armazenamento de arquivos não pode carregar é pulado em vez de
falhar o turno: a pessoa fez uma pergunta, e responder sem o
anexo é melhor que não responder.

O roteamento acontece em `app/services/attachments.py`, chamado a partir do executor de chat
em vez de cada superfície. Ele tem de estar ali: para onde um arquivo vai depende de
se o agente tem um workspace, e isso é decidido por `prepare`, que ainda
não executou quando uma superfície está montando seu prompt.

### Quem lê um anexo { #who-reads-an-attachment }

Um PDF, arquivo Word, planilha, apresentação, arquivo OpenDocument ou e-mail anexado
num chat é transformado em texto por um **leitor**. A organização o escolhe sob
suas configurações (*Reading chat attachments*, `attachment_reader` em
`PATCH /orgs/{id}`, que precisa de `org:settings` e é auditado como
`organization.attachment_reader_changed`):

| Leitor | O que acontece no upload |
|---|---|
| Integrado (`builtin`, o padrão) | Os leitores na tabela acima, durante o upload: PyMuPDF para um PDF, `python-docx` para Word, e assim por diante. |
| Uma conexão de parser (`connection`) | Uma conexão de serviço *Document parser* o lê num trabalho em segundo plano: Docling Serve, um [modelo de visão](#vision-model-options) ou um [servidor Markdown](#markdown-http). O upload responde de imediato com `read_status: pending`. |
| Nenhum (`none`) | Nada o lê. O arquivo é armazenado e vai para um agente como um arquivo. |

Um agente pode escolher de outra forma em sua especificação (spec) (`attachment_reader`, sob **Construir**
→ *Reading chat attachments*): um agente com muitas digitalizações num modelo de visão, um agente de codificação
em nenhum. Omitido, o agente segue a organização. Uma conexão nomeada
ali é verificada quando o agente é publicado, e recusada ali quando a
organização não pode usá-la, em vez de no primeiro upload. O console faz upload
para o agente ao qual ele se dirige (`POST /files/upload?agent_id=`), então o arquivo é lido
da forma que aquele agente lê; um upload sem agente usa o leitor da organização.

Nomear novamente uma conexão que carrega uma chave precisa de `connections:view`, na publicação
e quando o rascunho é testado, como acontece para uma coleção; a conexão com a qual a
versão publicada já lê permanece utilizável por qualquer pessoa que edita o agente.
O próprio leitor da organização segue a mesma regra: uma conexão com chave escolhida
ali também precisa de `connections:view`, a menos que ela já seja o leitor da organização.

Um canal armazena os arquivos de uma mensagem antes de saber qual agente responde, então com uma
conexão como o leitor da organização, um arquivo de canal é armazenado não lido e lido
para o turno da forma que o agente daquele turno lê.

Uma conexão somente recebe o que ela lê. Uma planilha não tem páginas para um
modelo de visão desenhar, então ela é lida pelo leitor integrado; um formato que um Docling
Serve não aceita, igualmente. Uma conexão que desde então foi excluída, pausada ou
alterada para outro tipo não é substituída silenciosamente: a leitura falha e a informa.

**Esperar pela leitura.** A resposta do upload e `GET /files/{id}/info` carregam
`read_status`: `ready`, `pending` enquanto o trabalho executa, `failed` com um motivo em
`read_error`, ou `unread` para o leitor *none*. Uma chave de API o sonda com `agents:run`, o
escopo que o upload aceita, e vê somente seus próprios uploads. O compositor mostra *Reading…* no
chip do arquivo e segura Send até que cada arquivo tenha sido lido. Um turno que
chega enquanto um arquivo ainda está `pending` (a partir da API, um canal ou um widget)
espera por ele até `CHAT_ATTACHMENT_READ_WAIT_SECONDS`, então continua: ao modelo é
dito que o texto ainda está sendo lido. Quando a leitura termina depois, o histórico dos
turnos que seguem carrega seu texto com aquela mensagem, ou por que ele não pôde ser
lido, então o arquivo não precisa ser enviado de novo. Uma leitura que falhou é dita da mesma forma, com o
motivo, e um arquivo que nada leu é nomeado como não lido. Uma conexão lê no máximo
`CHAT_ATTACHMENT_READ_MAX_PAGES` páginas dentro de
`CHAT_ATTACHMENT_READ_TIMEOUT_SECONDS`; uma indisponibilidade é tentada de novo uma vez, uma recusa do
documento é final.

**Agentes que abrem originais.** Um agente com um workspace cujo runtime lê um
documento por si mesmo obtém o arquivo e nunca é feito esperar pelo leitor integrado.
Sua prévia é a curta integrada. O texto de uma conexão de parser, quando há
um, é escrito ao lado do arquivo como seu acompanhante de texto (a mesma regra que
[`skip_document_text_companions`](reference/spec.md)), porque a
leitura de uma digitalização por um modelo de visão é melhor que o que o runtime obteria da camada de texto.

Se o agente de um turno posterior lê de forma diferente daquele para o qual o arquivo foi enviado,
o arquivo é lido de novo para aquele turno com o novo leitor.

Caracteres NUL são removidos do texto extraído antes que ele seja armazenado para que o
PostgreSQL possa aceitar o upload. Os bytes originais são mantidos. O leitor integrado lê ligaduras tipográficas como suas letras (`ﬂoor` como `floor`),
como uma base de conhecimento, um arquivo lido de uma conta conectada e a etapa de documento de um fluxo de trabalho
fazem.

A variável `CHAT_PDF_PARSER` que costumava selecionar entre três parsers se
foi. Ambas as alternativas eram envolvidas em `except Exception: return
self._parse_pdf_pymupdf(data)`, então uma implantação que a definia para `llamaparse` ou
`liteparse` tinha estado silenciosamente usando PyMuPDF de qualquer forma — e o ramo LiteParse
não poderia ter funcionado de forma alguma, chamando um método `parse_async` que o vínculo não
define.

### Limites de tamanho { #size-limits }

Um contêiner sandboxd anexado aceita arquivos acima de 100 MiB em partes de 8 MiB. Mantenha a aba aberta. O navegador relata o progresso e o contêiner publica o arquivo somente depois da parte final. Um arquivo deve se encaixar dentro da cota restante de projeto ou chat. Escolha um novo nome se o destino existir.

Se o token de acesso expirar durante um upload, o console atualiza a sessão e reenvia somente a parte recusada uma vez. Fechar a aba ou sair interrompe a transferência.

Num chat de projeto, confirme o compartilhamento antes de fazer upload para o projeto. Num chat independente, inicie uma conversa com seu próprio workspace sandboxd primeiro. O compositor inclui o caminho no rascunho. Remover o caminho ou excluir o arquivo a partir do shell não reembolsa a cota do chat. Para processar um arquivo grande, leia-o no contêiner. Anexos comuns, ingestão de base de conhecimento, prévias e downloads têm limites separados.

!!! warning "Dois tetos, e o navegador tem sua própria cópia de um"

    Um anexo de chat é recusado por `CHAT_MAX_UPLOAD_SIZE_MB` (100 MiB); um
    documento de base de conhecimento por `MAX_UPLOAD_SIZE_MB` (100 MiB). O contêiner frontend
    lê o mesmo `CHAT_MAX_UPLOAD_SIZE_MB` em tempo de execução, então dê a ambos os
    contêineres um valor: alto demais no lado do navegador e o compositor aceita
    um arquivo que a API recusa, baixo demais e ele recusa um que a API aceitaria.

- Tamanho máximo de anexo: `CHAT_MAX_UPLOAD_SIZE_MB` (padrão: **100 MiB**). Este é
  o próprio limite da seção — um anexo de chat é recusado por este número, não pelo
  `MAX_UPLOAD_SIZE_MB` da base de conhecimento, e os dois são configurações separadas
  porque um anexo a um agente sem workspace é colado inteiro no prompt
  enquanto um documento de base de conhecimento é dividido em trechos e incorporado.
- Um documento de base de conhecimento é limitado por `MAX_UPLOAD_SIZE_MB` (padrão: **100 MiB**)
  em vez disso.
- Todo o corpo da requisição é limitado acima de ambos, no maior deles mais uma margem multipart,
  então elevar qualquer teto eleva isso junto.
- O limite é aplicado no lado do servidor depois de ler o conteúdo do arquivo. A própria verificação do navegador
  lê o mesmo `CHAT_MAX_UPLOAD_SIZE_MB` do ambiente do contêiner frontend,
  então aos dois contêineres deve ser dado um valor: alto demais e o
  compositor aceita um arquivo que a API recusa, baixo demais e ele recusa um que a API
  aceitaria.

### Armazenamento { #storage }

Cada arquivo enviado — um anexo de chat, um avatar, a marca da implantação, o
original de um documento de base de conhecimento — passa por um backend de armazenamento, escolhido
por `FILE_STORAGE_BACKEND` no momento da implantação e nunca por organização. Qualquer que seja
o backend, uma linha registra o mesmo **caminho de armazenamento**: `{owner}/{uuid}_{filename}`.

`local`, o padrão, os escreve sob `MEDIA_DIR`:
```
media/
  {user_id}/
    a1b2c3d4e5f6_document.pdf
    f6e5d4c3b2a1_screenshot.png
    ...
```

`s3` escreve os mesmos caminhos como chaves de objeto num bucket compatível com S3, sob
`FILE_STORAGE_S3_PREFIX`, e pede ao armazenamento para criptografar cada um deles —
SSE-S3 por padrão, SSE-KMS com uma chave que a implantação referencia. Veja
[configuração](configuration.md#uploaded-files-at-rest) para as configurações.

A ingestão de base de conhecimento com armazenamento local ainda precisa que a API e o worker
compartilhem `MEDIA_DIR/_rag_tmp`. Com S3, cada execução de worker baixa seu próprio
objeto armazenado e remove a cópia temporária na conclusão, falha de parser ou
cancelamento. Nenhum volume de rascunho de API é compartilhado entre pods; veja
[Implantação Kubernetes](kubernetes.md). Um filho morto pode deixar uma cópia temporária
até que o pod seja substituído.

!!! info "Qual backend executar, e o que cada um pede de você"

    Local é a resposta honesta para um único host: criptografe o volume, e os
    arquivos estão tão protegidos quanto o disco. Ele para de ser uma na segunda réplica de API
    — dois contêineres, dois discos, e um arquivo enviado para um é um 404 no
    outro — e quando um cliente quer seus arquivos sob uma chave que ele controla.

    Trocar de backend não move o que o outro já contém, e
    nada aqui o migra. É uma decisão tomada quando a implantação é configurada;
    uma troca posterior precisa que os arquivos sejam copiados manualmente, e os caminhos são
    os mesmos em ambos os lados, então uma cópia é suficiente.

    Workspaces de agente não estão em nenhum dos backends. Um workspace `state` vive neste
    banco de dados e um `docker` no próprio armazenamento do host sandbox, então um armazenamento de objetos
    não altera onde eles estão — veja [a sandbox](sandbox.md).

`agenticos cmd doctor` imprime qual backend uma implantação em execução usa e se a
criptografia está ligada.

### Anexos de e-mail num fluxo de trabalho { #mail-attachments-in-a-workflow }

Um [fluxo de trabalho](workflows.md#from-an-email) iniciado por uma mensagem Gmail ou Outlook
armazena os anexos da mensagem como arquivos daquela execução, dentro da execução e nunca na
sondagem que leu a caixa de correio. Eles seguem a lista de permissão de tipos de arquivo de upload de chat e o
limite de tamanho: dos anexos que uma caixa de correio lista, somente os primeiros 10 por mensagem são
considerados, e 25 MiB por mensagem. Um deixado de fora é listado com o motivo, e uma
execução de teste não busca nada.

Um `.zip` ou `.tar.gz` é deixado de fora como `type_not_allowed`:
um chat verifica um arquivo compactado membro por membro antes de descompactá-lo (veja
[Arquivos compactados](#archives)), e nada verifica um que um fluxo de trabalho recebe.

Um arquivo HTML num fluxo de trabalho, como uma página armazenada ou um anexo, é lido por
[`html.parse`](reference/workflow-nodes.md#html-parse), não por `text.extract`, que
lê documentos e retornaria a marcação como texto.

### Modelo ChatFile { #chatfile-model }

O modelo de banco de dados `ChatFile` rastreia arquivos enviados:

| Campo | Tipo | Descrição |
|-------|------|-------------|
| `id` | UUID | Chave primária |
| `user_id` | UUID/FK | Proprietário (usado para controle de acesso) |
| `filename` | String | Nome de arquivo original |
| `mime_type` | String | Tipo MIME resolvido (canônico) — um `.tiff` `application/octet-stream` é armazenado como `image/tiff`, então os caminhos de download e conversão inline leem um campo confiável. Linhas enviadas antes de FA-013 mantêm seu tipo declarado; leitores toleram ambos. |
| `size` | Integer | Tamanho do arquivo em bytes |
| `storage_path` | String | Caminho relativo no armazenamento |
| `file_type` | String | Tipo classificado: `image`, `pdf`, `docx`, `spreadsheet`, `document`, `presentation`, `email`, `text` |
| `parsed_content` | Text | Conteúdo de texto extraído (NULL para imagens) |
| `message_id` | UUID/FK | Mensagem vinculada (definida quando a mensagem é enviada) |
| `created_at` | DateTime | Timestamp de upload |

### Propriedade e acesso { #ownership-access }

- Somente o proprietário do arquivo pode baixar seus arquivos (`GET /files/{id}`).
- O método `FileUploadService.get_user_file()` compara `chat_file.user_id`
  contra o ID do usuário solicitante. Retorna `NotFoundError` em caso de incompatibilidade.
- **A propriedade é toda a regra, e nada a amplia.** Nenhuma permissão, nenhum
  papel de organização e nenhuma concessão tem acesso ao arquivo de chat de outra pessoa por meio desta
  API — diferente de uma coleção, que uma concessão pode abrir. A comparação é contra
  `user_id` e não há segundo ramo para conter um caso mais amplo.
- **A etapa de vínculo aceita a mesma regra.** Uma mensagem anexa somente os próprios arquivos *não vinculados* do remetente:
  um id que referencia o arquivo de outro usuário, ou um já numa
  mensagem, é recusado em vez de aplicado silenciosamente — então um turno não pode nem
  renderizar o nome de arquivo de um estranho nem tirar um anexo da mensagem na qual ele
  já está pendurado.

## Ingestão de documentos RAG { #rag-document-ingestion }

Em **Documentos**, abra **Nome**, **Analisado com** ou **Status** para filtrar ou ordenar toda a base de conhecimento. Combine parte de um nome com um parser e um status. **Descrições de imagens ausentes** encontra arquivos concluídos com imagens para tentar de novo. Selecione a mesma direção de ordenação novamente para restaurar primeiro os arquivos mais recentes.

Em [Atividade → Execuções → RAG e resumos](console.md#activity), um lote de trechos enviado ao modelo de embedding aparece como uma solicitação. Uma descrição de imagem ou uma página enviada a um parser de visão tem sua própria linha. Uma descrição em cache não faz nova chamada ao modelo. A Atividade mostra o uso quando o provedor o informa. Os totais de cobrança ainda vêm dos registros de execução e de ingestão.

Quando documentos são ingeridos na base de conhecimento RAG (via CLI ou API), um
pipeline diferente trata da análise, da divisão em trechos e do embedding.

### Fluxo de ingestão { #ingestion-flow }

```mermaid
flowchart TD
    I["Input<br/>a path (CLI) or an upload (API)"] --> P["Parse<br/><code>DocumentProcessor</code> picks a parser by type"]
    P --> C["Chunk<br/>size, overlap and strategy are configurable"]
    C --> E["Embed<br/>through the collection's provider"]
    E --> S["Store<br/>vectors in <code>rag_&lt;collection&gt;</code>"]
    S --> T["Track<br/>a <code>RAGDocument</code> row carries the status"]
```

!!! note "Pela API a ordem é o contrário"

    A linha `RAGDocument` é escrita **primeiro** e as quatro etapas do meio rodam em uma
    tarefa em segundo plano com uma sessão própria — é por isso que um upload responde
    `202 {"status": "processing"}` em vez de esperar.

Escritas concorrentes iniciais na mesma coleção aguardam sua tabela e seus índices
serem criados em uma transação. Se a criação falhar, essa transação sofre rollback
e uma escrita em espera pode criar a tabela.

Há dois endereços onde um upload pode chegar —
`POST /rag/collections/{name}/ingest` e `POST /kb/{kb_id}/documents` — e ambos
respondem **202** com o mesmo `RAGIngestResponse`, todos os seus campos,
`"document_id": null` incluído. O id do documento no armazenamento vetorial não
existe até o worker indexá-lo.

Um dos dois costumava omitir a chave em vez de enviá-la nula, de modo que um cliente
que normalizava a resposta recebia um formato diferente de cada um
([#560](https://github.com/vstorm-co/agenticos/issues/560)).

**Aguarde `complete`, não os vetores.** `GET /rag/collections/{name}/info`
informa `indexing_status` a partir dos documentos rastreados da coleção: `indexing`
enquanto qualquer um deles ainda estiver `processing` — na fila ou sendo ingerido — e
`complete` quando nenhum estiver. `processing_count`, `indexed_count` e `failed_count`
dizem quantos documentos estão em cada estado. Um documento com falha está em estado terminal,
portanto não mantém a coleção em `indexing`; ele aparece em
`failed_count`. O campo costumava ser a constante `complete`, e
`total_vectors` cresce enquanto o worker processa um lote, de modo que um script
que esperava por qualquer um dos dois consultava uma coleção parcialmente construída
([#2486](https://github.com/vstorm-co/agenticos/issues/2486)).
`GET /kb/{kb_id}/ingestion` responde o mesmo para uma base de conhecimento, contando
os documentos que sua página lista, e não tudo sob o nome de sua coleção,
que outra base pode compartilhar; a página da base de conhecimento mostra esse estado ao lado
da contagem de documentos. Um documento deixado em `processing` mantém qualquer uma das respostas em
`indexing` até ser excluído ou, para um documento sincronizado, até sua fonte sincronizar
novamente.

!!! danger "A tarefa é iniciada depois que a transação da solicitação faz commit"

    Ela é entregue com `spawn_after_commit`, **não** `spawn`, e iniciada pela
    própria sessão assim que a linha é durável.

    Despachada antes, ela procuraria o documento pelo id, não encontraria nada e
    pararia — deixando o upload que já havia confirmado em `processing` para sempre
    ([#417](https://github.com/vstorm-co/agenticos/issues/417)).

O mesmo se aplica a uma sincronização: a linha `SyncLog` existe antes de seu fluxo. Veja
[Despachando trabalho em segundo plano a partir de uma solicitação](architecture.md#dispatching-background-work-from-a-request).

**Cada fluxo constrói seu próprio engine para o armazenamento vetorial e o descarta com o
trabalho do fluxo.**

**Um loop é dono dos pools do processo, e todo o resto se conecta sem
pool.** O ciclo de vida da API os reivindica na inicialização: ela atende todas as solicitações e
os descarta no desligamento, portanto é o único loop cujas conexões eles podem
armazenar em cache. O worker os reivindica da mesma forma para seu único loop, e o mesmo faz cada
filho de ingestão para o seu. Fora do loop proprietário, `get_db_context` se comporta como
`get_worker_db_context` — o `worker_engine` sem pool do processo, uma conexão
própria por sessão, fechada no fim —
porque ele é acessado a partir dos loops de canal e do resolvedor de embedding de um agente, cada um em seu próprio loop
([#1079](https://github.com/vstorm-co/agenticos/issues/1079)).

A busca de conhecimento de um agente segue a mesma regra para seu armazenamento vetorial: o
armazenamento do processo no loop proprietário, e `agent_vector_engine` — sem pool —
em qualquer outro lugar. É o único chamador vetorial que não pode saber em qual loop está,
e seu armazenamento de recuperação fica em cache pela vida do processo, de modo que um armazenamento com pool
compartilhado entre dois loops em um worker entrega ao segundo uma conexão que o primeiro
abriu. Manter o pool para a API é o que limita isso: `NullPool` abre uma
conexão por checkout e não limita nada, enquanto o pool enfileira em
`DB_POOL_SIZE + DB_MAX_OVERFLOW`.

### Analisar antes de indexar { #parse-before-indexing }

Arquivos adicionados na página de uma base de conhecimento são armazenados primeiro e abrem em uma
prévia de upload. **Analisar** executa o parser e o divisor da coleção sem fazer embedding de
nada, e a prévia mostra cada arquivo ao lado do que ele se tornou, trecho por
trecho numerado. **Indexar** envia o lote adiante; fechar a prévia mantém os
arquivos armazenados, para indexar depois a partir da lista de documentos.

Abrir um documento da lista abre a mesma janela para aquele único arquivo, de modo que um
arquivo é lido da mesma forma antes de ser indexado e depois: um documento indexado mostra
os trechos que seu índice contém ao lado do original, com **JSON** para os registros
em si, e um armazenado ainda pode ser analisado e indexado ali. Texto analisado
importado sem seu arquivo mostra apenas o texto e seus registros.

A aba **Busca** de uma base de conhecimento faz uma pergunta a ela do modo como um agente vinculado a ela
busca: os dez trechos mais próximos, cada um com seu arquivo, página e pontuação, e as
palavras da consulta marcadas. Escolher o arquivo de um resultado abre esse documento.

O original de um PDF é mostrado como suas páginas, desenhadas pela API, em vez de no
visualizador de PDF do navegador, de modo que os dois lados rolam juntos: rolar qualquer um deles
traz o mesmo lugar da mesma página para a vista no outro. Cada imagem que o
parser encontrou é emoldurada em sua página: tracejada com um relógio quando um modelo a descreve
na indexação, cinza quando é pequena demais para ler. Uma página digitalizada que o OCR do PyMuPDF
deixa para o modelo é emoldurada inteira.

Uma prévia não envia nada a um modelo, portanto escolher um modelo que não lê imagens
não impede uma análise. Onde a descrição de uma imagem irá, o texto analisado
mostra a imagem recortada de sua página e o modelo que a descreverá, e
uma nota acima do texto conta as imagens e páginas digitalizadas deixadas para a indexação.
Imagens que nenhum trecho menciona são listadas acima de sua página com o motivo. Enquanto
a coleção não descreve imagens, a prévia diz isso e oferece
**Abrir configurações** a quem pode editar a coleção.

Pela API, `POST /kb/{kb_id}/documents?index=false` armazena o arquivo como
`stored` e não enfileira nada. `POST /rag/documents/{doc_id}/parse` responde 202
e enfileira um job `parse-document`, que escreve o snapshot de texto analisado que
`GET /kb/{kb_id}/documents/{doc_id}/parsed` serve. O `parse_state` do documento
lê `parsing`, `parsed` ou `failed`;
`GET /kb/{kb_id}/documents/{doc_id}` retorna essa única linha para consulta periódica.
`POST /rag/documents/{doc_id}/retry` o indexa.

O snapshot analisado também carrega `describes_pictures`, `image_model` e
`pictures`: cada imagem que a análise encontrou, com sua página, sua caixa na página e
seu `fate`: `pending` para uma que um modelo lê quando o documento é indexado,
`too_small` para uma pequena demais para ler. `scan` marca uma página inteira sem camada de texto,
deixada para o OCR do modelo. As páginas de um PDF são listadas, com seus tamanhos, por
`GET /kb/{kb_id}/documents/{doc_id}/pages`, e
`GET /kb/{kb_id}/documents/{doc_id}/pages/{page_num}?width=` retorna uma página como um
JPEG entre 200 e 2000 pixels de largura.

A indexação analisa o arquivo novamente, e só então imagens e páginas digitalizadas são
enviadas ao modelo da coleção. LlamaParse e Docling são cobrados por ambas as
análises. Os trechos da prévia guardam o lugar de uma imagem em vez de sua descrição,
de modo que os trechos que um índice armazena podem ser cortados em outros lugares.

### Formatos suportados { #supported-formats }

`.txt` e `.md` são lidos pelo leitor de texto integrado, qualquer que seja o parser da coleção.
Todo outro formato vai para o parser da coleção, e o conjunto
o acompanha. Um `.docx` vai para o parser quando ele lê Word, e para o leitor Word integrado
caso contrário, que mantém títulos, tabelas (como tabelas markdown) e
hiperlinks para endereços web (como links markdown) na ordem do documento:

| Parser | Também lê | Precisa |
|--------|-----------|-------|
| PyMuPDF | `.pdf`; `.docx` pelo leitor Word integrado | nada |
| LiteParse | `.pdf`, `.docx`; imagens (`.png`, `.jpg`, `.tiff`, `.svg`, …); formatos de escritório (`.xlsx`, `.pptx`, `.odt`, `.csv`, `.rtf`, …) | LibreOffice **para `.docx` e os outros formatos de escritório** — imagens são convertidas nativamente |
| LlamaParse | `.pdf`, `.docx`, `.pptx`, `.xlsx`, `.csv`, `.rtf`, `.epub`, `.html`, imagens | Uma chave LlamaParse no cofre da organização, nomeada pela coleção (`llamaparse_secret_id`). Não há chave da implantação |
| Docling | `.pdf`, `.docx`, `.pptx`, `.xlsx`, `.html`, `.htm`, `.csv`; imagens (`.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp`, `.webp`) | Um Docling Serve registrado como conexão de serviço, nomeado pela coleção (`parser_connection_id`) |
| Modelo de visão | `.pdf`; imagens (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.bmp`, `.tif`, `.tiff`); formatos de escritório paginados (`.docx`, `.pptx`, `.odt`, `.odp`, …) depois que o LibreOffice os transforma em PDF | Um modelo de visão atrás de uma API compatível com OpenAI, registrado como conexão de serviço e nomeado pela coleção |
| Servidor Markdown | Os formatos do Docling, os formatos de escritório paginados, `.xls`, `.ods`, `.gif`, `.epub`; o servidor recusa o que não lê | Um servidor que responda ao [contrato Markdown](#markdown-http), registrado como conexão de serviço e nomeado pela coleção |

Um `.docx`, `.pptx` ou `.xlsx` é verificado quanto a um arquivo compactado grande demais ou malformado
antes de qualquer parser recebê-lo, com os limites de arquivo compactado do chat (`CHAT_ARCHIVE_MAX_MEMBERS`,
`CHAT_ARCHIVE_MEMBER_MAX_BYTES`, `CHAT_ARCHIVE_TOTAL_MAX_BYTES`). Um `.pptx` ou
`.xlsx` muito grande acima deles agora é recusado no momento da análise também no LiteParse e no LlamaParse.

O Dockerfile do backend instala LibreOffice e Tesseract, de modo que formatos de escritório e
OCR funcionam prontos para uso em um contêiner. Executando o backend fora do Docker, um
upload de escritório para uma coleção LiteParse é recusado com uma mensagem informando o
LibreOffice, em vez de falhar durante a conversão.

`GET /api/v1/rag/supported-formats?parser=liteparse` responde para um parser.
Esses conjuntos são o que o `DocumentProcessor` realmente consegue rotear — fixados por
`backend/tests/test_supported_formats.py`, porque costumavam ser aspiracionais:
um `.xlsx` era aceito, armazenado, recebia uma linha de documento e era despachado, e então
morria em um worker como "Unsupported file type".

### Seleção de parser (RAG) { #parser-selection-rag }

Por coleção, em `/rag`, e substituível por upload — não uma variável de
ambiente. Armazenado em `knowledge_bases.ingestion_config`.

| Parser | Melhor para |
|--------|----------|
| PyMuPDF (padrão) | Processamento local rápido, documentos com muito texto |
| LiteParse | Local, sem chave, ciente de layout; lê formatos de escritório e imagens; saída markdown |
| LlamaParse | Layouts complexos e PDFs digitalizados; nuvem, cobrado por página |
| Docling | Layout, tabelas e páginas mantidos fielmente, com OCR, em um Docling Serve que você mesmo executa; lê Word, Excel, PowerPoint, HTML e imagens também |
| Modelo de visão | Digitalizações, escrita à mão, artigos em duas colunas e PDFs com camada de texto quebrada: um modelo como dots.ocr, olmOCR ou um Qwen-VL lê cada página como uma imagem |
| Servidor Markdown | Um parser que você já executa (MinerU, Marker, o seu próprio) atrás de um pequeno contrato |

### Opções do PyMuPDF { #pymupdf-options }

| Configuração | Padrão | Notas |
|---------|---------|-------|
| `pymupdf_output_format` | `markdown` | `markdown` escreve cada tabela como uma tabela markdown onde ela está na página, sua primeira linha como cabeçalho e as linhas dentro de uma célula unidas com `<br>`; uma linha de texto simples que seria lida como markdown (`# 3`, `1. Step`, `- note`, um `\|` inicial) é escapada com uma barra invertida. `text` mantém a saída anterior: apenas blocos de texto, sem tabelas. |
| `pymupdf_remove_headers_footers` | `true` | Remove cabeçalhos e rodapés recorrentes pela regra abaixo. `false` mantém todas as linhas. |

Uma coleção criada antes de essa configuração existir lê `markdown` em sua próxima
ingestão. Escolha `text` para manter a saída anterior. O PyMuPDF encontra apenas tabelas com linhas;
uma tabela sem bordas permanece texto, e seu localizador de tabelas pode fundir uma linha de cabeçalho
ou uma linha quebrada em uma célula. Uma célula preenchida com a mesma cor duas vezes, como
o Word exporta uma célula sombreada, é pesquisada como uma célula, de modo que seu preenchimento não adiciona colunas.
Uma tabela escreve cada caractere em suas células uma vez: um bloco de texto que atravessa
duas tabelas mantém apenas suas linhas fora de suas células, colocadas antes da primeira
tabela abaixo delas, senão depois da última.

Cabeçalhos e rodapés recorrentes são encontrados da mesma forma para PyMuPDF e LiteParse, linha
por linha em documentos de três páginas ou mais. Uma linha é candidata quando começa nos
15% superiores ou inferiores de sua página. Linhas são a mesma linha recorrente quando seu texto
é igual, ou difere apenas no próprio número da página: o rótulo de página que o PDF declara,
senão a posição da página mais um deslocamento fixo.

Assim `Spring Forum 2026 – page 3` é recorrente, enquanto `Day 1 – 13 May` acima de `Day 2 – 14 May`
não é, porque dois números mudam. Uma linha é recorrente quando está em pelo menos 70% das
páginas com texto, ou das ímpares ou das pares, para os cabeçalhos alternados de um livro.

Em cada página, linhas recorrentes são tomadas da borda para dentro e a primeira linha que
é da própria página a interrompe, de modo que uma linha de seção repetida sob um título que muda
por página permanece. A primeira página em que uma linha recorrente está a mantém, de modo que um nome que só um
cabeçalho recorrente carrega permanece no documento uma vez; uma linha que não é nada além do
número da página sai de todas as páginas.

O PyMuPDF deixa uma página rotacionada como está; o LiteParse a lê como mostrada, e a regra
se aplica. Uma linha do LiteParse é removida apenas onde corresponde ao início ou ao fim de sua
página palavra por palavra; caso contrário, permanece.

#### O que o PyMuPDF lê do texto de uma página { #what-pymupdf-reads-from-a-pages-text }

O PyMuPDF escreve a estrutura que um PDF declara sobre seu texto, nunca estrutura
adivinhada a partir de como o texto parece:

- **Títulos** (apenas `markdown`) vêm do que o PDF diz sobre si mesmo. Um
  PDF marcado, como Word, LibreOffice e Chrome exportam, referencia seus títulos em sua
  árvore de estrutura (`H1` a `H6`), e essas linhas se tornam títulos em seu nível.
  Um PDF cuja árvore não referencia nenhum título usa seu sumário, seus marcadores: uma entrada
  se torna um título `#` em seu nível de sumário na linha para a qual aponta, quando essa
  linha contém o título da entrada. Um PDF sem nenhum dos dois não recebe títulos; tamanhos de fonte
  não são usados para adivinhá-los.
- **Ênfase** (apenas `markdown`): texto em negrito e itálico é escrito `**bold**` e
  `*italic*`, e texto sob uma anotação de destaque `==highlighted==`.
- **Cor** (apenas `markdown`): texto impresso em vermelho ou laranja forte é um
  aviso, `**⚠ Contains peanuts**`. Texto azul, cinza e pálido não é, de modo que os títulos azuis do Word
  permanecem como estão. Um retângulo claro e claramente colorido preenchido
  atrás de uma linha, como o Pages e o `<mark>` de uma página web desenham um destaque, é
  `==highlighted==`; um parágrafo sombreado ou bloco de código é mais alto que uma linha e não
  é, e as células sombreadas de uma tabela são deixadas para a tabela.
- **Listas**: uma linha que começa com um glifo de marcador, ou com um pequeno disco, círculo ou
  quadrado desenhado logo antes dela, como o Chrome imprime uma lista, é um item de lista, `- ` em
  `markdown` e `• ` em `text`. Isso inclui o `o` Courier de segundo nível do Word e
  os marcadores Wingdings e Symbol que ele usa abaixo disso, esteja o marcador separado
  do texto do item ou na mesma linha. Linhas numeradas `1.` ou `1)` são uma
  lista ordenada quando a página numera uma linha antes ou depois na mesma coluna;
  uma linha que apenas começa com um número permanece texto. Um item cujo marcador ou
  número está mais à direita que o item acima é aninhado sob ele, recuado pela
  largura do marcador de seu pai; uma linha de outro texto entre duas listas reinicia os
  níveis. Marcadores desenhados são lidos onde estão os desenhos da página, na saída `markdown`
  ou com imagens ligadas.
- **Notas de rodapé**: uma nota de rodapé cuja referência se liga a ela se move para logo depois do
  parágrafo que a cita, como `[^1]` e `[^1]: note` em `markdown` e `[1]` em
  `text`. Exportações do Word não carregam tais links, de modo que suas notas permanecem onde estão.
- **Fontes de símbolos**: texto composto em Symbol ou OpenSymbol, como letras gregas e µ
  escritos pelo Word ou LibreOffice, é lido como os caracteres que a página mostra, em vez de
  letras latinas ou códigos ilegíveis.
- **Ligaduras** são lidas como suas letras: `ﬂoor` é `floor` e `Konﬁguration` é
  `Konfiguration`, de modo que uma busca pela palavra as encontra. `ß`, trema e `œ` são
  letras, não ligaduras, e permanecem.
- **Texto desenhado duas vezes** sobre si mesmo, como algumas ferramentas fingem negrito ou uma sombra, é lido
  uma vez. As mesmas palavras em outro lugar da página permanecem.
- **Caracteres invisíveis**: espaços de largura zero, juntadores de palavras, marcas de ordem de bytes e
  hífens suaves dentro de uma palavra são removidos, de modo que a palavra é encontrada como é digitada.
  Juntadores e não juntadores de largura zero permanecem, porque o persa e os emojis são escritos
  com eles. Um espaço que não move a caneta, como um escritor de PDF pode desenhar um
  espaço de largura zero, também une a palavra.
- **Hifenização**: uma palavra que um tipógrafo quebrou no fim de uma linha com um hífen
  (U+2010, como Chrome e Word o imprimem) ou um hífen suave é uma palavra novamente quando
  a linha seguinte começa em minúsculas. Um `-` simples ali costuma fazer parte da palavra
  (`self-service`) e permanece.
- **Espaçamento entre letras**: um título composto em maiúsculas espaçadas, `Q U A R T E R L Y`,
  é lido `QUARTERLY`. Quatro ou mais letras isoladas em seguida, a não mais de 0.6 em
  de distância, contam; um espaço maior entre elas separa duas palavras.
- **Ordem de desenho**: uma página cujo arquivo a desenha em outra ordem que não a de leitura,
  linha inferior primeiro ou cada palavra isolada, é lida de cima para baixo. Palavras em uma
  linha de base que continuam umas às outras se tornam uma linha, e linhas e blocos que sobem
  em uma coluna são colocados com o topo primeiro. Uma página desenhada em ordem de leitura, exceto por um
  bloco, mantém sua ordem, e as colunas mantêm as suas.
- **Links web** (apenas `markdown`) são escritos `[label](url)` nos caracteres
  cujo centro está na área do link, e um link quebrado em duas linhas é um
  link. Apenas endereços que a [regra de links](#links-in-indexed-text) permite são
  escritos; qualquer outro link mantém seu texto. Um link dentro de uma tabela ou de um título mantém
  apenas seu texto. A saída `text` mantém as palavras sem o endereço.
- **Um limite para a correspondência**: corresponder as marcas acima (títulos, links, notas,
  marcadores, destaques) às linhas de uma página custa cerca de seu produto, de modo que uma página
  gasta no máximo um milhão de comparações nisso. Um tipo de marca que levaria a
  página além disso, como milhares de títulos marcados em uma página, não é correspondido
  ali, e suas linhas são lidas como texto simples.

### Opções do LiteParse { #liteparse-options }

| Configuração | Padrão | Notas |
|---------|---------|-------|
| `liteparse_output_format` | `markdown` | Reconstrói títulos, tabelas e listas — aquilo em que a estratégia de divisão `markdown` divide. Uma célula de tabela escrita em várias linhas as mantém, unidas com `<br>`, quando suas linhas contêm exatamente o texto da célula; uma célula sem bordas cuja caixa perde uma linha quebrada mantém a linha única do LiteParse. A coluna de nada de uma tabela sem bordas sai, e um cabeçalho que o LiteParse colocou em uma coluna separada de seus valores se junta a eles novamente; apenas um cabeçalho sobre nada ao lado de valores sem cabeçalho é unido, de modo que as colunas de débito e crédito de uma tabela esparsa permanecem duas. `text` mantém a grade espacial. |
| `liteparse_remove_headers_footers` | `true` | Remove cabeçalhos e rodapés recorrentes pela mesma regra. A remoção própria do LiteParse nunca é usada: ela também remove linhas do corpo perto do topo de uma página. `false` mantém todas as linhas. |
| `auto_ocr` | `true` | Executa a verificação barata de camada de texto do LiteParse por documento e faz OCR apenas do que precisa. O OCR domina o custo de uma análise. |
| `ocr_language` | `eng` | Códigos do Tesseract — três letras, unidos com `+` para vários (`eng+pol`). Um idioma sem pacote instalado não lê nada; adicione `tesseract-ocr-<lang>` ao Dockerfile. Os pacotes são lidos onde `TESSDATA_PREFIX` aponta, senão da pasta do apt ou do Homebrew; o LiteParse nunca baixa um, de modo que o OCR funciona sem acesso à internet. |
| `liteparse_dpi` | `150` | Mais alto lê digitalizações fracas, mais lento. |
| `max_pages` | `1000` | A configuração que limita o custo de um documento; `parse_timeout_seconds` apenas limita a espera. |

Na saída `markdown`, os links web de um PDF são escritos `[label](url)` nas palavras
que cobrem. A saída de links própria do LiteParse não é usada: ela remove alguns links e coloca
outros na linha acima daquela que cobrem. Os links vêm das anotações de link da página,
pela mesma regra do PyMuPDF: uma palavra pertence a um link quando seu
centro está na área do link.

Um parágrafo é alterado apenas onde suas palavras correspondem exatamente ao seu texto, de modo que um que
não pode ser correspondido mantém seu texto sem links. Um ponto final ou vírgula depois de um link
permanece fora dele, como o GitHub termina um autolink. Apenas endereços que a
[regra de links](#links-in-indexed-text) permite são escritos. Links em tabelas não são
escritos. Uma página cujas palavras e links (ou destaques) levariam mais de um
milhão de comparações para corresponder não recebe nenhum dos dois, e a busca por parágrafos para marcar
para depois de 20 milhões de caracteres, de modo que uma página elaborada não pode segurar uma análise.

Avisos e destaques seguem a regra do PyMuPDF, a partir do que o LiteParse registra sobre
a página: uma linha que ele leu em vermelho ou laranja é `**⚠ …**`, e palavras sobre o
preenchimento de um marcador de texto são `==…==`. O LiteParse dá a uma linha a cor de seu primeiro
caractere, de modo que uma frase colorida dentro de uma linha preta não é marcada.

Uma página virada por seu `/Rotate`, um quarto ou metade, é lida como é mostrada;
o LiteParse sozinho a lê como armazenada, suas linhas invertidas ou suas palavras em colunas.
O LiteParse escreve texto sobre uma linha, como a borda da célula de uma tabela, como `<u>`; nenhum
sublinhado é escrito, como o PyMuPDF não escreve nenhum.

Em um PDF marcado, os títulos da árvore de estrutura substituem aqueles que o LiteParse julga
por tamanho e peso: uma linha que a árvore informa como título recebe o nível da árvore, e
uma linha de título que a árvore não referencia se torna um parágrafo. Um PDF cuja árvore não referencia
nenhum título mantém os títulos do LiteParse.

Limites conhecidos do LiteParse que o [corpus de PDFs](testing.md#the-pdf-corpus) registra,
cada um a partir da própria saída do engine: texto composto em uma fonte Symbol (µ, α, Ω, °) permanece como
códigos de uso privado; duas tabelas lado a lado são lidas como uma; a última coluna de uma tabela sem bordas
pode se mover para abaixo do texto depois dela; um item de lista de segundo nível é escrito
em linha depois de seu pai; uma página que é apenas uma imagem não produz imagem com OCR
desligado, de modo que uma digitalização lida assim é recusada; e uma exportação do Chrome pode receber
tags `<sup>` perdidas ao redor de palavras.

O [benchmark de análise](parsing-eval.md) registra mais: uma página nascida digital com uma
cópia OCR invisível de seu texto sobre ela é lida duas vezes, e duas colunas que uma tabela
interrompe são lidas através da tabela fora de ordem.

### Opções do Docling { #docling-options }

O Docling é um conversor de documentos que você hospeda na própria infraestrutura ([Docling Serve](https://docling-project.github.io/docling/usage/api_server/)).
Uma coleção que o escolhe referencia uma **conexão Docling**: uma conexão de serviço
do tipo *Document parser*, com o endereço do servidor (normalmente em sua própria rede; a
plataforma não o restringe a endereços privados) e, quando o servidor pede uma, uma chave do cofre (finalidade `docling`,
enviada como `X-Api-Key`). Uma conexão de toda a implantação não contém chave. A conexão
é da própria coleção, de modo que um override no upload pode alterar as opções abaixo, mas
não pode escolher Docling para uma coleção que não tem conexão; tal upload é
recusado de imediato.

Escolher uma nova conexão Docling com chave, incluindo um mapeamento de importação, exige `connections:view`. Editar outras configurações mantendo a mesma conexão, e uploads comuns para uma coleção acessível, não exigem essa permissão adicional.

**Testar** no formulário de conexão verifica se o endereço responde como um Docling
Serve e se a chave é aceita, sem converter nada. Ele informa a
versão do servidor, "key refused", "this server requires a key", "nothing answered"
ou "not Docling Serve". Ele nunca bloqueia Salvar: alterar um parser não move nenhum espaço
vetorial.

| Configuração | Padrão | Notas |
|---------|---------|-------|
| `parser_connection_id` | nenhum | Obrigatório enquanto o parser for Docling. Deve ser uma conexão *Document parser* ativa do estilo Docling que a organização pode usar. Era `docling_connection_id`; a migração 0429 o renomeou em coleções e documentos armazenados. |
| `ocr` | `false` | Liga o OCR do Docling. Com ele desligado, um PDF digitalizado não tem texto e o upload é recusado com "turn OCR on". |
| `auto_ocr` | `true` | Ligado: OCR apenas das áreas bitmap de uma página. Desligado: OCR de todas as páginas. |
| `docling_ocr_languages` | vazio | Até oito códigos de duas letras (`de`, `en`). O Docling recusa os códigos de três letras do Tesseract, de modo que este é um campo separado de `ocr_language`. Vazio usa o padrão do engine. |
| `docling_ocr_preset` | `auto` | `auto`, `easyocr`, `rapidocr` ou `tesseract`. Texto livre, porque o Docling anuncia engines que o servidor pode não ter instalados. |
| `docling_table_mode` | `accurate` | Reconstrução de tabelas `fast` ou `accurate`. |
| `max_pages` | `1000` | Páginas convertidas, a partir da página 1. |
| `parse_timeout_seconds` | `600` | Quanto tempo a plataforma espera por um documento, no máximo 3000 segundos, de modo que a recusa chega antes do limite de uma hora do próprio job. |

Os trechos mantêm seus números de página: o markdown do Docling é dividido por página e o
próprio divisor, tamanho de trecho e sobreposição da coleção se aplicam a cada página como para os
outros parsers. Um `.docx` não tem páginas e é lido como página 1; citações tratam
`.docx` como sem páginas em todos os parsers.

Um documento é recusado, com uma mensagem que nunca cita o servidor, quando o Docling
informa uma conversão com falha ou parcialmente com falha, quando para com um erro
interno (seu próprio log tem a causa; verifique os idiomas e a predefinição do OCR), quando a
chave é recusada, ou quando não terminou dentro do prazo. Uma conversão
que ainda está rodando quando a plataforma desiste **não** é cancelada — o Docling
não tem cancelamento — e Tentar novamente coleta seu resultado em vez de enviar uma segunda
conversão. O mesmo se aplica a uma reinicialização do worker ou a uma nova tentativa da fila. Se o servidor Docling
em si reiniciou, ele esqueceu a tarefa e a próxima tentativa envia
novamente.

O Docling recebe o mesmo timeout, de modo que uma conversão que estava realmente
rodando quando a plataforma parou de esperar geralmente também expirou, e Tentar novamente
então referencia as páginas que não terminou; aumentar o timeout antes de Tentar novamente inicia uma
nova conversão. Uma falha depois da análise (embedding, indexação) é repetida com uma
nova conversão, porque a concluída já foi coletada.

Testado contra o Docling Serve 1.39.0. Um servidor mais antigo não pode nomear as
páginas com falha, e as predefinições de OCR oferecidas não são verificadas contra o que está instalado.

### Opções do modelo de visão { #vision-model-options }

Um modelo de documento como [dots.ocr](https://github.com/rednote-hilab/dots.ocr),
[olmOCR](https://github.com/allenai/olmocr) ou um Qwen-VL, servido atrás de uma
API compatível com OpenAI (vLLM, SGLang, Ollama), lê uma página a partir de sua imagem. Ele
nunca olha a camada de texto, de modo que um mapa de fonte ausente ou uma camada OCR antiga não pode
enganá-lo. A plataforma desenha cada página ela mesma, envia cada uma para
`POST {address}/chat/completions` com o prompt, quatro páginas de cada vez, e mantém
a resposta como o Markdown daquela página, de modo que os trechos mantêm seus números de página. Um arquivo Word ou
PowerPoint é primeiro transformado em PDF pelo LibreOffice.

A conexão é um *Document parser* do estilo **Modelo de visão
(compatível com OpenAI)**: o endereço incluindo `/v1`, o **modelo** como o servidor
o referencia e, quando o servidor pede uma, uma chave do cofre da finalidade
`openai_compatible`, enviada como `Authorization: Bearer`. **Testar** lista os `/models` do servidor
e informa "the server does not serve this model" quando o nome não está
lá.

| Configuração | Padrão | Notas |
|---------|---------|-------|
| `parser_connection_id` | nenhum | Obrigatório. Uma conexão *Document parser* ativa do estilo visão. |
| `vision_prompt` | vazio | O que é pedido ao modelo para cada página, até 4000 caracteres. Vazio usa o prompt integrado, que pede Markdown com tabelas, fórmulas como LaTeX e sem cabeçalhos correntes. Um modelo treinado em um prompt próprio (dots.ocr, olmOCR) lê melhor com esse. |
| `liteparse_dpi` | `150` | Com que finura uma página é desenhada. Uma página maior que 12 megapixels é desenhada menor, já que o modelo a reduz de qualquer forma. |
| `max_pages` | `1000` | Páginas lidas, a partir da página 1. Cada página é uma chamada ao modelo, de modo que isso limita o custo de um documento. |
| `parse_timeout_seconds` | `600` | Quanto tempo a plataforma espera por todo o documento; uma página pode levar no máximo cinco minutos disso. |

Uma página que o modelo recusa faz o documento falhar e é nomeada por seu número, e o mesmo faz
uma página em que o modelo parou em seu limite de saída (`finish_reason: length`),
cujo texto estaria incompleto. Uma imagem maior que 50 milhões de pixels é
recusada antes de ser decodificada, e o mesmo vale para uma imagem de várias páginas cujas páginas somam
mais de 200 milhões. Uma
interrupção, um servidor ocupado ou uma resposta que não é uma conclusão de chat é repetida pela
fila. Um modelo que responde a uma página com nada deixa essa página vazia. A
resposta do modelo é texto não confiável: ela nunca chega a uma linha de log ou a uma mensagem
de erro.

### Opções do servidor Markdown { #markdown-http }

Um servidor que responde a este contrato pode ser qualquer parser que você já executa, ou um fino
adaptador na frente de um (MinerU, Marker, um pipeline olmOCR):

- `GET {address}/health` responde `200`, opcionalmente com
  `{"name": "...", "version": "..."}`.
- `POST {address}/parse` recebe o arquivo como o campo multipart `file` e o
  opções como o campo JSON `options`: `{"max_pages": 1000, "ocr": false,
  "language": "eng"}`. Quando a conexão tem uma chave, ela é enviada como
  `Authorization: Bearer <key>` (finalidade do cofre `document_parser`).
- Ele responde `{"pages": [{"number": 1, "markdown": "..."}, ...]}` em ordem de leitura.
  Um documento sem páginas, como uma planilha, pode responder uma página.

Um `401` ou `403` é uma chave recusada, um `408`, `429` ou `5xx` é uma interrupção que a fila
tenta novamente, e qualquer outro `4xx` é a recusa do documento pelo servidor, que o
encerra. **Testar** chama `/health` e informa a versão que ele referencia.

| Configuração | Padrão | Notas |
|---------|---------|-------|
| `parser_connection_id` | nenhum | Obrigatório. Uma conexão *Document parser* ativa do estilo Markdown. |
| `ocr` | `false` | Enviado como `options.ocr`. Se o servidor pode é resposta dele. |
| `ocr_language` | `eng` | Enviado como `options.language`. |
| `max_pages` | `1000` | Enviado como `options.max_pages`; páginas além dele são removidas. |
| `parse_timeout_seconds` | `600` | Quanto tempo a plataforma espera pela resposta. |

### Custo da análise { #parse-cost }

Quanto uma análise custa ao worker, medido em dois PDFs deste site impressos pelo Chrome:
a referência de capacidades (112 páginas de texto, tabelas e código) e a página de telas
(80 páginas, 122 capturas de tela, 44 MB). Cada número é a mediana de três análises, cada uma
em um processo novo, em um AMD Ryzen 5 5600G sob WSL com PyMuPDF 1.28.2 e
LiteParse 2.21.5, OCR desligado. Com descrição ligada, o descritor respondeu de imediato, de modo que
o tempo é do próprio parser; a chamada ao modelo de cada imagem vem por cima disso.

| Documento | Parser | Descrição | Tempo por página | Memória de pico | Imagens |
|----------|--------|-------------|-------------|-------------|----------|
| Texto, 112 páginas | PyMuPDF | desligada | 75 ms | 275 MB | - |
| Texto, 112 páginas | PyMuPDF | ligada | 80 ms | 280 MB | 7 |
| Texto, 112 páginas | LiteParse | desligada | 15 ms | 320 MB | - |
| Texto, 112 páginas | LiteParse | ligada | 25 ms | 350 MB | 11 |
| Capturas de tela, 80 páginas | PyMuPDF | desligada | 7.5 ms | 335 MB | - |
| Capturas de tela, 80 páginas | PyMuPDF | ligada | 290 ms | 860 MB | 122 |
| Capturas de tela, 80 páginas | LiteParse | desligada | 3 ms | 325 MB | - |
| Capturas de tela, 80 páginas | LiteParse | ligada | 45 ms | 385 MB | 122 |

A memória de pico inclui os cerca de 210 MB que um processo worker mantém antes de abrir o
arquivo.

Contra a versão anterior a tabelas, cabeçalhos e figuras serem lidos (1.118.1),
as páginas de texto do PyMuPDF custavam 57 ms em vez de 75, e suas capturas de tela com descrição
ligada 165 ms por página e 680 MB em vez de 290 ms e 860 MB: agora ele desenha o que está sobre
cada imagem e renderiza imagens que se sobrepõem como uma. Isso envia 122 imagens ao
modelo em vez de 202, e uma chamada ao modelo leva muito mais tempo que a renderização que ela
substitui. Com descrição desligada, o trabalho com imagens é pulado, e o LiteParse lê as
cores, formas e árvore de estrutura da página por cerca de 40 MB a mais.

A medição encontrou dois custos, ambos corrigidos antes da release: ler as figuras de um PDF marcado
copiava cada imagem (12 s para as 80 capturas de tela, agora 0.2 s), e chips de código
em uma página web eram descritos como imagens (163 chamadas ao modelo para a
referência de capacidades com LiteParse, agora 11).

### Configuração da divisão em trechos { #chunking-configuration }

Por coleção, ao lado do parser:

| Configuração | Padrão | Descrição |
|---------|---------|-------------|
| `chunk_size` | `2500` | Máximo de caracteres por trecho |
| `chunk_overlap` | `200` | Caracteres de sobreposição; deve ser menor que `chunk_size` |
| `chunking_strategy` | `recursive` | Estratégia: `recursive`, `markdown`, `fixed`, `structured` |

**Comparação de estratégias:**

| Estratégia | Melhor para |
|----------|----------|
| `recursive` | Texto geral; divide em parágrafo, depois linha, depois palavra, depois caractere |
| `markdown` | Documentos Markdown/estruturados; divide nos limites de títulos, depois por tamanho dentro de cada seção |
| `fixed` | Tamanhos de trecho uniformes; divide apenas nos fins de linha, de modo que uma linha longa é emitida inteira |
| `structured` | Documentos com tabelas, listas e código; empacota blocos inteiros e divide um grande demais ao longo de suas próprias linhas, itens ou linhas. Mostrada como **Por estrutura do documento** |

As três primeiras vêm de `app/services/rag/_splitters.py`, que substituiu
`langchain-text-splitters` em [#158](https://github.com/vstorm-co/agenticos/issues/158)
— os oito pacotes atrás dele incluíam `langsmith`, um segundo SDK de telemetria hospedada
em uma plataforma que padronizou no Logfire.

Três coisas sobre elas vale saber antes de ajustar os números:

- **`chunk_overlap` é um teto, não uma garantia.** Um trecho repete tanto do
  anterior quanto ainda caiba abaixo de `chunk_size`, o que frequentemente é menos
  que a configuração e às vezes nada.
- **Um pedaço sem separador restante é emitido inteiro, não cortado.** `fixed` divide
  apenas nos fins de linha, de modo que uma linha de 4 KB se torna um trecho de 4 KB; o divisor registra um
  aviso em vez de entregar ao modelo de embedding algo que ele rejeitará. O
  aviso significa *acima* de `chunk_size` — uma linha de exatamente `chunk_size` caracteres
  está dentro do limite e passa silenciosamente.
- **`markdown` mantém o título no trecho**, e até o #158 não aplicava
  nem `chunk_size` nem `chunk_overlap` — uma seção de 50 KB entre dois `##`
  era um trecho. Agora ela executa o divisor recursivo sobre cada seção, de modo que ambas as
  configurações significam nesta estratégia o que significam nas outras.

Antes de qualquer estratégia ler uma página, caracteres de controle são removidos dela: um
retorno de carro se torna uma alimentação de linha, e NUL, tabulação vertical e o resto da categoria Unicode
`Cc`, exceto tabulação e nova linha, são removidos. Espaços inquebráveis, caracteres
de uso privado e recuo permanecem. `markdown` mantém cada linha exatamente como escrita.

#### Links no texto indexado { #links-in-indexed-text }

Uma regra decide quais endereços de link chegam ao texto indexado de um documento: `http`,
`https` e `mailto`, no máximo 2048 caracteres. As camadas de link do PyMuPDF e do LiteParse,
o link de uma imagem e os hiperlinks de um documento Word são escritos por ela,
e cada página markdown, tenha sido o Docling, o LlamaParse ou um `.md` enviado que a escreveu,
é mantida nela antes da divisão em trechos: um link ou referência de imagem para qualquer outro
endereço (`javascript:`, `data:`, `file:`, um caminho relativo a um documento que ninguém
tem) mantém apenas seu rótulo. Trechos de código e blocos de código são deixados como escritos.

#### Por estrutura do documento { #by-document-structure }

`structured` lê cada página em seus blocos primeiro — títulos, parágrafos, listas,
tabelas, código, notas de rodapé, HTML e citações, pelo parser markdown que o console
usa — e corta entre eles em vez de através deles
(`app/services/rag/_structured.py`).

- **Um título nunca encerra um trecho.** Ele acompanha o bloco abaixo dele.
- **Blocos inteiros são empacotados** até `chunk_size`, que é um teto rígido.
- **Um bloco mais longo que um trecho é dividido ao longo de suas próprias costuras.** Uma tabela divide
  entre linhas com sua linha de cabeçalho repetida em cada pedaço, uma lista entre itens,
  um bloco de código entre linhas com sua cerca reaberta e fechada. Um parágrafo passa
  pelo divisor recursivo. Uma única linha, item ou linha mais longa que um trecho
  é cortada como texto, com um aviso.
- **A sobreposição são blocos inteiros** do fim do trecho anterior que cabem em
  `chunk_overlap`; uma tabela e um pedaço de um bloco dividido nunca são repetidos.
- **Links e imagens nunca são cortados**, e o texto do trecho é fatiado da página,
  de modo que nada é reescrito.

Se uma página é lida como markdown depende de onde ela veio, não de como ela
parece: um upload `.txt`, a saída `text` do LiteParse e a saída de texto simples do PyMuPDF
são lidos como parágrafos simples separados por linhas em branco, de modo que um `#` ou uma
linha recuada neles é texto. Os outros parsers e uploads `.md` são markdown.

Os limites dos trechos são aquilo contra o que uma busca corresponde, de modo que uma coleção ingerida
antes dessa mudança mantém os trechos com que foi ingerida. Reenvie um documento,
ou execute novamente `uv run agenticos cmd rag-ingest`, para dividi-lo de novo.

**Quantos trechos um documento tem decide quanto tempo armazená-lo leva, mas não mais
quantas viagens de ida e volta.**

`insert_document` os escreve 200 linhas por instrução (`executemany`, que o asyncpg
canaliza). Costumava emitir um `INSERT` por trecho em um loop Python dentro de uma transação aberta
— de modo que um PDF de 200 páginas no `chunk_size` padrão era de mil a três
mil viagens de ida e volta sequenciais: cinco a quinze segundos contra um Postgres gerenciado
a 3-5ms, antes de um único embedding ser pago
([#950](https://github.com/vstorm-co/agenticos/issues/950)).

É em lotes em vez de uma instrução para todo o documento porque a lista de parâmetros
é mantida em memória e cada linha carrega seu embedding renderizado como texto — em 3072
dimensões, dezenas de kilobytes por linha.

**Um override é verificada contra o par mesclado, não contra seu próprio valor.**

Um campo `ingestion` por upload carrega apenas o que ele altera, de modo que `chunk_overlap: 4096`
enviado a uma coleção que divide em 2500 são dois números individualmente legais e uma
configuração que repete quase tudo que avança.

A mesclagem revalida, e o upload é recusado com um **400** referenciando ambas as configurações
em `details.fields` — antes de o arquivo ser armazenado e antes de uma linha de documento existir, de modo que
não há nada para tentar novamente ou limpar.

Ele respondia 500 com um `details` vazio até
[#874](https://github.com/vstorm-co/agenticos/issues/874): a mesclagem levantava um erro Pydantic bruto,
que não chega a nenhum tratador. O mesmo par enviado como configuração própria de uma coleção
sempre foi recusado com um 422, porque ali é um campo de um corpo JSON
e o FastAPI o valida antes de a rota ser inserida.

Ambas as recusas referenciam os mesmos campos, `ingestion_config` para a regra do par e
`ingestion_config.chunk_size` para uma configuração própria — de modo que o formulário marca um
lugar, qualquer que seja o ponto de entrada que recusou. (A regra do par referencia o objeto porque
o Pydantic atribui um `model_validator(mode="after")` a nenhum dos dois
campos sobre os quais ele trata.) O 400 nomeava seus campos sob `details.errors` até
[#882](https://github.com/vstorm-co/agenticos/issues/882), no próprio formato de erro do Pydantic,
que nada no frontend lia: a frase chegava a um toast
e nenhuma entrada era destacada.

### Embeddings — o modelo, de quem é o endpoint que responde e de quem é a chave que paga { #embeddings-the-model-whose-endpoint-answers-and-whose-key-pays }

Todos os três são decididos **por coleção**, não por implantação, por
`app/services/embedding_resolution.py` sobre o catálogo em
`app/core/catalog/embedding_providers.json`:

| | |
|---|---|
| **Modelo e largura** | Registrados na base de conhecimento na criação (`embedding_model`, `embedding_dim`) e nunca alterados depois — o `PgVectorStore` escreve `embedding vector(N)` uma vez, de modo que um segundo modelo ou não pode ser escrito ou é silenciosamente comparado com vetores de outro espaço. Uma nova coleção escolhe um dos modelos que seu provedor serve; não há padrão da implantação. |
| **Provedor** | Qual provedor serve esse modelo (`embedding_provider`). **Alterável**, ao contrário do modelo: o mesmo modelo na mesma largura produz vetores no mesmo espaço onde quer que seja servido, de modo que `PATCH /kb/{id}` move uma coleção entre provedores e deixa tudo já indexado válido. |
| **Credencial** | A chave do cofre escolhida na coleção (`embedding_secret_id`), que é aquilo pelo que a organização é cobrada, e que deve ser uma chave **para aquele provedor**. Não há chave de embedding de toda a implantação: uma nova coleção pessoal ou de organização tem de nomear uma, e uma coleção sem uma chave utilizável se recusa a indexar ou buscar até ter uma. O provedor `ollama` é **sem chave** — um Ollama na própria rede da implantação — de modo que uma coleção nele não referencia nenhuma chave e é recusada se tentar; ela referencia uma **conexão de serviço** em vez disso (`embedding_endpoint_id`), uma linha em Conhecimento → Integrações que carrega o endereço, o próprio da organização ou um de toda a implantação que o administrador do aplicativo registrou. O provedor personalizado `openai_compatible` é acessado da mesma forma, e sua chave vive na conexão ([abaixo](#a-custom-openai-compatible-endpoint-and-the-test)). Uma coleção **de escopo do aplicativo** não pertence a nenhuma organização e, portanto, não tem cofre de onde nomear uma chave; ela pode fazer embedding apenas por um provedor sem chave em uma conexão de toda a implantação, e escolher um com chave para ela é recusado onde o provedor foi escolhido. |

#### O que é incorporado e pontuado por palavra-chave { #what-is-embedded-and-keyword-scored }

Um trecho é armazenado com seus links, de modo que um agente pode dar o endereço ao usuário
e uma citação o mostra. O endereço de um link não diz nada sobre o que a passagem
significa, porém, de modo que o texto que é incorporado é o trecho sem endereços:

- `[the pricing page](https://example.com/p?utm_source=mail)` é incorporado como `the pricing page`;
- um autolink como `<https://docs.example.com>` perde seus colchetes e mantém o endereço, que é o único texto que ele mostra;
- um escape de barra invertida Markdown perde sua barra invertida, de modo que `1\. Step` é incorporado como `1. Step`.

Imagens, HTML em linha, código, e links de estilo de referência e suas definições são
incorporados como escritos. Um trecho de uma página `text` é incorporado como armazenado. Um link cortado em
dois pela estratégia `recursive` ou `fixed` não é reconhecido e permanece no
texto incorporado.

Um novo trecho registra essas regras em seus metadados (`embedding_text`, agora `2`). Um
trecho armazenado antes não tem registro e foi incorporado como seu texto armazenado, de modo que o
**Teste** de embedding o incorpora novamente como armazenado e ele continua passando; reingira a
coleção para deixar seus endereços de link fora de seus embeddings. A busca híbrida pontua
todos os trechos no mesmo texto sem endereços de uma vez, já que nenhuma pontuação armazenada precisa
concordar com ela.

#### Um endpoint personalizado compatível com OpenAI, e o Teste { #a-custom-openai-compatible-endpoint-and-the-test }

A entrada de catálogo `openai_compatible`, mostrada como **Personalizado (compatível com OpenAI)**, não lista nenhum
modelo. Ela faz embedding por qualquer endpoint compatível com OpenAI que a organização registra como uma
**conexão de serviço** (Conhecimento → Integrações → **Adicionar servidor**, estilo de API
*Compatível com OpenAI*), e o modelo é digitado como texto livre.

A conexão pode carregar uma chave do cofre da organização (finalidade `openai_compatible`): apenas
uma conexão de propriedade da organização pode conter uma, e vincular uma chave a empresta a todas as
coleções na conexão, de modo que escolhê-la precisa de `secrets:view` nessa chave. Uma
conexão exige uma chave se uma foi dada na criação ou adicionada depois, e remover a
chave de uma conexão com chave é recusado. Uma conexão de toda a implantação é sem chave. Uma
chave excluída faz a conexão recusar pelo nome em vez de enviar solicitações sem ela.

Nomear uma conexão com chave para uma coleção, uma movimentação ou um Teste precisa de `connections:view`,
já que cada chamada gasta sua chave; um Member (membro) sem ela pode usar apenas conexões sem chave.

Um endpoint personalizado pode servir qualquer modelo, de modo que nada sobre ele pode ser presumido. Dois Testes mantêm
o espaço vetorial de uma coleção de se mover por acidente:

- **Criando uma coleção.** **Testar** faz uma chamada em um texto fixo e mede a
  largura, que deve estar entre 1 e 4000 (o limite do índice). **Criar** permanece desabilitado até
  o Teste do endpoint e modelo exatos no formulário ter passado. Não há override na
  criação.
- **Alterando um.** Qualquer alteração que possa mover o espaço vetorial precisa de um Teste aprovado dos
  novos valores ou de um salvamento não verificado confirmado: uma alteração de provedor, chave, endpoint ou modelo em uma
  base de conhecimento, e uma edição de endereço ou chave em uma conexão de embedding. Renomear uma
  conexão, pausá-la ou editar uma conexão OCR não precisa de nenhum.

O que um Teste faz:

- Ele incorpora novamente até **3 trechos armazenados** de cada base de conhecimento afetada — os dois mais curtos
  de pelo menos 100 caracteres, e o mais longo — uma solicitação cada, pelas novas
  configurações. Os vetores são normalizados e comparados com os armazenados; ele passa se a
  menor similaridade de cosseno for **0.995 ou maior** e as larguras corresponderem exatamente.
- Se a primeira comparação falhar, ela é **repetida uma vez** antes de o Teste falhar.
- Uma base de conhecimento sem nada armazenado não tem trecho para comparar, de modo que uma chamada em um
  texto fixo verifica apenas sua largura, que foi fixada quando ela foi criada. Uma conexão compartilhada por várias
  bases de conhecimento testa cada uma delas, em seu próprio escopo, e o resultado informa todas.
- Antes de rodar, a caixa de diálogo mostra o número de **sondas**, cada uma uma chamada de embedding cobrada (`GET .../estimate`), e
  o dobro disso é o máximo que ele pode fazer. A falha é uma resposta normal, não um erro, informando a
  causa por base de conhecimento: `unreachable`, `key_refused`, `model_unknown`, `wrong_width` ou
  `vectors_differ`.
- Uma aprovação retorna um **token válido por 10 minutos**, vinculado aos valores exatos testados: a
  conexão, endereço, chave e a geração da chave, modelo, largura medida e as
  bases de conhecimento que passaram. Alterar qualquer valor, rotacionar a chave ou anexar outra
  base de conhecimento à conexão o anula. O servidor não testa novamente ao salvar, de modo que
  salvar não custa nada.

**Salvar sem testar** envia `unverified: true` após uma confirmação. É auditado como
`knowledge_base.embedding_changed_unverified` ou `service_connection.updated_unverified`,
com as configurações anteriores e novas que não são segredo. Não há reversão e nada é
armazenado além da entrada de auditoria. Uma movimentação testada de uma base de conhecimento é permitida mesmo quando sua
coleção é compartilhada com outras bases de conhecimento; uma movimentação não verificada é recusada quando a
coleção é compartilhada e suas configurações difeririam das outras.

Embeddings pagos sob um teto de execução, e endpoints personalizados com chave pagos por uma organização com um teto em dólares,
exigem um modelo com preço e relatório de uso válido. Se um endpoint depois omitir ou corromper o uso,
o recibo parcial é retido e o job para antes de outro lote ou arquivo; a recusa de política
não é repetida automaticamente. Endpoints sem teto e sem chave ainda podem retornar vetores válidos com informações parciais de
custo. Orçamentos de ingestão e sincronização ainda admitem um job/janela de trabalho, de modo que trabalho já admitido
pode ultrapassar um teto; recibos parciais não podem revelar taxas desconhecidas do provedor.

Um modelo que o catálogo não precifica — um `bge-m3` auto-hospedado, ou o próprio nome de um gateway para um — é
precificado em sua conexão: **Preço (USD por 1M de tokens)** ao adicionar ou editar o servidor,
`price_per_million_tokens` na API, `0` para um endpoint que não cobra nada. O preço é
aplicado aos tokens de entrada, tem precedência sobre o preço do catálogo, vale para todas as coleções na
conexão e para o Teste, e pode ser alterado sem um Teste porque não move nenhum vetor.

A conexão deve carregar a chave do cofre de uma organização. Definir, limpar ou mover uma conexão com preço para um
endereço ou chave diferente exige `budgets:manage`. A mesma permissão se aplica ao testar tal movimentação.

Uma resposta de embedding indexada deve identificar cada entrada exatamente uma vez. Índices embaralhados são colocados de volta
na ordem de entrada; índices duplicados, mistos, nulos ou fora do intervalo são recusados. Endpoints compatíveis
que omitem todos os índices mantêm seu contrato existente de ordem do array.

Limitações:

- Um Teste com falha não tem caminho adiante além de uma nova base de conhecimento: não há **reconstrução** de um
  índice existente em outro modelo.
- Cada chamada de Teste com chave verifica o teto mensal da organização pagadora e registra seu uso de embedding informado
  antes de retornar ou tentar novamente, incluindo uma comparação com falha ou uma solicitação
  cancelada. Um modelo sem preço de catálogo nem preço de conexão não pode rodar sob um teto em dólares; uso ausente permanece explicitamente
  parcial e para chamadas adicionais com teto. Chamadas concorrentes já admitidas podem ultrapassar o
  teto. O cancelamento aguarda liquidação limitada; uma resposta perdida do provedor ou falha do processo
  não pode revelar taxas desconhecidas. A liquidação nunca repete uma solicitação após cancelamento ou uma falha de recibo.
- Uma chave rotacionada no lugar no cofre após um salvamento **não é testada novamente** — o mesmo id de chave
  ainda passa.
- Um Teste amostra **3 trechos**. Um endpoint que corresponde a esses e difere em outro lugar não é
  detectado.
- Provedores de chat e imagem ainda não usam conexões de serviço; fala para texto usa, por meio de
  [um servidor do seu próprio tipo](ml-services.md#a-self-hosted-server).
- A ferramenta MCP da plataforma `create_knowledge_base` não pode criar uma base de conhecimento personalizada: ela
  não tem token de sonda. Use o console.

Para qual base de conhecimento um nome de coleção resolve é em si uma questão de tenant (organização).
`collection_name` é indexado, mas **não único** — duas organizações podem nomear uma
coleção da mesma forma e compartilhar uma tabela vetorial — de modo que a resolução é escopada
para a organização para a qual o embedding é: a do fluxo que ingere, a do agente que busca.
Escolher qualquer linha que o banco de dados ordenou primeiro resolveria o modelo de outro
tenant e desselaria *sua* chave do cofre para esta solicitação, cobrando dele e
executando o texto desta organização por sua credencial
([#913](https://github.com/vstorm-co/agenticos/issues/913)). Um nome compartilhado,
portanto, resolve a própria configuração de cada organização, recorrendo a uma
coleção de escopo do aplicativo, mas nunca à de um terceiro tenant.

O recurso é apenas uma base de escopo do aplicativo: uma base pessoal fora de qualquer
organização também não tem organização, mas é de uma pessoa
([#2537](https://github.com/vstorm-co/agenticos/issues/2537)).

Uma fonte de sincronização registra a base de conhecimento para a qual sincroniza (`knowledge_base_id`), não
apenas um nome de coleção, e apenas essa base lista, executa e mostra o histórico dela.
Uma fonte adicionada a partir da aba **Sincronização** de uma base registra essa base, de modo que duas bases que compartilham um
nome mantêm cada uma suas próprias fontes. Uma rota que aponta uma fonte para uma coleção pelo
nome registra a base para a qual o nome resolve para a organização do chamador, a
resolução acima, e verifica o acesso de escrita a essa base.

`rag-source-add` registra a base da organização que verificou, e `--knowledge-base`
referencia uma quando várias bases da organização contêm o nome
([#2551](https://github.com/vstorm-co/agenticos/issues/2551)).

Uma fonte sem base de conhecimento não sincroniza. A atualização que adicionou a coluna
deu a cada fonte existente a base para a qual sua sincronização escrevia antes, e desativou uma
fonte cuja coleção nenhuma base de sua organização ou da implantação contém,
registrando seu id: aponte-a para uma base de conhecimento e defina `is_active` de volta para true para
sincronizá-la novamente. Ela também registrou cada
fonte que deixou na base pessoal de um membro enquanto a organização tem uma base da organização
com o mesmo nome, que é para onde tal fonte sincronizava antes: mova-a se ela
pertence à base da organização.

!!! warning "Um nome de coleção é um espaço de embedding"

    Resolver por organização só é seguro porque cada linha em um nome de coleção
    concorda sobre como faz embedding. Uma base de conhecimento criada contra um nome que
    já existe **adota** o modelo, a largura, o provedor e a chave do cofre dessa coleção,
    e uma escolha explícita que discorda é recusada em vez de silenciosamente
    substituída. Sem isso, uma tabela física poderia conter dois espaços de
    embedding: o pgvector recusa a comparação de imediato onde as larguras diferem,
    e onde elas por acaso correspondem, ele classifica vetores de um modelo contra
    os de outro e responde com um absurdo plausível.

O provedor costumava ser codificado rigidamente: cada solicitação ia para `openrouter.ai`,
de modo que uma organização que tinha uma chave OpenAI não podia usá-la, uma
chave movida para outra conta significava recriar a coleção e reingerir
cada documento nela, e nada impedia uma coleção de enviar a credencial de um fornecedor
para o endereço de outro fornecedor. O catálogo também é aquilo com que
`GET /rag/embedding-models` responde, de modo que o formulário de criação oferece os modelos que um
provedor realmente pode servir — ele costumava oferecer cada modelo para o qual esta versão conhecia uma
*largura*, três deles pesos de sentence-transformer que nada aqui pode chamar.

Para embeddings hospedados, selecione uma credencial do cofre da organização para OpenRouter, OpenAI, Mistral ou Amazon Bedrock. Modelos de embedding Gemini estão disponíveis pelo OpenRouter. O Bedrock usa a chave de acesso AWS, token de sessão opcional e região armazenados na credencial. A região deve servir o modelo ou perfil de inferência selecionado, e as credenciais precisam de `bedrock:InvokeModel`.

Uma chamada Bedrock que é recusada antes de qualquer trabalho ser feito — limitada, um 503, sem conexão — é repetida até três vezes em cerca de oito segundos, e não custa nada até ser respondida. Uma chamada que permanece limitada falha como `rate_limited`, e um agente é informado de que a base de conhecimento está ocupada, não vazia. Um timeout de leitura ou outro erro de servidor não é repetido, porque pode ter sido cobrado.

Bases de conhecimento enviam texto extraído para Titan, Cohere Embed, Nova Multimodal e TwelveLabs Marengo. Selecione um perfil de inferência geográfico explicitamente quando o modelo usa inferência entre regiões. Por exemplo, `eu.cohere.embed-v4:0` roteia dentro da UE a partir de uma região suportada. O Marengo 2.7 exige um perfil geográfico para solicitações síncronas. Ajuste tamanhos de trecho para modelos com limites curtos de texto. O Cohere Embed v3 aceita até 512 tokens, e o Marengo 2.7 e 3.0 aceitam 77 e 500 tokens respectivamente.

Uma coleção OpenRouter pode nomear seu próprio **endpoint** (`embedding_base_url`),
como o regional `https://eu.openrouter.ai/api/v1`. Um endpoint regional
serve um subconjunto do catálogo, e apenas ele sabe qual, de modo que
`GET /rag/embedding-models/openrouter?base_url=…` pergunta a ele e responde com os
modelos do catálogo que ele lista. O catálogo ainda fornece a largura, porque a
listagem não declara nenhuma. O formulário de criação oferece essa lista mais estreita, e o serviço
recusa uma coleção cujo modelo o endpoint deixa de fora, em `embedding_model`
quando ela é criada e em `embedding_base_url` quando uma existente é movida.

Um endpoint que não pode ser perguntado não é tomado como uma recusa: o formulário lista todo o
catálogo e diz que não está confirmado. Um modelo que o endpoint não serve
costumava ser aceito e então falhava em cada upload com "No endpoints
found supporting your data region" do OpenRouter, armazenado como uma dica genérica para verificar a chave;
um 404 de um endpoint de embedding agora é armazenado como o modelo que ele não serve.

A chave é validada na criação. Uma chave que outra organização detém, uma da finalidade errada,
ou uma que o próprio escolhente não pode ver é recusada ali, onde a pessoa
que escolhe pode corrigi-la.

Esse último é por que vincular precisa de `secrets:view` na chave e não apenas
`collections:edit` na coleção: **vincular uma chave é emprestá-la**, já que os
embeddings da coleção a cobram para todos que podem escrever na coleção.

O seletor só oferecia chaves que o escolhente pode ver — mas a API recebe um id, e
um id é adivinhável. Até [#912](https://github.com/vstorm-co/agenticos/issues/912)
um Member (membro) podia vincular a chave **privada** de outro membro fornecendo seu UUID.

Uma chave que eles não podem ver é recusada como uma que o cofre não detém, de modo que a recusa
não pode enumerar segredos privados de outra pessoa.

No momento do embedding, nada é recusado pelo resolvedor: uma chave escolhida que desde então foi
excluída, não pode ser desselada ou não contém uma chave de API resolve para *nenhuma*
chave, porque *de quem é a chave que paga* nunca deve decidir *se a linha da coleção pode
ser lida*. O cliente de embedding então recusa o índice ou a busca com uma
mensagem informando a coleção, seu provedor e qual daqueles aconteceu — não
há chave de toda a implantação para recorrer, de modo que a recusa nunca aconselha uma
variável.

Essa degradação é anunciada em vez de presumida. A resolução carrega de qual
das cinco fontes ela veio, e a ingestão escreve cada uma degradada no
log do worker, incluindo uma coleção que simplesmente não referencia nenhuma chave. Antes da
issue #306, o worker de ingestão era o único chamador que nunca perguntava ao resolvedor,
de modo que cada documento enviado era incorporado com o modelo da implantação e uma
chave de toda a implantação, qualquer que fosse a escolha de sua coleção; essa chave se foi.

### Armazenamento vetorial { #vector-storage }
Vetores são armazenados em **pgvector** usando o banco de dados PostgreSQL existente.
Nenhum serviço adicional necessário.

**Uma tabela por coleção, criada em tempo de execução.**

O armazenamento executa `CREATE TABLE IF NOT EXISTS rag_<collection>` na primeira vez que uma
coleção é escrita, de modo que essas tabelas existem no banco de dados e em nada mais.
Nenhum modelo as declara e nenhuma migração as cria, porque uma implantação contém tantas
quantas alguém fez bases de conhecimento.

O Alembic não é dono delas, e `alembic/env.py` diz isso por `include_name`.
Sem isso, `make db-check` lia cada uma como uma tabela que os modelos haviam removido, e
falhava em qualquer banco de dados que já tivesse ingerido um documento.

O predicado fica em `app/db/vector_tables.py`, e é mais estreito que o prefixo
de propósito: `rag_documents` *é* uma tabela de modelo, e excluí-la teria desligado
a trava para a única tabela pela qual a ingestão escreve.

O armazenamento responde à mesma pergunta com o mesmo predicado: `list_collections`,
que é o que `rag-collections` imprime, informa uma tabela `rag_` apenas quando nenhum modelo
a declara. Corresponder apenas ao prefixo fazia ele informar `rag_documents` como uma
coleção chamada `documents` — uma que ninguém criou, cuja "contagem de vetores" era o
número de documentos ingeridos, e que qualquer chamador poderia então pedir para buscar.

#### Como uma coleção pode ser chamada { #what-a-collection-may-be-called }

Um nome de coleção é uma string que um chamador escolhe e da qual o armazenamento constrói identificadores,
de modo que **uma função decide se ele é utilizável** —
`validate_collection_name` em `app/db/vector_tables.py`. Quatro recusas, cada uma um 400:

| Recusado | Porque |
|---|---|
| Não é um identificador simples — `foo-bar`, `2024_reports`, qualquer coisa com um espaço ou uma aspa | O armazenamento interpola o nome em DDL sem aspas. Um dígito inicial apenas *parece* seguro: o prefixo `rag_` fornece a letra que falta ao nome. |
| Qualquer maiúscula — `Handbook` | O Postgres dobra um identificador sem aspas, de modo que `Handbook` e `handbook` são uma tabela. Nada acima do banco de dados pode ver isso: nomes são comparados como strings inteiras em todo outro lugar, de modo que os dois são duas linhas que a plataforma acredita serem duas coleções. Recusado em vez de convertido para minúsculas — armazenar um nome que o chamador não digitou é exatamente a reinterpretação que esta regra existe para evitar. |
| Mais longo que 45 caracteres | O Postgres mantém 63 bytes de um identificador e trunca o resto silenciosamente. `rag_<name>` cabe em 59, mas `rag_<name>_embedding_idx` não, e o limite é o identificador mais longo — não o mais curto. |
| `all` | Reservado. |
| Uma tabela que os modelos detêm — `documents` | Veja abaixo. |

Duas destas são a mesma falha atingida de forma diferente, e ambas valem uma
frase. O **limite de comprimento** é aquele que parece pedantismo e não é.

Duas coleções que concordam até o ponto de truncamento são **um objeto**:

- **Uma tabela**, se o nome era longo demais — de modo que o `DROP` de qualquer organização destrói
  os vetores da outra, e cada busca cruza entre elas.
- **Um índice**, se apenas o nome do índice era, o que é mais silencioso:
  `CREATE INDEX IF NOT EXISTS` encontra o índice da primeira coleção já lá e
  não constrói nada, deixando a segunda sem índice na largura em que a primeira foi construída.

Nada acima do banco de dados pode ver nenhum dos dois, porque um nome de coleção é comparado como
uma string inteira em todo outro lugar.

O que também é por que **maiúsculas/minúsculas** importam: uma grafia é um caminho mais curto para a mesma tabela compartilhada,
e recusar maiúsculas fecha um segundo com ele. `_collection_exists`
comparava `rag_Handbook` com `information_schema.tables`, que armazena o nome recolhido,
de modo que nunca correspondia e `search`, `get_documents` e `get_document_chunks`
respondiam **vazio** para qualquer coleção com uma maiúscula nela.

Esse caminho se foi em vez de ser corrigido: tal nome agora é recusado onde o nome da tabela
é construído, antes que qualquer coisa possa perguntar.

**Uma coleção não pode ser nomeada como uma tabela que os modelos detêm**, que é o
predicado de tabela em tempo de execução lido de uma terceira forma — perguntado a um nome antes de sua tabela existir.
Recusado tanto na API quanto no próprio armazenamento, porque `rag-drop <name>` acessa
o armazenamento sem rota no meio. O nome que tornou isso necessário é
`documents`: prefixado, ele *é* a tabela de rastreamento, de modo que remover tal coleção
mirava `DROP TABLE IF EXISTS` no histórico de ingestão de todas as organizações. A recusa
é derivada em vez de listada, de modo que uma tabela de modelo prefixada com `rag_` adicionada depois é
coberta, e uma coleção chamada `documents_archive` — que uma exclusão literal
teria levado com ela — não é afetada.

**E o nome tem de estar livre.**

O namespace vetorial é global à implantação: duas bases de conhecimento que detêm um nome de coleção
compartilham uma tabela. De modo que um nome já detido fora do alcance do chamador é recusado
com um 409 — `CollectionAccessService.claim`, que `POST /kb` e
`POST /rag/collections/{name}` chamam.

Apenas um deles costumava chamar. `POST /kb` escrevia qualquer `collection_name` que lhe fosse enviado, de modo que
um membro com `collections:edit` podia mirar uma base de conhecimento na tabela vetorial de outra organização
e então lê-la e escrevê-la por cada trava depois — porque uma
coleção resolve por qualquer base de conhecimento que o chamador *pode* ler, e agora
uma delas é dele.

Um nome que um chamador não fornece é derivado do nome de exibição mais seis caracteres hexadecimais aleatórios,
e é reivindicado no mesmo caminho em vez de confiado por ser aleatório.

**Nem um nome que contém conteúdo que nenhuma base detém.** `rag-ingest` escreve linhas de rastreamento e
uma tabela `rag_<name>` sem base de conhecimento e sem organização. De modo que `claim` recusa um
nome que nenhuma base detém enquanto ele tem linhas não arquivadas descrevendo trechos de qualquer tenant além da
organização do chamador, ou uma tabela vetorial com tais trechos. Um membro com
`collections:edit` costumava poder criar uma base na coleção de um operador e
excluí-la, removendo os trechos do operador com ela
([#2747](https://github.com/vstorm-co/agenticos/issues/2747)). Um nome que uma base detém
não é verificado: o chamador pode escrever em todos os detentores, e poderia excluir ou limpar todos eles
de qualquer forma. Um administrador do aplicativo pode adotar tal nome; uma linha com falha sem id vetorial não descreve
nenhum trecho e não o detém. Um `rag-ingest` morto no meio do arquivo deixa uma linha `processing`
que detém o nome até um administrador do aplicativo adotá-lo ou executar `rag-drop <name>`.

Conteúdo que chega *depois* que uma base reivindica o nome não pode ser recusado aqui, de modo que a
desmontagem o poupa em vez disso: a tabela do último detentor permanece enquanto contém um trecho não arquivado
que a base não leva, como descrito em excluir uma base abaixo.

**E um nome no meio da desmontagem também não está livre.** Remover uma coleção remove suas
linhas de base de conhecimento na solicitação, mas remove a tabela vetorial física `rag_<name>`
apenas *depois* que a solicitação faz commit, entregue a um worker durável — de modo que um rollback mantém
a tabela ao lado das linhas que restaura, e um processo que morre no meio da limpeza não a
deixa órfã. Entre esse commit e a remoção, o nome não tem linha, mas sua tabela ainda
contém os trechos do tenant antigo, de modo que `claim` também recusa um nome reservado em
`collection_teardowns` — uma linha com commit *com* a exclusão e limpa assim que a tabela
se foi. Sem isso, uma reivindicação nessa janela faria `CREATE TABLE IF NOT EXISTS`
adotar a tabela persistente e ler dados de outro tenant (#1362). Um **upload** para um
nome reservado é recusado pelos mesmos motivos: `RAGDocumentService.dispatch_upload`
verifica a reserva antes de criar a coleção, de modo que uma ingestão inserida na
janela não pode recriar a tabela que a remoção está prestes a destruir e perder seus próprios trechos
para ela (#1364). Os caminhos de ingestão do **worker** — uma sincronização, uma nova tentativa — também a verificam, na
trava `still_wanted` logo antes da escrita vetorial, de modo que uma sincronização para um padrão limpo
(cuja linha a limpeza mantém) para em vez de repovoar uma tabela sendo removida
(#1382). Ambos são verificações de reserva de melhor esforço em vez de serialização com trava mantida.
Uma escrita arquivada sob uma base depende delas e de suas travas de base e linha, e fechar a
última janela estreita é deixado para #1382. Uma escrita de trecho sem base mantém a trava de desmontagem
durante seu commit, como descrito na desmontagem do último detentor abaixo.

Uma reserva cuja remoção nunca rodou — perdida em uma falha entre o commit e o
despacho, ou em uma remoção que falha de vez — bloquearia seu nome para sempre, já que
nada mais a tenta novamente. Uma **varredura horária** (`teardown-reservation-sweep`) recolhe
essas: para qualquer reserva com mais de uma hora, ela tenta novamente a remoção e libera o
nome, de modo que um nome não é perdido de vez porque uma execução do worker foi (#1364).

**Uma base padrão é limpa, não excluída.** Remover uma coleção padrão mantém sua
linha de base de conhecimento — a organização mantém um padrão utilizável — mas sua tabela vetorial é removida
da mesma forma, de modo que os documentos excluídos com ela param de ser pesquisáveis em vez de
permanecer em uma tabela que nada lista (#1361). Uma busca lê a tabela ausente como vazia
e o próximo upload a recria. A tabela é poupada apenas quando uma base irmã ainda
detém o mesmo nome, já que o namespace vetorial não é único por tenant e removê-la
levaria seus trechos também (#913). Então apenas as próprias linhas de documento e
arquivos da base removida vão, e seus trechos são removidos da tabela mantida, como para uma base excluída abaixo.
Linhas de documento não arquivadas da organização da base (uploads de antes de os documentos
registrarem sua base) também vão, com seus arquivos e trechos, a menos que outra base dessa
organização detenha o nome e ainda as liste. Uma remoção costumava excluir cada
linha de documento sob o nome, incluindo a de outra organização (#2560).

`rag-drop <name>` passa pela mesma desmontagem. Ele costumava remover a tabela vetorial
diretamente, sem verificação de referência, trava ou reserva, e deixava as linhas de documento
para trás, de modo que podia destruir uma tabela que outra base ainda usava. Agora ele limpa a única
base que detém o nome, ou remove um nome que nenhuma base detém (um que `rag-ingest` preencheu) com
suas linhas de documento. Quando várias bases detêm o nome, ele recusa e lista seus ids;
`--knowledge-base <id>` informa a que limpar, e a tabela permanece para as outras.
Um worker remove a tabela e remove os arquivos depois que o comando faz commit (#2560).

A tabela do último detentor vai qualquer que seja seu conteúdo: o operador pediu a remoção, e
detém o conteúdo que uma exclusão pelo console pouparia (#2747).

`documents` também era a coleção **padrão**, de modo que o início rápido da CLI costumava mirar
a tabela de rastreamento; o padrão agora é `default`. Uma base de conhecimento criada com
o nome antigo antes disso ainda existe e ainda é excluível, mas nada
pode ser ingerido nela — exclua-a e crie uma com outro nome. Nada é
perdido ao fazer isso: uma ingestão nessa coleção nunca teve sucesso, porque
construir o índice vetorial em uma tabela sem coluna `embedding` falha.

Excluir uma base desanexa e desativa exatamente as fontes de sincronização que a registram, quem quer que
mais detenha o nome. Elas mantêm sua configuração de conector, mas exigem uma reatribuição e reativação explícitas
antes de sincronizar novamente; outra base com o mesmo nome não
as herda. Limpar uma base padrão também desanexa e desativa suas fontes: sua
linha permanece, mas uma fonte deixada nela sincronizaria o conteúdo removido de volta. A ingestão pela CLI
recusa um nome reservado para uma remoção enfileirada até a limpeza liberá-lo.

### Quem pode ter acesso a uma coleção { #who-may-reach-a-collection }

Coleções não são globais, e ninguém dentro de uma organização é um "administrador" para
este fim — não há papéis em uma rota aqui, apenas permissões
([permissões](permissions.md)).

Uma coleção tem dois nomes. Um é a tabela vetorial onde os trechos vivem, que é uma
string que qualquer chamador pode digitar em uma URL; o outro é a linha `knowledge_bases` que
a detém, e apenas essa linha conhece uma organização. **A linha é a autoridade**: cada
rota `/rag` e `/kb` resolve o nome por ela, em
`app/services/collection_access.py`, antes de tocar um vetor, um documento ou uma fonte de sincronização.
A listagem e as rotas por recurso leem a regra desse único lugar,
porque eram duas cópias dela — `/rag/collections` filtrando por organização enquanto
`/rag/collections/{name}/info` não — que uma vez permitiu a um tenant ler a de outro.

Três escopos na linha, e nenhum quarto:

| Escopo | Pode ler | Pode escrever |
|---|---|---|
| `personal` | seu proprietário | seu proprietário, enquanto membro da organização em que foi feita |
| `org` | `collections:view` acessando a linha | `collections:edit` acessando a linha |
| `app` | qualquer pessoa na implantação | o superadministrador da implantação (`is_app_admin`) |

Uma base de escopo do aplicativo não pertence a nenhuma organização, e o esquema a mantém assim: seu
`organization_id` está sempre vazio. De modo que um agente não pode vinculá-la — publicar a recusa
como recusa qualquer coleção fora da organização do publicador — enquanto um
nó de busca de Conhecimento de um fluxo de trabalho, que pergunta apenas quem pode lê-la, pode buscá-la.

"Acessando a linha" é `resolve_access`, a mesma decisão que cada recurso compartilhável
toma: o escopo do chamador para aquela permissão, ampliado por qualquer concessão explícita naquela
única coleção. Uma concessão amplia o que um papel permite e nunca o estreita, de modo que **um Viewer (leitor)
que detém uma concessão explícita `edit` pode gerenciar essa coleção** — o caso que uma trava de papel
recusaria antes mesmo de olhar. É por isso que as rotas por recurso não carregam nenhum
`require(...)` e entregam a decisão ao serviço em vez disso.

O que isso compra, por operação:

| | |
|---|---|
| Busca — `POST /rag/search`, e a ferramenta de recuperação do agente | `collections:view`. Cada coleção nomeada é resolvida antes de o primeiro vetor ser lido, e uma a que o chamador não pode ter acesso recusa **toda** a busca em vez de ser silenciosamente removida dela |
| Leitura — listar coleções e documentos, estatísticas da coleção, texto analisado ou arquivo original de um documento, logs de sincronização e ingestão | `collections:view`, e cada resposta contém apenas as coleções a que aquele chamador pode ter acesso |
| Criação — uma nova coleção ou base de conhecimento | `collections:create` |
| Escrita — remover uma coleção, enviar, ingerir, tentar novamente, excluir um documento, configurar ou cancelar uma fonte de sincronização | `collections:edit` |
| `POST /rag/sync/local` | A única exceção, e ela mantém `is_app_admin`: seu `path` referencia um diretório no **servidor** em vez de qualquer coisa que um tenant detém, de modo que abri-la para `collections:edit` entregaria a cada membro uma leitura de arquivos arbitrários do servidor, ingeridos em uma coleção que eles podem então buscar |

Uma recusa é informada como **"Collection not found"**, com a mesma mensagem e detalhes
que uma coleção ausente produz. Qualquer outra coisa transforma a API em um oráculo: esses nomes
são derivados do que as pessoas chamam suas bases de conhecimento, de modo que confirmar que
`acme_handbook_d1fac1` existe em algum lugar já é informação.

**Dentro de uma coleção não há isolamento por documento.** O acesso é decidido na
coleção, de modo que ter acesso a ela dá acesso a cada documento nela — que é a coisa a pesar
ao decidir o que ingerir onde.

A busca identifica trechos por documento, página e número do trecho. Resultados repetidos para
o mesmo trecho são combinados, com no máximo um voto de fusão por lista classificada.

Trechos mais antigos sem metadados de página mantêm sua numeração local ao documento. Quando
o número do trecho está ausente, o texto fornece uma alternativa de contingência (fallback) dentro do
documento e página conhecidos. Documentos existentes não precisam de reingestão.

### Estreitando uma busca { #narrowing-a-search }

`POST /rag/search` e a ferramenta de recuperação do agente recebem um objeto `filters` ao lado da
consulta. Quatro dimensões, todas carimbadas em cada trecho na ingestão:

| Campo | É |
|---|---|
| `source` | De onde o documento veio — o upload, um conector de sincronização — de um vocabulário fixo |
| `document_type` | O tipo de arquivo analisado, derivado na ingestão em vez de fornecido |
| `organizational_unit` | A única dimensão fornecida pelo autor, dependente do corpus |
| `date_from` / `date_to` | Um intervalo inclusivo sobre a própria data do documento |

**OU dentro de um campo, E entre eles.** `source: ["upload", "google_drive"]` corresponde a
qualquer um; adicionar `document_type: ["pdf"]` estreita para PDFs entre esses dois. Um trecho que
não carrega valor para uma dimensão sendo filtrada **falha de forma segura (fail-closed)** — ele é excluído
em vez de admitido, de modo que um filtro nunca amplia o que a consulta já acessou. Uma
lista vazia é recusada com 422 em vez de lida como "corresponder a tudo", que é a
mesma regra de recusa sobre silêncio que o resto desta página segue.

**Um filtro não pode ter acesso a outro tenant.** A restrição de tenant é construída a partir da
própria coleção resolvida do chamador, nunca do corpo da solicitação — não há campo em
que nomear um — e ela é combinada com E na consulta antes de o top-k ser computado, de modo que um
filtro seletivo não pode revelar uma linha de fora do escopo. Uma coleção de escopo do aplicativo,
de toda a implantação, é correspondida por *não ter tenant carimbado* em vez de por uma
igualdade que cada organização falharia, que é o que permite a todos ler a base compartilhada
sem ninguém ler a dos outros.

**Um filtro também não pode ter acesso a outra base de conhecimento com o mesmo nome.** O tenant
sozinho não distingue cada par: uma base de escopo do aplicativo e uma base pessoal fora de
qualquer organização ambas não têm nenhum, e a base de uma organização e a base pessoal de um membro
nela ambas têm a organização. De modo que cada trecho também registra a base de conhecimento para a qual
foi ingerido, e a busca, a contagem de vetores, a consulta de substituição e a exclusão leem
apenas os próprios trechos de uma base; excluir um documento também remove seus próprios trechos que
não registram nenhuma base. Um trecho escrito antes de os trechos registrarem sua base, e não arquivado
pela atualização, corresponde por seu tenant como antes — exceto para uma base pessoal
fora de qualquer organização, cuja busca e contagem não tomam nenhum desses
([#2537](https://github.com/vstorm-co/agenticos/issues/2537)).

Excluir uma base de conhecimento cujo nome de coleção outra base ainda detém mantém a
tabela compartilhada, e o job de limpeza enfileirado com a exclusão remove os trechos arquivados sob
a base excluída. Uma purga de organização e uma exclusão de conta fazem o mesmo para as
bases que removem, e o mesmo faz remover uma coleção (`DELETE /rag/collections/{name}`),
que também exclui apenas as linhas de documento dessa base; para um padrão mantido, ele remove
apenas os trechos dos documentos que excluiu, de modo que um upload feito depois da remoção mantém
os seus, e um trecho sem linha de documento permanece
([#2560](https://github.com/vstorm-co/agenticos/issues/2560)).

Excluir uma base de conhecimento (`DELETE /kb/{id}`) enquanto outra base detém seu nome também
exclui as linhas de documento não arquivadas de sua organização, com seus arquivos e trechos,
a menos que outra base dessa organização detenha o nome e ainda as liste — a
mesma regra que uma remoção de coleção ([#2560](https://github.com/vstorm-co/agenticos/issues/2560)). Caso contrário, trechos não arquivados permanecem, correspondidos por
seu tenant, e linhas de documento não arquivadas permanecem listadas sob as bases de seu tenant
([#2537](https://github.com/vstorm-co/agenticos/issues/2537)).

Quando nenhuma outra base detém o nome, ambas as rotas e `rag-drop` excluem as mesmas linhas,
com seus arquivos: as próprias linhas da base e as linhas não arquivadas de seu tenant. Isso é o
de sua organização para uma base de organização ou pessoal, as sem organização
(o que `rag-ingest` escreve) para uma base de escopo do aplicativo, e nenhuma para uma base pessoal
fora de uma organização.

Ambas as rotas então mantêm a tabela se ela contém um trecho não arquivado que a base não leva:
um `rag-ingest` de um operador ou sincronização CLI para o nome detido, ou o de outro tenant. Uma
reivindicação não pode recusar conteúdo que chega depois dela, e o chamador não tem autoridade
sobre ele. Apenas os trechos que a base leva são purgados, e as outras linhas sob o nome
permanecem como estão.

A menos que a base seja um padrão, que permanece no nome, o nome é deixado como `rag-ingest`
o deixa: nenhuma base o detém, `rag-drop <name>` o remove, e `claim` o recusa para
todos exceto um administrador do aplicativo e uma organização cujos trechos são tudo que resta
([#2747](https://github.com/vstorm-co/agenticos/issues/2747)).

Uma escrita de trecho sem base detém o nome até fazer commit, de modo que a tabela só é perguntada
depois que qualquer escrita assim já em execução terminou. Uma escrita que chega ao nome enquanto
ele está reservado é recusada, e o arquivo tem de ser ingerido novamente. O job de limpeza remove
apenas um nome reservado, de modo que uma reexecução do job deixa uma escrita feita depois de sua primeira remoção.

Um documento grande pode deter o nome por vários segundos. Uma criação no nome
(`POST /kb`, `POST /rag/collections/{name}`) espera um segundo e então responde
409 com um pedido para tentar novamente, porque cada solicitação em espera ocupa uma conexão de banco de dados
e muitas delas recusam todas as outras solicitações. Uma exclusão espera a
escrita terminar.

Uma base pessoal fora de uma organização não leva nenhum trecho não arquivado, embora um trecho que suas próprias
linhas referenciam vá com ela. Um trecho legado sem base, sem organização e sem linha de rastreamento
tem propriedade desconhecida. Ele mantém a tabela, mas **não é legível por uma
base de escopo do aplicativo**, mesmo depois que um administrador do aplicativo reivindica o nome ([#2773](https://github.com/vstorm-co/agenticos/issues/2773)).

Uma base de escopo do aplicativo leva trechos não arquivados globais e linhas de rastreamento apenas quando seu
`writer_kind` é `operator`. Novas escritas de `rag-ingest` e sincronização CLI registram essa origem;
ingestões da plataforma registram `document`, que sobrevive à exclusão de um usuário ou base.
A migração `0300_unfiled_writer_provenance.py` trata tags de origem antigas como não confiáveis,
retém propriedade certa de documento e coloca em quarentena tudo ambíguo como
`legacy_unknown`. Leituras não arquivadas de escopo de organização mantêm sua restrição de tenant.

**Ação de atualização:** audite uma coleção retida a partir do shell do servidor. O comando
usa apenas o banco de dados e imprime contagens agregadas, nunca conteúdo de documento:

```bash
uv run agenticos cmd rag-unfiled-provenance <name>
```

Apenas depois de inspecionar a fonte e confirmar que seus dados não arquivados globais desconhecidos
são uma importação de operador destinada a todas as organizações, execute:

```bash
uv run agenticos cmd rag-unfiled-provenance <name> --confirm-operator
```

Isso exige uma confirmação interativa (`--yes` a fornece para automação).
A atualização é atômica e repetível, e pula trechos ou linhas com propriedade de documento conhecida.
Mantenha dados incertos em quarentena; reingira-os em sua base autorizada,
ou use o procedimento existente do operador `rag-drop <name>` quando eles devem ser removidos.
Reivindicar o nome no console nunca confirma a origem de seus dados.

Caso contrário, e sempre para `rag-drop`, o job de limpeza remove a tabela. Linhas não arquivadas de outro
tenant sob o nome permanecem, com seus arquivos, porque o chamador não tem autoridade
sobre elas. Nada está atrás delas assim que a tabela se foi, de modo que elas são
marcadas como com falha: a próxima base desse tenant no nome as lista como com falha, um
documento enviado tem de ser enviado novamente, e uma sincronização indexa um documento sincronizado
novamente.

Antes, `DELETE /kb/{id}` deixava as linhas não arquivadas do tenant atrás da tabela removida,
ainda listadas como indexadas, e a remoção da coleção excluía cada linha sob o nome,
qualquer que fosse o tenant a que pertencesse ([#2568](https://github.com/vstorm-co/agenticos/issues/2568)).

Um upload ou uma sincronização ainda indexando um arquivo para a base quando ela é excluída não deixa
nenhum trecho para trás. A escrita toma uma trava na linha da base que conflita com a
da exclusão, na transação que insere os trechos: uma escrita que vem em segundo encontra a base ausente, não escreve
nada e falha na etapa de índice, e uma escrita que vem primeiro faz commit antes
da exclusão, cuja limpeza então remove seus trechos
([#2561](https://github.com/vstorm-co/agenticos/issues/2561)).

Um único documento excluído enquanto ainda está indexando também não deixa nenhum trecho para trás.
Sua linha não tem id de documento vetorial até a ingestão registrar um, de modo que a
exclusão pode não ter nada para remover; o worker que encontra a linha ausente quando
registra o resultado enfileira um job, na mesma transação, que remove os
trechos que acabou de escrever e é repetido se a remoção falhar. Uma exclusão que descobre o id recém-registrado enfileira a mesma remoção durável
a partir do id que sua linha excluída detém
([#2565](https://github.com/vstorm-co/agenticos/issues/2565)).

Uma sincronização local enfileirada para uma base excluída antes de rodar termina com um erro e não escreve
nada
([#2561](https://github.com/vstorm-co/agenticos/issues/2561)).

Um agente busca as bases de conhecimento às quais está vinculado sob seus próprios escopos, não
resolvendo seus nomes novamente. Um agente vinculado a duas bases que compartilham um nome
busca seu escopo combinado, excluindo outras bases com o mesmo nome.

Um agente vincula apenas bases de sua própria organização: as bases da organização
e bases pessoais feitas nela. Publicar recusa uma base de escopo do aplicativo, e uma
base pessoal que seu proprietário fez em outra organização. A lista de bases de conhecimento
ainda mostra essas ao proprietário, porque o proprietário pode lê-las. O seletor de coleções do agente
e o de um especialista não as oferecem. Uma que um agente já
lista permanece marcada e assinalada para que possa ser removida. A etapa de busca de Conhecimento de um fluxo de trabalho
lê cada base que o chamador pode ler e ainda oferece todas.

Uma base pessoal mantém a organização em que foi feita, e faz embedding na chave dessa
organização. Assim que seu proprietário deixa essa organização, ele ainda pode lê-la,
mas não pode enviar para ela ou excluir dela, e nada mais faz embedding nela:
um upload enfileirado ou uma sincronização para ela para sem uma chave.

**`GET /rag/collections/{name}/filter-values`** responde com os valores de `organizational_unit`
realmente presentes na coleção, sob esse mesmo escopo. Ele existe porque
essa dimensão é o que quer que os autores escreveram: adivinhar um valor retorna silenciosamente vazio,
o que parece "nada sobre este assunto" em vez de "nenhuma unidade assim".

### Edições de um documento { #editions-of-one-document }

Uma base de conhecimento frequentemente mantém cada edição de um documento, cada uma como um arquivo próprio. Quais arquivos pertencem juntos, e em que ordem, é armazenado: um nome de arquivo não pode decidir isso, porque as pessoas salvam `doc_1` e depois `doc_1_final`. Alguém com acesso de escrita à base agrupa os arquivos, dá a cada um um rótulo e um lugar, e referencia o documento.

- Um grupo contém arquivos de uma base, como quer que sejam chamados, e um arquivo está em no máximo um grupo. Um arquivo arquivado sob nenhuma base não pode ser agrupado.
- Arquivos podem compartilhar um lugar, como um PDF e um DOCX ou dois idiomas. Todos eles são buscados, exceto **duplicatas**: um arquivo marcado `is_duplicate` repete outro em seu lugar e é buscado apenas se nenhum outro ali puder ser. O mesmo arquivo adicionado duas vezes não precisa de marca, apenas sua cópia posterior é buscada.
- A edição **atual** é a última na ordem que tem texto pesquisável. Até um novo arquivo ser indexado, a anterior permanece atual.
- Um grupo com um arquivo restante permanece. Um documento que é desfeito deixa seus arquivos irem, e um padrão de nome não os agrupa novamente.

**Uma busca lê apenas a edição atual.** As edições mais antigas de um documento agrupado são deixadas de fora na própria consulta, antes de as melhores passagens serem escolhidas, de modo que não ocupam lugar nos resultados. Isso vale para a ferramenta do agente, `POST /rag/search` e a etapa de busca de Conhecimento de um fluxo de trabalho igualmente. Um arquivo em nenhum grupo é sempre buscado, de modo que uma base sem grupos responde como antes.

A edição atual é escolhida antes dos outros filtros: um intervalo de datas em que apenas uma edição mais antiga cai não encontra nada, não texto desatualizado. `filters.parent_doc_id` referencia um documento armazenado e o lê, qualquer que seja sua edição. O comando do operador `rag-search` lê cada edição.

**`document` e `edition` buscam um documento.** A ferramenta do agente, `POST /rag/search` e a etapa de busca de Conhecimento recebem ambos. `document` é o nome de um documento, o nome de um arquivo ou parte de qualquer um; maiúsculas/minúsculas, espaços, `-` e `_` não importam. Sozinho ele lê a edição atual, e `edition` escolhe outra por seu rótulo. Um nome que se encaixa em vários documentos ou nenhum nunca é adivinhado: a API responde 400 com os nomes que funcionam em `details.names`. `document` não pode ser combinado com `filters.parent_doc_id`.

`older_editions` na resposta referencia os documentos entre os resultados cujas edições mais antigas foram deixadas de fora, no máximo cinco com dez edições cada. Cada resultado também tem seu próprio `older_editions`, com o `document` e `editions` para pedir em seguida. Uma busca retorna até 50 passagens (`limit`), tantas quantas um agente pode ser configurado para.

`GET /kb/{id}/editions` lista os documentos com seus arquivos, e os arquivos indexados sobre os quais ninguém decidiu. **Nada é salvo sem uma prévia**: `POST /kb/{id}/editions/preview` mostra quais arquivos são buscados antes e depois, com notas sobre o que parece estranho, e retorna um `preview_token`. `POST /kb/{id}/editions` recebe a mesma alteração com esse token dentro de 30 minutos. Se um arquivo ou documento na prévia mudou desde então, ele responde 409 com o código `GROUPING_CHANGED`. Arquivos que chegaram desde então não bloqueiam o salvamento.

**Uma nova cópia mantém o lugar daquela que substitui.** Isso é um arquivo sincronizado novamente do mesmo endereço, ou um upload com `replace` sob o mesmo nome de arquivo. Um arquivo renomeado em sua fonte mantém seu lugar onde a fonte tem ids estáveis, como Google Drive e Dropbox. No S3 e em uma pasta local, um arquivo renomeado é um novo arquivo, em nenhum grupo até alguém adicioná-lo. O mesmo vale para um upload sem `replace`.

Um pacote de solução carrega os grupos com os documentos da base. Cada salvamento é registrado no registro de auditoria.

**No console**, estas são **versões**, na aba **Documentos** de uma base de conhecimento. Selecione arquivos e escolha **Estas são versões de um documento**, ou abra o menu de um arquivo e escolha **Adicionar a um documento**. A versão mais nova está no topo. Mova arquivos para cima ou para baixo e verifique os rótulos. Marque dois ou mais para escolher **Marcar como duplicatas** ou **Mesma versão, buscar ambas**. Cada edição é verificada por si só, e então **Salvar** está ligado. A tabela mostra a versão de cada arquivo, se é a atual, e de qual documento. O filtro acima dela mostra apenas versões atuais, apenas mais antigas ou arquivos que não estão agrupados. **Editar versões** e **Não é uma versão deste documento** no menu de um arquivo corrigem um agrupamento. Um arquivo que não é versão de nada ainda pode ser agrupado à mão depois.

Na aba **Busca**, um resultado diz quantas versões mais antigas seu documento tem. Escolha uma para fazer a mesma pergunta lá: esta é a busca que um agente faz com `document` e `edition`. **Passagens** define quantos resultados voltam, 5 no início como para um agente.

**Desligue para uma base** com **Versões de documentos** em suas configurações, ou `editions_enabled` em `PATCH /kb/{id}`. Está ligado por padrão. Desligado, uma busca lê cada arquivo, nenhum padrão agrupa nada, e os controles ficam ocultos. Os grupos são mantidos e contam novamente assim que estiver ligado. Arquivos que chegaram entretanto não são agrupados por si mesmos.

#### Agrupar por um padrão de nome { #group-by-a-name-pattern }

Alguém que sabe como os arquivos de uma base são nomeados pode deixar padrões de nome fazerem o agrupamento. A prévia e o salvamento são as mesmas duas chamadas, com todos os `patterns` da base no corpo, no máximo 20. Um arquivo é lido pelo primeiro padrão em que se encaixa:

```json
{"patterns": [
  {"template": "{name} rev {version}", "order": "letters", "automatic": true},
  {"kind": "regex", "template": "(?P<name>.+) v(?P<version>[\\d.]+).*", "order": "numbers"}
]}
```

| Parte | Significado |
|---|---|
| `{name}`, `{number}` | Qual documento é. Pelo menos um é obrigatório; `{number}` são dígitos |
| `{any}` | Qualquer texto, que pode diferir entre edições |
| `{version}` | Obrigatório. `order` diz o que é: `letters` (Z antes de AA), `numbers` (1.9 antes de 1.10) ou `dates` (2026, 2026-03, 2026-03-31, 31.03.2026) |
| Todo o resto | Correspondido como escrito, em qualquer maiúscula/minúscula. A terminação do arquivo é ignorada |

Para nomes que um padrão simples não pode descrever, defina `kind` como `regex` (**Expressão regular** no console, onde padrões simples são chamados **Predefinido**). Nomeie os grupos `name` ou `number`, e `version`. A expressão tem de corresponder ao nome inteiro do arquivo sem sua terminação, em qualquer maiúscula/minúscula, e `version` tem de ser do tipo que `order` diz. Uma expressão que leva tempo demais, ou repete suas partes com muita frequência, é recusada.

A prévia adiciona cada arquivo indexado que se encaixa e sobre o qual ninguém decidiu. O que uma pessoa altera ou remove ali é salvo como sua decisão, e **um padrão nunca altera o que uma pessoa decidiu**. Alterar ou remover padrões deixa os documentos que eles fizeram. Dois padrões nunca compartilham um documento.

Com `automatic` ligado, cada novo arquivo que se encaixa é agrupado assim que é indexado. Ele se junta ao documento que tem um arquivo com o mesmo nome ou número, ou inicia um. Uma edição mais antiga que chega tarde vai para seu lugar na ordem e não se torna atual.

Um arquivo **aguarda uma decisão**, e é buscado entretanto, quando seu nome não se encaixa, quando dois documentos correspondem, quando o nome de seu documento está tomado, ou quando seu lugar não está claro. Esse é o caso depois de um arquivo como "B final", ou em uma ordem que alguém alterou.

!!! warning "Deixe desligado para pastas em que pessoas de fora podem escrever"

    Um arquivo cujo nome se encaixa se torna a edição atual assim que é indexado. Cada colocação automática está no registro de auditoria com os arquivos que pararam de ser buscados, e pode ser desfeita em uma etapa.

Um arquivo que o padrão colocou é colocado novamente quando é renomeado em uma fonte com ids estáveis, ou liberado quando o novo nome não se encaixa mais. Um pacote de solução carrega os grupos, mas não os padrões.

### De onde vem a unidade organizacional { #where-the-organizational-unit-comes-from }

Dois escritores, e nada mais a define. Uma **fonte de sincronização** carrega um padrão que cada
documento que ela traz herda — uma pasta compartilhada é de um departamento, e ninguém rotula
mil arquivos sincronizados um de cada vez. Um **upload** referencia uma para aquele arquivo, no
corpo multipart ao lado de `ingestion`, e ela é registrada na própria linha do documento em vez de
passada ao worker, de modo que uma execução enfileirada antes de o campo existir ainda se vincula. O
console oferece ambos: um campo na última etapa do assistente de sincronização, e um em *Como os próximos
uploads são lidos e arquivados*, que se aplica a cada arquivo adicionado até ser limpo.

É texto livre de propósito. O vocabulário é o que quer que o corpus de uma implantação acabe
usando, e `filter-values` informa o que uma coleção realmente contém — uma lista fechada
teria de ser mantida antes que o primeiro documento pudesse ser arquivado sob qualquer coisa. Um
em branco não é um valor: ele é registrado como *nenhuma unidade*, de modo que a faceta nunca oferece uma chamada
`""`.

**Nada é preenchido retroativamente.** Um documento ingerido antes de sua fonte ou seu enviador nomear
uma unidade não carrega nenhuma, e nenhuma regra pode decidir a qual unidade ele deveria ter pertencido. Tal
documento é excluído por qualquer filtro na dimensão — trechos falham fechados — até ser
reingerido. Até [#1777](https://github.com/vstorm-co/agenticos/issues/1777)
nada escrevia o campo, de modo que o filtro não correspondia a nada e `filter-values`
respondia com uma lista vazia para cada coleção em cada implantação.

!!! warning "A antiga string `filter` está obsoleta"

    `POST /rag/search` costumava receber uma string `filter`, da qual apenas
    `parent_doc_id == "<id>"` era honrado — cada outra cláusula era removida
    sem uma palavra. Agora ela aceita essa única expressão e **recusa qualquer outra coisa
    com 400** em vez de ignorá-la. Use `filters` em vez disso; fornecer tanto a
    string quanto `filters.parent_doc_id` é um conflito, também 400.

### Rastreamento de documentos { #document-tracking }


Documentos ingeridos são rastreados no banco de dados SQL pelo modelo `RAGDocument`:

| Campo | Descrição |
|-------|-------------|
| `collection_name` | Coleção de destino |
| `filename` | Nome original do arquivo |
| `filesize` | Tamanho do arquivo em bytes |
| `filetype` | Extensão do arquivo (sem ponto) |
| `status` | `processing`, `done` ou `error` — os membros de `DocumentStatus`, e os únicos três valores que a coluna contém. A contagem *indexada* de uma coleção filtra em `done`; ela filtrava em um quarto valor que nada jamais escreveu até [#148](https://github.com/vstorm-co/agenticos/issues/148), de modo que cada base de conhecimento informava `indexed_count: 0`, não importando quantos documentos haviam terminado |
| `error_message` | O que falhou, se `status` for `error` — veja abaixo |
| `vector_document_id` | ID no armazenamento vetorial |
| `chunk_count` | Número de trechos criados. Registrado desde [#147](https://github.com/vstorm-co/agenticos/issues/147); um documento ingerido antes disso contém `0` e o cartão de sua coleção subinforma até ele ser reingerido |
| `storage_path` | Caminho para o arquivo original (para reingestão/download) |
| `organizational_unit` | A qual parte da organização este documento pertence — do upload, ou herdada da fonte de sincronização. `null` para um documento que ninguém arquivou |
| `created_at` | Horário de início da ingestão |
| `completed_at` | Horário de conclusão da ingestão |

**Uma substituição aposenta a linha que substituiu.** Cada caminho de ingestão — o upload,
a CLI, uma execução de sincronização — escreve uma *nova* linha de rastreamento, enquanto uma ingestão com
`replace=true` exclui o documento vetorial que ela substitui e insere um. De modo que a
linha mais antiga é deixada descrevendo vetores que ninguém detém: seu `chunk_count` continua sendo
somado aos totais da coleção, e sua visualização de conteúdo analisado não tem nada para
ler. Concluir uma ingestão, portanto, exclui as linhas de rastreamento que apontam para o
documento vetorial que ela substituiu, junto com suas cópias armazenadas do arquivo. Sem
isso, um diretório sincronizado à noite informava uma coleção crescendo por seu próprio tamanho
toda noite.

**Um documento sincronizado não mantém nenhum original, e diz isso.** O caminho de upload armazena uma
cópia sob `rag/{collection}` e uma sincronização não: os bytes de um arquivo sincronizado vivem no
sistema de onde ele veio, e espelhar cada um deles no disco desta implantação
para fazer um botão funcionar é um custo por corpus em vez de por falha. De modo que
`storage_path` está vazio para esses e `has_file` é falso, que é o que uma
superfície que oferece um download tem de ler. **Executar novamente a sincronização é a nova tentativa** —
desde [#990](https://github.com/vstorm-co/agenticos/issues/990) ela pula
tudo inalterado e busca novamente exatamente o que não tem documento, de modo que tentar novamente
quatro falhas de quarenta custa quatro transferências em vez de quarenta.

**Cada caminho abre a linha antes de o arquivo ser indexado.**

Escrita depois, uma linha cuja escrita falhou — uma falha momentânea do banco de dados, um nome mais longo que
a coluna — deixava o documento vetorial armazenado e não rastreado. A próxima execução `new_only`
então correspondia a seu hash e *pulava* o arquivo antes de chegar à escrita, de modo que ele permanecia
pesquisável, invisível e inexcluível para sempre.

O pior caso desta ordem é uma linha que diz `processing` ao lado de um documento que
terminou, que é visível e pode ser excluída.

A sincronização de conector parou de escrever depois em
[#992](https://github.com/vstorm-co/agenticos/issues/992), e a de diretório local
em [#997](https://github.com/vstorm-co/agenticos/issues/997) — que também deu a um
arquivo sincronizado localmente que falha ao analisar uma linha e um motivo. Ele não tinha nenhum dos dois, de modo que um
log de sincronização dizendo que quatro de quarenta falharam não nomeava nenhum deles.

**Uma linha sincronizada diz qual arquivo ela rastreia**, em `source_path`: `gdrive://<id>`,
`s3://bucket/key`, ou um caminho absoluto para uma sincronização local ou CLI. Isso é o que
aposenta uma tentativa anterior no *mesmo arquivo* — uma análise com falha não escreve vetores,
de modo que a aposentadoria de `complete_ingestion` não tem nada para corresponder e ambas as linhas costumavam
sobreviver, uma a mais por falha, cada uma contando para o `document_count` da coleção
([#996](https://github.com/vstorm-co/agenticos/issues/996)).

**Um upload não armazena nenhum endereço**, e assim não aposenta nada. Seu único nome é um
nome base, que não é um endereço: duas pessoas podem enviar `report.pdf`s diferentes
e, com `replace=false`, querer que ambos existam. Aposentar por esse nome excluiria
a linha com falha do primeiro — seu diagnóstico, sua nova tentativa e seu arquivo armazenado — para um
chamador que não pediu tal coisa. Um endereço `NULL` não corresponde a nenhuma comparação, que
é a resposta desejada em vez de uma para contornar, e é o que cada linha
escrita antes da coluna tem.

Quatro coisas decidem o que uma aposentadoria pode levar, e cada uma delas foi errada
primeiro:

- **Por endereço, nunca por nome de arquivo.** Essa é a colisão que
  [#990](https://github.com/vstorm-co/agenticos/issues/990) removeu no lado vetorial
  atingida da outra direção: `a/readme.md` e `b/readme.md` em um
  bucket compartilham um nome base, de modo que uma correspondência de nome exclui a linha do outro arquivo.
- **No escopo da nova linha, nunca por nome de coleção.** Um nome não é único, de modo que
  duas organizações, ou duas bases de uma, podem sincronizar o mesmo caminho para ele. Uma linha
  arquivada sob uma base aposenta apenas as linhas que essa base lista — as suas próprias e as não arquivadas de seu
  tenant — e uma linha não arquivada apenas as linhas não arquivadas de sua própria
  organização ([#2747](https://github.com/vstorm-co/agenticos/issues/2747)).
- **`ERROR`, não "não tem id vetorial".** Esses são conjuntos diferentes, e tratá-los
  como um é uma condição de corrida: uma linha `PROCESSING` pertence a uma tentativa ainda em execução,
  e duas ingestões sobrepostas de uma fonte fariam a segunda excluir a
  linha viva da primeira — depois do que a primeira termina, substitui os vetores e
  não encontra nenhuma linha para concluir.
- **Uma *substituição* com falha não é uma ingestão com falha.** `ingest_file` insere o novo
  documento antes de excluir aquele que substitui, de modo que uma exclusão que levanta costumava
  retornar um erro enquanto os vetores estavam lá — uma linha `ERROR` sem
  id vetorial, que a próxima tentativa aposentaria e os deixaria órfãos. A inserção
  ter tido sucesso é toda a resposta: o documento antigo persistente é registrado, e
  uma duplicata que alguém pode ver e excluir não é uma falha a informar.

A sincronização de conector não escrevia nenhuma linha até
[#992](https://github.com/vstorm-co/agenticos/issues/992) — a frase acima
era verdadeira apenas do upload, da CLI e da sincronização *local*. Um documento de uma
pasta do Drive era pesquisável e invisível: ausente da aba Documentos da base de conhecimento
(`GET /kb/{kb_id}/documents` lê `get_for_kb`), ausente do próprio `document_count` da coleção,
inacessível por exclusão, e uma falha era um
número no log de sincronização sem motivo por arquivo em lugar nenhum.

Use `POST /rag/documents/{id}/retry` para tentar novamente a indexação que falhou ou travou.
O endpoint lê o original salvo em `storage_path` e enfileira uma nova tentativa.
Um documento em processamento é elegível após cinco minutos sem uma atualização de progresso
da sua tentativa atual, mas não enquanto essa tentativa ainda aguarda na fila.
Um documento sem um original salvo retorna HTTP 400
([#441](https://github.com/vstorm-co/agenticos/issues/441)).

As próprias configurações de uma coleção estão sob **Editar** no cabeçalho de sua página: o nome,
o provedor de embedding, chave e endereço (o modelo permanece como criado, e uma movimentação
é testada primeiro), e como documentos são analisados. Quem pode buscá-la é mostrado, mas
fixo; **Compartilhar** dá a pessoas e grupos acesso. **Enviar com configurações diferentes…**,
no menu do botão **Enviar**, define alterações apenas para os próximos uploads
e deixa a coleção como está. Um administrador da implantação que cria uma coleção
também vê **Todas as organizações (toda a implantação)**: uma coleção de escopo do aplicativo,
que pode nomear apenas conexões de toda a implantação e provedores sem chave.

No console, um documento em processamento mostra sua etapa atual, contagens quando
disponíveis e o horário da sua última atualização de progresso. Editores podem selecionar
**Tentar novamente** em um documento com falha ou em um marcado como **Pode estar travado**.
Uma nova tentativa analisa com as configurações atuais da coleção e as registra no documento.
Uma digitalização que falhou
com OCR desligado é repetida depois de ligar o OCR, sem enviá-la novamente. Uma nova tentativa
é recusada quando o parser atual não lê mais o formato do arquivo, e o
documento mantém suas configurações. Uma nova tentativa substitui apenas o que sua própria tentativa com falha
deixou; outro upload do mesmo arquivo permanece na lista.

As alterações pendentes para os próximos uploads (**Enviar com configurações diferentes…** no menu do botão **Enviar**, depois **Aplicar**) se aplicam
a uma nova tentativa também, no lugar daquelas com que o arquivo foi enviado. Com nenhuma
pendente — depois de **Reverter** — uma nova tentativa lê apenas com as configurações da coleção.

Pela API, `POST /rag/documents/{id}/retry` sem corpo mantém as
alterações com que o arquivo foi enviado; o `ingestion_override` de um corpo as substitui,
e um vazio significa apenas as configurações da coleção. Uma nova tentativa nunca substitui
outro upload do mesmo arquivo, mesmo quando o upload original pediu para substituir:
envie o arquivo novamente com `replace=true` para isso. **Reverter** no banner remove as alterações pendentes.

A nova tentativa também recusa um documento de organização arquivado sob nenhuma base de conhecimento: seus
trechos seriam escritos em toda a implantação, onde a base da organização que o lista
não lê, de modo que ele tem de ser enviado novamente. Um sem organização é
de uma base de escopo do aplicativo, que lê lá, e é repetido
([#2568](https://github.com/vstorm-co/agenticos/issues/2568)).

### O que uma ingestão com falha diz { #what-a-failed-ingest-says }

`error_message` é uma coluna armazenada, renderizada na página de documentos e no
histórico de sincronização de uma fonte para todos que podem ver a coleção. De modo que ela carrega um
resumo em vez do que quer que o cliente que falhou tenha dito:

```
The document could not be indexed (AuthenticationError) - check the
collection's embedding credential, then retry the upload. The worker log has
the full error.
```

Três partes, e cada uma está lá por um motivo. **A etapa** — análise, indexação,
registro do resultado, ou uma sincronização inteira — é a única coisa que o leitor não pode
deduzir depois, e ela separa um arquivo que o parser desta coleção não
lê de uma credencial que o provedor recusou. **O tipo da exceção** é mantido
porque um nome de classe é um símbolo: ele diz que a credencial foi recusada ou o
upstream expirou sem nomear o host que disse isso. **O conselho** é o que
o leitor realmente pode fazer.

Uma falha é informada por até três tratadores — a etapa que levantou, a
verificação de que uma falha retornada não é `done`, e a rede de segurança do fluxo — e o
**primeiro** a registrá-la mantém a linha, porque é o mais interno e o
mais específico. Uma nova tentativa limpa a mensagem, de modo que a próxima tentativa registra a sua própria.

Uma recusa que esta plataforma levantou ela mesma é passada inteira em vez disso, porque
sua mensagem é escrita aqui e é a coisa mais útil para mostrar: *"No embedding
credential is configured for this collection"*, *"Organization monthly budget
exhausted: $40.15 spent of $40.00 limit"*.

O que **não** é armazenado é o próprio texto do cliente com falha. Um SDK de provedor, `httpx`,
`boto3` e o cliente do Google Drive todos colocam a solicitação que estavam fazendo em sua
mensagem de exceção, o que rotineiramente significa um endpoint, um host interno, um bucket, ou
uma URL com uma chave em sua string de consulta — e, ao contrário de um corpo de erro HTTP, uma coluna é
lida novamente semanas depois por qualquer pessoa que abre o documento com falha.

Esse texto não é perdido: cada um desses locais de chamada o registra com
`logger.exception`, de modo que o log do worker tem a mensagem e o traceback, e um job
que levanta novamente tem seu tipo, mensagem e últimos quadros em sua linha em
`background_jobs`, onde apenas o proprietário da implantação os lê.
`app/services/rag/failures.py` é onde a coluna e o log são separados.

O log é um público menor que a coluna, não um seguro — trate um log de worker
como algo que apenas operadores leem, e veja [#440] para por que o filtro de redação
que esta implantação envia não o limpa atualmente.

[#440]: https://github.com/vstorm-co/agenticos/issues/440


### Operações de sincronização { #sync-operations }

Operações de sincronização são rastreadas pelo modelo `SyncLog`, registrando fonte, modo,
total de arquivos, contagens ingeridos/atualizados/pulados/com falha, e tempo. Veja o histórico de sincronização
via `GET /rag/sync/logs`.

**Qual documento armazenado um arquivo corresponde é uma pergunta, e uma indexada.**

`IngestionService.existing_document` a entrega ao `find_existing_document` do armazenamento,
que procura o documento uma chave de metadados de cada vez —
`source_path`, depois um `filename` que o documento não endereçou sob um caminho diferente,
depois `content_hash` — nessa precedência, parando no primeiro resultado.

Ele responde com tanto o id do documento **quanto** seu `content_hash` armazenado, e os
dois voltam juntos de propósito: são fatos sobre *um* documento. Computados por
consultas separadas com regras diferentes, eles poderiam discordar, de modo que uma sincronização comparava o hash de um arquivo vivo
com o de um documento diferente e ou incorporava novamente um arquivo inalterado
toda noite ou pulava um alterado como atual
([#548](https://github.com/vstorm-co/agenticos/issues/548)).

O `PgVectorStore` serve cada consulta a partir de um índice **hash** nessa chave de metadados. Hash
em vez de btree, porque as consultas são apenas de igualdade e um `source_path` é
ilimitado — um btree falharia seu limite de tamanho de linha e levaria a ingestão com ele.

Os índices são construídos com a tabela em tempo de execução e preenchidos retroativamente em coleções mais antigas pela
migração `0058_backfill_rag_lookup_indexes`. Isso torna a verificação um punhado de
instruções indexadas, em vez da leitura de toda a tabela `rag_<collection>` para a
memória do worker que costumava ser — uma vez por documento ingerido, em uma coleção que poderia
conter centenas de milhares de trechos
([#1102](https://github.com/vstorm-co/agenticos/issues/1102), a metade de ingestão de
[#27](https://github.com/vstorm-co/agenticos/issues/27); sua outra metade paginou a
listagem de documentos rastreados).

Um fallback de classe base ainda responde lendo a listagem, para um armazenamento que não tem
índice em que se apoiar.

`new_only` pula um arquivo cujo hash armazenado corresponde, `update_only` pula um que
está inalterado e ignora um que é novo, e `full` substitui o que quer que ele
corresponda. Um armazenamento que não pode responder à listagem é tratado como "nenhuma correspondência" em vez de
como uma correspondência: uma consulta com falha não é evidência de que um documento está ausente, mas
agir sobre ela como se um documento *estivesse* presente excluiria um.

**Ambos os fluxos, e eles têm de concordar.** Uma coluna `sync_mode` alimenta um diretório local
e um conector igualmente, de modo que um modo que significa uma coisa para cada um é o defeito,
o que quer que qualquer um faça sozinho.

Uma sincronização de conector não implementava nada disso até
[#990](https://github.com/vstorm-co/agenticos/issues/990). `sync_mode` tinha acesso apenas
ao argumento `replace` de `ingest_file`, e `ingest_file` nunca pula — de modo que no padrão
`new_only` o documento anterior não era encontrado nem excluído e uma **segunda cópia**
era inserida a cada execução.

Uma semana de sincronizações noturnas era sete cópias de cada trecho, classificadas umas contra as outras em
cada busca e cada uma paga em embeddings. O contador `skipped` ao lado dele era
inicializado e nunca incrementado, que é um log de sincronização informando verdadeiramente
`skipped=0` toda noite.

Onde a decisão é tomada difere entre eles, porque os bytes de um arquivo remoto
custam algo para buscar. `update_only` não precisa de bytes para pular um arquivo que nunca
visto, de modo que essa resposta é dada antes do download; um hash precisa deles, de modo que um
arquivo inalterado é reconhecido depois de um e antes do embedding, que é a
metade cara. Um conector que informa uma revisão que acompanha o conteúdo, como
o hash de conteúdo do Dropbox faz, permite a uma execução posterior pular um arquivo inalterado antes do
download também.

Um documento armazenado que não carrega nenhum `content_hash` é reingerido
em vez de presumido atual: pular um arquivo que pode ter mudado é a resposta
que nada depois corrige. Um arquivo que foi substituído é contado como uma **atualização**
em vez de uma ingestão, lido de `replaced_document_id` em vez da
própria frase do resultado.

**Duas coisas sobre correspondência, ambas decidem se um documento sobrevive.**

O penúltimo recurso de `existing_document` é uma correspondência por *nome de arquivo*, e ele existe para que um
arquivo enviado pelo navegador e depois sincronizado da pasta de onde veio seja
substituído em vez de duplicado — um upload armazena seu nome de arquivo como seu `source_path`,
de modo que os dois concordam e ele permanece acessível pelo nome.

Um documento que referencia um endereço **diferente** não é um candidato para ele. Um bucket que contém
`a/readme.md` ao lado de `b/readme.md` tinha a segunda chave encontrando o documento do primeiro pelo
nome, de modo que conteúdos iguais o pulavam e conteúdos desiguais substituíam o primeiro — de qualquer
forma uma primeira sincronização não podia manter ambos, e não dizia nada.

A mesma colisão se aplicava a dois arquivos locais com um nome em diretórios diferentes.

E uma substituição **insere antes de excluir**. `insert_document` é onde os
embeddings são computados, de modo que um provedor que recusou entre as duas instruções
costumava deixar a coleção sem nenhum dos documentos — permanentemente, porque uma
ingestão com falha é retornada em vez de levantada e nada a tenta novamente. Ambos pela
duração de uma inserção é um estado que uma busca sobrevive; nenhum não é.

O histórico de uma fonte é `GET /kb/{kb_id}/sync-sources/{source_id}/logs`.
A fonte deve pertencer a essa base, caso contrário a rota retorna **404**.
Cada execução registrada mantém sua base e organização originais como seu limite de acesso:
reatribuir uma fonte não concede à nova base acesso a execuções privadas anteriores.
A filtragem acontece antes do limite da página. Execuções legadas sem uma base registrada
permanecem atribuíveis por sua fonte.
Excluir uma base registrada arquiva o link histórico da fonte antes de o ID da base ser limpo, de modo que esse histórico não pode se tornar visível por uma fonte reatribuída.

Reconciliação, reivindicações de documentos inalterados e rastreamento vetorial usam o escopo de documentos da base de destino.
Reatribuir uma fonte limpa seu estado de sincronização em cache e último
status; a conclusão de uma execução admitida para o destino antigo não pode restaurá-los.

### O que uma fonte de sincronização não pode decidir { #what-a-sync-source-is-not-allowed-to-decide }

!!! danger "Quem pode colocar um arquivo em uma pasta compartilhada escolhe a string que a próxima sincronização trata"

    Duas dessas strings costumavam ser tomadas pelo valor nominal: um nome de arquivo que era um
    caminho (`../../../../home/app/.ssh/authorized_keys` é um nome legal do Drive), e
    um id de pasta que chegava à linguagem de consulta do Drive. `remote_names.py` recusa
    ambos, e `BaseSyncConnector` — não um conector — decide onde um byte chega,
    de modo que um conector adicionado depois herda a recusa em vez de ter de
    lembrá-la.

O conteúdo de uma fonte não é da implantação para confiar, e em uma pasta do Drive
compartilhada fora da organização ele nem é do tenant: compartilhar é para o que o
compartilhamento de pastas *serve*.

!!! danger "Um nome de arquivo é um rótulo, não um componente de caminho"

    `../../../../home/app/.ssh/authorized_keys` é um nome de arquivo legal do Drive, e o
    conector escrevia `dest_dir / file.name` literalmente — fora do diretório temporário
    que o worker havia feito, onde quer que seu uid pudesse escrever, e então ingeria de lá.

O nome agora é reduzido a seu componente final, e o resultado *resolvido e
confirmado* como filho do diretório de sincronização. De modo que `..`, suas codificações, seus
semelhantes, e um link simbólico já sentado no diretório são **uma pergunta**
em vez de uma lista de grafias para acompanhar.

Um nome que não é nenhum componente — `..`, `.`, `/` — é recusado. Qualquer outra coisa chega
dentro como um arquivo.

**O destino é a resposta de `BaseSyncConnector`, não de um conector.** Uma
implementação recebe um caminho e escreve nele (`_fetch`), que é o que faz um
conector adicionado depois herdar a recusa em vez de ter de lembrá-la.

**Um id de pasta chega a uma linguagem de consulta.** A consulta do Drive envolve um id pai em
aspas simples, de modo que `x' in parents or name contains 'salary` é uma consulta bem formada e
mais ampla. Um id de pasta agora é verificado contra o que o Google pode emitir — letras,
dígitos, `-` e `_` — onde a consulta é construída, que é o único funil pelo qual tanto a
pasta configurada quanto cada id de subpasta passam. `validate_config`
faz a mesma pergunta, de modo que um valor hostil é respondido pela rota que
o aceitou em vez de por um log de sincronização uma hora depois.

**Uma fonte do Google Drive roda em sua própria credencial ou não roda.** O
conector costumava recorrer a `GOOGLE_DRIVE_CREDENTIALS_FILE` sempre que
`service_account_json` estava ausente, o que significava que o id de pasta de um tenant escolhia o que
era listado sob a conta de serviço do *operador* e o que quer que tivesse sido
compartilhado com essa conta. O fallback se foi; a configuração agora serve apenas o
comando CLI `rag-sync-gdrive`, que um operador executa de seu próprio shell.

### A credencial é um segredo do cofre, não um campo de configuração { #the-credential-is-a-vault-secret-not-a-config-field }

!!! danger "Uma credencial nunca vai no `CONFIG_MODEL` de um conector"

    `sync_sources.config` diz como *encontrar* os documentos. O que autentica é
    um segredo do cofre que a fonte referencia em `secret_id` — e não há
    fallback de toda a implantação, porque um fallback significa o id de pasta de um tenant
    escolhendo o que é lido sob a identidade do operador.

O que a fonte referencia em `secret_id` é um `gcp_service_account` para Drive, um
par `aws_credentials` para S3 ou um `git_token` para um repositório Git, declarado pelo
conector como `SECRET_KIND` e oferecido ao assistente como `secret_kind` na
listagem de conectores.

Costumava estar em `config`, criptografado por `app/core/crypto.py` — uma
chave Fernet de toda a implantação sobre a credencial de cada tenant, que é a fraqueza
que o cofre existe para remover, e o único lugar onde o "não há segundo
mecanismo" de `CLAUDE.md` era falso. Esse módulo se foi
([#937](https://github.com/vstorm-co/agenticos/issues/937)). Três coisas se seguem:

- **Uma credencial é adicionada uma vez e referenciada.** Cinco bases de conhecimento alimentadas de uma
  pasta do Drive costumavam significar o mesmo JSON colado cinco vezes, rotacionado cinco vezes e
  revogado em cinco lugares. Clonar uma integração agora copia a referência.
- **O assistente oferece o que a organização detém**, filtrado para o tipo de que o
  conector precisa, e se liga ao cofre quando não há nenhum — `InlineSecret` não
  é usado aqui porque trata apenas `api_key`, e uma conta de serviço é um
  formulário de vários campos cujo lugar honesto é o cofre.
- **O serviço recusa uma configuração que carrega uma credencial.** Postar os nomes de campo antigos
  é respondido com "a credential does not go in a source's configuration",
  em vez de ser removido para que a fonte armazene e então não possa autenticar.

Lê-la acontece onde há uma sessão e um tenant: o worker dessela o
segredo para a própria organização da fonte e o entrega ao conector ao lado da
configuração. Um conector não pode ter acesso ao cofre ele mesmo, e uma fonte cujo segredo foi
excluído não sincroniza mais — os conectores não têm fallback de toda a implantação e
não devem desenvolver um.

### Quem acaba capaz de ler o que uma fonte ingeriu { #who-ends-up-able-to-read-what-a-source-ingested }

**A coleção é o limite de permissão, e o alcance de uma fonte são as
permissões de sua credencial restringidas por sua própria configuração.** Uma fonte de sincronização
ingere em exatamente uma coleção, o acesso é decidido na coleção (veja
[Quem pode ter acesso a uma coleção](#who-may-reach-a-collection)), e não há
isolamento por documento dentro de uma — de modo que **tudo que essa fonte lê se torna
legível por todos que podem ler essa coleção.**

As duas metades desse alcance não são igualmente confiáveis, que é a parte que vale
saber.

Uma fonte do Drive é limitada por seu `folder_id` e uma fonte S3 por seu `bucket` e
`prefix`, de modo que uma credencial ampla apontada para uma pasta ingere uma pasta.

Mas `config` é um campo na linha, editável por qualquer pessoa que detém `collections:edit` nessa
coleção.

!!! warning "A configuração estreita o alcance e não se pode confiar nela para mantê-lo estreito"

    As próprias permissões da credencial são um teto que nada neste produto pode elevar.

    Um token do Confluence bom para toda a instância, em uma fonte que alguém depois
    reaponta para um espaço mais amplo, publica toda a instância para cada membro que detém
    `collections:view`. O mesmo token escopado para um espaço não pode, o que quer que a
    configuração diga.

Isso é uma decisão que alguém tem de tomar, e a resposta da plataforma é torná-la
**explícita em vez de inteligente**. A alternativa — espelhar as próprias ACLs de cada fonte
no armazenamento e filtrar na recuperação — não está no roteiro, e as
razões valem ser declaradas para que não seja proposta novamente como uma vitória óbvia:

- **Não há mapa de identidade.** Uma ACL do SharePoint referencia principais do Entra, uma
  do Confluence referencia contas Atlassian, e nenhuma é uma linha `organization_members`.
  Adivinhar a correspondência pelo endereço de e-mail é como uma plataforma concede à
  pessoa errada acesso ao documento certo.
- **Uma ACL é um alvo móvel.** Uma permissão alterada na fonte é invisível
  aqui até a próxima sincronização, de modo que uma ACL espelhada é *autorização desatualizada* — pior
  que nenhuma, porque parece uma resposta.
- **Um rastreador não tem ACL nenhuma**, e a de um repositório git é da plataforma de hospedagem
  em vez do documento. Um modelo que funciona apenas para dois dos
  conectores candidatos não é o modelo.

De modo que a regra para quem cria uma fonte, e a coisa que uma etapa do assistente tem de
dizer: **escope a credencial, não apenas a configuração.** Uma conta de serviço compartilhada em
uma pasta, um aplicativo Entra consentido para um site em vez de um tenant, um aplicativo Dropbox
com acesso à pasta do aplicativo, um token do Confluence limitado a um espaço — essa é a metade do alcance que uma edição na
fonte não pode ampliar. Apontar uma credencial ampla para uma coleção `personal`
estreita os leitores, mas não o que foi ingerido; uma credencial estreita em uma coleção `org`
é a forma a mirar.

**Quem decidiu é registrado.** Criar, clonar, reapontar e excluir uma
fonte cada um escreve uma entrada de auditoria — `sync_source.created`, `.updated`,
`.deleted` — registrando o ator, o conector, a coleção e o *id* do
segredo, nunca o documento de configuração. Uma atualização que move a fonte para uma
coleção diferente também registra aquela que ela deixou, porque uma renomeação e uma mudança
de público são caso contrário a mesma entrada. Um clone é registrado como uma criação
referenciando a linha de onde veio: ele aponta uma credencial que alguém já escopou para uma
coleção diferente, de modo que seu público muda enquanto nada sobre a credencial
muda (#983).

**E é dito antes do fato, não apenas depois dele.**

A última etapa do assistente — aquela que decide a coleção — referencia a credencial
e o público *juntos*, porque o par é a decisão:

> *"&lt;credential&gt; can read whatever it has been granted, and everything it
> ingests becomes searchable in &lt;collection&gt; by …"*

Um conector que autentica com nada não tem credencial para nomear, e a
frase não inventa uma. Nem referencia uma cujo leitor não detém
`secrets:view`.

Cada escopo termina essa frase de forma diferente — `personal` é seu proprietário, `org` é
todos que podem ver a coleção, `app` é qualquer pessoa na implantação — e uma
integração arquivada sob nenhuma base de conhecimento diz que nada pode buscá-la ainda.

A frase não espera pelo *seletor* de coleção, que só aparece onde
há mais de uma coleção para escolher. O caso de onde isso foi arquivado é uma
base de conhecimento que oferece exatamente uma, onde não há nada para escolher e a
consequência é a mesma (#982).

Clonar também diz isso, e pela razão acima: é a única forma de mudar o
público de uma fonte a partir da própria interface deste produto. Reapontar uma existente é um
`PATCH` em `collection_name` para `/rag/sync/sources/{id}`. O editor de fonte na
aba **Sincronização** de uma base de conhecimento não envia um, e o próprio
`PATCH /kb/{kb_id}/sync-sources/{source_id}` dessa base recusa um `collection_name` que referencia
outra base — de modo que reapontar é acessível pela API e pela CLI, onde a
entrada de auditoria acima é o que o registra.

### O que um novo conector deve { #what-a-new-connector-owes }

Um conector é `list_files` + `_fetch` + um `CONFIG_MODEL`, e as chamadas de API são
a parte barata. `CONFIG_MODEL` é um modelo Pydantic dos campos de configuração; a
listagem publica seu `model_json_schema()` como `config_schema`, de modo que o assistente
desenha o formulário com `SchemaForm` — a mesma forma que uma capacidade publica
([#1093](https://github.com/vstorm-co/agenticos/issues/1093)).

**Um armazenamento de objetos
é menos que isso**: S3, Azure Blob e GCS são um conector com três clientes,
de modo que `ObjectStoreConnector` contém o loop de listagem, o `<scheme>://<container>/<key>`
endereço e a remoção de marcadores de diretório, e uma subclasse fornece um cliente, um
`SCHEME`, e qual campo `CONFIG_MODEL` referencia o contêiner — `bucket` para S3 e
GCS, `container` para Azure. `S3Connector`
é essa subclasse ([#988](https://github.com/vstorm-co/agenticos/issues/988)); seus
dois ganchos são deliberadamente bloqueantes, porque todos os três SDKs são, e a classe compartilhada
os executa em uma thread worker.

Três coisas não são baratas, e um conector sem elas é uma conta ou uma surpresa
em vez de um recurso:

- **Um sinal de mudança.** O caminho de sincronização compara um desde
  [#990](https://github.com/vstorm-co/agenticos/issues/990), e o que ele compara
  é um `content_hash` dos bytes — o que significa que ele baixa um arquivo para descobrir
  que estava inalterado. Isso economiza o embedding e não a transferência. Um conector
  que pode responder "mudou?" *sem* os bytes deve dizer isso em sua docstring —
  um token `delta` do Graph, o `version.number` de uma página, um sha de commit, um `ETag` HTTP —
  porque um sinal que o fluxo pode ler antes do download é a diferença
  entre uma sincronização noturna que custa uma listagem e uma que custa toda a
  pasta. `content_hash` é o fallback onde o sistema remoto genuinamente não oferece
  nenhum.
- **Uma credencial escopada na fonte.** Veja a seção acima. O `SECRET_KIND` de um conector
  diz qual forma a credencial tem; nada na plataforma pode
  dizer quão ampla ela foi emitida, que é por que a orientação pertence onde a fonte
  é criada.
- **Uma contagem de arquivos sobre a qual alguém pensou.** Ler a listagem de documentos de uma coleção
  ainda é uma varredura completa
  ([#27](https://github.com/vstorm-co/agenticos/issues/27)), de modo que um conector que
  traz milhares de arquivos torna essa paginação urgente em vez de organizada.
- **Uma listagem que sabe se está inteira.** Uma sincronização remove os documentos que sua
  fonte trouxe antes e não lista mais, de modo que `list_files` responde um
  `RemoteListing` cujo `complete` diz se o que ele referencia é tudo. Uma
  listagem que termina ou levanta está completa por construção. Uma que pode parar
  no meio — o rastreador web em seu teto de páginas, ou depois de uma página que expirou -
  diz `complete=False`, e essa execução não remove nada
  ([#984](https://github.com/vstorm-co/agenticos/issues/984)). A remoção é escopada
  por `rag_document_claims`, não por `source_path`: duas fontes podem alimentar uma
  coleção e listar o mesmo documento, de modo que cada fonte que lista um documento
  o reivindica. Uma fonte que para de listá-lo remove sua reivindicação, e o documento é
  removido apenas quando nenhuma fonte que alimenta a coleção ainda o reivindica
  ([#1879](https://github.com/vstorm-co/agenticos/issues/1879)).

**Um conector de sincronização não é um servidor MCP.** MCP é como um agente tem acesso a um produto
*ao vivo*, no meio da execução; uma fonte de sincronização é uma coleta em massa agendada com detecção de mudanças
cuja saída são trechos em pgvector. Notion-como-ferramenta é um servidor MCP;
Notion-como-corpus é um conector. Vários candidatos são honestamente ambos, e a
pergunta a responder antes de escrever um é qual metade está sendo construída — veja
[mcp](mcp.md).

Quais conectores estão sendo construídos, e em que ordem, é decidido em
[#938](https://github.com/vstorm-co/agenticos/issues/938): um rastreador web
([#984](https://github.com/vstorm-co/agenticos/issues/984), lançado como o conector `web`
- veja [configuração de site](howto/configure-sync-sources.md#website-setup)), SharePoint e
OneDrive ([#985](https://github.com/vstorm-co/agenticos/issues/985), lançado como o
conector `sharepoint` — veja [configuração do SharePoint e OneDrive](howto/configure-sync-sources.md#sharepoint-and-onedrive-setup)), Confluence
([#986](https://github.com/vstorm-co/agenticos/issues/986)), a documentação de um repositório git
([#987](https://github.com/vstorm-co/agenticos/issues/987)), e
depois Azure Blob e GCS, cuja condição é atendida: `S3Connector` é uma
subclasse de `ObjectStoreConnector`, de modo que cada um desses é um cliente e um
`CONNECTOR_TYPE` em vez de uma segunda cópia do loop de listagem
([#988](https://github.com/vstorm-co/agenticos/issues/988)). Dropbox, fora
dessa lista, foi lançado como o conector `dropbox` — veja [configuração do Dropbox](howto/configure-sync-sources.md#dropbox-setup).

Notion, Slack e arquivos de e-mail são decididos **contra** por enquanto, cada um por um motivo registrado
lá — os dois últimos porque uma conversa recupera mal e as integrações de canal
já colocam um agente *no* Slack.

### A recusa de um conector informa o campo sobre o qual ela trata { #a-connectors-refusal-names-the-field-it-is-about }

`validate_config` responde um `ConfigRefusal` — uma frase, e o campo sobre o qual essa
frase trata — ou `None` quando a configuração é aceitável. O conector referencia
seu próprio campo `CONFIG_MODEL`; `SyncSourceService` enraíza isso contra o documento
que o assistente postou (`folder_id` → `config.folder_id`) e o levanta com
`refused_field`, de modo que ele chega ao navegador como `details["fields"]` na única
forma que um formulário lê (`app/core/field_errors.py`) e a etapa de configuração marca a
entrada que o conector rejeitou.

Costumava responder `(bool, str | None)`, e uma bandeira com uma frase não pode dizer
*qual de quatro entradas* estava errada. A verificação de id de pasta acima sabia, o leitor
não: o assistente mostrava uma linha de prosa sob quatro caixas.

Nomear um campo é opcional, e deliberadamente. Um conector pode recusar uma configuração
sem culpar uma parte dela — conectividade que falha, duas credenciais que
não pertencem à mesma conta — e `ConfigRefusal(message=...)` sem
campo é a resposta honesta ali. Inventar um nome de campo enviaria alguém para
editar um valor que foi aceito. `checked_drive_folder_id` não referencia nenhum pela mesma
razão: ele responde a três destinos e apenas um deles recebeu um formulário para marcar.

### Descrição de imagens { #image-description }

Ao processar documentos que contêm imagens, o sistema pode opcionalmente
descrever imagens usando capacidades de visão de LLM. A descrição de imagens é uma
configuração por coleção: ligue-a sob **Lido por um modelo** na caixa de diálogo Criar ou Editar da base de conhecimento
e escolha um perfil de modelo capaz de visão ali. Essa
seção não é recolhida com os outros detalhes de análise, porque cada imagem
que ela lê é uma chamada ao modelo cobrada na chave do modelo; o prompt, temperatura,
raciocínio e tamanho mínimo de imagem esperam sob suas **Configurações do modelo**.

Uma nova base de conhecimento começa com **Descrever imagens** e **Ler páginas digitalizadas
(OCR)** ligados, porque uma base sem eles deixa os rótulos de um diagrama e as palavras de uma digitalização
fora do índice. Nenhum modelo é escolhido para ela: nenhum perfil declara que ele
lê imagens, de modo que Criar espera, dizendo isso sob o seletor, até um ser escolhido
ou ambos os toggles serem desligados. Uma base de conhecimento criada pela API
sem uma configuração de ingestão não lê nenhum dos dois.

O seletor é o que o construtor de agentes usa, de modo que um provedor, um modelo e sua chave
podem ser definidos sem deixar a caixa de diálogo — uma implantação sem perfis de modelo
ainda não é um beco sem saída. O que ele não oferece é excluir um perfil: isso
pertence onde os modelos de uma organização são gerenciados, e um perfil que agentes
usam não pode ser excluído de forma alguma.

O PyMuPDF não tem OCR próprio: com **Ler páginas digitalizadas (OCR)** ligado, uma página com
quase nenhum texto vai para o mesmo modelo como uma imagem, de modo que esse toggle fica na
mesma seção e pede o modelo também. Descrever imagens permanece uma escolha separada:
uma coleção PyMuPDF pode ler suas digitalizações sem descrever suas imagens.
LiteParse, Docling e LlamaParse leem digitalizações eles mesmos, sem modelo. Não há
modelo padrão de toda a organização: até um ser escolhido, salvar tal
coleção, e enviar, tentar novamente ou sincronizar para ela, é recusado com uma
mensagem informando a configuração.

Um parser extrai imagens apenas enquanto a descrição de imagens está ligada. O PyMuPDF toma as
imagens que uma página realmente desenha, imagens em linha incluídas, não cada imagem que seus
recursos listam — algumas exportações listam cada imagem do documento em cada página.
LiteParse e Docling entregam as imagens que encontraram com seu próprio resultado.
Bytes de imagem idênticos são descritos uma vez por documento.

O PyMuPDF também renderiza uma figura que uma página desenha a partir de linhas e formas, como um diagrama de fiação
ou um fluxograma, como uma imagem. Uma linha de texto dentro da figura que está
sozinha em sua forma, como o nome de uma caixa, vai com a figura e deixa o texto,
assim como rótulos colocados lado a lado em uma linha e um rótulo que o PDF agrupa com eles logo
ao lado do desenho, como uma voltagem nomeada além de sua seta.

Um parágrafo dentro dela, uma
linha de células que suas linhas dividem, como a de um bloco de título, e texto logo ao redor dela são
desenhados com a figura e permanecem texto.

Uma tabela que o PyMuPDF encontra lá é tomada pelas linhas da figura apenas quando linhas curvas ou
inclinadas cruzam suas células, como os terminais de um diagrama de fiação fazem; uma tabela com uma
marca ou uma borda arredondada permanece uma tabela. A própria linha de uma tabela e uma moldura ao redor de uma
imagem não são figuras, e nem uma moldura ao redor de uma seção de texto, também uma
dividida em linhas da forma como um processador de texto exporta uma caixa com borda: seu título e
parágrafos permanecem texto. Uma tabela que o LiteParse lê permanece uma tabela quando suas células são
sombreadas ou mescladas entre linhas.

Partes de um desenho cujas áreas se sobrepõem são uma figura,
renderizada uma vez. Uma página rotacionada não é pesquisada por figuras desenhadas, e nem uma
página cujas formas e linhas levariam mais de um milhão de comparações para ler.

Uma forma desenhada atrás de palavras de texto recorrente, como uma página web desenha um chip de código ou um
destaque com cantos quadrados ou arredondados, é o fundo do texto e não uma
figura.

#### O que o PyMuPDF descreve para uma imagem { #what-pymupdf-describes-for-a-picture }

Uma imagem PDF frequentemente não é o que a página mostra: uma foto colada sobre parte de um
diagrama, uma seta ou um rótulo desenhado em uma captura de tela, uma caixa branca escondendo parte dela,
ou um caminho de recorte recortando-a. O PyMuPDF decide para cada imagem que uma página desenha:

| O que a página faz com ela | O que é descrito |
|----------------------------|-------------------|
| Nada desenhado sobre ela | A imagem armazenada, com sua transparência aplicada sobre branco. Um desenho de linha armazenado como tinta preta e uma máscara de transparência não é mais enviado como uma caixa preta |
| Algo desenhado ou escrito sobre ela, ou um caminho de recorte a recorta | Uma renderização da página sobre a parte que aparece, na própria resolução da imagem, limitada como uma prévia de página |
| Imagens sobrepostas umas às outras, com os desenhos nelas (uma captura de tela com um zoom inserido) | Uma renderização delas juntas; cada membro é pulado como **agrupado** |
| Coberta por uma imagem posterior, mostrada dentro de uma imagem que é renderizada, colocada novamente no mesmo lugar, ou cortada inteiramente | Nada: pulada como **oculta**, **recolhida**, **duplicata** ou **recortada** |
| Texto do corpo impresso sobre ela (um fundo), ou um grupo além do tamanho máximo | As imagens uma a uma, como acima |

Uma página rotacionada, uma imagem rotacionada ou inclinada, e uma imagem que não pode ser correspondida
ao que a página desenha são descritas como armazenadas. Uma barra de gradiente conta como uma imagem,
como o PyMuPDF a lista entre elas. A prévia de upload mostra cada imagem que não é
descrita por si só com seu motivo e a imagem que a descreve.

#### Para onde vai uma descrição { #where-a-description-goes }

Cada descrição é escrita **onde sua imagem está**, como um parágrafo próprio,
em uma tag que referencia a imagem armazenada:

```text
Getting there

<image_description id="5f0c2a8e-1b7d-4c3e-9a51-2d6f8e0b4c17">Timetable of bus 12 - departures 07:15, 07:45, 08:15 from the station</image_description>

Prices
```

A página é **dividida em trechos antes de as imagens serem descritas**. Cada imagem primeiro
mantém seu lugar como um marcador que nenhuma estratégia corta; a descrição então se junta ao trecho
que contém o marcador. Um trecho com imagens é, portanto, mais longo que o tamanho do trecho
por suas descrições, e os trechos que uma prévia mostra são os trechos que são
indexados. Apenas quando várias descrições longas levam um trecho além do dobro do tamanho do trecho
ele é cortado novamente, entre descrições, de modo que um modelo de embedding com uma entrada curta
ainda o lê. Um trecho que não continha nada além de uma imagem sem
descrição é removido.

A tag é uma linha: a resposta do modelo é colapsada, `&`, `<` e `>` são
escapados, caracteres de formato invisíveis são removidos, e ela é cortada com `…` depois
do tamanho de trecho da coleção, de modo que um trecho contém seu texto e até tanto novamente de
descrição. A prévia mostra até 4.000 caracteres dela. Uma imagem desenhada duas vezes é descrita em ambos os lugares por uma chamada ao modelo.
O `image_count` de um trecho é o número de descrições nesse trecho.
Documentos indexados antes dessa mudança mantêm suas linhas `[Image: …]` até serem
indexados novamente.

| Parser | Como o lugar é encontrado |
|--------|------------------------|
| PyMuPDF | A partir da geometria da página, em ambos os formatos de saída: antes do primeiro texto abaixo do topo da imagem em sua própria coluna, cabeçalhos e rodapés e texto desenhado na imagem à parte, senão depois do último texto acima dela. Uma imagem cuja coluna não contém texto mantém a própria ordem do PyMuPDF, e uma figura desenhada ali vai por último. Uma imagem dentro de uma tabela vai logo depois da tabela. |
| LiteParse, `markdown` | A partir das referências de imagem do LiteParse (`![](img_p1_1.png)`). Uma referência dentro de um parágrafo, uma linha de tabela ou um bloco de código coloca a descrição depois desse bloco. Nenhuma referência chega a um trecho, com descrição ligada ou desligada. |
| LiteParse, `text` | A partir dos blocos de figura do LiteParse mapeados nas linhas que ele escreveu. Em uma página com várias colunas, a descrição vai depois da faixa de coluna, e uma página que não pode ser mapeada recebe suas descrições no fim. |
| Docling | A partir das imagens que vêm em linha com o resultado do Docling. |
| Modelo de visão, servidor Markdown | Não descrito pelo modelo da coleção: esses parsers devolvem Markdown e nenhuma imagem. Um modelo de visão escreve o que uma imagem mostra na própria página (o prompt integrado pede uma frase entre colchetes). |

Limites conhecidos, cada um a partir da própria saída do engine: o LiteParse quebra um parágrafo
onde a borda superior de uma figura cai, em ambos os formatos, de modo que uma descrição pode chegar
entre duas metades de uma frase; o LiteParse não extrai imagens aninhadas em um
objeto de formulário; seus bytes de imagem são reamostrados para o tamanho em que a página as desenha.
O Docling recorta imagens em 144 dpi, pode fundir imagens que se tocam, e dá a uma
imagem em um documento Word nenhuma posição de página (ela é colocada na página 1). O Docling não
detectou imagens que um PDF apenas coloca como imagens simples em nossos testes.

O Docling envia imagens dentro de seu resultado, de modo que uma coleção que descreve imagens
transfere e mantém mais: cerca de 90 MB para um documento de 40 páginas com 30 imagens. O
worker recusa um resultado maior que `DOCLING_MAX_RESULT_MB` (padrão 256) e
referencia a configuração; veja [Configuração](configuration.md).

Uma imagem pode carregar duas coisas que seu documento diz sobre ela. Um **link** desenhado sobre
ela, pelo menos metade da área do link na imagem, como uma página web liga uma
miniatura a seu arquivo em tamanho completo, é escrito na tag como `link="https://…"` pela
[regra de links](#links-in-indexed-text), quando tem no máximo 300 caracteres: a tag é
incorporada inteira, de modo que um mais longo é deixado de fora. Uma página cujas imagens e links levariam
mais de um milhão de comparações para corresponder não dá a nenhuma imagem um link.

O **texto alternativo** de um PDF marcado para uma figura (`/Alt`, no máximo 500 caracteres)
é enviado ao modelo com a imagem como a descrição do autor, que pode estar
errada; a resposta do modelo ainda é a descrição. O PyMuPDF corresponde o texto alternativo
à imagem pelo lugar, o LiteParse pela ordem quando uma página tem tantas figuras marcadas
quanto imagens e elas estão em uma coluna ou uma linha; imagens lado a lado em
várias linhas não recebem nenhum, já que a ordem da árvore poderia correspondê-las de qualquer forma.

Uma página PyMuPDF cujas imagens e figuras marcadas levariam mais de um milhão de comparações
para corresponder não dá a nenhuma imagem seu texto alternativo.

Uma descrição é mantida para a imagem e seu texto alternativo juntos, de modo que
a mesma imagem sob outro texto alternativo é descrita novamente.

#### Quando uma imagem não pode ser descrita { #when-a-picture-cannot-be-described }

| O que deu errado | O que acontece |
|-----------------|--------------|
| O provedor estava brevemente indisponível: um timeout, um limite de taxa, um erro de servidor (depois de suas próprias novas tentativas) | A imagem é enviada novamente, até três tentativas, com poucos segundos de intervalo. Se todas as três falharem, ela não recebe descrição; as outras ainda são descritas |
| O modelo rejeitou esta imagem | Ela não recebe descrição e não é enviada novamente; as outras ainda são descritas |
| O modelo respondeu com nada | Essa imagem não recebe descrição e não é contada como com falha |
| O modelo não pode ser usado de forma alguma: uma chave rejeitada, um modelo que não existe ou não aceita imagens, uma cota esgotada | O documento falha com esse motivo e **não** é repetido. Uma sincronização para no primeiro documento assim e seu log referencia a causa. Um modelo que não é encontrado ou não aceita imagens é nomeado como tal, de modo que escolha um que leia imagens |
| Uma recusa de orçamento ou um erro da própria plataforma | O documento falha, como qualquer outra falha |

Um documento concluído cujas imagens não foram todas descritas mostra **Imagens não
descritas: 2 de 6** sob seu status na página da base de conhecimento, e a API de documentos
retorna `ingestion_warnings.image_description` com `failed` e `total`. Uma imagem que o parser encontrou, mas não pôde extrair, também conta como ausente.

Se você pode editar o documento e seu original está armazenado, escolha **Tentar novamente descrições ausentes**
sob o aviso, ou chame `POST /rag/documents/{id}/retry-pictures`.
O worker lê o original com suas configurações salvas e reutiliza as descrições
que tem. Um conjunto alterado de imagens ou descrições em cache insuficientes podem parar
a nova tentativa. Se mais imagens forem descritas, o worker reindexa o documento
e atualiza a contagem. Caso contrário, o índice anterior e o aviso permanecem no lugar.
Cobranças de modelo e embedding podem se aplicar.

#### Tamanho mínimo e máximo de imagem { #minimum-and-maximum-picture-size }

`image_description.prompt` é o que é perguntado ao modelo sobre cada imagem. O
prompt integrado pede tudo que a imagem mostra, pequenos detalhes incluídos: seu
tipo, todo seu texto palavra por palavra, cada valor de um gráfico ou tabela com seu rótulo
e unidade, como as partes de um diagrama se conectam, e o que uma foto mostra. Ele pede o
mais importante primeiro, em frases simples, dentro de 4.000 caracteres, porque a
descrição é indexada como uma linha cortada no tamanho do trecho.

`image_description.min_image_area_percent` (padrão `0.5`, de `0` a `100`) pula
imagens desenhadas menores que essa parcela de sua página antes de serem descritas:
marcadores, ícones e linhas. `0` descreve tudo.

`image_description.max_image_area_percent` (padrão `90`, de `0` a `100`) pula
imagens desenhadas sobre mais que essa parcela de sua página: um fundo de página inteira ou uma
página digitalizada atrás de seu próprio texto custa uma chamada ao modelo e repete o que a página
já diz. Uma página sem texto próprio mantém tal imagem, porque é tudo que
a página diz: uma exportação que é uma imagem por página, ou uma digitalização lida com OCR desligado.
`100` descreve cada imagem.

Ambos se aplicam a PyMuPDF, LiteParse e Docling, que todos informam onde uma imagem está;
o console mostra uma página com imagens familiares marcadas descritas ou puladas nos
valores escolhidos, e a prévia de upload lista as puladas como pequenas demais ou grandes demais.

#### Descrições e imagens mantidas { #kept-descriptions-and-pictures }

Imagens são descritas **uma depois da outra**, e cada descrição é salva no
momento em que o modelo a dá. Um documento que falha depois, ou é repetido ou
reindexado, descreve apenas as imagens ainda ausentes. Uma resposta é arquivada sob
os bytes da imagem, o modelo, o endpoint que o serve e o prompt e configurações do modelo,
de modo que alterar qualquer um deles descreve as imagens novamente. Falhas nunca são armazenadas em cache.
Quando algumas imagens falham, o cache também marca respostas vazias bem-sucedidas para que
uma nova tentativa pule essas imagens. Uma falha de OCR durante uma nova tentativa mantém o índice anterior.

Cada imagem descrita também é armazenada, no armazenamento de arquivos da implantação, sob
o id que sua tag carrega. A ferramenta `view_picture` da capacidade de conhecimento abre uma
imagem por esse id: o modelo vê a imagem e o chat a mostra com seu
documento e página. Um agente abre apenas imagens de documentos que sua própria busca pode
acessar. O visualizador de documentos mostra a imagem armazenada ao lado de sua descrição.
Uma resposta pode mostrar uma imagem em seu texto como `![caption](picture:<id>)`; ela é
servida em `/api/v1/rag/pictures/<id>` para qualquer pessoa que pode ler sua base de conhecimento.

Descrições e imagens pertencem a seu documento e são excluídas com ele, sua
base de conhecimento ou sua organização. Uma sincronização abre um novo documento a cada execução, de modo que
documentos sincronizados descrevem suas imagens novamente. Uma cópia que `view_picture` mostrou em
uma conversa é da própria conversa e permanece com ela.


## A partir de um canal { #from-a-channel }

Um arquivo enviado a um bot do Slack, Teams, Telegram ou Mattermost entra aqui, não ao lado daqui.
O adaptador o busca com a própria credencial do bot, ele passa pela mesma
validação que um upload do navegador, e se torna a mesma linha `ChatFile` — de modo que o
roteamento acima se aplica inalterado e um canal não pode se tornar o caminho leniente.

O que difere é apenas como uma recusa parece: não há formulário para mostrar um erro
nele, de modo que um arquivo grande demais ou de um tipo não suportado é nomeado na
resposta do bot. Veja [Canais](channels.md#files).

## Recapitulação { #recap }

- Um upload responde **202** e é indexado no worker, entregue com
  `spawn_after_commit` para que a linha seja durável antes que qualquer coisa a procure.
- A análise e E/S de bytes rodam em um **pool dedicado limitado**, nunca o executor compartilhado
  que também carrega hashing de senhas.
- **Uma tabela por coleção**, criada em tempo de execução, detida por nada no Alembic —
  e o nome tem de estar livre, porque o namespace vetorial é global à implantação.
- Cada fluxo do worker constrói e **descarta seu próprio engine**. Um erro de conexão
  no meio de um lote grande é esta forma.
- **Uma credencial é um teto; a configuração não é.** Vincular um token amplo a uma
  coleção publica aquilo a que ele possa ter acesso para todos que podem ver a
  coleção.
