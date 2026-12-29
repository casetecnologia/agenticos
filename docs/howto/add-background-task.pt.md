---
source_sha: "3af0fc95407e"
---

# Adicionar uma tarefa em segundo plano { #add-a-background-task }

Trabalho que sobrevive a uma requisição é um **job** na tabela `background_jobs`: um
serviço o enfileira em sua própria transação, e um worker (`python -m app.worker`)
o reivindica, o executa e escreve como ele terminou. A mesma tabela carrega os
jobs recorrentes da implantação. `app/core/background.py` permanece para o trabalho pequeno,
de melhor esforço, que uma requisição entrega ao seu próprio processo.

Um job é durável onde uma tarefa no loop da API não é. Ele sobrevive a uma reinicialização,
é repetido com backoff, e um job que mata seu worker — um encerramento por falta de memória (OOM)
incluído — já gastou a tentativa, então ele não pode entrar em loop. O que ele fez está
na página Tarefas em segundo plano.

## Passo a passo { #step-by-step }

### 1. Declare o job { #1-declare-the-job }

Um tipo de job é declarado em `app/worker/jobs.py`: seu payload, seu pool, suas
tentativas, seu timeout e sua prioridade. O módulo importa Pydantic e nada
mais, então o serviço que enfileira o job nunca importa o código que o executa.

```python
# app/worker/jobs.py
class SendNotification(Payload):
    notification_id: UUID


SEND_NOTIFICATION = Task(
    kind="send-notification",
    payload_type=SendNotification,
    pool=Pool.SYSTEM,
    max_attempts=3,
    timeout=timedelta(minutes=5),
    priority=Priority.INTERACTIVE,
)
```

Um payload carrega **identificadores e primitivos**, nunca uma linha ou uma sessão. O
job lê a linha quando executa, e restabelece qualquer autoridade de que precise
então: quando um worker o reivindica, a linha pode ter mudado e a pessoa
que pediu pode não ter mais permissão.

Escolha o pool pelo que o job gasta:

| Pool       | Para                                                               | Como ele executa                                                 |
| ---------- | ----------------------------------------------------------------- | ----------------------------------------------------------- |
| `agent`    | Execuções de agente e disparos de gatilho: longos, esperando modelos             | No loop do worker, `WORKER_AGENT_CONCURRENCY` de uma vez    |
| `eval`     | Execuções de avaliação: horas sobre um conjunto de dados, cada uma segurando seu slot durante todo o tempo | No loop do worker, `WORKER_EVAL_CONCURRENCY` de uma vez     |
| `workflow` | Nós de fluxo de trabalho: etapas HTTP, de arquivo e sandbox, principalmente esperando      | No loop do worker, `WORKER_WORKFLOW_CONCURRENCY` de uma vez |
| `ingest`   | Análise e embedding: pesados em CPU e memória                       | Um job por processo filho, sob `WORKER_INGEST_MEMORY_MB`  |
| `system`   | Varreduras, limpezas, relatórios: curtos                                  | No loop do worker, `WORKER_SYSTEM_CONCURRENCY` de uma vez   |

### 2. Escreva o handler e vincule-o { #2-write-the-handler-and-bind-it }

```python
# app/worker/tasks/notification_tasks.py
async def send_notification(job: SendNotification) -> None:
    async with get_worker_db_context() as db:
        notification = await notification_repo.get_by_id(db, job.notification_id)
        if notification is None:
            return  # deleted since it was queued: nothing left to send
        await NotificationDelivery(db).send(notification)
```

Vincule-o ao seu tipo em `production()` em `app/worker/handlers.py`:

```python
Handler(jobs.SEND_NOTIFICATION, notification_tasks.send_notification),
```

Uma exceção reprova a tentativa, e o job é repetido até `max_attempts`;
seu tipo, mensagem e últimos frames vão para a linha do job. Um payload que não valida mais, ou um tipo que nenhum worker conhece, falha de imediato sem nova tentativa — ele
só falharia da mesma forma de novo. Um handler pode retornar um modelo Pydantic, que é
mantido como o resultado do job.

### 3. Enfileire-o a partir de um serviço { #3-queue-it-from-a-service }

```python
from app.services.background_jobs import enqueue
from app.worker.jobs import SEND_NOTIFICATION, SendNotification

await enqueue(
    self.db,
    SEND_NOTIFICATION,
    SendNotification(notification_id=notification.id),
    organization_id=notification.organization_id,
)
```

O job é escrito na transação da requisição, então ele existe exatamente quando a
linha que ele informa existe: uma requisição revertida não enfileira nada, e uma commitada
acorda os workers do pool por meio de `NOTIFY` uma vez que a linha esteja lá para ler. Essa é
a condição de corrida que o [#417](https://github.com/vstorm-co/agenticos/issues/417) era, fechada
por construção em vez de por `spawn_after_commit`.

Três opções moldam como cópias de um job se comportam:

- `dedupe_key` mantém no máximo uma cópia enfileirada. Com `dedupe_active=True`, uma
  cópia em execução também descarta a nova — uma sincronização já em andamento torna um
  segundo pedido por ela redundante.
- `concurrency_key` permite que cópias enfileirem, mas as executa uma de cada vez, como duas
  sincronizações de uma fonte.
- `run_after` atrasa a primeira tentativa.

### 4. Agende-o (opcional) { #4-schedule-it-optional }

Um job recorrente é declarado em `SCHEDULES` em `app/worker/schedules.py`. Seu
payload é um `Tick`, que referencia a ocorrência para a qual ele foi disparado, então um job
que cobre um período — um relatório semanal — sabe qual período:

```python
Schedule("send-digest", jobs.SEND_DIGEST, timedelta(days=1)),
```

Todo agendamento é um intervalo em uma grade fixa, mantido em `background_schedules`,
então uma reinicialização retoma de onde o último worker parou. Duas configurações decidem o que
uma ocorrência fora do padrão faz:

- **`misfire`**, para uma posterior a `grace` (um minuto): `latest` dispara uma vez para
  todo o backlog, `skip` espera pela próxima. Nada jamais dispara uma vez por
  ocorrência perdida.
- **`overlap`**, para uma que chega enquanto o job anterior está enfileirado ou
  executando: `skip` a descarta, `queue` deixa uma esperar atrás dele, `allow` a executa
  ao lado.

Para varreduras do estado atual, use os padrões, `latest` e `skip`. Um job cuja
execução cobre um período próprio, como os relatórios de uso, recebe `overlap=QUEUE`, então
uma semana lenta não é uma semana que ninguém recebe.

### 5. Execute o worker { #5-run-the-worker }

```bash
make dev                                   # API, worker, frontend, Postgres, Redis
uv run --directory backend python -m app.worker   # the worker on its own
```

`WORKER_POOLS` limita quais pools um worker serve, então uma implantação pode executar
ingestão em um host maior. Todo worker executa os agendamentos; sua reivindicação recebe
cada agendamento devido uma vez, seja lá quantos workers marquem no mesmo instante.

## Quando algo dá errado { #when-something-goes-wrong }

Um job que matou seu worker cinco vezes seguidas pausa seu **tipo**: nenhum worker
o reivindica até o proprietário da implantação retomá-lo na página Tarefas em segundo plano,
e todo proprietário é avisado no app e por e-mail. Um job morto pode ser repetido a partir
dessa página, e um enfileirado cancelado. Cada ação é auditada.

!!! note "Quando `spawn_after_commit` ainda é a chamada certa"

    Trabalho que pode ser perdido em uma reinicialização sem dano — um cache aquecido, uma
    notificação de algo que também é visível em outro lugar — ainda pode ir para
    `spawn_after_commit`. Ele executa no próprio loop da API, então mantenha-o curto e
    deixe qualquer coisa que precise acontecer ser um job.

## Testes { #testing }

Execute o handler de um job diretamente em um teste unitário; ele é uma corrotina simples. Enfileirar
e reivindicar são testados contra o banco de dados real em
`backend/tests/integration/test_background_job_queue.py`, e um worker que é
morto de verdade em `backend/tests/integration/test_worker_runtime.py` — comece
ali quando uma alteração tocar a própria fila.
