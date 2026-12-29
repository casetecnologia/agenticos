---
source_sha: "2453a3b306af"
---

# Instalar { #install }

Dois comandos levam de uma máquina com Docker a um agente que responde: `docker compose up -d` contra um arquivo baixado e um bootstrap dentro do contêiner que ele iniciou. Esta página são esses dois comandos, a compilação a partir do código-fonte para quem muda o código e o que fazer quando algo não sobe.

Cada etapa é idempotente — execute qualquer uma delas de novo sempre que não tiver certeza de que funcionou.

## Um comando { #one-command }

```bash
curl -fsSL https://raw.githubusercontent.com/vstorm-co/agenticos/main/scripts/quickstart.sh | bash
```

`scripts/quickstart.sh` precisa de Docker e nada mais — o plugin Compose na versão 2.24 ou posterior, que ele verifica. Ele baixa `docker-compose.yml` na versão mais recente para `./agenticos`, escreve um `.env` ao lado dele (modo 0600) com uma `SECRET_KEY`, `VAULT_MASTER_KEY` e token de sandbox gerados, faz quatro perguntas, baixa as imagens publicadas e sobe a pilha — console incluído —, cria uma organização com um proprietário e um agente publicado e, opcionalmente, espelha o registro MCP. Executado de dentro de um clone, ele constrói as mesmas imagens a partir da árvore. Um `docker-compose.yml` que pertence a outro projeto permanece inalterado: a instalação vai para `./agenticos` ao lado dele.

Ele aceita `--check` para apenas relatar o que está faltando, `--dry-run` para imprimir cada comando que executaria sem executar nenhum e `--yes` com `--provider`, `--api-key`, `--email`, `--password` e `--org` para uma instalação sem supervisão.

Tudo abaixo é o que ele faz, caso você prefira fazer você mesmo — e não há etapa que ele execute que você não possa.

## Requisitos { #requirements }

Implantações Podman usam o [caminho manual do provedor Docker Compose](deploy.md#podman-support), com um override adicional para permissões de socket e workspace (espaço de trabalho) da sandbox. O quickstart suporta Docker; `podman-compose` 1.6.0 não é suportado.

| Para | Você precisa de |
|---|---|
| **Executá-lo** | Docker com o plugin Compose, 2.24 ou posterior — Docker Desktop, OrbStack ou Engine com `docker-compose-plugin`. <https://docs.docker.com/get-docker/> |
| **Mudá-lo** | O acima, mais GNU Make, [uv](https://docs.astral.sh/uv/) e [bun](https://bun.sh) — `make install` verifica os três |

!!! warning "No Windows, use WSL2"

    O Makefile e os auxiliares de shell assumem bash. **WSL2** ou **Git Bash**. Assim que você estiver dentro de um deles, tudo abaixo é idêntico.

!!! note "Cookies de login e hosts compartilhados"

    O console usa os cookies `agenticos_access_token` e `agenticos_refresh_token` para evitar sobrescritas acidentais por aplicativos com nomes de cookie genéricos. Depois de atualizar a partir dos nomes antigos, entre de novo uma vez. A migração `0173_revoke_cookie_sessions.py` encerra sessões de login existentes, incluindo cadeias de atualização rotacionadas e personificações. Clientes de API baseados em sessão também precisam entrar de novo; chaves de API não são afetadas. Rebaixar nunca reativa sessões revogadas.

    Dê a aplicativos sem relação nomes de host separados. Cookies são compartilhados entre portas no mesmo nome de host; nomes específicos do aplicativo evitam colisões acidentais, mas não impedem outro aplicativo nesse nome de host de receber seus tokens.

## Execute-o a partir das imagens publicadas { #run-it-from-the-published-images }

O produto são duas imagens, `ghcr.io/vstorm-co/agenticos-backend` e `ghcr.io/vstorm-co/agenticos-frontend`, publicadas por [cada versão](https://github.com/vstorm-co/agenticos/releases) para amd64 e arm64. O `docker-compose.yml` na raiz do repositório as baixa e inicia tudo em torno delas, e funciona sozinho:

```bash
mkdir agenticos && cd agenticos
curl -fsSLO https://raw.githubusercontent.com/vstorm-co/agenticos/main/docker-compose.yml
docker compose up -d
```

Isso baixa as imagens e inicia **Postgres (com pgvector), Redis, a API, o worker em segundo plano e o console**, executa as migrações e responde em <http://localhost:3000>. O primeiro download é de cerca de 2 GB.

```mermaid
flowchart LR
    F["frontend<br/>:3000"] --> A["api<br/>:8000"]
    A --> PG[("postgres<br/>pgvector")]
    A --> RD[("redis")]
    A --> SD["sandboxd<br/><i>holds the Docker socket</i>"]
    WK["worker<br/><i>claims jobs</i>"] --> PG
    M["migrate<br/><i>runs once, exits</i>"] --> PG
```

!!! success "Não há `.env` para escrever primeiro"

    Cada variável em `docker-compose.yml` tem um padrão, deliberadamente. Escreva um `.env` ao lado dele quando houver algo para mudar — tudo opcional:

    | | |
    |---|---|
    | `AGENTICOS_VERSION` | Qual versão executar. `latest` quando não definida; uma versão como `0.0.380` para fixar uma, `edge` para o que quer que a `main` tenha publicado por último. Fixe com o `docker-compose.yml` dessa versão ao lado (`https://raw.githubusercontent.com/vstorm-co/agenticos/v<version>/docker-compose.yml`): o arquivo fixa o `sandboxd` com o qual o backend dessa versão fala |
    | `PUBLIC_API_URL`, `PUBLIC_WS_URL`, `PUBLIC_SITE_URL` | O que é dito ao *navegador* para chamar, quando o host é acessado por um nome diferente de `localhost`. `FRONTEND_URL` e `CORS_ORIGINS` do backend são o mesmo fato do lado dele |
    | `OAUTH_PROVIDERS`, `CHAT_MAX_UPLOAD_SIZE_MB` | Os botões de entrada que o console oferece e o que o compositor recusa antes de enviar |
    | `SECRET_KEY`, `VAULT_MASTER_KEY` | Opcionais em um laptop, onde os padrões são uma constante do repositório e um cofre (vault) selado sob ela. `scripts/quickstart.sh` gera ambas; à mão, `openssl rand -hex 32` cada — e faça backup da chave do cofre com o banco de dados, porque um dump restaurado ao lado de uma chave diferente é ilegível |
    | Qualquer coisa de `backend/.env.example` | Uma chave de provedor, SMTP, um token Logfire — os contêineres leem o mesmo arquivo |

    As imagens leem esse `.env`, e `backend/.env` quando há um, de modo que um clone mantém suas configurações onde o restante desta documentação diz para olhar.

O serviço de sandbox — aquele que dá a um agente um contêiner para executar código — só é iniciado com o perfil `sandbox` ativado, porque ele tem acesso ao socket do Docker e se recusa a iniciar sem um token próprio:

```bash
echo "SANDBOXD_TOKEN=$(head -c 32 /dev/urandom | base64)" >> .env
docker compose --profile sandbox up -d
```

O token é gerado uma vez e depois mantido intacto. Regenerá-lo deixa órfãos todos os workspaces mantidos pelo serviço. (`scripts/quickstart.sh` faz ambas as coisas por você.)

## Ou construa-o a partir de um clone { #or-build-it-from-a-clone }

```bash
git clone https://github.com/vstorm-co/agenticos
cd agenticos
make dev
```

Um clone tem `docker-compose.override.yml` ao lado do arquivo base, e o Compose mescla os dois sozinho — de modo que o mesmo `docker compose up` que baixa imagens em um diretório vazio as constrói a partir da árvore aqui, monta o código-fonte por bind e recarrega a API a cada edição. É isso que `make dev` executa, com o perfil sandbox ligado e um `SANDBOXD_TOKEN` gerado em `backend/.env` primeiro (ele nunca regenera um que está lá).

Quando você quiser mudar algo — uma chave de provedor no host, um nome de banco de dados diferente —, edite `backend/.env`. `make install` o cria a partir de `backend/.env.example` quando não há nenhum, e nunca o sobrescreve depois, de modo que o arquivo que contém suas chaves sobrevive a cada reexecução.

A primeira compilação leva alguns minutos: a imagem do backend inclui LibreOffice e Tesseract para análise de documentos, e o console é uma compilação de produção Next.js. Depois, o cache de camadas do Docker faz isso em cerca de um minuto, e as montagens por bind significam que uma edição não precisa de reconstrução alguma.

```mermaid
flowchart LR
    F["frontend<br/>:3000"] --> A["api<br/>:8000"]
    A --> PG[("postgres<br/>pgvector, :5432")]
    A --> RD[("redis<br/>:6379")]
    A --> SD["sandboxd<br/><i>holds the Docker socket</i>"]
    WK["worker<br/><i>claims jobs</i>"] --> PG
```

As migrações executam como o serviço `migrate` cada vez que a pilha inicia, e são uma operação vazia quando o banco de dados já está atualizado, na última migração — razão pela qual `make dev` também é o comando para reexecutar depois de qualquer mudança de código ou configuração.

### O console, em um clone { #the-console-in-a-clone }

```bash
make dev-frontend      # or: cd frontend && bun dev
```

!!! info "Não iniciado por `make dev`, e não é um descuido"

    Em um clone, o console só é iniciado com o perfil compose `console` ativado, para que trabalhar na API não reconstrua uma imagem de frontend, e para que executar `bun dev` no seu host não esteja disputando com um contêiner a porta 3000. Fora de um clone, não há perfil: `docker compose up` o inicia com todo o resto.

## Crie uma organização, um proprietário, um modelo e um agente { #create-an-organization-an-owner-a-model-and-an-agent }

```bash
make platform-bootstrap BOOTSTRAP_API_KEY=sk-...               # in a clone
docker compose exec -T -e BOOTSTRAP_API_KEY=sk-... app \
  agenticos cmd bootstrap                                     # anywhere else
```

Este é o que transforma um banco de dados vazio em algo que você pode usar.

Um AgenticOS vazio é um problema do ovo e da galinha — um agente precisa de um modelo, um modelo precisa de uma chave, uma chave precisa de uma organização — e isto percorre essa cadeia uma vez:

| Ele cria | |
|---|---|
| Uma organização | `Acme`, ou `--org` |
| Um proprietário | `admin@example.com` / `admin123`, ou `--email` / `--password` |
| Uma entrada no cofre | Sua chave de provedor, selada para essa organização |
| Um perfil de modelo | `gpt-4.1`, `claude-sonnet-4-6`, `gemini-2.5-pro` ou `openai/gpt-4.1`, seja qual for o provedor da chave |
| Um agente | **AgenticOS**, publicado se houver uma chave. O **Architect** está desligado por padrão; **Organização → IA e serviços** o liga |

Agora abra <http://localhost:3000>, entre como `admin@example.com` / `admin123` e pergunte algo ao **AgenticOS** em **Chat**.

O AgenticOS é um agente de propósito geral: ele lê antes de agir, planeja um trabalho de várias etapas, edita arquivos e executa comandos em sua sandbox, pesquisa na web, delega aos seus especialistas e verifica o que fez. Ele também mostra o que a plataforma faz conforme você avança — oferece uma rotina quando uma solicitação voltará, diz o que poderia fazer se uma capacidade (capability) estivesse ligada, lembra suas preferências e troca o idioma do console quando você pede. Cada agente que você cria do zero começa como uma cópia dele.

Ele também constrói agentes com você, uma decisão de cada vez, do que o agente deve fazer a um agente testado e publicado, e explica por que uma execução (run) falhou e quanto custou. O **Architect**, um assistente no canto de cada página que faz o mesmo, está desligado por padrão; **Organização → IA e serviços** o liga.

Abra o AgenticOS no Builder (construtor) para ver como: cada uma dessas coisas é uma capacidade que foi ligada, e as instruções do agente são uma caixa de texto que você pode editar.


!!! tip "Ainda sem chave de provedor?"

    Deixe `BOOTSTRAP_API_KEY` de fora. Tudo ainda é criado e o AgenticOS é salvo como um **rascunho** em vez de publicado — um agente sem modelo não pode responder, e publicar um que falha em sua primeira mensagem é pior do que não publicá-lo.

    Acrescente uma chave em **Configurações → AI providers** e depois publique o AgenticOS.

!!! note "`make seed` é uma coisa diferente"

    Ele cria `admin@example.com` como superadministrador da implantação e nada mais: não há organização, modelo nem agente. `make platform-bootstrap` também cria esse usuário, de modo que em uma instalação nova você quer o bootstrap.

    `make dev` imprime uma sugestão para executar `seed`. É o caminho mais antigo, e ainda válido se tudo o que você quer é um login de administrador.

## Verifique { #check-it }

```bash
docker compose exec app agenticos cmd doctor
```

`doctor` faz as perguntas que uma primeira mensagem faria. O banco de dados está acessível e atualizado? O cofre descriptografa? Há um perfil de modelo baseado em uma chave? Cada conexão de sandbox registrada responde com um ambiente de execução? Os trabalhos agendados estão realmente executando?

Cada linha informa a parte que está faltando, em vez de lhe dizer que algo falhou.

## Resumo { #recap }

```bash
mkdir agenticos && cd agenticos
curl -fsSLO https://raw.githubusercontent.com/vstorm-co/agenticos/main/docker-compose.yml
docker compose up -d                                             # everything, from the published images
docker compose exec -T -e BOOTSTRAP_API_KEY=sk-... app \
  agenticos cmd bootstrap                                       # an org, an owner, a model, an agent
```

Depois <http://localhost:3000>, `admin@example.com` / `admin123`. Para mudar o código em vez disso: `git clone`, `make dev`, `make dev-frontend`, `make platform-bootstrap`.

## Quando ele não sobe { #when-it-does-not-come-up }

| O que você vê | Por quê |
|---|---|
| A ingestão retorna 500 com `extension "vector" is not available` | Postgres padrão em vez de `pgvector/pgvector:pg16`. Veja abaixo |
| `uv run` relata um Python diferente de 3.15 | `backend/.venv` resolveu além da fixação. Apague-o e reexecute `uv sync` |
| O frontend carrega, mas cada requisição falha | A API ainda está iniciando — ela espera o serviço `migrate` — ou foi dito ao navegador o host errado: `PUBLIC_API_URL` e `PUBLIC_WS_URL` precisam ser acessíveis de onde o navegador está. `docker compose logs migrate app` |
| `docker compose up` falha com `unauthorized` em `ghcr.io/vstorm-co/...` | O pacote é privado, ou um `docker login` obsoleto no GHCR está no caminho. As imagens baixam anonimamente; `docker logout ghcr.io` e tente de novo, e se ainda recusar, a visibilidade do pacote é o problema, não sua máquina |
| O serviço `app` está `Up` e `unhealthy`, e cada requisição trava | Um laço de eventos travado. O worker se derruba depois de 15s e algo o substitui, nas três pilhas — de modo que, se ainda estiver travado um minuto depois, `EVENT_LOOP_WEDGED_AFTER` está definido como `0` em algum lugar, que é o que um depurador precisa e o que nada mais deveria. `docker inspect` mostra `137` com `OOMKilled=false`, e a linha de registro acima dele diz qual |
| O serviço `sandboxd` encerra imediatamente | Sem `SANDBOXD_TOKEN` em `.env` ou `backend/.env`. `make sandbox-token` em um clone, ou escreva um, depois `up -d` de novo |
| Files diz `This host's files could not be read` e referencia `workspace_root` | Um serviço de sandbox iniciado antes de ter um. Recrie-o — `docker compose --profile sandbox up -d sandboxd` — e `docker rm` os contêineres `sandboxd-*` restantes: um contêiner persistido é reanexado com as montagens com as quais foi criado, de modo que uma sessão antiga continua escrevendo onde nada pode lê-la |
| `Stopped: another AgenticOS stack named 'agenticos' runs on this machine` | O Compose nomeia um projeto a partir de seu diretório, de modo que um clone em `~/agenticos` e uma instalação em `./agenticos` são um projeto para o Docker, e iniciar a segunda assumiria os contêineres e o banco de dados da primeira — sob uma `VAULT_MASTER_KEY` recém-gerada que não pode ler o que a primeira selou. Em vez disso, o instalador recusa a instalação; pare a outra pilha (`docker compose down` mantém seus volumes) ou instale sob outro nome com `--dir` |
| Uma porta já está ocupada (3000, 5432, 6379, 8000, 4200) | Algo mais está nela. `make dev-down`, pare o outro processo, comece de novo |
| Qualquer coisa mais estranha | `make docker-clean` apaga contêineres, redes **e volumes** — todos os dados locais — depois `make dev` do zero |

### O banco de dados precisa ser pgvector { #the-database-must-be-pgvector }

!!! danger "Não o Postgres padrão"

    Se a ingestão de documentos retornar 500 em um ambiente novo, verifique a imagem antes de verificar qualquer outra coisa.

O armazenamento de recuperação executa `CREATE EXTENSION IF NOT EXISTS vector` na primeira vez que uma coleção é escrita. O Postgres padrão responde `extension "vector" is not available` — um 500 antes de qualquer linha ser confirmada.

Cada arquivo compose neste repositório fixa `pgvector/pgvector:pg16`.

## Dia a dia { #day-to-day }

```bash
make dev           # start or restart (idempotent); in a clone, from source
make dev-down      # stop everything
make dev-logs      # tail logs
make dev-rebuild   # force-rebuild the backend image after a pyproject change
make dev-frontend  # start the console container (behind the `console` profile in a clone)
```

Fora de um clone, os mesmos quatro são `docker compose up -d`, `down`, `logs -f` e `docker compose pull && docker compose up -d` para passar a uma versão mais nova.

E onde tudo fica:

| | |
|---|---|
| Frontend | <http://localhost:3000> |
| API | <http://localhost:8000> |
| Documentação OpenAPI | <http://localhost:8000/docs> |
| Admin estilo Django | <http://localhost:8000/admin> |
| Trabalhos em segundo plano | <http://localhost:3000/admin/system#jobs> — como o proprietário da implantação |
| Postgres | `localhost:5432` (`postgres` / `postgres`) — publicado apenas pelo arquivo de override do clone |
| Redis | `localhost:6379` — o mesmo |

!!! warning "O serviço de sandbox não é publicado, de propósito"

    Ele tem acesso ao socket do Docker, que é uma API não autenticada para root no host. Ele é acessível apenas de dentro da rede compose, e a API faz proxy do que quer que um navegador precise ver dele.

## Executando o backend no seu host { #running-the-backend-on-your-host }

Útil para pontos de interrupção e depuração em IDE. Os serviços permanecem no Docker; a API não.

```bash
make install                                    # .env + uv sync + bun install + pre-commit
docker compose up -d db redis
make db-upgrade                                 # apply migrations
make run                                        # uvicorn --reload
```

`make install` é o caminho de configuração inteiro: `backend/.env` a partir do exemplo se não houver nenhum, `uv sync` para o backend, `bun install --frozen-lockfile` para `frontend/node_modules` e os hooks de pre-commit.

Nenhum dos três é opcional, e cada um esteve faltando em algum momento:

- **`backend/.env`** é o que tudo executando no seu host lê — `db-check`, `db-upgrade`, `run` e pytest, todos por meio de `app.core.config`. Sem um, `POSTGRES_PASSWORD` está vazia e `alembic check` é recusado com `fe_sendauth: no password supplied`.
- **`frontend/node_modules`** contém eslint, prettier, tsc, vitest e next, de modo que a metade do frontend é devida mesmo se você só tocar Python. `make check` executa todos os cinco.

Ambos são por checkout e não compartilhados entre duas árvores de trabalho, de modo que isto é devido em cada clone, e não uma vez por laptop.

!!! note "O Python está fixado em 3.15"

    `backend/.python-version` o fixa, correspondendo a `requires-python`, `backend/Dockerfile` e cada trabalho de CI. Se `uv run python -V` relatar qualquer outra coisa, apague `backend/.venv` e reexecute `uv sync` — um interpretador mais novo tem APIs acessíveis que aquele que é entregue não tem.

## Ambientes { #environments }

Três. Cada um executa as duas imagens publicadas, na `AGENTICOS_VERSION` que seu arquivo de ambiente referencia; o laptop é o que as constrói a partir da árvore.

| Alvo | Arquivos Compose | Uso |
|---|---|---|
| `docker compose up` | `docker-compose.yml` | O produto, a partir das imagens publicadas. Console incluído, migrações executam na inicialização, cada variável com padrão |
| `make dev` | `docker-compose.yml`<br>`docker-compose.override.yml` | Local, em um clone. O override constrói a partir do código-fonte, monta-o por bind, recarrega e publica Postgres e Redis para o host |
| `make dev-server` | `docker-compose-dev.yml`<br>`docker-compose-dev.frontend.yml` | Um ambiente de desenvolvimento implantado. Baixa `edge`, sem montagens por bind, sem porta de banco de dados, registro detalhado |
| `make prod` | `docker-compose-prod.yml`<br>`docker-compose-prod.frontend.yml` | Produção. Baixa uma versão fixada; limites de recursos, rede de dados interna, Postgres ajustado |

Cada um tem irmãos `-down`, `-logs` e `-frontend` correspondentes. `make stage` é mantido como um alias para `make dev-server`, que é o que ele costumava ser.

Ambos os ambientes implantados querem um proxy reverso na frente deles, e há duas maneiras de dar um a eles. Por padrão, a pilha publica ambas as portas no loopback e um proxy no host as acessa — `nginx/nginx.conf` é esse modelo, e ele resolve `backend:8000` e `frontend:3000` como aliases de rede. `make prod PROXY=traefik`, em vez disso, acrescenta dois arquivos de override que colocam os contêineres na rede de um Traefik existente com os rótulos pelos quais ele os descobre. [Implantar](deploy.md) percorre ambos.

O proxy os acessa por esses aliases, de modo que a produção publica ambas as portas em `127.0.0.1` e nada fora do host pode ter acesso a nenhuma diretamente. Essa é uma fronteira de segurança, e não preciosismo: com [`RATE_LIMIT_TRUST_FORWARDED_FOR`](configuration.md#rate_limit_auth_per_minute-and-why-the-auth-surface-has-its-own) ligado, o que quer que possa ter acesso ao que está além do proxy escolhe o endereço contra o qual suas requisições são contadas. Defina `BIND_HOST=0.0.0.0` para um proxy que executa em outro lugar.

O que supervisiona a API difere nos três, e cada um recupera um worker que morreu: a pilha local executa seu próprio supervisor de recarga, a pilha de desenvolvimento é um único processo cuja saída o Docker reinicia, e a produção executa quatro workers sob o `Multiprocess` do uvicorn. Um worker que está *travado*, e não morto, é tratado da mesma maneira em todo lugar — o worker se mata. Veja [Configuração](configuration.md#a-worker-whose-event-loop-has-stopped-turning).

!!! warning "`PUBLIC_*` são o que é dito ao navegador, e são lidas na inicialização"

    `PUBLIC_API_URL`, `PUBLIC_WS_URL` e `PUBLIC_SITE_URL` são os endereços que o console entrega ao navegador — o WebSocket do chat e o redirecionamento de entrada têm acesso à API diretamente, de modo que eles precisam ser nomes que um navegador pode resolver, nunca um nome de contêiner. Os arquivos de frontend de servidor de desenvolvimento e produção se recusam a iniciar sem eles.

    O console os lê quando o contêiner inicia, de modo que a imagem publicada é a mesma para cada implantação e uma mudança é uma reinicialização. Errar um ainda é a falha clássica: a renderização no lado do servidor continua funcionando pela rede compose enquanto cada chamada do navegador vai para o host errado.

## Próximo { #next }

<div class="grid cards" markdown>

- :material-rocket-launch:{ .lg .middle } **[Seu primeiro agente](first-agent.md)**

    De uma chave a um agente publicado e medido.

- :material-lightbulb:{ .lg .middle } **[Conceitos](concepts.md)**

    O que uma especificação (spec), uma versão e uma exposição realmente são.

</div>

Para cada configuração que existe, veja [Configuração](configuration.md). Para colocar isto em um host real, veja [Implantar](deploy.md).
