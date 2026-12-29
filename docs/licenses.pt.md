---
source_sha: "8bc7bdc9c8f1"
---

# Licenças e avisos de terceiros { #licences-and-third-party-notices }

!!! abstract "A afirmação que esta página faz, e a que ela não faz"

    Todo componente que as duas imagens publicadas contêm está listado com a sua licença
    e a evidência dela, toda obrigação que essas licenças impõem ou é cumprida de
    uma forma que esta página informa ou é registrada como um achado aberto com uma issue por trás
    dele. Ela não diz "todas as licenças estão em conformidade": um achado está aberto no momento
    em que isto é escrito, e ele está listado abaixo em vez de ser diluído numa média. Outros dois foram
    revisados e resolvidos — o componente AGPL, que tem uma seção própria, e
    a imagem do Redis, que foi substituída.

O próprio AgenticOS é Apache-2.0 (`LICENSE`, `NOTICE`). O que uma implantação realmente
executa é esse código mais cerca de quinhentos pacotes de terceiros, duas imagens baseadas em Debian,
um punhado de fontes e ícones, e quaisquer serviços e modelos que a
implantação conecte. Esta página é a revisão de tudo isso: o que está no escopo,
como o inventário é produzido, o que cada família de licença pede e como isso é
respondido, e o que fazer quando uma dependência ou um modelo muda.

## O que está no escopo { #what-is-in-scope }

| Camada | De onde vem o inventário | Distribuído por este projeto? |
|---|---|---|
| Distribuições Python do backend | `backend/uv.lock`, resolvido para Linux com `uv export --no-dev` | Sim, em `agenticos-backend` |
| Pacotes npm do frontend | o fechamento de produção de `frontend/package.json`, de `frontend/bun.lock` | Sim, em `agenticos-frontend` |
| Imagens base e os pacotes Debian que a imagem do backend instala | `backend/Dockerfile`, `frontend/Dockerfile` | Sim, como camadas das duas imagens |
| Fontes, glifos de marca, arquivos de dados incluídos | `frontend/src/app/fonts/`, `NOTICE`, `backend/app/core/catalog/` | Sim |
| Imagens de serviços que uma implantação executa ao lado das duas acima | os arquivos compose | Não: baixadas pelo operador |
| Pesos de modelo | escolhidos por implantação em um perfil de modelo | Não: nunca enviados |
| Provedores e serviços hospedados | configurados por implantação com uma credencial no cofre (vault) | Não: um contrato entre a implantação e o provedor |

Ferramentas de desenvolvimento e documentação (`uv sync --dev`, o grupo de dependências `docs`,
`devDependencies`) não estão nas imagens nem nos avisos. Ferramentas de build que executam
em um estágio builder e estão ausentes da camada final, como `uv`, são registradas
em `licenses/components.toml` como não distribuídas.

O backend publicado inclui `browser` e [Mirage](https://github.com/strukto-ai/mirage)
com o seu extra `email` para IMAP (Apache-2.0). Essas dependências de produção estão nos
avisos. O extra opcional `kerberos` e os clientes de serviço adicionais do
extra completo `mirage` não estão nas imagens publicadas. Um operador que faça build
com esses `EXTRAS` distribui os pacotes adicionais sob as licenças deles.

## O inventário { #the-inventory }

Dois arquivos o carregam, e um script os mantém honestos.

**[`THIRD_PARTY_NOTICES.md`](https://github.com/vstorm-co/agenticos/blob/main/THIRD_PARTY_NOTICES.md)**
é gerado e commitado. Para cada distribuição em qualquer uma das imagens ele registra o
nome, a versão, a expressão de licença SPDX, a URL de origem e a evidência de onde a licença foi
lida: um cabeçalho `License-Expression`, um classificador, o próprio texto do arquivo de licença,
o índice de pacotes, ou um override que uma pessoa registrou. Ele também lista os achados abertos
primeiro, uma contagem de componentes por licença, e os componentes registrados à mão.

**`licenses/policy.toml`** guarda as decisões. Uma entrada `override` é a licença que uma
pessoa determinou para um componente cujos metadados não a dizem, com a evidência
que ela leu; ela se aplica apenas enquanto os metadados permanecerem em silêncio. Uma entrada `notices` é o
detentor dos direitos autorais de um pacote que não envia arquivo de licença e não referencia autor. Uma
entrada `review` é a decisão para um componente sob uma licença copyleft, share-alike ou
não aberta: `accepted`, dizendo como a obrigação é cumprida, ou `open`, apontando
para a issue responsável por ela. **`licenses/components.toml`** registra
o que nenhum lockfile sabe: as imagens, os pacotes Debian, as fontes, os glifos, os
arquivos de dados e as imagens de serviços, cada um com um status e a sua obrigação.

`scripts/license_inventory.py` lê os três. `make licenses` regenera os
avisos; `make licenses-check`, que o job `security` e `make check` executam,
os regenera em memória e falha quando:

- os avisos commitados diferem daquilo para que os lockfiles agora resolvem, em qualquer
  componente, versão, licença ou origem (a célula de evidência não é comparada: duas
  wheels de uma release podem carregar metadados diferentes, e ela registra de onde esta
  máquina leu a licença);
- os metadados de um componente não referenciam nenhuma licença e nenhum override registra uma, ou uma
  override é registrada para um componente cujos metadados agora referenciam uma;
- um pacote não envia arquivo de licença e ou não referencia autor (e nenhuma entrada `notices`
  registra o detentor) ou declara uma licença sem texto sob
  `frontend/licenses/texts/`;
- um componente está sob uma licença no conjunto de revisão e não tem decisão;
- uma decisão foi tomada sobre uma licença diferente daquela que o componente agora
  carrega, porque uma atualização a mudou;
- uma decisão registra um componente que os lockfiles não resolvem mais.

Um achado aberto que é acompanhado não faz a verificação falhar. A linha de veredito o conta:
`LICENSES: REVIEWED - 518 components, 1 open finding(s)`.

!!! warning "O desconhecido de um scanner é uma pergunta, não uma aprovação"

    O script nunca adivinha. Um `BSD` puro em um campo `License` não é resolvido para
    uma contagem de cláusulas por suposição; o arquivo de licença decide, e se ele também for
    ilegível a verificação falha até alguém lê-lo e escrever a resposta.
    A coluna de evidência nos avisos é o que permite a um revisor distinguir uma licença
    declarada de uma inferida.

O inventário é o que uma implantação instala, não o que a máquina que executa o
script tem. Marcadores de ambiente são avaliados para Linux nas duas arquiteturas para as quais as
imagens são construídas, pacotes npm específicos de plataforma são mantidos apenas quando fazem build
para Linux glibc em x64 ou arm64, e um pacote que a máquina não tem tem os seus metadados
lidos do PyPI ou do registro npm. Uma consulta que falha é uma falha da execução.

## O que as licenças pedem, e como isso é respondido { #what-the-licences-ask-and-how-it-is-answered }

As contagens abaixo são dos avisos no momento em que isto é escrito; o arquivo de avisos é
o número atual.

| Família de licença | Componentes | Obrigação | Como é cumprida |
|---|---|---|---|
| MIT, ISC, BSD-2-Clause, BSD-3-Clause, 0BSD, MIT-0, MIT-CMU, Unlicense | cerca de 400 | Manter o aviso de direitos autorais e o texto da licença com as cópias | O arquivo de licença de cada pacote vai na imagem, ao lado do código: o `*.dist-info/` de cada wheel na imagem do backend, o arquivo de licença de cada pacote sob `/app/licenses/node_modules/<name>/` na imagem do frontend. Os avisos os indexam |
| Apache-2.0 | cerca de 90 | O texto da licença, aviso de mudanças, qualquer arquivo `NOTICE` que o pacote carregue | O mesmo que acima; nada é modificado, então não há mudanças a avisar |
| PSF-2.0, CNRI-Python, Zlib, CC0-1.0 | alguns | Atribuição ou nada | O mesmo que acima |
| MPL-2.0 (`bidict`, `certifi`, `pathspec`, `tqdm`, parte de `orjson`) | 5 | Copyleft em nível de arquivo: os arquivos cobertos permanecem sob MPL e o código-fonte deles está disponível | Usados sem modificação; o texto da licença vai junto; os avisos vinculam o código-fonte |
| LGPL-3.0-or-later (`psycopg2-binary`, `@img/sharp-libvips-linux-*`) | 3 | Texto da licença, disponibilidade do código-fonte, e a capacidade de substituir a biblioteca | Ambos são binários instalados separadamente e carregados dinamicamente, sem modificação, substituíveis por reinstalação; código-fonte vinculado nos avisos. Os pacotes libvips não publicam arquivo de licença, então a imagem coloca o texto da LGPL ao lado deles |
| LGPL-3.0-only (`ldap3`) | 1 | Texto da licença, disponibilidade do código-fonte, e a capacidade de substituir a biblioteca | O cliente LDAP do login por diretório, uma wheel Python pura importada sem modificação e substituível por reinstalação; os arquivos de licença dele vão no seu dist-info e o seu código-fonte está vinculado nos avisos |
| Artistic-1.0-Perl ou GPL-2.0-or-later (`text-unidecode`) | 1 | Dual; tomada sob a Artistic License: aviso e texto | O arquivo de licença da wheel vai junto |
| CC-BY-4.0 (`caniuse-lite`) | 1 | Atribuição e um link para a origem | Nomeado com a sua origem nos avisos |
| AGPL-3.0-only (`pymupdf`) | 1 | Copyleft de rede: a imagem é transmitida sob os termos AGPL-3.0 e uma implantação modificada deve aos seus usuários o código-fonte modificado (s.13) | Mantido deliberadamente, termos declarados: [a seção abaixo](#the-agpl-component) e o `COPYING` da wheel na imagem |
| OFL-1.1 (Inter, Bricolage Grotesque, Geist Mono) | 3 famílias | Texto da licença e avisos de direitos autorais com as fontes; não vender as fontes sozinhas; não reutilizar os nomes reservados para fontes modificadas | `frontend/src/app/fonts/OFL.txt` carrega os três avisos; as fontes são servidas sem modificação |
| MIT, ISC, BSD-2-Clause, 0BSD (o [conjunto de bibliotecas](artifacts.md#the-library-set)) | 7 bibliotecas, e código adaptado do Open Intelligent UI | Manter os avisos com as cópias | Chart.js, d3, Lucide, three.js, Mermaid, idiomorph e Leaflet são copiados byte a byte para `backend/app/core/catalog/artifact_lib/`, cujo README carrega o texto de licença de cada um; `agenticos-map-1.js` adapta o timing de pin-drop do Open Intelligent UI (MIT) e mantém o seu aviso no cabeçalho, e a skill `visual-design` toma emprestadas as suas orientações. `NOTICE` e `licenses/components.toml` referenciam todos eles |
| CC0-1.0, MIT, Apache-2.0 (glifos de marca) | 5 origens | Avisos MIT para @lobehub/icons e theSVG; IconPark: Apache-2.0; as marcas continuam marcas registradas dos seus donos | `NOTICE` referencia as origens e a posição sobre marcas registradas |

**Um pacote que não publica arquivo de licença** não pode ter um copiado. Vários pacotes npm
no fechamento são assim, `@img/sharp-libvips-linux-x64` e o seu
gêmeo arm64 entre eles: uma biblioteca LGPL sem cópia da LGPL no tarball. Assim também são
nove wheels, `tokenizers` e `liteparse` entre elas. Para cada pacote npm,
`frontend/scripts/collect-licenses.ts` escreve um `NOTICE` referenciando o pacote, a sua
licença declarada, o seu autor e o seu repositório, e copia o texto de cada
licença na sua expressão de `frontend/licenses/texts/`. A imagem do backend
carrega os mesmos textos sob `/app/licenses/texts/`, e o `METADATA` de cada wheel
já referencia a sua licença e o seu autor. Uma licença sem texto ali faz o build da imagem do
frontend falhar, e `make licenses-check` falha antes, no pull
request, para qualquer uma das imagens. Um pacote que também não referencia autor, `client-only`,
tem o seu detentor de direitos autorais registrado em `licenses/policy.toml` sob `notices`, com
a evidência, e o arquivo de avisos o carrega.

As imagens base merecem uma frase própria. `python:3.12-slim` e `oven/bun:1`
são Debian, o que significa centenas de pacotes sob termos GPL, LGPL, MIT e BSD.
O Debian mantém a licença de cada pacote em `/usr/share/doc/<package>/copyright` dentro
da imagem e publica o código-fonte correspondente de cada binário que ele envia, que é
sobre o que repousa a obrigação de código-fonte GPL e LGPL para uma imagem redistribuída. A
imagem do backend adiciona LibreOffice (MPL-2.0) e Tesseract (Apache-2.0) como pacotes
Debian, usados sem modificação como processos separados. O SBOM por release registra o
conjunto exato de pacotes de cada imagem: `sbom-api.cdx.json` e `sbom-frontend.cdx.json`
são anexados a cada release, gerados a partir dos manifestos publicados, e
[o inventário de componentes](reference/components.md) é o índice legível
deles.

## O componente AGPL { #the-agpl-component }

Um componente na imagem do backend está sob um copyleft de rede, e é a única
licença no conjunto que pede algo de uma implantação em vez de apenas de nós.

`pymupdf` tem licença dual AGPL-3.0-only ou uma licença comercial da Artifex. Ele é o
analisador de PDF padrão e o único dos três que extrai imagens embutidas para
descrição. A AGPL é compatível em um sentido com a Apache-2.0: o nosso código pode ser combinado
com ele, e a imagem resultante é então transmitida sob os termos AGPL-3.0.

[#1602](https://github.com/vstorm-co/agenticos/issues/1602) ponderou abandoná-lo em favor do
LiteParse (Apache-2.0, já uma dependência), movê-lo para trás de um opt-in, e mantê-lo
com os termos declarados. **Ele é mantido, e os termos estão declarados aqui.** O que isso
significa na prática:

- **Executar uma release sem modificação.** Nada é devido. O AgenticOS é público e
  Apache-2.0, então o código-fonte para o qual uma oferta da s.13 apontaria já está publicado.
- **Modificar a plataforma e servi-la por uma rede** — o caso que um produto
  auto-hospedado convida. A s.13 da AGPL-3.0 obriga essa implantação a oferecer aos seus usuários o
  código-fonte modificado do todo. Esta é a obrigação a ler antes de fazer fork
  privadamente, e é aquela sobre a qual uma revisão de segurança vai perguntar.
- **Uma implantação que não pode aceitar esses termos** tem três saídas: comprar a licença
  comercial da Artifex, definir o analisador de PDF da coleção como `liteparse` e remover a
  dependência em um build privado, ou manter as suas mudanças não publicadas mas disponíveis para os seus
  próprios usuários, que é o que a s.13 realmente pede.

Nada mais em qualquer uma das imagens carrega um copyleft que se estenda além dos seus próprios arquivos.

## Achados abertos { #open-findings }

Cada um tem uma issue; cada um ficará nesta lista, e primeiro nos avisos, até a
issue fechar e a entrada de política passar para `accepted` ou o componente sumir.

Um achado foi fechado substituindo o componente em vez de aceitá-lo.
`redis:7-alpine` resolve para Redis 7.4, e a partir da 7.4.0 o Redis é RSALv2 ou SSPL-1.0
em vez de BSD-3-Clause — nenhuma das duas aprovada pela OSI. Nada estava quebrado por isso: a imagem
é baixada pelo operador em vez de redistribuída aqui, e a RSALv2 permite executar o
Redis dentro da sua própria aplicação, que é o que a stack faz. O achado era que o
`docker compose up` padrão iniciava um componente não aberto sem dizer isso.
[#1603](https://github.com/vstorm-co/agenticos/issues/1603) o trocou por
`valkey/valkey:8-alpine`, o fork da Linux Foundation do Redis 7.2 sob BSD-3-Clause.
O Valkey fala o mesmo protocolo, então o nome do serviço, a porta, o esquema de URL
`redis://` e cada configuração `REDIS_*` permanecem inalterados.

**O runtime `workbench` da sandbox é construído na implantação** a partir de
`sandbox_runtimes.json`: Python, Node, LibreOffice, `poppler-utils` (GPL) e uma lista
de pacotes PyPI resolvidos no momento do build. Ele nunca é publicado por este projeto, então
não há nada a redistribuir e as ferramentas GPL executam como processos separados. Ele é
registrado como `deployment-review`: uma implantação que venha a publicar a imagem construída
deve as ofertas de código-fonte por ela.

## Serviços hospedados e termos de provedor { #hosted-services-and-provider-terms }

A API de um provedor de modelo, Logfire, Tavily, Brave, Exa, LlamaParse, Daytona,
Google Drive e S3 não são software que este projeto distribui e não têm licença
no sentido acima. Cada um é um contrato de serviço entre a implantação e o
provedor, celebrado quando um administrador armazena a credencial desse provedor no
[cofre](secrets.md). Os termos que importam para uma revisão são os do provedor: o que
acontece com prompts e documentos enviados a ele, se eles treinam com eles, onde os
dados são processados e por quanto tempo são mantidos.

Isso é uma questão de proteção de dados em vez de uma questão de licença, e é
respondida por implantação, não aqui. Os SDKs que falam com esses serviços são
pacotes comuns nos avisos: os clientes Anthropic, OpenAI, Google, Mistral, Cohere,
Groq e xAI são todos MIT ou Apache-2.0.

## Pesos de modelo { #model-weights }

Nenhum peso de modelo vai em qualquer uma das imagens. Uma implantação escolhe modelos em
[perfis de modelo](models.md); um modelo fechado é acessado pela API do seu provedor
sob os termos desse provedor, e um modelo de pesos abertos é baixado pela
implantação sob a licença que o seu publicador anexou a ele. Essas licenças diferem
mais do que as licenças de software, e várias não são de código aberto pela definição da OSI
mesmo quando os pesos são livremente baixáveis.

| Família | Licença, como publicada com os pesos | O que verificar antes de selecioná-la |
|---|---|---|
| Qwen 2.5 e 3 (maioria dos tamanhos), Mistral 7B e Nemo, GPT-OSS, DeepSeek V3 e R1, Phi-4 | Apache-2.0 ou MIT | Apenas atribuição. Alguns tamanhos maiores do Qwen 2.5 carregam a licença Qwen em vez disso; leia o cartão do modelo |
| Llama 3.x | Llama Community License | Não é código aberto: uma política de uso aceitável, uma atribuição "Built with Llama", e uma licença separada acima de um limiar de usuários ativos mensais |
| Gemma | Gemma Terms of Use | Não é código aberto: uma política de uso proibido que flui para derivados |
| Mistral Large e algumas releases Codestral | Mistral Research License ou uma licença comercial | Apenas uso de pesquisa e não comercial, a menos que licenciado |

A tabela é orientação, não evidência: licenças de modelo mudam entre releases e
o cartão do modelo do publicador é o documento que governa. A página
[escolhendo um modelo](choosing-models.md#closed-models-or-open-weights) tem o lado de
engenharia da mesma decisão.

!!! tip "Registre a decisão onde o modelo é configurado"

    A descrição de um perfil de modelo é um bom lugar para indicar a licença sob a qual os pesos
    foram tomados e a data em que ela foi verificada. Ela acompanha o perfil para
    cada ambiente e cada agente que o usa.

## Componentes específicos do cliente { #client-specific-components }

A stack própria de uma implantação adicionará componentes que este inventário não pode ver: o modelo
que ela auto-hospeda, os servidores MCP que ela conecta, um banco de dados gerenciado ou Redis no lugar dos
serviços compose, um proxy reverso, um provedor de identidade. Cada um precisa das mesmas
três linhas que as tabelas acima têm, componente, licença, obrigação, antes de a
revisão da implantação estar completa. Os padrões do caminho compose estão registrados em
`licenses/components.toml` sob `deployment-review` e `service image`, que é
onde as linhas próprias de uma implantação também pertencem, no seu fork ou no seu repositório de implantação.

## Mantendo isso verdadeiro { #keeping-it-true }

A verificação executa em cada pull request no job `security` e em `make check`, então
o fluxo de trabalho de manutenção é principalmente a verificação se recusando a passar.

**Uma dependência muda.** O Dependabot ou `make deps-upgrade` move um lockfile; o
job `security` falha com `THIRD_PARTY_NOTICES.md is stale`. Execute `make licenses`,
leia o diff, faça commit. Se o diff adicionar um componente sem licença, ou um no
conjunto de revisão, a verificação registra a entrada de política a escrever, e o pull request carrega
a decisão ao lado da atualização que precisou dela.

**Uma licença muda.** Um componente revisado sob uma licença resolve para outra
depois de uma atualização; a verificação diz `reviewed as X but resolves to Y — review it
again`. A decisão antiga não sobrevive por conta própria.

**Um achado fecha.** A entrada de política passa de `open` para `accepted` com um
`fulfilled_by`, ou o componente é removido e a verificação pede para a entrada sair.
Regenere os avisos; o achado deixa o topo do arquivo.

**Um modelo ou um serviço muda.** Nada nos lockfiles muda, então nada falha.
A tabela de modelos acima, a descrição do perfil de modelo, e as linhas de componentes
próprias da implantação são o que atualizar, e a lista de verificação de release é o que pergunta.

**Uma imagem muda.** Uma nova tag base, um pacote Debian adicionado, um novo serviço
compose: `licenses/components.toml` é editado na mesma mudança, e
`scripts/docs_drift.py` lembra quando um Dockerfile muda e esta página não.

## Lista de verificação de release { #release-checklist }

Antes de uma release ser cortado, e como evidência anexada a ele:

- [ ] `make licenses-check` passou no commit de release; a linha de veredito está no
  resumo do job `security`
- [ ] `THIRD_PARTY_NOTICES.md` nesse commit são os avisos para a release; ambas as
  imagens carregam os seus arquivos de licença (`/app/THIRD_PARTY_NOTICES.md` e
  `.venv/**/*.dist-info/` e `/app/licenses/texts/` na imagem do backend;
  `/app/licenses/` no frontend, com `NOTICE`, `OFL.txt` e um diretório por
  pacote)
- [ ] Os achados abertos nos avisos são os que esta página lista, cada um com uma
  issue que ainda é a certa
- [ ] `licenses/components.toml` referencia as tags de imagem e os serviços compose que o
  release realmente usa
- [ ] Se uma família de modelo foi adicionada ao catálogo ou à tabela de modelos acima, a sua
  licença foi lida do cartão de modelo atual
- [ ] O release carrega `sbom-api.cdx.json` e `sbom-frontend.cdx.json`, e
  o conjunto de componentes deles concorda com os avisos para as duas imagens
- [ ] O [inventário de componentes](reference/components.md) ainda descreve os conjuntos
  que esta release envia

## Resumo { #recap }

- As imagens enviam cerca de quinhentos pacotes de terceiros, quase todos MIT, Apache-2.0
  ou BSD; o arquivo de licença de cada pacote acompanha ele e
  `THIRD_PARTY_NOTICES.md` é o índice gerado.
- Decisões ficam em `licenses/policy.toml` e `licenses/components.toml`; a verificação
  falha em qualquer coisa sem uma, e em uma decisão tomada sobre uma licença que
  mudou desde então.
- Um achado está aberto e acompanhado: o runtime da sandbox construído na implantação.
  Outros dois foram resolvidos em vez de deixados abertos — a AGPL do PyMuPDF, revisada e mantida,
  com uma seção própria, e a imagem do Redis, substituída pelo Valkey.
- Pesos de modelo e provedores hospedados são escolhidos por implantação sob os
  termos do publicador ou do provedor; esta página diz o que verificar, a implantação
  registra o que escolheu.
