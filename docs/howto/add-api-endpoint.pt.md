---
source_sha: "4ad2bb97f109"
---

# Adicionar um endpoint de API { #add-an-api-endpoint }

Este exemplo adiciona um endpoint "Notification" de ponta a ponta, seguindo a estratificação
que todo domínio aqui usa.

!!! important "Rotas → Serviços → Repositórios, e nunca um atalho"

    Uma rota valida, delega e retorna. Uma **rota nunca importa um
    repositório**, e um repositório nunca contém lógica de negócio. Veja
    [Arquitetura](../architecture.md).

## Passo a passo { #step-by-step }

### 1. Crie o esquema (`app/schemas/`) { #1-create-the-schema-appschemas }

```python
# app/schemas/notification.py
from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema


class NotificationCreate(BaseSchema):
    title: str = Field(max_length=255)
    body: str
    channel: str = "email"


class NotificationRead(BaseSchema):
    id: UUID
    title: str
    body: str
    channel: str
    is_read: bool
    created_at: datetime


class NotificationList(BaseSchema):
    items: list[NotificationRead]
    total: int
```

Um esquema por operação — `*Create`, `*Update` (todo campo opcional), `*Read`
(com `id` e timestamps) e `*List` (`items` mais `total`).
[Esquemas e modelos](../architecture.md) tem a regra.

### 2. Crie o modelo de banco de dados (`app/db/models/`) { #2-create-the-database-model-appdbmodels }

```python
# app/db/models/notification.py
import uuid

from sqlalchemy import Boolean, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class Notification(Base, TimestampMixin):
    """One notification sent to somebody, and whether they have read it."""

    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(String, nullable=False)
    channel: Mapped[str] = mapped_column(String(50), default="email", nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    def __repr__(self) -> str:
        return f"<Notification(id={self.id}, title={self.title})>"
```

`TimestampMixin` fornece `created_at` e `updated_at`, então nenhum dos dois é declarado
aqui. `__repr__` não é opcional — todo modelo nesta base de código tem um. Importe
o modelo em `app/db/models/__init__.py` ou o Alembic não o verá.

### 3. Crie o repositório (`app/repositories/`) { #3-create-the-repository-apprepositories }

```python
# app/repositories/notification.py
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.notification import Notification


async def get_by_id(db: AsyncSession, notification_id: UUID) -> Notification | None:
    return await db.get(Notification, notification_id)


async def create(db: AsyncSession, *, title: str, body: str, channel: str) -> Notification:
    notification = Notification(title=title, body=body, channel=channel)
    db.add(notification)
    await db.flush()
    await db.refresh(notification)
    return notification


async def list_unread(db: AsyncSession, limit: int = 50) -> list[Notification]:
    result = await db.execute(
        select(Notification)
        .where(Notification.is_read.is_(False))
        .order_by(Notification.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def count_unread(db: AsyncSession) -> int:
    result = await db.execute(
        select(func.count()).select_from(Notification).where(Notification.is_read.is_(False))
    )
    return result.scalar_one()
```

!!! warning "Uma lista paginada precisa de uma contagem real, não `len(items)`"

    O `total` de `*List` é quantas linhas **correspondem**, que é aquilo contra o que um cliente pagina.
    `len(items)` é quantas voltaram — igual apenas até a primeira página
    encher, e depois silenciosamente errado na direção que esconde linhas.

!!! danger "`flush()` + `refresh()`, nunca `commit()`"

    A sessão da requisição commita uma vez, depois que a rota retorna e *antes* de a
    resposta ser escrita — que é o que faz um 2xx significar que a escrita é legível
    ([#353](https://github.com/vstorm-co/agenticos/issues/353)). Um repositório
    que commita tira essa ordenação do único lugar que a detém.

Um repositório é um **módulo de funções sem estado**, não uma classe: `db` primeiro,
tudo depois dele apenas por palavra-chave, e a entidade retornada em vez de um id ou um
dict. Reexporte-o de `app/repositories/__init__.py` da forma como todo outro é
— `from app.repositories import notification as notification_repo` — para que chamadores
importem o alias em vez do caminho do módulo.

### 4. Crie o serviço (`app/services/`) { #4-create-the-service-appservices }

```python
# app/services/notification.py
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.db.models.notification import Notification
from app.repositories import notification_repo
from app.schemas.notification import NotificationCreate


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: NotificationCreate) -> Notification:
        return await notification_repo.create(
            self.db, title=data.title, body=data.body, channel=data.channel
        )

    async def get_or_raise(self, notification_id: UUID) -> Notification:
        notification = await notification_repo.get_by_id(self.db, notification_id)
        if not notification:
            raise NotFoundError(
                message="Notification not found",
                details={"notification_id": notification_id},
            )
        return notification

    async def list_unread(self) -> tuple[list[Notification], int]:
        items = await notification_repo.list_unread(self.db)
        return items, await notification_repo.count_unread(self.db)
```

O serviço detém a sessão e nada mais; repositórios são importados como
módulos. Ele também é a **única** camada que lança uma exceção de domínio, e
`details` carrega o valor em vez de uma string dele — o handler codifica com
`jsonable_encoder`.

### 5. Registre a dependência (`app/api/deps.py`) { #5-register-the-dependency-appapidepspy }

```python
from app.services.notification import NotificationService


def get_notification_service(db: DBSession) -> NotificationService:
    return NotificationService(db)


NotificationSvc = Annotated[NotificationService, Depends(get_notification_service)]
```

### 6. Crie a rota (`app/api/routes/v1/`) { #6-create-the-route-appapiroutesv1 }

```python
# app/api/routes/v1/notifications.py
from typing import Any

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, NotificationSvc
from app.schemas.notification import NotificationCreate, NotificationList, NotificationRead

router = APIRouter()


@router.post("", response_model=NotificationRead, status_code=status.HTTP_201_CREATED)
async def create_notification(
    data: NotificationCreate, service: NotificationSvc, user: CurrentUser
) -> Any:
    return await service.create(data)


@router.get("", response_model=NotificationList)
async def list_unread(service: NotificationSvc, user: CurrentUser) -> Any:
    items, total = await service.list_unread()
    return NotificationList(items=items, total=total)
```

!!! note "`-> Any`, por convenção aqui"

    `response_model` é o que serializa e valida a resposta, e toda
    rota nesta base de código deixa a anotação em `Any` para que haja uma
    resposta para "onde a forma da resposta é declarada" em vez de duas que podem
    discordar. Siga isso para consistência com o código ao redor — não porque
    uma anotação custaria uma segunda passagem de validação, o que ela não faz.

Qualquer coisa com escopo de organização recebe uma permissão do catálogo na rota de **coleção**
— `dependencies=[Depends(require(Perm.X))]` — enquanto uma rota por recurso
entrega a decisão a um serviço que chama `resolve_access`. Veja
[Permissões](../permissions.md).

### 7. Registre o roteador { #7-register-the-router }

Em `app/api/routes/v1/__init__.py`:

```python
from app.api.routes.v1 import notifications

v1_router.include_router(
    notifications.router, prefix="/notifications", tags=["notifications"]
)
```

### 8. Crie e aplique a migração { #8-create-and-apply-the-migration }

```bash
make db-migrate    # message: "Add notifications table"
make db-upgrade
make db-check      # a model change with no migration fails here, and in `make check`
```

### 9. Teste-o { #9-test-it }

Uma rota é entregue com testes, não depois deles: um de que sua barreira está ligada
(`tests/api/`), um por ramo de serviço incluindo a recusa, e um teste de integração
se uma restrição ou uma cascata é o que você realmente alterou. Depois
`http://localhost:8000/docs` para experimentá-lo à mão.
