---
source_sha: "1accf3382ed5"
---

# Adicionar um conector de sincronização { #add-a-sync-connector }

## Arquitetura { #architecture }

Conectores de sincronização são adaptadores plugáveis que buscam arquivos de sistemas externos
(armazenamento em nuvem, APIs SaaS etc.) para ingestão no pipeline RAG.

### Classes-chave { #key-classes }

| Classe | Localização | Propósito |
|-------|----------|---------|
| `BaseSyncConnector` | `app/services/rag/connectors/__init__.py` | Classe base abstrata para todos os conectores |
| `remote_names` | `app/services/rag/remote_names.py` | Onde um nome remoto pode ser escrito, e o que pode chegar a uma consulta |
| `RemoteFile` | `app/services/rag/connectors/__init__.py` | Modelo Pydantic que descreve um arquivo remoto |
| `RemoteListing` | `app/services/rag/connectors/__init__.py` | O que `list_files()` responde: os arquivos, e se isso é todos eles |
| `ConfigRefusal` | `app/services/rag/connectors/__init__.py` | Por que uma configuração não é aceitável, e qual campo dela |
| `CONFIG_MODEL` | o próprio módulo do conector | Um modelo Pydantic de seus campos de configuração; a listagem publica seu JSON Schema e o assistente o exibe |
| `EmptyConfig` | `app/services/rag/connectors/__init__.py` | O `CONFIG_MODEL` padrão da classe base, para um conector sem nada para configurar |
| `ConnectorConfig` | `app/services/rag/connectors/__init__.py` | O próprio documento de configuração da fonte, como o assistente o postou |
| `CONNECTOR_REGISTRY` | `app/services/rag/connectors/__init__.py` | Dict mapeando strings de tipo de conector para classes |
| `SyncSource` | `app/db/models/sync_source.py` | Modelo de banco de dados que armazena configurações de fonte |
| `SyncLog` | `app/db/models/sync_log.py` | Modelo de banco de dados que rastreia operações de sincronização |

### Fluxo { #flow }

```mermaid
flowchart TD
    A[a SyncSource: connector type, config, collection, secret id] --> B[a sync is triggered - API, CLI or schedule]
    B --> C["the caller unseals the vault secret and hands it in"]
    C --> D["list_files() -> RemoteListing"]
    D --> E["download_file() resolves the name and confirms containment"]
    E --> F["_fetch(dest_path) writes the bytes"]
    F --> G[the ingestion pipeline parses, chunks, embeds, stores]
    G --> R["a complete listing: remove what it no longer names"]
    R --> H[a SyncLog row records the result]
```

1. O usuário cria uma **SyncSource** (tipo de conector + configuração + nome da coleção +
   o id do segredo do cofre que a autentica)
2. O usuário dispara uma **sincronização** (via API, CLI ou tarefa agendada)
3. Quem executa a sincronização abre esse segredo e o entrega; o `list_files()` do conector
   retorna um `RemoteListing`
4. Para cada arquivo, `BaseSyncConnector.download_file()` decide onde ele pode chegar
   e chama o `_fetch()` do conector para escrevê-lo lá
5. O pipeline de ingestão analisa, divide em trechos, faz embedding e armazena cada arquivo
6. Se a listagem estava completa, os documentos que esta fonte trouxe antes e
   a listagem não mais referencia são removidos da coleção
7. Uma entrada **SyncLog** registra o resultado

### Um conector não escolhe o destino { #a-connector-does-not-choose-the-destination }

!!! danger "Um nome remoto é controlado pelo atacante"

    Qualquer pessoa que pode compartilhar um arquivo em uma pasta sincronizada o escolhe, e
    `../../../etc/…` é um nome legal no Google Drive. **Escreva no `dest_path`
    que lhe é dado, e nada mais** — um conector que escolhesse seu próprio caminho
    seria uma recusa por conector para lembrar.

`download_file()` é concreto e não é sobrescrito. Ele resolve
`RemoteFile.name` contra o diretório de sincronização e confirma contenção antes de um
byte ser escrito, depois entrega a `_fetch()` um `dest_path` para escrever.

O mesmo se aplica a qualquer valor fornecido pelo chamador que um conector coloca em uma **consulta**:
verifique-o onde a consulta é construída, contra o que o sistema remoto pode realmente
emitir. `app/services/rag/remote_names.py` detém ambas as respostas.

### Um conector também não detém sua própria credencial { #a-connector-does-not-hold-its-own-credential-either }

`CONFIG_MODEL` diz como **encontrar** os documentos e nada mais. A
credencial é um segredo do cofre que a fonte referencia por id, aberto por quem
executa a sincronização e entregue como `credential` — então um conector declara que tipo
de segredo ele precisa (`SECRET_KIND`) e não lê nada de `config` para
se autenticar.

!!! danger "Um campo para um token em `CONFIG_MODEL` é uma credencial em uma coluna JSONB"

    Isso é o que `0042_sync_source_secret_id` e
    [#937](https://github.com/vstorm-co/agenticos/issues/937) removeram. Não há
    alternativa de contingência de toda a implantação à qual recorrer também: uma fonte executa na
    credencial que ela referencia ou não executa, porque uma alternativa significa que o `folder_id` de um tenant
    escolhe o que é lido sob a identidade do *operador*.

### Uma listagem diz se ela é toda a fonte { #a-listing-says-whether-it-is-the-whole-source }

Uma sincronização remove o que a fonte trouxe antes e não mais lista, então uma
listagem também é uma afirmação de que tudo que falta nela não existe mais.
`RemoteListing.complete` é essa afirmação. Um conector cuja listagem ou
termina ou lança — Drive, S3 — a deixa em seu padrão, `True`. Um conector
que pode parar no meio e ainda tem algo que vale ingerir — uma varredura que atingiu
seu teto de páginas, ou não pôde ler uma página — retorna o que encontrou com
`complete=False`. Essa execução então não remove nada, em vez de remover tudo
que ela não alcançou.

`RemoteListing.problems` carrega uma frase para cada coisa que a listagem não pôde
ler. A sincronização conta cada uma como um arquivo falhado e a mostra no log de sincronização, então
escreva-a em suas próprias palavras: um host e um código de status, nunca o texto do remoto.

### Dois hooks opcionais: alteração e limpeza { #two-optional-hooks-change-and-cleanup }

`list_files()` e `_fetch()` são tudo que um conector precisa escrever. Mais dois
métodos têm padrões que mantêm um conector funcionando da forma como Drive e S3 fazem,
e um conector sobrescreve um quando sua fonte pode responder à pergunta que ele faz.
`GitConnector` em `app/services/rag/connectors/git.py` sobrescreve ambos, e o mesmo faz
`SharePointConnector` em `app/services/rag/connectors/sharepoint.py`, que usa
`previous`.

| Hook | Padrão | Sobrescreva-o quando |
|------|---------|------------------|
| `remote_version(config, credential, previous)` | `None`: toda execução lista | A fonte pode informar, de forma barata, o estado de todo o seu conteúdo, como um commit ou um token de alteração. Depois de uma execução sem nada falhado, a sincronização armazena o valor com uma impressão digital da configuração. A próxima execução que encontra o mesmo par para antes de `list_files()`. O valor precisa mudar sempre que qualquer arquivo listado, ou a própria listagem, possa ter mudado. `previous` é o valor que a última execução limpa armazenou sob a mesma configuração, ou `None`. Uma fonte que só pode relatar o que mudou *desde* um ponto, como um link delta do Graph, responde `previous` de volta quando nada mudou. |
| `aclose()` | nada | O conector mantém algo entre `list_files()` e os downloads, como um clone ou uma sessão. Ele é chamado uma vez que a sincronização termina, tenha a sincronização sido bem-sucedida ou não. |

### O que mais um conector pode relatar { #what-else-a-connector-can-report }

`DropboxConnector` em `app/services/rag/connectors/dropbox.py` usa cada um
destes:

- **`RemoteFile.revision`**: um valor que muda quando o conteúdo do arquivo muda,
  e não quando ele é renomeado ou movido. Um arquivo cuja revisão é igual à armazenada
  é pulado antes do download. `None` significa desconhecido, e o arquivo é
  baixado e hasheado.
- **`check(config, credential)`**: acesse a fonte como uma sincronização faria e retorne um
  `ConnectionCheck` cujos `findings` são suas próprias frases. O assistente oferece
  **Test connection** apenas para um conector que o sobrescreve.
- **`SourceCredentialRefused`**: lance-o quando o serviço recusa a
  credencial. A sincronização para, não remove nada, e sinaliza a fonte até uma sincronização
  entrar novamente.
- **`SourceChangedDuringSync`**: lance-o quando a própria fonte mudou sob
  a execução, então todo arquivo posterior falharia da mesma forma.

Um `remote_version` precisa indicar tudo de que um cursor armazenado depende. O Dropbox
emite um cursor por pasta, e um cursor emitido sob uma raiz de caminho
(`Dropbox-API-Path-Root`, que o espaço da equipe envia) não é válido sob outra.
Então a versão referencia o espaço e a raiz com os cursores, e uma versão de
outro espaço ou raiz conta como nenhuma execução anterior.

## Passo a passo: um conector Notion { #step-by-step-a-notion-connector }

Este exemplo implementa um conector Notion que busca páginas de um workspace (espaço de trabalho) Notion.

### 1. Crie o arquivo do conector { #1-create-the-connector-file }

```python
# app/services/rag/connectors/notion.py
import asyncio
import logging
from pathlib import Path
from typing import ClassVar

from pydantic import BaseModel, Field

from app.core.exceptions import BadRequestError
from app.core.secret_kinds import ApiKeySecret, SecretKind, StorableSecret
from app.services.rag.connectors import (
    BaseSyncConnector,
    ConfigRefusal,
    ConnectorConfig,
    RemoteFile,
    RemoteListing,
)

logger = logging.getLogger(__name__)


class NotionConfig(BaseModel):
    """What a Notion source needs to *find* its pages.

    The credential is not here - it is an `ApiKeySecret` the source names in
    `secret_id`. Both fields have a default, so neither is required.
    """

    database_id: str | None = Field(
        default=None,
        title="Database ID",
        description="Limit sync to a specific Notion database (optional)",
    )
    include_subpages: bool = Field(default=True, title="Include sub-pages")


class NotionConnector(BaseSyncConnector):
    """Sync connector for Notion pages."""

    CONNECTOR_TYPE: ClassVar[str] = "notion"
    DISPLAY_NAME: ClassVar[str] = "Notion"
    # Which vault secret authenticates this connector. The wizard offers the
    # organization's matching secrets and nothing else.
    SECRET_KIND: ClassVar[SecretKind] = SecretKind.API_KEY

    # The listing publishes this model's JSON Schema and the wizard draws it;
    # validate_config derives its required-field check from it. It holds no
    # credential - see "A connector does not hold its own credential either".
    CONFIG_MODEL: ClassVar[type[BaseModel]] = NotionConfig

    def _client(self, credential: StorableSecret | None):
        """The Notion client this source's own credential opens.

        Raises:
            BadRequestError: the source names no credential, its secret has been
                deleted, or the secret is not an API key.
        """
        from notion_client import Client

        if credential is None:
            raise BadRequestError(
                message=(
                    "This Notion source has no credential. Pick an API key in "
                    "the Vault and point the source at it."
                )
            )
        if not isinstance(credential, ApiKeySecret):
            raise BadRequestError(
                message="A Notion source needs an API key, and the one it names is not one."
            )
        return Client(auth=credential.api_key.get_secret_value())

    async def list_files(
        self, config: ConnectorConfig, credential: StorableSecret | None
    ) -> RemoteListing:
        """List Notion pages available for sync."""
        database_id = config.get("database_id", "")

        def _list() -> list[RemoteFile]:
            notion = self._client(credential)
            files: list[RemoteFile] = []

            if database_id:
                # Query a specific database
                response = notion.databases.query(database_id=database_id)
                pages = response.get("results", [])
            else:
                # Search all accessible pages
                response = notion.search(filter={"property": "object", "value": "page"})
                pages = response.get("results", [])

            for page in pages:
                page_id = page["id"]
                title = "Untitled"
                # Extract title from properties
                for prop in page.get("properties", {}).values():
                    if prop.get("type") == "title" and prop.get("title"):
                        title = prop["title"][0].get("plain_text", "Untitled")
                        break

                files.append(
                    RemoteFile(
                        id=page_id,
                        name=f"{title}.md",
                        mime_type="text/markdown",
                        size=None,
                        modified_at=page.get("last_edited_time"),
                        source_path=f"notion://{page_id}",
                    )
                )

            return files

        # Complete by default: the listing either returned every page or raised.
        return RemoteListing(files=await asyncio.to_thread(_list))

    async def _fetch(
        self,
        file: RemoteFile,
        dest_path: Path,
        config: ConnectorConfig,
        credential: StorableSecret | None,
    ) -> None:
        """Export a Notion page as Markdown to the path the base class chose."""
        def _download() -> None:
            notion = self._client(credential)

            # `dest_path` is already confirmed to be inside the sync directory.
            # Do not build a path from `file.name` — see "A connector does not
            # choose the destination" above.

            # Fetch page blocks and convert to markdown
            # (simplified — use a library like notion2md in practice)
            content = f"# {file.name.replace('.md', '')}\n\nPage content here..."
            dest_path.write_text(content)

            logger.info(f"Exported Notion page {file.id} -> {dest_path}")

        await asyncio.to_thread(_download)

    async def validate_config(self, config: ConnectorConfig) -> ConfigRefusal | None:
        """Refuse a config the wizard can still fix.

        Connectivity is not checked here: `validate_config` sees the config and
        not the credential, so "can this key reach Notion" is a question for the
        first sync. What it can answer is the shape of what was typed.
        """
        refusal = await super().validate_config(config)
        if refusal is not None:
            return refusal

        database_id = config.get("database_id", "")
        if database_id and not database_id.replace("-", "").isalnum():
            # `field=` names one input, and the sync-source wizard marks it.
            # Name it as `CONFIG_MODEL` does; where it sits in the request body
            # is not a connector's to know.
            return ConfigRefusal(
                message="A Notion database id is letters, digits and dashes",
                field="database_id",
            )
        return None
```

`validate_config` responde *por que não*, ou `None` quando a configuração é aceitável.
`ConfigRefusal(message="…", field="database_id")` referencia um: `SyncSourceService`
o enraíza contra o payload (`config.database_id`), o lança com
`refused_field`, e o assistente marca esse input. Indique o campo como
`CONFIG_MODEL` faz — onde ele fica no corpo da requisição não é algo que um conector precise
saber.

Se um conector de fato verifica conectividade em algum lugar, nunca coloque o próprio texto de exceção do cliente
na mensagem — um SDK coloca a requisição que ele estava fazendo ali,
e isso rotineiramente carrega uma URL com uma chave nela. Registre-o e recuse em suas próprias
palavras.

### 2. Registre em CONNECTOR_REGISTRY { #2-register-in-connector_registry }

Edite `app/services/rag/connectors/__init__.py` e adicione:

```python
from app.services.rag.connectors.notion import NotionConnector

CONNECTOR_REGISTRY["notion"] = NotionConnector
```

### 3. Adicione dependência (se necessário) { #3-add-dependency-if-needed }

Se o conector exigir um pacote de terceiros, adicione-o a `pyproject.toml`:

```bash
uv add notion-client
```

### 4. Teste via CLI { #4-test-via-cli }

```bash
# Store the credential once, then point a source at it
uv run agenticos cmd rag-source-add \
    --name "Engineering Wiki" \
    --type notion \
    --org <organization-id> \
    --secret-id <vault-secret-id> \
    --config '{"database_id": "abc123"}' \
    --collection knowledge-base
```

`--secret-id` referencia uma entrada no cofre daquela organização; o token nunca
aparece na linha de comando ou na configuração da fonte.

### 5. Teste via API { #5-test-via-api }

```bash
# Create sync source
curl -X POST http://localhost:8000/api/v1/rag/sync/sources \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "name": "Engineering Wiki",
        "connector_type": "notion",
        "collection_name": "knowledge-base",
        "secret_id": "<vault-secret-id>",
        "config": {
            "database_id": "abc123",
            "include_subpages": true
        }
    }'

# Trigger sync
curl -X POST http://localhost:8000/api/v1/rag/sync/sources/{source_id}/trigger \
    -H "Authorization: Bearer $TOKEN"

# Check sync status
curl http://localhost:8000/api/v1/rag/sync/logs \
    -H "Authorization: Bearer $TOKEN"
```

## Referência de CONFIG_MODEL { #config_model-reference }

A variável de classe `CONFIG_MODEL` é um modelo Pydantic de como **encontrar** os
documentos de uma fonte. `GET /api/v1/rag/sync/connectors` publica seu
`model_json_schema()` como `config_schema` — a mesma forma que o `config_schema` de uma capacidade
carrega — e o assistente entrega isso a `SchemaForm` sem adaptação.
`validate_config` lê o modelo também: um campo sem padrão é obrigatório, e
a recusa informa o `title` do campo.

Um campo obrigatório é um sem padrão, então não há flag para escrever errado. O
mapeamento que isto substituiu foi `dict[str, dict[str, Any]]` por um tempo, e uma
declaração que dizia `"require": True` desabilitou a verificação desse campo silenciosamente —
o assistente exibiu um campo obrigatório como opcional (#562).

### Tipos de campo que o assistente exibe { #field-kinds-the-wizard-draws }

`SchemaForm` exibe um subconjunto deliberadamente pequeno do JSON Schema — strings, números,
booleanos, enums e uma lista de strings. Um conector que precisa de um editor mais rico envia
seu próprio componente em vez de empurrar o formulário para um renderizador geral.

| Tipo Python | Widget de UI |
|-------------|-----------|
| `str` | Entrada de texto |
| `str` com `json_schema_extra={"x-textarea": True}` | Texto multilinha |
| `bool` | Toggle |
| `int` / `float` | Entrada de número |
| `Literal["a", "b"]` | Seleção |
| `list[str]` | Lista separada por vírgulas |

Um campo opcional é `T | None = None`. O Pydantic emite isso como
`anyOf: [{type: "x"}, {type: "null"}]`, e o formulário olha além do ramo null
em vez de cair para uma caixa de texto.

### Propriedades de campo { #field-properties }

| Argumento `Field(...)` | O que ele faz |
|-----------------------|--------------|
| `title` | O rótulo acima do input, e o que uma recusa de campo obrigatório informa |
| `description` | Texto de ajuda sob o input |
| `default` | O valor que o conector aplica quando a chave é omitida. Nada é armazenado até o campo ser editado |
| `json_schema_extra={"x-placeholder": "…"}` | Uma dica cinza mostrada enquanto o campo está vazio, nunca armazenada — para um padrão resolvido no servidor, como uma `region` S3 recorrendo a `S3_RAG_*` |

Não há propriedade secreta, e não há onde adicionar uma: uma credencial é
um segredo do cofre que a fonte referencia por id, então `SECRET_KIND` é como um conector
diz o que ele precisa.

### Exemplo { #example }

```python
from pydantic import BaseModel, Field


class WorkspaceConfig(BaseModel):
    workspace: str = Field(title="Workspace", description="Which workspace to read")
    max_files: int = Field(default=100, title="Max files to sync")
    recursive: bool = Field(default=True, title="Include nested items")


class WorkspaceConnector(BaseSyncConnector):
    CONFIG_MODEL: ClassVar[type[BaseModel]] = WorkspaceConfig
```

`workspace` não tem padrão, então ele é o único campo obrigatório; os conectores enviados
(`GoogleDriveConfig`, `S3Config`, `WebConfig`) são os modelos para copiar.

## Dicas { #tips }

- Defina `RemoteFile.source_path` como um URI único (por exemplo, `notion://page_id`) — isso é usado para deduplicação entre sincronizações, e é o que a remoção compara: um documento cujo `source_path` uma listagem completa não mais referencia é removido
- Retorne `complete=False` de uma listagem que parou antes, e nunca lance para uma que você ainda pode usar parcialmente
- Use `asyncio.to_thread()` para envolver chamadas bloqueantes de SDK para que elas não bloqueiem o loop de eventos
- Implemente `validate_config()` para recusar uma configuração que o assistente ainda pode corrigir — um `ConfigRefusal` referenciando um `field` é o que o faz marcar esse input em vez de mostrar uma frase sobre quatro deles. Ele vê a configuração e não a credencial, então "esta chave pode ter acesso ao serviço" é uma pergunta para a primeira sincronização, não para este método
- Declare `SECRET_KIND` e leia a credencial do argumento `credential`. Uma credencial nunca vai em `CONFIG_MODEL`, e não há alternativa de contingência de toda a implantação à qual recorrer
- Configurações em `app/core/config.py` e `.env` são para valores que não referenciam nenhum principal — onde um armazenamento está, não quem está perguntando (`S3_RAG_ENDPOINT` é a forma)
- `_fetch()` escreve no `dest_path` que lhe é entregue e não retorna nada — a classe base responde onde isso é, e o pipeline de ingestão trata tudo a partir dali
