---
source_sha: "6cdeb95c4828"
---

# Testes { #testing }

Quatro camadas, um executor, e uma trava de cobertura que falha a compilação abaixo de 100% na
camada da plataforma.

A versão curta do que executar: os testes que cobrem a mudança enquanto você está
escrevendo, e as suítes uma vez antes de enviar.

## Executando testes { #running-tests }

!!! tip "Enquanto escreve, execute o que cobre a mudança; a suíte é a trava pré-envio"

    Um arquivo responde em cerca de um segundo onde a suíte leva um minuto e meio,
    e diz a mesma coisa sobre a mudança.

```bash
cd backend

uv run pytest tests/test_capability_registry.py -q         # one file
uv run pytest tests/test_capability_registry.py -k drift   # one behaviour
uv run pytest tests/api/test_workspace_routes.py -x -v     # stop at the first failure
uv run pytest tests/integration -v --no-cov                # the ones needing a database
```

Estes permanecem **seriais** de propósito: gerar processos worker para executar um arquivo custa
mais do que o arquivo. Os alvos de suíte inteira — `make test`, `make test-fast`,
`make test-integration`, `make test-cov` — executam entre workers (`pytest -n auto --maxprocesses 4`),
o que aproximadamente reduz pela metade a suíte de integração limitada por E/S; `pytest-cov` combina os
dados por worker, de modo que a trava de 100% permanece inalterada. O teto é quatro porque a suíte
unitária é limitada por importação — todo worker importa a aplicação uma vez — e não ganha nada além
disso, enquanto um `auto` sem teto num laptop com muitos núcleos é *mais lento* que serial, tudo
inicialização de worker (#520).

!!! warning "Toda execução é embaralhada, e um teste que passou ontem pode ter dependido da ordem"

    `pytest-randomly` imprime a semente no cabeçalho
    (`Using --randomly-seed=1697040112`). Repita essa semente **serialmente** para obter
    a mesma ordem de volta — `-n auto` não fixa qual worker executa o quê.

Um teste dependente de ordem — um que passa apenas
porque algo antes dele deixou estado para trás — é o clássico "verde no meu laptop,
vermelho no CI", e uma suíte que sempre executa na ordem de coleta nunca faz a pergunta.
O CI a faz numa ordem nova a cada execução.

```bash
uv run pytest tests/ -q --randomly-seed=1697040112   # that order again, serially
uv run pytest tests/ -q -p no:randomly               # collection order, while bisecting
```

A semente é escolhida uma vez pelo controlador e entregue a cada worker xdist, de modo que `-n auto`
coleta uma ordem, em vez de quatro. Ela não fixa qual worker executa o quê: `make test`
deixa o xdist no seu padrão `--dist load`, que entrega cada teste a qualquer worker que esteja
livre. Portanto, uma falha que dependia do que compartilhou um worker — o `InterfaceError` que #571
encontrou é uma — volta repetindo a semente *serialmente*, como acima, e não
reexecutando `make test`. O plugin também ressemeia `random` identicamente antes de todo teste,
de modo que qualquer coisa que o usa para unicidade é única dentro de um teste e se repete entre eles.

Até #571, o plugin estava documentado, mas não instalado, `-p no:randomly` era um
não-operante silencioso, e nada jamais tinha testado a afirmação.

Uma vez, antes de enviar — `make check` executa tudo, nesta ordem:

```bash
make lint               # ruff, ruff format, ty, vulture, deptry, eslint, prettier, tsc, the guards
make test               # the suite plus the 100% gate on the platform layer
make db-check           # alembic check — a model change with no migration fails here
make test-frontend-cov  # the frontend suite plus its own gate
make build-frontend     # next build — the route tree, which tsc and vitest do not see
make docs-build         # mkdocs --strict — a dead link is a failure
make audit              # the locked dependency set against the advisory database
```

O CI executa verificações independentes em paralelo. O fluxo de trabalho chama os mesmos
alvos do Makefile que as verificações locais; `tests/test_ci_parity.py` protege a paridade deles.
Veja [Comandos](commands.md#before-a-pull-request) para as exceções deliberadas.

!!! info "O CI pode executar menos jobs do que `check`, e isso não é desvio"

    `test`, `test-frontend` e `e2e` são pulados num pull request cujos caminhos alterados
    não podem afetá-los, e uma verificação obrigatória `skipped` ainda deixa uma mesclagem
    passar. Localmente não há equivalente: `check` executa tudo.

Uma mudança apenas de documentação não executa nenhum dos três; uma mudança apenas de backend não executa nenhuma suíte
de frontend. O que decide é `scripts/ci_changed_scope.py`, ele erra no sentido de executar, e
[Branches](branching.md#a-required-check-may-legitimately-report-skipped) tem a
regra.

!!! danger "Duas formas de enviar algo que não foi verificado"

    `make test-fast` pula a cobertura, o que o torna a última palavra errada antes de um
    envio — a trava é a maior parte daquilo para que esses comandos servem. E `pytest` sem
    `uv run` pega qualquer interpretador que esteja no caminho, em vez do 3.12 fixado.

## Estrutura de testes { #test-structure }

Quatro camadas, e a qual delas um teste pertence é decidido pelo que ele precisa, em vez de
pelo que ele trata.

```
backend/tests/
├── conftest.py          # the shared fixtures, and the test database's name
├── test_*.py            # unit: one module, its dependencies mocked at the repository boundary
├── api/                 # the app driven through `client`, grouped by the question asked
└── integration/
    └── conftest.py      # creates a database of its own, and drops it afterwards
```

`tests/api/` é agrupado por **o que está sendo perguntado**, não por módulo de rota: alguns arquivos
recebem um endpoint (`test_admin_ratings_window.py`), e `test_platform_routes.py`
varre uma família inteira de uma vez, que é por que `agents.py` não tem um arquivo próprio.
Procure a pergunta antes de procurar o caminho.

| Camada | Onde | Para |
|---|---|---|
| Unitária | `tests/test_*.py` | Um módulo. Repositories são simulados; o service sob teste nunca é |
| API | `tests/api/`, e alguns no nível superior | A rota: a sua trava, o seu código de status, o que chega ao service |
| Integração | `tests/integration/` | O que apenas um banco de dados responde — um `ORDER BY`, um cascade, uma restrição única, uma consulta que é realmente com escopo de tenant |
| E2E | `frontend/e2e/` | Jornadas que cruzam o sistema inteiro — veja [Testes de frontend](#frontend-tests) |

Não há diretório `tests/unit/`: um teste unitário é um `test_*.py` no topo de
`tests/`. A camada é **o que um teste precisa, não onde ele fica**, e o nível superior
detém muitos que conduzem a aplicação através de um `AsyncClient` próprio —
`test_rag_document_listing.py`, `test_oauth_signin_exchange.py`,
`test_security_headers.py`. Procurar apenas sob `tests/api/` por cobertura de rota existente
os perderá.

**Uma exceção, e ela está no nível superior, em vez de em `integration/`.**
`tests/test_migrations.py` percorre a cadeia inteira do Alembic contra um banco de dados real,
que ele cria e derruba por si mesmo sob um nome próprio — porque
`downgrade base` derruba toda tabela, e herdar `POSTGRES_DB` uma vez esvaziou o banco de dados de trabalho de um
desenvolvedor. Ele é coletado por um `pytest tests/` comum. Ele
não está em `integration/` porque não usa o cenário de teste `db` daquele pacote de forma
alguma: ele executa `alembic` em subprocessos.

## Async — anyio, não pytest-asyncio { #async-anyio-not-pytest-asyncio }

```python
import pytest

pytestmark = pytest.mark.anyio   # at the top of the module
```

ou `@pytest.mark.anyio` no teste, que `tests/api/test_users.py` faz onde
apenas parte de um arquivo é assíncrona. Qualquer um funciona; a forma em nível de módulo é o hábito
aqui porque a maioria dos arquivos é assíncrona por inteiro.

!!! warning "`@pytest.mark.asyncio` não funciona aqui, e não há `asyncio_mode` para fazê-lo funcionar"

    A suíte executa em **anyio**. Um `async def` não marcado falha na coleta com
    uma mensagem sobre o framework, em vez de sobre o teste, de modo que ele parece um
    ambiente quebrado na entrada.

Um `async def` não marcado não é uma passagem silenciosa: o pytest 9 o falha na coleta
com *"async def functions are not natively supported"* e lista os plugins
que o corrigiriam. O cenário de teste `anyio_backend` fixa `asyncio`, porque é isso
que o uvicorn executa.

## Fixtures-chave (`tests/conftest.py`) { #key-fixtures-testsconftestpy }

Cinco. Nenhuma delas é um `test_user` ou um cliente conectado, e esse é o
ponto: um chamador autenticado é um override de dependência, de modo que um teste diz qual
autoridade ele está exercendo, em vez de herdar uma. `tests/api/test_users.py`
constrói um `auth_client` próprio exatamente a partir desses overrides — um cenário de teste local
para o arquivo que precisa de uma, não uma compartilhada que todo arquivo herda.

| Fixture | |
|---|---|
| `anyio_backend` | Fixa `asyncio`, e nada a referencia — o anyio a pede |
| `client` | `httpx.AsyncClient` sobre `ASGITransport(app=app)` — **não** o `TestClient` do Starlette. Substitui `get_db_session` e `get_redis`, e limpa `app.dependency_overrides` depois |
| `mock_db_session` | Um `AsyncMock`. O seu `info` é um dict real, porque é onde `spawn_after_commit` enfileira trabalho |
| `mock_redis` | Um `MagicMock(spec=RedisClient)` com os métodos assíncronos simulados |
| `api_key_headers` | O cabeçalho servidor-servidor, para uma rota atrás de `ValidAPIKey` |

`tests/integration/conftest.py` acrescenta as que tocam um banco de dados. O pacote
recusa qualquer banco de dados cujo nome não contenha nem `test` nem `ci`, e esvazia
toda tabela entre testes. **Ele pula a si mesmo quando nenhum é acessível apenas fora do
CI**: com `CI` definido, ele levanta exceção em vez disso, porque um pulo e um serviço Postgres que
falhou ao iniciar leem identicamente na saída do pytest e apenas um deles é
aceitável num executor.

| Fixture | |
|---|---|
| `db` | Uma `AsyncSession` real — o que quase todo teste de integração recebe |
| `engine` | O `AsyncEngine` atrás dela, para um teste que precisa de uma sessão que `db` não pode ser: *mais de uma* — uma condição de corrida, uma escrita simultânea, duas transações que precisam se intercalar, onde uma `AsyncSession` compartilhada entre elas não é uma segunda conexão, mas uma corrompida — ou uma que o código sob teste faz por si mesmo, que é como os testes RAG entregam a `PgVectorStore` o seu próprio `async_sessionmaker`. Dezoito arquivos a recebem |
| `database_url`, `schema_url` | Com escopo de sessão, e o motivo pelo qual as duas acima são seguras: elas referenciam o banco de dados descartável e criam o seu schema uma vez |

## Escrevendo testes { #writing-tests }

Nomeie o comportamento, não a função, para que uma falha diga o que quebrou:
`test_a_grant_widens_access_without_promoting_the_member`, não `test_resolve`.

### Um teste de service { #a-service-test }

```python
import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from app.core.exceptions import NotFoundError
from app.repositories import user as user_repo
from app.services.user import UserService

pytestmark = pytest.mark.anyio


async def test_an_unknown_user_is_a_refusal_rather_than_a_none(monkeypatch, mock_db_session):
    monkeypatch.setattr(user_repo, "get_by_id", AsyncMock(return_value=None))
    service = UserService(mock_db_session)

    with pytest.raises(NotFoundError):
        await service.get_by_id(uuid4())
```

O repository é simulado e o service não é. Um teste que simula a coisa que ele
está testando passa quando a implementação é excluída.

### Um teste de API { #an-api-test }

Quem chama é um override, que é o que torna a recusa testável:

```python
import pytest
from httpx import AsyncClient
from uuid import uuid4

from app.api import deps
from app.core.permissions import AuthContext, OrgRoleName
from app.main import app

pytestmark = pytest.mark.anyio


async def test_creating_an_agent_without_agents_edit_is_refused(client: AsyncClient):
    # A role, not a permission list: `AuthContext` reads its own permissions out
    # of `ROLE_PERMS` by name, so the test exercises the catalog rather than a
    # set it invented.
    viewer = AuthContext(
        user_id=uuid4(), organization_id=uuid4(), role=str(OrgRoleName.VIEWER)
    )
    app.dependency_overrides[deps.get_auth_context] = lambda: viewer

    response = await client.post("/api/v1/agents", json={"name": "Support"})

    assert response.status_code == 403
```

`tests/api/test_platform_routes.py` faz isso varrendo, em vez de uma
afirmação por rota: a trava que uma rota carrega é uma tabela, e uma tabela é percorrida, em vez de
reenunciada. Ele percorre os **prefixos da plataforma** — `/agents`, `/runs`,
`/approvals`, `/spend`, `/stats`, `/skills` e o restante de `_PLATFORM_PREFIXES` —
que é por que a maioria deles não tem um arquivo próprio, e por que `/auth`,
`/organizations` e `/users` ainda precisam dos seus: a varredura passa sobre eles.

### Um teste de integração { #an-integration-test }

Apenas para o que uma sessão simulada não pode responder, que geralmente é uma ordenação, uma
restrição ou um cascade. `tests/integration/test_message_order.py` é a forma:
um turno escreve a sua pergunta e a sua resposta dentro de uma transação, de modo que ambas as linhas
carregam o mesmo `created_at` até o microssegundo e o empate é quebrado por uma coluna, em vez de
pelo planejador.

```python
import pytest

from app.repositories import conversation as conversation_repo
from app.services.transcript import TranscriptService

pytestmark = pytest.mark.anyio


async def test_the_question_precedes_the_answer_it_got(db):
    # `_conversation` and `_run` are the file's own builders - a row per table,
    # added to `db` and flushed. Nothing is mocked; that is the whole point.
    conversation = await _conversation(db)
    run = await _run(db, conversation)

    await TranscriptService(db).record(run, prompt="ask", answer="answer")

    written = await conversation_repo.get_messages_by_conversation(db, conversation.id)
    assert [message.role for message in written] == ["user", "assistant"]
```

O bug ali *era* o Postgres, e uma sessão simulada teria passado contra o
schema que não tinha nenhum desempate.

### O que vale um teste aqui { #what-is-worth-a-test-here }

!!! important "Cubra a recusa"

    A maior parte do valor desta plataforma está no que ela recusa, de modo que a recusa é o
    caso que precisa existir:

    - uma leitura entre tenants — **inclusive uma em que quem chama detém a linha**;
    - um escopo não concedido;
    - um orçamento verificado *antes* da requisição de modelo, e registrado mesmo quando a execução
      falha;
    - uma spec recusada na publicação, em vez de em tempo de execução;
    - nenhum segredo em texto simples em qualquer resposta, linha de log ou entrada de auditoria.

`.claude/rules/testing.md` e a skill `backend-tests` carregam o restante — as
armadilhas, os exemplos trabalhados e a história atrás de cada um. Esta página é a forma da
suíte; nenhuma repete a outra.

## Testes de frontend { #frontend-tests }

Execute estes a partir de `frontend/`. Na raiz do repositório, o vitest não encontra nenhuma configuração,
relata bem mais de cem falhas fantasmas e deixa um `node_modules/` perdido.

```bash
cd frontend

bunx vitest run src/components/chat/usage-meter.test.tsx   # one spec, ~2s
bunx vitest run src/components/chat                        # one directory
bun run test                                               # watch mode
bun run test:coverage                                      # the suite plus the gate CI applies
bun run test:e2e                                           # Playwright
bun run test:e2e --headed                                  # ...with a browser to watch
```

**`bun run test:run` não mede cobertura**, de modo que ele não pode responder se o
job `test-frontend` passará: a trava exige 100% de linhas, instruções e funções e
97,5% de ramos sobre `src/{app/api,lib,stores,hooks}` e a maior parte de `src/components`.

### Dois prazos, ambos dimensionados para uma máquina carregada { #two-deadlines-both-sized-for-a-loaded-machine }

Uma spec pesada em renderização não é lenta porque é mal escrita; ela é lenta porque
vários milhares delas compartilham dez núcleos com o que mais estiver executando.
`testTimeout` em `vitest.config.ts` é **15s** e o `asyncUtilTimeout` da Testing Library
em `vitest.setup.ts` é **5s**, ambos elevados a partir de padrões que
apenas se sustentam numa máquina ociosa.

Os números vêm de executar a suíte inteira de quatro formas
([#862](https://github.com/vstorm-co/agenticos/issues/862)):

| Teste único mais lento | Puro | Sob `--coverage` |
|---|---|---|
| Dez núcleos ociosos | 1.7s | 2.9s |
| 32 loops ocupados ao lado dele | 5.4s | 6.1s |

Sob essa carga, o antigo padrão de 5s falhava três testes por execução — um *diferente* três
a cada vez, porque quais arquivos compartilham um worker é decidido pelo tempo, e na execução pura
bem como na instrumentada. A instrumentação custa cerca de 1.6x do tempo total de teste
numa máquina tranquila e é o multiplicador menor; a latência de agendamento é o
restante. É por isso que nenhum dos prazos é condicional a `--coverage`: um limite sobre o qual o loop
rápido e a trava discordam é um que não pode reproduzir a trava.

`asyncUtilTimeout` permanece bem abaixo de `testTimeout` de propósito. Um elemento que
nunca virá deveria perder na condição de corrida, para que a falha diga *"Unable to find an element
with the text: …"* e o identifique, em vez de *"Test timed out"* e não identifique nada.

Nenhum dos números é uma licença para uma spec que faz mais trabalho do que as suas afirmações precisam:
montar quarenta linhas de tabela duas vezes para provar uma contagem custou cerca de dois segundos em
`rag/[id]/counts.integration.test.tsx` antes que o seu cenário de teste fosse reduzido para três.

O Playwright inicia o que a suíte precisa: o frontend, e um **servidor de modelo simulado**
compatível com OpenAI (`frontend/e2e/stub-model-server.ts`) em `127.0.0.1:4010`
por padrão. O backend e o seu banco de dados precisam já estar no ar — o proprietário
semeado, o perfil de modelo e o agente publicado vêm de `agenticos cmd bootstrap`.

Ambas as portas são configuráveis, de modo que a suíte executa ao lado de outro checkout que
já detém os padrões — um `bun run dev` deixado no ar em 3000, ou uma segunda
árvore de trabalho. `E2E_PORT` move o frontend, `E2E_STUB_MODEL_PORT` o simulado, e
`playwright.config.ts` deriva `baseURL`, ambos os `webServer.url`s e o
`PORT`/`E2E_STUB_MODEL_PORT` dos servidores a partir deles — de modo que nada recebe uma porta duas vezes.
`make test-e2e` lê todos os três (com `E2E_BACKEND`) e os imprime antes de
iniciar:

```bash
E2E_PORT=3100 make test-e2e          # frontend on 3100, stub on its default
```

O simulado é o que permite a `journey.spec.ts` executar um agente de ponta a ponta sem uma
chave de provedor: ele serve a API Chat Completions, streaming incluído, e um perfil de modelo
tem acesso a ele através do campo **Endpoint**. Ele ecoa de volta o token que as
instruções do agente lhe dizem para dizer — que é a afirmação, já que nada mais
poderia colocar esse token na resposta — e retorna uso, de modo que a execução é precificada e
a última afirmação da jornada tem um custo para encontrar. Ele não autentica nada e
não chama nenhuma ferramenta; o que ele não prova é que um provedor real responde.

O simulado vincula loopback, e o backend conecta-se a ele em `127.0.0.1:<port>` através
desse perfil armazenado — de modo que o backend precisa compartilhar o loopback do host. Esse é
o caminho uvicorn no host que o CI executa; um backend num contêiner não pode ter acesso ao
`127.0.0.1` do host, e mover a porta não muda isso.

### Um `e2e` vermelho geralmente é o cenário de teste, não o produto { #a-red-e2e-is-often-the-fixture-not-the-product }

`setup` e `seed` são *dependências de projeto* do Playwright, de modo que uma falha em qualquer um
deles impede os projetos que dependem dele de executar de forma alguma. O resumo então
lê `1 failed`, `7 passed` e `17 did not run`, o que num pull request parece
exatamente um recurso quebrado — e não é: **nenhuma spec de produto executou.** Três
branches pagaram cada um um diagnóstico por isso num dia
([#132](https://github.com/vstorm-co/agenticos/issues/132)), de modo que
`frontend/e2e/fixture-reporter.ts` agora imprime uma faixa dizendo isso, e sob CI uma
anotação de erro do GitHub que aparece na página de verificações sem abrir um log.

### Aguardar uma linha não é aguardar a escrita { #waiting-for-a-row-is-not-waiting-for-the-write }

Uma spec que cria algo através de uma caixa de diálogo **não deve** clicar em enviar e depois
afirmar que a nova linha está na tela. Essa forma sentou em seis locais e foi vista falhar intermitentemente
em quatro. Dois motivos, e o segundo é o caro:

- A janela entre a mutação se resolver e a lista renderizar é real, e um
  timeout de `expect` mais longo apenas faz uma condição de corrida demorar mais para falhar.
- **Uma caixa de diálogo Radix aberta tira o restante da página da árvore de
  acessibilidade.** Enquanto uma está na tela, `getByRole("main")`, `getByRole("row")` e
  todo localizador construído sobre eles resolvem para *nada*, de modo que a afirmação expira
  com `element(s) not found`, exista ou não a linha — informando a única
  coisa que não pode ser a causa. Uma criação recusada parecia idêntica a uma
  rebusca lenta por quatro ocorrências separadas.

`submitDialog` em `frontend/e2e/helpers.ts` é o caminho: ele aguarda a
própria resposta da escrita e afirma o seu status (de modo que uma recusa lê
`409 … already exists`, em milissegundos), depois aguarda a caixa de diálogo fechar —
que é a aplicação dizendo que terminou tudo o que faz em torno da escrita.

O que ele deliberadamente não promete é que a linha agora está renderizada, porque
isso não é atualmente verdade: a rebusca da lista às vezes é respondida com a
lista pré-escrita, mesmo que a linha esteja com commit e ambas as camadas do servidor a retornem
([#230](https://github.com/vstorm-co/agenticos/issues/230), cerca de uma execução em
oito). Portanto:

- **Um passo de cenário de teste pergunta à API, e continua perguntando.** Todo passo de
  `seed.setup.ts` afirma através de `/api/…`, porque o seu trabalho é que o cenário de teste
  exista — e um passo de cenário de teste que falha leva toda spec de produto consigo. Depois de
  uma escrita, ele pergunta consultando repetidamente (`nowThere`), nunca com uma única leitura. Isso começou
  como uma solução alternativa: um 2xx deste backend costumava significar que a requisição foi respondida
  e não que a escrita era legível, porque o commit executava numa dependência que o
  FastAPI desenrola depois que a resposta saiu
  ([#353](https://github.com/vstorm-co/agenticos/issues/353)). **Isso está corrigido**
  — o commit agora é confirmado antes da resposta — e a consulta repetida permanece de qualquer forma,
  porque um cenário de teste é o lugar errado para descobrir que alguma *outra* escrita é
  mais lenta que o seu reconhecimento, e porque `nowThere` imprime as linhas que ele de fato
  viu onde uma única leitura não imprime nada. A proteção `alreadyThere` com a qual cada passo
  abre é uma única leitura de propósito, já que ela executa antes da escrita. A única
  verificação *pós-escrita* que leu uma vez custou 87 specs puladas três vezes num dia
  ([#335](https://github.com/vstorm-co/agenticos/issues/335)).
- **Uma spec de produto que trata da renderização diz isso**, e recarrega primeiro se ela
  precisa de uma lista em que pode confiar. `vault.spec.ts` tem três chamadas `page.reload()`
  marcadas `#230`; quando essa issue fechar, elas saem.
- **Uma spec de produto que fez a escrita aguarda da mesma forma que os cenários de teste.**
  `nowListed` e `nowMatching` em `e2e/helpers.ts` são `nowThere` movido para fora de
  `seed.setup.ts`, de modo que há uma primitiva, em vez de duas
  ([#162](https://github.com/vstorm-co/agenticos/issues/162)). Ela divide uma
  falha em duas: uma falha na consulta repetida é uma escrita que nunca chegou a ser gravada, uma falha
  na afirmação depois dela é uma página que não exibiu uma linha que a API estava
  servindo. `journey.spec.ts` termina provando que uma execução foi *precificada* — cinco coisas precisavam
  acontecer, e um `toBeVisible()` puro na linha dizia apenas que uma delas não tinha
  acontecido.

### Toda espera diz o que estava aguardando { #every-wait-says-what-it-was-waiting-for }

`expect(locator).toBeVisible()` falha com `element(s) not found`, que referencia
a única coisa que não pode ser a causa. O Playwright recebe uma mensagem como segundo
argumento, e as jornadas longas da suíte a usam:

```ts
await expect(
  row,
  `run ${id} is priced at ${cost}, but Activity draws no row for ${modelLabel}`,
).toBeVisible();
```

Quatro specs falharam intermitentemente com a forma anônima, e cada uma custou um diagnóstico que
começou do nada ([#130](https://github.com/vstorm-co/agenticos/issues/130),
[#132](https://github.com/vstorm-co/agenticos/issues/132),
[#154](https://github.com/vstorm-co/agenticos/issues/154),
[#162](https://github.com/vstorm-co/agenticos/issues/162)). A mensagem custa uma
linha e é toda a diferença entre "falhou intermitentemente novamente" e um
diagnóstico. Quando uma falha no CI de qualquer forma, `playwright-results` ao lado de
`playwright-report` é a captura de tela, o vídeo, o rastro e o próprio
`error-context.md` do Playwright.

## Banco de dados de teste { #test-database }

A maioria dos testes não atinge um banco de dados real. O cenário de teste `client` em `tests/conftest.py` substitui
`get_db_session` por uma sessão assíncrona simulada (`AsyncMock`) via
`app.dependency_overrides` do FastAPI, de modo que a suíte executa rápido e não precisa de contêiner Postgres:

- `mock_db_session` — um `AsyncMock` no lugar de `AsyncSession` (`execute`, `commit`, `rollback`, `close`)
- Overrides são registrados antes de cada teste e limpas depois
- Afirme contra as chamadas do simulado, ou simule valores de retorno de `execute(...)` para o caminho sob teste

Tudo sob `tests/integration/` é a exceção, e ele pede o cenário de teste `db`
de `tests/integration/conftest.py`, em vez de construir um motor próprio
— esse cenário de teste é o que coloca o schema no lugar.

**O schema é construído uma vez para o processo inteiro, e os dados resetados entre testes.**

O cenário de teste `schema_url` executa `create_all` uma única vez. O cenário de teste `engine` com escopo de função
então entrega a cada teste um banco de dados vazio fazendo `TRUNCATE` em toda tabela de modelo
que detém uma linha — e derrubando qualquer tabela que um teste criou fora dos modelos, um
`rag_<collection>` em tempo de execução ou uma tabela de verificação de ordenação — em vez de reconstruir o schema.
Um `EXISTS` por tabela encontra as populadas, e toda sequência é resetada na própria tabela,
de modo que uma tabela vazia cuja identidade avançou ainda começa em 1.

Ele costumava fazer `drop_all` + `create_all` antes de *todo* teste: ~0.4s de DDL que era muito
quase todo o tempo de execução de uma suíte cujas afirmações são microssegundos de trabalho
do Postgres. Construí-lo uma vez cortou `tests/integration` de ~125s para ~50s
([#215](https://github.com/vstorm-co/agenticos/issues/215)).

**`make test`, `make test-fast`, `make test-integration` e `make test-cov` executam contra um
Postgres descartável, não o seu de desenvolvimento.**

`make docker-test-db` o inicia a partir de `docker-compose.test.yml` (um projeto próprio,
`agenticos-test`, em `localhost:5433`), e esses alvos o iniciam para você e apontam
o pytest para ele. Ele executa com `fsync=off`, `synchronous_commit=off` e
`full_page_writes=off`, e o seu diretório de dados é `tmpfs`, de modo que uma falha perde o cluster
— o que está bem, porque a suíte cria e derruba o seu próprio banco de dados nele.

O motivo é fsync. Todo `TRUNCATE` dá a cada tabela que ele toca novos arquivos de relação
que o Postgres precisa gravar em disco (flush), e em WSL2 ou num volume Docker um flush custa ~7 ms: uma execução
completa levava cerca de três horas onde o CI leva dez minutos. Sem o flush, a mesma execução
é rápida como o CI, e o banco de dados de desenvolvimento permanece intocado e durável.

```bash
make docker-test-db        # start it (idempotent); waits until it is healthy
make docker-test-db-down   # stop it and discard its data
make test TEST_DB_PORT=5434          # another port, when 5433 is taken
make test TEST_DB=external           # no container: use the database POSTGRES_* / .env name
```

Uma execução com escopo do `pytest` não é envolvida por `make`, de modo que aponte-a para lá você mesmo:
`POSTGRES_HOST=localhost POSTGRES_PORT=5433 POSTGRES_USER=postgres POSTGRES_PASSWORD=postgres uv run pytest tests/integration/test_x.py`.
O CI define `CI`, que seleciona `TEST_DB=external` — o seu contêiner de serviço é o banco de dados.

`TRUNCATE`, em vez de um rollback de transação, porque os testes de fluxo de API fazem commit
através do `get_db_session` real e as suas linhas sobrevivem a um rollback.

**O banco de dados que ele usa pertence ao processo pytest que o pediu**:
`<POSTGRES_DB>_p<pid>`, criado quando a sessão começa e derrubado quando ela termina,
falha incluída.

É isso que torna duas execuções de uma vez seguras — duas árvores de trabalho, ou uma árvore de trabalho e um
`make test`, contra o único contêiner Postgres — e ele não precisa de nada passado na
linha de comando.

O nome era constante até
[#189](https://github.com/vstorm-co/agenticos/issues/189). Como cada teste derrubava
e recriava o schema nesse banco de dados compartilhado, duas execuções passavam o tempo derrubando
as tabelas uma da outra e relatando falhas que não pertenciam a nenhum branch.

!!! danger "A suíte recusa qualquer banco de dados cujo nome não contenha `test` ou `ci`"

    Ela derruba tabelas incondicionalmente, de modo que essa proteção é a única coisa entre ela e um
    banco de dados de desenvolvimento.

**A credencial é resolvida uma vez, em `tests/conftest.py`, e tudo a lê
de volta do objeto de configurações.**

Dois motores têm acesso a esse banco de dados — o do cenário de teste, e o da aplicação, construído em
tempo de importação em `app/db/session.py` — e um teste que pergunta se uma escrita é visível
precisa de ambos.

Eles costumavam resolver a senha separadamente, o cenário de teste com padrão `postgres`
onde `app/core/config.py` tem padrão vazio, e nada podia ver isso enquanto todo
teste se conectava através do cenário de teste.

O primeiro teste a conduzir o motor da aplicação falhou ao autenticar num checkout
sem `backend/.env` — que é **toda árvore de trabalho git**, sendo o arquivo não acompanhado.
Duas falhas contra um verde completo em todos os outros lugares, lendo exatamente como uma regressão
de branch ([#485](https://github.com/vstorm-co/agenticos/issues/485)).

A suíte agora semeia `POSTGRES_PASSWORD=postgres` antes que o objeto de configurações seja construído,
e apenas quando nem o ambiente nem um `.env` fornece uma, de modo que uma senha real
nunca é substituída pelo padrão.

`app/core/config.py` ainda tem padrão vazio, que é o que faz um `.env` ausente
anunciar-se em `alembic check`, em vez de acessar um banco de dados com um palpite.

### A suíte de migração tem um terceiro { #the-migration-suite-has-a-third-one }

`tests/test_migrations.py` aplica a cadeia inteira a um banco de dados vazio e a reverte
para a base, de modo que ele não pode usar nenhum dos acima: o banco de dados de integração já
tem o schema nele (construído a partir dos modelos, que é uma pergunta diferente), e
`downgrade base` contra o da suíte unitária o esvaziaria no meio da execução. Ele recebe
`agenticos_migrations_test_p<pid>`, criado antes do seu primeiro teste e derrubado depois
do seu último, e todo subprocesso alembic recebe esse nome explicitamente, em vez de
herdar `POSTGRES_DB`.

Esse banco de dados costumava precisar já existir, e nada jamais o criou, de modo que todo
teste no módulo pulava em toda execução de CI que este projeto teve — uma compilação verde sobre as
únicas afirmações de que `downgrade()` funciona de forma alguma
([#234](https://github.com/vstorm-co/agenticos/issues/234)). Ele agora cria o seu próprio,
e o pulo sobrevivente significa apenas o que diz: **nenhum Postgres respondeu.** No CI,
onde um contêiner de serviço é declarado, isso é uma falha em vez disso — um contêiner que
não iniciou não é um ambiente que não pode responder, e os dois são
indistinguíveis na saída do pytest.

`make test-migrations` ainda existe e ainda é o que executar à mão depois de
tocar `alembic/versions/`, e num laptop ele executa contra
um banco de dados próprio no Postgres de teste descartável (:5433), de modo que ele não pode acessar
aquele com o seu próprio trabalho nele. No CI (`TEST_DB=external`), ele usa o banco de dados que
`POSTGRES_*` referencia. `uv run pytest tests/test_migrations.py` é a verificação mais rápida.

## Os testes do worker { #the-workers-tests }

**As garantias da fila são testadas onde elas se sustentam: no PostgreSQL e em processos
reais.** `FOR UPDATE SKIP LOCKED`, os índices únicos parciais atrás de
`dedupe_key` e `concurrency_key`, e um `NOTIFY` que um rollback retira são
todas coisas com as quais uma sessão simulada simplesmente concordaria. Portanto,
`tests/integration/test_background_job_queue.py` as executa contra a tabela
real, e `tests/integration/test_worker_runtime.py` executa um worker inteiro: uma
análise que come memória até o watchdog (mecanismo de vigilância) pará-la, um filho que envia a si mesmo
`SIGKILL`, um banco de dados que recusa vinte conexões, um desligamento no meio
de um job.

Os filhos que esses testes iniciam carregam `tests.worker_handlers:handlers`, um conjunto de
tipos de job que se comportam mal de propósito — um devorador de memória, um suicida, um job que sai
no meio da execução. Uma nova forma de um job terminar pertence ali, com um teste que a faz
acontecer de verdade.

**Os ramos raros também são fixados com falsificações.** Uma linha executada apenas através de um
filho real ou um erro real de banco de dados, depois de um `await`, nem sempre é registrada
pelo rastreador de cobertura, de modo que a trava tremularia nela.
`tests/test_worker_runtime_edges.py` e `tests/test_worker_child_run.py` conduzem
os mesmos ramos contra repositories simulados e um processo substituto, toda
execução.

Nada aqui precisa de um servidor ou uma variável de ambiente. Um teste unitário de um
service que enfileira um job remenda `enqueue` onde o service o importou e
afirma a carga, como o cenário de teste `queued_fires` em
`tests/test_agent_triggers.py` faz.

## O corpus de PDF { #the-pdf-corpus }

**O que um analisador faz de um PDF é testado em PDFs que ferramentas reais exportaram.** Um PDF
escrito por um teste com PyMuPDF tem a estrutura que o seu autor quis dizer; um que LibreOffice,
Chrome ou Pages escreveu tem a estrutura que essas ferramentas realmente escrevem: títulos
marcados, quadros arredondados desenhados em pedaços, um destaque desenhado como um retângulo
preenchido. `backend/tests/fixtures/pdf_corpus/` detém tais PDFs, as fontes das quais eles
foram exportados e `build.py`, que os exporta novamente num Mac com
LibreOffice, Chrome e Pages. Os arquivos `docs-*` são páginas deste site impressas
pelo Chrome; nenhum arquivo detém dados de cliente.

`tests/test_pdf_corpus.py` lê cada um através do processador, PyMuPDF e
LiteParse, com um descritor que responde `A picture.`, e afirma o texto exato
dos trechos: uma linha de uma tabela, um item de lista aninhado, um aviso, onde a descrição de uma imagem
fica. O que o LiteParse ainda não consegue é marcado
`xfail(strict=True)` com a lacuna do motor como seu motivo, de modo que a marca precisa sair
no dia em que o LiteParse a fechar. Um novo caso de análise recebe a sua fonte e o seu PDF
aqui, e uma verificação no texto do trecho que uma busca corresponderia.

O [benchmark de análise](parsing-eval.md) mede muitos mais PDFs com números,
em vez de trechos exatos: palavras, ordem, títulos, listas e tabelas de 126 documentos
inventados, de prosa a digitalizações e arquivos quebrados, contra uma linha de base à qual o
job de CI `parsing-eval` mantém toda mudança.

## Recapitulação { #recap }

- **Quatro camadas**: unitária, integração, API, E2E. Escolha pelo que o teste precisa que seja
  verdadeiro, não pelo que ele trata.
- Testes assíncronos usam **anyio**. `@pytest.mark.asyncio` não faz nada aqui.
- **Cubra a recusa.** A maior parte do valor desta plataforma está no que ela recusa.
- A camada da plataforma está em **100%**, e acrescentar um módulo a ela significa editar duas
  listas em `backend/pyproject.toml`.
- A ordem é embaralhada a cada execução; repita uma falha com a sua semente impressa antes de
  concluir qualquer coisa sobre a mudança.

## Distribuição no CI { #ci-distribution }

A suíte de backend executa em quatro jobs isolados, cada um com o seu próprio PostgreSQL,
Redis e armazenamento de objetos. O particionador atribui cada arquivo de teste completo uma vez
e equilibra os fragmentos usando durações por arquivo do JUnit.
Cada fragmento mantém até quatro workers pytest e coleta cobertura sem um
limiar de suíte parcial. Seus workers pegam um teste de cada vez
(`--maxschedchunk 1`), de modo que um arquivo de testes lentos se espalha por todos os quatro.

O job obrigatório `test` recusa qualquer fragmento malsucedido e dados de cobertura ausentes, extras, vazios
ou corrompidos, depois mescla todos os quatro relatórios e aplica a inalterada
**trava de cobertura de 100% da plataforma**.
Caminhos de cobertura são relativos para que dados de checkouts separados possam ser combinados.

Para arquivos sem tempos, o particionador multiplica o tamanho atual do arquivo pelos
segundos totais medidos divididos pelo tamanho atual em bytes dos arquivos
com tempos. Ele equilibra por tamanho de fonte quando os arquivos medidos na árvore
atual totalizam zero bytes.

Para atualizar `scripts/backend_test_timings.json`, escolha uma execução de CI bem-sucedida em
`main` com todos os quatro artefatos de fragmento de backend. Execute estes comandos a partir da raiz do repositório
com `RUN_ID` definido para essa execução, depois registre o seu ID e SHA de commit no PR.

```bash
reports=$(mktemp -d)
gh run download "$RUN_ID" -R vstorm-co/agenticos --pattern 'backend-shard-*' --dir "$reports"
(cd backend && uv run python ../scripts/ci_backend_shards.py refresh-timings --reports-dir "$reports")
```

Os segundos JUnit são pesos de agendamento. Meça o tempo decorrido nos jobs de fragmento do CI
e nos seus passos de teste. O CI também mantém as 30 fases de teste mais lentas de cada fragmento.
`make test` mantém a sua suíte local completa e trava, e
`make coverage-all REUSE_COVERAGE=1` usa os dados mesclados sem reexecutar testes.

Lint de frontend, compilação de produção e quatro fragmentos de teste executam independentemente. Fragmentos
mantêm isolamento de arquivo e adiam os limiares inalterados de cobertura para um relatório
mesclado. A verificação obrigatória `test-frontend` falha se um job ou fragmento estiver ausente,
pulado inesperadamente ou malsucedido. E2E reutiliza a compilação de produção e executa
quatro fragmentos, cada um com o seu próprio banco de dados, Redis, backend, semente e servidor simulado;
arquivos dentro de um fragmento ainda executam serialmente sem novas tentativas.

O PostgreSQL do CI usa um diretório de dados descartável baseado em RAM e desabilita fsync,
commits síncronos e escritas de página inteira apenas dentro do seu contêiner de serviço.
Bancos de dados de produção e desenvolvimento mantêm as suas configurações normais de durabilidade.
