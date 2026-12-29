---
source_sha: "bc9888ca51e9"
---

# Implantar em um servidor { #deploy-to-a-server }

Um host, Docker Compose e um proxy reverso continuam sendo o caminho
entregue para um único servidor. Para clusters, use o [chart Helm do Kubernetes](kubernetes.md)
mantido pelo projeto, com serviços de dados externos e um Job de migração
bloqueante. O OpenShift tem uma configuração candidata, mas ainda não validada.
Não há quickstarts PaaS de um clique.

Além de um host — um Postgres gerenciado, vários hosts de API, várias
implantações — é [Escalar além de um host](scaling.md).

!!! tip "Leia primeiro o [checklist de produção](configuration.md#production-checklist)"

    Nove configurações vêm com padrões adequados para um notebook, mas
    inseguros em um host a que outra pessoa pode ter acesso. O `scripts/server-init.sh`
    abaixo gera as nove, de modo que o checklist é o que você confere depois, e
    não o que você digita.

## O que você precisa { #what-you-need }

| | |
|---|---|
| **Um host** | 4 vCPU e 8 GB de RAM dão conta. Veja [dimensionamento](#sizing-the-host) |
| **Motor de contêineres** | Engine 24+ com o plugin Compose (2.24 ou posterior), e seu usuário no grupo `docker`. Nada é compilado no host: as imagens são baixadas do GHCR. Como alternativa, use o [caminho manual do Podman](#podman-support). |
| **Dois nomes de host** | um para o site, um para a API — veja [por que dois](#why-two-hostnames) |
| **Um proxy reverso** | [Traefik](#option-a-traefik) ou [Nginx](#option-b-nginx). Ele encerra o TLS |
| **Nenhuma chave de provedor** | modelos de chat e embeddings são indexados por organização, no cofre (vault) do produto. O ambiente não possui credencial de nenhum dos dois — veja [Proteção de dados](data-protection.md#nothing-leaves-by-default) |

O host também precisa das portas 80 e 443 abertas, e nada mais. Postgres e
Redis não são publicados em interface nenhuma, e o worker não serve nada.

### Por que dois nomes de host { #why-two-hostnames }

O navegador fala com os dois. A maioria das chamadas passa pelas rotas do
lado do servidor do próprio frontend, mas o WebSocket do chat conecta direto
na API, então a API precisa de um nome que o navegador resolva e de um
certificado próprio.

`app.example.com` e `api.example.com` é o formato. Podem ser quaisquer dois
nomes; o que não podem ser é um nome só com um prefixo de caminho, porque os
cookies da API e os do site têm escopo por host.

### Suporte ao Podman { #podman-support }

**O Podman é suportado pelo caminho de implantação manual com o Docker
Compose como seu provedor.** As verificações de execução usaram Podman 6.1.4 e
Docker Compose v2.40.3 no Fedora CoreOS 44 (uma máquina Podman no macOS,
ARM64, cgroups v2, SELinux em enforcing). O arquivo entregue precisa do
Compose 2.24 ou posterior.

**Não use o `podman-compose` 1.6.0.** Ele subiu a stack e um agente respondeu,
mas uma migração falha controlada ainda assim subiu o app dependente. O
Docker Compose recusou essa subida corretamente. Os números de versão dos
provedores são independentes; `podman-compose` 1.6.0 não é Docker Compose 1.6.0.

O quickstart continua sendo só Docker e direciona o Podman detectado para
este caminho manual, inclusive com `--no-sandbox`. A partir da raiz do
repositório configurado, escolha o executável real do Docker Compose (um
binário standalone ou plugin da CLI):

```bash
export PODMAN_COMPOSE_PROVIDER=/absolute/path/to/docker-compose
podman compose version
podman compose -f docker-compose.yml up -d
```

Confira se `podman compose version` identifica o Docker Compose. Usar `-f`
explicitamente mantém o override de build a partir do código-fonte do clone
fora desta instalação com imagens publicadas. Siga [Instalar](install.md) para
inicializar a organização e o modelo depois que os serviços subirem.

**Sandbox opcional.** O `pydantic-ai-backend` 0.2.39 funcionou tanto com
sockets Podman rootful quanto rootless. Ele não precisa de um novo backend nem
de uma nova versão. Use `docker-compose-podman.yml` para adaptar os mounts do
socket e do workspace (espaço de trabalho); prepare as permissões deles antes
de habilitar o perfil.

No Linux nativo com Podman rootless:

```bash
systemctl --user enable --now podman.socket
export SANDBOX_DOCKER_SOCKET="$XDG_RUNTIME_DIR/podman/podman.sock"
export SANDBOX_WORKSPACE_ROOT="$HOME/.local/share/agenticos/sandbox-workspaces"
mkdir -p "$SANDBOX_WORKSPACE_ROOT"
podman unshare chown 10001:10001 "$SANDBOX_WORKSPACE_ROOT"
export DOCKER_GID=0
```

Para Linux rootful, habilite o `podman.socket` do sistema, defina
`SANDBOX_DOCKER_SOCKET=/run/podman/podman.sock` e prepare o workspace com
`sudo install -d -o 10001 -g 10001 "$SANDBOX_WORKSPACE_ROOT"`. Execute o Compose
contra esse motor rootful. O grupo do socket dele normalmente é 0; um socket
rootful personalizado precisa do seu grupo real em `DOCKER_GID`.

Em uma máquina Podman rootless no macOS, as duas origens de bind pertencem à
VM Linux, não ao macOS. Provisione-as dentro dessa VM:

```bash
export SANDBOX_DOCKER_SOCKET="$(podman machine ssh 'printf "%s/podman/podman.sock" "$XDG_RUNTIME_DIR"')"
export SANDBOX_WORKSPACE_ROOT=/tmp/agenticos-sandbox-workspaces
podman machine ssh 'mkdir -p /tmp/agenticos-sandbox-workspaces && podman unshare chown 10001:10001 /tmp/agenticos-sandbox-workspaces'
export DOCKER_GID=0
```

Mantenha as chaves existentes da implantação. Defina um `SANDBOXD_TOKEN` não
vazio e `SANDBOX_URL=http://sandboxd:8080` no arquivo de ambiente que a stack
lê, como descrito em [configuração da sandbox](sandbox.md). Depois suba com os
dois arquivos:

```bash
podman compose -f docker-compose.yml -f docker-compose-podman.yml \
  --profile sandbox up -d
```

O override desabilita a rotulagem SELinux só para o `sandboxd`, que já tem acesso ao
socket do motor. Ele compartilha o rótulo do workspace com `:z` porque
sandboxes irmãs também o montam. Os contêineres da sandbox mantêm seus
próprios rótulos e `no-new-privileges`; não rotule o socket de novo nem
desabilite o SELinux globalmente. A propriedade do socket rootless mapeia para
o grupo 0 dentro do namespace de usuário.

Use um caminho de workspace persistente em um servidor: `/tmp` é só um
exemplo local. Persista as configurações de socket, workspace e grupo no
ambiente do operador para os comandos Compose seguintes. Um `DOCKER_HOST` do
host não muda o socket montado dentro do `sandboxd`.

Os caminhos verificados incluem uma execução (run) de agente por HTTP,
conclusão persistida, arquivos do workspace, saídas diferentes de zero,
timeouts, limites de memória/CPU/PID impostos e builds de imagem em tempo de
execução. A imagem de workbench entregue também leu/escreveu XLSX, renderizou
um gráfico e executou Node e LibreOffice. O modelo era um servidor de teste
determinístico compatível com OpenAI; o runtime de desktop e todas as
distribuições Linux não foram testados. Veja as
[verificações registradas](https://github.com/vstorm-co/agenticos/blob/main/docs/audits/podman-2026-11-03.md)
para versões, escopo e a reprodução da falha de migração.

## Dimensionando o host { #sizing-the-host }

Medido em uma implantação ociosa, não estimado:

| | em repouso | teto |
|---|---|---|
| `app` (2 workers uvicorn) | ~1,0 GB | 2,5 GB nos 4 workers padrão |
| `db` | ~1,3 GB com o ajuste abaixo | 2 GB |
| `worker` (um filho de ingestão) | 387 MiB | 2,5 GB (`WORKER_MEMORY_LIMIT`) |
| `frontend` | ~300 MB | 1 GB |
| `redis` | 9 MiB | 512 MB |

O número que decide o host é **`UVICORN_WORKERS`**. Cada worker é um processo
separado que importa a aplicação inteira — 460 MiB, gerado por spawn em vez de
fork, então nada é compartilhado. Quatro deles são 1,9 GB antes de uma
requisição chegar.

Dois workers servem a uma equipe de dez e ainda deixam um atendendo enquanto
[o watchdog](configuration.md#a-worker-whose-event-loop-has-stopped-turning)
substitui um irmão travado. Um worker é a configuração a evitar: um loop de
eventos bloqueado passa a ser a implantação inteira, até ele se matar.

Um host com pouca CPU mostra um sintoma diferente: linhas `Child process [N] died`
no log do `app` sem nenhum veredito do watchdog acima delas, enquanto toda
página está lenta. São workers que o supervisor do uvicorn matou por responder
tarde ao ping dele, não workers que falharam. Ele espera
[`UVICORN_WORKER_HEALTHCHECK_TIMEOUT`](configuration.md#a-worker-whose-event-loop-has-stopped-turning)
segundos, 60 por padrão. Olhe o CPU steal do host antes de aumentá-lo.

Duas configurações mantêm uma implantação lenta diagnosticável:

- **Todo log tem teto.** Cada serviço nos arquivos compose de produção escreve
  no máximo cinco arquivos de 20 MB. O padrão do Docker guarda o log de um
  contêiner até o contêiner ser removido, e nada no host faz a rotação dele.
- **O Postgres registra quanto cada instrução custa.** O serviço `db`
  pré-carrega `pg_stat_statements` e uma migração cria a extensão. Se o papel
  do banco de dados não pode criá-la, a migração registra um aviso e segue.
  `agenticos cmd doctor` imprime uma linha `query statistics` de qualquer forma.

!!! note "O banco de dados é ajustado contra o próprio limite"

    O `docker-compose-prod.yml` executa o Postgres com `shared_buffers=512MB`
    contra um limite de 2 GB, e dá a ele 512 MB de `/dev/shm` — o padrão do
    Docker é 64 MB, que uma varredura paralela sobre os vetores de uma coleção
    esgota, reportando `could not resize shared memory segment`. Mova o limite
    e mova o ajuste com ele; eles estão escritos um ao lado do outro por esse
    motivo.

    Ele também define `max_connections=200`, porque os pools podem abrir mais
    que os 100 de fábrica do Postgres: dois pools de 15 por worker uvicorn,
    então 120 nos quatro padrão, e mais 30 para o worker em segundo plano.
    Aumente junto com `UVICORN_WORKERS` ou `DB_POOL_SIZE`, ou o Postgres recusa
    conexões com "too many clients" antes que um pool possa enfileirá-las ou
    descartar a carga.

## Aponte os nomes para o host { #point-the-names-at-the-host }

Dois registros A, antes de qualquer outra coisa. O Let's Encrypt prova que
você controla um nome buscando um arquivo por HTTP de onde ele resolver,
então um certificado não é emitido até isso ser verdade e estar propagado.

```
app.example.com   A   203.0.113.10
api.example.com   A   203.0.113.10
```

!!! warning "Um curinga não faz isso por você"

    Se `*.example.com` já aponta para algum lugar — um site de marketing,
    normalmente — os dois nomes resolvem para lá. Um registro para o nome
    específico vence um curinga, então a correção é adicionar os dois acima em
    vez de remover o curinga.

Confira de um lugar que não seja o host, porque o host pode ter a própria
resposta:

```bash
dig +short app.example.com api.example.com
```

## Coloque-o no host { #get-it-onto-the-host }

```bash
sudo install -d -o "$USER" -g "$USER" /opt/agenticos
git clone https://github.com/vstorm-co/agenticos.git /opt/agenticos
cd /opt/agenticos
bash scripts/server-init.sh
```

O `server-init.sh` escreve `backend/.env`: gera os cinco segredos, pergunta os
dois nomes de host e um endereço para o Let's Encrypt, e deriva as URLs
públicas e a origem CORS do que você deu a ele. Ele não pede nenhuma chave de
provedor: elas vivem no cofre de cada organização. Ele se recusa a sobrescrever
um arquivo existente.

O clone é onde vivem os arquivos compose e esse arquivo de ambiente; nenhum
código executa a partir dele. O que executa são as duas imagens que o repositório
publica.

### As imagens { #the-images }

| | |
|---|---|
| `ghcr.io/vstorm-co/agenticos-backend` | A API, o worker e as migrações — uma imagem, três comandos |
| `ghcr.io/vstorm-co/agenticos-frontend` | O console |

Ambas são compiladas para `linux/amd64` e `linux/arm64` pelo
`.github/workflows/images.yml`. Uma versão (`v0.0.380`) publica `0.0.380` e
move `latest`; todo commit em `main` publica `edge` e `sha-<short>`. Os
arquivos compose leem a tag de `AGENTICOS_VERSION` em `backend/.env` e usam
`latest` por padrão.

Três regras que o workflow mantém, cada uma vale conhecer antes de confiar em
uma tag:

- **Só um commit em `main` é publicado.** Uma tag `v*` enviada de uma branch,
  ou uma execução disparada em uma, é recusada antes de qualquer compilação -
  então `latest` não passa da fronteira do pull request.
- **Uma versão em um commit que `main` já compilou não é recompilada.** O
  manifesto `sha-<short>` dela recebe a versão e `latest` como nomes extras,
  então os digests aos quais um host se fixou são exatamente os que a versão
  referencia.
- **Um commit sem imagens pode recebê-las.** Execute o workflow à mão com sua
  entrada `sha` — `gh workflow run images.yml --ref main -f sha=<commit>` — e
  ele publica a tag `sha-<short>` desse commit e nada que mude. Esse é o
  caminho para um commit anterior ao workflow, e para um cuja execução se perdeu.

!!! warning "Fixe uma versão em um host com o qual você se importa"

    `AGENTICOS_VERSION=0.0.380` em `backend/.env`, para que `make prod` em um
    dia ruim baixe o que executou ontem em vez do que foi lançado esta manhã. O
    `scripts/deploy.sh` fixa para você — na tag `sha-` do commit que ele
    implanta — exatamente enquanto a implantação executa.

    Fixe a partir do checkout dessa versão: `git checkout v0.0.380` ao lado da
    variável. A imagem do serviço de sandbox é fixada no arquivo compose, na
    versão com a qual o backend do mesmo commit fala, então um backend mais
    antigo executado de um checkout mais novo encontra um `sandboxd` mais novo — e
    `latest` de um checkout antigo é a mesma incompatibilidade ao contrário. O
    `scripts/deploy.sh` faz checkout do commit que implanta, então uma
    implantação ou rollback por script mantém os dois juntos.

Ambos os pacotes baixam anonimamente. Se um pull responder `unauthorized`, o
pacote se tornou privado ou um `docker login ghcr.io` obsoleto está no
caminho; nenhum dos dois é algo que um host conserte sozinho.

!!! danger "`backend/.env` guarda a chave que desembrulha toda credencial armazenada"

    `VAULT_MASTER_KEY` é o que torna legíveis as chaves de provedor, tokens de
    bot e credenciais MCP de uma organização. Perdê-la não tranca você para
    fora do produto; ela torna todo segredo nele irrecuperável. Faça backup do
    arquivo em um lugar que um disco perdido não possa levar consigo, e faça a
    rotação com [`agenticos cmd vault-rotate`](secrets.md#operations) em vez de
    editar.

Duas coisas opcionais sobre as quais ele não pergunta, ambas nesse arquivo:
`SMTP_*`, sem o qual convites e redefinições de senha não podem ser enviados,
e `LOGFIRE_TOKEN`, que é para onde vão os traces das execuções de agente.

## Escolha um proxy reverso { #choose-a-reverse-proxy }

Algo precisa encerrar o TLS e rotear os dois nomes. As duas opções abaixo
têm acesso aos mesmos contêineres; escolha conforme você já execute um.

!!! note "Deixe a compressão para a aplicação"

    A API aplica gzip nas próprias respostas, o proxy `/api/*` do console
    comprime de novo para o navegador o que quer que a API tenha comprimido, e
    o Next comprime suas páginas. Então o proxy não precisa de `gzip on`, e não
    deve apagar o `Accept-Encoding` do cliente: isso só desliga a compressão.
    Uma resposta que já carrega `Content-Encoding` passa pelo Nginx e pelo
    Traefik sem alteração.

### Opção A: Traefik { #option-a-traefik }

O caminho mais curto, e o a escolher em um host que já tem Traefik: os
contêineres carregam rótulos, o Traefik os descobre, pede o certificado e o
renova. Nada para recarregar e nenhum segundo arquivo de configuração para
manter em sincronia.

Se o Traefik ainda não estiver lá, o repositório entrega um:
`docker-compose-traefik.yml`, que é um entrypoint na 443 com um resolvedor
Let's Encrypt e a 80 redirecionando para ele.

```bash
docker network create traefik_webgateway
docker compose --env-file backend/.env -f docker-compose-traefik.yml up -d
```

Se o Traefik **já** está executando, deixe esses de lado e aponte
`TRAEFIK_NETWORK` para a rede que ele observa. Os overlays leem esse nome,
então nada do proxy existente precisa mudar.

Depois suba a stack com `PROXY=traefik`, que adiciona os dois arquivos overlay
que carregam os rótulos:

```bash
make prod PROXY=traefik
make prod-frontend PROXY=traefik
```

O `server-init.sh` já escreveu `PROXY=traefik` em `backend/.env`, que é de onde
o `scripts/deploy.sh` o lê — então implantações posteriores mantêm o proxy com
o qual este host foi configurado, em vez daquele que um script presumiu.

O proxy entregue lê todas as configurações estáticas dos argumentos do comando
Compose, incluindo `ACME_EMAIL` e `TRAEFIK_NETWORK`. Não monte também um
`traefik.yml` estático: o Traefik escolhe uma fonte estática e ignora esses
argumentos quando um arquivo estático está presente. O `traefik/dynamic.yml`
continua sendo a configuração de roteamento do provedor de arquivos, incluindo
HSTS. Upgrades de WebSocket passam sem middleware adicional; uploads fluem sem
limite de corpo do proxy.

!!! info "`exposedByDefault: false` está fazendo trabalho de verdade"

    É a configuração no `docker-compose-traefik.yml` que vale ler antes de
    executá-lo. Só `app` e `frontend` carregam `traefik.enable=true`, então
    Postgres, Redis, o worker e o daemon da sandbox são acessíveis a partir de
    nada fora do host — e isso é uma propriedade de *não ser rotulado*, então
    sobrevive a alguém adicionar um serviço sem pensar no proxy.

!!! warning "Alguns caminhos de requisição e query strings são credenciais"

    Estes segmentos de caminho abrem algo para quem os lê:

    - a chave de um link público, em `/a/<key>`, `/api/v1/public/artifacts/<key>` e
      `/api/v1/artifact-embed/<key>`, até o link ser rotacionado;
    - um endereço de conteúdo assinado, `/api/v1/artifact-content/<token>`, pelo
      seu tempo de vida;
    - o token de uma conversa compartilhada, em `/shared/<token>` e
      `/api/v1/conversations/shared/<token>`;
    - o token de um formulário de fluxo de trabalho, em `/f/<token>` e
      `/api/v1/public/workflow-forms/<token>`;
    - o token de um teste de webhook, em `/api/v1/workflow-webhook-tests/<token>` e
      `/api/v1/workflows/<id>/webhook-test/<token>`;
    - o token de um link de canal, em `/link/<token>` e
      `/api/v1/me/channel-link/<token>`;
    - o token de um convite, em `/invitations/<token>`,
      `/api/v1/invitations/<token>` e `/api/v1/invitations/<token>/accept`;
    - o token de retomada de uma execução de fluxo de trabalho, em
      `/api/v1/workflow-resume/<run_id>/<token>`.

    O mesmo vale para estes parâmetros de query:

    - `visitor` e `token` no socket do widget do agente,
      `/api/v1/embed/<key>/ws`: a chave de uma página hospedada, que retoma a
      conversa do visitante, e o token de visitante assinado do cliente;
    - `code` e `state` no retorno de um provedor de login,
      `/api/v1/oauth/<provider>/callback`, e `code` no `/auth/callback` do
      console;
    - `invitation_handle` em `/api/v1/oauth/<provider>/login` e
      `/api/v1/auth/kerberos/login`, que resgata o convite que ele representa;
    - `token` no `/reset-password`, `/auth/magic-link` e
      `/auth/email-change` do console, os links que uma redefinição de senha,
      um link de login e uma troca de e-mail enviam.

    Uma requisição feita de uma dessas páginas pode carregar seu endereço no
    cabeçalho `Referer`. A API substitui os segmentos da API e os valores
    desses parâmetros por `[REDACTED]` no próprio log de acesso, na linha do
    uvicorn para cada WebSocket aceito, em todo registro de log e nos spans do
    Logfire, incluindo a saída do console, os argumentos do endpoint e a cópia
    que o Logfire faz quando um span começa. Outros parâmetros de query, como
    `q`, `skip`, `limit` e ids, são mantidos.

    O Traefik pode manter, descartar ou mascarar um campo inteiro, mas não pode
    reescrever parte de um, então o `docker-compose-traefik.yml` descarta
    `RequestPath`, que inclui a query string, do log de acesso do Traefik. O
    Nginx pode reescrever parte de um valor, mas o `nginx/nginx.conf` descarta
    o caminho, a query string e o `Referer` do mesmo jeito, com o formato de
    log `agenticos_no_path` que cada bloco server referencia, para que a lista de
    caminhos secretos fique em um só lugar. Ambos os logs ainda têm o cliente,
    o status, o tamanho e a duração. O log de erro do Nginx escreve a linha da
    requisição e o `Referer` de uma requisição falha, e nenhuma configuração
    muda isso, então mantenha o log de erro no host. Se você precisar dos
    caminhos no log de acesso, remova essa regra de campo ou formato de log e
    trate o log como um segredo: mantenha-o no host e não o envie para um
    serviço de logs.

### Opção B: Nginx { #option-b-nginx }

Para um host onde o Nginx já encerra o TLS, ou onde o proxy não está no Docker
de forma alguma. A stack publica as duas portas em `127.0.0.1` e o Nginx as
acessa lá:

```bash
make prod
make prod-frontend
```

O `nginx/nginx.conf` é o modelo. Duas substituições antes de ele servir
qualquer coisa: o `server_name` em cada bloco é `${DOMAIN:-localhost}`, e o
Nginx não expande isso — coloque os dois nomes de host à mão. Os certificados
são seus para obter e renovar, e também o cabeçalho
`Strict-Transport-Security`, que o backend deliberadamente deixa para o que
quer que encerre o TLS. O log de acesso do modelo omite o caminho da
requisição, a query string e o `Referer`; *Alguns caminhos de requisição e
query strings são credenciais*, acima, diz por quê e o que o log de erro ainda
escreve.

O modelo exige **Nginx 1.25.1 ou posterior**, porque usa `http2 on`. O Nginx
1.24 do Ubuntu 24.04 precisa de um pacote mais novo ou de
`listen 443 ssl http2;` (e o equivalente IPv6) no lugar das diretivas
separadas `http2 on;`. Instale o modelo dentro do contexto `http`, por exemplo
como `/etc/nginx/conf.d/agenticos.conf`, depois execute `nginx -t` antes de
recarregar.

O host da API e as rotas de upload multipart listadas do console definem
`client_max_body_size 105m;`: o maior de
`MAX_UPLOAD_SIZE_MB`, `CHAT_MAX_UPLOAD_SIZE_MB`, `EMBED_MAX_UPLOAD_SIZE_MB` e
`ML_MAX_UPLOAD_SIZE_MB`, mais 5 MiB para o enquadramento multipart. Aumente
**ambos** os limites do proxy ao aumentar essa maior configuração. Caso contrário, o Nginx usa 1 MiB
por padrão, incluindo o enquadramento, e rejeita uploads antes que cheguem à
aplicação. O console encaminha uploads do próprio host; páginas hospedadas
chamam o host da API.

Páginas do console, autenticação e JSON comum mantêm um limite de 1 MiB.
Adicione novas rotas de upload do console à lista de locations de upload do
modelo ao introduzi-las. O proxy da API encaminha upgrades de WebSocket em
todo caminho, incluindo `/api/v1/ws/`, chat e voz incorporados, e mídia de
telefone. HTTP comum mantém `Connection: close`.

!!! warning "`BIND_HOST` é uma configuração de segurança, não de conveniência"

    O padrão loopback é o que faz o limite de taxa de autenticação significar
    alguma coisa. `RATE_LIMIT_TRUST_FORWARDED_FOR` diz à API para contar uma
    tentativa contra o endereço que o proxy encaminha, então o que quer que
    tenha acesso à API *passando* do proxy escolhe o endereço contra o qual suas
    tentativas são contadas. Defina `BIND_HOST=0.0.0.0` só para um proxy em uma
    máquina diferente, e restrinja a porta a ele no firewall.

!!! warning "O frontend é um projeto compose próprio"

    O Compose nomeia um projeto pelo diretório, então as duas stacks eram
    `agenticos` — e subir o frontend então reportava os cinco contêineres do
    backend como **órfãos**, com a sugestão do próprio compose de executar o
    comando de novo com `--remove-orphans`. Aceitar esse conselho para a API, o
    banco de dados, o Redis e o worker. Os alvos `make` e o
    `scripts/deploy.sh` passam `-p agenticos-frontend`, então o aviso sumiu. Os
    arquivos compose também não fixam nomes de contêiner — cada projeto referencia
    os seus, então duas stacks em um host não podem tomar os contêineres uma da
    outra, e o `deploy.sh` espera pelos serviços `app` e `frontend` em vez de
    por um nome. Uma implantação anterior às duas correções é recriada sob os
    novos nomes no próximo `up`; nada precisa ser removido à mão.

    Os dois projetos ainda se encontram em uma rede com nome fixo -
    `agenticos_edge` em produção, `agenticos_backend` no servidor de dev -
    porque o frontend entra nela como rede externa. Um host executando **duas**
    stacks do AgenticOS separa `AGENTICOS_EDGE_NETWORK` e
    `AGENTICOS_DATA_NETWORK` (ou `AGENTICOS_NETWORK`) no `backend/.env` de cada
    stack; caso contrário, `db`, `redis` e `app` das duas stacks resolvem em
    uma bridge, e uma requisição pode ter acesso ao banco de dados do vizinho.

## Suba-o e crie a primeira conta { #start-it-and-create-the-first-account }

`make prod` baixa as imagens, sobe a stack e executa as migrações — a última como
um serviço `migrate` pelo qual a API espera, então um `docker compose up -d` à
mão nos mesmos arquivos faz o mesmo. O primeiro pull tem cerca de 2 GB; um
posterior são as camadas que mudaram.

Depois crie uma organização, um proprietário e um agente funcionando:

```bash
docker compose --env-file backend/.env -f docker-compose-prod.yml \
  exec -T app agenticos cmd bootstrap \
  --email you@example.com --password 'a real password' \
  --org 'Your Company' --provider anthropic --api-key sk-ant-...
```

A chave de provedor aqui é sobre a qual os dois agentes iniciais executam. Sem
ela, eles são criados e não podem responder; todo outro provedor é adicionado
no produto, por organização, a partir do cofre.

!!! tip "Confira de fora, não do host"

    ```bash
    curl -fsS https://api.example.com/api/v1/health
    curl -fsSo /dev/null -w '%{http_code}\n' https://app.example.com
    ```

    Uma stack saudável no host e inacessível da internet é DNS, o firewall ou
    o certificado — três coisas que uma health check dentro do host
    não pode ver.

Depois, uma vez, à mão: entre, convide alguém (o que prova o `SMTP_*`) e envie
uma mensagem ao AgenticOS (o que prova a chave de provedor e o WebSocket).
Cada um percorre um caminho que nada mais aqui confere.

!!! info "Os cabeçalhos de segurança vêm do backend, então qualquer proxy está coberto"

    Uma Content-Security-Policy, `X-Frame-Options: DENY`,
    `X-Content-Type-Options: nosniff`, `Referrer-Policy` e `Permissions-Policy`
    são definidos em toda resposta — incluindo o 500 de uma exceção não
    tratada, que é construído fora da stack de middleware e os carimba ele
    mesmo. A documentação interativa da API descarta só a CSP, porque o Swagger
    carrega ativos que uma política estrita proíbe.

    **O HSTS é deliberadamente deixado para o proxy**, que é onde o TLS
    encerra. Um proxy que define a própria CSP deve ser pelo menos tão estrito
    quanto esta.

### Serviços na sua própria rede { #services-on-your-own-network }

Uma requisição que um membro configura — uma etapa HTTP de fluxo de trabalho,
uma fonte Git, de site ou S3, um agente A2A ou uma conexão MCP — é recusada
quando seu host resolve para um endereço privado, então uma wiki, um servidor
Git ou um servidor MCP dentro da sua rede está fora de alcance por padrão.
Para abrir um, liste-o em `OUTBOUND_PRIVATE_ALLOWLIST` em `backend/.env`, como
um host, um `.suffix`, um endereço ou uma faixa CIDR, e reinicie a API e o
worker. Veja a linha da configuração na
[referência de configuração](configuration.md#project-settings) para as formas,
o que é recusado liste você o que listar e o que toda conta pode então
acessar. Liste só serviços que verificam a própria credencial.

`agenticos cmd doctor` reporta a lista como sua linha `private network`. Ele
falha quando uma faixa listada cobre o banco de dados ou o Redis, e avisa
sobre uma faixa mais ampla que /16 (IPv4) ou /48 (IPv6).

### Ligando a sandbox { #turning-the-sandbox-on }

O serviço que executa o código de um agente fica atrás de um perfil compose,
porque é o contêiner que tem acesso ao socket do Docker, e montar isso em um host
compartilhado deve ser uma decisão, não um padrão. Três coisas, uma vez:

```bash
make sandbox-token                       # writes SANDBOXD_TOKEN to backend/.env
sudo mkdir -p /var/lib/agenticos/sandbox-workspaces
sudo chown 10001:10001 /var/lib/agenticos/sandbox-workspaces
```

Depois uma implantação o sobe: o `scripts/deploy.sh` passa `--profile sandbox`
quando `SANDBOXD_TOKEN` em `backend/.env` tem um valor, então o próprio host
diz se executa um. Como `make` e o quickstart, ele exporta `DOCKER_GID` para o
`group_add` da sandbox: o grupo do socket no Linux (seguindo links
simbólicos), ou `0` no Docker Desktop, onde o socket montado pertence à VM. Um
`DOCKER_GID` explícito no ambiente ou na linha de comando do `make` tem
precedência. Nada mais no `.env` é necessário: o backend tem acesso ao daemon por
meio de uma *conexão* de sandbox que alguém cria no console, e
`http://sandboxd:8080` é reconhecido como sendo da própria implantação.

Para manter builds pesados fora deste host, execute a sandbox em uma máquina
própria, ou ao lado dele: [Execute sandboxes na própria máquina](howto/remote-sandbox.md).

!!! warning "Um perfil do qual o compose não é avisado é um serviço que o compose para"

    `up -d` no mesmo projeto sem `--profile sandbox` não deixa a sandbox em
    paz — ele a para. Então um host que a subiu à mão a teve retirada pela
    implantação seguinte, com a execução de código de um agente falhando por
    motivos bem longe da implantação que a causou (#1506). É por isso que o
    script lê o token em vez de aceitar uma flag.

## Implantando uma mudança { #deploying-a-change }

### Memória nativa e continuidade de rotinas { #native-memory-upgrade }

Antes desta atualização, faça os [backups do banco de dados, da mídia e da chave do cofre](#backups)
e coordene a implantação da API e do worker. Use o passo normal de migração da
implantação; não copie linhas nem crie agendamentos substitutos manualmente.

Antes de aplicar `0285_member_proactivity.py`, pare os produtores da API/de varredura e drene os trabalhos proativos ativos, depois pare os workers. A migração recusa enquanto um trabalho de modelo de watch ou noturno estiver executando e preenche o trabalho enfileirado com uma chave de concorrência compartilhada por membro. Atualize API e workers juntos para que novos trabalhos usem a mesma chave; um watch e uma olhada noturna para uma pessoa não devem gastar independentemente a mesma cota restante.

- `0248_drop_memory_mem0.py` recusa a atualização enquanto `memory_mem0`
  permanecer em qualquer spec de rascunho ou publicada armazenada. Antes de
  tentar de novo, inventarie todo endpoint e mapeamento de credencial do
  cofre a partir do backup, apague as memórias externas e verifique a
  conclusão em cada provedor. Só então remova esses vínculos explicitamente
  de `agents.draft_spec` e `agent_versions.spec`. Uma exportação sozinha não é
  um apagamento. Guarde a evidência da limpeza, revise chaves do cofre sem uso
  e revogue credenciais aposentadas. A migração não faz nenhuma requisição
  remota e nunca presume que uma purga deu certo. Se uma build de
  desenvolvimento anterior já retirou os vínculos, recupere o inventário do
  backup pré-atualização dela e faça a mesma purga; o apagamento nativo de
  pessoa/agente não tem acesso a esses dados externos.
- `0251_primary_conversations.py` e `0258_primary_channel_history.py`
  estabelecem chats privados primários. Um mapeamento existente vence. Só o
  histórico de canal comprovadamente privado e vinculado é adotado uma vez;
  históricos de projeto/grupo e ambíguos permanecem separados. Não execute o
  preenchimento de novo depois que alguém limpar um chat primário.
- IDs, agendamentos e logs de rotina existentes permanecem no lugar. A
  migração de entrega `0255_trigger_delivery.py` dá às rotinas antigas
  `run_log`; rotinas novas usam por padrão um chat primário ou a conversa de
  origem confiável delas. Revise o destino, a pessoa atuante, o fim e o
  orçamento em **Rotinas**, em vez de criar cópias.
- `0259_trigger_version_pin.py` suporta fixações de versão imutáveis. Uma
  fixação e um ambiente nomeado são exclusivos. Limpe uma fixação antes de
  excluir sua versão. Uma execução em espera mantém sua versão admitida;
  `0260_routine_run_origin.py` mantém sua origem para que excluir uma rotina
  não libere sua barreira de autorização.
- `0261_watch_attempt_status.py` inicia o rastreamento explícito de tentativas
  sem adivinhar o histórico mais antigo de sucesso/falha. Uma verificação
  indisponível ou incompleta não avança a data/hora de sucesso. Revise watches
  existentes e o acesso às contas deles: linhas históricas não provam como o
  consentimento foi originalmente dado.

Escolha um modelo explicitamente antes de habilitar a manutenção de memória; o
briefing diário mantém as configurações existentes de modelo/orçamento da
organização. Com `0262_watch_agent_sources.py`, watches usam seu agente
selecionado e mantêm fontes aprovadas nas execuções. Watches existentes exigem
que o proprietário selecione um agente e aprove suas fontes antes de executar de
novo; IDs e achados são preservados. Confira
[governança](governance.md#proactive-work) e a [configuração de canal](channels.md#sms),
incluindo `PUBLIC_BASE_URL` e links de identidade SMS expirados. Em uma
organização de teste, verifique um chat privado, a Atividade/entrega de uma
rotina, pausa/expiração e um watch de fonte indisponível antes de habilitar
uma implantação mais ampla.

### A fronteira do histórico de novas tentativas na 1.25.0 { #retry-history-upgrade }

A versão 1.25.0 adota os resultados de ferramenta `retried` do Pydantic AI
2.61 e mensagens `retry-feedback` separadas. Históricos existentes e pontos de
verificação de execução carregam sem migração de banco de dados nem
republicação de agentes. Históricos contendo essas partes precisam do novo
leitor: um backend mais antigo não pode reproduzir esses formatos de mensagem.

Atualize todos os processos de API e worker juntos, drenando ou parando os
processos antigos antes que os novos aceitem trabalho. Não misture réplicas de
backend mais antigas e mais novas contra o mesmo banco de dados. Depois que
qualquer uma das novas formas de nova tentativa tiver sido escrita, um rollback
só de código através dessa fronteira não é suportado; é necessário manter o
novo leitor ou restaurar um snapshot do banco de dados anterior à atualização.

### À mão { #by-hand }

```bash
remote=$(ssh you@your-host 'mktemp -t agenticos-deploy.XXXXXX')
ssh you@your-host "cat > $remote" < scripts/deploy.sh
ssh you@your-host "trap 'rm -f $remote' EXIT; bash $remote <commit-sha>"
```

O `scripts/deploy.sh` busca esse commit, espera as imagens que o CI publicou
para ele (`sha-<short>`, normalmente já lá), baixa-as, reinicia, e espera a
API, o worker em segundo plano e o frontend reportarem saúde antes de retornar, seja com código diferente de zero ou não. Ele aceita um
**commit** em vez de uma branch, então o que é implantado é o que foi revisado,
não para onde `main` avançou desde então — e o que executa é byte a byte o que o
CI compilou, em um host que nunca precisa do toolchain.

Depois de baixar as imagens e preparar os runtimes, o script para a API e o
worker em segundo plano da stack Compose atual antes de aplicar as migrações.
Isso impede que escritores antigos usem regras de privacidade desatualizadas.
Uma parada falha aborta a implantação antes da migração. O script verifica a
saúde dos serviços antes de reportar sucesso. Para vários hosts, drene as
outras réplicas de API e worker separadamente.

!!! warning "Copie-o para o host, depois execute-o — não o canalize para `bash -s`"

    Sob `bash -s`, o script é a própria entrada padrão do shell, e o primeiro
    comando nele que lê stdin consome o resto. `docker compose exec` encaminha
    stdin para o contêiner mesmo com `-T`, então a migração comeu tudo abaixo
    de si, o bash chegou ao EOF, e a implantação saiu com **0** sem nunca ter
    compilado o frontend nem esperado contêiner algum. O site estava fora do ar
    e a implantação estava verde ([#1488](https://github.com/vstorm-co/agenticos/issues/1488)).

    Duas conexões em vez de uma é o que impede o procedimento de poder se
    truncar.

Não é zero-downtime. O Compose recria os contêineres cuja imagem mudou, então
o site fica indisponível pelos poucos segundos que isso leva.

### Retenção de imagens de versão { #release-image-retention }

Antes de baixar, o script remove imagens de versão antigas e sem uso apenas de
`ghcr.io/vstorm-co/agenticos-backend`, `agenticos-frontend` e `agenticos-browser`.
Ele mantém dois IDs de imagem sem uso adicionais por repositório, os mais novos
primeiro; várias tags SHA ou de versão em um ID contam como uma imagem. Só
tags `sha-<hex>` e de versão numérica são elegíveis. Todos os aliases de um ID
removível são removidos juntos, sem `--force`. `--no-prune` também impede a
exclusão implícita de imagens pai sem tag.

Todo contêiner executando ou parado no host protege sua imagem, incluindo outros
projetos Compose. Uma imagem-alvo, qualquer tag mutável/manual, ou uma tag ou
digest em outro repositório também protege o ID inteiro. Imagens de
sandbox/runtime, imagens penduradas e volumes da aplicação estão fora dessa
limpeza. Essas proteções podem manter mais imagens que a cota de imagens sem
uso.

O hash do diretório de implantação separa fixações para stacks que compartilham
um host. Tags locais `deploy-<stack-hash>-current` e `deploy-<stack-hash>-rollback` preservam a última
imagem saudável de cada componente e sua antecessora depois que os contêineres
são substituídos. No primeiro uso, `deploy-<stack-hash>-current` é semeada a partir dos contêineres saudáveis desta stack, não do checkout;
IDs de imagem saudável inconsistentes recusam a implantação. As fixações só
avançam depois que os novos serviços passam nas verificações de saúde.
Implantações falhas mantêm as fixações registradas, e reimplantar a mesma
imagem não substitui seu rollback. Continue fazendo rollback por um SHA de
commit aprovado; essas tags locais são marcadores de retenção, não versões de
registro.

O script exige pelo menos **5 GiB livres** no sistema de arquivos de
armazenamento do Docker antes de cada pull e depois da preparação opcional de
runtime. Ele confere `DockerRootDir` e o armazenamento padrão
`/var/lib/containerd` quando presente. Isso é um piso de capacidade, não uma
reserva nem uma estimativa de tamanho de imagem; monitore armazenamentos
containerd personalizados separadamente. As imagens de backend e frontend são
baixadas antes que qualquer serviço seja reiniciado. Uma recusa por capacidade
insuficiente reporta o sistema de arquivos e o espaço disponível: libere
espaço fora das proteções ou expanda o armazenamento, depois tente de novo a
implantação aprovada. Nunca use um `docker image prune -a` genérico para
implementar esta política.

No Docker Desktop, o diretório de armazenamento fica dentro da VM Linux dele.
O script mede o espaço livre da VM por meio de um contêiner temporário, somente
leitura e isolado da rede, usando uma imagem de backend já em cache,
preferencialmente a última saudável. A verificação não pode baixar imagens e é
removida automaticamente. Ele também confere o sistema de arquivos do host que
contém o diretório de implantação; monitore separadamente o sistema de
arquivos do host de um disco de apoio personalizado da VM. Este procedimento
de atualização exige uma imagem de backend em cache; complete primeiro a
instalação inicial normal.

### Do GitHub, com uma aprovação { #from-github-with-an-approval }

O `.github/workflows/deploy.yml` oferece cada versão estável publicada para
implantação e espera alguém aprová-la. Essa barreira é **uma configuração do
repositório, não uma etapa no arquivo** — sem ela, o workflow implanta cada
versão estável publicada sem supervisão.

Configure uma vez:

1. **Configurações → Environments → New environment**, nomeado `production`.
2. Marque **Required reviewers** e adicione quem pode aprovar. Essa é a barreira.
3. Adicione as variáveis do ambiente: `SITE_URL`, `API_URL`, e `APP_DIR` se o
   checkout não estiver em `/opt/agenticos`.
4. Adicione os segredos abaixo.

!!! warning "Cancele uma implantação que você não pretende aprovar"

    Toda execução compartilha o grupo de concorrência `deploy-production`, e
    uma execução em espera na trava de aprovação o mantém. Ela não expira
    sozinha — o GitHub cancela uma sem ação após 30 dias — então até alguém
    aprová-la ou cancelá-la, versões posteriores enfileiram atrás de uma
    decisão que ninguém vai tomar, e o servidor continua executando o que foi
    implantado por último.

    Então uma implantação contra a qual você decidiu é cancelada, não deixada.
    Uma deixada esperando em um commit superado bloqueou três execuções
    posteriores aqui antes que alguém notasse a fila em vez das execuções.

    O `deploy-queue.yml` é o que acontece quando ela é deixada mesmo assim: a
    cada seis horas ele cancela uma execução de Deploy que esperou mais de doze
    por uma aprovação, e abre uma issue referenciando a execução e o quanto a última
    versão estável avançou desde a última implantação bem-sucedida. Ele não
    aprova nada e não implanta nada — ele drena a fila para que a próxima
    versão publicada chegue à barreira, e diz que fez isso. Execute-o à mão com
    `gh workflow run deploy-queue.yml`.

!!! danger "Aprovar da fila do ambiente aprova a execução **mais antiga**"

    Que é a obsoleta. Uma aprovação tardia dada lá implanta o commit de quando
    a fila travou, não o commit que acabou de ser enviado — foi assim que um
    commit de duas semanas chegou a este servidor. Aprove da página da
    execução do commit que você quer dizer, ou inicie uma nova com
    `gh workflow run deploy.yml --ref main -f ref=v1.34.3` e aprove essa.

| Segredo | O quê |
|---|---|
| `DEPLOY_HOST` | O endereço do host |
| `DEPLOY_USER` | A conta à qual o checkout pertence |
| `DEPLOY_SSH_KEY` | Uma chave privada cuja metade pública está no `authorized_keys` dessa conta |
| `DEPLOY_KNOWN_HOSTS` | `ssh-keyscan your-host`, executado de um lugar em que você confia |

Gere a chave para isso e nada mais:

```bash
ssh-keygen -t ed25519 -N '' -C 'github-actions-deploy' -f deploy_key
ssh-copy-id -f -i deploy_key.pub you@your-host
ssh-keyscan your-host                    # → DEPLOY_KNOWN_HOSTS
cat deploy_key                           # → DEPLOY_SSH_KEY, then delete it locally
```

!!! note "A chave do host é um segredo, não um `ssh-keyscan` no momento da implantação"

    Escanear no momento da implantação confia no que quer que responda naquele
    endereço, que é o que uma chave de host existe para impedir. Escaneie uma
    vez, de um lugar em que você confia, e armazene a resposta.

Uma execução então aparece com **Review deployments**; aprová-la inicia o job.
`workflow_dispatch` executa o mesmo job contra uma ref que você referencia, que é como
um rollback é feito, e passa pela mesma aprovação.

## Backups { #backups }

Um volume importa, e não é óbvio qual:

| Volume | Guarda | Backup |
|---|---|---|
| `postgres_data` | tudo — agentes, conversas, credenciais seladas | **sim** |
| `media_data` | arquivos enviados, antes da ingestão | sim |

O cache não tem volume algum. Baldes de limite de taxa, reivindicações de
deduplicação de canal e respostas de vínculo todos carregam um TTL e todos se
reconstróem, então o Valkey executa com `--save ''` e começa vazio após uma
reinicialização. Um host que executou uma versão anterior ainda carrega um volume
`agenticos_redis_data` que nada monta mais; `docker volume rm agenticos_redis_data`
o remove.

```bash
docker compose --env-file backend/.env -f docker-compose-prod.yml exec -T db \
  sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > "agenticos-$(date +%F).dump"
```

Os identificadores vêm do próprio ambiente do contêiner em vez de serem
escritos por extenso, porque ambos são configurações: uma implantação que
mudou qualquer um deles obteria, caso contrário, um arquivo vazio e um erro que
ninguém lê ao passar.

!!! danger "Um backup do banco de dados sem `backend/.env` não é um backup"

    As credenciais nele são seladas com `VAULT_MASTER_KEY`. Restaurado ao lado
    de uma chave diferente, toda chave de provedor, token de bot e credencial
    MCP no dump é ilegível — e o produto dirá isso a você uma recusa de cada vez.

## Fazendo rollback { #rolling-back }

| | Como |
|---|---|
| **Código** | Implante o commit anterior: `workflow_dispatch` com seu sha, ou `scripts/deploy.sh`. As imagens ainda estão no registro, então isso é um pull, não um build. Um commit sem imagens `sha-<short>` — anterior ao `images.yml`, ou com sua execução perdida — é publicado primeiro com `gh workflow run images.yml --ref main -f sha=<commit>`; a implantação referencia esse comando quando desiste de esperar |
| **Schema** | `agenticos db downgrade --revision=-1`, depois implante o código que combina |
| **Dados** | `pg_restore` no dump, depois confira a migração que o código espera |
| **Serviço de sandbox** | Volta com o código: os arquivos compose da versão anterior referenciam seu `sandboxd`, então implante a partir dessa tag, como o `scripts/deploy.sh` faz. Workspaces retidos e perfis do Browser ficam em `SANDBOX_WORKSPACE_ROOT`. Um host usando o atualizador segue seu [guia do operador](https://github.com/vstorm-co/agenticos/tree/main/deploy/updater#returning-to-the-previous-sandboxd) |

Fazer rollback de código **através de uma migração é uma decisão, não um
comando**. O código antigo encontra um schema que nunca viu; se isso funciona
depende da migração. Leia-a antes de presumir.

## Resumo { #recap }

- **Um host, Compose, um proxy na frente.** Sete contêineres — um deles executa
  as migrações e sai — dois deles com estado,
  todos baixados — nada é compilado no host. Fixe `AGENTICOS_VERSION`.
- **`UVICORN_WORKERS` decide quanto o host custa.** 460 MiB por worker, nada
  compartilhado. Dois para uma equipe, quatro para tráfego real.
- **DNS antes de tudo.** Nenhum certificado é emitido até os nomes resolverem
  para o host.
- **A aprovação é uma configuração do repositório**, não uma linha no workflow.
  Sem revisores obrigatórios no ambiente `production`, todo merge se implanta
  sozinho.
- **Faça backup de `postgres_data` e `backend/.env` juntos.** Qualquer um sem
  o outro não é uma restauração.

## Imagens de fork e verificação local { #fork-images-and-local-verification }

O Compose e o `scripts/deploy.sh` aceitam `AGENTICOS_IMAGE_PREFIX`, com padrão
`ghcr.io/vstorm-co/agenticos`. Defina-o para o prefixo de imagem da aplicação
do fork e defina `AGENTICOS_SOURCE_REPOSITORY` para o `owner/repository` dele
no GitHub. As imagens de backend, frontend e browser usam esse prefixo; o
daemon de sandbox, versionado separadamente, continua uma dependência upstream.
O workflow Images usa por padrão o prefixo GHCR em minúsculas do próprio
repositório. Uma variável de repositório do GitHub de mesmo nome pode
sobrescrevê-lo; as permissões de pacote precisam cobrir esse destino.

Fazer fork não configura segredos SSH, revisores de ambiente nem proteções do
repositório. Verifique-os antes de habilitar a implantação disparada por
versão. Para o plugin e uma verificação local descartável com imagens
publicadas, veja
[Operar o AgenticOS com um cliente de IA](howto/operate-with-ai.md).
