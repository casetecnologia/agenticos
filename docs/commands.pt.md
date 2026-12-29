---
source_sha: "af33ebf1a1e5"
---

# Comandos { #commands }

Este projeto fornece comandos por meio de duas interfaces: alvos **Make** para fluxos de trabalho (workflows) comuns
e uma **CLI do projeto** para controle refinado.

## Comandos Make { #make-commands }

Execute-os a partir do diretório raiz do projeto.

### Início rápido { #quick-start }

| Comando | Descrição |
|---------|-------------|
| `make quickstart` | Iniciar Docker, executar migrações, criar usuário administrador. **Não** instala dependências — `make install` primeiro |
| `make install` | Todo o caminho de configuração: `backend/.env` a partir do exemplo, se não houver nenhum, dependências do backend com uv, `frontend/node_modules` com bun, e os hooks pre-commit. Tudo isso, porque `make check` precisa de tudo isso — `db-check` lê o arquivo env, e eslint, prettier, tsc, vitest e next vivem apenas em `node_modules`. Ambos são por checkout, portanto isso é devido em cada clone; um `.env` existente nunca é sobrescrito |

### Desenvolvimento { #development }

| Comando | Descrição |
|---------|-------------|
| `make run` | Iniciar servidor de desenvolvimento com recarga automática |
| `make run-prod` | Iniciar servidor de produção (0.0.0.0:8000) |
| `make routes` | Mostrar todas as rotas de API registradas |
| `make test` | Suíte do backend mais a barreira de 100% na camada de plataforma. Executa entre processos worker (`-n auto --maxprocesses 4`); `pytest-cov` combina seus dados, portanto a barreira fica inalterada |
| `make test-cov` | Executar testes com relatório de cobertura (HTML + terminal). Executa entre processos worker como `make test` |
| `make test-agent-frameworks` | Os contratos com Pydantic AI, seu grafo, Harness e Skills sozinhos: Code Mode e seus checkpoints, barreiras de proteção (guardrails) e revisores, Skills, delegação aninhada. Sem banco de dados, abaixo de um minuto. `.github/workflows/agent-frameworks.yml` o executa contra a tupla fixada no lockfile e a mais nova que o lockfile permite; veja [Atualizações de dependências](branching.md#dependency-updates) |
| `make format` | Formatar código automaticamente — ruff no backend, prettier no frontend |
| `make lint` | Cada verificação estática: ruff, ruff format, ty, vulture, deptry, eslint, prettier, tsc, os scripts de guarda (backtick, i18n, rotas, comentários de banner), a verificação de dependências do knip e codespell sobre toda a árvore |
| `make lint-backend` / `make lint-frontend` | Uma metade do acima. A CI os executa em dois trabalhos diferentes, portanto qualquer um pode ser executado por conta própria |
| `make dead-code` | Funções e métodos não usados — vulture com confiança mais baixa que a barreira `lint`, mais o relatório completo do knip no frontend. Um relatório para ler, não uma barreira: em uma base de código orientada por registro, ele vem com falsos positivos (um comando de CLI, um hook de capacidade (capability)), portanto leia cada um antes de excluir. O mesmo papel que `dependency-freshness` desempenha para dependências. Sua única metade inequívoca — um pacote em `package.json` que nada importa — barra em `lint-frontend` em vez disso (`bun run lint:deps`), porque uma dependência que sobreviveu não usada por meses é o que o motivou |
| `make lint-spelling` | codespell sobre cada arquivo rastreado. O hook pre-commit lê apenas os arquivos que um commit toca, portanto um erro ortográfico que entra com seu arquivo espera ali para recusar o commit não relacionado de outra pessoa |
| `make lint-precommit` | yamlfmt, zizmor e os básicos `pre-commit-hooks` sobre cada arquivo rastreado. Mesmo motivo que `lint-spelling` — esses hooks são por arquivo, portanto um aumento de `rev:` que traz uma nova regra quebra a árvore sem nada notar. `SKIP` descarta os hooks que `lint-backend`/`lint-frontend`/`lint-spelling` já barram, portanto ele nem dobra seu tempo nem deixa um corretor reescrever um arquivo no meio da verificação |
| `make build-frontend` | `next build`. Verifica tipos da árvore de rotas e falha em um componente de servidor que não pode renderizar — o que nem tsc nem vitest veem |
| `make desktop-dev` / `make desktop-build` | Abrir, ou empacotar, o shell desktop — uma janela Tauri ao redor de um console que você referencia por endereço. Precisa de Rust e da webview da plataforma; `docs/desktop.md` tem o resto |
| `make desktop-check` | `bun test` sobre o pet, então rustfmt, clippy com avisos negados e os testes Rust do shell. Não em `lint` ou `check`, porque a CI ainda não tem toolchain Rust |
| `make audit` | Auditar o conjunto de dependências fixado no lockfile quanto a vulnerabilidades conhecidas. Precisa da rede — uma requisição por distribuição fixada — portanto sua última linha diz em qual de quatro estados terminou, em vez de deixar uma execução vermelha ambígua. Veja abaixo |
| `make sandbox-token` | Gerar o próprio `SANDBOXD_TOKEN` do serviço sandbox em `backend/.env`, uma vez. `make dev` o executa para você; ele nunca regenera, porque um novo token deixa órfãos todos os workspaces mantidos pelo serviço. O formulário de conexão oferece armazenar o mesmo valor no cofre (vault), para que não tenha de ser colado em lugar nenhum |
| `make seed-skills-lab` | Construir a organização do laboratório Skills em uma stack em execução, para clicar pela melhoria de skill (habilidade): uma skill, `returns-policy`, que vários agentes compartilham, suas perguntas de teste e chats avaliados. Fala com a stack por HTTP, portanto cria apenas o que está faltando e uma segunda execução mantém o que as pessoas mudaram. O login do proprietário e a chave do provedor vêm de `SKILLS_LAB_EMAIL`, `SKILLS_LAB_PASSWORD` e `SKILLS_LAB_OPENROUTER_KEY`; `SKILLS_LAB_URL` referencia a stack. `PROBE=v1`, `broad`, `narrow` ou `gift` mede uma redação da skill em uma organização própria, e `DROP_PROBES=1` exclui essas organizações |
| `make clean` | Remover arquivos de cache (__pycache__, .pytest_cache, etc.) |

### Antes de um pull request { #before-a-pull-request }

!!! success "`make check` é todo trabalho de CI, exceto `e2e`"

    A igualdade é mantida, e não afirmada, e
    `backend/tests/test_ci_parity.py` é o que a mantém verdadeira. Ela divergiu quatro
    vezes.

`.github/workflows/ci.yml` chama esses mesmos alvos Make, em vez de repetir
seus comandos, portanto um trabalho de barreira que ganha uma etapa que `check` não executa falha no
teste de paridade — assim como o inverso.

```bash
make check   # lint, test, db-check, test-frontend-cov, build-frontend, docs-build, audit
```

Cerca de cinco minutos, serial, em um cache aquecido. O que ele deliberadamente deixa de fora:

| Não em `check` | Por quê, e o que executar em vez disso |
|---|---|
| `e2e` | Precisa de um banco de dados migrado, uma organização semeada e um backend em execução: `make dev && make platform-bootstrap && make test-e2e` |
| A compilação de imagem, publicação e varredura Trivy | `.github/workflows/images.yml` os executa em um push para `main` e em uma tag `v*`, e publica no GHCR |
| `make test-migrations` | A CI cicla a cadeia contra um `test_db` descartável. Em um laptop, `alembic downgrade base` aponta para o que quer que `backend/.env` diga, que geralmente é o banco de dados com seu próprio trabalho nele — `uv run pytest tests/test_migrations.py` faz a mesma pergunta contra um banco de dados próprio, e `make test` já o executa |

!!! warning "Uma lacuna que nenhum comando pode fechar"

    O trabalho `test` da CI tem um Postgres ao lado, portanto `tests/integration/` executa ali;
    localmente, ele se ignora quando nada responde em 5432. `make check` diz isso no
    final quando isso acontece — execute `make docker-db` primeiro se a mudança estiver
    em qualquer lugar perto do banco de dados.

### O que um `make audit` vermelho significa { #what-a-red-make-audit-means }

`make audit` exporta para o que o lockfile resolve — que é o que uma implantação
instala — e o entrega a `pip-audit`, que pergunta ao feed de vulnerabilidades sobre
cada uma das 254 distribuições fixadas por vez. `pip-audit` por conta própria não pode dizer
qual de duas coisas muito diferentes deu errado: ele sai com 1, quer tenha encontrado um
aviso ou morrido em um `ReadTimeout` acessando um, e `Security Scan` é uma
verificação obrigatória, portanto uma resposta lenta de 254 bloqueia uma mesclagem enquanto se lê
exatamente como um achado real até alguém abrir o log
([#855](https://github.com/vstorm-co/agenticos/issues/855)).

`scripts/audit_dependencies.py` fica entre os dois e **termina cada execução em
uma linha**:

```
AUDIT: CLEAN — no known advisories against 254 locked dependencies
AUDIT: VULNERABLE — 6 known advisories in 1 of 254 locked dependencies
AUDIT: NETWORK — unreachable (ReadTimeout) after 3 attempts; no audit was performed
AUDIT: FAILED — pip-audit reached no verdict in 3 attempts and did not say why; no audit was performed
```

| Estado | Significa | O que fazer |
|---|---|---|
| `CLEAN` | Cada dependência fixada foi auditada, nenhuma tem um aviso conhecido | Nada |
| `VULNERABLE` | Uma dependência fixada tem um aviso conhecido. IDs, versões corrigidas e apelidos CVE são impressos acima do veredito | Atualize-a |
| `NETWORK` | Nenhuma auditoria aconteceu, e a causa foi reconhecivelmente a rede | Execute novamente |
| `FAILED` | Nenhuma auditoria aconteceu, e a causa não foi reconhecida. A própria saída do pip-audit está em stderr | Leia essa saída |

**Uma linha, não um código de saída, porque o make não pode carregar um.** O GNU Make transforma qualquer
receita falha em seu próprio exit 2, portanto `make audit` retorna 2 tanto para `VULNERABLE`
quanto para `NETWORK` e não há formato de alvo que mude isso. Qualquer coisa lendo o
resultado por meio desta interface — o trabalho `Security Scan` incluído — lê a linha:
`make audit | tail -1`, ou `make audit 2>&1 | grep '^AUDIT:'`. Dentro de um trabalho GitHub,
a mesma linha é anexada a `$GITHUB_STEP_SUMMARY`, portanto a página de resumo da execução diz
qual estado era sem ninguém abrir o log.

Invocado diretamente, `scripts/audit_dependencies.py` o carrega: `0` para `CLEAN`,
`1` para `VULNERABLE`, `75` (`EX_TEMPFAIL`) para `NETWORK` e `FAILED` igualmente — uma
auditoria que não aconteceu nunca é relatada verde, porque um conjunto de dependências não auditado
chamado limpo é o mesmo defeito voltado para o outro lado.

**Cada execução incompleta é repetida, independentemente do que tenha dito.**

`AUDIT_ATTEMPTS` (padrão 3) com um recuo de 5s/10s, e `AUDIT_TIMEOUT` (padrão 30s)
como o tempo limite de socket por requisição, elevado dos próprios 15 do pip-audit.

Corresponder uma frase na saída decide apenas se o veredito se lê `NETWORK` ou
`FAILED` — nunca se tentar novamente. Os dois enganos não são simétricos: executar novamente
uma falha determinística custa segundos e a mesma resposta, enquanto *não* executar novamente uma
transitória é o vermelho falso em uma verificação obrigatória que esse mecanismo existe para evitar.

Portanto, uma falha formulada em palavras que a lista não contém ainda recebe suas novas tentativas. Ela apenas
recebe um nome mais vago.

Dois vocabulários estão nessa lista, porque dois programas têm acesso à rede: `uv`,
buscando o próprio `pip-audit` em um cache de ferramenta frio, e então `pip-audit`, buscando os
avisos.

### Banco de dados { #database }

| Comando | Descrição |
|---------|-------------|
| `make db-init` | Iniciar PostgreSQL + criar migração inicial + aplicar |
| `make db-migrate` | Criar nova migração (pede mensagem) |
| `make db-upgrade` | Aplicar migrações pendentes |
| `make db-check` | `alembic check` — falhar se uma mudança de modelo não tiver migração. Não destrutivo (nunca faz downgrade), portanto, ao contrário de `test-migrations`, executa dentro de `make check`; precisa de um banco de dados atualizado (na última migração), e ignora em vez de falhar quando nenhum responde em 5432. As tabelas `rag_<collection>` por coleção do armazenamento vetorial são excluídas da comparação, já que nada as modela ou migra — `rag_documents`, que é uma tabela de modelo, não é |
| `make db-downgrade` | Reverter última migração |
| `make db-current` | Mostrar revisão atual de migração |
| `make db-history` | Mostrar histórico completo de migração |

### Usuários { #users }

| Comando | Descrição |
|---------|-------------|
| `make create-admin` | Criar usuário administrador (interativo) |
| `make user-create` | Criar novo usuário (interativo) |
| `make user-list` | Listar todos os usuários |

### Trabalhos em segundo plano { #background-jobs }

O worker executa como um contêiner na stack de desenvolvimento e começa com `make dev`:

- **`worker`** — `python -m app.worker`, da imagem backend. Ele reivindica trabalhos
  da tabela `background_jobs`, executa o pool de ingestão em processos filhos,
  e dispara os agendamentos da implantação.

Tipos de trabalho são declarados em `app/worker/jobs.py`, seus tratadores ficam em
`app/worker/tasks/` e são vinculados em `app/worker/handlers.py`, e os
agendamentos estão em `app/worker/schedules.py`. Observe, tente novamente, cancele e retome na
página **Admin → Sistema → Tarefas em segundo plano** do console, como proprietário da implantação.

### Docker (desenvolvimento) { #docker-development }

| Comando | Descrição |
|---------|-------------|
| `make docker-up` | Iniciar todos os serviços backend |
| `make docker-down` | Parar todos os serviços |
| `make docker-logs` | Seguir logs do backend |
| `make docker-build` | Construir imagens backend |
| `make docker-shell` | Abrir shell no contêiner do aplicativo |
| `make docker-frontend` | Iniciar o console (atrás do perfil `console` em um clone) |
| `make docker-frontend-down` | Parar frontend |
| `make docker-frontend-logs` | Seguir logs do frontend |
| `make docker-frontend-build` | Construir imagem frontend |
| `make docker-db` | Iniciar apenas PostgreSQL |
| `make docker-db-stop` | Parar PostgreSQL |
| `make docker-redis` | Iniciar apenas Redis |
| `make docker-redis-stop` | Parar Redis |

### Docker (produção com Traefik) { #docker-production-with-traefik }

| Comando | Descrição |
|---------|-------------|
| `make docker-prod` | Iniciar stack de produção |
| `make docker-prod-down` | Parar stack de produção |
| `make docker-prod-logs` | Seguir logs de produção |

### Vercel (implantação frontend) { #vercel-frontend-deployment }

| Comando | Descrição |
|---------|-------------|
| `make vercel-deploy` | Implantar frontend na Vercel |

---

## CLI do projeto { #project-cli }

Todos os comandos da CLI do projeto são invocados via:

```bash
cd backend
uv run agenticos <group> <command> [options]
```

### Comandos de servidor { #server-commands }

```bash
uv run agenticos server run              # Start dev server
uv run agenticos server run --reload     # With hot reload
uv run agenticos server run --port 9000  # Custom port
uv run agenticos server routes           # Show all registered routes
```

`--reload` executa o recarregador do uvicorn sob um supervisor nosso
(`backend/cli/reload_supervisor.py`), porque o do uvicorn é um observador de arquivos e
nada mais: quando o kernel encerra o worker — um encerramento por falta de memória é a
forma realista — ele nem o coleta nem o substitui, portanto o recarregador continua
observando enquanto nenhuma porta está escutando. Sob o supervisor, um worker encerrado por um
sinal é substituído em cerca de cinco segundos, e um que saiu por conta própria
ainda espera a edição que o corrige, que é para o que `--reload` serve.

Ele também substitui um worker que está **travado** — vivo, mas com um loop de eventos que
parou de girar, que não tem código de saída e, portanto, parece saudável para todo outro caminho de recuperação.

O worker relata seu loop por meio do hook `callback_notify` do uvicorn uma vez por segundo,
e um worker que permanece silencioso por quinze segundos, confirmado em duas sondagens consecutivas, é encerrado e
substituído. Cerca de vinte e cinco segundos entre o deadlock e voltar a servir.

Duas sondagens, e não uma, porque `docker pause` e um laptop despertando do sono param
o supervisor, bem como o worker, e a primeira sondagem depois lê uma batida obsoleta
que não diz nada.

Isso é **vivacidade e não prontidão**, de propósito: a batida é um retorno de chamada de temporizador,
e não uma requisição, portanto um banco de dados lento não pode fazer um servidor saudável parecer travado.

| | |
|---|---|
| `EVENT_LOOP_WEDGED_AFTER` | Segundos de silêncio antes de um worker ser substituído. Padrão `15`; `0` ou abaixo desliga a verificação |

Desligue-o enquanto depura. Um ponto de interrupção bloqueia o loop de eventos e nenhuma verificação pode distinguir isso de um deadlock, portanto um worker parado em um é substituído sob você.

A mesma variável é lida pelo próprio worker, que observa seu próprio loop de eventos
e encerra seu próprio processo — é isso que cobre as stacks de desenvolvimento e produção,
onde não há supervisor lendo uma batida de fora. Um número, portanto
desligar a verificação para um ponto de interrupção desliga ambos os juízes.
[Configuração](configuration.md#a-worker-whose-event-loop-has-stopped-turning)
tem o quadro inteiro.

`server run` também seleciona a implementação `websockets-sansio` em ambos os modos.
O `auto` do uvicorn escolhe a legada, que falha o handshake contra
websockets >=14 com um HTTP 500 — e o chat do painel é um WebSocket.


### Comandos de banco de dados { #database-commands }

```bash
uv run agenticos db init                  # Run all migrations
uv run agenticos db migrate -m "message"  # Create new migration
uv run agenticos db upgrade               # Apply pending migrations
uv run agenticos db upgrade --revision e3f  # Upgrade to specific revision
uv run agenticos db downgrade             # Rollback last migration
uv run agenticos db downgrade --revision base  # Rollback to start
uv run agenticos db current               # Show current revision
uv run agenticos db history               # Show migration history
```

### Comandos de usuário { #user-commands }

```bash
# Create user (interactive prompts for email/password)
uv run agenticos user create

# Create user non-interactively
uv run agenticos user create --email user@example.com --password secret

# Also grant app-admin, which administers the whole deployment
uv run agenticos user create --email admin@example.com --password secret --superuser

# The same thing, as a shortcut
uv run agenticos user create-admin --email admin@example.com --password secret

# List all users
uv run agenticos user list
```

**Não há `--role` nem `set-role`.** A autoridade de um usuário dentro de uma
organização é uma linha de vínculo mais o [catálogo de permissões](reference/permissions.md), concedida a partir de Users & Roles (Usuários e Papéis) na interface — a
coluna `users.role` foi descartada antes de a cadeia de migração ser comprimida. O único privilégio que este grupo
pode entregar é o global, e `--superuser` é ele. Para concedê-lo ou revogá-lo
depois:

```bash
uv run agenticos cmd create-app-admin user@example.com
uv run agenticos cmd create-app-admin user@example.com --revoke
```

### Comandos personalizados { #custom-commands }

Comandos personalizados são descobertos automaticamente a partir de `app/commands/`. Execute-os via:

```bash
uv run agenticos cmd <command-name> [options]
```

`uv run agenticos cmd --help` lista tudo o que a implantação em execução tem.

### Configuração e diagnósticos { #setup-and-diagnostics }

```bash
# An organization, an owner, a model profile and a published agent. Idempotent.
# --org names the organization bootstrap sets up. An account that already
# exists gets one by that name, even if it runs another; its personal
# organization is left alone. Without --org, it is the one the owner lands in.
# A deployment's default organization still opens first at sign-in.
uv run agenticos cmd bootstrap \
    --email owner@example.com --password secret \
    --org "Acme" --provider anthropic --api-key sk-ant-...

# Without a key the agent is created but cannot run
uv run agenticos cmd bootstrap --org "Acme"

# Can this deployment actually run an agent? Database, vault, a usable model,
# and every registered sandbox connection - probed one by one, credential
# included, because `/healthz` is unauthenticated and answers for a service
# holding the wrong token. Then whether background work runs: no worker heard
# from in two minutes, a minute schedule that has not fired for five intervals,
# or a kind of job paused by its circuit breaker fails it.
uv run agenticos cmd doctor

# The same, plus a second sheet: one row per control of a security profile,
# naming the setting that satisfies it or the one that does not. `--` marks a
# control that is genuinely the operator's - volume encryption - which is named
# rather than quietly passed and does not fail the command. Exits non-zero on any
# unmet control, so a client's own CI can gate on it. Evidence, not a
# certification: the HIPAA profile answers §164.312 and nothing else.
uv run agenticos cmd doctor --profile hipaa

# Find published agents that lend a skill their publisher could not reach. The
# publish-time check on skill_ids only guards new publishes; this is the offline
# half, naming versions frozen before it that still hand a private skill to a run.
# It sweeps every version a run can load, not only the current one: each named
# environment's pinned version, each version a non-terminal run (running, or parked
# awaiting approval) still reloads, and each delegate a spec pins - the last only as
# deep as max_depth lets a run reach, so a grandchild past the ceiling is not flagged.
# Report-only - a spec is exported into a client's own git, so unbinding is a person's
# call. Exits non-zero when it finds one, so a cron can gate on it.
uv run agenticos cmd audit-skill-bindings

# Judge again, from the runs they kept, the agents of finished skill checks that an
# older rule judged: one kept before families of criteria shows no families, and
# one kept before "too few questions" existed says its run could not grade every
# answer. It also counts the judge's gradings in a skill session's attempt that
# counted only its check's answers. No model is asked, and a decided check keeps its
# decision. With no --check it sweeps every such check and attempt; repeat --check
# to name some.
# Tracks the stored verdict version, so current incomplete results are not swept
# repeatedly. Only finished attempts are recounted. Missing original access is
# reported as skipped rather than as a successful rejudgement.
uv run agenticos cmd skill-checks-rejudge
uv run agenticos cmd skill-checks-rejudge --check <check-id>

# Recompute the app-admin audit trail's tamper-evidence hash chain and report any
# break. Each entry links to the previous one's hash, so editing, reordering,
# inserting or interior-deleting a row diverges every hash after it; a per-org
# checkpoint catches the newest entries or a whole chain being dropped, which the
# hash walk cannot see. With no --org it checks every chain, including the
# deployment-wide one. Detection, not prevention - a Postgres superuser can drop the
# checkpoint's guard and delete both entries and checkpoint - so a clean run is
# evidence, not proof. Exits non-zero when any chain fails, so a cron can gate on it.
uv run agenticos cmd audit-verify
uv run agenticos cmd audit-verify --org <org-id>

# Print the configuration a data-protection review of this deployment asks for:
# the settings that decide what leaves, every provider and endpoint an agent can
# reach, the credentials held by purpose, the collections and who embeds them,
# the servers on your own network, the MCP servers, sync sources and channel
# bots, where runs are traced and how much content a span carries, how much of
# each store a retention period would reach, and the files under MEDIA_DIR no row
# points at any more. Configuration and counts only - no message text, no
# document, no secret value and no hint of one, so the output is attachable as it
# stands. --older-than is the retention period under consideration, in days.
uv run agenticos cmd data-protection-report
uv run agenticos cmd data-protection-report --older-than 90

# Re-wrap every stored secret under the current master key - the staged rotation
# docs/secrets.md describes. Configure the old and new key side by side in
# VAULT_MASTER_KEYS first; --dry-run fully unseals every stored envelope without
# writing, so failures surface before anything moves. Exits non-zero when any row
# could not move, so a script cannot drop the old key on a partial rotation.
uv run agenticos cmd vault-rotate --dry-run
uv run agenticos cmd vault-rotate

# Install the bundled skills (refund-policy, code-review, incident-report, artifact-pages),
# and refresh copies nobody edited to this release's version. An edited copy is left
# alone unless --replace; --dry-run prints the plan for each skill.
uv run agenticos cmd seed-skills
uv run agenticos cmd seed-skills --org <org-id> --dry-run
uv run agenticos cmd seed-skills --replace

# Sample data for development
uv run agenticos cmd seed --count 10 --clear
```

### Convidar uma equipe e fazer os links saírem { #inviting-a-team-and-getting-the-links-out }

```bash
# Invitations for several addresses at once, printed as `address  link`.
uv run agenticos cmd invite-members <org-id> ada@example.com grace@example.com

# One role for the batch; `member` unless you say otherwise.
uv run agenticos cmd invite-members <org-id> ada@example.com --role admin

# Whose authority they are created under. Defaults to the organization's first
# owner, and a role gate needs a role to weigh the offered one against.
uv run agenticos cmd invite-members <org-id> ada@example.com --as owner@example.com
```

Isto existe por causa das duas metades de um convite. **Nada é enviado por e-mail em uma
implantação sem `SMTP_*`**, e o token de aceitação é retornado uma vez e armazenado
em nenhum lugar a que uma segunda leitura possa ter acesso — portanto o link tem de ser impresso para ser repassado de
forma alguma. O comando diz qual das duas coisas aconteceu, e um endereço recusado (já
um membro, já convidado) é relatado e ignorado, em vez de custar o resto.

Ele passa pelo mesmo serviço que a interface, portanto o teto de papel, o limite de assentos
e as verificações de duplicidade se aplicam exatamente como se aplicam a alguém clicando no botão
— incluindo que ninguém entrega um papel que o seu próprio não supera estritamente.

`make platform-bootstrap BOOTSTRAP_API_KEY=sk-...` envolve `bootstrap` com as
migrações de que precisa. Execute `doctor` primeiro quando algo funciona localmente e não em um
ambiente novo — é mais rápido que ler logs.

### Medir saída de ferramenta reenviada { #measuring-re-sent-tool-output }

```bash
# How much of one organization's model input is tool output sent again, per agent.
# Sizes, counts and estimates only - never a result's or a request's content.
uv run agenticos cmd tool-output-report --org <org-id> --from 2026-11-01 --to 2026-11-22

# The same figures as JSON, with eval and Builder test runs counted too.
uv run agenticos cmd tool-output-report --org <org-id> --from 2026-11-01 --to 2026-11-22 \
  --include-eval --include-tests --json
```

Um resultado de ferramenta fica no histórico de uma execução, portanto cada requisição posterior ao modelo o envia novamente. O relatório mede cada resultado como o modelo o recebeu, após `tool_output_limits`, e o conta uma vez para cada requisição após aquela que o chamou, retirado do manifesto da execução. Ele divide os números por agente e por como o agente vincula `tool_output_limits` e `compaction`. Ele também projeta o que substituir resultados acima de 10.000 caracteres por um marcador curto após dois envios completos economizaria.

Os números são uma estimativa, e o relatório diz isso. Tokens são caracteres divididos por quatro, e onde uma ferramenta executou várias vezes em uma execução, as posições de seus resultados são calculadas em média. Uma execução é deixada de fora da estimativa quando não tem manifesto, não tem conversa para registrar resultados de ferramenta, ou esperou uma aprovação ou uma pergunta.

Uma execução de acompanhamento pode carregar resultados de execuções anteriores da mesma conversa, e o relatório os mostra separados, como um limite superior. Um delegado nunca adiciona ao seu pai, e trabalho da plataforma não é contado sob o agente que o iniciou. Ele marca agentes com qualquer compactação, porque seu número é superestimado.

O relatório também precifica a projeção com cache de prompt, a partir das leituras e escritas de cache que cada requisição registrou e do preço de catálogo do modelo que respondeu. Ele compara duas regras, cada uma em 10.000 e em 30.000 caracteres:

- `in_run` empacota um resultado dentro de sua execução após dois envios completos. A requisição que primeiro o empacota escreve o cache novamente a partir do resultado em diante.
- `cold_turns` empacota resultados de turnos anteriores da conversa, e apenas aqueles antes de uma lacuna entre turnos mais longa que uma hora, a retenção de cache que `pack` assume quando um provedor não documenta nenhuma. Execuções não registram seu provedor, portanto, para um que mantém seu cache por menos, como os cinco minutos da Anthropic, mais lacunas seriam frias e esta projeção é um limite inferior. Ela superestima apenas para um modelo cujas configurações pedem uma retenção mais longa que uma hora.

Uma economia negativa significa que empacotar teria custado mais do que economizou. Saída, e as chamadas extras de `read_tool_result` que um modelo pode fazer após empacotar, não são precificadas.

### Colocar uma implantação no ar { #getting-a-deployment-up }

```bash
# Docker, one downloaded compose file, four questions, and a running agent.
curl -fsSL https://raw.githubusercontent.com/vstorm-co/agenticos/main/scripts/quickstart.sh | bash
# Only report what this machine is missing.
./scripts/quickstart.sh --check
# Print every command it would run, run none of them.
./scripts/quickstart.sh --dry-run
# Unattended.
./scripts/quickstart.sh --yes --provider anthropic --api-key sk-ant-... --org Acme
```

Ele é um invólucro ao redor de `docker compose up` nas imagens publicadas (`make dev` em
um clone), `agenticos cmd bootstrap` e `agenticos cmd mcp-registry-sync` —
nada que ele faz é indisponível manualmente, e Docker é a única coisa de que precisa.

### O espelho do registro MCP { #the-mcp-registry-mirror }

```bash
# Fill or refresh `mcp_registry_servers` from the bundled snapshot.
uv run agenticos cmd mcp-registry-sync

# Or from the live registry, which is how the mirror moves between deploys.
uv run agenticos cmd mcp-registry-sync --fetch

# Keep rows the registry no longer lists, rather than pruning them.
uv run agenticos cmd mcp-registry-sync --no-prune
```

**`make platform-bootstrap` já o carrega**, a partir do snapshot empacotado, portanto uma
configuração de primeira vez não precisa de nada disso. Ele é ignorado quando a tabela já contém
linhas: uma nova execução de bootstrap não deve gastar segundos reescrevendo cinco mil
linhas inalteradas, e atualizar o espelho é trabalho deste comando, e não do
bootstrap.

Execute-o manualmente em uma implantação que antecede a tabela, ou para pegar um snapshot mais novo.
A sincronização é idempotente: uma segunda execução carimba `synced_at` e muda
nada mais, a menos que o registro tenha mudado.

Podar é o que remove um servidor retirado da lista. Sem isso, o espelho apenas cresce e um
endpoint morto fica oferecível para sempre, portanto está ligado por padrão e indexado por `synced_at`, e não em uma diferença de cinco mil ids.

### Bots de canal { #channel-bots }

Veja [Canais](channels.md) para o que cada plataforma suporta.

Cada comando aqui age para **uma organização**, porque um bot de canal pertence
a uma. `--org <id>` a referencia, e uma implantação com exatamente uma organização
não precisa de flag. Uma implantação com várias recusa, em vez de escolher, e as lista
com seus ids — adivinhar agiria nos bots de outra pessoa.

```bash
# Register a bot
uv run agenticos cmd channel-add-bot \
    --platform telegram --name "Support" --token <token> --mode jwt_linked

# Mattermost is self-hosted, so its bot carries its own server's address.
# --webhook-secret is the token Mattermost shows when the outgoing webhook is
# created; omit it to use the event stream and expose nothing.
uv run agenticos cmd channel-add-bot \
    --platform mattermost --name "Support" --token <token> \
    --api-base-url https://mattermost.acme.internal \
    --webhook-secret <token-from-mattermost>

# WhatsApp: --token is the permanent access token and --webhook-secret is the
# Meta app secret. You choose the verify token; paste it, with the callback URL
# the bot shows, into the Meta app.
uv run agenticos cmd channel-add-bot \
    --platform whatsapp --name "Support" --token <access-token> \
    --whatsapp-phone-number-id <id> --whatsapp-account-id <id> \
    --whatsapp-verify-token <verify-token> --webhook-secret <app-secret>

# Feishu (cn) or Lark (intl). WebSocket prompts for the App Secret.
# --feishu-transport webhook also asks for the Encrypt Key and Verification Token.
uv run agenticos cmd channel-add-bot \
    --platform feishu --name "Support" --feishu-region cn --feishu-transport websocket \
    --feishu-app-id cli_example --feishu-tenant-key TENANT_KEY
uv run agenticos cmd channel-feishu-check --bot-id UUID

uv run agenticos cmd channel-list-bots
uv run agenticos cmd channel-list-bots --platform telegram

# Send a test message through it - the cheapest proof the token and the
# address are right. --chat-id is a Telegram chat id or a Mattermost channel id.
uv run agenticos cmd channel-test-message --bot-id <uuid> --chat-id <chat> --text "ping"

# Check whether Meta allows a WhatsApp bot to send, without sending.
uv run agenticos cmd channel-whatsapp-health --bot-id <uuid>

# Webhook delivery, or delete the webhook to fall back to polling. Telegram is
# the only platform with an API for this; for Slack and Mattermost the command
# prints the URL to paste into their own settings.
uv run agenticos cmd channel-webhook-register --bot-id <uuid>
uv run agenticos cmd channel-webhook-delete --bot-id <uuid>
```

Para um bot webhook Feishu / Lark, `channel-webhook-register` imprime a URL HTTPS
para ambas as assinaturas. Defina-as ou remova-as no console do desenvolvedor e publique
a mudança. `channel-webhook-delete` não pode removê-las. Nenhum comando muda
o modo de conexão. Para um bot WebSocket, use `channel-feishu-check` em vez disso.

Para WhatsApp, um envio de teste bem-sucedido significa que a Meta aceitou a requisição.
Verifique o dispositivo do destinatário quanto à entrega. Se um webhook de status assinado relatar
`failed`, procure os códigos numéricos no evento de log `whatsapp_status_failed`.
Use `channel-whatsapp-health` para verificar o número de telefone, a Conta WhatsApp Business,
o portfólio empresarial e o aplicativo com o token do bot. Ler este relatório
exige a permissão `whatsapp_business_management` da Meta. Um relatório saudável
ainda deixa restrições específicas do destinatário para verificar.

Registrar um bot a partir da CLI é a única forma em uma implantação sem navegador
apontado para ela, que é o que um servidor Mattermost atrás de uma VPN geralmente é.

Modos de acesso são `open`, `whitelist`, `jwt_linked` e `group_only`; `jwt_linked`
responde apenas a contas de chat vinculadas a um membro, em um canal tanto quanto em uma mensagem direta. Uma menção executa como o *remetente*, nunca como o bot, e uma identidade não vinculada
é recusada, em vez de executar sem papel — veja
[Canais](channels.md#what-every-channel-shares).

### Comandos RAG { #rag-commands }

Todos os comandos RAG são comandos personalizados invocados via `cmd`:

#### Ingestão de documentos { #document-ingestion }

A coleção padrão é `default`. Um nome cuja tabela vetorial os modelos já
declaram — `documents`, que prefixado é a tabela de rastreamento de ingestão — é recusado
com um 400, em vez de apelidado para ela; veja
[Processamento de arquivos](file-processing.md#vector-storage).

```bash
# Ingest a single file into the default collection
uv run agenticos cmd rag-ingest ./docs/guide.pdf

# Ingest a directory
uv run agenticos cmd rag-ingest ./docs/

# Ingest recursively into a specific collection
uv run agenticos cmd rag-ingest ./docs/ --collection knowledge --recursive

# Ingest with sync mode
uv run agenticos cmd rag-ingest ./docs/ --sync-mode new_only
uv run agenticos cmd rag-ingest ./docs/ --sync-mode update_only

# Skip replacing existing documents
uv run agenticos cmd rag-ingest ./docs/ --no-replace
```

#### Busca { #search }

```bash
# Search the default collection
uv run agenticos cmd rag-search "what is fastapi"

# Search a specific collection
uv run agenticos cmd rag-search "deployment guide" --collection docs

# Get more results
uv run agenticos cmd rag-search "deployment" --top-k 10
```

#### Gerenciamento de coleções { #collection-management }

```bash
# List all collections with stats
uv run agenticos cmd rag-collections

# Show overall RAG system statistics
uv run agenticos cmd rag-stats

# Drop a collection (with confirmation)
uv run agenticos cmd rag-drop my_collection

# Drop without confirmation
uv run agenticos cmd rag-drop my_collection --yes

# Clear one of several knowledge bases that share the name
uv run agenticos cmd rag-drop docs --knowledge-base <knowledge-base-id> --yes
```

`rag-drop` limpa a base de conhecimento que tem o nome, da forma que a exclusão do console
faz, e um worker remove a tabela vetorial e os arquivos armazenados após o comando
confirmar. Um nome que várias bases de conhecimento detêm — possivelmente em organizações diferentes
- é recusado, com seus ids, até `--knowledge-base` indicar uma; a
tabela então fica para as outras. Ao contrário da exclusão do console, ele também remove a tabela de um último
detentor que contém trechos que nenhuma base contém.

#### Sincronização do Google Drive { #google-drive-sync }

```bash
# Sync from Google Drive root
uv run agenticos cmd rag-sync-gdrive --collection docs

# Sync from a specific folder
uv run agenticos cmd rag-sync-gdrive --collection docs --folder-id abc123
```

#### Sincronização S3/MinIO { #s3minio-sync }

```bash
# Sync from S3 bucket root
uv run agenticos cmd rag-sync-s3 --collection docs

# Sync from a specific prefix (folder)
uv run agenticos cmd rag-sync-s3 --collection docs --prefix documents/

# Sync from a specific bucket
uv run agenticos cmd rag-sync-s3 --collection docs --bucket my-bucket
```


#### Gerenciamento de fontes de sincronização { #sync-source-management }

```bash
# List configured sync sources
uv run agenticos cmd rag-sources

# Add a new sync source. `--org` is required and the collection has to be one
# that organization already holds: a sync *writes into* the collection it names,
# so a source pointing at a name nobody owns fails later in a worker, and one
# pointing at another tenant's is an injection rather than a read. The source
# records that organization base; when several of its bases hold the name, name
# one with `--knowledge-base <id>`.
uv run agenticos cmd rag-source-add \
    --name "My Drive" \
    --type gdrive \
    --org 0c8f2b1e-... \
    --collection docs \
    --config '{"folder_id": "abc123"}' \
    --sync-mode new_only \
    --schedule 60

# Remove a sync source
uv run agenticos cmd rag-source-remove <source-id>
uv run agenticos cmd rag-source-remove <source-id> --yes  # Skip confirmation

# Trigger sync for a specific source
uv run agenticos cmd rag-source-sync <source-id>

# Trigger sync for all active sources
uv run agenticos cmd rag-source-sync --all
```

`rag-source-sync` **espera as sincronizações que inicia**, até uma hora, e diz isso
enquanto o faz. A sincronização em si executa em uma tarefa em segundo plano, e o processo do comando
termina quando sua corrotina retorna — portanto um comando que apenas disparava e
saía estava cancelando o trabalho que acabara de relatar como iniciado. Pela API,
essa tarefa pertence a um worker de longa duração e nada tem de esperar por ela.

## Adicionar comandos personalizados { #adding-custom-commands }

Comandos são descobertos automaticamente a partir de `app/commands/`. Crie um novo arquivo:

```python
# app/commands/my_command.py
import click
from app.commands import command, success, error

@command("my-command", help="Description of what this does")
@click.option("--name", "-n", required=True, help="Name parameter")
def my_command(name: str):
    """Your command logic here."""
    success(f"Done: {name}")
```

Execute-o:

```bash
uv run agenticos cmd my-command --name test
```

Para mais detalhes, veja `docs/adding_features.md`.

## Atualizar o Architect { #refreshing-the-architect }

Após atualizar, inspecione as instruções instaladas do Architect e seu guia do AgenticOS, então atualize cópias que ninguém editou:

```bash
uv run agenticos cmd refresh-assistant --dry-run
uv run agenticos cmd refresh-assistant --org <org-id>
uv run agenticos cmd refresh-assistant --org <org-id> --replace-edited
```

Omita `--org` para processar cada organização. O relatório distingue `current`, `update`, `edited` e `untracked`; `--dry-run` não escreve nada. Cópias `edited` e `untracked` são ignoradas, a menos que `--replace-edited` substitua explicitamente mudanças da organização.

Mudanças de instruções criam e publicam uma nova versão do agente, preservando histórico publicado, modelo, orçamento, capacidades, skills e configurações do assistente. Se outros campos de rascunho diferirem da versão publicada, toda a atualização é bloqueada até essas mudanças serem publicadas ou descartadas; a flag de substituição não contorna essa verificação. Um assistente que nunca foi publicado recebe instruções de rascunho atualizadas e ainda precisa de um modelo e publicação no Builder. Assistentes ausentes e arquivados são ignorados. Um guia ausente ou desanexado é relatado sem mudar vínculos de skill.

O guia é uma skill compartilhada comum: atualizar seu conteúdo e recursos incrementa sua versão e afeta cada agente usando essa cópia. Guias editados recebem a mesma proteção que instruções editadas. Cópias existentes com proveniência desconhecida permanecem não rastreadas; a atualização reconhece apenas instruções exatas anteriormente distribuídas pelo AgenticOS. Uma atualização de implantação não sobrescreve automaticamente um Architect instalado: execute este comando para adotar o novo modelo.

Execuções em massa relatam organizações sem proprietário como ignoradas e continuam com as organizações restantes. Uma execução direcionada `--org` falha explicitamente se essa organização não tiver proprietário.

## Mover vínculos MCP para perguntar antes de escritas { #moving-mcp-bindings-to-ask-before-writes }

Um vínculo MCP armazenado antes da versão 16 da especificação (spec) mantém a aprovação com que foi salvo, e
um vínculo definido para **Executar livremente** ainda executa as ferramentas de escrita de seu servidor sem perguntar.
Este comando move esses vínculos para perguntar antes de escritas:

```bash
uv run agenticos cmd mcp-approvals --dry-run
uv run agenticos cmd mcp-approvals --org <org-id>
uv run agenticos cmd mcp-approvals --published-before 2026-12-01 --skip-agent <agent-id>
```

Nada muda até ele executar, e `--dry-run` não escreve nada. Sem `--dry-run`, ele
primeiro mostra o que mudaria, então pergunta, informando quantos agentes e versões
mudam, quais rotinas (routines) começam a esperar aprovação, e que isso não é desfeito
automaticamente. `--yes` ignora a pergunta, para um script. Omita `--org` para processar cada
organização. Agentes cuja versão, rascunho ou rotinas afetadas mudam após a
prévia são ignorados. Execute o comando novamente para revisá-los.

Um vínculo é atualizado quando é definido para `none` e uma de suas ferramentas permitidas então perguntaria:
uma ferramenta que o servidor não marca somente leitura e que não tem aprovação própria. Um
vínculo cujas ferramentas do servidor não são conhecidas também é atualizado. Um vínculo que não permite nenhuma ferramenta,
ou apenas as somente leitura, fica como está, e o vínculo da plataforma já pergunta antes de
escritas.

Um agente publicado recebe uma nova versão, anotada "MCP bindings ask before writes (operator
command)", da forma que uma edição no Builder é publicada. Seu rascunho recebe a mesma
mudança e mantém suas outras edições inacabadas. Um agente que nunca foi publicado tem
seu rascunho mudado. Ambientes que seguem publicações passam para a nova versão; um
ambiente fixado fica em sua versão até alguém promovê-lo. Agentes privados de outros membros
também são mudados.

Cada nova versão e mudança de rascunho é feita como o
primeiro proprietário da organização, que pode ter acesso a cada agente, portanto a versão e sua
entrada de auditoria `agent.published` o registram como o publicador; em uma organização sem
proprietário, é feita como o próprio proprietário do agente. A nota da versão diz que o comando do operador
a fez.

O relatório lista cada agente com os vínculos que foram atualizados, as rotinas ativas que
começam a esperar aprovação, os ambientes fixados e quantos agentes privados foram
mudados. Cada agente muda por conta própria, portanto um agente cuja publicação de spec recusa é
relatado como ignorado, com o motivo, e os outros ainda são atualizados.

Apenas rotinas que executam a nova versão são nomeadas: uma fixada a uma versão, ou em um
ambiente fixado, continua executando a antiga. Uma rotina cujas fontes foram revisadas
para até seu proprietário revisá-las novamente, porque a revisão cobre a aprovação de cada vínculo;
o relatório e a pergunta informam essas separadamente. Um agente arquivado é nomeado
e mantido intacto, já que publicar o restauraria: restaure-o, então execute o comando
novamente. Nomes armazenados são impressos com qualquer caractere de controle escrito por extenso.

Para manter intactas as escolhas feitas após a atualização, `--published-before` mantém versões
publicadas, e rascunhos salvos, nessa data ou depois dela (UTC). Uma data não pode distinguir um
**Executar livremente** deliberado de um vínculo antigo publicado novamente inalterado, portanto indique
esses agentes com `--skip-agent`, que pode ser repetido.

Cada organização recebe uma entrada de auditoria, `mcp.bindings_ask_before_writes`, com as
contagens e o motivo `operator command` e nenhum ator. Ela não referencia nenhum agente, servidor ou
ferramenta.
