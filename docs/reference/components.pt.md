---
source_sha: "767b18fe1f07"
---

# O inventário de componentes { #the-component-inventory }

Do que uma implantação do AgenticOS é feita: as partes que este projeto escreve, os
pacotes de terceiros dos quais aquelas partes dependem, as imagens em que elas executam, os ativos
que elas entregam, e os modelos e serviços que um operador conecta depois. É
a metade do SBOM da versão legível por pessoas, e a resposta a "o que há nele" quando
aquela pergunta chega de uma revisão de segurança, em vez de um sistema de build.

!!! abstract "O que esta página cobre, e onde ela para"

    Tudo até *Ativos incluídos* abaixo é entregue por este projeto e é
    enumerado exatamente, a partir dos lockfiles e dos Dockerfiles. Tudo após
    isso — os modelos, os provedores, os servidores MCP, os bancos de dados para os quais um operador
    aponta a implantação — é escolhido por implantação, não é entregue aqui,
    e só pode ser listado pela implantação que o escolheu. A última seção é
    como escrever aquela metade; esta página não pode escrevê-la para você.

O inventário legível por máquina é anexado a cada versão como seis
documentos [CycloneDX](https://cyclonedx.org/) — um por imagem **por
arquitetura**, porque uma tag publicada é uma lista de manifestos e as duas variantes
não contêm os mesmos pacotes. Evidência de licença para cada
componente está em
[`THIRD_PARTY_NOTICES.md`](https://github.com/vstorm-co/agenticos/blob/main/THIRD_PARTY_NOTICES.md),
e a revisão do que aquelas licenças obrigam é [Licenças e avisos de terceiros](../licenses.md).

## A versão que este inventário descreve { #the-release-this-inventory-describes }

Um inventário sem versão nele não descreve nada. Cada versão carrega o
seu: os documentos SBOM na versão do GitHub para a tag `vX.Y.Z`, gerados a partir
das imagens publicadas sob aquela tag, e esta página como ela estava na árvore daquela tag.
Uma implantação lendo o inventário para a versão que ela executa deve ler
ambos da mesma tag, em vez de `main`.

| Artefato | Onde está | O que referencia sua versão |
|---|---|---|
| `sbom-api-amd64.cdx.json`, `sbom-api-arm64.cdx.json` | os ativos da versão do GitHub | a tag `v*` à qual eles estão anexados |
| `sbom-frontend-amd64.cdx.json`, `sbom-frontend-arm64.cdx.json` | os ativos da versão do GitHub | o mesmo |
| `sbom-browser-amd64.cdx.json`, `sbom-browser-arm64.cdx.json` | os ativos da versão do GitHub | o mesmo |
| `ghcr.io/vstorm-co/agenticos-backend` | GHCR | `<version>`, `latest`, `edge`, `sha-<short>` |
| `ghcr.io/vstorm-co/agenticos-frontend` | GHCR | o mesmo |
| `ghcr.io/vstorm-co/agenticos-browser` | GHCR | o mesmo |
| `THIRD_PARTY_NOTICES.md` | o repositório, naquela tag | os lockfiles naquele commit |

## Componentes que este projeto escreve { #components-this-project-writes }

Desenvolvidos internamente, Apache-2.0, neste repositório. Nada aqui é um componente de terceiros
e nada disso aparece nos avisos de terceiros.

| Componente | Onde | O que é | Entregue em |
|---|---|---|---|
| API e plataforma | `backend/app` | O aplicativo FastAPI: rotas, serviços, repositórios, o executor de agentes, o registro de capacidades | `agenticos-backend` |
| Worker em segundo plano | `backend/app/worker` | Reivindica trabalhos da fila PostgreSQL — execuções de agente, ingestão, sincronizações, varreduras — e dispara os agendamentos da implantação (`python -m app.worker`) | `agenticos-backend` |
| Migrações | `backend/alembic` | A cadeia de esquema, aplicada pelo serviço de migração antes de a API iniciar | `agenticos-backend` |
| Linha de comando | `backend/app/commands` | `agenticos cmd …` — bootstrap, doctor, os comandos RAG | `agenticos-backend` |
| Console | `frontend/src` | O aplicativo Next.js que um operador e um usuário encontram | `agenticos-frontend` |
| Shell desktop | `desktop/` | Uma janela Tauri ao redor do console de uma implantação, construída por plataforma | não é uma imagem; veja [o aplicativo desktop](../desktop.md) |
| Site de documentação | `docs/`, `mkdocs.yml` | Este site | não entregue em nenhuma imagem |

## Dependências de terceiros { #third-party-dependencies }

Resolvidas a partir de lockfiles, não do que uma máquina por acaso tem instalado. As
contagens se movem a cada mudança de dependência, então o número em que confiar é o que está no
arquivo de avisos na versão que você está lendo.

| Conjunto | Lockfile | Resolvido para | Nos avisos |
|---|---|---|---|
| Distribuições Python do backend | `backend/uv.lock` | Linux, ambas as arquiteturas, `--no-dev` | Sim |
| Pacotes npm do frontend | `frontend/bun.lock` | o fechamento de produção de `frontend/package.json` | Sim |
| Ferramentas de desenvolvimento e documentação do backend | `backend/uv.lock`, os grupos `dev` e `docs` | a máquina do contribuidor | Não: não está em nenhuma imagem |
| `devDependencies` do frontend | `frontend/bun.lock` | a máquina do contribuidor | Não: não está na imagem |
| Crates Rust do desktop | `desktop/src-tauri/Cargo.lock` | a plataforma para a qual o shell é construído | Não: não está em nenhuma imagem |

Duas auditorias leem estes lockfiles em cada pull request. `make audit` resolve
`backend/uv.lock` e o verifica contra o banco de dados de avisos;
`make audit-frontend` executa `bun audit --audit-level=high` sobre `frontend/bun.lock`.
Ambas estão no trabalho `Security Scan` e em `make check`.

## Imagens de runtime { #runtime-images }

| Imagem | Base | Contém | Construída por |
|---|---|---|---|
| `agenticos-backend` | uma imagem Python baseada em Debian | a API, o worker, as migrações, a CLI, o fechamento de dependências do backend, os textos de licença | `backend/Dockerfile` |
| `agenticos-frontend` | uma imagem Node baseada em Debian | o build standalone do console, seu fechamento de dependências de produção, as fontes, os avisos por pacote | `frontend/Dockerfile` |
| `agenticos-browser` | `debian:bookworm-slim` | Chromium com uma janela sob Xvfb, as fontes desktop, e `socat` para ter acesso a seu DevTools — o que o perfil compose `browser` executa para a capacidade de navegador web | `docker/browser/Dockerfile` |

Todas as três são construídas para `amd64` e `arm64`, publicadas no GHCR, e examinadas com
Trivy após a publicação. Os pacotes Debian que cada imagem instala são registrados em
`licenses/components.toml` com sua posição de licença, e aparecem nos
documentos CycloneDX porque o gerador lê a imagem publicada em vez
da árvore de código-fonte.

Serviços que uma implantação executa ao lado dessas três — PostgreSQL com pgvector, Redis, um
proxy reverso, o proxy de saída Squid do navegador — são puxados pelo operador de seus próprios
publicadores. Eles são nomeados nos arquivos compose, não são construídos aqui, e
não estão no SBOM deste projeto.

## Ativos incluídos { #bundled-assets }

| Ativo | Onde | Proveniência |
|---|---|---|
| Fontes da interface | `frontend/src/app/fonts/` | Inter, Bricolage Grotesque, Geist Mono, todas OFL-1.1 |
| Glifos de marca e provedor | `frontend/src/components/brand/`, `backend/app/core/catalog/icons/` | Font Awesome, Simple Icons e marcas desenhadas à mão; as fontes são nomeadas em `NOTICE` |
| O catálogo de servidores MCP | `backend/app/core/catalog/` | Os próprios dados deste projeto sobre servidores de terceiros, não os servidores |
| Padrões de perfil de modelo | `backend/app/core/catalog/` | Os próprios dados deste projeto; os próprios modelos nunca são entregues |

## Modelos, provedores e serviços: a metade da implantação { #models-providers-and-services-the-deployments-half }

Nada do seguinte é parte de uma versão, e nenhum SBOM gerado aqui pode listá-lo.
Cada um é um componente do sistema em execução e pertence ao próprio
inventário da implantação.

- **Provedores de modelo.** Qualquer um de Anthropic, OpenAI, Google, Groq, xAI, Cohere,
  um endpoint compatível com OpenAI ou um runtime local que a implantação configura, com
  os identificadores de modelo que ela fixa. Veja [modelos](../models.md).
- **Pesos de modelo.** Um runtime local os baixa; cabe ao operador revisar
  suas licenças, e [a revisão de licenças](../licenses.md) diz por quê.
- **Servidores MCP.** Processos de terceiros ou endpoints hospedados, conectados por
  organização. O catálogo referencia candidatos; uma instalação é um componente.
- **Fontes de conhecimento e conectores.** Google Drive, S3 e o resto, cada um um
  serviço de terceiros acessado com uma credencial no cofre.
- **Canais.** Workspaces Slack, Telegram e Mattermost com os quais a implantação está
  registrada.
- **Armazenamentos de dados e infraestrutura.** PostgreSQL, Redis, armazenamento de objetos, o
  proxy reverso, o host, e qualquer endpoint de observabilidade que recebe rastros.

!!! warning "Um SBOM de imagem não é um inventário de sistema"

    Os documentos CycloneDX descrevem três imagens. Uma implantação que conecta um
    modelo hospedado, três servidores MCP e um armazenamento de objetos está executando componentes que nenhuma
    varredura daquelas imagens pode ver. Tratar o SBOM da versão como o inventário inteiro
    é exatamente a lacuna que esta seção existe para apontar.

## Como o inventário é produzido e mantido atualizado { #how-the-inventory-is-produced-and-kept-current }

| Artefato | Produzido por | Quando |
|---|---|---|
| Os seis SBOMs da versão | o trabalho `sbom` em `.github/workflows/images.yml`, um por imagem por arquitetura, a partir dos manifestos publicados | cada publicação; anexado à versão em uma tag `v*`; caso contrário, mantido como artefato da execução |
| `THIRD_PARTY_NOTICES.md` | `make licenses` | sempre que um lockfile muda; `make licenses-check` faz o build falhar quando ele está desatualizado |
| Esta página | manualmente | sempre que um componente é adicionado, removido ou movido entre os conjuntos acima |

`make sbom` escreve outra coisa, e os nomes dizem isso:
`sbom-source-api.cdx.json` e `sbom-source-frontend.cdx.json` são inventários do que a
**árvore de código-fonte declara**, não do que uma imagem contém. Eles carregam os
grupos de dependências de desenvolvimento e documentação se aqueles estiverem instalados, e nenhuma
das camadas abaixo — nenhuma imagem base, nenhum pacote Debian, nenhum artefato construído.
Útil para ler um conjunto de dependências sem puxar duas imagens;
inútil como evidência do que uma versão entrega, que é para o que os seis documentos
acima servem. Ele precisa de [syft](https://github.com/anchore/syft) instalado e é
deliberadamente não parte de `make check`.

Para estender o inventário para uma implantação, pegue o SBOM da versão para a versão
que você executa, adicione os componentes da seção acima com a versão e o
provedor de cada um, e mantenha-o ao lado da própria configuração da implantação. A
[revisão de segurança](../rollout.md) é onde o revisor de um cliente pede por ele, e
[proteção de dados](../data-protection.md) é onde os dados que cada um daqueles
componentes toca são escritos.
