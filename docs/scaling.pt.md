---
source_sha: "dd3405bbd2e1"
---

# Escalar além de um host { #scale-beyond-one-host }

O caminho entregue é [um host com Docker Compose](deploy.md). Esta página é
para o passo depois dele: um Postgres gerenciado, vários hosts de API, workers
próprios, ou várias implantações lado a lado. Ela diz o que cada parte precisa
quando muda de lugar, e o que a plataforma ainda não faz, para que um plano seja
construído sobre o que executa.

Meça primeiro. Um host do [tamanho recomendado](deploy.md#sizing-the-host)
carrega uma equipe de algumas dezenas, e a maior parte da lentidão em um host
pequeno é CPU steal ou um pool subdimensionado, não uma réplica faltando. A
[suíte de carga](load-testing.md) executa a mesma carga contra qualquer implantação.

O [chart Helm do Kubernetes](kubernetes.md) aplica esse modelo de serviços
externos aos pods de API, worker e console. O OpenShift permanece não validado.

## O que guarda estado, e o que não guarda { #what-holds-state-and-what-does-not }

| Parte                 | O que ela guarda                                                                                                 | Como ela cresce                                                                               |
| -------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| API (`app`)          | Nada próprio. Sessões, presença, turnos de chat em execução e o feed de atualizações ao vivo estão no Postgres e no Redis | Mais workers uvicorn, depois mais hosts atrás de um balanceador de carga                               |
| Worker               | Nada. Trabalhos, leases e agendamentos são linhas no Postgres                                                      | Mais processos, em qualquer host, com os pools divididos entre eles                             |
| Console (`frontend`) | A identidade visual que ele mantém em cache por cinco minutos                                                                       | Mais instâncias                                                                             |
| Postgres             | Tudo durável: organizações, agentes, conversas, vetores, a fila de trabalhos                              | Uma instância maior, ou uma gerenciada                                                        |
| Redis (Valkey)       | Um cache e seus canais pub/sub, reconstruídos após uma reinicialização                                                     | Uma instância que todo host compartilha                                                        |
| Arquivos enviados       | Um volume no host, ou um bucket                                                                             | Um bucket assim que mais de um host os lê ou escreve                                      |
| Serviço de sandbox      | As sandboxes em que agentes executam comandos                                                                          | Seu próprio host, veja [Workspaces de agente](configuration.md#running-the-service-on-another-host) |

## Um banco de dados por implantação { #one-database-per-deployment }

Toda organização em uma implantação compartilha um banco de dados Postgres, e
toda consulta tem escopo por organização. Os vetores de toda base de
conhecimento também estão nele, por meio do pgvector, e também a fila de
trabalhos. `POSTGRES_DB` referencia o único banco de dados que uma implantação usa:
não há banco de dados vetorial separado, nenhuma réplica de leitura e nenhum
sharding por organização.

Vários bancos de dados significam, portanto, várias implantações. Essa é a
resposta para dados que precisam ficar em uma região, para uma unidade de
negócio com administradores próprios, e para um tenant cuja carga não deve
ter acesso aos outros. Cada implantação tem seus próprios nomes de host,
`SECRET_KEY` e `VAULT_MASTER_KEY`, e nada é compartilhado entre elas em tempo
de execução.

Elas podem compartilhar infraestrutura. Duas implantações em um servidor
Postgres precisam de seus próprios bancos de dados (`POSTGRES_DB`), e em um
Redis de seus próprios números `REDIS_DB`, para que contadores de limite de taxa e
respostas em cache fiquem separados. Um bucket também é um por implantação. Um
agente passa de uma para outra como sua spec: exporte-o como YAML em uma
(`GET /agents/{id}/spec.yaml`), e importe-o em um agente na outra.

Duas implantações em um nome de host, em portas diferentes, também
compartilham os cookies do console, porque um navegador indexa cookies por
host e não por porta: entrar em uma tira você da outra. Dê a cada uma seu
próprio nome de host, ou defina
[`SESSION_COOKIE_NAMESPACE`](configuration.md#docker-production) em cada console.

## Um Postgres externo { #an-external-postgres }

Um Postgres gerenciado ou executado por você funciona quando tem estes:

- **PostgreSQL 16 com pgvector.** Serviços gerenciados o listam como a
  extensão `vector`. A plataforma a cria na primeira vez que uma coleção é
  escrita, então o papel que conecta precisa de `CREATE` no banco de dados, ou
  um administrador a cria antes. O mesmo vale para `pg_stat_statements`, que
  uma migração adiciona onde pode e pula com um aviso onde não pode.
- **Uma conexão criptografada** para um banco de dados em outro host. Veja
  [Conexões criptografadas](configuration.md#encrypted-connections-tls): o
  override precisa alcançar `app`, `migrate` e `worker`, porque os arquivos
  compose fixam o host em cada um deles.
- **Migrações executam uma vez.** O serviço `migrate` as aplica antes de a API
  subir. Com vários hosts, execute-o a partir de uma implantação em vez de cada uma.

Os motores de requisição e de busca vetorial fazem ping nas conexões do pool
na retirada. Se o PostgreSQL estiver acessível após um failover gerenciado, o
pool substitui uma conexão caída antes de entregá-la a quem chamou e marca
conexões mais antigas do pool para substituição na retirada. Trabalho já
usando uma conexão ainda pode falhar se a conexão cair.

### Contando conexões { #counting-connections }

Dimensione `max_connections` antes de qualquer outra coisa, ou o Postgres
recusa conexões com "too many clients" antes que um pool possa enfileirar ou
descartar a carga.

Cada processo da API abre dois pools de `DB_POOL_SIZE + DB_MAX_OVERFLOW`, 15
cada por padrão: um para requisições e um para buscas vetoriais, que executam
dentro de uma requisição que já detém uma conexão. Um processo worker abre os
mesmos dois, mais uma conexão de vida curta para cada trabalho que está
executando. Cada filho de ingestão é um processo próprio, e o trabalho que ele
executa escreve seus vetores por meio de um motor próprio com o pool padrão de 15,
fechado quando o trabalho termina. Buscas de conhecimento feitas por um agente
conectam uma vez por busca, sem pool.

```text
max_connections ≥ API hosts × UVICORN_WORKERS × 30
                + worker processes × 30
                + ingest children × 15
                + headroom for migrations and an administrator's session
```

Dois hosts de API com quatro workers uvicorn cada e dois workers com um filho
de ingestão cada chegam a 330, então 400 é uma configuração sensata. Esses são
tetos: uma implantação ociosa detém muito menos. O arquivo compose de produção
define 200 para um host.

### PgBouncer { #pgbouncer }

Só em modo de sessão. Pooling por transação quebra duas coisas das quais a
plataforma depende: as instruções preparadas do asyncpg, que nenhuma
configuração aqui desliga, e a trava consultiva em nível de sessão que impede
uma fonte de sincronização de executar duas vezes ao mesmo tempo. O modo de
sessão limita quantas conexões de servidor existem, mas economiza pouco além
disso, então dimensionar os pools contra `max_connections` normalmente é a
alavanca melhor.

## Mais hosts de API { #more-api-hosts }

Coloque na frente um balanceador de carga que passe WebSockets: as
atualizações ao vivo e o chat do console usam `/api/v1/ws/*`. Sessões fixas
não são necessárias. Uma pessoa cujo socket reconecta a outro host acompanha um
turno em execução pelo Redis, e presença e limites de taxa também são mantidos
lá.

Todo host precisa de:

- **Os mesmos segredos.** `SECRET_KEY` assina tokens que qualquer host precisa
  verificar, e `VAULT_MASTER_KEY` descriptografa toda credencial armazenada.
- **O bucket.** Com `FILE_STORAGE_BACKEND=local`, um arquivo enviado por um
  host não está no outro, e o worker que o analisa pode não estar em nenhum
  dos dois. Use `s3` (veja [Arquivos enviados em repouso](configuration.md#uploaded-files-at-rest)).
- **O mesmo Redis**, como uma instância ou um endpoint na frente de um
  primário. O cliente não é ciente de cluster, então Redis Cluster não é
  suportado.
- **`RATE_LIMIT_TRUST_FORWARDED_FOR`** assim que o balanceador de carga for a
  única coisa que tem acesso aos hosts, ou todo visitante compartilha o contador do
  balanceador.

Um turno de chat executa no processo da API que o aceitou, não em um worker, então
os hosts de API carregam a carga de chat e `UVICORN_WORKERS` é dimensionado
para ela como [em um host](deploy.md#sizing-the-host).

Várias instâncias do console estão bem. A identidade visual que elas mantêm em
cache é por instância: a mudança de um administrador aparece de imediato na
instância que a salvou e em até cinco minutos nas outras.

## Mais workers { #more-workers }

Execute quantos processos worker o trabalho precisar, em quaisquer hosts. Eles
reivindicam trabalhos com `SKIP LOCKED`, então nunca dois workers executam o mesmo
trabalho, e qualquer um deles dispara um agendamento vencido. Um worker que
morre devolve seus trabalhos em até `WORKER_LEASE_SECONDS`. Por que a fila são
linhas no Postgres, medido contra nove outros motores, está em
[o benchmark de trabalhos em segundo plano](task-queue-benchmark.md).

Divida os pools quando a análise competir com execuções de agente.
`WORKER_POOLS=agent,eval,system,workflow` em um conjunto de processos e
`WORKER_POOLS=ingest` em hosts com memória de sobra impedem um upload grande de
atrasar uma rotina. A health check e `agenticos cmd doctor` reportam um pool
que nenhum worker vivo serve. As configurações de
[Trabalho em segundo plano](configuration.md#background-work) dimensionam cada processo.

## Redis { #redis }

Todo host de API e worker usa o mesmo Redis: ele carrega o feed de
atualizações ao vivo, presença, turnos em execução e limites de taxa entre
eles. Ele é um cache, então uma reinicialização não perde nada durável.
Atualizações ao vivo reconectam, e uma pessoa acompanhando um turno em execução
vê a resposta na transcrição quando ela chega, em vez de quadro a quadro.

## Meça antes de adicionar hosts { #measure-before-you-add-hosts }

- **`agenticos cmd doctor`** diz qual Postgres e Redis cada conexão acessou,
  se foi criptografada, e se os workers estão vivos.
- **`pg_stat_statements`** mostra quais instruções custam mais ao banco de dados.
- **Logfire**, com `LOGFIRE_ENVIRONMENT` definido por implantação, separa os
  traces de uma implantação dos de outra (veja
  [Observabilidade](configuration.md#observability-logfire)).
- **A [suíte de carga](load-testing.md)**, executada antes e depois de uma
  mudança, diz se ela ajudou.

## O que ele ainda não faz { #what-it-does-not-do-yet }

- Réplicas de leitura, ou um banco de dados vetorial próprio.
- Sharding de organizações entre bancos de dados dentro de uma implantação.
- PgBouncer em modo de transação, ou Redis Cluster.
