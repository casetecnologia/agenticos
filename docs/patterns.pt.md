---
source_sha: "5f2679674e19"
---

# Padrões de código { #code-patterns }

As formas que se repetem nesta base de código. Se uma mudança que você está escrevendo não se parece
com uma delas, isso merece um segundo olhar antes de merecer um padrão novo.

## Injeção de dependências { #dependency-injection }

Tudo de que uma rota precisa chega como um alias `Annotated` de `app/api/deps.py` —
nunca um `Depends()` puro na assinatura:

```python
from app.api.deps import ConversationSvc, CurrentUser


@router.get("", response_model=ConversationList)
async def list_conversations(service: ConversationSvc, user: CurrentUser) -> Any:
    items, total = await service.list(user_id=user.id)
    return ConversationList(items=items, total=total)
```

!!! important "Rotas nunca contêm chamadas diretas ao banco de dados"

    Todo acesso a dados passa por um service, que por sua vez delega a um
    repository. Uma rota valida, delega e retorna.

Os aliases que vale conhecer, todos em `app/api/deps.py`:

| Alias | |
|---|---|
| `DBSession` | A sessão da requisição. `scope="function"`, que é o que faz commit antes de a resposta ser escrita |
| `StreamingDBSession` | A mesma sessão com `scope="request"`, para uma rota que faz streaming do corpo da resposta |
| `CurrentUser` | Um usuário autenticado; 401 sem um |
| `CurrentAppAdmin` | O superadministrador da implantação |
| `Auth` | O `AuthContext`: quem chama, a organização, o conjunto de permissões |
| `Redis` | O cliente Redis |
| `<Domain>Svc` | Um por service, construído a partir de `DBSession` |

## Padrão da camada de service { #service-layer-pattern }

Todo recurso usa o mesmo padrão: uma classe de service recebe uma sessão de banco e
fornece métodos em nível de negócio. Services são a **única** camada que levanta
exceções de domínio.

```python
from app.repositories import conversation_repo


class ConversationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: ConversationCreate, ctx: AuthContext) -> Conversation:
        return await conversation_repo.create_conversation(
            self.db,
            organization_id=ctx.organization_id,
            user_id=ctx.user_id,
            title=data.title,
        )

    async def get_conversation(self, conversation_id: UUID, *, organization_id: UUID) -> Conversation:
        conversation = await conversation_repo.get_conversation_by_id(self.db, conversation_id)
        missing = NotFoundError(
            message="Conversation not found",
            details={"conversation_id": conversation_id},
        )
        if not conversation:
            raise missing
        if conversation.organization_id != organization_id:
            raise missing
        return conversation
```

A verificação de tenant levanta **a mesma recusa** que uma linha ausente: "você não pode ler
isto" diz a alguém em outra organização que o id existe.

Um service detém a sessão e nada mais — repositories são importados como
módulos, em vez de instanciados, de modo que não há grafo de objetos por requisição para manter
consistente. Se um domínio detém infraestrutura própria (clientes, adaptadores,
analisadores), o service se torna um subpacote que exporta uma única fachada:
`services/rag/`, `services/channels/`, `services/email/`.

## Padrão da camada de repository { #repository-layer-pattern }

Repositories tratam apenas do acesso a dados. Eles contêm **nenhuma** lógica de negócio e
sempre usam `flush()` em vez de `commit()`, porque a sessão da requisição detém
a transação e faz commit dela uma vez — depois que a rota retorna e *antes* de a
resposta ser escrita, que é o que faz um 2xx significar que a escrita é legível. Veja
[a transação da requisição](architecture.md#the-requests-transaction).

Um repository é um **módulo de funções sem estado**, não uma classe — `db` primeiro,
tudo depois dele apenas por palavra-chave:

```python
# app/repositories/conversation.py

async def create_conversation(
    db: AsyncSession,
    *,
    organization_id: UUID,
    user_id: UUID | None = None,
    title: str | None = None,
) -> Conversation:
    conversation = Conversation(
        user_id=user_id, organization_id=organization_id, title=title
    )
    db.add(conversation)
    await db.flush()
    await db.refresh(conversation)
    return conversation


async def get_conversations_by_user(
    db: AsyncSession,
    user_id: UUID | None = None,
    *,
    organization_id: UUID,
    skip: int = 0,
    limit: int = 50,
) -> list[Conversation]:
    query = select(Conversation).where(Conversation.organization_id == organization_id)
    if user_id:
        query = query.where(Conversation.user_id == user_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return list(result.scalars().all())
```

Duas coisas sobre essa assinatura. `organization_id` não tem padrão em nenhum lugar
desse módulo, de propósito: toda conversa pertence a um tenant, e um chamador
que não pode indicar um tem um bug, em vez de um padrão. E um argumento de estreitamento
que é aceito precisa ser **aplicado** — uma consulta que recebe `user_id` e filtra
apenas pelo tenant responde com as conversas de todo membro. (O módulo real
amplia o predicado de usuário para participantes de canal confirmados através de
`_reachable_by`, sobre ids que quem chama já verificou contra a plataforma;
o que importa aqui é que o argumento chegue à cláusula `WHERE` de forma alguma.)

!!! danger "`flush()`, nunca `commit()`"

    A sessão da requisição faz commit uma vez. A única exceção sancionada é o caminho de
    execução do agente, que faz commit antes da chamada de modelo e novamente no seu `finally`
    terminal.

## Tratamento de exceções { #exception-handling }

Use exceções de domínio em services:

```python
from app.core.exceptions import NotFoundError, AlreadyExistsError, ValidationError

# In service
if not conversation:
    raise NotFoundError(
        message="Conversation not found",
        details={"id": id}
    )

if await user_repo.get_by_email(self.db, email):
    raise AlreadyExistsError(
        message="User with this email already exists"
    )
```

Handlers de exceção convertem para respostas HTTP automaticamente, e `details` é
codificado com `jsonable_encoder` — o mesmo codificador que `response_model` usa — de modo que quem
levanta passa o valor que tem, em vez de uma string dele. Um `UUID` chega na sua
forma de string, um `datetime` em ISO 8601, um `Enum` como o seu valor. Dinheiro é a
exceção que vale conhecer: um `Decimal` codifica para um float, de modo que um custo ou um teto é
convertido em string pelo código que levanta.

!!! warning "Uma recusa descreve a recusa, não o servidor"

    Tudo em `details` é lido por quem quer que tenha sido recusado, de modo que ele referencia o
    campo, o id ou o recurso sobre o qual ele pode agir — nunca um caminho de sistema de arquivos, o texto de exceção de um
    cliente upstream, ou uma configuração que descreve a implantação. O
    diagnóstico não é excluído; ele vai para a linha de log ao lado do levantamento.

`max_mb` e `seats_limit` são exatamente aquilo sobre o que quem chama pode agir; onde o
contêiner mantém os seus templates não é. O caminho que o carregador buscou e a mensagem do
SDK do fornecedor vão na linha de log ao lado do levantamento, onde um operador os lê
e quem chama não.

```python
except Exception as exc:
    logger.exception("Knowledge base search failed")   # the upstream text stays here
    raise ExternalServiceError(
        message="Knowledge base search failed",
        details={"collections": names, "operation": "retrieve"},
    ) from exc
```

`message` é mantida no mesmo padrão — o envelope a carrega e o handler a registra
na mesma linha, de modo que uma frase que referencia o endpoint vaza aquilo por carregar o que o campo
foi recusado. Uma URL sobre a qual a recusa *é* é nomeada pelo seu campo:
`refused_field("base_url", ...)`, nunca o endpoint com a senha ainda
nele. Esse auxiliar está em `app/core/field_errors.py`, que é o único lugar em que o
`details["fields"]` a partir do qual um formulário marca um campo é construído — veja
[Arquitetura](architecture.md#a-refusal-that-names-a-field) para os três pontos de
entrada e para quais recusas deliberadamente não referenciam nenhum campo de forma alguma.

O mesmo se aplica a uma entrada de auditoria, que é `details` com uma vida mais longa: registre
*quais* campos um administrador alterou, não os valores que ele submeteu.

## Padrões de schema { #schema-patterns }

Schemas separados para operações diferentes:

```python
# Base with shared fields
class UserBase(BaseModel):
    email: str
    full_name: str | None = None

# For creation (input)
class UserCreate(UserBase):
    password: str

# For updates (all optional)
class UserUpdate(BaseModel):
    full_name: str | None = None
    email: str | None = None

# For responses (with DB fields)
class UserResponse(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
```

### Uma atualização é escrita através de `writable`, nunca com `model_dump` { #an-update-is-written-through-writable-never-dumped }

Num `*Update`, todo campo é `X | None` porque `None` significa *não fornecido* — e
`model_dump(exclude_unset=True)` mantém um campo que foi **explicitamente definido como
`None`**, porque defini-lo é aquilo sobre o que `exclude_unset` pergunta. Portanto, um cliente
que envia `{"name": null}` faz o seu `None` passar pelo `model_dump`, para `setattr`, e para uma
coluna `NOT NULL`: um 500 que referencia uma restrição de banco de dados, para uma requisição que os próprios
tipos da API dizem ser legal.

```python
from app.db.updates import writable

changes = writable(data, over=AgentEmbed)      # not data.model_dump(exclude_unset=True)
```

**A coluna decide.** `writable` lê a anulabilidade do modelo, de modo que um schema
que ganha um campo opcional é coberto no dia em que ganha um — onde uma lista mantida à mão
de nomes de campo por service é uma nova falha na próxima vez que alguém acrescenta um.
Vinte e quatro desses pares existiam em onze schemas antes de #637.

Um `null` que uma coluna *permite* é mantido, que é o que torna isso diferente de
`exclude_none`: limpar uma coluna anulável é uma requisição legítima, e descartar
todo nulo tornaria "remover a descrição" silenciosamente sem efeito. Se um campo
tem um padrão ao qual vale retornar, o service o substitui antes de chamar —
`EmbedUpdate.config` restaura os padrões do tipo, em vez de descartar a chave.

`tests/test_update_nulls.py` é o que mantém isso verdadeiro: todo schema `*Update` é
declarado contra a linha que ele escreve, e nenhum service pode chamar `model_dump` nele por conta própria.

## Entregando trabalho ao segundo plano { #handing-work-to-the-background }

Duas primitivas, em `app/core/background.py`, e a escolha entre elas é
sobre o que o trabalho lê, em vez de quanto tempo ele leva:

```python
from app.core.background import spawn, spawn_after_commit

# Owns everything it needs - a rendered email, an id it will not look up.
spawn(deliver(key, to, context), name=f"email:{key}:{to}")

# Reads a row this unit of work wrote. Starts when the session commits.
spawn_after_commit(self.db, ingest_document_flow(rag_document_id=str(doc.id)), name=...)
```

Ambas detêm uma referência forte à tarefa e registram o que quer que ela levante, o que um
`asyncio.create_task` puro não faz nenhum dos dois. `spawn_after_commit` adicionalmente
enfileira a corrotina na sessão, de modo que nada começa até que a transação da qual o
trabalho depende tenha sido confirmada — um fluxo que lê a sua própria linha por id de outra forma
executaria contra um banco de dados que ainda não a tem
([#417](https://github.com/vstorm-co/agenticos/issues/417)). Nenhuma das duas sobrevive a uma
reinicialização; trabalho que precisa sobreviver é um job, enfileirado com
`app.services.background_jobs.enqueue` na mesma transação — veja
[Adicionar uma tarefa em segundo plano](howto/add-background-task.md).

## Padrão de conector (sincronização RAG) { #connector-pattern-rag-sync }

Fontes remotas de documentos (Google Drive, S3, etc.) usam um padrão de conector
plugável definido em `app/services/rag/connectors/`. Cada conector herda de
`BaseSyncConnector` e é registrado no dicionário `CONNECTOR_REGISTRY`.

### Acrescentando um novo conector { #adding-a-new-connector }

1. Crie um arquivo em `app/services/rag/connectors/` (por exemplo, `confluence.py`).
2. Subclasse `BaseSyncConnector` e implemente os métodos obrigatórios.
3. Registre o conector em `CONNECTOR_REGISTRY`.

```python
from pathlib import Path

from pydantic import BaseModel, Field

from app.core.secret_kinds import SecretKind, StorableSecret
from app.services.rag.connectors import (
    CONNECTOR_REGISTRY,
    BaseSyncConnector,
    ConnectorConfig,
    RemoteFile,
    RemoteListing,
)

class ConfluenceConfig(BaseModel):
    # No default, so the one required field; the wizard draws it from the
    # model's JSON Schema and a refusal names its title.
    space_key: str = Field(title="Space key")

class ConfluenceConnector(BaseSyncConnector):
    CONNECTOR_TYPE = "confluence"
    DISPLAY_NAME = "Confluence"
    # What authenticates it. The credential is a vault secret the source names,
    # unsealed by the caller - never a field of CONFIG_MODEL.
    SECRET_KIND = SecretKind.API_KEY
    CONFIG_MODEL = ConfluenceConfig

    async def list_files(
        self, config: ConnectorConfig, credential: StorableSecret | None
    ) -> RemoteListing:
        # Metadata for the available files, and complete=False if the listing
        # stopped short - the sync removes nothing against a partial one
        ...

    async def _fetch(
        self,
        file: RemoteFile,
        dest_path: Path,
        config: ConnectorConfig,
        credential: StorableSecret | None,
    ) -> None:
        # Write the bytes to dest_path. The base class chose it and confirmed
        # it is inside the sync directory - never build a path from file.name.
        ...

# Register so the sync service can discover it
CONNECTOR_REGISTRY["confluence"] = ConfluenceConnector
```

O `RagSyncService` usa `CONNECTOR_REGISTRY` para procurar o conector certo
por tipo, validar a sua configuração, listar arquivos remotos, baixá-los e entregá-los
ao pipeline de ingestão. Depois de uma listagem completa, ele remove os documentos
que a fonte trouxe antes e já não lista.

## Padrões de frontend { #frontend-patterns }

### Autenticação (cookies HTTP-only) { #authentication-http-only-cookies }

```typescript
import { useAuth } from '@/hooks/use-auth';

function Component() {
    const { user, isAuthenticated, login, logout } = useAuth();
}
```

### Gerenciamento de estado (Zustand) { #state-management-zustand }

```typescript
import { useAuthStore } from '@/stores/auth-store';

const { user, setUser, logout } = useAuthStore();
```

### Chat WebSocket { #websocket-chat }

```typescript
import { useChat } from '@/hooks/use-chat';

function ChatPage() {
    const { messages, sendMessage, isStreaming } = useChat();
}
```
