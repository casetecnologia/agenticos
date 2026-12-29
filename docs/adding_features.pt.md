---
source_sha: "abac9cb95a88"
---

# Acrescentando um recurso { #adding-a-feature }

Quatro formas de mudança, e cada uma tem um exemplo trabalhado em algum outro lugar. Esta página
é o mapa: o que uma mudança dessa forma precisa tocar, e onde a versão longa
vive.

## Acrescentando um novo endpoint de API { #adding-a-new-api-endpoint }

!!! abstract "Um guia prático, nos Guias"

    [Adicionar um endpoint de API](howto/add-api-endpoint.md) é o exemplo
    trabalhado — schema, modelo, repository, service, dependência, rota, roteador,
    migração, testes. Deliberadamente não há uma segunda cópia dele aqui: duas
    cópias escritas para o mesmo leitor são duas cópias que discordam.

A forma que ele ensina, num parágrafo: um **schema** por operação
(`*Create`/`*Update`/`*Read`/`*List`), um **modelo** em `Base, TimestampMixin`
com um `__repr__`, um **repository** de funções sem estado usando
`flush()`/`refresh()` e nunca `commit()`, um **service** que detém apenas a
sessão e levanta exceções de domínio, uma **dependência** `Annotated` em
`api/deps.py`, e uma **rota** que retorna `-> Any` com `response_model` fazendo a
serialização.

## Acrescentando um comando personalizado de CLI { #adding-a-custom-cli-command }

Comandos são autodescobertos a partir de `app/commands/`.

```python
# app/commands/my_command.py
import click

from app.commands import command, success


@command("my-command", help="What this does")
@click.option("--name", "-n", required=True, help="Whose name")
def my_command(name: str) -> None:
    """One line, because `--help` prints it."""
    success(f"Done: {name}")
```

`success`, `error`, `warning` e `info` são os auxiliares de saída — um comando diz
o que aconteceu através deles, em vez de através de `print`, de modo que todo comando na
CLI lê da mesma forma. Execute-o com:

```bash
uv run agenticos cmd my-command --name test
```

!!! note "Um novo comando precisa de uma linha em `docs/commands.md`"

    Essa página é a referência que um operador lê; um comando ausente dela é um
    comando que ninguém encontra.

## Acrescentando uma ferramenta que o agente pode chamar { #adding-a-tool-the-agent-can-call }

Não há um único módulo de agente no qual pendurar um `@agent.tool`. Agentes aqui são dados,
montados por execução a partir das capacidades que a sua spec referencia, de modo que uma nova ferramenta chega como
parte de uma **capacidade**:

- Uma nova → [Adicionar uma capacidade](howto/add-capability.md).
- Mais uma ferramenta numa capacidade que já existe →
  [Acrescentando uma ferramenta a uma capacidade existente](howto/add-capability.md#adding-a-tool-to-an-existing-capability).
- Uma API de terceiros que já publica um servidor MCP → nenhum código, veja
  [MCP](mcp.md).

!!! danger "Uma ferramenta que o registro não declara não pode ser protegida nem renomeada"

    A lista em `@register(tools=...)` é aquilo em que a aprovação por ferramenta e a renomeação
    por agente se apoiam. Uma ferramenta não declarada ainda executa — ela apenas executa sem proteção, que
    é a falha que vale evitar.

O que é lançado hoje está no [catálogo de capacidades](reference/capabilities.md).

## Acrescentando uma migração de banco de dados { #adding-a-database-migration }

!!! warning "`make db-check` pula a si mesmo quando nenhum banco de dados está escutando"

    `alembic check` precisa de um, de modo que o alvo imprime um aviso e **sai com 0**
    sem um banco de dados em `CHECK_DB_PORT` — uma mudança de modelo sem migração então
    passa no `make check` local. O job **`test`** do CI tem um Postgres ao lado dele e, portanto,
    não pula, que é onde esse erro é realmente pego. Execute
    `make docker-db` primeiro se você deseja a resposta local.

!!! tip "Autogerar é um rascunho, não uma resposta"

    Leia a revisão antes de fazer commit dela, e dê a ela um downgrade que realmente
    a reverta — `make test-migrations` percorre a cadeia inteira nos dois sentidos.

```bash
# Create migration
uv run alembic revision --autogenerate -m "Add notifications table"

# Apply migration
uv run alembic upgrade head

# Or use CLI
uv run agenticos db migrate -m "Add notifications table"
uv run agenticos db upgrade
```
