---
source_sha: "1fa58c568cd5"
---

# Configurar fontes de sincronização { #configure-sync-sources }

Fontes de sincronização puxam documentos de serviços externos (Google Drive, S3/MinIO, um
site público, um repositório Git, um site SharePoint, pastas OneDrive ou Dropbox)
para coleções de conhecimento por conta própria. Cada fonte armazena um
tipo de conector, uma coleção alvo, configurações específicas do conector, um modo de sincronização, um
agendamento opcional, e o id do [segredo do cofre](../secrets.md) que
a autentica — um site não precisa de nenhum.

Quando uma sincronização executa, o conector lista arquivos remotos, os baixa para um
diretório temporário, e os alimenta pelo pipeline de ingestão padrão
(parse, divisão em trechos, embedding, armazenamento). Quando a listagem está completa, documentos que a fonte
trouxe antes e não lista mais são removidos. Uma entrada `SyncLog` registra o
resultado de cada operação de sincronização.

### Arquitetura em resumo { #architecture-at-a-glance }

| Componente | Localização | Papel |
|-----------|----------|------|
| `BaseSyncConnector` | `app/services/rag/connectors/__init__.py` | Base abstrata para todos os conectores |
| `RemoteFile` | `app/services/rag/connectors/__init__.py` | Modelo Pydantic descrevendo um arquivo remoto |
| `CONNECTOR_REGISTRY` | `app/services/rag/connectors/__init__.py` | Mapeia strings de tipo de conector para classes |
| `SyncSource` (modelo de banco de dados) | `app/db/models/sync_source.py` | Persiste configurações de fonte |
| `SyncLog` (modelo de banco de dados) | `app/db/models/sync_log.py` | Acompanha operações individuais de sincronização |
| `SyncSourceService` | `app/services/sync_source.py` | Lógica de negócio para CRUD + gatilho |
| Comandos CLI RAG | `app/commands/rag.py` | Interface CLI para gerenciar fontes |
| Rotas de API RAG | `app/api/routes/v1/rag.py` | API REST para gerenciar fontes |

## Início rápido -- CLI { #quick-start-cli }

### Listar tipos de conector disponíveis { #list-available-connector-types }

```bash
# Shows all registered connectors (e.g. gdrive, s3, git, sharepoint)
uv run agenticos cmd rag-sources
```

### Adicionar uma fonte Google Drive -- sincronizar a cada 2 horas { #add-a-google-drive-source-sync-every-2-hours }

```bash
uv run agenticos cmd rag-source-add \
  --name "Legal docs" \
  --type gdrive \
  --org 0c8f2b1e-... \
  --collection legal \
  --config '{"folder_id": "1abc123def", "include_subfolders": true}' \
  --sync-mode new_only \
  --schedule 120
```

### Adicionar uma fonte S3 -- apenas sincronização manual { #add-an-s3-source-manual-sync-only }

```bash
uv run agenticos cmd rag-source-add \
  --name "Marketing" \
  --type s3 \
  --org 0c8f2b1e-... \
  --collection marketing \
  --config '{"bucket": "my-docs", "prefix": "marketing/"}' \
  --sync-mode full \
  --schedule 0
```

### Adicionar uma fonte Git -- os documentos de um repositório, à noite { #add-a-git-source-a-repositorys-docs-nightly }

```bash
uv run agenticos cmd rag-source-add \
  --name "Handbook" \
  --type git \
  --org 0c8f2b1e-... \
  --collection handbook \
  --config '{"repository_url": "https://github.com/acme/handbook.git", "branch": "main", "path_prefix": "docs"}' \
  --sync-mode new_only \
  --schedule 1440
```

Depois escolha o seu token de acesso como a credencial da fonte na UI, ou envie
`secret_id` com um `PATCH` — veja [Configuração de repositório Git](#git-repository-setup).

### Adicionar uma fonte SharePoint -- uma pasta de biblioteca, a cada 6 horas { #add-a-sharepoint-source-one-library-folder-every-6-hours }

```bash
uv run agenticos cmd rag-source-add \
  --name "HR policies" \
  --type sharepoint \
  --org 0c8f2b1e-... \
  --collection hr \
  --secret-id <vault-secret-id> \
  --config '{"site_url": "https://contoso.sharepoint.com/sites/HR", "folder_path": "Policies"}' \
  --sync-mode new_only \
  --schedule 360
```

`--secret-id` é o app Microsoft Entra no Cofre da organização — veja
[Configuração do SharePoint e OneDrive](#sharepoint-and-onedrive-setup).

### Adicionar uma fonte Dropbox -- duas pastas, a cada 2 horas { #add-a-dropbox-source-two-folders-every-2-hours }

```bash
uv run agenticos cmd rag-source-add \
  --name "Handbook" \
  --type dropbox \
  --org 0c8f2b1e-... \
  --collection handbook \
  --secret-id <vault-secret-id> \
  --config '{"folders": ["/Handbook", "/Policies"], "space": "personal"}' \
  --sync-mode new_only \
  --schedule 120
```

`--secret-id` é a credencial do app Dropbox no Cofre da organização — veja
[Configuração do Dropbox](#dropbox-setup).

### Disparar sincronização manualmente { #trigger-sync-manually }

```bash
# Sync a single source by ID
uv run agenticos cmd rag-source-sync <source-id>

# Sync all active sources
uv run agenticos cmd rag-source-sync --all
```

### Remover uma fonte { #remove-a-source }

```bash
uv run agenticos cmd rag-source-remove <source-id>
```

O `<source-id>` é um UUID impresso quando você cria a fonte e mostrado
na listagem `rag-sources`.

## Início rápido -- UI { #quick-start-ui }

1. Navegue para **Knowledge Base** (Base de Conhecimento) e abra a aba **Sync**.
2. Clique em **"+ Add Source"** (+ Adicionar Fonte).
3. Selecione um tipo de conector (Google Drive, S3, Website, repositório Git,
   SharePoint & OneDrive, Dropbox). Os campos do formulário são
   gerados a partir do JSON Schema do `CONFIG_MODEL` do conector. Um site
   não tem passo de credencial.
4. Preencha os campos de configuração específicos do conector (por exemplo, ID da pasta, nome do
   bucket). Um campo de lista, como as pastas do Dropbox, toma uma entrada por linha.
5. Escolha a credencial. Para SharePoint e Dropbox, clique em **Test connection** (Testar conexão)
   para verificar que a credencial pode ter acesso às pastas configuradas antes de você
   salvar. O teste não armazena nada, e desiste depois de 20 segundos.
6. Escolha uma coleção alvo, modo de sincronização, e intervalo de agendamento.
7. Clique em **"Create Source"** (Criar Fonte).
8. Use o botão **"Sync Now"** (Sincronizar Agora) para disparar uma sincronização imediata, ou espere
   o agendamento disparar automaticamente.

Para mudar uma fonte depois, clique no lápis na sua linha. O mesmo assistente abre
com os valores da fonte preenchidos. O conector não pode ser mudado, e
**"Save Changes"** (Salvar Mudanças) envia apenas os campos que você mudou. A fonte fica arquivada
sob a base de conhecimento em que ela está.

A UI chama a mesma API REST documentada abaixo, então qualquer coisa que você pode fazer
na UI você também pode fazer com `curl` ou qualquer cliente HTTP.

## Modos de sincronização { #sync-modes }

O assistente referencia cada modo pelo que ele faz. A API e a CLI usam o valor na
primeira coluna.

| Valor | No assistente | Comportamento |
|-------|---------------|----------|
| `full` | **Full** (Completo) | Reindexar cada arquivo em cada execução, mudado ou não. Documentos existentes são substituídos, então depois da primeira execução cada arquivo conta como `updated`. |
| `new_only` | **New and changed** (Novos e mudados) (o padrão) | Adicionar arquivos novos e reindexar os mudados. Arquivos inalterados são pulados. |
| `update_only` | **Changed only** (Apenas mudados) | Reindexar arquivos mudados que já estão na base de conhecimento. Arquivos novos são pulados, sem um download. |

!!! tip "**New and changed** para a maioria dos fluxos de trabalho"

    Ele adiciona arquivos novos e reindexa os mudados enquanto pula arquivos
    inalterados, que é a sincronização incremental mais rápida. **Changed only** atualiza
    documentos existentes sem adicionar novos. **Full** refaz embedding de tudo
    em cada execução, então use-o para uma execução quando você quer uma reimportação limpa, não de forma
    agendada e recorrente.

### O que uma sincronização remove { #what-a-sync-removes }

Em cada modo, uma sincronização remove os documentos que a sua fonte trouxe antes e não
lista mais: uma página tirada do site, um arquivo excluído da pasta do Drive, um
objeto removido do bucket. O log de sincronização os conta sob `removed`.

Ela não remove nada a menos que a listagem tenha sido **completa**. Um rastreamento que parou no seu
limite de páginas, ou não pôde ler uma das páginas, não viu o que ele não lista.
Essa execução mantém cada documento e diz isso na mensagem do log de sincronização. A próxima sincronização
com uma listagem completa remove o que não existe mais. Um documento que não pôde ser removido
conta como um arquivo que falhou, e a próxima sincronização tenta de novo.

Uma sincronização de uma fonte executa por vez. Uma sincronização iniciada enquanto outra sincronização da mesma
fonte ainda está executando não começa, e o seu log diz isso.

Apenas os próprios documentos da fonte são removidos. Um envio, ou um documento que outra
fonte trouxe para a mesma coleção, nunca é tocado. Quando duas fontes em
uma coleção listam o mesmo documento, ele fica até ambas pararem de listá-lo. Um
documento ingerido antes de a sua fonte registrar isto (setembro de 2026) é mantido até
uma sincronização da fonte listá-lo de novo.

Dois arquivos com o mesmo conteúdo são dois documentos. Uma sincronização substitui apenas o
documento no próprio endereço de um arquivo, nunca o documento de outro arquivo com os mesmos
bytes.

### O que uma segunda sincronização faz { #what-a-second-sync-does }

Uma sincronização depois da primeira faz tão pouco quanto a fonte permite:

- **Um arquivo inalterado custa um download, não um embedding.** O seu SHA-256 corresponde
  ao do documento armazenado, então ele é contado como `skipped` e nunca analisado ou
  com embedding feito de novo. Um arquivo Dropbox custa menos: o Dropbox relata um hash de conteúdo na
  listagem, e um arquivo cujo hash é o armazenado é pulado sem um
  download.
- **Um arquivo renomeado mostra o seu novo nome.** Um arquivo que a sincronização pula como inalterado
  toma o nome que a fonte relata agora, na base de conhecimento e nos resultados de
  busca, sem ser indexado de novo.
- **Uma fonte inalterada custa uma requisição.** Um conector que pode dizer em que o seu
  conteúdo inteiro está — o commit head de uma branch Git, o feed de mudanças de uma biblioteca SharePoint,
  o cursor de mudanças de uma pasta Dropbox — registra isso depois de cada execução que
  terminou com nada falhado. A próxima execução `new_only` ou `update_only` que
  encontra o mesmo valor, sob a mesma configuração, para antes de listar
  qualquer coisa: o seu log mostra nenhum arquivo processado, e ela não remove nada. Mudar a
  configuração, a coleção ou o modo faz a próxima execução ler tudo de
  novo, e `full` nunca para cedo.
- **Um arquivo que uma sincronização parada deixou pela metade é corrigido.** Um worker que parou
  depois de armazenar os vetores de um arquivo, e antes de registrá-los, os deixa não acompanhados.
  A próxima sincronização dessa fonte exclui o que nada acompanha e ingere o arquivo de
  novo, e ela não para cedo enquanto tal arquivo está esperando.

Uma execução com um arquivo que falhou não registra nenhum estado, então a próxima execução lê a fonte por
inteiro e tenta de novo.

### Cancelando uma sincronização { #cancelling-a-sync }

O console não tem botão de cancelar. Cancele uma sincronização em execução pela API com
`DELETE /api/v1/rag/sync/{sync_id}`, onde `sync_id` é o id do log de sincronização da
execução. Uma sincronização que não está executando é recusada.

A execução para antes do seu próximo arquivo, e o seu log fica `cancelled`. O que ela
ingeriu antes do cancelamento fica na coleção, e ela não remove nada,
porque ela não chegou ao resto da fonte. A fonte mantém o resultado da
sua última execução terminada, e a próxima sincronização lê a fonte como de costume.

## Agendamento { #schedule }

O campo `schedule_minutes` controla com que frequência a fonte sincroniza
automaticamente:

| Valor | Significado |
|-------|---------|
| `0` (ou `null`) | Apenas manual -- disparar via CLI ou UI |
| `30` | A cada 30 minutos |
| `120` | A cada 2 horas |
| `1440` | Uma vez por dia |

A API armazena `0` como `null` e recusa um valor negativo.

!!! warning "Um agendamento precisa do worker"

    O agendamento `dispatch-due-syncs` acorda a cada 60 segundos e enfileira uma sincronização
    para cada fonte que venceu, então `schedule_minutes` não faz nada sem
    o contêiner `worker` que `make dev` inicia. Sem ele, um gatilho manual (CLI,
    API ou a UI) enfileira a sua sincronização também, e a sincronização espera por um worker também.
    Uma fonte nunca tem duas sincronizações executando ao mesmo tempo.

## Configuração do Google Drive { #google-drive-setup }

### 1. Crie uma conta de serviço { #1-create-a-service-account }

1. Vá para o [Google Cloud Console](https://console.cloud.google.com/).
2. Crie um novo projeto (ou selecione um existente).
3. Habilite a **Google Drive API**.
4. Vá para **IAM & Admin > Service Accounts** e crie uma nova conta de
   serviço.
5. Crie uma chave JSON para a conta de serviço e baixe-a.

### 2. Compartilhe a sua pasta do Drive { #2-share-your-drive-folder }

1. Abra o Google Drive e navegue para a pasta que você quer sincronizar.
2. Clique em **Share** (Compartilhar) e adicione o endereço de e-mail da conta de serviço (ele se parece
   com `name@project.iam.gserviceaccount.com`).
3. Conceda pelo menos acesso **Viewer** (Leitor).

### 3. Dê a chave à fonte { #3-give-the-source-the-key }

Cole o conteúdo do arquivo de chave JSON no campo **Service Account
JSON** da fonte. Uma fonte `gdrive` executa na credencial que a sua própria configuração
carrega e em nada mais — não há alternativa de contingência para toda a implantação, porque ela
deixaria o `folder_id` de uma fonte decidir o que é listado sob a conta de
serviço do operador.

`GOOGLE_DRIVE_CREDENTIALS_FILE` em `.env` é apenas para o comando CLI `rag-sync-gdrive`.

### 4. Obtenha o ID da pasta { #4-get-the-folder-id }

O ID da pasta é o último segmento da URL da pasta do Google Drive:

```
https://drive.google.com/drive/folders/1abc123def456ghi
                                        ^^^^^^^^^^^^^^^
                                        This is the folder ID
```

### 5. Campos de configuração do conector Google Drive { #5-google-drive-connector-config-fields }

| Campo | Tipo | Exigido | Padrão | Descrição |
|-------|------|----------|---------|-------------|
| `folder_id` | string | Sim | -- | ID da pasta do Google Drive da URL |
| `include_subfolders` | boolean | Não | `true` | Incluir recursivamente arquivos de subpastas |

A própria conta de serviço **não** é um campo de configuração. Adicione-a ao Cofre como uma
credencial `gcp_service_account` e aponte a fonte para ela com `secret_id`: ela é
armazenada uma vez e referenciada por cada fonte que precisa dela, em vez de colada em
cada uma ([#937](https://github.com/vstorm-co/agenticos/issues/937)). Postá-la
sob `config` é recusado.

Um `folder_id` pode guardar apenas o que o Google emite — letras, dígitos, `-` e `_`.
Qualquer outra coisa é recusada quando a fonte é criada, porque o id é
interpolado na consulta do Drive e uma aspa simples nele amplia o que a consulta
lista.

Google Docs, Sheets, e Slides são automaticamente exportados para formatos
portáteis (PDF, XLSX, PPTX) durante o download. Um arquivo cujo nome no Drive contém separadores de caminho
é escrito como um arquivo dentro do diretório de sincronização, nunca no caminho
que o seu nome soletra.

## Configuração S3 / MinIO { #s3-minio-setup }

### 1. Configure o ambiente { #1-configure-the-environment }

Adicione as seguintes variáveis ao seu `.env`:

```bash
S3_RAG_ENDPOINT=https://s3.amazonaws.com   # or your MinIO URL, e.g. http://localhost:9000
S3_RAG_ACCESS_KEY=your-access-key
S3_RAG_SECRET_KEY=your-secret-key
S3_RAG_REGION=us-east-1                    # required for AWS, optional for MinIO
```

Para MinIO, o endpoint é tipicamente `http://minio:9000` (Docker) ou
`http://localhost:9000` (local).

O próprio `endpoint_url` de uma fonte é verificado como a URL inicial de uma fonte web, quando você
salva a fonte e de novo quando uma sincronização começa: um endereço loopback, link-local ou
de metadados de nuvem é sempre recusado, e um endpoint na rede privada,
como um contêiner MinIO, precisa que o seu host esteja listado em
[`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings). O
`S3_RAG_ENDPOINT` do operador não é verificado.

### 2. Campos de configuração do conector S3 { #2-s3-connector-config-fields }

| Campo | Tipo | Exigido | Padrão | Descrição |
|-------|------|----------|---------|-------------|
| `bucket` | string | Sim | -- | Nome do bucket S3 |
| `prefix` | string | Não | `""` | Prefixo de chave para limitar o escopo de sincronização (por exemplo, `documents/legal/`). Deixe vazio para o bucket inteiro. |

## Configuração de site { #website-setup }

Uma fonte `web` lê um site público, geralmente o site de documentação de um produto. Ela
não precisa de nenhuma credencial e nenhuma entrada no cofre. Dê a ela uma URL inicial, e ela ou
segue links dessa página ou lê as páginas que um sitemap lista.

```bash
uv run agenticos cmd rag-source-add \
  --name "Product docs" \
  --type web \
  --org 0c8f2b1e-... \
  --collection product-docs \
  --config '{"root_url": "https://docs.example.com/guide/", "max_depth": 3}' \
  --sync-mode new_only \
  --schedule 1440
```

### Campos de configuração do conector de site { #website-connector-config-fields }

| Campo | Tipo | Exigido | Padrão | Descrição |
|-------|------|----------|---------|-------------|
| `root_url` | string | Sim | -- | A página da qual o rastreamento começa. O seu host é o único host que a fonte lê. |
| `max_depth` | integer | Não | `2` | Quantos links de distância da URL inicial seguir, `0` a `10`. `0` lê apenas a página inicial. |
| `path_prefix` | string | Não | a pasta da URL inicial | Apenas páginas cujo caminho começa com isto são lidas. `https://docs.example.com/guide/intro` lê `/guide/` por padrão; defina `/` para o host inteiro. |
| `sitemap_url` | string | Não | -- | Ler as páginas que este sitemap lista em vez de seguir links. Ele deve estar no host da URL inicial, e usar `https://` quando a URL inicial usa. Um índice de sitemap é seguido para os seus sitemaps. |
| `max_pages` | integer | Não | `500` | O rastreamento para depois de ler este número de páginas, `1` a `5000`. |

### O que limita um rastreamento { #what-bounds-a-crawl }

- **Um host e um caminho.** Links para outros hosts, e para caminhos fora de
  `path_prefix`, não são seguidos. Um redirecionamento que os deixa também não é seguido. Uma URL inicial em `https://` nunca é deixada por `http://`: um link ou um
  redirecionamento para uma página em texto claro não é seguido.
- **A rede da implantação está fora de alcance.** Cada requisição — robots.txt, o
  sitemap, cada página e cada redirecionamento — é verificada contra a mesma política SSRF que
  webhooks e servidores MCP. Ela é enviada para o endereço que passou na verificação. Uma URL
  inicial que resolve para um endereço loopback, link-local ou de metadados de nuvem é sempre
  recusada quando você salva a fonte. Uma que resolve para um endereço privado também é
  recusada, a menos que o operador liste o seu host em
  [`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings).
- **robots.txt é obedecido** para sitemaps e páginas, incluindo `Crawl-delay` até
  dez segundos. O rastreador se identifica como `AgenticOS-Crawler`. Ele espera pelo
  menos meio segundo entre requisições, e uma página que diz `noindex` ou
  `nofollow` é honrada. Uma página que um sitemap ainda lista depois que ela diz
  `noindex`, ou depois que ela não existe mais, é removida da coleção.
- **Tamanho e tempo.** Uma página maior que 5 MB não é lida. O rastreamento para em
  `max_pages`. Uma sincronização para de ler o site depois de seis horas, e uma sincronização que
  parou não remove nada.

Cada página é armazenada como um documento Markdown guardando o seu texto e a URL de onde ela veio,
sem a sua query string. Navegação, cabeçalhos, rodapés e scripts são deixados de fora. Uma página tem embedding refeito
apenas quando o seu texto muda. Uma nova data/hora de build ou script de rastreamento na marcação
não conta como uma mudança.

### Quem pode ler o que ele importa { #who-can-read-what-it-imports }

Uma fonte de site não tem nenhuma credencial, então o seu alcance é o que o site mostra para qualquer um
na internet. Ela nunca passa de um login. Tudo que ela importa é buscável por
todos que podem buscar a coleção que ela alimenta, como com qualquer outra fonte. Veja
[quem acaba capaz de ler o que uma fonte ingeriu](../file-processing.md#who-ends-up-able-to-read-what-a-source-ingested).

Apenas páginas HTML são importadas. Um PDF ou outro arquivo vinculado de uma página não é
baixado.

## Configuração de repositório Git { #git-repository-setup }

Uma fonte `git` lê a documentação de um repositório sobre HTTPS — GitHub, GitLab ou
qualquer outro host que serve git sobre HTTPS. Ela precisa da URL de clone e um token de
acesso, não da API de qualquer plataforma.

### 1. Emita um token para o único repositório { #1-issue-a-token-for-the-one-repository }

**O alcance de um token é o alcance da fonte.** Tudo que a fonte ingere se torna
buscável por quem quer que possa ler a coleção, então um token que pode ler cada
repositório privado que o seu proprietário pode é um token que pode publicar todos eles para esse
público. Veja [quem acaba capaz de ler o que uma fonte
ingeriu](../file-processing.md#who-ends-up-able-to-read-what-a-source-ingested).

- **GitHub:** um token de acesso pessoal refinado, *Only select repositories* (Apenas repositórios selecionados),
  com o único repositório, e **Contents: Read-only** (Conteúdos: Somente leitura) como a sua única permissão.
- **GitLab:** um token de acesso de projeto no único projeto, papel **Reporter**, escopo
  apenas **`read_repository`**.

Dê a ele uma data de expiração. Quando ele expirar, a próxima sincronização da fonte falha com *o
repositório recusou o token da fonte*, e a correção é um novo token no mesmo
segredo do cofre.

### 2. Adicione-o ao Cofre { #2-add-it-to-the-vault }

Adicione o token ao Cofre como um **Git access token** (token de acesso Git), com o **host** ao qual ele
pertence: `github.com`, `gitlab.com`, ou o seu próprio servidor como
`git.example.com:8443`. Um host com letras não ASCII é inserido na sua forma codificada,
como `xn--bcher-kva.example` para `bücher.example`. Depois escolha o token
no passo de credencial da fonte. Ele é enviado
como um cabeçalho HTTP `Authorization`, nunca na URL, e nunca em uma linha de comando que
outro processo pode ler.

**O host é do token, não da fonte.** Quem quer que edite uma fonte escolhe
a sua URL de repositório, e um token é enviado apenas para o host com o qual ele foi adicionado. Então
editar uma fonte não pode mirar o token da organização em outro servidor, e nenhum
outro tipo de chave, como a chave de API de um provedor de modelo, pode ser escolhido para uma fonte Git
de forma alguma.

### 3. Campos de configuração do conector Git { #3-git-connector-config-fields }

| Campo | Tipo | Exigido | Padrão | Descrição |
|-------|------|----------|---------|-------------|
| `repository_url` | string | Sim | -- | A URL de clone HTTPS, por exemplo `https://github.com/acme/handbook.git`. Não há nome de usuário nem token nela. |
| `branch` | string | Não | `main` | A branch a ler. |
| `path_prefix` | string | Não | -- | Um diretório dentro do repositório, por exemplo `docs`. Deixe vazio para o repositório inteiro. |
| `include` | lista de strings | Não | `**/*.md`, `**/*.txt` | Quais arquivos ingerir, como padrões no estilo `.gitignore` relativos a `path_prefix`. |

O padrão é documentação, não a árvore inteira: o código-fonte de um repositório não é
um corpus, e ingeri-lo enche uma base de conhecimento com código que ninguém pediu para
buscar. Adicione um padrão como `**/*.pdf` para outro formato que o analisador da coleção
lê. Um padrão não pode começar com `!`.

Cada arquivo é um documento cujo endereço é
`git://<host>/<owner>/<repo>@<branch>/<path>`, com `:<port>` depois do host quando
a porta não é 443. A branch é parte do endereço, então duas fontes lendo duas
branches de um repositório para uma coleção mantêm documentos separados.

### 4. O que uma sincronização transfere { #4-what-a-sync-transfers }

A primeira requisição de cada sincronização é `git ls-remote` para a branch — cerca de um
quilobyte. Quando o commit head não mudou desde a última execução limpa, a sincronização
para ali. Quando ele mudou, o conector faz um clone raso, parcial, esparso:
um commit, e apenas os arquivos que os padrões de inclusão correspondem. A documentação de um monorepo
portanto custa a sua documentação, não a sua árvore de código-fonte.

Antes de o clone escrever qualquer coisa no disco do worker, o conector mede
cada arquivo que ele escreveria. Um arquivo acima do teto de documento da base de conhecimento
(`MAX_UPLOAD_SIZE_MB`, 100 MiB por padrão), ou mais de 512 MB de arquivos no total, é
recusado, e nada é escrito.

Links simbólicos e submódulos não são seguidos, e um link não é ingerido como um
documento.

### Regras de rede { #network-rules }

A URL deve ser `https://`. O seu host é resolvido uma vez e verificado como qualquer outro
endereço que um tenant escolhe: um host que resolve para um endereço privado, loopback ou
link-local é recusado quando a fonte é salva e de novo quando ela sincroniza,
e o git se conecta apenas aos endereços que essa verificação aprovou. O operador pode admitir
um host na rede da implantação com
[`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings). Redirecionamentos não são
seguidos. Uma implantação atrás de um proxy de saída (`HTTPS_PROXY`) continua usando-o; o
proxy então resolve o host ele mesmo.

A imagem do worker envia `git`. Um worker construído de outra imagem precisa de `git`
2.37 ou mais novo no seu `PATH`.

## Configuração do SharePoint e OneDrive { #sharepoint-and-onedrive-setup }

Uma fonte `sharepoint` lê uma biblioteca de documentos por meio do Microsoft Graph: a
biblioteca de um site SharePoint, ou o OneDrive de uma pessoa, que o Microsoft 365 mantém como um
site próprio. Ela pode ler a biblioteca inteira ou uma pasta nela. Ela entra
como um registro de app Microsoft Entra que um administrador do seu tenant cria
uma vez.

### 1. Registre um app no Microsoft Entra { #1-register-an-app-in-microsoft-entra }

No [centro de administração do Microsoft Entra](https://entra.microsoft.com), abra
**App registrations → New registration** (Registros de app → Novo registro). Dê a ele um nome como *AgenticOS
sync*, mantenha **Accounts in this organizational directory only** (Contas apenas neste diretório organizacional), e deixe a
URI de redirecionamento vazia. A fonte entra como o próprio app, não como uma pessoa.

Do **Overview** (Visão geral) do app, anote o **Application (client) ID** e o
**Directory (tenant) ID**. Sob **Certificates & secrets** (Certificados e segredos), adicione um segredo de cliente
e copie o seu **Value** (Valor). O valor é mostrado uma vez. O *ID* do segredo não é o que
a fonte precisa.

### 2. Conceda a ele um site, não o tenant { #2-grant-it-one-site-not-the-tenant }

**O alcance do app é o alcance da fonte.** Tudo que a fonte ingere se torna
buscável por todos que podem ler a coleção que ela alimenta. Veja [quem acaba capaz
de ler o que uma fonte
ingeriu](../file-processing.md#who-ends-up-able-to-read-what-a-source-ingested).

Sob **API permissions** (Permissões de API), adicione a permissão de **aplicação** do Microsoft Graph
**`Sites.Selected`** e conceda consentimento de administrador para ela. Por conta própria, `Sites.Selected`
não lê nada. Um administrador então concede ao app acesso de leitura ao único site que
a fonte lê:

```http
POST https://graph.microsoft.com/v1.0/sites/{site-id}/permissions
Content-Type: application/json

{
  "roles": ["read"],
  "grantedToIdentities": [
    {"application": {"id": "<client-id>", "displayName": "AgenticOS sync"}}
  ]
}
```

Essa chamada precisa de `Sites.FullControl.All`, então um administrador a faz do Graph
Explorer ou com `Grant-PnPAzureADAppSitePermission` do PnP PowerShell, e não
com o próprio app. `GET https://graph.microsoft.com/v1.0/sites/contoso.sharepoint.com:/sites/HR?$select=id`
responde o id do site. Um OneDrive é concedido da mesma forma, por meio do seu site:
`contoso-my.sharepoint.com:/personal/jane_contoso_com`.

!!! danger "`Files.Read.All` ou `Sites.Read.All` torna cada biblioteca no tenant legível"

    Essas permissões são consentidas para todo o tenant. Uma fonte com elas ainda lê
    apenas a biblioteca que ela referencia. Mas quem quer que possa editar a fonte pode apontar a sua URL de site
    para qualquer site ou OneDrive na organização, e a próxima sincronização torna essa
    biblioteca buscável por todos que podem ler a coleção. Nada neste
    produto pode dizer qual permissão o app recebeu, porque um token não
    diz. Use `Sites.Selected`, e conceda um app por público.

### 3. Adicione-o ao Cofre { #3-add-it-to-the-vault }

Adicione o app ao Cofre como um **Microsoft Entra app**: o id do tenant (ou o
domínio do tenant, como `contoso.onmicrosoft.com`), o id do cliente e o valor do segredo de
cliente. Depois escolha-o no passo de credencial da fonte. O segredo é enviado
apenas para `login.microsoftonline.com`, para entrar.

Um segredo de cliente expira, depois de dois anos no máximo. Quando ele expirou, a próxima
sincronização falha com *Microsoft Entra refused the app registration's credentials
(invalid_client)* (o Microsoft Entra recusou as credenciais do registro do app). Adicione um novo segredo ao app e substitua o valor no mesmo
segredo do cofre. Cada fonte que o usa pega o novo valor na sua próxima sincronização.

### 4. Campos de configuração do conector SharePoint { #4-sharepoint-connector-config-fields }

| Campo | Tipo | Exigido | Padrão | Descrição |
|-------|------|----------|---------|-------------|
| `site_url` | string | Sim | -- | O site, por exemplo `https://contoso.sharepoint.com/sites/HR`, ou um OneDrive, por exemplo `https://contoso-my.sharepoint.com/personal/jane_contoso_com`. Apenas o site: uma URL de biblioteca ou página copiada do navegador é recusada. |
| `library` | string | Não | a biblioteca padrão do site | O nome da biblioteca como o SharePoint o mostra, por exemplo `Documents`. Um OneDrive tem apenas a sua biblioteca padrão. |
| `folder_path` | string | Não | -- | Uma pasta dentro da biblioteca, por exemplo `Policies/HR`. Deixe vazio para a biblioteca inteira. |
| `include_subfolders` | boolean | Não | `true` | Se ler as pastas abaixo de `folder_path`. |
| `extensions` | lista de strings | Não | `.pdf`, `.docx`, `.md`, `.txt` | Quais tipos de arquivo ingerir. Adicione `.pptx`, `.xlsx` ou outro tipo apenas se o analisador da coleção o lê: um arquivo que o analisador não pode ler conta como um arquivo que falhou em cada sincronização. |

Cada arquivo é um documento cujo endereço é `sharepoint://<drive-id>/<item-id>`.
O endereço segue o arquivo, não o seu caminho, então um arquivo que é renomeado ou movido
dentro da biblioteca mantém o seu documento. A próxima sincronização que lista o arquivo mostra
o seu novo nome.

Blocos de anotações OneNote e arquivos de outros tipos não são ingeridos.

### 5. O que uma sincronização transfere { #5-what-a-sync-transfers }

Cada sincronização começa com o feed de mudanças do Microsoft Graph para a biblioteca. Quando
nada na biblioteca mudou desde a última execução limpa, a sincronização para
ali: uma requisição e nenhuma listagem. O feed cobre a biblioteca inteira, porque
o Graph o oferece apenas para a raiz de uma biblioteca. Uma mudança em outra pasta da mesma
biblioteca portanto faz a próxima sincronização listar a pasta da fonte de novo.

Quando algo mudou, a sincronização lista a pasta e baixa cada arquivo dos
tipos configurados. Um arquivo cujo conteúdo não mudou é então pulado antes de
ter embedding feito, então apenas arquivos novos e mudados custam um embedding. Um arquivo é
baixado do próprio Microsoft Graph (o `contentStream` do item), com o
token do app. O endereço de download pré-autenticado do SharePoint não é usado: um
tenant já pode recusá-lo, e a Microsoft o aposenta em 1 de abril de 2027. Um arquivo
acima do teto de documento da base de conhecimento (`MAX_UPLOAD_SIZE_MB`, 100 MiB por padrão)
não é baixado e conta como um arquivo que falhou.

O Graph desacelera um cliente que lê rapidamente. Uma requisição que o Graph limita
(HTTP 429) ou que falha com um 5xx ou um erro de rede é tentada quatro vezes no total,
e a sincronização espera tanto quanto o `Retry-After` do Graph pede, até um minuto. Uma pasta
que ainda não pode ser listada é nomeada no log de sincronização, e essa sincronização não remove
nada, porque os arquivos nessa pasta não foram vistos. Os arquivos nas outras
pastas ainda são ingeridos.

Um arquivo excluído depois da listagem e antes do seu download é removido como um arquivo
que a listagem não indicou.

### Rede { #network }

O worker precisa de HTTPS de saída para `login.microsoftonline.com` e
`graph.microsoft.com`. Ele não se conecta aos hosts `*.sharepoint.com` do seu tenant. Nada que o
editor de uma fonte digita se torna um endereço ao qual o worker se conecta: a URL do site é
apenas um nome que o Graph consulta. As nuvens nacionais da Microsoft, como US Government e
China, usam outros hosts e não são suportadas.

## Configuração do Dropbox { #dropbox-setup }

Uma fonte `dropbox` lê uma ou mais pastas de uma conta Dropbox por meio da
API do Dropbox. Ela entra como um app Dropbox que um administrador da organização cria uma vez,
com a autorização que uma conta Dropbox deu ao app. Ela lê o próprio Dropbox dessa
conta (**Personal**) ou, para um membro de uma equipe Dropbox, as
pastas compartilhadas da equipe (**Team space**).

### 1. Crie um app Dropbox { #1-create-a-dropbox-app }

1. Abra o [Dropbox App Console](https://www.dropbox.com/developers/apps) e
   clique em **Create app** (Criar app).
2. Escolha **Scoped access** (Acesso com escopo).
3. Escolha o tipo de acesso que o app precisa:
    - **App folder** (Pasta do app): o app vê apenas a sua própria pasta, `Apps/<app name>` na
      conta. Use-o quando você pode colocar os documentos ali.
    - **Full Dropbox** (Dropbox completo): o app vê tudo que a conta autorizadora pode abrir,
      incluindo pastas compartilhadas. Uma fonte Team space precisa deste tipo.
4. Nomeie o app e clique em **Create app**.

Você não pode mudar o tipo de acesso depois que o app é criado.

!!! danger "O alcance do app é o alcance da fonte"

    Tudo que a fonte ingere se torna buscável por todos que podem ler a
    coleção que ela alimenta. Um app Full Dropbox lê tudo que a conta
    autorizadora pode abrir, e quem quer que edite a fonte escolhe as pastas. Use acesso App
    folder quando você puder. Caso contrário, autorize com uma conta que pode
    abrir apenas o que a coleção deve guardar. Veja [quem acaba capaz de ler o que
    uma fonte ingeriu](../file-processing.md#who-ends-up-able-to-read-what-a-source-ingested).

### 2. Dê a ele três permissões { #2-give-it-three-permissions }

Na aba **Permissions** (Permissões) do app, marque estas três permissões, depois clique em
**Submit** (Enviar):

| Permissão | Para o que a fonte a usa |
|---|---|
| `files.metadata.read` | Listar pastas e arquivos |
| `files.content.read` | Baixar arquivos e exportar documentos Paper |
| `account_info.read` | Encontrar o espaço da equipe, e o nome da própria pasta da conta |

O Cofre pede ao Dropbox todas as três quando você autoriza, então marque todas as três antes de
você autorizar. Uma permissão marcada depois não é parte de uma autorização anterior:
autorize a credencial de novo a partir do Cofre.

### 3. Registre a URI de redirecionamento { #3-register-the-redirect-uri }

No Cofre, clique em **Add a key** (Adicionar uma chave) e escolha o tipo **Dropbox app**. O diálogo mostra
uma **Redirect URI**, `<FRONTEND_URL>/api/secrets/dropbox/callback`. Na aba **Settings** (Configurações) do app,
adicione-a sob **OAuth 2 → Redirect URIs**, exatamente como o Cofre
a mostra. O Dropbox envia o navegador de volta apenas para um endereço registrado ali.

O Dropbox aceita um endereço `http` apenas para `localhost`. Uma implantação servida sobre
`http` puro em outro host não pode autorizar a partir do Cofre. Sirva-a sobre
`https`, ou cole um token de refresh em vez disso, como descrito em
[Autorizando um app Dropbox](../secrets.md#authorizing-a-dropbox-app).

### 4. Deixe mais contas autorizá-lo { #4-let-more-accounts-authorize-it }

Um novo app está em status de desenvolvimento, e o Dropbox deixa apenas um pequeno número de
contas autorizá-lo. Depois disso, cada nova conta recebe *This app has reached its
user limit* (Este app alcançou o seu limite de usuários) no Dropbox. Na aba **Settings** do app, clique em **Enable additional
users** (Habilitar usuários adicionais) ao lado de **Development users** (Usuários de desenvolvimento) antes de outros membros autorizá-lo.

### 5. Autorize-o a partir do Cofre { #5-authorize-it-from-the-vault }

1. No diálogo do Cofre, insira um nome para a credencial, e a **App key** e
   **App secret** da aba **Settings** do app.
2. Clique em **Authorize with Dropbox** (Autorizar com Dropbox). Entre no Dropbox como a conta que a fonte
   lê, e permita o app.
3. De volta no Cofre, o diálogo diz **Authorized with Dropbox** (Autorizado com Dropbox). Verifique o nome
   e clique em **Salvar**.

A credencial existe apenas depois que você clica em **Salvar**.
[Autorizando um app Dropbox](../secrets.md#authorizing-a-dropbox-app) diz o que
**Cancel** (Cancelar), uma aba fechada e uma autorização que falhou fazem, e como autorizar uma
credencial de novo.

Depois crie a fonte e escolha esta credencial no seu passo de credencial. Clique em
**Test connection** para verificar as pastas antes de você salvar.

### 6. Campos de configuração do conector Dropbox { #6-dropbox-connector-config-fields }

| Campo | Tipo | Exigido | Padrão | Descrição |
|-------|------|----------|---------|-------------|
| `folders` | lista de strings | Sim | -- | As pastas a ler, uma por linha no assistente, cada uma começando com `/`, por exemplo `/Handbook`. `/` é o espaço inteiro. No máximo 20. |
| `space` | `personal` ou `team` | Não | `personal` | **Personal** lê o próprio Dropbox da conta. **Team space** lê as pastas compartilhadas da equipe. |
| `include_subfolders` | boolean | Não | `true` | Também ler as pastas dentro de cada pasta, em qualquer profundidade. |
| `include` | lista de strings | Não | `*.pdf`, `*.docx`, `*.md`, `*.txt`, `*.paper` | Quais arquivos ler. Veja [Padrões de inclusão e exclusão](#include-and-exclude-patterns). |
| `exclude` | lista de strings | Não | -- | Quais arquivos deixar de fora, e quais pastas não entrar. |

### Pastas e caminhos { #folders-and-paths }

Digite cada pasta como um caminho que começa com `/`. Maiúsculas são ignoradas, então uma pasta
listada duas vezes em dois casos é recusada. IDs e namespaces do Dropbox (`id:`, `ns:`)
também são recusados: indique pastas por caminho.

`/` é o espaço inteiro. Para um app com acesso App folder, `/` é a própria pasta do app,
que não guarda nada até você colocar arquivos nela.

Em **Personal**, digite caminhos como o Dropbox os mostra. Em uma conta de equipe, o Dropbox
mostra a sua própria pasta sob o seu nome, então um caminho pode começar com ele, por exemplo
`/Jane Doe/Handbook`. A fonte tenta o caminho como você o digitou primeiro. Quando
o Dropbox não tem nenhuma pasta nesse caminho, a fonte consulta a própria pasta da conta
e tenta o caminho sem o seu nome, por exemplo `/Handbook`. Essa consulta precisa de
`account_info.read`. Sem ela, apenas o caminho como digitado é tentado.

Quando duas pastas configuradas se sobrepõem, por exemplo `/Policies` e `/Policies/HR`, a
sincronização percorre as pastas compartilhadas duas vezes. Cada arquivo ainda é lido uma vez, e um padrão de caminho
o corresponde relativo à pasta configurada que o listou primeiro.

### Espaço Personal e Team { #personal-and-team-space }

**Personal** lê o próprio Dropbox da conta, incluindo os arquivos no seu topo.

**Team space** lê as pastas compartilhadas da equipe e quaisquer arquivos no topo do
espaço da equipe. `/` é o topo do espaço da equipe, por exemplo `/Marketing` é uma pasta de equipe.
A própria pasta da conta é listada ali também, e Team space a deixa de fora,
qualquer que seja o seu nome. Uma pasta configurada que é a própria pasta da conta, ou está
dentro dela, é recusada. Leia-a com uma fonte Personal e o mesmo caminho.

Em uma equipe que não tem espaço de equipe separado, onde pastas de equipe ficam dentro da própria pasta de cada
membro, Team space lê o mesmo que Personal.

Ambos os espaços leem com o acesso da conta autorizadora:

- Uma fonte vê apenas o que essa conta pode abrir. Uma pasta que a conta não pode
  abrir é pulada.
- No Dropbox, a autorização termina quando o membro sai da equipe ou é
  suspenso, ou quando um administrador de equipe desconecta o app. A fonte então para de
  ler.
- Conteúdo que é compartilhado com a conta mas não adicionado ao seu Dropbox não é
  lido.

Uma fonte Team space precisa:

- Um app com acesso **Full Dropbox**.
- Uma autorização que inclui `account_info.read`. Uma credencial autorizada
  sem ela, como um token de refresh colado de um app que não tinha a
  permissão, falha com uma mensagem que referencia a permissão. Marque-a na aba **Permissions**
  do app, envie, e autorize a credencial de novo.

Um arquivo pertence ao espaço cuja listagem o retorna. Quando você muda o **Space** de uma fonte,
a próxima sincronização lê a fonte de novo. Um arquivo listado em ambos os espaços
mantém o seu documento. Um documento que o novo espaço não lista é removido, mas
apenas depois de uma listagem completa.

!!! note "Não suportado"

    Um app vinculado à equipe, um que um administrador conecta para a equipe inteira com permissões
    de equipe, não é suportado. Uma fonte sempre é lida como um membro, nunca
    a equipe inteira como um administrador.

### Padrões de inclusão e exclusão { #include-and-exclude-patterns }

Cada lista toma um padrão por linha. Maiúsculas são ignoradas.

- Um padrão **sem** `/` corresponde ao nome de um arquivo ou pasta em qualquer profundidade:
  `*.pdf` corresponde a cada PDF, e `Archive` corresponde a cada pasta chamada Archive.
- Um padrão **com** `/` corresponde ao caminho abaixo da pasta configurada:
  `Policies/**/*.md` corresponde aos arquivos Markdown em qualquer lugar sob `Policies`.

Um arquivo que corresponde a um padrão de exclusão não é lido. Uma pasta que corresponde a um padrão de
exclusão não é acessada, então nada abaixo dela é listado:

| Padrão de exclusão | Efeito |
|---|---|
| `Archive` | Cada pasta chamada `Archive`, em qualquer profundidade, não é acessada. |
| `Archive/**` | Os arquivos sob a pasta `Archive` no topo da pasta configurada não são lidos, e as suas subpastas não são acessadas, mas a sincronização ainda lista a própria pasta `Archive`. Para pulá-la inteiramente, use `Archive`, que também pula pastas mais profundas desse nome. |
| `*.tmp` | Arquivos terminando em `.tmp` não são lidos. |

Um padrão não pode começar com `!` ou `#`. Uma lista guarda no máximo 100 padrões, cada um no
máximo 200 caracteres, sem segmentos `..`. Adicione um tipo a `include` apenas se o
analisador da coleção o lê: um arquivo que o analisador não pode ler falha em cada sincronização.

### O que uma sincronização lê e transfere { #what-a-sync-reads-and-transfers }

Cada arquivo é um documento cujo endereço é `dropbox://<file id>`. O id segue o
arquivo, então um arquivo que é renomeado ou movido mantém o seu documento e mostra o seu novo
nome.

Cada sincronização começa com o feed de mudanças do Dropbox, um cursor por pasta configurada.
Quando nenhuma pasta mudou desde a última execução limpa, a sincronização para ali: uma
requisição por pasta, e uma mais em Team space para encontrar o espaço da equipe. Quando
algo mudou, a sincronização lista as pastas. Um arquivo cujo hash de conteúdo está
inalterado é pulado sem um download.

Documentos **Dropbox Paper** são lidos como Markdown e armazenados como `<name>.md`. O Paper
salva uma edição no seu arquivo algum tempo depois que você para de digitar, então uma edição pode chegar
à sincronização uma execução depois. Um documento Paper é lido apenas quando ele é um arquivo `.paper`
no Dropbox. Em um espaço de equipe, isto precisa que a equipe armazene documentos Paper como arquivos.

Outros documentos que abrem apenas no navegador, como Google Docs ou arquivos do Office
criados no Dropbox, não podem ser baixados. Quando os seus padrões de inclusão selecionam
um, ele falha por conta própria e o log de sincronização o referencia. Deixe-o de fora com um padrão de
exclusão.

Também:

- Links simbólicos não são seguidos.
- Um arquivo acima do teto de documento da base de conhecimento (`MAX_UPLOAD_SIZE_MB`, 100 MiB por
  padrão) não é baixado e conta como um arquivo que falhou.
- Um arquivo cujo nome é mais longo que 255 bytes falha por conta própria. Uma letra fora de
  ASCII toma dois a quatro bytes, então tal nome pode ser mais curto que 255 letras.
- Uma requisição que o Dropbox limita (HTTP 429), ou que falha com um 5xx ou um
  erro de rede, é tentada quatro vezes no total. A sincronização espera tanto quanto o Dropbox
  pede, até cinco minutos.
- Uma pasta abaixo de uma pasta configurada que não pode ser listada é nomeada no log de
  sincronização, e essa sincronização não remove nada. Uma pasta configurada que não pode ser listada
  falha a sincronização.

### Rede { #network }

O worker precisa de HTTPS de saída para `api.dropboxapi.com` e
`content.dropboxapi.com`. O navegador da pessoa que autoriza o app vai para
`www.dropbox.com`. Nada que o editor de uma fonte digita se torna um endereço ao qual o worker
se conecta, e redirecionamentos não são seguidos.

## Referência de API { #api-reference }

Todos os endpoints de fonte de sincronização vivem sob `/api/v1/rag/sync/`. Listar exige
`collections:view` e tudo que muda uma fonte exige `collections:edit`.
Não há papel de administrador nisso. Os parágrafos abaixo dizem quais fontes cada um
acessa. Veja
[quem pode ter acesso a uma coleção](../file-processing.md#who-may-reach-a-collection).

`GET /api/v1/rag/sync/sources` lista todas as fontes, incluindo modelos não atribuídos, apenas com `connections:manage`. Caso contrário ele lista fontes alimentando bases legíveis. Criar, desanexar, editar, excluir ou clonar um modelo não atribuído exige **Manage connections** (Gerenciar conexões). Fontes atribuídas exigem acesso de edição à sua base, incluindo quando gerenciadas por meio de `/org/integrations`; a permissão de organização dessa página não contorna o acesso à base. Clonar verifica a fonte e o alvo separadamente.

Edições de fonte validam endereços remotos antes de tomar locks de mutação. A escrita com lock verifica a revisão validada e recusa mudanças obsoletas. Sincronizações enfileiradas verificam novamente o seu alvo original antes da ingestão. Purgas de conta e organização usam as mesmas cercas de propriedade e desmonte que excluir uma base; ingestão CLI também registra proveniência e participa dessas cercas.

Histórico de sincronização mantém a organização iniciadora e a base alvo depois que uma fonte é excluída. Uma execução sem fonte é visível apenas com propriedade provada e acesso a essa base. Logs legados sem fonte sem propriedade provada são ocultados, nunca atribuídos por um nome de coleção compartilhado.

### CRUD de fontes de sincronização { #sync-sources-crud }

| Método | Endpoint | Descrição |
|--------|----------|-------------|
| `GET` | `/api/v1/rag/sync/sources` | Listar fontes de sincronização (todas elas com `connections:manage`) |
| `POST` | `/api/v1/rag/sync/sources` | Criar uma nova fonte de sincronização |
| `PATCH` | `/api/v1/rag/sync/sources/{id}` | Atualizar uma fonte de sincronização existente |
| `DELETE` | `/api/v1/rag/sync/sources/{id}` | Excluir uma fonte de sincronização |
| `POST` | `/api/v1/rag/sync/sources/{id}/trigger` | Disparar manualmente uma sincronização |

### Conectores e logs { #connectors-logs }

| Método | Endpoint | Descrição |
|--------|----------|-------------|
| `GET` | `/api/v1/rag/sync/connectors` | Listar tipos de conector disponíveis com esquemas de configuração |
| `GET` | `/api/v1/rag/sync/logs` | Listar histórico de sincronização (filtrável por `collection_name`) |
| `DELETE` | `/api/v1/rag/sync/{sync_id}` | Cancelar uma sincronização em execução (veja [Cancelando uma sincronização](#cancelling-a-sync)) |
| `POST` | `/api/v1/kb/{kb_id}/sync-sources/check` | Testar uma conexão antes de salvar uma fonte em uma base de conhecimento; precisa de acesso de escrita à base. Não armazena nada |
| `POST` | `/api/v1/org/integrations/check` | O mesmo teste para uma integração, com `connections:manage` |

Um teste de conexão toma `connector_type`, `config` e `secret_id`, e responde
`ok` e `findings`, as frases que dizem o que falhou. SharePoint e Dropbox
podem ser testados; a listagem de conectores diz quais com `can_check`.

### Exemplo: criar uma fonte via API { #example-create-a-source-via-api }

```bash
curl -X POST http://localhost:8000/api/v1/rag/sync/sources \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Legal Drive",
    "connector_type": "gdrive",
    "collection_name": "legal",
    "config": {
      "folder_id": "1abc123def",
      "include_subfolders": true
    },
    "sync_mode": "new_only",
    "schedule_minutes": 120
  }'
```

### Exemplo: disparar uma sincronização via API { #example-trigger-a-sync-via-api }

```bash
curl -X POST http://localhost:8000/api/v1/rag/sync/sources/{source_id}/trigger \
  -H "Authorization: Bearer $TOKEN"
```

### Exemplo: verificar histórico de sincronização { #example-check-sync-history }

```bash
curl http://localhost:8000/api/v1/rag/sync/logs?limit=10 \
  -H "Authorization: Bearer $TOKEN"
```

### Exemplo: descobrir conectores disponíveis { #example-discover-available-connectors }

```bash
curl http://localhost:8000/api/v1/rag/sync/connectors \
  -H "Authorization: Bearer $TOKEN"
```

A resposta inclui o `config_schema` de cada conector, que o
frontend usa para renderizar formulários dinâmicos. Também é útil para construir
integrações programaticamente.

## Atualizando uma fonte { #updating-a-source }

Você pode atualizar qualquer subconjunto de campos em uma fonte existente com `PATCH`:

```bash
curl -X PATCH http://localhost:8000/api/v1/rag/sync/sources/{source_id} \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "sync_mode": "full",
    "schedule_minutes": 60,
    "is_active": false
  }'
```

Campos atualizáveis: `name`, `config`, `sync_mode`, `schedule_minutes`,
`is_active`, `collection_name`.

Um novo `collection_name` move a fonte para a base de conhecimento para a qual esse nome resolve
para a sua organização, na qual você deve ser capaz de escrever; `null` a desanexa de
qualquer base, e uma fonte sem base não sincroniza.

Defina `is_active` como `false` para pausar uma fonte sem excluí-la. Uma fonte pausada
não pode executar em um agendamento ou ser disparada pela API ou CLI. O
console desabilita o seu botão de sincronização. Um job enfileirado verifica de novo antes de baixar
arquivos e termina com um erro se a fonte foi pausada enquanto ele esperava. Pausar
não interrompe uma sincronização que já começou; defina `is_active` como `true`
para permitir novas sincronizações.

Ao resolver um nome de coleção, a base mais antiga na organização da fonte
vence, recorrendo a uma base com escopo de app. Tempos de criação iguais são ordenados por
id da base. A API recusa atribuir uma fonte por nome de coleção quando várias
bases elegíveis compartilham o tempo de criação mais antigo. Use uma base de conhecimento com um
nome de coleção único para remover essa ambiguidade.

## Monitorando operações de sincronização { #monitoring-sync-operations }

Cada sincronização cria uma entrada `SyncLog` com os seguintes campos:

| Campo | Descrição |
|-------|-------------|
| `source` | Tipo de conector ou `"local"` para ingestão CLI |
| `collection_name` | Coleção alvo |
| `status` | `running`, `done`, `error`, ou `cancelled` |
| `mode` | `full`, `new_only`, ou `update_only` |
| `total_files` | Número de arquivos descobertos |
| `ingested` | Ingeridos com sucesso (novos) |
| `updated` | Reingeridos com sucesso (substituídos) |
| `skipped` | Pulados (já presentes ou inalterados) |
| `failed` | Falharam ao ingerir, incluindo páginas ou arquivos que a listagem não pôde ler, e documentos que não puderam ser removidos |
| `removed` | Removidos porque a fonte não os lista mais (veja [o que uma sincronização remove](#what-a-sync-removes)) |
| `error_message` | O que deu errado, ou por que nada foi removido. Uma execução pode estar `done` e ainda ter uma mensagem, por exemplo quando um rastreamento parou no seu limite de páginas |
| `started_at` | Quando a sincronização começou |
| `completed_at` | Quando a sincronização terminou |

Veja logs via saída CLI ou a API:

```bash
curl http://localhost:8000/api/v1/rag/sync/logs?collection_name=legal&limit=5 \
  -H "Authorization: Bearer $TOKEN"
```

### A linha de uma fonte na base de conhecimento { #a-sources-row-in-the-knowledge-base }

A linha de uma fonte na aba **Sync** da base de conhecimento mostra a sua execução mais nova: executando
enquanto uma sincronização está em curso, depois como ela terminou. Um erro mostra o motivo dessa execução.
O histórico de sincronização da linha atualiza enquanto uma execução está em curso, sem recarregar a
página.

Quando o serviço recusa a credencial da fonte, a linha também diz *The
credential was refused on <date>. Fix it in the Vault.* (A credencial foi recusada em <date>. Corrija-a no Cofre.), com um link para o
Cofre. Fontes SharePoint e Dropbox relatam isto. A linha fica até uma sincronização
entrar de novo, ou até você escolher outra credencial para a fonte.

## Adicionando conectores personalizados { #adding-custom-connectors }

Para adicionar um novo tipo de conector (por exemplo, Notion, Confluence), veja
[Adicionar um conector de sincronização](./add-sync-connector.md).

A versão curta:

1. Crie uma classe herdando `BaseSyncConnector` em
   `app/services/rag/connectors/`.
2. Implemente `list_files()`, `_fetch()`, e opcionalmente `validate_config()`.
3. Declare `SECRET_KIND` — que tipo de segredo do cofre o autentica — e um
   `CONFIG_MODEL`, um modelo Pydantic dizendo como encontrar os documentos. A
   credencial nunca é um dos seus campos.
4. Registre-o em `CONNECTOR_REGISTRY` em
   `app/services/rag/connectors/__init__.py`.

Uma vez registrado, o conector aparece automaticamente na CLI, API,
e UI.

## Solução de problemas { #troubleshooting }

### "No sync sources configured" { #no-sync-sources-configured }

Você ainda não criou nenhuma fonte. Use `rag-source-add` (CLI) ou
`POST /api/v1/rag/sync/sources` (API) para criar uma.

### "Unknown connector type" { #unknown-connector-type }

O tipo de conector que você especificou não está em `CONNECTOR_REGISTRY`. Verifique
tipos disponíveis com `rag-sources` ou `GET /api/v1/rag/sync/connectors`.
Google Drive (`gdrive`) está disponível.
S3 (`s3`) está disponível.
Website (`web`) está disponível.
Git (`git`) está disponível.
SharePoint e OneDrive (`sharepoint`) está disponível.
Dropbox (`dropbox`) está disponível.

### Google Drive: "this source has no credential" { #google-drive-this-source-has-no-credential }

O `secret_id` da fonte está vazio, ou o segredo do cofre que ele indicou foi excluído.
Adicione o JSON da conta de serviço ao Cofre e escolha-o no passo de credencial da fonte
— `GOOGLE_DRIVE_CREDENTIALS_FILE` não substitui isso, e apenas o
comando CLI `rag-sync-gdrive` lê essa configuração.

### "A Google Drive source needs a service account credential" { #a-google-drive-source-needs-a-service-account-credential }

O `secret_id` referencia uma credencial do tipo errado — um par de chaves AWS, digamos. Uma fonte Drive
toma um `gcp_service_account` e uma fonte S3 um par `aws_credentials`; o
assistente oferece apenas os correspondentes, então isto é acessível pela API.

### Google Drive: "folder ID may contain only letters, digits, '-' and '_'" { #google-drive-folder-id-may-contain-only-letters-digits-and-_ }

O valor não é um id de pasta do Drive. Pegue-o da URL da pasta: ele é o último
segmento, e nada mais nessa URL pertence ao campo.

### Google Drive: "Cannot access folder" { #google-drive-cannot-access-folder }

Certifique-se de que você compartilhou a pasta com o e-mail da conta de serviço. A
conta de serviço precisa de pelo menos acesso Viewer.

### S3: "Cannot access bucket" { #s3-cannot-access-bucket }

Verifique que `S3_RAG_ACCESS_KEY`, `S3_RAG_SECRET_KEY`, e
`S3_RAG_ENDPOINT` estão definidos corretamente em `.env`. Para MinIO, certifique-se de que o
endpoint inclui a porta (por exemplo, `http://localhost:9000`).

### Website: "resolves to private/internal address" { #website-resolves-to-privateinternal-address }

A URL inicial, ou o sitemap, aponta para dentro da rede da implantação, ou o seu nome
resolve para lá. Uma fonte de site lê apenas endereços públicos, a menos que o operador
liste o host do site em
[`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings). Caso contrário,
publique as suas páginas em algum lugar público, ou envie os arquivos diretamente.

### Website: "The site's robots.txt could not be read, so it was not crawled" { #website-the-sites-robotstxt-could-not-be-read-so-it-was-not-crawled }

`/robots.txt` no host da URL inicial expirou ou respondeu com um erro de servidor
(5xx) três vezes seguidas. O rastreador não adivinha o que um robots.txt inacessível
permitiria, então a execução para. Um robots.txt faltante (404) ou um
proibido (403) significa nenhuma regra, e o rastreamento vai em frente.

### Website: "The start URL … did not lead to an HTML page" { #website-the-start-url-did-not-lead-to-an-html-page }

A URL inicial respondeu 404, redirecionou para outro host ou para fora de `path_prefix`,
ou serviu algo diferente de HTML. Abra-a em um navegador, depois use o endereço
em que ela termina como `root_url`.

### Website: "robots.txt does not allow the start URL" { #website-robotstxt-does-not-allow-the-start-url }

O site pede aos rastreadores para ficar fora desse caminho. Escolha uma URL inicial que o site
permite, ou peça ao proprietário do site para permitir `AgenticOS-Crawler`.

### Website: "… answered HTTP 403" ou "… could not be reached" { #website-answered-http-403-or-could-not-be-reached }

A página precisa de um login, ou o site recusou o rastreador. Ela falhou depois de três
tentativas se a resposta foi um timeout, 429 ou 5xx. Cada página assim conta como um
arquivo que falhou. Nada é removido nessa execução, porque as páginas atrás dela não foram
vistas.

### "The source could not be listed completely, so documents it may no longer hold were kept" { #the-source-could-not-be-listed-completely-so-documents-it-may-no-longer-hold-were-kept }

A listagem ficou incompleta: um rastreamento alcançou `max_pages`, algumas páginas não puderam ser
lidas, ou uma pasta SharePoint ou Dropbox não pôde ser listada. O que foi encontrado foi ingerido,
e nada foi removido. Para um site, eleve `max_pages`, ou estreite o rastreamento
com `path_prefix`, até uma execução terminar sem esta mensagem. Para SharePoint,
veja a entrada para essa pasta abaixo.

### Git: "The repository refused the source's token" { #git-the-repository-refused-the-sources-token }

O token expirou, foi revogado, ou não pode ler este repositório. Emita um novo
como descrito em [Configuração de repositório Git](#git-repository-setup) e substitua o
valor do segredo do cofre que a fonte usa; cada fonte usando esse segredo o pega
na sua próxima sincronização.

### Git: "The repository was not found, or the source's token cannot see it" { #git-the-repository-was-not-found-or-the-sources-token-cannot-see-it }

Verifique a URL de clone primeiro. Um repositório privado responde *not found* (não encontrado) em vez de
*forbidden* (proibido) para um token que não pode lê-lo, então um token refinado emitido para um
repositório diferente parece isto.

### Git: "The repository has no branch named …" { #git-the-repository-has-no-branch-named }

O campo `branch` referencia uma branch que o repositório não tem. O seu padrão é
`main`; a branch padrão de um repositório mais antigo pode ser `master`.

### Git: "… is … MB, and a synced file may be at most … MB" { #git-is-mb-and-a-synced-file-may-be-at-most-mb }

Um arquivo que os padrões de inclusão correspondem é maior que o teto de documento da base de conhecimento.
Estreite `include` ou `path_prefix` para que o arquivo seja deixado de fora. Nada foi
escrito para esta sincronização.

### Git: "… over the … MB one sync may check out" { #git-over-the-mb-one-sync-may-check-out }

Todos os arquivos que os padrões de inclusão correspondem são mais de 512 MB juntos. Estreite
`include` ou `path_prefix`, ou divida o repositório em mais de uma fonte,
cada uma com o seu próprio prefixo.

### Git: "This token was added for …, and the repository is on …" { #git-this-token-was-added-for-and-the-repository-is-on }

O repositório da fonte está em um host diferente daquele com o qual o seu token foi adicionado.
Ou a URL está errada, ou a fonte precisa de um token adicionado para esse host.
Nada foi enviado para o host do repositório.

### Git: "A Git source needs a Git access token" { #git-a-git-source-needs-a-git-access-token }

A fonte referencia um segredo de outro tipo, como uma chave de API. Adicione o token como um
**Git access token**, com o seu host, e escolha esse.

### "Another sync of this source is still running" { #another-sync-of-this-source-is-still-running }

Uma execução foi disparada enquanto outra execução da mesma fonte estava em progresso, então ela
não começou. A execução em progresso termina normalmente; dispare de novo depois dela se
a fonte mudou entretanto.

### Git: "… resolves to a private address" { #git-resolves-to-a-private-address }

O host do repositório resolve para dentro da rede da implantação, então a fonte é
recusada. Um servidor Git auto-hospedado em um endereço interno não pode ser acessado por uma
fonte de sincronização a menos que o operador liste o seu host em
[`OUTBOUND_PRIVATE_ALLOWLIST`](../configuration.md#project-settings).

### Git: "git is not installed on this worker" { #git-git-is-not-installed-on-this-worker }

O worker executa a partir de uma imagem sem `git`. O `backend/Dockerfile` enviado
o instala; uma imagem personalizada precisa que ele seja adicionado.

### Git: uma sincronização terminou sem arquivos processados { #git-a-sync-finished-with-no-files-processed }

O commit head da branch é aquele que a última execução limpa leu, sob a mesma
configuração, então não havia nada a fazer. Mude a fonte para `full` por uma execução
para ler tudo de novo independentemente.

### SharePoint: "Microsoft Entra refused the app registration's credentials (…)" { #sharepoint-microsoft-entra-refused-the-app-registrations-credentials }

O Microsoft Entra não logou o app. `invalid_client` geralmente significa que o segredo de cliente
expirou ou o cofre guarda o ID do segredo em vez do seu valor.
`unauthorized_client` ou `invalid_request` geralmente significa que o id do tenant ou o
id do cliente está errado. Verifique os três valores contra o **Overview** e
**Certificates & secrets** do app, e substitua-os no segredo do cofre.

### SharePoint: "Microsoft Graph did not accept the app's token for …" { #sharepoint-microsoft-graph-did-not-accept-the-apps-token-for }

O app entrou, mas o seu token não carrega nenhuma permissão do Microsoft Graph. Adicione a
permissão de **aplicação** `Sites.Selected`, não uma delegada, e conceda consentimento de
administrador, como descrito no [passo 2](#2-grant-it-one-site-not-the-tenant).

### SharePoint: "Microsoft Graph denied the app access to … (accessDenied)" { #sharepoint-microsoft-graph-denied-the-app-access-to-accessdenied }

O app tem `Sites.Selected` mas nenhuma concessão neste site. Conceda a ele `read` no
site, como descrito no [passo 2](#2-grant-it-one-site-not-the-tenant). Se ele referencia uma
pasta abaixo da pasta da fonte, essa pasta tem permissões próprias que
excluem o app. O resto da biblioteca foi ingerido e nada foi removido.

### SharePoint: "There is no SharePoint site at …, or the app cannot see it" { #sharepoint-there-is-no-sharepoint-site-at-or-the-app-cannot-see-it }

Verifique a URL do site primeiro: ela é o próprio endereço do site, como
`https://contoso.sharepoint.com/sites/HR`, não uma biblioteca ou página dentro dele. Com
`Sites.Selected`, um site no qual o app não tem concessão também pode responder desta forma.

### SharePoint: "The site has no document library named …" { #sharepoint-the-site-has-no-document-library-named }

A mensagem lista as bibliotecas que o app pode ver. Copie um desses nomes para
`library`, ou deixe `library` vazio para a biblioteca padrão do site. A biblioteca
padrão é nomeada no idioma do site, como *Documents* ou *Dokumente*.

### SharePoint: "The library has no folder …" ou "… is a file, not a folder" { #sharepoint-the-library-has-no-folder-or-is-a-file-not-a-folder }

`folder_path` não referencia uma pasta na biblioteca. Ele é relativo ao
nível superior da biblioteca, por exemplo `Policies/HR`, e não repete o nome da biblioteca.

### SharePoint: "The folder … could not be listed: …" { #sharepoint-the-folder-could-not-be-listed }

Uma pasta abaixo da pasta da fonte não pôde ser lida. O motivo segue os
dois pontos. As outras pastas foram ingeridas, e nada foi removido nessa execução.

### SharePoint: "Microsoft 365 stayed unavailable or kept throttling … after 4 attempts" { #sharepoint-microsoft-365-stayed-unavailable-or-kept-throttling-after-4-attempts }

O Graph ainda estava limitando ou falhando depois de quatro tentativas. A próxima sincronização começa
de novo. Se isto acontecer em cada sincronização, agende a fonte menos frequentemente, ou divida uma
biblioteca muito grande em mais de uma fonte, cada uma com o seu próprio `folder_path`.

### SharePoint: "A SharePoint source needs a Microsoft Entra app credential" { #sharepoint-a-sharepoint-source-needs-a-microsoft-entra-app-credential }

A fonte referencia um segredo de outro tipo, como uma chave de API. Adicione o app ao
Cofre como um **Microsoft Entra app** e escolha esse.

### SharePoint: uma sincronização terminou sem arquivos processados { #sharepoint-a-sync-finished-with-no-files-processed }

Nada na biblioteca mudou desde a última execução limpa sob a mesma
configuração, então não havia nada a fazer. Mude a fonte para `full` por uma execução
para ler tudo de novo independentemente.

### Dropbox: "This app has reached its user limit" { #dropbox-this-app-has-reached-its-user-limit }

O Dropbox mostra isto enquanto você autoriza. O app está em status de desenvolvimento e tem
tantas contas quanto o Dropbox permite. Na aba **Settings** do app, clique em **Enable
additional users**, depois autorize de novo. Veja [passo 4](#4-let-more-accounts-authorize-it).

### Dropbox: "There is no folder … in this Dropbox, or the app cannot see it" { #dropbox-there-is-no-folder-in-this-dropbox-or-the-app-cannot-see-it }

Digite o caminho como o Dropbox o mostra, com o nome da sua própria pasta se o Dropbox mostra
um. Um app com acesso App folder vê apenas a sua própria pasta, como `/`, então um caminho
fora dela não é encontrado.

### Dropbox: "There is no folder … among your team's shared folders" { #dropbox-there-is-no-folder-among-your-teams-shared-folders }

Uma fonte Team space referencia pastas do topo do espaço da equipe, por exemplo
`/Marketing`. O Dropbox responde desta forma também para uma pasta de equipe que a conta não pode
abrir. A sua própria pasta é lida por uma fonte Personal.

### Dropbox: "… is your own Dropbox folder or inside it, which Team space leaves out" { #dropbox-is-your-own-dropbox-folder-or-inside-it-which-team-space-leaves-out }

Crie uma fonte Personal com o mesmo caminho para essa pasta.

### Dropbox: "The Dropbox app is missing the … permission" { #dropbox-the-dropbox-app-is-missing-the-permission }

Marque essa permissão na aba **Permissions** do app, clique em **Submit**, depois
autorize a credencial de novo a partir do Cofre. Uma permissão adicionada ao app não
alcança uma autorização anterior.

### Dropbox: "Dropbox no longer accepts the refresh token … (invalid_grant)" { #dropbox-dropbox-no-longer-accepts-the-refresh-token-invalid_grant }

A autorização terminou, por exemplo porque a conta desconectou o app
ou a credencial foi revogada. Autorize a credencial de novo a partir do Cofre.
Cada fonte que a usa pega a nova autorização na sua próxima sincronização.

### Dropbox: "Dropbox refused the app key or the app secret (invalid_client)" { #dropbox-dropbox-refused-the-app-key-or-the-app-secret-invalid_client }

Verifique ambos contra a aba **Settings** do app no Dropbox App Console, e
substitua-os no Cofre.

### Dropbox: "… is a Dropbox cloud document that opens only in the browser" { #dropbox-is-a-dropbox-cloud-document-that-opens-only-in-the-browser }

Os padrões de inclusão selecionaram um documento que o Dropbox não pode baixar, como um
Google Doc. Apenas documentos Paper são lidos entre esses. Deixe-o de fora com um
padrão de exclusão, ou mantenha uma cópia baixável no Dropbox.

### Dropbox: "The Dropbox account's team space changed while this source was read" { #dropbox-the-dropbox-accounts-team-space-changed-while-this-source-was-read }

A conta foi transferida para outra equipe, ou o seu espaço de equipe foi mudado, durante a
sincronização. Nada foi removido, e a próxima sincronização lê o espaço de novo.

### Dropbox: "A Dropbox source needs a Dropbox app credential" { #dropbox-a-dropbox-source-needs-a-dropbox-app-credential }

A fonte referencia um segredo de outro tipo. Adicione um **Dropbox app** ao Cofre e
escolha esse.

### Dropbox: uma sincronização terminou sem arquivos processados { #dropbox-a-sync-finished-with-no-files-processed }

Nenhuma pasta configurada mudou desde a última execução limpa sob a mesma
configuração, então não havia nada a fazer. Mude a fonte para **Full** por uma
execução para ler tudo de novo independentemente.

### Sincronizações agendadas não estão executando { #scheduled-syncs-are-not-running }

Um sistema de tarefas em segundo plano deve estar executando. Verifique que o seu processo worker
está ativo:

Sem um worker, apenas gatilhos manuais via CLI ou API funcionarão.
