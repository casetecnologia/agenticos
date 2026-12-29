---
source_sha: "2d65da37dcb6"
---

# O benchmark de jobs em segundo plano { #the-background-job-benchmark }

Até a versão 1.9.0, todo job em segundo plano no AgenticOS executava no Prefect, que iniciava um
novo processo Python para cada execução. Em 18 de outubro de 2026, cerca de 1.650 execuções tardias se acumularam
num host que já estava sofrendo com roubo de CPU (CPU steal), e o site caiu. Antes de
substituir o Prefect, executamos dez motores, em dezessete configurações, através das
mesmas cargas de trabalho, medidos da mesma forma. Esta página cobre o que foi medido,
o que decidiu a escolha e o que os números não mostram. O harness (ambiente de execução do benchmark) é
`experiments/task-queues` no commit `a239dfdd7` na branch `spike/task-queue-benchmark`,
e os eventos brutos de toda execução também estão ali.

## O que foi comparado { #what-was-compared }

| Variante | Motor | Como ele executa trabalho |
|---|---|---|
| `prefect-serve` | Prefect 3 `serve`, limite 5; também tentado com limite 20, e com o banco de dados do Prefect no Postgres | Um novo processo Python por execução: AgenticOS antes da versão 1.9.0 |
| `prefect-tasks` | Tarefas em segundo plano do Prefect | Um worker de tarefas de vida longa |
| `celery-prefork`, `celery-threads` | Celery 5.6 e Beat, no Redis | Um pool de processos, ou de threads |
| `taskiq` | Taskiq no Redis Streams, com o seu agendador | Assíncrono, um loop de eventos por processo |
| `dramatiq` | Dramatiq no Redis | Processos × threads |
| `saq` | SAQ no Redis | Assíncrono, um loop de eventos por processo |
| `procrastinate` | Procrastinate 3.10 no Postgres | Assíncrono, um loop de eventos |
| `pgqueuer` | PgQueuer 1.6.0 no Postgres | Assíncrono, um loop de eventos |
| `dbos`, `dbos-poll100` | DBOS 3.3.0 no Postgres; `-poll100` consulta a cada 0,1 s em vez de 1 s | Fluxos de trabalho duráveis |
| `hatchet`, `hatchet-fair` | Hatchet Lite no Postgres; `-fair` rotaciona entre organizações | Slots assíncronos de worker |
| `pgqueue`, `pgqueue-fair` | Uma fila Postgres simples: `SKIP LOCKED`, `LISTEN/NOTIFY`, leases | Slots assíncronos; `-fair` reivindica por vez entre organizações |

Todo processo de tarefa primeiro importa a aplicação real do AgenticOS. Essa importação é
o custo que o Prefect pagava em toda execução, de modo que um benchmark sem ela esconderia o custo
sob estudo. Workers receberam 3 CPUs e 4 GB, a fatia do host de produção reservada para o
trabalho em segundo plano. Um serviço que um motor traz, como o servidor do Prefect ou o motor do Hatchet,
recebeu os seus próprios limites, e a sua CPU e memória contam como parte do custo desse motor.

## Os cenários { #the-scenarios }

- **`workflow`**: 50 execuções de 10 etapas leves sequenciais, iniciadas de uma vez. Cada etapa
  faz uma ida e volta ao banco de dados e enfileira a próxima. Ele mede o custo adicional (overhead) do motor
  por salto.
- **`mix`**: 5 minutos de chamadas de modelo (2 por segundo, cada uma aguardando 2 a 10 s) e análise de PDF
  (uma a cada 2 s, cerca de 1 s de CPU cada), além da própria varredura agendada de um minuto do motor.
  Ele mede como trabalho aguardando e trabalho de CPU compartilham os workers,
  e quão regular o agendamento é.
- **`tenants`**: uma organização enfileira 1.000 jobs de uma vez, enquanto outra envia
  um job por segundo por 90 s. 20 s depois, todo worker é morto e iniciado novamente 10 s
  depois. Ele mede a distribuição justa (fairness), e o que uma falha custa.
- **`oom`**: um job consome memória até o kernel encerrar o seu worker ao atingir 1 GB,
  enquanto 210 jobs comuns executam ao lado dele. Um worker morto reinicia após 3 s, a execução
  é observada por 240 s, e todo motor que tem um limite de novas tentativas é definido para 3
  tentativas.

Toda tarefa escreve uma linha `started` e uma `finished`, e quem submete uma
linha `enqueued`, numa única tabela do Postgres, com um único relógio. Esperas, lacunas entre passos, e
jobs perdidos e duplicados todos vêm dessas linhas. O script do benchmark coleta amostras de `docker
stats` uma vez por segundo e lê o contador WAL do Postgres antes e depois.

## Custo adicional por passo (overhead) { #overhead-per-step }

| Variante | Salto p50 | Salto p95 | Passos por segundo | Memória de pico dos workers |
|---|---|---|---|---|
| `taskiq` | 0,01 s | 0,02 s | 948 | 184 MB |
| `saq` | 0,01 s | 0,05 s | 818 | 564 MB |
| `dramatiq` | 0,02 s | 0,05 s | 1.338 | 583 MB |
| `pgqueue` | 0,03 s | 0,06 s | 506 | 288 MB |
| `pgqueuer` | 0,03 s | 0,08 s | 609 | 584 MB |
| `procrastinate` | 0,05 s | 0,06 s | 829 | 294 MB |
| `celery-prefork` | 0,05 s | 0,13 s | 485 | 1.294 MB |
| `hatchet` | 0,42 s | 0,82 s | 92 | 642 MB |
| `dbos-poll100` | 0,56 s | 1,11 s | 71 | 601 MB |
| `dbos` | 2,51 s | 3,12 s | 19 | 1.488 MB |
| `prefect-tasks` | 2,60 s | 6,82 s | 11 | 861 MB |
| `prefect-serve` | 218 s | 246 s | 0,2 | 1.736 MB |

`prefect-serve` não terminou: depois de 20 minutos ele tinha concluído 273 dos 500
passos. Elevar o seu limite para 20 processos não concluiu nenhum passo, porque 20 cópias da
aplicação não cabiam em 4 GB. De `dbos-poll100` para baixo, todo motor acrescenta pelo
menos meio segundo a toda etapa de um fluxo de trabalho.

## Trabalho aguardando ao lado de trabalho de CPU { #waiting-work-beside-cpu-work }

| Variante | Espera de chamada de modelo p50 | Espera de chamada de modelo p95 | Maior atraso no início da varredura |
|---|---|---|---|
| `taskiq` | 0,00 s | 0,01 s | 0,0 s |
| `pgqueue` | 0,01 s | 0,57 s | 0,0 s |
| `pgqueuer` | 0,01 s | 0,41 s | 0,6 s |
| `celery-threads` | 0,01 s | 0,04 s | 0,0 s |
| `hatchet` | 0,01 s | 0,27 s | 1,0 s |
| `procrastinate` | 0,01 s | 0,61 s | 29,4 s |
| `dbos` | 0,60 s | 1,48 s | 3,7 s |
| `prefect-tasks` | 0,10 s | 2,15 s | Nenhuma varredura executou |
| `celery-prefork` | 148 s | 279 s | 63,1 s |

Uma chamada de modelo passa quase todo o seu tempo aguardando, de modo que um motor que ocupa um processo
inteiro para cada chamada enfileira as próximas atrás dela: `celery-prefork` fez chamadas
aguardarem mais de dois minutos. O próprio Postgres usou 3 a 6% de uma CPU sob
`pgqueue`, `pgqueuer` e `dbos`. DBOS escreveu 2,3 vezes o WAL de `pgqueue`
(4,4 MB contra 1,9 MB), porque cada um dos seus fluxos de trabalho são várias linhas de
status e passos.

## Uma inundação e uma falha { #a-flood-and-a-crash }

| Variante | Perdidos | Duplicados | Espera p95 da pequena organização | Parada mais longa |
|---|---|---|---|---|
| `pgqueue` | 0 | 0 | 11,1 s | 17,5 s |
| `pgqueuer` | 0 | 0 | 11,0 s | 16,8 s |
| `taskiq` | 0 | 0 | 12,0 s | 17,5 s |
| `procrastinate` | 0 | 0 | 14,0 s | 20,4 s |
| `dbos-poll100` | 0 | 0 | 14,1 s | 18,3 s |
| `hatchet-fair` | 0 | 0 | 18,3 s | 24,0 s |
| `dbos` | 0 | 0 | 64,8 s | 18,8 s |
| `celery-prefork` | 0 | 0 | 50,3 s | 39,5 s |
| `saq` | 0 | 0 | 10,0 s | 551,5 s |
| `pgqueue-fair` | 0 | 137 | 10,1 s | 15,4 s |

Nenhum motor na tabela perdeu um job; `prefect-tasks` ainda tinha dois jobs inacabados
quando a sua execução expirou. A maioria dos motores executou um job uma segunda vez: o job que estava preso a um worker
morto, como qualquer fila que devolve o job de um worker morto precisa fazer.
O protótipo `pgqueue-fair` terminou 137 jobs duas vezes. A sua reivindicação round-robin não é
o que foi lançado, e os duplicados são o motivo. SAQ deixou os jobs presos aos workers mortos
por mais de nove minutos antes de recuperá-los.

## O job que mata o seu worker { #the-job-that-kills-its-worker }

Este é o cenário que decidiu a escolha. Num incidente de produção anterior,
noutro projeto no Celery, um job encerrado pelo OOM killer (falta de memória) reiniciava
repetidamente, e a sua falha nunca era registrada. A nova fila precisava
evitar ambos os problemas.

| Variante | Inícios do job em 240 s | O que aconteceu | Jobs comuns |
|---|---|---|---|
| `pgqueue` | 3 | Marcado `dead` depois da sua terceira tentativa, com a falha registrada pelo varredor | Todos terminaram |
| `dbos` | 3 | `MAX_RECOVERY_ATTEMPTS_EXCEEDED`, registrado pelo processo reiniciado | Todos terminaram |
| `procrastinate` | 4 | Começou novamente a cada minuto; a receita documentada de job parado conta tentativas, mas não limita nada | Todos terminaram |
| `taskiq` | 5 | Começou novamente a cada 60 s; o contêiner nunca morreu, porque o seu gerenciador de processos reinicia o filho, de modo que nada fora podia vê-lo | Todos terminaram |
| `pgqueuer` | 8 | Retomado cada vez que o seu heartbeat expirava, sem contabilizar uma tentativa; 7 workers mortos | Todos terminaram |

DBOS parou em 3 também, mas uma segunda verificação encontrou o outro resultado proibido. Quando
um worker morreu com três jobs atribuídos a ele e voltou como um novo contêiner, como faz em
toda implantação, os três ainda estavam `PENDING` sob o id do antigo executor 120 s
depois. O novo processo não os vê. DBOS Conductor detecta um executor morto,
mas ele é licenciado separadamente para auto-hospedagem comercial. Celery não foi executado
através deste cenário. A sua documentação descreve ambas as falhas: uma mensagem
retorna sem um limite de entrega, ou o job é perdido silenciosamente.

## O que foi lançado { #what-shipped }

1.9.0 substituiu o Prefect pela fila Postgres simples (`pgqueue`) e workers asyncio
de vida longa. Ela conta uma tentativa quando um job é reivindicado, não quando ele
termina. Todo worker também executa um processo de recuperação: quando um morre, o próximo a resgatar —
um worker sobrevivente, ou o morto reiniciado — encontra o seu lease expirado e
registra a morte, como quer que o worker tenha morrido. Oban, River e Solid Queue usam a
mesma regra.

A ingestão também executa em processos filhos sob um watchdog de memória, de modo que um documento
pesado não derruba o seu worker. [Despachando trabalho em segundo plano a partir de uma
requisição](architecture.md#dispatching-background-work-from-a-request) mostra como
o código enfileira um job, e [Escalar além de um host](scaling.md#more-workers) mostra como
acrescentar workers.

A distribuição justa (fairness) por organização fica como foi medida. A fila simples deu à
pequena organização quase o mesmo p95 que o protótipo round-robin (11,1 s
contra 10,1 s), sem os seus duplicados.

## O que os números não dizem { #what-the-numbers-do-not-say }

- **Uma máquina.** Todas as execuções foram no Docker Desktop em Apple silicon. Números
  absolutos diferem num servidor. O roubo de CPU (CPU steal) num host compartilhado desacelera todo início de processo,
  o que apenas amplia a lacuna para processo por execução.
- **Uma execução para cada célula.** As lacunas entre motores são largas o suficiente para uma execução
  classificá-los. Quando dois motores estão próximos, como `pgqueue` e `pgqueuer` em
  custo adicional (overhead), as tabelas não dizem que qualquer um é mais rápido.
- **Cada motor na sua configuração usual.** Todo motor tinha o mesmo orçamento de CPU e
  memória, não a mesma concorrência, porque um pool de processos e um loop de eventos
  não compartilham nenhuma unidade. Outra configuração pode mudar uma contagem, e as contagens OOM
  especialmente.
- **Um bug no harness, já corrigido.** A primeira execução Procrastinate de `tenants` perdeu um
  job, porque o harness chamou um método que a versão 3.10 não tem mais. Esse foi o nosso
  bug, não do Procrastinate. A reexecução acima terminou todos os 1.090 jobs.

## Execute novamente { #run-it-again }

```bash
# From the repository root, at the measured commit.
git switch --detach a239dfdd7
docker build -f backend/Dockerfile -t agenticos-backend:bench-base .
cd experiments/task-queues
docker build -t tqbench:latest .
./run.sh pgqueue oom          # one variant, one scenario, on a fresh project
./matrix.sh                   # every cell; a few hours
python3 -m bench.report results > results/TABLES.md
```

A [suíte de carga](load-testing.md) responde a uma pergunta diferente: quanto uma
implantação do AgenticOS pode servir, em vez de qual motor deveria executar os seus jobs.
