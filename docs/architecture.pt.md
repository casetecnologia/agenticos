---
source_sha: "115f2cce8a93"
---

# Arquitetura { #architecture }

Este projeto segue uma arquitetura em camadas **Repository + Service**.
Toda funcionalidade — usuários, conversas, arquivos, documentos RAG, fontes de sincronização — usa
o mesmo padrão: **Models → Schemas → Repositories → Services → Endpoints**.

## Fluxo da requisição { #request-flow }

```mermaid
flowchart LR
    Q([HTTP request]) --> R[API route]
    R --> S[Service]
    S --> P[Repository]
    P --> D[(PostgreSQL)]
    D -.-> P
    P -.-> S
    S -.-> R
    R -.-> A([Response])
```

As rotas nunca contêm chamadas diretas ao banco de dados. Todo o acesso a dados passa por
services, que por sua vez delegam aos repositories.

!!! info "É um teste, não uma convenção"

    `backend/tests/test_route_layering.py` falha se uma rota importa um
    repository — e falha de forma igualmente ruidosa se a sua allowlist mantém uma exceção
    que já não se aplica.

A regra já tinha divergido em cinco módulos antes que algo a verificasse — nenhum deles um
vazamento, porque cada handler passava o escopo que por acaso conhecia. Esse é o custo: um escopo que uma rota detém é um
escopo que nenhum teste de service consegue ver, e o próximo leitor da entidade precisa saber passar
a mesma coisa. A única exceção é um `Literal` de ordens de classificação, importado como
tipo, e não como acesso a dados.

## Estrutura de diretórios (`backend/app/`) { #directory-structure-backendapp }

| Diretório / Arquivo | Finalidade |
|-----------|---------|
| `api/routes/v1/` | Endpoints HTTP, validação de requisições, autenticação |
| `api/deps.py` | Injeção de dependências (sessão do banco, usuário atual) |
| **`services/`** | **Lógica de negócio, orquestração** |
| ↳ `user.py` | CRUD de usuários, atualizações de perfil |
| ↳ `conversation.py` | Gerenciamento de conversas e mensagens |
| ↳ `message_rating.py` | CRUD de avaliações de mensagens, estatísticas, exportação |
| ↳ `file_upload.py` | Tratamento de upload de arquivos no chat |
| ↳ `file_storage.py` | Abstração de armazenamento de arquivos (local / S3) |
| ↳ `rag_document.py` | Ciclo de vida de documentos RAG |
| ↳ `rag_sync.py` | Orquestração da sincronização de fontes remotas |
| ↳ `sync_source.py` | CRUD de fontes de sincronização e o histórico de execuções de uma fonte |
| ↳ `audit.py` | Leitura da trilha de auditoria da própria organização de quem chama |
| **`repositories/`** | **Camada de acesso a dados, consultas ao banco de dados** |
| ↳ `user.py` | Consultas de usuários |
| ↳ `conversation.py` | Consultas de conversas |
| ↳ `chat_file.py` | Consultas de arquivos de chat |
| ↳ `message_rating.py` | Consultas de avaliações de mensagens |
| ↳ `rag_document.py` | Consultas de documentos RAG |
| ↳ `sync_log.py` | Consultas de logs de sincronização |
| ↳ `sync_source.py` | Consultas de fontes de sincronização |
| **`schemas/`** | **Modelos Pydantic de requisição/resposta** |
| ↳ `user.py` | Schemas de usuários |
| ↳ `conversation.py` | Schemas de conversas e mensagens |
| ↳ `file.py` | Schemas de upload de arquivos |
| ↳ `message_rating.py` | Schemas de avaliações de mensagens |
| ↳ `rag.py` | Schemas de consulta/resposta RAG |
| ↳ `sync_source.py` | Schemas de fontes de sincronização |
| **`db/models/`** | **Modelos SQLAlchemy 2.1** |
| ↳ `user.py` | Modelo de usuário |
| ↳ `conversation.py` | Modelos de conversa e mensagem |
| ↳ `chat_file.py` | Modelo de arquivo de chat |
| ↳ `message_rating.py` | Modelo de avaliação de mensagem |
| ↳ `webhook.py` | Modelo de webhook |
| ↳ `rag_document.py` | Modelo de documento RAG |
| ↳ `sync_log.py` | Modelo de log de sincronização |
| ↳ `sync_source.py` | Modelo de fonte de sincronização |
| `core/config.py` | Configurações via pydantic-settings |
| `core/security.py` | Utilitários JWT / chave de API |
| `agents/` | Agentes de IA e ferramentas |
| `rag/` | Módulo RAG (embeddings, armazenamento vetorial, recuperação) |
| `rag/connectors/` | Conectores de sincronização (Google Drive, S3, sites) |
| `commands/` | Comandos de CLI no estilo Django |

## Responsabilidades das camadas { #layer-responsibilities }

### Rotas da API (`api/routes/v1/`) { #api-routes-apiroutesv1 }
- Tratamento de requisição/resposta HTTP
- Validação de entrada via schemas Pydantic
- Verificações de autenticação e autorização
- **Nunca** contém chamadas diretas ao banco — sempre delega a um service
- **Nunca** analisa entrada não confiável na expressão da rota. Um `ValidationError`
  levantado ali é um `ValueError`, mas não um `RequestValidationError`, de modo que nenhum
  handler o mapeia e quem chama recebe 500 com `details: null` — foi assim
  que todo erro num YAML de especificação (spec) editado à mão era relatado como uma falha (#873).
  Analisar é trabalho do service responsável, e a recusa também: `import_spec` em
  `AgentRegistryService` responde a um documento quebrado com um 400 que referencia o
  campo, e nunca cita de volta para quem chama o que foi submetido.

### Services (`services/`) { #services-services }
- Lógica de negócio e validação
- Orquestra uma ou mais chamadas a repositories
- Levanta exceções de domínio (`NotFoundError`, `AlreadyExistsError`, etc.)
- Gerencia as fronteiras de transação

### Repositories (`repositories/`) { #repositories-repositories }
- Apenas operações de banco de dados
- Sem lógica de negócio
- Usa `db.flush()`, não `commit()` — a sessão da requisição detém a transação,
  e [faz o commit dela antes de a resposta ser enviada](#the-requests-transaction)
- Retorna modelos de domínio

### Schemas (`schemas/`) { #schemas-schemas }
- Modelos `Create`, `Update` e `Response` separados por entidade
- Schemas `Response` usam `model_config = ConfigDict(from_attributes=True)` para conversão ORM

### Models (`db/models/`) { #models-dbmodels }
- Definições de modelos SQLAlchemy 2.1
- Relacionamentos, índices e valores padrão de colunas vivem aqui

### Conectores RAG (`rag/connectors/`) { #rag-connectors-ragconnectors }
- Adaptadores de sincronização plugáveis que implementam `BaseSyncConnector`
- Cada conector fornece `list_files()` e `download_file()`
- Registrados em `CONNECTOR_REGISTRY` para descoberta em tempo de execução

## A transação da requisição { #the-requests-transaction }

Uma requisição, uma sessão, uma transação, com commit em um só lugar — e o lugar
importa tanto quanto o fato.

Uma rota pede `DBSession` (`app/api/deps.py`), que resolve `get_db_session`
(`app/db/session.py`). Tudo abaixo da rota compartilha essa única sessão:
os services a recebem no construtor, os repositories a recebem como primeiro
argumento, e nenhum dos dois jamais chama `commit()` — com uma exceção deliberada, o
caminho de execução (run) do agente e a chamada de voz que é uma execução, descritos
[abaixo](#the-run-paths-two-commits). `flush()` envia
as instruções para que a linha tenha um id e as restrições tenham sido verificadas; o
commit acontece uma vez, na saída.

**Na saída significa antes de a resposta ser escrita.** O alias declara
`Depends(get_db_session, scope="function")`, que registra o código de saída da sessão
na pilha de saída que o FastAPI desenrola entre o retorno da operação de caminho e
`await response(scope, receive, send)`. Portanto, a ordem de uma requisição é:

1. a rota retorna, e `response_model` serializa o que ela retornou;
2. a transação faz commit — ou, se algo levantou exceção, rollback;
3. o trabalho em segundo plano que a requisição adiou é iniciado (abaixo);
4. a resposta é escrita no socket;
5. a sessão é fechada.

```mermaid
sequenceDiagram
    autonumber
    participant C as Client
    participant R as Route
    participant S as Session
    C->>R: request
    R->>S: flush (ids, constraints)
    R-->>R: return, response_model serializes
    R->>S: COMMIT
    S-->>R: committed
    R->>R: start deferred background work
    R-->>C: 2xx written
    R->>S: close
```

!!! danger "Um 2xx significa que a escrita é legível, não apenas aceita"

    Essa ordenação é todo o contrato. Um `Depends(get_db_session)` puro
    em qualquer lugar reintroduz o padrão do FastAPI e troca os passos 2 e 4 —
    `tests/api/test_db_session_scope.py` falha diante de um.

Essa ordenação é o que permite a um cliente agir sobre a própria resposta. O
padrão do FastAPI para uma dependência com `yield` é `scope="request"`, que coloca os passos 2
e 4 na ordem inversa — e colocava aqui até [#353][353], em que uma aceitação
respondeu 204 enquanto a linha de vínculo que ela criou permaneceu invisível para a
requisição imediatamente seguinte por 21.7ms, e um token de convite foi gasto 34ms antes de a
transação que o cunhou fazer commit.

Três consequências que vale conhecer antes de escrever uma rota:

- **Um commit que falha é um 500, não uma linha de log.** A resposta ainda não foi
  escrita, de modo que uma restrição adiada ou uma conexão perdida chega ao cliente
  como erro, em vez de ser descoberta atrás de um 2xx já enviado. O passo 3
  também não executa: o trabalho que aguardava uma transação que não aconteceu é
  descartado, com um aviso que o informa.
- **Qualquer coisa que engole um erro de banco de dados precisa resetar a sessão.** Uma instrução
  que levantou exceção deixa a sua transação abortada, e o commit do passo 2 levanta
  exceção também. As verificações de saúde (`app/services/health.py`) são o caso na base de código:
  elas se recusam a propagar, de propósito, então fazem rollback antes de retornar.
- **Um corpo produzido enquanto a resposta está sendo enviada precisa de outra sessão.**
  Um `StreamingResponse` sobre um gerador é iterado durante o passo 3, quando a
  sessão já está fechada. Esses endpoints recebem `StreamingDBSession`, que mantém
  o escopo padrão do FastAPI e, portanto, é somente leitura: a sua transação se resolve
  depois que o cliente já foi respondido. Exatamente um endpoint o usa — a exportação
  CSV de avaliações — e `tests/api/test_db_session_scope.py` recusa um segundo sem
  que uma decisão seja tomada a respeito.

O trabalho que sobrevive à requisição não usa essa sessão de forma alguma. Handlers
WebSocket e comandos de CLI abrem `get_db_context()`, e tarefas de worker,
`get_worker_db_context()`; os três passam pelo mesmo `_managed_session`, de modo que
fazem commit numa saída limpa do seu próprio `async with` e iniciam o seu trabalho adiado
no mesmo lugar — o que nada tem a ver com uma resposta.

A admissão em canal também faz commit antes da preparação da execução: `ChannelMessageRouter._route_inner` salva a identidade, a sessão e a conversa admitidas após as verificações de acesso e de limite de taxa. As credenciais MCP da plataforma usam uma transação independente e referenciam essa conversa; um flush sozinho não é visível ali. Se a admissão não puder fazer commit, a preparação não começa. Os anexos armazenados da mensagem recebem commit novamente antes da execução, porque o turno os lê em sessões próprias enquanto um analisador de documentos os lê em segundo plano.

Sessões pessoais de programação também cruzam fronteiras de efeito externo: `PersonalCodingSessionFactory` faz commit da propriedade do workspace (espaço de trabalho) privado antes de abrir trabalho que carrega credenciais, depois faz commit da fonte inicial e da auditoria de admissão antes da tarefa nativa. A limpeza blindada do terminal faz commit da retenção ou do desmonte remoto enfileirado mesmo quando uma tarefa levanta exceção ou é cancelada. Mudanças de consentimento da conta e a exclusão pelo proprietário enfileiram a limpeza de contêineres na sua própria transação antes que as linhas de conta/workspace sofram cascade. Um rollback mantém tanto os metadados da sessão quanto a sua obrigação de limpeza remota.

Os orçamentos de falha de MFA usam `get_independent_db_context()` e uma linha separada vinculada à conta. A sua transação de cinco segundos faz commit apenas dos contadores de segurança e das entradas de auditoria de transição de bloqueio antes que uma recusa de verificação seja levantada. Ela nunca faz commit das escritas pendentes ou com flush de quem chama. O bloqueio `NO KEY UPDATE` existente do usuário serializa o consumo de fatores; a conexão NullPool independente evita inanição quando a requisição detém a última conexão do pool da aplicação. O cancelamento ou uma escrita de segurança que falha recusa a verificação e fecha essa conexão própria.

### Os dois commits do caminho de execução { #the-run-paths-two-commits }

Um caminho faz commit deliberadamente mais cedo do que "na saída": **uma execução de agente.**

O executor faz commit uma vez *antes de o modelo ser chamado* e outra vez no `finally`
terminal — `AgentRunnerService._run`, e `ChatAgentRunner.run` para o chat
com streaming.

Uma chamada de modelo leva de segundos a minutos, e uma transação deixada aberta durante ela mantém uma
conexão do pool `idle in transaction` durante todo esse tempo. Quinze execuções simultâneas
costumavam ser o pool inteiro ([#12][12]).

Fazer commit primeiro compra mais duas coisas: a linha da execução é legível a partir de qualquer outra
sessão durante toda a vida da execução, e a saída de uma execução retomada da fila de
aprovação é durável antes que a chamada aprovada seja repetida — de modo que uma falha no meio da repetição não pode
entregar a mesma aprovação duas vezes ([#3][3]).

O commit terminal é a outra metade. O contexto de sessão só faz commit numa saída limpa,
que uma execução que falhou, foi parada por orçamento ou cancelada não é, e uma execução ausente do
histórico é uma execução pela qual ninguém responde.

Ambas as fronteiras são provadas contra um banco de dados real em
`tests/integration/test_run_commit_boundary.py`.

**Uma chamada de voz é uma execução, e mantém os mesmos dois commits** ([#54][54]). Uma chamada
mantém o seu socket por até cinquenta minutos, então faz commit onde o caminho de execução
faz e escreve tudo o que há no meio através de sessões próprias:

- `VoiceCallStarter.start` faz commit assim que toda recusa passou, com a
  linha de `voice_calls` e a sua execução ambas escritas, antes de o provedor ser chamado.
  Linhas de aprovação, o heartbeat e a varredura de voz precisam todos dessas linhas legíveis a partir
  de outras sessões; uma recusa antes desse ponto faz rollback de tudo, de modo que uma
  chamada recusada não deixa nada em Atividade.
- Cada turno salvo, cada heartbeat de 15 segundos e cada escrita de aprovação abre a
  sua própria sessão `get_db_context()` e faz commit ali, nunca na sessão compartilhada
  da execução — um turno é durável no momento em que é dito, e uma falha perde no máximo
  o turno em andamento.
- O desmonte de `VoiceCallSession`, um `finally` blindado, registra o fim da linha
  da chamada, depois desliga a chamada do provedor, termina a execução e faz commit novamente —
  o commit terminal, em toda saída. O fim vem primeiro para que uma reconexão
  que o aguarda não aguarde também o desligamento.

`tests/test_voice_starter.py::test_a_started_call_is_committed_with_its_row_and_a_voice_run`
e `tests/test_voice_session.py::test_every_exit_path_hangs_up_the_provider_call`
sustentam as duas pontas.

### Um segundo commit antecipado { #the-one-other-early-commit }

`SessionService.detect_refresh_reuse` é o segundo, e pelo motivo oposto:
não que a transação ficaria retida por tempo demais, mas que ela está prestes a ser
descartada. Um token de atualização que não correspondeu a nenhuma sessão viva pode ser uma repetição de um que
uma sessão rotacionou, e a resposta é encerrar essa cadeia e registrá-la — e
depois recusar quem chama, o que levanta `AuthenticationError` através do ramo de
*exceção* do contexto de sessão e faz rollback da requisição.

Sem commit, isso é um 401, uma cadeia comprometida ainda viva, e nenhum registro de que
algo aconteceu. `test_the_response_survives_the_refusal_that_follows_it` faz rollback
depois da chamada e afirma o que ainda está lá
([#1519](https://github.com/vstorm-co/agenticos/issues/1519)).

### Um webhook que aguarda a sua resposta { #a-webhook-that-waits-for-its-answer }

`WorkflowExposureService._answer` é o terceiro. Um webhook cujo grafo contém um
passo Respond to webhook responde ao seu remetente com o que esse passo registra, de modo que a
requisição precisa aguardar uma execução que ainda não começou — e ela não pode começar até
a admissão ser visível para o worker. O service faz commit da execução e do seu
registro de entrega — o primeiro job de despacho da execução faz commit com eles, e o `NOTIFY`
que acorda um worker dispara nesse commit — e depois consulta a resposta da execução.
Nada é escrito depois do commit, de modo que o commit de fechamento não tem mais nada a
fazer. `TestAnsweringTheSender` conduz a execução através de uma reivindicação de job real.

A visibilidade corta nos dois sentidos. Qualquer coisa que antes raciocinava "a linha de uma execução em andamento
não pode ser vista" agora raciocina sobre uma linha que *é* vista, e o agendador de gatilhos de agente
é o único lugar que fazia isso.

A sua proteção contra sobreposição bloqueia diante de toda execução não terminal na conversa do gatilho
— o que agora inclui a execução viva de um `run_now` simultâneo ou de um disparo por evento, proteção que a
antiga invisibilidade não podia oferecer.

Enquanto isso, um worker que morre no meio da execução deixa uma linha `running` que nada no processo jamais
terminará. O processo que executa uma execução a marca como viva a cada
`RUN_HEARTBEAT_SECONDS`, e o que limita uma linha cujo heartbeat parou é a
varredura por minuto de execuções obsoletas, que a encerra como `failed` após
`STALE_RUN_REAPED_AFTER_SECONDS`. O sinal de vida do próprio disparo agendado
continua sendo o seu lease renovado (`app/repositories/agent_trigger.py::claim_due`).

[Governança](governance.md#a-run-whose-process-died) traz o que a varredura resolve e
deliberadamente mantém intacto.

### Despachando trabalho em segundo plano a partir de uma requisição { #dispatching-background-work-from-a-request }

**Trabalho que precisa acontecer é um job, enfileirado na própria transação da requisição.**
`app.services.background_jobs.enqueue` escreve a linha do job na sessão da requisição,
de modo que ela faz commit com as linhas que referencia, ou não faz de forma alguma:

```python
from app.services.background_jobs import enqueue
from app.worker.jobs import FIRE_TRIGGER, FireTrigger

await enqueue(self.db, FIRE_TRIGGER, FireTrigger(trigger_id=trigger.id), organization_id=org_id)
```

Uma requisição com rollback não enfileira nada, e uma com commit acorda os workers do pool
através de `NOTIFY`, que o PostgreSQL entrega apenas no commit — de modo que nenhum worker
pode reivindicar um job antes que a linha que ele lê exista. Isso fecha [#417][417] por
construção: um upload respondido com `{"status": "processing"}` que permaneceu assim,
porque o trabalho tinha começado antes do commit e a sua própria sessão não conseguia ver
o documento. Um upload, uma sincronização que alguém iniciou, todo disparo de gatilho — agendado,
entregue ou "executar agora" — uma execução assíncrona de API e a limpeza, por uma exclusão, do que
vive fora do banco de dados são todos entregues dessa forma.

O disparo manual do gatilho está ali por um segundo motivo que vale mencionar: `POST
/agents/{id}/triggers/{id}/run` costumava *aguardar* a execução que iniciava, de modo que um agente
mais lento que o timeout de leitura de um proxy respondia 504 enquanto a execução seguia e
fazia commit — uma falha relatada para algo que estava funcionando, e um convite
para pressionar o botão novamente ([#658][658]). A rota responde `202` assim que o job é
enfileirado.

**Uma exclusão cujos dados de entrada são destruídos pelo seu próprio commit enfileira a limpeza nesse mesmo
commit.** Uma purga de organização entrega os caminhos de armazenamento e os nomes de coleções dos quais
a sua transação remove o último registro, de modo que `queue_external_state_cleanup`
os escreve em jobs de limpeza na mesma sessão: uma falha entre o commit e a
limpeza não perde nada, e o job é repetido até que os arquivos e as coleções
vetoriais desapareçam.

**Trabalho que pode ser perdido usa `spawn_after_commit`** (`app/core/background.py`):
trabalho curto, de melhor esforço, no próprio loop da API, como registrar a
acessibilidade de um servidor MCP ou desvincular arquivos que um artefato já não referencia. Ele enfileira a
corrotina na sessão e a inicia duas instruções depois de `commit()`; a
ordenação é provada contra um banco de dados real em
`tests/integration/test_flow_starts_after_commit.py`. No desligamento, o lifespan
faz `await` de `background.drain()` antes de descartar o que essas tarefas leem.

Duas coisas decorrem de onde essa fila vive:

- **Ela pertence à sessão, não à requisição.** Um service que entrega trabalho
  não precisa saber se foi chamado a partir de uma rota, um handler WebSocket,
  a CLI ou um worker — é por isso que isso não é o `BackgroundTasks` do FastAPI,
  cuja garantia é sobre a resposta e que esses outros três chamadores
  não têm.
- **Uma transação com rollback não despacha nada.** As corrotinas enfileiradas são
  fechadas, porque executar trabalho cuja linha foi descartada apenas move a falha
  para algum lugar menos explicável.

`spawn` continua certo para trabalho que detém tudo de que precisa e não toca nenhuma linha
— os webhooks de canal entregam cada entrega a ele para que o provedor seja respondido de
imediato. Nenhum deles sobrevive a uma reinicialização; um job sobrevive. Veja
[Adicionar uma tarefa em segundo plano](howto/add-background-task.md).

[3]: https://github.com/vstorm-co/agenticos/issues/3
[12]: https://github.com/vstorm-co/agenticos/issues/12
[54]: https://github.com/vstorm-co/agenticos/issues/54
[353]: https://github.com/vstorm-co/agenticos/issues/353
[417]: https://github.com/vstorm-co/agenticos/issues/417
[658]: https://github.com/vstorm-co/agenticos/issues/658

## Execuções de fluxo de trabalho: uma outbox e transações curtas { #workflow-runs-an-outbox-and-short-transactions }

Uma execução de fluxo de trabalho (workflow) pode levar dias — um nó pode aguardar uma aprovação — de modo que nenhum processo
detém a sua posição. O Postgres detém: `dispatch_outbox` referencia cada nó que está
pronto, e cada job `workflow-dispatch-node` reivindica uma linha, executa uma tentativa e
a resolve. O código é `app/services/workflow_execution/dispatcher.py`.

Cada tentativa são três transações curtas em torno de uma chamada que não detém nenhuma. A
reivindicação faz commit de um lease na linha; a linha da tentativa faz commit de `in_flight` antes
de o handler ser chamado, de modo que um worker que morre no meio da chamada deixa algo que o
reconciliador pode encontrar; e a resolução faz commit do resultado, do custo e da linha de outbox do próximo
nó juntos, de modo que um resultado nunca é durável sem o seu próximo
passo.

O job que acorda um worker para esse próximo nó é enfileirado com a sua linha na
mesma transação, e um nó devido mais tarde (um temporizador, o backoff de uma nova tentativa) tem o seu
job `run_after` esse momento; as varreduras de consulta e reconciliação são apenas a rede de segurança para
um job que foi cancelado ou morreu. Enquanto o handler executa, o worker renova o seu
lease em transações próprias, e uma renovação que encontra a reivindicação desaparecida avisa
o handler.

Toda transição de status depois da reivindicação é delimitada pelo token da reivindicação e pela
linha ainda estar reivindicada, sob um bloqueio tomado numa única ordem — execução, execução de nó,
outbox — pelo despachante e pelo reconciliador igualmente. O custo é a única escrita que
não é: o que uma chamada gastou é contabilizado mesmo quando o seu resultado chega tarde demais para
ser aceito. Uma tentativa interrompida nunca é presumida como
tendo tido sucesso ou falhado: ela se torna `uncertain`, e apenas um nó declarado
idempotente é repetido de forma automática.

## Execuções de agente: uma capacidade nunca busca { #agent-runs-a-capability-never-fetches }

A divisão em camadas acima tem mais uma regra dentro de uma execução de agente, e é o motivo pelo qual o
executor é tão grande quanto é. **Uma capacidade (capability) não toca o banco de dados.** Qualquer coisa
de que ela precisa de um — os nomes de coleções que a sua spec vincula, as skills que ela pode carregar, o
workspace no qual ela escreve, os delegados que ela pode chamar — é resolvida pelo service
*antes* de a execução começar e entregue como `resources`, um dict que a capacidade pode
ler e ao qual não pode acrescentar nada. O que o modelo pergunta é *o que* buscar; ele nunca aprende
*onde*.

Duas entradas nesse dict são pontos de integração com outros subsistemas, em vez de dados simples:

| Recurso | Deixado pelo executor | Lido por |
|---|---|---|
| `WORKSPACE_RESOURCE` | o workspace aberto, que a execução também recebe como `ctx.workspace` | `tool_output_limits`, e um delegado que compartilha `sandbox` |
| `SUBAGENT_RUNTIME_RESOURCE` | a árvore de delegação resolvida | a capacidade `subagents` |

Montagens vivas de projeto usam uma segunda fronteira de service, deliberadamente estreita. O executor
injeta uma porta de seleção de projeto; as capacidades nunca leem o banco de dados diretamente.
O gateway de sistema de arquivos do projeto detém verificações frescas de vínculo, concessão, lease e geração do workspace
para cada RPC, na sua própria transação. Uma credencial de vínculo referencia
um workspace privado de agente; diretórios de lease imutáveis referenciam o acesso autorizado ao projeto
para uma execução. Leases expiram após 90 segundos, renovam a cada 30 segundos e são
revogados no fim da execução, em pausa ou em mudanças de seleção.

O broker confiável do SDK verifica a identidade do vínculo antes de abrir ou executar uma
sessão, mantém o exportador numa ponte privada e monta apenas um volume NFS nomeado
no contêiner de agente existente. Os arquivos permanecem autoritativos no provedor do projeto.
O armazenamento de estado fornece verificação transacional de criação exclusiva; o armazenamento nativo
exige atributos estendidos duráveis e hard links atômicos. Um provedor ou escopo
não suportado recusa a admissão. Épocas do exportador são imutáveis para handles montados;
uma época alterada para o agente retido até a recuperação explícita, sem substituição
vazia nem repetição automática de comandos interrompidos.

A delegação é o caso mais agudo para a regra. Um delegado é uma linha; também o são a sua versão
fixada, as suas coleções, as suas skills e os seus segredos, e cada um deles precisa
passar por `resolve_access` antes de ser lido. Portanto, o executor percorre a árvore inteira — o
aninhamento, o limite de profundidade, a recusa de um delegado já em execução acima dele na
mesma execução — enquanto ainda detém uma sessão e um contexto de autenticação, e deixa para trás
closures que constroem um agente já resolvido, além de um gravador que escreve uma linha.
O que acontece em tempo de execução é trabalho de CPU e Pydantic AI.

Não pode ser o contrário: a `AsyncSession` da requisição é compartilhada por
tudo na execução e não é segura para concorrência, de modo que uma árvore percorrida em tempo de execução
seria uma consulta de dentro de uma chamada de ferramenta — e uma ramificação seria várias delas de
uma vez, o que corrompe a sessão que o restante da requisição está usando, em vez de apenas
ser lento.

A ausência de um recurso nunca é um erro. Uma prévia, um teste unitário ou um agente
cujos delegados foram todos removidos não resolve nada, e a capacidade então não oferece
delegados, em vez de levantar exceção — exatamente como a capacidade de workspace recorre a um
backend em memória como alternativa de contingência (fallback).

### Schema { #schema }

`0007_delegated_runs` acrescenta duas colunas a `agent_runs`.

**`parent_run_id`** é uma chave estrangeira autorreferente que diz qual execução delegou
esta, e é o que mantém honesto o total mensal da organização — veja
[Governança](governance.md#what-a-delegated-run-is-recorded-as).

Ela é `ON DELETE SET NULL` pela mesma aritmética: excluir o pai remove a
linha que continha esse custo, de modo que uma linha de delegação que se torna de nível superior é uma que
*deveria* começar a contar. O cascade excluiria o registro do dinheiro que foi gasto.

**`subagent_task_id`** é o próprio id de tarefa da biblioteca de delegação, que junta a linha
ao handle que o modelo do pai viu na sua transcrição. Como uma chave estrangeira só pode
anular a sua própria coluna, esse handle sobrevive à exclusão e é retido por
`AgentRunRead` — em vez de anulado por um gatilho na tabela de inserção mais quente do
schema.

O índice em `parent_run_id` serve a `list_runs(parent_run_id=...)`, que é o que
`GET /runs?parent_run_id=` pede. Veja
[Governança](governance.md#what-run-history-shows) para saber por que o histórico de execuções nunca lista
os dois tipos de linha juntos.

## Excluindo um membro ou um tenant { #deleting-a-member-or-a-tenant }

Algumas chaves estrangeiras, ao excluir, conduziriam precisamente a escrita que uma restrição `CHECK`
proíbe — de modo que o cascade que o schema declara e o invariante que ele também
declara discordam, e a exclusão levanta exceção dentro do banco de dados como um 500, em vez de
fazer qualquer coisa. Três pares são reconciliados no service antes que a linha desapareça,
dentro da própria transação da requisição:

- **O segredo privado de quem sai.** `organization_secrets.owner_user_id` é
  `SET NULL`, mas `ck_secret_private_needs_owner` proíbe um segredo privado sem proprietário.
  `UserService.delete` promove os segredos privados de quem sai para a visibilidade da organização
  primeiro, de modo que o nulo que o cascade escreve é legal e a chave permanece
  acessível pela organização, em vez de encalhada.
- **As organizações de um criador.** `organizations.created_by_user_id` é
  `RESTRICT`, e um cadastro cria uma organização pessoal por padrão, de modo que um `DELETE users` puro
  nunca funcionou para uma conta real. A organização pessoal é removida com o seu proprietário; uma
  compartilhada é entregue a outro proprietário, ou a exclusão é recusada quando não há
  nenhum a quem entregá-la.
- **Uma coleção com escopo de organização.** `knowledge_bases.organization_id` é `SET NULL`,
  mas `ck_knowledge_bases_org_scope_has_org` proíbe uma linha com escopo de organização sem
  organização. `OrganizationService.delete` remove explicitamente as coleções com escopo de organização —
  tabela vetorial e tudo — antes que a linha da organização desapareça; uma coleção pessoal que
  apenas carrega o id da organização é deixada para o `SET NULL`, que o seu escopo permite.
  Como derrubar a tabela vetorial precisa do armazenamento com escopo de requisição, a rota de exclusão
  o conecta através de uma dependência dedicada; toda outra rota de organização usa o
  service simples e não constrói nenhum armazenamento que jamais tocaria.

## O que uma execução entregou ao seu modelo, e por que isso é uma tabela { #what-a-run-handed-its-model-and-why-it-is-a-table }

`run_manifests` detém uma linha por execução: as instruções tal como compostas e enviadas,
toda definição de ferramenta tal como o provedor a recebeu, as configurações, uma entrada por
requisição de modelo, e a lista de mensagens da última requisição. Ela é escrita por
`AgentRunnerService.finish` em todo caminho de saída de uma execução, e lida por
`GET /runs/{id}/manifest` — veja
[Conceitos](concepts.md#a-run-and-what-it-handed-the-model) para o que é registrado
e por que não pode ser reconstruído a partir da spec.

Três decisões de divisão em camadas valem ser escritas, porque cada uma é um lugar em que a
alternativa óbvia está errada.

**Uma tabela, não uma coluna em `agent_runs`.** Essa tabela é a mais listada do
produto — histórico de execuções, aba de gasto, números do painel, exportação CSV — e
um documento JSONB que detém o schema JSON de toda ferramenta seria lido por todos eles para
responder a uma pergunta que nenhum deles faz. Uma linha por execução, `ON DELETE CASCADE` a partir
tanto da execução quanto da organização, lida apenas pela visualização de detalhes.

**O registro acontece em `app/agents/manifest.py`, não no service.** O
modelo com o qual o agente é construído é envolvido (`RecordingModel`, um `WrapperModel` —
a mesma forma que `MeteredModel` usa para contabilizar o gasto de um subagente), de modo que o que é
escrito é `ModelRequestParameters` tal como o provedor o recebeu: depois de todo
hook `prepare`, depois que a busca de ferramentas escondeu o que esconde, depois que a ferramenta de saída
foi acrescentada. O service persiste o que o invólucro coletou e não decide
nada sobre o seu conteúdo.

**Um anexo na transcrição é lido através da execução, não através de quem
o enviou.**

`GET /files/{id}` tem escopo em `ChatFile.user_id`, que é o escopo certo para o
compositor de chat e o errado para uma revisão de execução. Ler uma execução é direito
da organização, e não de quem a iniciou, de modo que os cartões de anexo na
transcrição de um colega eram renderizados e toda prévia respondia 404.

`GET /runs/{run_id}/files/{file_id}` autoriza como a transcrição autoriza —
organização, depois `runs:view` — e então admite o arquivo apenas onde o seu
`message_id` referencia um turno da própria conversa da execução. Esse é o alcance que a
transcrição já concede, e nada mais amplo.

Ambas as rotas servem os bytes através de `_chat_file_bytes.py`, de modo que o que um navegador pode
*exibir* não depende de qual delas autorizou a leitura.

**A escrita é protegida *e* aninhada.** Ela é executada a partir de um bloco `finally`, de modo que
uma exceção levantada ao registrar uma execução que falhou substituiria a falha por
si mesma. Engoli-la não é suficiente por si só: um flush que falha deixa a sessão
inutilizável, de modo que a própria escrita terminal da execução seria perdida para um registro que ninguém pediu.
Ela executa dentro de `begin_nested()` pelo mesmo motivo que
`TranscriptService._attach` executa — um SAVEPOINT é o que torna "esta escrita pode falhar
sem dano" verdadeiro, em vez de aspiracional.

## Uma recusa que referencia um campo { #a-refusal-that-names-a-field }

Toda recusa sai num único envelope, `{"error": {"code", "message", "details"}}`,
e uma recusa sobre um *campo* o informa numa única forma:

```json
{"details": {"fields": [{"field": "spec.name", "message": "String should have at most 128 characters"}]}}
```

`fieldProblems` em `frontend/src/lib/api-error.ts` lê isso e nada mais,
que é o que permite a um formulário marcar o campo ofensor em vez de mostrar uma frase
para a qual o leitor precisa varrer a página novamente. `app/core/field_errors.py` é o único
lugar em que ela é construída, e tem três pontos de entrada. Dois deles leem o Pydantic, e
**quem você é como chamador decide o que o primeiro elemento de `loc` significa**:

| | Para | `loc` começa com |
|---|---|---|
| `request_field_problems` | `validation_exception_handler`, todo `RequestValidationError` | de onde o valor veio (`body`, `query`, …), o que é descartado |
| `field_problems(…, root=…)` | um service validando um documento que o schema de uma rota não consegue — um override de ingestão por upload, um YAML de spec editado à mão, o blob de configuração de uma capacidade | um campo desse documento, relatado abaixo de `root` |
| `refused_field(field, message, **context)` | uma regra que um service enuncia em prosa, e não num modelo — um endpoint carregando uma senha, um bot do Mattermost perdendo o seu servidor, um documento YAML que nunca foi analisado | — ela responde com o `BadRequestError` para o chamador levantar |

`refused_field` referencia a frase uma vez, porque a `message` do envelope e a
do campo são a mesma frase; quem levanta e precisa de outro status constrói os mesmos
`details` com `field_details`. Dezoito locais de chamada respondiam
`details={"field": "<name>"}` em vez disso, no singular, com a frase no
envelope, e nenhum formulário jamais leu isso — o mesmo defeito numa terceira forma
([#891](https://github.com/vstorm-co/agenticos/issues/891)). Uma quarta grafia
era `details={"<field>": <value>}`, em que a chave era o nome do campo e o
valor era o que quem chamava tinha acabado de enviar: `model_profile.py` respondia a um id de modelo
recusado com o id, num corpo e na linha de log ao lado dele
([#898](https://github.com/vstorm-co/agenticos/issues/898)).

Decidir pela string em vez disso leria mal uma spec cuja chave proibida de nível superior
se chama literalmente `body`, que é uma forma servindo para duas — o
erro que o módulo existe para encerrar.

Mais duas propriedades vale conhecer antes de acrescentar um local de chamada. Ele lê `loc`
e `msg` apenas, de modo que o valor rejeitado não pode voltar ao lado do campo que ele quebrou,
que é por que esses locais de chamada lhe entregam `exc.errors()` sem filtro. E `root` é
como o formulário de quem chama chama o documento inteiro, de modo que todo caminho é relativo a ele:
isso dá a um `model_validator(mode="after")` um ponto onde atuar — ele relata
`loc: ()`, porque a regra que ele quebrou é sobre dois campos de uma vez — e faz
os pontos de entrada concordarem, um override recusado no upload referenciando exatamente o que o 422
referencia quando o mesmo par chega como as configurações da própria coleção.

Entregar o próprio `exc.errors()` do Pydantic em vez disso foi
[#882](https://github.com/vstorm-co/agenticos/issues/882) — uma segunda forma,
carregando `input`, `ctx` e `url`, que nada no frontend lia.

**Uma recusa agregada carrega ambas as metades.**

`validate_spec` relata todo problema numa spec de uma vez, e a maioria deles são referências
quebradas sem nenhum campo para marcar. Portanto, ela responde `details.problems` — uma linha para cada,
que o Builder (construtor) lista — e `details.fields` para o subconjunto que referencia um.

Quando um clique pode limpar alguns deles, ela também responde `details.fixes`, uma lista de códigos:
`use_state_workspace` move o workspace para o backend `state` armazenado, que não precisa de
nenhuma conexão de sandbox, e `stop_sharing_unbound` remove de `share_with_delegates`
o que o agente não pode compartilhar. O Builder oferece um botão para cada código que conhece e
ignora o restante. Uma correção salva o rascunho e o valida novamente; ela nunca publica.

A configuração de uma capacidade é a única parte de uma spec renderizada como formulário gerado,
de modo que as suas recusas referenciam o campo: `capabilities.knowledge.config.default_top_k`, com
`specialists.researcher.` na frente disso para uma capacidade configurada dentro de um
delegado, porque o Builder renderiza um formulário por especialista.

Manter apenas a frase era a outra metade de #882. Salvar um rascunho não
valida um schema de configuração de forma alguma, de modo que a validação de publicação é o único lugar em que uma
configuração digitada errada jamais é recusada.

**Dois tipos de recusa deliberadamente não referenciam nenhum campo**, e a linha entre eles
e o restante é o que impede que a forma única signifique duas coisas novamente:

- **Uma recusa sobre um valor que nenhum chamador enviou.** O nome de um arquivo remoto é escolhido por
  quem quer que possa deixar um arquivo na pasta sincronizada, e ambas as verificações em
  `app/services/rag/remote_names.py` executam dentro de uma sincronização em segundo plano, em que o
  leitor é um log, e não um formulário. O mesmo para uma fonte do Google Drive lida de volta
  sem a sua credencial: a linha está armazenada, e o
  `validate_config` do conector, derivado do seu `CONFIG_MODEL`, é o que a recusa na
  rota.
- **Um conflito.** `AlreadyExistsError` relata um fato sobre uma linha que já
  existe, não sobre a forma do que foi enviado — e qual dos próprios campos de um formulário
  produziu o valor ocupado é algo que só o formulário sabe, já que o
  handle de um agente é derivado de um nome que ninguém digitou como handle. Isso é
  reivindicado pelo `identifiedBy` de `submitFailure` no cliente, de modo que um 409 carrega o
  valor ocupado e nenhum campo.

## Arquivos-chave { #key-files }

- Ponto de entrada: `app/main.py`
- Configuração: `app/core/config.py`
- Dependências: `app/api/deps.py`
- Utilitários de autenticação: `app/core/security.py`
- Handlers de exceção: `app/api/exception_handlers.py`
- Recusas em nível de campo: `app/core/field_errors.py`

## Autenticação e autorização { #authentication-authorization }

### Métodos de autenticação { #authentication-methods }

O projeto suporta dois métodos de autenticação, ambos sempre disponíveis:

1. **JWT (JSON Web Tokens)** -- Usado pelo frontend e por clientes de API.
   - O login via `POST /api/v1/auth/login` retorna `access_token` + `refresh_token`.
   - Tokens de acesso expiram após `ACCESS_TOKEN_EXPIRE_MINUTES` (padrão 30 min).
   - Tokens de atualização expiram após `REFRESH_TOKEN_EXPIRE_MINUTES` (padrão 7 dias).
   - O frontend armazena tokens como cookies HTTP-only.
   - A autenticação WebSocket passa o JWT como parâmetro de consulta (`?token=<jwt>`) ou cookie.

2. **Chave de API** -- Usada para acesso servidor-servidor e programático.
   - Passada via cabeçalho `X-API-Key` (configurável via `API_KEY_HEADER`).
   - Uma única chave compartilhada definida via variável de ambiente `API_KEY`.
   - Usa comparação em tempo constante (`secrets.compare_digest`) para evitar ataques de temporização.

### Onde uma sessão nova termina { #where-a-fresh-session-lands }

Três portas estabelecem uma sessão por três rotas — o formulário de senha, o retorno
OAuth e um link mágico — e exatamente uma delas decide onde o visitante
termina: `postSignInDestination` em `frontend/src/lib/auth-landing.ts`, que
honra um link profundo apenas quando ele é um caminho da mesma origem e responde o painel
caso contrário. Três respostas em três lugares é desvio, e o desvio foi real
duas vezes: no eixo de papéis, em que o destino se bifurcava por papel, e no eixo de
provedor, em que a ida e volta OAuth perdia `?returnTo=`.

O que difere por porta é apenas como o caminho *viaja*:

| Porta | Como o caminho chega ao destino |
|---|---|
| Formulário de senha | ele nunca saiu da aba — lido direto de `?returnTo=` |
| Retorno OAuth | `sessionStorage`, o que é permitido porque a ida e volta começa e termina na mesma aba nesta origem |
| Link mágico | uma reivindicação assinada no token, porque o link é seguido a partir de um e-mail — outra aba, muitas vezes outra aplicação, em que `sessionStorage` está vazio por construção |

O caminho do link mágico é recusado na **requisição**, em vez de filtrado no destino: `MagicLinkRequest.return_to` aceita um caminho nesta implantação e
nada com um esquema, uma segunda barra inicial, uma barra invertida ou um caractere de controle,
de modo que um token que pudesse ser feito para deter uma string arbitrária nunca
existe. O destino o julga novamente de qualquer forma — uma verificação que executa uma vez, no
servidor, sobre um valor que depois passa por um e-mail, é uma verificação em que o cliente
não pode confiar que tenha acontecido.

`POST /auth/magic-link/verify` portanto responde com `MagicLinkToken` — o
par de tokens mais `return_to`, não aplicado. O seu próprio schema, em vez de um campo
anulável em `Token`, porque as outras três respostas de token não têm caminho de retorno para
carregar e um campo que é sempre nulo na maioria delas é um que um cliente aprende a
ignorar.

### Autorização { #authorization }

Não há coluna de papel no usuário nem dependência de rota baseada em papel. O que um
membro pode fazer dentro de uma organização é uma permissão do catálogo em
`app/core/permissions.py`, e quais linhas ele pode tocar é resolvido por linha —
veja [Permissões](permissions.md) para o modelo inteiro.

Duas dependências, e apenas duas:

| Alias | Significa |
|---|---|
| `CurrentUser` | qualquer usuário autenticado |
| `CurrentAppAdmin` | o superadministrador da implantação (`users.is_app_admin`), para `/admin/*` e as rotas em massa `/rag` |

Tudo o mais passa por um de:

```python
# A permission, on a collection route.
@router.post("/agents", dependencies=[Depends(require(Perm.AGENTS_EDIT))])
async def create_agent(...): ...

# A permission on one row, resolved in the service.
if not await resolve_access(db, ctx, agent, Perm.AGENTS_EDIT, resource_type=AGENT):
    raise AuthorizationError(...)

# A permission decided by a parameter, resolved in the service: scope=org
# demands runs:view, scope=own only a signed-in caller. See Permissions,
# "Where the gates go".
return await service.usage(ctx, scope=scope, ...)
```

!!! note "`require(...)` não pertence a uma rota por recurso"

    Uma trava de papel não consegue ver as concessões numa linha, de modo que ele recusaria um Viewer (leitor)
    que detém uma concessão explícita de `edit` antes que `resolve_access` jamais ampliasse o seu
    acesso. A mesma forma se aplica quando um *parâmetro* decide a questão —
    `GET /stats/usage?scope=own` precisa ser acessível por um membro comum, de modo que a sua
    trava vive no service. `tests/api/test_platform_routes.py` impõe
    tudo isso.

!!! note "Uma preferência pessoal não carrega nenhuma trava"

    Uma linha com escopo em `(user_id, organization_id)` que apenas o seu proprietário lê e
    escreve não é dado da organização, de modo que nenhuma permissão a protege e não há rota que
    alcance a linha de outra pessoa. `GET`/`PUT`/`DELETE /me/dashboard-layout` (o
    arranjo salvo do painel) e a sua prateleira `/presets` abaixo dele (os arranjos nomeados
    entre os quais uma pessoa alterna) são o padrão: `CurrentUser` +
    `ActiveOrg`, toda consulta filtrada em **ambos** os ids. A chave composta é toda a
    fronteira do tenant (organização) — um layout ou preset salvo numa organização é
    invisível em outra *mesmo para o seu proprietário*, o que uma verificação por usuário sozinha deixaria
    passar, de modo que `tests/integration/test_dashboard_layout.py` e
    `tests/integration/test_dashboard_preset.py` cobrem exatamente isso. Não há
    rota de *aplicar um preset*: aplicar um é o `PUT` do cliente das
    entradas do preset como arranjo ativo, de modo que o painel mantém um único caminho de escrita e
    uma única validação para o que ele renderiza.

    Uma colocação também pode carregar `options` — a própria janela do cartão (`period`),
    apresentação (`style`) e estreitamento (`agent_id`, `user_id`). **Uma
    opção armazenada é uma requisição, nunca uma autorização**: ela chega a `GET /stats/usage`
    como parâmetro de consulta e é recusada ali se quem chama não pode ler o que ela
    pede, do mesmo modo que se ele tivesse digitado a URL. Estreitar para um colega é
    ler as linhas de outra pessoa, de modo que é `scope=org` e está atrás de `runs:view`;
    `scope=own` com um `user_id` é um 422, em vez de uma reinterpretação silenciosa.
    Na escrita, o estilo e a janela são validados contra os conjuntos fechados que o
    registro do frontend declara (`tests/test_dashboard_registry.py` mantém os dois
    espelhos iguais); na leitura, as opções voltam literalmente, porque um agente que
    desde então foi excluído não deve derrubar um arranjo inteiro consigo.

`UserRole`, `User.has_role()`, `RoleChecker`, `CurrentAdmin` e
`CurrentSuperuser` eram o modelo do template e desapareceram, junto com a
coluna `users.role`, que desapareceu com a consolidação (squash) para `0001_baseline`. Eles eram uma terceira resposta a uma pergunta
que já tinha duas.

### Proteção contra IDOR { #idor-protection }

Dois predicados, e eles não são intercambiáveis. **A organização é o que
limita uma leitura; o usuário é o que a estreita ainda mais.**

- Endpoints de conversa passam `organization_id=active_org.id`. Sem isso, uma
  conversa é procurada apenas pela chave primária, e qualquer chamador conectado que
  conhece um UUID lê — ou acrescenta a — uma conversa em outro tenant.
- Eles também passam `user_id=current_user.id`, o que restringe uma linha ao seu proprietário
  ou a alguém com quem ela foi compartilhada. A verificação de tenant sozinha não é suficiente: sem
  isso, todo membro de uma organização pode ler e acrescentar à conversa de todo outro
  membro.
- **Um compartilhamento carrega a escrita apenas em `edit`.** Ler e escrever são duas
  perguntas — `_may_read` e `_may_write` — e um compartilhamento costumava responder a ambas
  qualquer que fosse o nível que ele detinha, de modo que os dois níveis que a caixa de diálogo de compartilhamento oferece significavam a
  mesma coisa: uma conversa compartilhada para *visualizar* podia ser renomeada, arquivada,
  excluída, ou receber um turno `role: "assistant"` que todos leem em `/chat`
  e que o modelo recebe de volta como suas próprias palavras. O nível é enunciado a quem quer que
  o conceda, portanto é o nível que é imposto (#931).
- Em `transcript`, esse único argumento faz dois trabalhos — ele autoriza, *e*
  enriquece cada mensagem com a própria avaliação de quem chama. Essa sobrecarga é o motivo pelo qual a sua
  metade autorizadora ficou ausente por tanto tempo: a rota o passava, o argumento
  estava claramente ali na revisão, e ele estava fazendo o outro trabalho.
- Downloads de arquivos verificam `chat_file.user_id == current_user.id`, e anexar um
  arquivo a uma mensagem carrega o mesmo proprietário no `WHERE`: um turno que referencia
  o id de arquivo de outro usuário — ou um arquivo já numa mensagem — é recusado, nunca
  aplicado silenciosamente.

`ConversationService` torna a distinção impossível de omitir: `organization_id`
é uma palavra-chave `UUID` **obrigatória** em toda leitura e escrita de uma conversa. Ele
costumava ter padrão `None`, `None` significava sem escopo, e uma omissão é
indistinguível de uma intenção — duas rotas que servem membros comuns simplesmente
o deixavam de fora, e qualquer usuário conectado podia ler e acrescentar a qualquer conversa na
implantação.

### Um favorito pertence ao leitor, não ao fio { #a-favourite-belongs-to-the-reader-not-to-the-thread }

`conversation_favourites` é uma linha por `(user_id, conversation_id)` e não um
booleano em `conversations`, porque uma conversa pode ser compartilhada e um fio de canal
tem participantes, em vez de um proprietário: uma coluna deixaria a estrela de uma pessoa
decidir onde o fio fica para todos que podem vê-lo.

Quatro consequências que vale conhecer:

- **`POST`/`DELETE /conversations/{id}/favourite` são autorizados como uma *leitura*.**
  Uma estrela diz onde um fio fica na própria barra lateral de quem marca e não muda
  nada sobre o fio, de modo que alguém com quem uma conversa foi compartilhada pode marcá-la
  exatamente como o seu proprietário pode. `for_write` ali recusaria o leitor para quem o
  recurso existe. Ambas as rotas carregam `Auth` pelo mesmo motivo que toda outra
  leitura de uma carrega: sem um contexto, `_may_read_trigger_log` responde falso, e
  um log de execução de gatilho que quem chama pode abrir através de `runs:view` seria um que ele
  não poderia marcar (#1254).
- **`is_favourite` é de quem chama, e é carimbado em `get_conversation`** —
  a única leitura pela qual toda leitura com escopo de leitor passa, em vez de em cada rota.
  Ele alcançava duas respostas de oito enquanto cada rota precisava lembrar, de modo que um
  `GET` ou um PATCH dizia a alguém que tinha marcado um fio que ele não tinha
  (#1254). Uma leitura sem leitor — a listagem de administração, o caminho de execução resolvendo um
  fio — não pede as estrelas de ninguém e não paga nenhuma consulta para dizer isso, e uma leitura que
  apenas *autoriza* o desliga explicitamente com `include_favourite=False`. Essas
  são as leituras cujo resultado é descartado ou não é uma conversa:
  `GET /conversations/{id}/messages`, que resolve o fio uma vez, através de
  `transcript`, tanto para a página quanto para o seu custo; as três rotas de workspace; todo turno
  de um chat existente, através de `agent._resolve_in_org`; e as escritas —
  `add_message`, `delete_conversation` e `set_favourite`, que sobrescreve a
  própria flag. Ligado por padrão é o que impede uma rota que *de fato* serializa uma
  conversa de esquecer; desligado é um ato deliberado no local de chamada.
- **Marcar é idempotente sob contenção**, porque a inserção é
  `ON CONFLICT DO NOTHING`, em vez de uma leitura seguida de uma inserção. Dois
  POSTs sobrepostos para o mesmo par ambos viram nenhuma linha e o segundo violou
  a chave primária; o cliente também serializa a sua própria estrela pendente por
  conversa, de modo que um clique duplo não pode ter o DELETE respondido antes do
  POST que ele seguiu.
- **A faixa é um `ORDER BY`, não um agrupamento da página.** A barra lateral é
  paginada, de modo que um favorito classificado na página dois por recência ficaria sob cinquenta
  fios que não são um. Dentro de cada faixa, a classificação escolhida ainda se aplica, e
  a visualização arquivada não é dividida em faixas de forma alguma: uma estrela sobrevive ao arquivamento, mas uma faixa
  dentro do arquivo seria um segundo lugar para procurar o que o arquivamento acabou de
  mover.

**Não há mais nenhuma forma de ler uma conversa entre tenants.** A sentinela
que costumava enunciar isso (`UNSCOPED`) tinha exatamente um chamador,
`/admin/conversations/{id}`, e ambos desapareceram com o navegador de conversas de toda a implantação
— Atividade responde "o que aconteceu" com o custo, o modelo, o rastro
e o que o modelo recebeu ao lado dele, que é a pergunta para a qual aquela tela estava
sendo usada. O que resta dele é `GET /admin/conversations?user_id=`: os fios de uma
conta nomeada, listados para a gaveta de usuário da administração e nunca lidos.

### O que a gaveta de usuário da administração pede { #what-the-admin-user-drawer-asks-for }

`GET /admin/users/{id}/detail` é a sua própria rota, em vez de campos em
`GET /admin/users/{id}`, porque ela é uma **visualização** montada a partir de três tabelas —
vínculos, sessões e a linha do usuário — e um usuário é lido numa dúzia de lugares
que não precisam de nada disso.

Ela existe porque a gaveta não respondia a nenhuma das perguntas que um administrador que abre uma
linha realmente tem: ela mostrava o id, o e-mail já na tabela, o nome de
exibição e uma data de entrada (#942). O que ela responde agora é onde esta pessoa tem
acesso e com qual autoridade, quando ela esteve aqui pela última vez, e se algo
dela ainda está conectado. `last_seen_at` é **nulo, em vez de ausente**, para
uma conta que nunca entrou, porque "criada e nunca usada" e
"dormente desde março" são decisões diferentes.

A rota inteira é `CurrentAppAdmin`: todo campo nela é sobre outra pessoa.

Para permissões completas em nível de endpoint, veja `docs/permissions.md`.

## Processamento de arquivos no chat { #file-processing-in-chat }

Quando um usuário faz upload de um arquivo na interface de chat, o seguinte pipeline é executado:

```
Upload (POST /files/upload)
  -> Validate (MIME type + size)
  -> Classify (image / pdf / docx / text)
  -> Parse (extract text content)
  -> Store (save to media/{user_id}/)
  -> Record (create ChatFile in DB)
  -> Link (attach to message when sent)
```

### Tipos de arquivo suportados { #supported-file-types }

| Categoria | Extensões | Processamento |
|----------|-----------|------------|
| Imagens | JPEG, PNG, WebP, GIF | Armazenadas como estão, enviadas ao LLM como binário para visão |
| PDF | .pdf | Texto extraído via analisador configurado |
| Documentos | .docx | Texto extraído via python-docx |
| Texto | .txt, .md | UTF-8 decodificado diretamente |

### Seleção do analisador { #parser-selection }
Um anexo de chat é lido pelo leitor que a sua organização escolheu, a menos que a
spec do agente indique outro: os leitores embutidos, uma conexão de analisador de documentos
(Docling Serve, um modelo de visão ou um servidor Markdown) ou nenhum. Uma conexão lê
num job em segundo plano, e o turno aguarda por ela. Uma coleção de conhecimento escolhe
o seu analisador na sua própria configuração de ingestão. Veja
[Quem lê um anexo](file-processing.md#who-reads-an-attachment).

### Armazenamento { #storage }

Os arquivos são salvos em `media/{user_id}/` via `FileStorageService`. O modelo `ChatFile`
armazena `storage_path`, `filename`, `mime_type`, `size`, `file_type`
e `parsed_content` (texto extraído). Apenas o proprietário do arquivo pode acessar os seus arquivos.

### Limites de tamanho { #size-limits }

Há dois, porque há duas superfícies. `MAX_UPLOAD_SIZE_MB` (padrão
100 MiB) é o teto de documentos da base de conhecimento; `CHAT_MAX_UPLOAD_SIZE_MB` (padrão
100 MiB) é o que pode ser anexado no chat. Eles são configurações separadas, em vez de
uma, porque um documento é dividido em trechos e lido de volta através da recuperação, enquanto um
anexo a um agente sem workspace é colado inteiro no prompt — o
mesmo tamanho falha de forma diferente em cada um. `GET /api/v1/health` publica ambos.

## Sistema RAG { #rag-system }

### Visão geral da arquitetura { #architecture-overview }

O sistema RAG (Retrieval Augmented Generation) fornece uma base de conhecimento que
o agente de IA pode buscar durante conversas. Ele é composto por:

```
Documents -> Parse -> Chunk -> Embed -> Vector Store
                                            |
User Query -> Embed -> Search -> Rerank? -> Results -> Agent Prompt
```

### Princípio-chave: o RAG é global { #key-principle-rag-is-global }

**As coleções são compartilhadas entre TODOS os usuários.** Não há isolamento de documentos
por usuário. Isso significa:

- Qualquer usuário autenticado pode **buscar** em qualquer coleção.
- Apenas **administradores** podem criar/excluir coleções, fazer upload de documentos, configurar fontes de
  sincronização e visualizar logs de sincronização.
- A base de conhecimento serve como um recurso compartilhado de toda a organização.

### Componentes { #components }

| Componente | Arquivo | Finalidade |
|-----------|------|---------|
| `DocumentProcessor` | `rag/documents.py` | Analisa arquivos em texto (PDF, DOCX, TXT, imagens) |
| `IngestionService` | `rag/ingestion.py` | Orquestra analisar -> dividir em trechos -> incorporar -> armazenar |
| `RetrievalService` | `rag/retrieval.py` | Trata consultas de busca com filtragem e pontuação |
| `EmbeddingService` | `rag/embeddings.py` | Gera embeddings via provedor configurado |
| `BaseVectorStore` | `rag/vectorstore.py` | Interface abstrata para operações de banco de dados vetorial |
| `PgVectorStore` | `rag/vectorstore.py` | Implementação pgvector (PostgreSQL) |

### Pipeline de ingestão { #ingestion-pipeline }

Documentos podem ser ingeridos via:

1. **CLI** -- `uv run agenticos cmd rag-ingest <path>`
2. **API** -- `POST /api/v1/rag/collections/{name}/ingest` (apenas administrador, upload de arquivo)
3. **Fontes de sincronização** -- Conectores configurados (Google Drive, S3, sites) que puxam
   documentos num agendamento ou sob demanda, e removem o que a sua fonte já não
   detém.

Cada documento ingerido é:
- Analisado em texto (analisador escolhido por coleção, substituível por upload)
- Dividido em trechos (`chunk_size` / `chunk_overlap`, também por coleção)
- Incorporado via provedor de embedding configurado
- Armazenado no banco de dados vetorial
- Acompanhado em SQL via modelo `RAGDocument` com status (`processing`, `done`, `error`)

### Modos de sincronização { #sync-modes }

| Modo | Comportamento |
|------|----------|
| `full` | Substituir todos os documentos (reingerir tudo) |
| `new_only` | Acrescentar novos arquivos, reingerir arquivos cujo hash de conteúdo mudou, pular inalterados |
| `update_only` | Apenas reingerir arquivos alterados, pular novos arquivos inteiramente |

### Conectores de sincronização { #sync-connectors }

Fontes remotas de documentos usam conectores plugáveis em
`app/services/rag/connectors/`. Cada conector implementa `BaseSyncConnector`
com `list_files()` e `_fetch()`, declara um `SECRET_KIND` que referencia o segredo do cofre
que o autentica, e declara um `CONFIG_MODEL` — um modelo Pydantic
que diz como encontrar os documentos, publicado para o assistente como JSON Schema.
`download_file()` é
concreto e decide onde um arquivo pode ser gravado. Veja `docs/patterns.md` para como
acrescentar um, e `docs/howto/add-sync-connector.md` para um exemplo trabalhado.

## Recapitulação { #recap }

- **Rotas → services → repositories.** Uma rota nunca importa um repository.
- Um repository usa `db.flush()` e `db.refresh()`, **nunca** `db.commit()`. A
  sessão da requisição faz commit uma vez, antes de a resposta ser escrita.
- O caminho de execução do agente é a principal exceção sancionada: ele faz commit antes da chamada de
  modelo e novamente no `finally` terminal. `MLService._record_failure` é a outra,
  e pelo motivo espelhado — um registro de uso de uma *recusa* precisa sobreviver ao
  rollback que essa recusa causa.
- Duas exceções sancionadas. O caminho de execução do agente faz commit antes da chamada de modelo e
  novamente no `finally` terminal; `SessionService.detect_refresh_reuse` faz commit
  da sessão que acabou de revogar e da entrada que registra por quê, porque quem o chama
  levanta um 401 imediatamente depois e o rollback desfaria ambos.
- Um webhook cujo grafo responde às suas entregas faz commit da admissão em
  `WorkflowExposureService._answer`, de modo que a execução pode começar enquanto a requisição aguarda
  o seu passo Respond to webhook.
- Trabalho em segundo plano que precisa acontecer é um **job enfileirado na
  transação da requisição** (`enqueue`); trabalho de melhor esforço que lê uma linha que esta requisição escreveu
  é entregue com **`spawn_after_commit`**, nunca `spawn`.
- Um domínio enxuto (thin) é um módulo; um denso (thick) é um subpacote com uma fachada, e nada
  fora dele importa os seus submódulos.


Efeitos de telefonia também precisam de uma fronteira durável: `telephony.runtime.dial`, admissão de entrada, transferência e desligamento fazem commit da sua intenção antes de E/S do provedor. Aceitação desconhecida mantém essa intenção para retornos assinados e limpeza, nunca rediscação automática. A admissão de mídia faz commit da sua reivindicação de uso único antes de abrir a sessão do modelo.
