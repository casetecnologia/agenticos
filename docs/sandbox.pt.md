---
source_sha: "416abf973d1e"
---

# A sandbox { #the-sandbox }

Um contêiner no qual um agente pode escrever arquivos e executar comandos.

É assim que uma execução (run) lê a planilha que alguém anexou, plota algo, clona um
repositório ou mantém anotações entre mensagens.

!!! info "Ambientes gerenciados lançados"

    O AgenticOS usa o cliente publicado `pydantic-ai-backend` e a imagem `ghcr.io/vstorm-co/sandboxd` na versão `0.3.0`. O Compose baixa a imagem lançada; nenhuma compilação a partir do código-fonte no Git é necessária. Execute a versão correspondente do daemon em hosts externos antes de habilitar sessões gerenciadas de Browser ou Computer. Mantenha o lock congelado do Python e a versão da imagem do serviço juntos ao atualizar.

!!! danger "Esta é a única parte da plataforma que executa código que ninguém aqui escreveu"

    É por isso que esta página dedica tanto tempo ao que *contém* uma sandbox quanto ao
    que há dentro de uma.

Esta página é o quadro completo: o que é executado onde, o que é uma sessão, quais
ambientes um agente pode pedir e como mudá-los, o que isola uma
organização de outra e por quanto tempo qualquer parte disso sobrevive.

[Configuração](configuration.md#the-services-own-settings) é a
referência variável por variável.

Implantações Podman usam o [caminho manual do provedor Docker Compose](deploy.md#podman-support),
com um override adicional para permissões de socket e workspace da sandbox. O
início rápido suporta Docker; `podman-compose` 1.6.0 não é suportado.

## O que é executado onde { #what-runs-where }

Três processos, e o arranjo é o modelo de segurança:

```mermaid
flowchart LR
    B["app - the API<br/><i>no docker.sock</i>"] -->|HTTP + SANDBOXD_TOKEN| S["sandboxd<br/><i>holds /var/run/docker.sock</i>"]
    S -->|start a container| D[["the host's Docker daemon"]]
    D --> C["a session's container<br/><i>a sibling of sandboxd, not a child</i>"]
```

- **O contêiner da API não tem acesso a nenhum socket do Docker.** Essa é toda a razão pela qual
  o `sandboxd` é um serviço separado em vez de uma chamada de biblioteca: executar um contêiner
  requer o daemon, e ter acesso ao daemon é equivalente a root no host.
- **O `sandboxd` tem acesso ao socket e pede ao daemon _do host_** que inicie um
  contêiner. Portanto, uma sandbox é um **contêiner irmão** do `sandboxd`, não um contêiner dentro
  dele. Não há Docker-in-Docker aqui, nada é `--privileged` e nenhum daemon aninhado
  é executado.
- É por isso que o diretório do workspace (espaço de trabalho) é montado por bind **no mesmo caminho em ambos os
  lados**: o `sandboxd` o cria, depois pede ao daemon que o monte, e o daemon
  resolve esse caminho no host. Um volume nomeado, ou um caminho que existe apenas dentro do
  contêiner do `sandboxd`, é recusado com `mounts denied`.

O `sandboxd` é o servidor do [`pydantic-ai-backend`](https://github.com/vstorm-co/pydantic-ai-backend),
distribuído como `ghcr.io/vstorm-co/sandboxd`; o backend fala com ele por HTTP com
o token em `SANDBOXD_TOKEN`. Os outros backends de sandbox — conexões `daytona`, `e2b`
e `boxd`, e `state` — são serviços hospedados e um documento no Postgres, e
nenhum deles envolve nada do acima; nem o próprio computador da pessoa
(veja [Além do sandboxd](#beyond-sandboxd)).

O `sandboxd` também pode ser executado em uma máquina própria, longe da API e do
banco de dados, como uma segunda conexão ao lado da local:
[Execute sandboxes em sua própria máquina](howto/remote-sandbox.md).

### Arquivos de projeto ao vivo na sandbox do agente { #live-project-files-in-the-agent-sandbox }

Um host sandboxd 0.2.40 que optou por isso expõe arquivos de projeto selecionados dentro de um contêiner privado de agente de conversa/execução em `/project/<immutable lease UUID>`. O agente
mantém sua imagem, pacotes e seu próprio workspace. `PROJECT_DIR` é injetado em cada
comando; caminhos relativos ainda usam o workspace comum do agente. Os dados do projeto são
servidos ao vivo por meio do gateway autenticado, incluindo projetos de arquivos armazenados,
em vez de copiados para o agente. Um executor de projeto explicitamente selecionado permanece
uma opção separada.

Habilite `SANDBOXD_FILESYSTEM_GATEWAY_URL` e
`SANDBOXD_FILESYSTEM_EXPORT_IMAGE`, pertencentes ao operador, juntos, com contêineres retidos e uma raiz de
workspace durável. A imagem do exportador é a mesma versão fixada do sandboxd que o SDK.
A URL do gateway termina em `/api/v1/project-filesystem` e deve ser acessível tanto a partir do
sandboxd quanto de sua ponte auxiliar privada. Uma origem de API HTTPS acessível funciona; um
nome de host interno do Compose, como `api`, não está disponível nessa ponte isolada.
`host.docker.internal:<port>` requer uma API vinculada a uma interface acessível a partir do
Docker; uma porta publicada de produção somente em loopback não atende a essa condição.

Para o Compose, adicione `-f docker-compose.project-filesystem.yml` depois dos arquivos base e de proxy ao habilitar montagens ao vivo. `scripts/deploy.sh` materializa o mesmo overlay fora do checkout quando ambas as configurações estão presentes, preservando a reversão para alvos mais antigos, e recusa configuração parcial. Somente o sandboxd recebe uma ponte de saída separada; a rede privada de dados, o isolamento do agente e a ausência de portas publicadas do supervisor permanecem inalterados.

O recurso fica desativado até ser configurado. Os clientes não podem escolher caminhos do host, imagens
ou endereços de gateway. O auxiliar não tem portas publicadas, o agente nunca entra em sua
ponte de controle e não recebe dispositivo FUSE nem privilégios extras de montagem. Sessões existentes
não montadas requerem recuperação/recriação explícita, preservando seus próprios arquivos.
Escopos e provedores não suportados recusam comandos de projeto em vez de usar silenciosamente
arquivos diferentes. Uma reinicialização do auxiliar torna obsoletos os handles NFS antigos e para o
agente até a recuperação explícita do sistema de arquivos; ela não inicia um substituto vazio.

O armazenamento nativo de projeto requer atributos estendidos duráveis e hard links atômicos;
armazenamento Linux verificado e o provedor de estado apoiado em banco de dados são suportados. Montagens bind do macOS
podem recusar os requisitos nativos. Symlinks e mudanças de propriedade não são
suportados. Veja [Projetos](projects.md#what-an-agent-gets-in-a-project) para acesso ao lease ao vivo
e o executor de projeto explícito opcional.

### O serviço e o backend são atualizados juntos { #the-service-and-the-backend-move-together }

O serviço e o cliente do backend vêm da mesma versão do `pydantic-ai-backend`,
e um cliente chama rotas que somente sua própria versão serve. Portanto, cada
arquivo compose fixa a imagem exatamente na versão em `backend/uv.lock`, e um
teste do backend falha quando os arquivos compose ou o inventário de licenças referenciam outra.
Atualize o lock, os arquivos compose e o inventário em uma única mudança. Uma nova fixação é
uma tag que o host ainda não tem, de modo que `make dev` e `scripts/deploy.sh` a baixam
na próxima inicialização.

A fixação vive no checkout, não em `AGENTICOS_VERSION`, de modo que um host que fixa
ou reverte o backend manualmente também faz checkout da tag daquela versão
([Fixe uma versão](deploy.md#the-images)). Uma instalação sem checkout, como
`scripts/quickstart.sh` configura uma, baixa o `docker-compose.yml` daquela versão
em vez disso ([Instalação](install.md)).

O atualizador do host carrega uma nova fixação com sua versão. Ele recusa uma imagem que
difere do lock da versão, uma versão que muda os volumes,
portas ou usuário do serviço, e um exportador de projeto ao vivo deixado em outra versão
([guia do operador](https://github.com/vstorm-co/agenticos/tree/main/deploy/updater#sandbox-service-versions)).

O estado retido permanece no host durante a mudança:
alternar entre 0.3.0 e 0.4.0 com contêineres retidos manteve os arquivos de um
workspace nomeado, seu home persistente e um perfil retido do Browser em ambas as
direções. Tokens de sessão emitidos antes de o serviço ser recriado são recusados
depois; a plataforma mantém apenas ids de sessão e se reconecta com o próprio token da
conexão.

Uma tag móvel quebrou isso antes (#2484). Um `sandboxd:0.2` em cache servia uma API mais antiga
do que a que o cliente falava, e cada comando falhava como `sandboxd session '…' is
gone`, embora a sessão estivesse viva. A plataforma agora distingue os dois. Quando
um 404 carrega o `{"detail":"Not Found"}` puro do FastAPI em vez do próprio
`No such session` do serviço, ela lê o índice do serviço em `/`. Se o índice não tiver uma
rota de que o cliente precisa, a chamada de ferramenta falha e ao agente é dito:

```text
The sandbox service does not serve /sessions/{session_id}/run,
/sessions/{session_id}/runs/{run_id}/stop - its version does not match this
platform (expected <version>). Run ghcr.io/vstorm-co/sandboxd:<version> and
redeploy it
```

A mesma verificação trata um `409` ao anexar uma referência de sessão salva antes
da atualização: um serviço antigo pode rejeitar essa referência mesmo que a sessão
ainda exista. Somente um endpoint ausente confirmado transforma o conflito em uma incompatibilidade de versão;
conflitos comuns e índices indisponíveis mantêm seu erro original.

A mensagem omite o endereço do serviço, que membros e o modelo podem
não ter permissão para ver; o backend o registra como `sandboxd_version_mismatch`. A
sessão não é relatada como perdida, mas a conversa esquece sua referência registrada
a ela: um serviço mais antigo se recusa a se anexar a uma sessão viva por
referência. O próximo turno abre a sessão pelo nome, de modo que, após a atualização, a
conversa retoma a mesma sessão se o serviço a manteve.

`agenticos cmd doctor` faz a mesma verificação contra cada conexão registrada,
e referencia a imagem a executar. Reimplante a stack que executa o
serviço: `scripts/deploy.sh` em produção (ele inicia o perfil `sandbox` quando
`SANDBOXD_TOKEN` está definido), `make dev` em um laptop. `make prod` não mexe no serviço, porque não inicia esse perfil; em uma stack iniciada dessa forma,
baixe e recrie-o você mesmo:

```bash
docker compose --env-file backend/.env -f docker-compose-prod.yml --profile sandbox pull sandboxd
docker compose --env-file backend/.env -f docker-compose-prod.yml --profile sandbox up -d sandboxd
```

!!! danger "O token é equivalente a root"

    Quem quer que o detenha pode iniciar contêineres naquele host. Trate-o como o socket do Docker
    diante do qual ele está.

`make sandbox-token` gera um em `backend/.env` uma vez e o mantém intacto depois, porque regenerá-lo deixa órfão cada workspace que o serviço está
atualmente mantendo. É também por isso que o próprio painel do serviço está desligado (`SANDBOXD_UI_ENABLED: 0`): aquela página
pede a um humano que cole o token em um navegador.

## O workspace de um novo agente { #a-new-agents-workspace }

Um novo agente começa com um workspace que sua organização pode publicar. O workspace de
contêiner do modelo inicial é mantido quando a organização tem uma conexão de sandbox
padrão, ou quando esta implantação executa o `sandboxd` e a organização tem
um proprietário sob o qual registrar uma — a primeira publicação configura essa conexão.
Caso contrário, o agente começa no workspace armazenado `state`: arquivos sem shell,
que não precisa de nada, de modo que um novo agente publica em uma implantação sem serviço de
sandbox.

O catálogo de capacidades a partir do qual o Builder (construtor) começa e uma instalação de modelo perguntam
isso por organização, e a resposta é mantida por um minuto. Um `sandboxd` que
deveria responder e não responde é registrado como `sandbox_service_not_answering`, e o
agente começa em `state`. Um agente que já está salvo mantém sua especificação (spec).

Uma publicação recusada por falta de uma sandbox oferece uma correção ao lado do motivo.
**Mudar o workspace para Arquivos** reescreve o rascunho para o workspace `state`,
salva-o e o verifica novamente. **Parar de compartilhar o que este agente não pode compartilhar** faz o
mesmo para uma lista de compartilhamento de delegação que referencia uma capacidade que o agente não detém mais,
e também retira `subagents` dela, o que um delegado nunca herda. Nenhuma das duas publica: isso continua sendo um clique próprio. Os códigos viajam em
`details.fixes` da recusa (veja [arquitetura](architecture.md#a-refusal-that-names-a-field)).

## Uma sessão, e o que compartilha uma { #a-session-and-what-shares-one }

!!! abstract "Um contêiner por sessão, nunca um para todo mundo"

    O que a chave de uma sessão incorpora — escopo, organização, tipo de backend e host —
    é exatamente o que decide quais execuções compartilham um contêiner e um diretório.

Uma sessão é identificada por uma chave que o backend deriva, e essa chave é o que decide
o que é compartilhado:

```
xc-4f2a91c8-7b3e5d10-9c1f…      backend · scope · organization · host · subject
^^                              `x` a container service, `d` a document; `c` the conversation scope
```

O **escopo** é um campo da spec do agente — `run`, `conversation`, `channel`,
`user` ou `agent`. Portanto, `conversation`, a escolha usual, significa um contêiner e um
diretório por chat; `agent` significa que toda execução daquele agente compartilha um.

`user` é o da própria pessoa conectada, de modo que uma execução substituindo alguém não tem nenhum:
o visitante de um widget e o disparo de um gatilho são recusados em vez de receberem o
workspace do publicador ou do criador — a menos que o gatilho
[seja executado como seu criador](concepts.md#unless-its-creator-lets-it-run-as-them).

A chave também é o **nome** da sessão no host — o id de uma sessão do `sandboxd`, o
nome de uma sandbox Daytona — de modo que toda execução de um escopo a abre por esse nome: a primeira
a cria e as outras se anexam, incluindo as simultâneas, e nada precisa
registrar o próprio id de um provedor antes que a segunda execução possa encontrá-la.

**Depois que uma sessão foi aberta, uma execução posterior apenas se anexa a ela.** A linha do
workspace a registra quando a execução que a abriu termina, e a próxima execução pede ao host
aquela sessão em vez do nome. Uma sessão cujos arquivos foram expurgados — removida por
`SANDBOXD_WORKSPACE_TTL`, um host reconstruído — é então relatada ao agente como desaparecida,
em vez de ser silenciosamente substituída por uma vazia na qual ele continuaria. A linha
a esquece no fim daquela execução, de modo que o turno seguinte inicia uma sessão nova.

Incorporados à chave também: qual **tipo de backend** e qual **host** o
workspace vive. Um documento `state` e o volume de um contêiner não são a mesma
coisa vestindo nomes diferentes, e nem duas instalações do `sandboxd` —
registrar um segundo host e marcá-lo como padrão da organização costumava mover
cada workspace existente sem que ninguém editasse uma spec.

O que separa um tenant (organização) de outro:

- um **contêiner próprio** e um **diretório de host próprio** por sessão;
- chaves de sessão são derivadas de `uuid4`, portanto são inadivinháveis — o prefixo legível da
  organização é para ler um painel, **não** o limite;
- a verificação de organização em cada linha que produz essas chaves, que é o que o
  limite realmente é;
- `tenant` (o id da organização) enviado quando a sessão abre, que o serviço
  conta contra `SANDBOXD_MAX_SESSIONS_PER_TENANT` (10) dentro de um conjunto de
  `SANDBOXD_MAX_SESSIONS` (20) — de modo que uma organização não pode tomar a instalação.
  Acima do teto, o serviço recusa com `already holds 10 of 10`.

### Seu relógio é o da pessoa { #its-clock-is-the-persons }

Uma imagem de sandbox mantém UTC. Para que `date`, o `datetime.now()` de um script e o horário de
modificação de um arquivo leiam a hora da pessoa para quem uma execução é, cada comando que as
ferramentas do agente executam ali — o shell, a execução de código, o agente de codificação, a área de trabalho do uso de computador — recebe `TZ` definido para uma zona IANA, escolhida quando a execução começa:

1. o próprio `time_zone` do agente, quando ele referencia uma zona em vez de `system` ou `user`;
2. a zona da pessoa: o que seu navegador relatou para este chat, ou aquela salva
   em sua conta;
3. o [`TIMEZONE`](configuration.md) da implantação, `UTC` a menos que um operador o defina.

A zona viaja em cada comando, não com o contêiner: o `sandboxd` não aceita nenhuma
configuração de contêiner de um cliente, e uma sessão pode servir execuções para pessoas em
zonas diferentes. Um comando que define `TZ` ele mesmo mantém o seu. Somente um nome grafado
como o banco de dados tz o grafa é usado, já que os arquivos de zona do contêiner são
sensíveis a maiúsculas e minúsculas e um `TZ` desconhecido é lido como UTC sem uma palavra. O próprio computador da
pessoa permanece inalterado; ele já mantém sua hora.

O [navegador web](reference/capabilities.md#browser-automation) relata a mesma zona
quando seu próprio `timezone` está vazio. Um navegador ou área de trabalho mantido aberto com um chat privado
não é aberto pela execução, de modo que mantém seu próprio relógio.

## Quais ambientes um agente pode pedir { #which-environments-an-agent-may-ask-for }

**Dois runtimes são distribuídos, e eles são definidos neste repositório** —
`backend/app/core/catalog/sandbox_runtimes.json`:

|                   | `workbench` — 1,93 GB, compilado em cerca de 65 s em um host aquecido                                                                                |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Construído sobre          | `python:3.12-slim`                                                                                                                       |
| Linguagens         | Python 3.12; Node 24.19.0 LTS com npm 11 e `tsx` para TypeScript                                                                       |
| Agentes de codificação     | Claude Code 2.1.288 e Codex 0.160.0, para o [agente de codificação](reference/capabilities.md#coding-agent)                                    |
| Ferramentas             | `git`, `curl`, `ripgrep`, `fd`, `jq`, `less`, `procps`, `unzip`, `zip`, `uv`, `pdftotext`/`pdfinfo`                                      |
| Leitura           | **liteparse** (`lit`) — PDFs e imagens para texto ou markdown, OCR incluído; `poppler-utils` para o caminho rápido da camada de texto e uma contagem de páginas |
| Documentos         | `pypdf`, `python-docx`, `openpyxl`, `python-pptx`, `reportlab`; **LibreOffice** headless para conversão e os formatos legados           |
| Dados              | `pandas`, `duckdb`, `tabulate`                                                                                                           |
| Gráficos e imagens | `matplotlib` (Agg), `pillow`                                                                                                             |
| Web               | `httpx`, `requests`, `beautifulsoup4`, `lxml`, `markdownify`                                                                             |
| Outro             | `pyyaml`                                                                                                                                 |
| Memória            | 2 GiB                                                                                                                                    |
| Rede           | sim                                                                                                                                      |

|          | `desktop` — para [uso de computador](reference/capabilities.md#computer-use)                        |
| -------- | --------------------------------------------------------------------------------------------- |
| Construído sobre | `python:3.12-slim`                                                                            |
| Área de trabalho  | Xvfb no display `:0`, XFCE, Firefox ESR; `xdotool` e `scrot`, que a conduzem e fotografam |
| Ferramentas    | `git`, `curl`, `jq`, `procps`, `unzip`                                                        |
| Memória   | 2 GiB                                                                                         |
| Rede   | sim, para que o navegador nele possa abrir uma página                                                     |

Dois em vez de oito, e a razão é o `prewarm`: o serviço compila **cada**
entrada de sua lista de permissões quando inicia, de modo que oito aliases são oito `pip install`s em
uma inicialização que ninguém está observando, oito imagens em cache no host, e um agente a quem se pediu
para ler um PDF recebendo qualquer alias que sua spec por acaso nomeasse. O `workbench` é
construído para ser a resposta a _escreva e execute algum código, leia o que o usuário anexou,
plote-o, busque uma página_, e, por ser o primeiro da lista, é o que obtém um agente que não referencia nenhum runtime.

O `desktop` é a única coisa que o `workbench` não pode ser: uma tela para um agente
com `computer_use` olhar e clicar. Sua área de trabalho inicia na primeira
captura de tela da execução, não com o contêiner.

Até o #1040, este catálogo era o `BUILTIN_RUNTIMES` da biblioteca de sandbox:
quinze receitas, das quais um `sandboxd` iniciado por este projeto permitia três. Isso
também significava que adicionar um pacote a uma imagem era uma versão de uma dependência, um
aumento de versão e uma fixação.

### O que há nele, e o que deliberadamente não há { #what-is-in-it-and-what-is-deliberately-not }

Medido em `python:3.12-slim` (205 MB), arm64:

- **O liteparse vem do `pip`, e essa é toda a resposta.** A wheel tem
  13,8 MB, carrega o binário Rust e a CLI `lit`, não tem **nenhuma dependência
  Python** e inclui OCR — medido em 1,3 s para um PDF de uma página com OCR
  e 79 ms para um PNG. Portanto, `cargo install` (um toolchain Rust), o pacote npm (uma
  segunda cópia do mesmo binário) e a compilação WASM (para navegadores) não compram
  nada aqui.
- **LibreOffice, com +683 MB, e vale a pena.** Ele compra três coisas que nada
  mais aqui faz: o `lit` pode ler os formatos legados `.doc`, `.xls` e `.ppt`,
  que é o que um usuário de negócios realmente anexa; `soffice --headless
--convert-to pdf deck.pptx` renderiza um deck que o agente construiu com `python-pptx`,
  que é como uma apresentação se torna algo que uma pessoa pode abrir; e
  `--convert-to png` transforma um slide em uma imagem que o agente pode ler de volta e
  _olhar_, já que `read_file` é multimodal aqui. Cerca de um segundo por documento
  depois do primeiro. Writer e Calc são +135 MB daqueles 683 e estão dentro por um
  motivo: conversão de escritório que funcionasse para apresentações e não para documentos
  seria uma exceção no produto e uma exceção no prompt.
- **Só funciona porque o runtime é _compilado_.** O LibreOffice cria um perfil de usuário
  na primeira execução, de modo que precisa de uma conta real com um home gravável — que
  o construtor cria quando `SANDBOXD_SANDBOX_UID` está definido (`useradd --uid 10001
--create-home`). Execute a mesma imagem como um uid puro sem entrada no passwd e
  cada conversão falha com `User installation could not be completed`. É também
  por isso que um runtime `image` pronto não pode simplesmente adicionar o LibreOffice: as duas
  decisões são uma decisão.
- **Node do nodejs.org, não do apt.** O `nodejs npm` do Debian tem +398 MB e
  distribui o npm 9; o tarball oficial tem +239 MB _e_ é atual — e o Node 20, que
  esta receita fixou primeiro, está em fim de vida desde abril de 2026. A arquitetura é
  detectada no comando, porque o mesmo catálogo compila em amd64 e arm64.
- **`poppler-utils` (+67 MB) ao lado do liteparse, não em vez dele.** O `lit` é o
  melhor leitor — layout, tabelas, markdown — e o `pdftotext` é o mais rápido em um
  PDF que já tem texto: um livro de 120 páginas em menos de um segundo. O `pdfinfo` é por que ele
  está realmente aqui, porque uma contagem de páginas em milissegundos é o que transforma "extraia este
  livro" em um plano.
- **O OCR é o custo que importa, e ele é medido.** O `lit` faz OCR apenas de páginas sem
  camada de texto, de modo que 120 páginas geradas custam uma fração de segundo — mas uma
  página _escaneada_ custa **8,8 s**, de modo que uma digitalização de 300 páginas leva cerca de 44 minutos contra um
  teto de comando de 300 segundos: morta, sem nada para mostrar. `--target-pages 1-40`
  a limita (três páginas escaneadas em 1,6 s), e `--no-ocr` em uma digitalização **tem sucesso e
  retorna 179 bytes** — uma resposta silenciosa quase vazia, que é a pior das duas
  falhas. Ambas estão no briefing abaixo, porque este é exatamente o pedido que um
  usuário faz: "resuma este livro".
- **Sem `build-essential` (+94 MB) e sem `scikit-learn`/`scipy` (~200 MB).** Ambos
  estão a um `uv pip install` de distância em um runtime que tem rede. O custo de deixá-los
  de fora é uma instalação na primeira vez; o custo de incluí-los é pago por cada
  host em cada inicialização.
- **`requests` ao lado de `httpx`, e `tabulate` ao lado de `pandas`**, com meio
  megabyte entre eles: um modelo escreve `import requests` e `df.to_markdown()`
  de memória muscular, e nenhum dos dois vale um script falho e uma nova tentativa.
- **`tzdata` e `fonts-dejavu-core`** estão na camada apt porque o `python:slim`
  não tem nenhum dos dois, de modo que o `zoneinfo` levanta erro e o `PIL.ImageDraw.text` não pode carregar uma fonte —
  ambos verificados antes e depois.
- **`env_vars` em vez de um hábito.** `MPLBACKEND=Agg`, `PYTHONUTF8=1`,
  `PYTHONUNBUFFERED=1`, `PYTHONDONTWRITEBYTECODE=1` são propriedades da imagem;
  uma execução que tem que se lembrar delas é uma execução que não se lembrará.

### Ao modelo é dito tudo isso { #the-model-is-told-all-of-this }

Um contêiner é inútil para um agente que não sabe o que há nele.

Antes do #1040, um agente a quem se pediu um gráfico fazia `import plotly`, e um a quem se entregou um PDF
escrevia seu próprio extrator ao lado do `lit` que o lê — cada um aprendendo
o contrário falhando dentro do pedido de alguém.

**E a ele é dito como trabalhar, não apenas o que está instalado.**

A instrução que ganha seu lugar é aquela que nada mais pode ensinar: _não
leia um arquivo grande para percorrê-lo_. Extraia-o uma vez para um arquivo de texto, `rg -n` para
os lugares que importam, `sed -n '400,460p'` para ler um.

Um livro tem milhares de linhas e uma resposta precisa de dezenas delas. Um modelo que puxa
tudo para seu próprio contexto gasta o orçamento da execução em páginas sobre as quais ninguém perguntou.
O mesmo parágrafo carrega as duas armadilhas de OCR acima, porque um livro escaneado
é onde ambas caem de uma vez.

Portanto, cada execução em um runtime que esta implantação distribui tem um parágrafo anexado às suas
instruções: qual runtime ela obteve, a lista de pacotes, a linha do `lit`, o que
o `soffice` converte, a única lacuna (sem compilador C) e se ela tem rede.

Ele é **composto a partir do catálogo**, não escrito ao lado dele. O `runtime_briefing`
lê a lista de pacotes da definição, de modo que um pacote adicionado ao arquivo chega
ao prompt na mesma edição que chega à imagem. Somente o que não pode ser derivado é
prosa, na lista `briefing` da entrada.

Duas consequências que vale conhecer:

- Ele é anexado **por execução**, da forma como o prompt de um vínculo de canal é, porque qual
  runtime uma execução obtém é resolvido a partir da spec, da conexão e do host quando a
  execução começa. A spec publicada é mantida intacta.
- Um alias que esta implantação **não** distribui não recebe parágrafo. Um host iniciado com
  uma lista de permissões própria não é um cujas imagens podemos honestamente descrever, e um
  prompt que adivinha é pior do que um prompt que é silencioso.

### Mudando-o { #changing-it }

```bash
$EDITOR backend/app/core/catalog/sandbox_runtimes.json
make sandbox-runtimes          # writes SANDBOXD_RUNTIMES into all three compose files
docker compose up -d sandboxd  # prewarm rebuilds what the list now names
```

Uma entrada é uma de duas formas, nunca ambas:

```json
{
  "alias": "workbench",
  "description": "What it is for - shown in the connection dialog",
  "base_image": "python:3.12-slim",
  "setup_commands": [
    "apt-get update && apt-get install -y --no-install-recommends git"
  ],
  "packages": ["pillow"],
  "mem_limit": "2g",
  "needs_network": true
}
```

| Campo            |                                                                           |
| ---------------- | ------------------------------------------------------------------------- |
| `alias`          | O que uma spec referencia. Letras minúsculas, `[a-z][a-z0-9-]*`                          |
| `description`    | Mostrada no `Default runtime` da caixa de diálogo de conexão. Diga para que ele serve  |
| `image`          | Uma imagem pronta. Inicia no tempo que um pull leva, e não instala nada |
| `base_image`     | Compilada uma vez no primeiro uso e em cache depois — a forma que pode instalar     |
| `setup_commands` | Shell no momento da compilação, antes dos pacotes: uma camada apt, um instalador      |
| `packages`       | `pip`, instalado no momento da compilação. Precisa de uma `base_image`                      |
| `env_vars`       | Definidas em cada contêiner neste runtime — `MPLBACKEND`, `PYTHONUTF8`       |
| `briefing`       | Frases que são ditas ao modelo e que não podem ser derivadas dos campos acima  |
| `mem_limit`      | A própria sintaxe do Docker (`2g`). Ausente, `SANDBOXD_MEM_LIMIT` se aplica          |
| `needs_network`  | Se uma **sessão** nele obtém uma rede. Uma compilação sempre tem uma        |

Quatro coisas que o arquivo não deixará você errar, ou que morderão se você pular
esta seção:

- **`image` e `base_image` são exclusivas**, e uma lista `packages` ou
  `setup_commands` em uma entrada `image` é recusada na importação. Aceita, ela
  seria um runtime cujos pacotes estão no catálogo, no arquivo compose, e
  não no contêiner.
- **A primeira entrada é o padrão** para um agente cuja spec não referencia nenhum runtime, de modo que
  a ordem do arquivo é estrutural.
- **`network_mode` não é herdado.** `SANDBOXD_NETWORK_MODE` é de todo o serviço e
  cada arquivo compose distribuído o define como `none`, de modo que uma entrada que instala qualquer coisa
  em tempo de execução precisa de uma rede própria. `needs_network` é essa decisão, tomada
  uma vez onde os pacotes estão em vez de lembrada por arquivo compose; perdida, a
  falha é um agente cujo `uv pip install` expira.
- **Uma entrada malformada para a implantação**, deliberadamente — o catálogo é
  validado na importação em vez de no primeiro uso, porque um seletor com um buraco nele
  é descoberto por um usuário.

### Por que o valor também está nos arquivos compose { #why-the-value-is-also-in-the-compose-files }

`SANDBOXD_RUNTIMES` é o **único** canal pelo qual o serviço aceita runtimes. Um
arquivo compose não pode chamar um comando, de modo que o valor ali é uma cópia gerada, e
a única pergunta que vale responder é se ela pode divergir:
`backend/tests/test_sandbox_runtime_catalog.py` falha quando uma divergiu, informando o
arquivo e dizendo a você para executar `make sandbox-runtimes`.

Gerado _para dentro de_ um arquivo rastreado em vez de lido de um arquivo lateral na inicialização,
porque `docker compose up` tem que funcionar sem gerar nada primeiro — a
alternativa é uma implantação tomando silenciosamente a própria lista de permissões padrão da biblioteca.

E não é um formulário no produto. `PUT /policy` muda tetos e tempos de vida
em tempo de execução e deliberadamente recusa a _composição_ desta lista, junto com
`network_mode`, `oci_runtime`, `sandbox_uid`, `work_dir` e `persist_containers`:
indicar uma imagem é uma decisão sobre isolamento, e o token do serviço é detido por uma
aplicação em vez de por quem quer que execute o host. Mudar a lista é uma reinicialização.

### Duas listas no produto, respondendo a perguntas diferentes { #two-lists-in-the-product-answering-different-questions }

O `Default runtime` da **caixa de diálogo de conexão** oferece este catálogo — o que os
arquivos compose deram ao serviço — preenchido antes que qualquer host tenha sido perguntado, e
marcado depois que um respondeu. O `Runtime` do **Builder do agente** oferece o que o
serviço naquela conexão _realmente_ permite, lido ao vivo dele, de modo que um alias que ele
referencia é um que a próxima chamada de ferramenta aceitará. Quando as duas discordam, a segunda está
certa: um host pode ter sido iniciado com uma lista de permissões diferente, e uma implantação
que gerou a sua própria é exatamente o caso que vale não descartar.

**É por isso que o host é perguntado antes que a conexão seja salva, e por que o serviço
que o `make dev` inicia pode ser perguntado sem nenhuma chave.**

Adicionar esse é o caminho mais comum pela caixa de diálogo, e ele não referencia nenhuma chave do cofre
até a submissão — de modo que não havia nada com que testar, e um serviço local desatualizado
poderia ser registrado com um runtime padrão que sua primeira chamada de ferramenta recusa.

!!! danger "Uma verificação sem chave recorre a `SANDBOXD_TOKEN` para apenas dois endereços"

    Os dois que o próprio arquivo compose deste projeto usa. Aquele token inicia contêineres em
    qualquer host que o aceite, e uma verificação nunca deve ser uma forma de enviá-lo para algum lugar
    novo.

Todo outro endereço é perguntado com uma chave do cofre, e somente quando um operador
pressiona o botão.

## Quando um contêiner aparece { #when-a-container-appears }

**Na primeira operação de workspace: uma ferramenta que o agente chama ali, ou um arquivo
que alguém anexou sendo preparado nele.** As skills (habilidades) do agente são escritas no
workspace naquele momento, logo antes de a operação ser executada, e não enquanto a execução é
preparada, de modo que um turno que nunca usa a sandbox não abre nenhuma sessão e não inicia nenhum
contêiner. Um turno que a usa encontra as skills já em disco. Uma lista de sessões
ainda pode mostrar uma sandbox cujo registro de atividade contém apenas escritas: uma que teve um
arquivo anexado e depois ficou sem uso.

## O que foi feito em um, e onde esse registro vive { #what-was-done-in-one-and-where-that-record-lives }

**Na própria tabela desta plataforma, `sandbox_operations` — não no serviço.**

O serviço mantém um registro de atividade próprio, e ele é um buffer circular de 200 entradas na
memória daquele processo. O que ele descartou não podia ser pedido, uma conversa
trabalhada o dia todo tinha perdido sua manhã, e reiniciar o `sandboxd` perdia cada registro no
host. Nada fora daquele processo jamais viu as entradas (#1061).

Cada chamada de workspace já passa por esta aplicação — a execução nos chama, nós
chamamos o serviço — de modo que o registro é nosso para fazer.

O `RecordingWorkspace` envolve o workspace no qual a execução trabalha, e é por isso que adicionar uma
nona ferramenta não pode esquecer de registrar. Ele registra o que chegou à sandbox — `read`,
`write`, `ls_info`, `mkdir`, `remove` e `execute` — de modo que uma ferramenta que é várias
operações aparece como cada uma delas: um `edit_file` é um `read` e um `write`, um
`glob` ou um `grep` o `execute` do `find` ou `grep` que ele executou. `exists` e
`stat` são perguntas em vez de operações, e um registro cheio delas enterraria as
escritas que alguém veio ler.

Ele carrega dois fatos que o serviço nunca poderia, e são os dois que uma auditoria
realmente pede: **qual agente, e qual execução**. Ambos são `SET NULL` na exclusão,
porque o registro do que aconteceu tem que sobreviver ao agente que foi excluído
depois.

!!! warning "Um caminho, nunca um payload"

    `write` registra o caminho e que ele teve sucesso. `execute` registra o comando
    e nunca sua saída — uma saída diferente de zero é registrada como uma falha com seu status
    numérico (`exit 2`), o único fato seguro sobre um comando falho. `read` registra o
    caminho e uma contagem de bytes.

    Essas linhas são legíveis por todos que podem ver a sandbox, de modo que um registro carregando
    conteúdos seria uma forma de *ler* o trabalho de um agente em vez de uma auditoria dele —
    a mesma linha que o serviço traça, traçada novamente aqui.

    A única linha sobre o resultado é escrita por nós, nunca citada de baixo: a
    mensagem de um shell *é* a saída do comando (#423).

As linhas chegam quando a transação da execução é confirmada, porque são escritas na
própria sessão da execução em vez de uma conexão por chamada de ferramenta. Portanto, as operações de um turno
aparecem juntas, cerca de um segundo depois que o turno termina.

O ticker ao vivo da linha do painel ainda lê o buffer do serviço exatamente por esse
motivo: ele responde no meio do turno, onde o registro responde uma semana depois.

`GET /api/v1/sandbox-connections/operations` o pagina, e seus filtros restringem a
**consulta**: a busca da caixa de diálogo, seu filtro de operação e seu toggle somente falhas são
requisições, de modo que um paginador sobre trezentas operações tem algo para onde paginar.

## Quando uma compilação é paga { #when-a-build-is-paid-for }

O `prewarm` está ligado, de modo que a lista de permissões é baixada e compilada em segundo plano **quando o
serviço inicia** em vez de dentro da primeira requisição de alguém — uma compilação leva dez
segundos ou mais. As imagens estão em cache, de modo que um host paga uma vez.

Uma implantação as compila ainda mais cedo. `scripts/deploy.sh` executa o
`python -m pydantic_ai_backends.remote.prepare` da biblioteca em um contêiner descartável da nova
imagem do sandboxd, antes que o serviço antigo seja substituído. Uma versão que muda um
runtime, portanto, paga pela compilação enquanto o serviço antigo ainda está servindo.
Antes disso, em 2026-10-18, o primeiro chat em sandbox após tal versão esperou
minutos, e cada requisição de sessão respondeu 409 até que a compilação terminasse. Uma
compilação que falha é tentada três vezes ali e duas vezes na inicialização. Um runtime
ainda não compilado é compilado sob demanda, como antes, e o registro da implantação o referencia.

Enquanto uma sessão espera por tal compilação, o chat diz isso acima do compositor:
"Preparing the sandbox". A abertura espera até dez minutos por ela, não os 30
segundos de uma solicitação comum.

O que resta esperar: um runtime que a implantação não pôde preparar, e um host
cujo cache de imagens foi limpo. `SANDBOXD_PERSIST_CONTAINERS: true` então remove
a maior parte do resto — uma sessão fechada mantém seu contêiner, de modo que a próxima sessão naquele
workspace inicia sem uma compilação e com o que quer que o agente tenha instalado da última
vez ainda instalado.

## Isolamento, claramente { #isolation-plainly }

O que se mantém:

- a sandbox não pode ver o socket do Docker; somente o `sandboxd` pode;
- nenhuma rede, a menos que o runtime peça uma, e ambos os runtimes distribuídos pedem;
- 2 CPUs, 512 processos e um `tmpfs` de 64 MiB em `/tmp` por sandbox, além de
  `SANDBOXD_EXECUTE_TIMEOUT` (300 s) em cada comando e
  `SANDBOXD_MAX_READ_BYTES` (100 MiB no Compose) em cada leitura;
- `SANDBOXD_SANDBOX_UID: 10001` — uma sandbox é executada como um usuário sem privilégios em vez de
  como root, e cada arquivo que um agente escreve é de propriedade daquele uid no host. Ele
  **tem que ser o próprio uid do serviço**: abrir uma sessão faz `chown` do workspace para
  este usuário, e um `sandboxd` sem privilégios só pode fazer isso para si mesmo, de modo que um
  número diferente falha na primeira sessão em vez de na inicialização. Ele se aplica
  a um runtime que esta implantação _compila_ — uma imagem pronta não tem tal conta
  e nenhum virtualenv, de modo que um agente dentro de uma não poderia instalar nada.

O que resta, declarado em vez de implícito:

1. **O token do serviço é equivalente a root.** Veja acima.
2. **Escapar do contêiner é escapar para o host.** `runc` comum;
   `oci_runtime` pode indicar um em sandbox (o `runsc` do gVisor) onde uma implantação
   quer essa troca.
3. **Um runtime com rede pode ter acesso a portas publicadas no host.**
   `docker-compose.yml` publica Postgres e Redis para desenvolvimento local, com
   `postgres/postgres`; `docker-compose-prod.yml` não publica nenhum dos dois.

!!! warning "Uma ressalva de laptop, mas verifique-a antes de copiar o arquivo compose local"

    `docker-compose.yml` publica Postgres e Redis com `postgres/postgres`,
    e ambos os runtimes distribuídos têm rede. Em um host compartilhado, isso é
    acessível de dentro de uma sandbox; `docker-compose-prod.yml` não publica nenhum dos dois.

## O que o navegador de arquivos mostra, e o que ele deixa de fora { #what-the-file-browser-shows-and-what-it-leaves-out }

**Documentos** (`/documents`) lista o que um agente está mantendo **para uma pessoa**, o que não é o
mesmo conjunto que o que está no volume. Três prefixos são descartados de cada listagem que uma
pessoa lê — a lista de cada arquivo, os arquivos de uma pasta, o painel de uma conversa
e as contagens de arquivos:

- `skills/` — o corpo de uma skill e seus recursos, escritos no início de cada execução
  que tem tanto skills quanto um workspace. Eles são necessários ali: um recurso é um
  script que o shell executa, e o `collect_changes` compara esses arquivos em uma proposta
  que alguém aceita. Eles foram removidos uma vez porque a listagem era principalmente eles,
  o que era a reclamação certa sobre a coisa errada (#1064).
- o diretório de transbordamento — onde a saída excedente de uma ferramenta foi escrita.
- `.agenticos/` — os eventos de uma tarefa de codificação e a sessão que a próxima continua.

O mesmo vale para as pastas que um toolchain preenche, onde quer que estejam: `.venv`, `venv`,
`node_modules`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`,
`.tox`, `.git`, `.next` e `.cache`. Um agente de codificação que configurou um aplicativo FastAPI
colocou mil delas na página, entre a dúzia de arquivos que ele escreveu.

Uma contagem também tem que descartá-las, ou um workspace relatando quatro arquivos onde um é
visível é uma contagem que ninguém pode verificar.
**Todos os arquivos** agrupa o que resta pelo workspace que o contém, mais recentes primeiro,
sob a conversa à qual pertence: arquivos soltos e anexos como linhas, cada
pasta de nível superior como uma linha informando seus primeiros arquivos, e um link para a pasta para
o resto. Os arquivos mais recentes são pré-visualizados acima dos grupos, e uma busca lista suas
correspondências de forma plana.

### De quem é o workspace, e quem mais pode vê-lo { #whose-workspace-it-is-and-who-else-can-see-it }

Duas respostas, e a tabela carrega ambas.

`access_label` é o **escopo** em palavras — "todos que falam com este agente",
"quem quer que esteja naquela conversa". Ele não referencia ninguém, o que é exatamente a pergunta
que um operador tem sobre um workspace com escopo de agente que seis pessoas compartilham.

Portanto, a linha também carrega `owner_name`: o e-mail de uma conta, ou o id da plataforma de um
proprietário que chegou por um canal e não tem conta aqui. Ele é exibido como palavras
e nunca como um link, porque metade deles não são contas para as quais vincular. E ele é
nulo para cada escopo exceto `user`, que é o único que registra um proprietário de todo
— três dos quatro honestamente não têm nenhum, e a coluna diz isso em vez de
repetir o escopo.

### Um arquivo diz quem o colocou ali { #a-file-says-who-put-it-there }

`uploads/` é onde um anexo cai, de modo que um caminho sob ele é um arquivo que **uma pessoa
anexou**, e qualquer outra coisa é o próprio trabalho do agente. Isso é oferecido como um filtro
e dito no bloco.

É o único sinal disponível: um host não registra nenhum autor, e nem o
documento de estado. Seu limite decorre disso — um agente escrevendo em `uploads/`
ele mesmo é indistinguível de uma pessoa, e nada o impede.

### Listar um contêiner custa idas e voltas, de modo que duas coisas são limitadas { #listing-a-container-costs-round-trips-so-two-things-are-bounded }

O `ls` do arquivo lê um diretório, de modo que a listagem pede ao host sua
`tree` em vez disso: uma requisição, percorrida em largura no próprio disco do host, seis
níveis de profundidade no máximo, parando em 2.000 entradas — porque um host contendo um
`node_modules` não deve transformar um workspace em dez mil linhas.

**Ambos os limites são relatados.** A página de um workspace diz claramente que este não é
cada arquivo, porque uma árvore que para sem dizer isso é uma que alguém lê como
tudo o que o agente está mantendo.

Um diretório que não responde é pulado, e a listagem relata a si mesma como
incompleta. Somente a _raiz_ recusando torna o workspace ilegível, porque uma pasta à qual o agente fez chmod para afastar não é um
host que ninguém pode ler.

E a miniatura de uma imagem é um `read_bytes` para aquele arquivo: o sufixo e o tamanho
são verificados a partir da entrada da listagem antes que qualquer coisa seja buscada, e uma requisição renderiza
no máximo 24. Além disso, um bloco mantém o glifo.

Um workspace _armazenado_ não paga nenhum dos dois — seus arquivos e seus bytes são uma coluna da
linha que a listagem já leu.

O painel **Arquivos** do chat e a própria listagem de um workspace exibem seus blocos da
forma como **Todos os arquivos** faz: as primeiras linhas de um arquivo de texto armazenado, e uma imagem como uma
miniatura dentro do mesmo limite.

### Baixando uma pasta como zip { #downloading-a-folder-as-a-zip }

O painel **Arquivos** do chat tem **Baixar como .zip** para todo o workspace, e um
botão de download em cada pasta. Ambos chamam
`GET /api/v1/conversations/{id}/workspace/archive?path=<folder>` (um `path` vazio é
todo o workspace), que é autorizado da mesma forma que `/workspace/raw`: pela
leitura da conversa. Portanto, uma pessoa com quem o chat foi compartilhado pode baixar uma
pasta dele, e ninguém mais pode.

O zip contém o que o painel mostra. Os prefixos e pastas de ferramentas listados acima
(`.git`, `node_modules`, `.venv`, ...) são deixados de fora. A listagem para um zip vai 64
níveis de profundidade, não seis, porque um repositório é mais profundo que uma página de blocos, e pede
ao host até 100.000 entradas, porque o host lista as pastas ocultas também.
Os arquivos estão sob uma pasta superior nomeada a partir da pasta que foi baixada.

Pastas são entradas próprias, de modo que uma pasta vazia, como uma descompactada de um
arquivo anexado, está no zip também. Uma pasta vazia baixada por si só é um zip
contendo apenas aquela pasta, não um 404: o painel a mostra, de modo que o download fornece o que
foi mostrado. Uma pasta que o painel não mostra é um 404.

Uma barra invertida, um `%` ou um caractere de controle no nome de um arquivo é codificado em percentual no
zip (`a\b` se torna `a%5Cb`), porque um descompactador no Windows lê uma barra invertida como um
separador de pasta.

Ele é listado por completo antes que o primeiro byte seja enviado. Uma pasta com mais de
`WORKSPACE_ARCHIVE_MAX_ENTRIES` entradas (arquivos e pastas, a pasta superior incluída,
como as de um arquivo anexado são contadas) ou mais de `WORKSPACE_ARCHIVE_MAX_BYTES`, ou
uma que o host não pôde listar completamente, é recusada com um 413; um zip ao qual faltam
arquivos sem dizer isso seria pior. Os arquivos são então lidos e transmitidos um de cada
vez.

Um arquivo que não pode ser lido depois que o download começou é deixado de fora e nomeado,
com o motivo do host, em um `NOT-INCLUDED.txt` na pasta superior do zip
(`_NOT-INCLUDED.txt` se a pasta tiver um arquivo com esse nome). Isso é um arquivo excluído
desde a listagem, ou um maior que o próprio limite de leitura do host
(`SANDBOXD_MAX_READ_BYTES`, 100 MiB no Compose por padrão). Se o host parar de responder, ou os
arquivos crescerem além do limite de bytes após a listagem, a transmissão para, e o download
está incompleto e não abrirá.

Uma pasta neste computador, no aplicativo desktop, não tem tal botão: ela já é uma
pasta neste computador.

Arquivos também vão para o outro lado: um `.zip` ou `.tar.gz` anexado a um chat é
descompactado em `uploads/` — veja [Arquivos](file-processing.md#archives).

## Por quanto tempo qualquer coisa sobrevive { #how-long-anything-survives }

Os arquivos vivem no host, em `{SANDBOXD_WORKSPACE_ROOT}/{session_id}/workspace` —
`/tmp/agenticos-sandbox-workspaces` localmente, `/var/lib/agenticos/sandbox-workspaces`
no servidor de desenvolvimento e em produção. Essa montagem bind também é o que torna possível o painel Arquivos do
produto: ler um workspace nunca inicia um contêiner.

|                             | Configuração                            | O que acontece                                                                                                  |
| --------------------------- | ---------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Uma sessão ociosa             | `SANDBOXD_IDLE_TIMEOUT` 1800 s     | O contêiner é fechado e colhido. **Os arquivos ficam**                                                        |
| Um contêiner parado         | `SANDBOXD_CONTAINER_TTL` 86400 s   | O que a sessão instalou — a compilação, as wheels, `node_modules` — é recuperado. O workspace fica intocado |
| O diretório do workspace     | `SANDBOXD_WORKSPACE_TTL` **não definido** | Mantido **indefinidamente**                                                                                         |
| O registro do que foi feito | `OPERATION_RETENTION_DAYS` 30      | A varredura diária `sandbox-log-sweep` exclui as linhas. Os arquivos ficam intocados                                       |

A última linha é o padrão da biblioteca e é deliberada — as anotações e scripts
são o trabalho, e o usuário de um agente os espera na próxima semana.

!!! info "O uso de disco só cresce"

    Nada varre um workspace cuja conversa ninguém abrirá novamente. Defina
    `SANDBOXD_WORKSPACE_TTL` para o que quer que sua política de retenção diga e os arquivos
    mais antigos que ele vão embora.

`/tmp` é limpo por uma reinicialização em um laptop; `/var/lib` não é.

Excluir uma conversa expurga seu workspace por meio do produto, de modo que isso é sobre
o que ninguém exclui em vez de sobre o que eles excluem.

Esse expurgo não depende de o provedor responder naquele momento. A
exclusão escreve um registro de marcação (tombstone) que referencia cada sandbox remota na mesma transação,
e uma destruição remove o registro de marcação assim que o provedor o confirma. Quando o
host da sandbox está fora do ar, uma chave Daytona é rejeitada, ou o worker reinicia no
meio, a varredura `sandbox-destroy-retry` do worker tenta novamente. A pausa
dobra cada vez, de 2 minutos até 6 horas, até que a destruição tenha sucesso. Uma
sandbox Daytona não tem TTL atrás dela, de modo que isso é a única coisa que encerra uma.

Uma conexão que está desligada ainda tem suas sandboxes destruídas, porque
desligado para trabalho novo e não a conta. Uma conexão com registros de marcação restantes não pode
ser excluída: os registros de marcação iriam com ela, e eles são o único registro de
o que ainda está em execução no provedor. Quando a varredura nunca pode ter sucesso — a
credencial da conexão foi excluída ou revogada — exclua as sandboxes no
console do provedor. Então exclua a conexão novamente e confirme que você fez isso:
seus registros de marcação são esquecidos, e quantos vão para o registro de auditoria.

## Além do sandboxd { #beyond-sandboxd }

Mais dois lugares onde as ferramentas de sandbox de uma execução podem trabalhar, cada um com as mesmas ferramentas e
nenhuma da contenção acima.

**Uma conexão E2B.** Uma conexão de sandbox do tipo `e2b` executa sandboxes na
própria conta [E2B](https://e2b.dev) da organização: sua chave de API é o
segredo do cofre da conexão, e o runtime padrão da conexão referencia um modelo
E2B — vazio para o padrão do E2B, `desktop` para o modelo que o uso de computador
conduz. Cada criação, anexação e destruição é feita com essa chave, nunca com um
`E2B_API_KEY` que o processo da implantação por acaso tenha, de modo que as sandboxes de cada organização
são executadas, e são cobradas, em sua própria conta. Uma sandbox é pausada no fim
de sua hora em vez de morta, de modo que um workspace de escopo mais longo mantém seus arquivos, e
a varredura de destruição a encerra como encerra uma Daytona.

**Uma conexão OpenSandbox.** Selecione `opensandbox` em **Configurações → Sandboxes → Conexões**, insira a URL do servidor acessível ao backend, escolha a chave de API daquele servidor no cofre, [armazenada para aquela URL](secrets.md#where-a-key-may-be-sent), e defina uma imagem de sandbox como `python:3.12-slim`. A imagem precisa de um shell POSIX e ferramentas básicas de arquivo. O servidor é operado separadamente; implantações Docker e Kubernetes são suportadas. Siga a [configuração do servidor OpenSandbox](https://open-sandbox.ai/getting-started/configuration). Use server/execd `release-1.2.0` ou versões compatíveis posteriores; o execd deve ser pelo menos 1.1.1 para saída de comando. O AgenticOS usa o SDK 1.2 com novas tentativas desativadas para comandos e criação.

Pressione **Testar servidor e imagem** para criar uma sandbox descartável, verificar seu shell e removê-la. Este teste explícito pode baixar a imagem e usar capacidade do servidor; abrir o formulário nunca cria uma. Publique um agente com a capacidade de sandbox existente nesta conexão; as ferramentas de arquivo e shell e os escopos de compartilhamento de workspace funcionam como antes. O padrão da conexão contém referências de imagem de até 512 caracteres; o override opcional de runtime de um agente permanece limitado a 64.

**Acesso Seguro** é opcional e requer o gateway de ingresso Kubernetes do OpenSandbox. O Docker rejeita este modo. A configuração se aplica a novos workspaces; mudá-la nunca recria arquivos existentes. Redefina ou mova um workspace explicitamente para mudar seu modo. O AgenticOS sempre usa o proxy autenticado do servidor de API. Isso protege o acesso ao endpoint, não a contenção da carga de trabalho ou a saída. A chave de API controla cada sandbox naquele servidor: organizações compartilhando um servidor não ganham credenciais de servidor separadas ou isolamento de runtime meramente criando conexões AgenticOS separadas. Os operadores devem isolar o servidor, o socket do Docker, as cargas de trabalho e as redes; use servidores separados onde um servidor compartilhado está fora do limite de confiança. Mantenha a API em uma rede privada ou atrás de TLS autenticado, e não exponha endpoints de sandbox publicamente.

Um turno posterior se anexa ao seu workspace registrado. Um workspace ausente ou inacessível é recusado; sua referência é retida em vez de silenciosamente substituída por arquivos vazios. Redefina explicitamente após recuperar quaisquer arquivos. Fechar um turno libera clientes HTTP, enquanto o workspace sobrevive de acordo com seu escopo; a limpeza explícita usa a fila durável de destruição existente. Mantenha sua conexão e chave do cofre até que a limpeza pendente tenha sucesso. O AgenticOS não enumera todas as sandboxes em um servidor OpenSandbox; painéis de sessão/limite específicos do sandboxd não descrevem este provedor.

A validação para esta integração cobriu o ciclo de vida Docker, persistência de arquivos, reanexação, recusa de workspace ausente e limpeza em server/execd 1.2.0.

A validação local do OpenShift 5.0.0 também testou Kubernetes BatchSandbox, Acesso Seguro, teste de shell e persistência de arquivos em server/controller/execd/gateway 1.2.1. A exclusão de conversa precisa da correção de ordem de limpeza descrita no [guia Kubernetes](kubernetes.md#oidc-and-sandbox-configuration); a versão lançada 1.80.0 deixa workspaces remotos para trás. As ferramentas do agente podem ler/escrever arquivos, mas a API de arquivo de workspace do console não navega nem baixa arquivos OpenSandbox.

 Rebaixar a migração `0317_opensandbox_connections.py` é recusado enquanto conexões OpenSandbox ou nomes de runtime com mais de 64 caracteres permanecerem.

**Uma conexão boxd.** Uma conexão de sandbox do tipo `boxd` executa cada workspace
em sua própria máquina [boxd](https://boxd.sh/?ref=agenticos), uma máquina virtual Linux
com seu próprio disco, na própria conta boxd da organização. Crie uma chave de API
para a organização boxd, armazene-a no cofre e selecione `boxd` em
**Configurações → Sandboxes → Conexões**. O runtime padrão da conexão referencia um
snapshot boxd a partir do qual novas máquinas iniciam; vazio inicia a partir da imagem padrão do boxd.
Cada criação, anexação e exclusão é feita com essa chave, nunca com um
`BOXD_API_KEY` que o processo da implantação tenha ou a credencial de uma máquina boxd
na qual a própria implantação é executada, de modo que as máquinas de cada organização são executadas, e são
cobradas, em sua própria organização boxd.

Cada máquina é criada isolada: ela não tem rota para as outras máquinas boxd da
organização e não detém nenhuma credencial boxd. O AgenticOS se recusa a se anexar a ou
excluir uma máquina que não está isolada, de modo que uma referência adulterada não pode apontar um
agente para outra máquina. As máquinas são nomeadas `agenticos-` e um sufixo aleatório.
Salve um snapshot padrão a partir de uma máquina que não esteja em nenhuma rede boxd nomeada: uma máquina feita
a partir de um snapshot mantém as redes da máquina da qual foi salva, e
o AgenticOS recusa uma máquina que esteja em uma rede nomeada, de modo que cada turno naquela conexão falha.

Uma máquina mantém seus arquivos entre turnos; quando está ociosa, as próprias configurações da organização boxd
a suspendem ou hibernam, e o próximo comando a acorda.
Um turno posterior se anexa à sua máquina registrada. Como com o OpenSandbox, uma
máquina ausente é recusada e sua referência é mantida em vez de substituída por
uma máquina vazia, e uma encontrada parada é iniciada novamente. A máquina de um workspace com escopo `run`
é excluída quando a execução termina, e excluir uma conversa
exclui sua máquina por meio da fila de destruição acima.

A área de trabalho de sandbox do uso de computador
não é oferecida nesta conexão, porque seu runtime referencia um snapshot em vez do
runtime `desktop`. As ferramentas do agente leem e escrevem os arquivos;
o painel Arquivos do console e os painéis de sessão do sandboxd não descrevem este
provedor.

**O próprio computador da pessoa.** No [aplicativo desktop](desktop.md#work-on-this-computer)
um chat pode trabalhar em uma pasta no computador no qual ele é executado. As ferramentas a acessam
por meio da conexão do aplicativo ao servidor, e o aplicativo — não este servidor —
recusa qualquer pasta ou modo que a pessoa não concedeu; escritas são executadas sob Seatbelt no
macOS ou bubblewrap no Linux. Somente os próprios chats de uma pessoa, e gatilhos que agem como
seu criador, têm acesso a seu computador; uma execução espera até dez minutos para que ele se
conecte. Nada dele é mantido aqui: não há linha de workspace e nenhuma sessão para
colher.

## Resumo { #recap }

- O contêiner da API **não tem acesso a nenhum socket do Docker**. O `sandboxd` tem acesso a ele, e uma sandbox é
  sua irmã em vez de um contêiner dentro dele.
- Uma **chave de sessão** incorpora escopo, organização, tipo de backend e host — que é
  precisamente o que decide quem compartilha um contêiner.
- Um **novo agente começa em um workspace que sua organização pode publicar**: o de
  contêiner onde uma conexão existe ou pode ser configurada, `state` caso contrário.
- **Dois runtimes são distribuídos**, `workbench` e `desktop`, e ao modelo é dito o que há
  naquele no qual ele é executado, composto a partir do mesmo catálogo que o compilou.
- O registro do que um agente fez vive na **tabela desta plataforma**, contém um caminho
  e nunca um payload, e sobrevive ao agente.
- **E2B e o próprio computador da pessoa** também são sandboxes: um na
  própria chave da organização, o outro mantido ao que a pessoa concedeu nele.
- **Os arquivos são mantidos indefinidamente** a menos que você defina `SANDBOXD_WORKSPACE_TTL`. O uso de disco
  só cresce.

O backend `state` conta seus arquivos, diretórios e o resumo SHA-256 mantido para cada arquivo contra seu teto de armazenamento, incluindo a mesclagem simultânea final. Baixar a configuração abaixo de um documento existente ainda permite que aquele documento encolha.

Se snapshots individualmente aceitos não puderem caber juntos, o documento compartilhado permanece inalterado e o snapshot posterior é confirmado como uma cópia de recuperação em **Documentos**. A execução registra uma falha com o ID do workspace de recuperação; uma mutação de projeto retorna um conflito em vez de sucesso. Cópias de projeto requerem acesso tanto de visualização quanto de uso. Uma chave estrangeira de origem remove cada cópia quando sua origem é excluída, incluindo apagamento simultâneo.

O briefing do workbench diz aos agentes que comandos são executados sob POSIX `/bin/sh`, não Bash. Por exemplo, `mkdir -p sources inbox notes` cria três pastas; `{sources,inbox,notes}` não é expandido por este shell. O executor ativo mantém sua própria pasta de trabalho. Com acesso ao projeto ao vivo, `PROJECT_DIR` aponta para `/project/<lease UUID>`; use esse caminho para arquivos compartilhados do projeto. O home do usuário (`~`) está fora daqueles arquivos. Cada comando inicia um novo processo, de modo que variáveis de shell e mudanças de diretório não são levadas para a próxima chamada. Os agentes são instruídos a inspecionar falhas e verificar arquivos antes de relatar sucesso.

## Tempos de vida de conversa de navegador e área de trabalho { #conversation-environments }

`browser_use` e `computer_use` configuram `session_lifetime` (`run` ou `conversation`) e `session_idle_seconds` (60–86400). Campos ausentes em vínculos armazenados existentes mantêm `run`; publicar uma spec antiga não habilita silenciosamente cobrança mais longa. Novos vínculos do console selecionam explicitamente `conversation` com 900 segundos, e autores podem mudar essa escolha. O `CONVERSATION_ENVIRONMENT_MAX_IDLE_SECONDS` da implantação limita o período ocioso efetivo, mostrado no painel. `CONVERSATION_ENVIRONMENTS_PER_USER` limita os ambientes pendentes de cada pessoa, incluindo recursos remotos conhecidos aguardando limpeza.

A retenção se aplica ao chat web privado comum e autenticado. O comportamento de API, canal, avaliação e dispositivo pareado mantém seu contrato existente. Nenhum recurso inicia antes de **Abrir** explícito ou do primeiro uso real de ferramenta. Um ambiente preparado manualmente é adotado somente sob a autoridade atual de proprietário, vínculo, execução de agente e conexão. Acesso de chat compartilhado gravável não concede o navegador privado de outra pessoa. Republicar apenas instruções pode reutilizar o alvo exato de um vínculo inalterado; conexão, credencial, geração de projeto ou alvo de execução mudados requerem um novo ambiente. Uma área de trabalho de projeto deve usar o executor autorizado selecionado e seu diretório de trabalho real, nunca uma execução fabricada ou um lease expirado de arquivos de projeto.

Cada navegador remoto ao vivo mantém um proprietário CDP continuamente anexado impondo a política de solicitações, mesmo quando cada painel e observador de agente se desanexa. Seu contexto isolado usa Chromium `disposeOnDetach`: a perda do processo ou transporte proprietário da API/worker encerra aquele navegador em vez de deixar o JavaScript da página em execução sem a proteção de saída. Após reinicialização, o sistema relata o alvo original como expirado; ele nunca cria um substituto a partir de uma URL ou cookies salvos. A reutilização de área de trabalho da mesma forma verifica a referência e o diretório originais do provedor antes de se anexar. Uma área de trabalho E2B separada permanece uma tela separada, não uma alegação de ser o workspace do shell.

Leases físicos de condutor serializam entrada manual e de agente, incluindo visualizações privadas compartilhando um executor ou computador remoto. Heartbeats protegem o trabalho ativo; autoridade perdida ou um token obsoleto bloqueia entrada adicional. Encerrar explicitamente revoga a admissão antes que a limpeza durável seja executada. Varreduras de ociosidade e trabalhos de limpeza mantêm identificadores selados do provedor após exclusão do pai e tentam novamente o descarte falho. Antes de rebaixar `0376_conversation_environments.py`, encerre ambientes e drene a limpeza; a migração se recusa a descartar um diário de recursos ao vivo.

Contextos de navegador são isolados por proprietário e conversa. Uma área de trabalho segue seu escopo configurado de workspace ou projeto: um executor com escopo de agente ou de outra forma compartilhado tem uma GUI física compartilhada. O lease do condutor serializa o controle; ele não torna aquela área de trabalho compartilhada privada. Um menu somente do proprietário protege quem pode anexar a visualização deste chat, não o conteúdo da tela de um executor deliberadamente compartilhado.

Assumir o controle, entrada manual real e devolver o controle contam como atividade. Quadros passivos e heartbeats de controle humano não estendem o prazo de ociosidade; um condutor de agente ativo protege trabalho em andamento. A navegação legada em modo de execução sem um alvo preparado manualmente mantém seu navegador por turno e comportamento de checkpoint de URL/cookie existentes. Um alvo em modo de execução preparado manualmente, em vez disso, preserva seu DOM ao vivo exato até que uma execução que o usa termine.

Um visualizador de navegador autorizado ajusta uma página ociosa à largura, altura e densidade de pixels reais do painel. Um curto lease físico exclusivo de condutor protege cada ajuste, sem conceder entrada humana ou estender a expiração por ociosidade. Enquanto um agente ou outro visualizador controla a página, o ajuste espera por um estado ocioso autoritativo; a imagem mantém suas proporções nesse meio-tempo. Telas físicas de área de trabalho não são redimensionadas. A barra de ferramentas informa quem controla a visualização e mostra ações de texto para assumir e devolver o controle.

Uma área de trabalho de sandbox retida requer um executor apoiado em contêiner com escopo de conversa, usuário, agente ou projeto. Áreas de trabalho existentes com tempo de vida de execução usando executores efêmeros de execução/canal mantêm sua fábrica original por execução e não podem ser abertas manualmente entre execuções. Encerrar e expiração por ociosidade fecham a visualização e a sessão de controle de propriedade; eles não destroem um daemon ou contêiner de workspace compartilhado, cujo ciclo de vida segue sua própria configuração. Contextos de navegador de propriedade e áreas de trabalho E2B separadas são descartados.

Uma área de trabalho Docker privada pode manter seu próprio [caminho de arquivo de projeto](projects.md#what-an-agent-gets-in-a-project)
depois que uma execução de agente termina. Um comando no workspace do agente pode preparar esta área de trabalho.
Ferramentas diretas de arquivo de projeto funcionam sem abri-la. O acesso a arquivos deixa o prazo de
ociosidade inalterado. Encerrar a área de trabalho revoga o caminho.

## Estado após o sono do navegador e da área de trabalho { #state-after-browser-and-desktop-sleep }

O Compose fornece a cada projeto sua própria ponte de navegador gerenciado, nomeada `${COMPOSE_PROJECT_NAME}_browser_sessions`. `AGENTICOS_BROWSER_NETWORK` substitui esse nome tanto para a rede quanto para os runtimes do sandboxd. Use uma ponte distinta para cada implantação.

Antes de rebaixar `0387_private_browser_profiles.py`, esqueça todos os perfis de navegador salvos e deixe seus trabalhos de limpeza remota terminarem. O rebaixamento se recusa enquanto qualquer recibo de perfil permanecer, incluindo um aguardando exclusão remota.

A persistência é opt-in no sandboxd: habilite `SANDBOXD_PERSIST_BROWSER_PROFILES` com um `SANDBOXD_WORKSPACE_ROOT` durável. Os arquivos compose distribuídos habilitam essa flag; o AgenticOS ainda requer `BROWSER_SANDBOX_ENABLED`. Modos persistentes requerem que um processo sandboxd seja proprietário da raiz do workspace.

O navegador gerenciado mantém um perfil Chromium privado e criptografado durante o sono da GUI: cookies, armazenamento local e IndexedDB. Sua chave de criptografia é selada no escopo Vault da pessoa. O escopo de usuário permanece por pessoa **por agente**, correspondendo aos arquivos do executor em vez de compartilhar um navegador entre todos os agentes. A identidade lógica segue o escopo de conversa, usuário ou agente do executor, adicionalmente particionada por pessoa e conexão. Sem uma capacidade Sandbox, ele assume a conversa por padrão. Escopos de execução/canal e conversas de projeto compartilhadas ou compartilhadas editáveis usam perfis efêmeros sem logins pessoais salvos.

Um alvo ao vivo expirado nunca acorda em uma leitura. Abra o ambiente explicitamente para iniciar uma nova geração a partir de seu perfil armazenado. Não conte com formulários não salvos, memória JavaScript ou processos em execução sobrevivendo ao sono da GUI. Fechar o ambiente de uma conversa fecha suas próprias abas; outra conversa usando o mesmo perfil privado permanece disponível. Fechar o painel apenas desanexa o visualizador.

Logins explicitamente lembrados existentes semeiam apenas o primeiro novo perfil privado vazio. Inicializações posteriores preservam o estado atual de logout do perfil em vez de importar cookies antigos de login novamente. Se a preparação inicial falhar antes daquela primeira importação, faça login manualmente na nova tentativa. Esquecer um login salvo revoga todos os seus perfis gerenciados naquela organização, impedindo que o arquivo antigo o restaure. Recibos de limpeza sobrevivem à exclusão do proprietário e a interrupções do provedor até que o apagamento remoto tenha sucesso.

Para runtimes de área de trabalho, `SANDBOXD_PERSIST_DESKTOP_HOME=true` preserva HOME e configurações de aplicativo separadamente de `/workspace`. O catálogo de runtimes declara o `home_path` gravável; a área de trabalho distribuída usa `/home/agent`. Esses dados seguem o escopo de compartilhamento existente do executor: uma área de trabalho de agente ou projeto é compartilhada, incluindo suas configurações de aplicativo. Arquivos de projeto mantêm sua autorização e montagem separadas.

O HOME da área de trabalho é mantido fora do workspace Arquivos e seus downloads/arquivos, de modo que a configuração de aplicativo não é silenciosamente publicada como um arquivo de agente.

Browser e Desktop gerenciados podem ser executados em um host sandboxd remoto. Registre sua URL de serviço e token Vault em Conexões → Sandboxes. Ambos usam a conexão Sandbox de serviço selecionada do agente; sem uma, o Browser usa o padrão da organização. A detecção de serviço local é uma conveniência opcional de configuração, não um requisito.

O Builder lê a política autenticada do host selecionado sem criar um contêiner. Ele distingue um host indisponível de um runtime de navegador ou área de trabalho ausente. Um runtime permitido significa que ele pode ser iniciado sob demanda, não que uma GUI já está em execução. O navegador Built in gerenciado não precisa de URL DevTools ou chave de navegador separada. Um endpoint CDP explícito aprovado permanece editável em Configurações avançadas e seleciona a rota legada de navegador.

### Testando uma compilação local não publicada { #testing-an-unpublished-local-build }

Compile a wheel do SDK em seu checkout com `uv build --wheel`. Defina `BACKEND_WHEEL` para seu caminho absoluto e `SDK_CHECKOUT` para o checkout do SDK. Execute o seguinte a partir do `backend/` do AgenticOS após sua sincronização normal de dependências. O ambiente sandboxd separado instala os extras `server` e `docker` do lockfile do SDK, incluindo criptografia de perfil via `cryptography`. Sobreponha a wheel exata com `--no-deps` em ambos os ambientes: instalá-la não deve resolver novamente ou atualizar as dependências Pydantic AI da aplicação. Mantenha as configurações e credenciais existentes do sandboxd em seu ambiente.

```bash
uv pip install --python .venv/bin/python --reinstall --no-deps "$BACKEND_WHEEL"
UV_PROJECT_ENVIRONMENT=/tmp/agenticos-local-sandboxd \
  uv sync --project "$SDK_CHECKOUT" --locked --no-dev --extra server --extra docker
uv pip install --python /tmp/agenticos-local-sandboxd/bin/python --reinstall --no-deps "$BACKEND_WHEEL"
/tmp/agenticos-local-sandboxd/bin/python -c "import cryptography, docker; print(cryptography.__version__)"
/tmp/agenticos-local-sandboxd/bin/python -m pydantic_ai_backends.remote.server
```

Inicie a API e o worker com seus comandos existentes usando `.venv/bin/python`, ou defina `UV_NO_SYNC=1` ao usar `uv run`. Uma sincronização normal reinstala a dependência publicada de `uv.lock` (atualmente 0.2.40), substituindo a compilação local. Não mude o lockfile para uma versão não publicada. Reinicie o sandboxd com o Python de seu próprio ambiente após instalar a mesma wheel; não execute dois servidores persistentes contra uma raiz de workspace.
