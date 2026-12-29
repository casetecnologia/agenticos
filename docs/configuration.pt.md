---
source_sha: "8d8152dbd4ee"
---

# Configuração { #configuration }

A configuração do serviço é gerenciada por meio de variáveis de ambiente, carregadas de
`backend/.env` usando [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/).

A apresentação do console e o tempo de avisos são salvos no banco de dados por meio da UI.
Limites de disponibilidade da implantação limitam quais elementos da página inicial do chat e lembretes de configuração podem
aparecer; padrões da organização e preferências pessoais de vínculo escolhem entre
esses elementos disponíveis. O descarte de lembrete dura 1, 3 ou 7 dias. A validade de anúncio
é imposta pelo servidor, enquanto um fim planejado de manutenção é informativo
e não reabre a instalação. Veja [Experiência do console](console.md#console-experience)
para os controles e regras de herança.

Configurações são definidas em `app/core/config.py` e acessadas via objeto global
`settings`:

```python
from app.core.config import settings

print(settings.MAX_UPLOAD_SIZE_MB)
print(settings.DEBUG)
```

## Primeiros passos { #getting-started }

`make install` cria `backend/.env` a partir de `backend/.env.example` quando não há
nenhum, e nunca o toca novamente — de modo que em um checkout novo não há nada para
copiar, e em um existente nada para perder.

Antes que qualquer coisa tenha acesso a uma rede em que qualquer outra pessoa esteja, defina os valores que o exemplo
entrega como marcadores:

```bash
openssl rand -hex 32   # SECRET_KEY — signs every access token
openssl rand -hex 32   # VAULT_MASTER_KEY — unwraps every credential stored at rest
```

!!! danger "`SECRET_KEY` é entregue como uma string publicada"

    Uma `VAULT_MASTER_KEY` vazia recorre a ela, para que um checkout novo consiga rodar.
    Ambas são boas em um laptop e são toda a segurança de uma implantação em qualquer
    outro lugar. Definir `VAULT_MASTER_KEY` explicitamente também é o que permite que segredos armazenados
    sobrevivam a uma rotação de `SECRET_KEY`.

A configuração recusa uma `VAULT_MASTER_KEY` não definida fora de `local`/`development`.

## Configurações do projeto { #project-settings }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `PROJECT_NAME` | `AgenticOS` | Nome de exibição do projeto |
| `API_V1_STR` | `/api/v1` | Prefixo de versão da API |
| `DEBUG` | `false` | Habilitar modo de depuração (erros verbosos, recarregamento automático) |
| `ENVIRONMENT` | `local` | Um de: `development`, `local`, `staging`, `production` |
| `TIMEZONE` | `UTC` | Fuso horário IANA (por exemplo, `UTC`, `Europe/Warsaw`, `America/New_York`). Também a zona que os comandos de sandbox e o navegador web de uma execução mantêm quando nem o agente nem a pessoa referenciam uma — veja [o relógio da sandbox](sandbox.md#its-clock-is-the-persons) |
| `MODELS_CACHE_DIR` | `./models_cache` | Diretório para modelos de ML em cache |
| `MEDIA_DIR` | `./media` | Diretório para arquivos enviados |
| `MAX_UPLOAD_SIZE_MB` | `100` | Por original em projetos e bases de conhecimento, em MiB |
| `APP_TASK_SCRATCH_DAYS` | `0` | Dias que uma [tarefa de App](artifacts.md#app-tasks) pode ficar intocada antes que suas próprias cópias de seus arquivos de entrada sejam removidas. `0` as mantém até a tarefa ser excluída. Suas respostas, histórico e arquivos entregues permanecem; arquivos de um Projeto nunca são tocados |
| `CHAT_MAX_UPLOAD_SIZE_MB` | `100` | MiB por anexo de chat. Defina o mesmo valor nos contêineres de API e frontend |
| `EMBED_MAX_UPLOAD_SIZE_MB` | `5` | O que um **estranho** pode enviar para uma página hospedada. Um teto sobre `CHAT_MAX_UPLOAD_SIZE_MB`, nunca uma forma de passar por ele |
| `EMBED_MAX_PENDING_UPLOAD_MB` | `100` | MiB totais aguardando uma mensagem em todos os visitantes de uma página hospedada. A página também aceita no máximo 100 arquivos pendentes. |
| `ML_MAX_UPLOAD_SIZE_MB` | `100` | MiB por envio de [serviço de ML](ml-services.md). Um motor de processamento pode ter um limite menor |
| `ML_MAX_CONCURRENT_PARSES` | `4` | Quantos documentos um worker analisa de uma vez para os [serviços de ML](ml-services.md). Um limite de taxa conta inícios e não pode ver o que ainda está rodando, de modo que sem isso a franquia de um minuto de chamadas OCR é esse número de reconhecimentos em andamento. Acima disso, um chamador é recusado com um `Retry-After`, em vez de enfileirado |
| `DOCLING_MAX_RESULT_MB` | `256` | O maior resultado Docling que um worker lê, pelo menos `1`. Com descrição de imagem ligada, figuras vêm dentro do resultado e ele inteiro é analisado em memória, a cerca do dobro de seu tamanho; um documento de 40 páginas com 30 figuras tem cerca de 90 MB. Um resultado maior recusa o documento e referencia esta configuração. Veja [Descrição de imagem](file-processing.md#image-description) |
| `BROWSER_CDP_ALLOWED_HOSTS` | `[]` (vazio) | Nomes de host em que um agente de navegação pode dirigir um Chromium. Um `cdp_url` vem de uma spec de agente, que qualquer pessoa detentora de `edit` naquele agente escreve, de modo que o endereço é controlado pelo tenant e a requisição é desta implantação — o motivo pelo qual isso é uma lista de permissões, em vez da proteção SSRF pela qual cada outra URL fornecida pelo tenant passa. Essa proteção admite somente endereços _públicos_, de modo que recusa o serviço de navegador isolado na própria rede da implantação que [a capacidade](reference/capabilities.md#browser-automation) diz para você rodar, e aceita um depurador CDP exposto à internet, que é pior. A correspondência é exata e não distingue maiúsculas de minúsculas, sem globs. Vazio recusa automação de navegador de imediato |
| `SMS_LINK_MAX_AGE_DAYS` | `90` | Quanto tempo um número de telefone permanece vinculado a uma conta antes que a pessoa tenha de vinculá-lo novamente. Um número pode ser reatribuído ou tomado, de modo que um vínculo SMS caduca; `0` mantém vínculos para sempre. |
| `MIRAGE_ALLOWED_HOSTS` | `[]` (vazio) | Nomes de host aos quais uma pasta de [terminal virtual](reference/capabilities.md#mirage) pode conectar quando seu autor digita o endereço: um servidor SSH, o host em um DSN Postgres ou MongoDB, um servidor IMAP. O endereço vem de uma spec de agente ou de um segredo que ela referencia, e a conexão é feita a partir desta implantação. A correspondência é exata e não distingue maiúsculas de minúsculas. Publicar verifica um host digitado, e cada execução verifica os hosts dentro de segredos. Vazio não permite endereço digitado. Serviços com uma API fixa, como Drive, GitHub e Notion, não precisam de entrada |
| `ODOO_ALLOWED_HOSTS` | `[]` | Hosts Odoo HTTPS exatos permitidos a receber chaves de API de banco de dados; vazio nega cada host. Verificado na conexão e em cada requisição. |
| `COMPUTER_DAEMON_ALLOWED_HOSTS` | `[]` (vazio) | Nomes de host em que um agente de [uso de computador](reference/capabilities.md#computer-use) pode dirigir uma área de trabalho `computerd`. `daemon_url` está na spec do agente e uma execução envia o token do daemon para o que quer que ela nomeie, de modo que esta é a mesma lista de permissões que `BROWSER_CDP_ALLOWED_HOSTS`: exata e sem distinguir maiúsculas de minúsculas, sem globs. Verificado na publicação e novamente sempre que uma execução abre o daemon, de modo que remover um host para agentes já publicados. O token não é uma configuração: é da organização, em seu cofre, de modo que cada organização pode nomear um host permitido e somente aquela detentora do token daquela área de trabalho entra. Vazio recusa o backend daemon; uma área de trabalho na sandbox do agente não precisa de entrada |
| `BROWSER_SIGN_IN_CDP_URL` | `""` (vazio) | O navegador com o qual uma pessoa entra em um site a partir de **Configurações → Entradas**, onde nenhum agente referencia um — o serviço `browser` do compose é `http://browser:9222`. Seu host deve estar em `BROWSER_CDP_ALLOWED_HOSTS`. O site tem de ser um endereço público, e somente a pessoa que o abriu pode assisti-lo. Vazio oculta a opção |
| `VISUAL_RENDER_CDP_URL` | `""` (vazio) | O navegador com o qual um [visual](reference/capabilities.md#visuals) é desenhado para uma figura onde nenhum quadro pode rodá-lo — uma resposta no Slack, Telegram ou Mattermost, e a miniatura de painel de uma página. O serviço `browser` do compose é `http://browser:9222`; seu host deve estar em `BROWSER_CDP_ALLOWED_HOSTS`. O desenho não tem acesso a nada dali: cada requisição que faz é respondida pela implantação ou recusada. Vazio envia a um app de chat a resposta sem a figura |
| `BROWSER_EGRESS_PROXY` | `""` (vazio); compose define `http://browser-egress:3128` | O proxy por meio do qual o próprio navegador da implantação tem acesso a cada site. O serviço `browser-egress` do compose é `http://browser-egress:3128` (`docker compose --profile browser up -d browser-egress`): ele resolve cada host ele mesmo, recusa endereços privados, loopback, link-local e de metadados e conecta ao endereço que verificou, de modo que nem um redirecionamento nem rebinding de DNS leva uma página para dentro da rede. Usado por cada navegação sem um proxy de organização e não em um navegador hospedado. Uma ferramenta interna que um agente deveria navegar precisa de uma exceção em `docker/browser-egress/squid.conf`. Vazio envia o navegador direto para fora: defina `BROWSER_EGRESS_PROXY=` no `.env` raiz somente para um navegador fora do compose que não pode ter acesso ao proxy. Sem um proxy, cada site é verificado em sua primeira requisição em uma aba e o navegador resolve seu nome ele mesmo depois, de modo que um nome que faz rebind para um endereço privado mais tarde na mesma aba não é capturado |
| `OUTBOUND_PRIVATE_ALLOWLIST` | `[]` (vazio) | Hosts e redes em sua própria rede a que uma requisição pode ter acesso, embora resolvam para um endereço privado, como uma wiki, um servidor Git ou um servidor MCP: `["wiki", ".corp.example", "10.1.2.0/24"]`. Uma entrada é um host exato (`wiki`, sem distinguir maiúsculas de minúsculas), um sufixo com um ponto inicial (`.corp.example` corresponde a `mcp.corp.example` e `a.b.corp.example`, não a `corp.example` em si), um endereço IP (`10.0.0.5`, `fd00::1`) ou um intervalo CIDR (`10.1.2.0/24`). Um ponto final é descartado, de modo que `wiki.` é `wiki`. Lido pelas etapas de fluxo de trabalho `http.request`, `http.download` e `http.upload`, os conectores `git`, `web` e `s3`, o cliente A2A e conexões MCP. Uma cadeia de requisições recebe a lista somente quando sua primeira URL, aquela que uma pessoa digitou ou vinculou, precisa dela: uma cadeia que começa em um host público nunca precisa, de modo que o redirecionamento, metadados OAuth, cartão A2A ou rastreamento de um site público não pode ter acesso a um host listado. Cada conta de cada organização pode ter acesso a cada porta em um host admitido, de modo que liste somente serviços que verificam sua própria credencial: uma URL vinculada a partir de um gatilho público (um webhook, um formulário, um e-mail) ou a partir dos argumentos de ferramenta de um agente pode nomear qualquer host listado. Endereços loopback, link-local, multicast e de metadados de nuvem são recusados, o que quer que esteja listado: um nome listado que responde um é recusado onde quer que o nome seja resolvido (etapas HTTP de fluxo de trabalho, git, web, S3, A2A, o fluxo OAuth MCP e a própria URL de uma conexão MCP; um nome listado que ainda não resolve ainda pode ser salvo), e o mesmo acontece com um nome com uma resposta privada não listada, referenciando esse endereço. A inicialização recusa uma entrada malformada, que tem acesso a esses endereços (`localhost`, `.internal`, `169.254.169.254`, `127.0.0.0/8`, ou os mesmos endereços escritos por meio do prefixo bem conhecido NAT64 ou 6to4, como `64:ff9b::/96` e `2002::/16`; o próprio prefixo NAT64 de outra rede não pode ser reconhecido, de modo que não o liste se ele traduz para esses endereços), ou que referencia o host do banco de dados, o host Redis ou o próprio host da API, por nome ou endereço (um sufixo que cobre o nome da API é permitido; `doctor` captura um intervalo que cobre o endereço resolvido de um armazenamento). `agenticos cmd doctor` o relata como `private network`: um aviso para um intervalo mais amplo que /16 (IPv4) ou /48 (IPv6), uma falha quando um intervalo cobre o banco de dados ou Redis. A [folha HIPAA](security.md#the-sheet) o lista como `private-network`. Vazio recusa cada endereço privado. Veja [Serviços em sua própria rede](deploy.md#services-on-your-own-network) e [uma conexão](mcp.md#a-connection) |
| `MCP_SERVER_POLICY_FILE` | — | [Arquivo JSON opcional que limita o uso remoto de MCP em toda a implantação e por organização.](mcp.md#enforce-server-access) |
| `MCP_ALLOWED_HOSTS` | `[]` (vazio) | Hosts que somente a URL de uma conexão MCP pode nomear, embora resolvam para um endereço privado, por exemplo um serviço compose: `["postgres-mcp"]`. Ele é mantido de antes de `OUTBOUND_PRIVATE_ALLOWLIST`, que também cobre MCP, e não é um alias: um host listado somente aqui não é acessível por etapas HTTP de fluxo de trabalho, conectores ou A2A. Use-o quando somente MCP deveria ter acesso ao host. Ele é lido pelo mesmo analisador, de modo que aceita as mesmas formas (um sufixo como `.corp.example`, um endereço IP, um intervalo CIDR), um ponto final é descartado (`name.` é `name`), e um nome listado que responde um endereço loopback, link-local ou de metadados de nuvem é recusado onde quer que seja resolvido, a própria URL de uma conexão MCP incluída; um nome listado que ainda não resolve ainda pode ser salvo. Um host listado pode resolver para um endereço privado, mas uma resposta loopback, link-local ou de metadados ainda é recusada: a URL ainda precisa de `http` ou `https`. Pessoas podem entrar em um servidor listado com OAuth: suas requisições de descoberta, registro e token podem ter acesso aos hosts listados, fixados, e a entrada de um servidor público não tem acesso a nenhum. Cada conta na implantação pode ter acesso a cada porta em um host listado, de modo que liste somente um servidor que verifica um token. Uma entrada que tem acesso a endereços de metadados de nuvem, link-local ou loopback, como `169.254.169.254` ou `localhost`, ou referencia o banco de dados, Redis ou a própria API, por nome ou endereço, é recusada na inicialização. Vazio recusa cada endereço interno. Veja [uma conexão](mcp.md#a-connection) |
| `FILE_IO_MAX_WORKERS` | `8` | Tamanho do pool de threads dedicado que roda trabalho de arquivo bloqueante — analisar um envio e ler ou escrever seus bytes. Mantido fora do executor padrão compartilhado do `asyncio`, que também roda `bcrypt` e DNS de host fixado, de modo que uma rajada de envios não pode deixar entrada e requisições de saída enfileiradas atrás deles ([#1108](https://github.com/vstorm-co/agenticos/issues/1108)). Aumente-o em um host que analisa muitos envios de uma vez. Deve ser um inteiro positivo — um valor `0` ou negativo é recusado na inicialização |
| `CHAT_CONVERT_TIMEOUT_SECONDS` | `60` | Quanto tempo uma única conversão DOC → texto do LibreOffice pode rodar antes de ser morta. Muito abaixo dos 600s da base de conhecimento, porque este é um envio interativo |
| `CHAT_CONVERT_MAX_CONCURRENCY` | `2` | Quantas conversões LibreOffice podem rodar de uma vez. Como o subprocesso contorna `FILE_IO_MAX_WORKERS`, esta configuração o limita separadamente |
| `CHAT_CONVERT_KILL_GRACE_SECONDS` | `5` | A espera entre `TERM` e `KILL` quando uma conversão é forçada a parar |
| `CHAT_CONVERT_OUTPUT_MAX_BYTES` | `20971520` (20 MiB) | Teto no arquivo de saída de uma conversão, verificado antes de ser lido de volta |
| `CHAT_TIFF_MAX_INLINE_PAGES` | `10` | Quantas páginas de um TIFF de várias páginas são convertidas para PNG e mostradas ao modelo |
| `CHAT_IMAGE_MAX_PIXELS` | `40000000` (~40 MP) | Limite de pixels por imagem verificado antes de uma página TIFF ser decodificada — uma proteção contra bomba de descompressão |
| `CHAT_ARCHIVE_MEMBER_MAX_BYTES` | `104857600` (100 MiB) | Teto de tamanho descomprimido por membro de um arquivo de escritório baseado em ZIP (ODF, PPTX) |
| `CHAT_ARCHIVE_TOTAL_MAX_BYTES` | `104857600` (100 MiB) | Teto total de tamanho descomprimido em um arquivo de escritório baseado em ZIP |
| `CHAT_ARCHIVE_MAX_MEMBERS` | `2000` | Teto de contagem de membros para um arquivo de escritório baseado em ZIP |
| `WORKSPACE_ARCHIVE_MAX_ENTRIES` | `5000` | Mais arquivos e pastas que um `.zip`/`.tar.gz` anexado pode conter, e mais arquivos que o zip de uma pasta de workspace pode conter |
| `WORKSPACE_ARCHIVE_MAX_BYTES` | `209715200` (200 MiB) | Mais que um arquivo anexado pode descompactar, e mais que o zip de uma pasta de workspace pode carregar |
| `WORKSPACE_ARCHIVE_MAX_RATIO` | `100` | Mais que um arquivo anexado pode descompactar, como múltiplo de seu tamanho comprimido — além disso, ele é recusado como uma bomba de descompressão |
| `WORKSPACE_ARCHIVE_MAX_MEMBER_BYTES` | `104857600` (100 MiB) | Mais que um arquivo em um arquivo anexado pode descompactar — o que uma descompactação contém em memória de uma vez |
| `CHAT_PARSED_TEXT_MAX_CHARS` | `1000000` | Teto no texto extraído armazenado, de modo que um pequeno ZIP/OLE não pode expandir a linha |
| `CHAT_PROMPT_TEXT_MAX_CHARS` | `200000` | Teto por arquivo no texto analisado colado em um prompt sem workspace |
| `CHAT_ATTACHMENT_READ_WAIT_SECONDS` | `120` | Quanto tempo um turno espera por um anexo que uma conexão de analisador de documentos ainda está lendo, de 0 a 900. Além disso, o turno continua e o agente é informado de que o texto ainda está sendo lido. Mantido curto porque o turno mantém sua transação de banco de dados enquanto espera; o compositor mantém Enviar até a leitura ter terminado, de modo que esta espera é para a API, canais e widgets |
| `CHAT_ATTACHMENT_READ_MAX_PAGES` | `300` | Páginas que uma conexão de analisador de documentos lê de um anexo de chat |
| `CHAT_ATTACHMENT_READ_TIMEOUT_SECONDS` | `1800` | Quanto tempo o job em segundo plano espera por uma conexão de analisador de documentos em um anexo de chat |
| `CHAT_ATTACHMENT_READS_PER_MINUTE` | `20` | Anexos de chat que uma pessoa pode enviar para uma conexão de analisador de documentos por minuto. Um além disso não é lido e falha com o motivo; a próxima mensagem da pessoa sobre ele o lê |
| `CHAT_ATTACHMENT_ORG_READS_PER_MINUTE` | `60` | Anexos de chat que uma organização pode enviar para suas conexões de analisador de documentos por minuto, quem quer que os envie, visitantes de uma página hospedada incluídos. Um além disso não é lido e falha com o motivo; a próxima mensagem sobre ele o lê |
| `CHAT_EXTRA_UPLOAD_EXTENSIONS` | vazio | Extensões separadas por vírgula que um chat também aceita além das incorporadas, como `parquet,bin`. Tal arquivo é armazenado sem texto: um agente com um workspace recebe o arquivo, e um sem é informado de que não pode lê-lo. Uma extensão incorporada listada aqui mantém seu próprio leitor |
| `CHAT_TURN_TEXT_MAX_CHARS` | `500000` | Teto agregado no texto de anexo em um turno |
| `DEFAULT_ORG_MONTHLY_BUDGET_USD` | `100` | O teto de gasto mensal com o qual uma **nova** organização começa, em USD, de modo que ela não está a um agente descontrolado de distância de uma conta surpresa. Aplica-se somente na criação; organizações existentes ficam intocadas e qualquer organização pode ser limpa de volta para nenhum teto depois. Deve ser positivo; deixe **vazio** para iniciar organizações sem teto (a postura opt-in mais antiga) |
| `STAV_NOK_PER_USD` | vazio | NOK por USD mantido pelo operador para custos faturados Stav. Finito e positivo; por exemplo, `10` divide NOK por 10 (ilustrativo, não uma taxa atual). Faturas USD e de valor zero não precisam de taxa. Uma fatura válida diferente de zero sem uma taxa utilizável retém seu valor e moeda originais, permanece sem preço e bloqueia mais requisições com teto; ela não recorre a preços de catálogo |
| `DEFAULT_ORG_CURRENCY` | `USD` | Moeda padrão da organização quando configurações da implantação não a substituem. USD se não definido; a moeda deve ter uma taxa. Isso não altera as unidades de preços existentes ou limites USD. |
| `CURRENCY_RATES` | `{"USD":"1"}` | Objeto JSON de unidades de moeda por USD, por exemplo `{"USD":"1","EUR":"0.9","PLN":"4"}`. Inclua USD em exatamente 1; taxas devem ser finitas e positivas. Configurações de administração substituem este documento. |

Para figuras de canal em produção, defina `VISUAL_RENDER_CDP_URL=http://visual-render:9222` e `BROWSER_CDP_ALLOWED_HOSTS=["visual-render"]` em `backend/.env`. `scripts/deploy.sh` então habilita o perfil `visuals` em `docker-compose-prod.yml`; para um início manual, adicione `--profile visuals`.

Navegação pública interativa precisa de um navegador separado: defina `BROWSER_SIGN_IN_CDP_URL=http://browser:9222`, `BROWSER_EGRESS_PROXY=http://browser-egress:3128` e `BROWSER_CDP_ALLOWED_HOSTS=["browser","visual-render"]`. A implantação habilita o perfil `browser`. Agentes usando **Incorporado** herdam `BROWSER_SIGN_IN_CDP_URL` quando seu próprio `cdp_url` está vazio. O navegador interativo tem somente saída por proxy; Squid recusa destinos privados e de metadados. Mantenha `VISUAL_RENDER_CDP_URL=http://visual-render:9222` para desenho isolado. Uma restrição de domínio de agente ausente permite sites públicos; uma lista explícita de domínios ainda se aplica.

O AgenticOS padrão usa navegação **Incorporada** com até 100 etapas por chamada e **Uso de computador → Docker / Sandbox** no runtime `desktop`. Esse runtime inclui as ferramentas de codificação e documentos da bancada de trabalho. Sem uma conexão de contêiner, codificação em área de trabalho e nuvem pessoal permanecem desabilitadas. Um endpoint de navegador ausente ou contêiner de navegador indisponível afeta somente chamadas de navegador; ele não impede o agente de ser publicado ou responder com suas outras ferramentas. Endpoints configurados ainda exigem a lista de permissões do operador.

O AgenticOS trabalha diretamente, a menos que o usuário peça explicitamente subagentes ou trabalho de agente em paralelo. Suas configurações de Delegados habilitam todos os agentes publicados acessíveis na organização atual; permissões ainda se aplicam, pinos explícitos retêm suas versões, e rotinas sem supervisão não ganham esse catálogo. Criação dinâmica de especialistas está desligada.

O renderizador não tem porta publicada ou rota de internet, é compartilhado pela API e worker, e é limitado a 1 CPU e 1 GiB de RAM. Imagens backend publicadas incluem o extra `browser`; uma imagem personalizada precisa de `EXTRAS="--extra browser"`. Se a renderização falhar, a resposta do canal diz explicitamente que a figura não pôde ser anexada. Cada renderização permite no máximo 256 requisições e 32 respostas pendentes; blocos de mapa também compartilham `RATE_LIMIT_MAP_TILES_PER_MINUTE` entre renderizadores.

### O tamanho de uma requisição, em oposição ao tamanho de um arquivo { #the-size-of-a-request-as-opposed-to-the-size-of-a-file }

Cada limite acima é medido em bytes que já chegaram. FastAPI analisa um
corpo multipart para resolver o parâmetro `UploadFile` _antes_ de o manipulador rodar, de modo que
quando um desses tetos é comparado contra `len(data)`, o corpo foi
armazenado em um arquivo temporário e lido para a memória. Atrás de uma sessão, isso não é muito
risco; em `POST /api/v1/embed/{key}/files`, que um estranho detentor de um link pode
acessar, é.

Uma requisição declarando um `Content-Length` maior que o maior de
`MAX_UPLOAD_SIZE_MB`, `CHAT_MAX_UPLOAD_SIZE_MB`, `EMBED_MAX_UPLOAD_SIZE_MB` e
`ML_MAX_UPLOAD_SIZE_MB`, mais 5 MiB para enquadramento multipart, recebe **413** antes que
seu corpo seja lido. Esse teto segue as configurações de envio automaticamente.

O chamador fornece `Content-Length`; requisições em blocos não declaram nenhum e permanecem
sujeitas aos limites por rota, que medem bytes reais. Defina um limite de corpo no
proxy reverso para limitar esses também. Com Nginx, isso também é necessário para permitir
envios acima de seu padrão de 1 MiB: o modelo entregue define
`client_max_body_size 105m;` no host da API e nos locais de envio multipart do console. Páginas do console, autenticação e JSON comum mantêm um limite de 1 MiB.
Aumente ambas as franquias de envio ao aumentar
a maior configuração de envio. Veja [Implantação Nginx](deploy.md#option-b-nginx).
Os arquivos Compose rodam uvicorn sem seu próprio limite de corpo.

Envios ZIP portáteis têm uma franquia separada de 512 MiB em ambos os hosts. O console transmite `/api/portability/{id}/upload` para a API sem armazenar o arquivo em Next.js. Requisições de controle de transferência permitem 4 MiB, e requisições de importação de texto permitem 25 MiB para enquadramento de string JSON, enquanto o documento decodificado ainda tem um limite de 4 MiB. Mantenha esses locais escopados ao substituir a configuração do proxy.

## Autenticação { #authentication }

### JWT { #jwt }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `SECRET_KEY` | (padrão inseguro) | Chave de assinatura JWT. **Deve** ser alterada em produção. Gere com: `openssl rand -hex 32` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Vida útil do token de acesso |
| `REFRESH_TOKEN_EXPIRE_MINUTES` | `10080` | Vida útil do token de atualização (7 dias) |
| `REFRESH_REUSE_GRACE_SECONDS` | `60` | Quanto tempo após uma rotação o token de atualização gasto ainda é respondido, com o mesmo token sucessor cada vez, de modo que uma resposta perdida ou uma rajada de renovações não encerra a sessão; `0` o desliga |
| `SESSION_MAX_LIFETIME_DAYS` | `30` | O mais longo que uma sessão vive desde sua entrada, por mais que renove; o dispositivo então entra novamente |
| `ALGORITHM` | `HS256` | Algoritmo de assinatura JWT |

Validação de produção: `SECRET_KEY` deve ter pelo menos 32 caracteres e não pode
usar o valor padrão em `ENVIRONMENT=production`.

### Cofre de segredos { #secret-vault }

Cada credencial que a plataforma armazena em repouso — chaves de provedor, tokens de bot de canal,
credenciais MCP e segredos da organização — é selada por
`app/core/vault.py`, cujo envelope é derivado da chave mestra **e do
proprietário** (uma organização, ou o membro ao qual uma conexão pessoal pertence). Um
texto cifrado é, portanto, inútil fora do tenant para o qual foi selado.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `VAULT_MASTER_KEY` | (vazio, recorre a `SECRET_KEY`) | Chave mestra para o cofre de segredos — abreviação para versão 1 de `VAULT_MASTER_KEYS`. Exigida fora de `local`/`development` (a menos que o mapa abaixo esteja definido), de modo que um cofre de staging não pode inicializar selado sob o padrão publicado de `SECRET_KEY`. Gere com: `openssl rand -hex 32` |
| `VAULT_MASTER_KEYS` | `{}` | Cada chave mestra ainda em uso, por versão, como JSON — `{"1": "<old>", "2": "<new>"}`. A maior versão sela novos segredos; mais antigas mantêm linhas existentes legíveis até `agenticos cmd vault-rotate` as reenvolver. Quando definido, ele é toda a verdade: `VAULT_MASTER_KEY` deve então estar vazio. Veja [Segredos](secrets.md#operations) |

### Chave de API { #api-key }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `API_KEY` | `change-me-in-production` | Chave de API compartilhada para acesso programático |
| `API_KEY_HEADER` | `X-API-Key` | Nome do cabeçalho HTTP para chave de API |

Validação de produção: `API_KEY` não pode usar o valor padrão em
`ENVIRONMENT=production`.

A admissão de conta local é controlada em **Admin → Implantação → Acesso e
contas**, independentemente do filtro de botão de provedor. Veja
[Entrada somente por provedor](deployment.md#provider-only-sign-in) para a política,
sua imposição na API e o override de recuperação do operador `AUTH_PASSWORD_SIGN_IN_FORCE_ENABLED`.

### OAuth2 (Google) { #oauth2-google }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `GOOGLE_CLIENT_ID` | (vazio) | ID de cliente OAuth2 do Google — entrada, **e** o consentimento do gatilho Gmail |
| `GOOGLE_CLIENT_SECRET` | (vazio) | Segredo de cliente OAuth2 do Google |
| `GOOGLE_REDIRECT_URI` | `http://localhost:8000/api/v1/oauth/google/callback` | URL de retorno OAuth2 |
| `FRONTEND_URL` | `http://localhost:3000` | URL do frontend para redirecionamentos OAuth2 |
| `OAUTH_BRIDGE_URL` | vazio | Broker OAuth HTTPS confiável opcional para contas nativas; veja [Continuar com AgenticOS](integrations.md#continue-with-agenticos). Vazio usa suas próprias credenciais de provedor. |
| `OAUTH_BRIDGE_ACCESS_KEY` | vazio | Chave de implantação somente do servidor emitida após revisão; solicite acesso em dev@vstorm.co. Sem ela, a opção de conexão compartilhada fica oculta. |
| `DESKTOP_DEEP_LINK_SCHEME` | `agenticos` | O esquema que o shell de área de trabalho registra para uma entrada entregue ao navegador do sistema ([Área de trabalho](desktop.md#signing-in)). O retorno constrói um redirecionamento a partir dele, de modo que é uma configuração, em vez de qualquer coisa que um chamador pode escolher |

Obtendo o par: [console do Google Cloud](https://console.cloud.google.com/) →
APIs e Serviços → Credenciais → Criar ID de cliente OAuth → **Aplicativo da web**.

O URI de redirecionamento autorizado é o retorno do **backend**, não do frontend -
`http://localhost:8000/api/v1/oauth/google/callback` por padrão, e o que quer que
`GOOGLE_REDIRECT_URI` diga em uma implantação. O Google troca o código com a
API, que então envia o navegador adiante para `FRONTEND_URL`. Registrar a
URL do frontend em vez disso é o erro que vale nomear: a tela de consentimento funciona, e
o retorno dá 404.

O navegador é enviado adiante com um código de uso único, de um minuto, nunca os próprios tokens de sessão:
um token em uma URL de redirecionamento chega à barra de endereços, o
log de acesso do servidor frontend, e o `Referer` da próxima requisição de mesma origem,
e o token de atualização é bom por uma semana. O frontend troca o código pelo
par de tokens de servidor para servidor em `POST /api/v1/oauth/exchange`, que o resgata
exatamente uma vez.

### Entrada com GitHub { #github-sign-in }

Após configurar as credenciais do backend, adicione `github` ao `OAUTH_PROVIDERS` do frontend.
Use um GitHub OAuth App dedicado para entrada no console.
Acesso a repositório para agentes é configurado separadamente.

| Configuração do backend | Finalidade |
| --- | --- |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | Credenciais do GitHub OAuth App |
| `GITHUB_REDIRECT_URI` | Padrão: `http://localhost:8000/api/v1/oauth/github/callback` |

Registre o retorno exato no GitHub OAuth App. O fluxo solicita
`user:email` e lê o endereço primário verificado de `/user/emails`,
inclusive endereços privados. Ele usa PKCE e as regras existentes de convite,
registro e sessão. O backend descarta o token do provedor após a
entrada.

### Entrada única (OIDC genérico) { #single-sign-on-generic-oidc }

Qualquer provedor de identidade que publica um documento de descoberta: Microsoft Entra ID,
Okta, Keycloak, Auth0, Authentik, Google Workspace por meio de seu endpoint OIDC. Uma
empresa auto-hospedando isso já roda um, e não criará senhas locais
para sua equipe — sem isso, seu MFA e seu desligamento são resolvidos duas vezes.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `OIDC_ISSUER` | (vazio) | A URL do emissor. Vazio significa nenhum SSO, e o retorno responde 404 |
| `OIDC_CLIENT_ID` | (vazio) | O cliente que o provedor emitiu para esta implantação |
| `OIDC_CLIENT_SECRET` | (vazio) | Seu segredo |
| `OIDC_REDIRECT_URI` | `http://localhost:8000/api/v1/oauth/oidc/callback` | O retorno, registrado no provedor |
| `OIDC_SCOPES` | `openid email profile` | Separado por espaço. Adicione o próprio escopo do provedor onde ele precisa de um para as reivindicações |
| `OIDC_VERIFIED_CLAIM` | (vazio) | Uma terceira reivindicação para aceitar como "este endereço está confirmado", para um provedor que a referencia algo próprio |
| `OIDC_GROUPS_CLAIM` | (vazio) | A reivindicação listando os grupos de uma pessoa, geralmente `groups`. Definido, cada entrada aplica os [mapeamentos de grupo de diretório](directory.md#directory-group-mappings); vazio deixa vínculos sozinhos. Recusado junto com `LDAP_URL` |
| `MATRIX_OIDC_HOMESERVERS` | `{}` | Um objeto JSON de um nome de servidor Matrix para a URL de cliente de seu homeserver, `{"example.org": "https://matrix.example.org"}`, para homeservers cujas contas são a entrada deste provedor e nada mais. Um remetente ali, escrevendo para um bot naquela URL, é vinculado sem `link` ao membro cuja entrada carregou esse nome de usuário — veja [Matrix](channels.md#matrix). Definido, cada entrada registra `preferred_username`. Somente para um provedor que nunca reutiliza um nome de usuário ou deixa pessoas alterarem o próprio. Precisa de `OIDC_ISSUER` |
| `OIDC_REQUIRED_ACR_VALUES` | (vazio) | Contextos de autenticação separados por espaço que este emissor afirma após MFA. Com isso definido, o AgenticOS solicita esses valores e exige um `acr` correspondente no token ID verificado. |

Para exigir MFA por meio de seu provedor de identidade, aplique sua política MFA ao cliente AgenticOS. Se o emissor envia uma reivindicação `acr` em seu token ID, defina `OIDC_REQUIRED_ACR_VALUES` para os valores que ele documenta para MFA. Os valores são específicos do emissor. Valores ausentes e não aceitos impedem a entrada. A resposta UserInfo fornece campos de perfil e não tem influência nesta verificação.

Para uma implantação somente OIDC, desligue a entrada local e configure somente o provedor de identidade pretendido. Implante a política com uma conta de teste antes de desabilitar o acesso local. Revogue sessões existentes se a nova política deve ter efeito imediatamente.

O emissor é a única URL. Autorização, token, userinfo e JWKS vêm de
`<issuer>/.well-known/openid-configuration`, que o provedor mantém correto
em uma rotação de chave ou uma mudança de endpoint — de modo que não há mais endpoints para
errar sutilmente. O fluxo é código de autorização com PKCE.

As reivindicações são lidas do token ID, e do **endpoint UserInfo** quando
o token ID não as carrega. Um provedor tem direito de manter `email` e sua
reivindicação de verificação em UserInfo e não colocar nenhum no token, de modo que ler somente o
token recusaria um provedor inteiramente conforme a uma requisição de distância de uma identidade válida.

Dois botões no frontend, configurados ali:

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `OAUTH_PROVIDERS` | `google,oidc,ldap,kerberos` | Ordem de exibição/filtro para provedores backend configurados. Vazio oculta botões de provedor. Senhas locais são controladas separadamente em Admin → Implantação → Acesso e contas. |
| `OIDC_DISPLAY_NAME` | `SSO` | Como o botão chama o provedor: `Acme SSO`, `Okta` |
| `OIDC_ICON` | (vazio) | `google`, `github` ou `microsoft` — as marcas que a página de entrada já entrega. Qualquer outra coisa desenha uma chave simples |

Onde cada emissor vive, e o que registrar:

| Provedor | Emissor | Registre o URI de redirecionamento como |
| --- | --- | --- |
| **Entra ID** | `https://login.microsoftonline.com/<tenant-id>/v2.0` | Um URI de redirecionamento de plataforma **Web** no registro do app. Conceda `openid`, `email`, `profile` sob permissões de API. Sob **Configuração de token**, adicione as reivindicações opcionais `email` e `xms_edov` ao token **ID** |
| **Okta** | `https://<org>.okta.com` (ou `/oauth2/<id>` de um servidor de autorização personalizado) | Um URI de redirecionamento de entrada em um aplicativo **Web** |
| **Keycloak** | `https://<host>/realms/<realm>` | Um URI de redirecionamento válido em um cliente confidencial com fluxo padrão habilitado |

Duas coisas que a plataforma exige de qualquer provedor para o qual é apontada:

- **O endereço deve ser confirmado.** Duas reivindicações são aceitas: o padrão
  `email_verified`, e `xms_edov` do Entra ID, que é o que o Entra envia em vez disso
  - ele não emite nenhum `email_verified`, e é uma **reivindicação opcional** que você
    habilita no registro do app, de modo que um tenant Entra que não a habilitou
    não envia nenhuma e cada entrada é recusada. `OIDC_VERIFIED_CLAIM` referencia uma terceira
    para um provedor que a chama de outra coisa. Ausente conta como não verificado: um
  endereço não confirmado significa que qualquer pessoa naquele provedor pode reivindicar o endereço de trabalho de qualquer pessoa,
    e a lista de permissões de domínio abaixo é construída sobre um endereço significando
    algo.
  No Entra, a reivindicação tem de estar no **token ID**: seu endpoint UserInfo
  retorna somente `sub`, `name`, `family_name`, `given_name`, `picture` e
  `email`. `OIDC_VERIFIED_CLAIM` tem de nomear uma reivindicação cujo *valor* é verdadeiro para um
  endereço confirmado; nomear uma que cada token carrega, como `sub`, não confirma
  nada e não é aceito. Uma entrada recusada registra
  `oauth_callback_claims_rejected` com a condição falhada (`reason`) e os
  nomes, nunca os valores, das reivindicações recebidas.
- **Um `sub` estável.** A conta é associada a ele, não no endereço, de modo que uma
  pessoa que altera seu nome ou cujo domínio é comprado mantém seu histórico -
  e o próximo detentor de um endereço liberado não o herda. Ele é armazenado
  **com namespace pelo emissor**, porque um `sub` é único dentro de seu emissor e
  em nenhum outro lugar: apontar a implantação para um tenant ou realm diferente não pode
  então autenticar um novo principal na conta de um antigo.

A política de inscrição se aplica aqui exatamente como se aplica ao formulário de registro:
uma implantação `invite_only` recusa uma entrada SSO de alguém que ninguém convidou,
e uma lista de domínios permitidos recusa um endereço fora dela, com a mesma
frase na página de entrada. Veja
[Quem pode se registrar](deployment.md#who-may-register).

Com `OIDC_GROUPS_CLAIM` definido, os grupos do provedor decidem vínculos: os
[mapeamentos de grupo de diretório](directory.md#directory-group-mappings) de cada organização
juntam pessoas com um papel e as colocam em grupos, e um grupo mapeado admite uma
primeira entrada em uma implantação `invite_only` da forma que um convite faz. Um excesso de grupo do Entra
ID é recusado, em vez de lido como "nenhum grupo" — veja
[A reivindicação de grupos por OIDC](directory.md#the-groups-claim-over-oidc).

SAML e SCIM não são implementados. A maioria dos provedores de identidade que uma empresa de médio porte
roda fala OIDC, e estas configurações são tudo o que eles precisam. Um diretório
sem provedor de identidade na frente dele pode ser usado diretamente — veja abaixo.

### Entrada por diretório (LDAP) { #directory-sign-in-ldap }

Entrar com uma conta Active Directory, OpenLDAP ou FreeIPA, vinculando-se como
ela. [Entrada por diretório e grupos](directory.md) explica a entrada, o que ela
recusa e como grupos são lidos. `LDAP_URL` vazio o desliga, e a rota
responde 404.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `LDAP_URL` | (vazio) | `ldaps://host[:port]`, ou `ldap://` com StartTLS |
| `LDAP_START_TLS` | `false` | Atualizar uma conexão `ldap://` antes de vincular |
| `LDAP_ALLOW_PLAINTEXT` | `false` | Aceitar `ldap://` sem StartTLS, que envia senhas em claro. Recusado na inicialização caso contrário |
| `LDAP_CA_CERT_FILE` | (vazio) | Um pacote PEM contra o qual verificar o certificado do diretório, para uma CA de empresa |
| `LDAP_BIND_DN` / `LDAP_BIND_PASSWORD` | (vazio) | A conta de serviço com a qual uma entrada busca. Ambos ou nenhum; nenhum busca anonimamente |
| `LDAP_USER_BASE_DN` | (vazio) | Onde contas são buscadas. Exigido com `LDAP_URL` |
| `LDAP_USER_FILTER` | corresponde a `uid`, `sAMAccountName`, `userPrincipalName` ou `mail` | Deve conter `{username}`, que é escapado antes de ser colocado |
| `LDAP_EMAIL_ATTRIBUTE` | `mail` | O endereço da conta |
| `LDAP_NAME_ATTRIBUTE` | `displayName` | O nome de exibição da conta |
| `LDAP_ID_ATTRIBUTE` | `entryUUID` | O identificador estável ao qual a conta é associada — `objectGUID` no Active Directory |
| `LDAP_GROUP_ATTRIBUTE` | `memberOf` | De onde os grupos da conta são lidos |
| `LDAP_GROUP_BASE_DN` | (vazio) | Buscar aqui por grupos em vez disso, para um diretório sem `memberOf` |
| `LDAP_GROUP_FILTER` | `(member={dn})` | A busca de grupo, com `{dn}` ou `{username}` |
| `LDAP_TIMEOUT_SECONDS` | `10` | Timeout de conexão e leitura para cada requisição de diretório |

O frontend mostra o formulário com `ldap` em `OAUTH_PROVIDERS`, e o referencia com
`LDAP_DISPLAY_NAME` (padrão `LDAP`).

### Entrada Kerberos { #kerberos-sign-in }

Entrada integrada do Windows por meio de SPNEGO, resolvendo o principal do ticket
por meio do diretório acima — de modo que precisa de `LDAP_URL`, e uma imagem construída com o
extra `kerberos`. Veja [Entrada integrada do Windows](directory.md#integrated-windows-sign-in-kerberos).

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `KERBEROS_ENABLED` | `false` | Oferecer entrada Kerberos. Recusado na inicialização sem `LDAP_URL` |
| `KERBEROS_KEYTAB` | (vazio) | O keytab contendo a chave do serviço. Vazio usa o keytab padrão (`KRB5_KTNAME`, senão `/etc/krb5.keytab`) |
| `KERBEROS_SERVICE_PRINCIPAL` | (vazio) | `HTTP/<api host>@<REALM>`. Vazio aceita um ticket para qualquer principal no keytab |
| `LDAP_KERBEROS_FILTER` | `(userPrincipalName={principal})` | Como o principal é encontrado no diretório: `{principal}` é `user@REALM`, `{username}` a parte antes de `@` |

O frontend mostra o botão com `kerberos` em `OAUTH_PROVIDERS`, e o informa
com `KERBEROS_DISPLAY_NAME` (padrão `Kerberos`).

## Banco de dados (PostgreSQL) { #database-postgresql }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `POSTGRES_HOST` | `localhost` | Host PostgreSQL |
| `POSTGRES_PORT` | `5432` | Porta PostgreSQL |
| `POSTGRES_USER` | `postgres` | Usuário PostgreSQL |
| `POSTGRES_PASSWORD` | (vazio) | Senha PostgreSQL |
| `POSTGRES_DB` | `agenticos` | Nome do banco de dados |
| `POSTGRES_SSLMODE` | (vazio) | Criptografar a conexão: `require`, `verify-ca` ou `verify-full`. Vazio é texto simples. Veja [Conexões criptografadas](#encrypted-connections-tls) |
| `DB_POOL_SIZE` | `5` | Tamanho do pool de conexões |
| `DB_MAX_OVERFLOW` | `10` | Máximo de conexões de overflow |
| `DB_POOL_TIMEOUT` | `5` | Segundos que uma requisição espera por uma conexão livre antes de ser respondida `503` com `Retry-After`. Curto de propósito: uma requisição que esperou 30 s estava perdida de qualquer forma, e a fila de requisições em espera manteve o pool cheio depois que a rajada já tinha passado |

Propriedades computadas:

- `DATABASE_URL` -- string de conexão assíncrona (`postgresql+asyncpg://...`)
- `DATABASE_URL_SYNC` -- string de conexão síncrona para Alembic

## Redis { #redis }

Os arquivos compose rodam **Valkey** (`valkey/valkey:8-alpine`), o fork BSD-3-Clause do
Redis 7.2, em vez do próprio Redis, que é RSALv2 ou SSPL-1.0 desde 7.4.0 -
nenhuma licença de código aberto ([licenças](licenses.md)). Ele fala o mesmo protocolo
na mesma porta, de modo que as configurações abaixo, o esquema `redis://` e o nome de serviço `redis`
ficam inalterados, e uma implantação que aponta estes para um Redis, Valkey ou
Elasticache gerenciado em vez disso funciona exatamente como antes.

Ele é rodado como um cache e nada mais: `--save ''`, nenhum volume, de modo que começa vazio
após cada reinicialização. Tudo o que a plataforma mantém aqui — contadores de limite de taxa,
reivindicações de deduplicação de canal, respostas de vínculo — carrega um TTL e se reconstrói.

Um snapshot não comprou nada e custou uma interrupção: Valkey 8 faz fork do Redis 7.2 e recusa
um RDB escrito pelo Redis 7.4, de modo que a primeira implantação em um host que tinha rodado
`redis:7-alpine` entrou em loop de falha e levou cada serviço que espera pelo cache com
ele. Uma instância gerenciada que persiste está bem; a plataforma não depende
dela de qualquer forma.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `REDIS_HOST` | `localhost` | Host Redis |
| `REDIS_PORT` | `6379` | Porta Redis |
| `REDIS_PASSWORD` | (nenhum) | Senha Redis (opcional) |
| `REDIS_DB` | `0` | Número do banco de dados Redis |
| `REDIS_SSL` | `false` | Criptografar a conexão (`rediss://`). Veja [Conexões criptografadas](#encrypted-connections-tls) |

## Conexões criptografadas (TLS) { #encrypted-connections-tls }

Ambos os armazenamentos conectam em texto simples por padrão. Em um único host com Postgres e
Redis na mesma rede Docker, isso está bem, e é o que os arquivos compose entregues
rodam. Em um Postgres gerenciado, ou um Redis em outro nó, criptografar a
conexão é o controle de segurança de transmissão que um revisor pede primeiro (HIPAA
§164.312(e), SOC 2 CC6.7).

Definir `POSTGRES_SSLMODE` constrói a URL que cada driver entende — `?ssl=<mode>`
para o asyncpg do app, `?sslmode=<mode>` para o psycopg2 do Alembic — e `REDIS_SSL`
muda o esquema Redis para `rediss://`. `require` criptografa a conexão;
`verify-ca` e `verify-full` também verificam o certificado do servidor.

`REDIS_SSL` também pede uma cadeia de certificados válida e um nome de host correspondente na
própria URL, em vez de deixar ambos para os padrões do redis-py.

!!! warning "Uma CA privada é um arquivo que os drivers leem, não o armazenamento de confiança do SO"

    Nenhum driver consulta o armazenamento de confiança do contêiner, e a imagem roda como um
    usuário não-root sem entrypoint que poderia reconstruí-lo. asyncpg e libpq
    ambos leem o arquivo CA que `PGSSLROOTCERT` referencia; redis-py confia em qualquer pacote para o qual o
    OpenSSL aponta, que `SSL_CERT_FILE` substitui. Aponte `PGSSLROOTCERT` para
    a CA e `SSL_CERT_FILE` para um pacote que também contém as raízes públicas (veja
    [CA personalizada](#custom-ca)) — `verify-ca` e `verify-full` falham sem o
    primeiro, já que asyncpg então procura `~/.postgresql/root.crt` e não encontra nada.

!!! note "Cada serviço que abre uma conexão de armazenamento precisa da alteração"

    `app`, `migrate` e `worker` cada um conecta ao Postgres e Redis, e
    os arquivos compose entregues fixam `POSTGRES_HOST=db` e `REDIS_HOST=redis` no
    `environment` de cada um, que vence um arquivo env. Então um armazenamento gerenciado é
    um arquivo de override que alcança todos os três, não uma linha em `.env`.

```yaml
# docker-compose.managed.yml - a managed Postgres and Redis, verified against a
# private CA. Run with `docker compose -f docker-compose.yml -f docker-compose.managed.yml up -d`.
x-managed: &managed
  environment:
    POSTGRES_HOST: db.internal.example.com
    POSTGRES_SSLMODE: verify-full
    PGSSLROOTCERT: /run/tls/managed-ca.crt
    REDIS_HOST: redis.internal.example.com
    REDIS_SSL: "true"
    SSL_CERT_FILE: /run/tls/ca-bundle.pem
  volumes:
    - ./ca/managed-ca.crt:/run/tls/managed-ca.crt:ro
    - ./ca/ca-bundle.pem:/run/tls/ca-bundle.pem:ro

services:
  app: *managed
  migrate: *managed
  worker: *managed
```

Os serviços incluídos `db` e `redis` continuam iniciando, não usados; `agenticos cmd
doctor` mostra qual armazenamento cada conexão realmente acessou e se foi
criptografada (`postgres: tls=on/off`, `redis: tls=on/off`, de `pg_stat_ssl` e do
esquema URL).

## CA personalizada { #custom-ca }

O backend roda em contêineres que não veem o armazenamento de confiança do host, de modo que
conexões a um servidor de modelo ou outro endpoint cujo certificado vem da
sua própria CA falham com `CERTIFICATE_VERIFY_FAILED`. Monte um pacote PEM em `app`
e `worker` e defina `SSL_CERT_FILE` para seu caminho: provedores de modelo, conexões MCP,
Redis e a maioria dos outros clientes leem suas CAs confiáveis desse arquivo,
enquanto S3 e Bedrock leem `AWS_CA_BUNDLE` e fontes Git `GIT_SSL_CAINFO`. O
arquivo substitui a lista padrão, em vez de adicionar a ela, de modo que o pacote deve conter
as raízes públicas, bem como sua CA.

## E-mail (SMTP) { #email-smtp }

A implantação envia e-mail por meio de um servidor SMTP, e uma sem nenhum configurado
não falha — ela roda, e cada fluxo dependente de e-mail para silenciosamente, nenhum deles
se anunciando:

- **entrada sem senha e redefinições de senha** — os e-mails de link mágico e redefinição
  são as formas de autoatendimento para entrar em uma conta;
- **convites** — um endereço convidado nunca recebe e-mail (o console agora diz isso,
  em vez de reivindicar que enviou um, #1484);
- **notificações** — uma violação de orçamento, uma solicitação de aprovação, um relatório de uso, o
  aviso enviado quando um administrador age como outra conta.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `SMTP_HOST` | `localhost` | Host do servidor SMTP |
| `SMTP_PORT` | `587` | Porta do servidor SMTP. `587` e `25` negociam STARTTLS; `465` abre TLS desde o início |
| `SMTP_USER` | (vazio) | Nome de usuário com o qual o relay autentica, ao lado de `SMTP_PASSWORD`. Deixe vazio para um relay não autenticado |
| `SMTP_PASSWORD` | (vazio) | Senha para esse nome de usuário |
| `SMTP_TLS` | `true` | Se criptografar a conexão. A porta escolhe o esquema — STARTTLS em `587`, TLS implícito em `465` — a menos que `SMTP_TLS_MODE` diga o contrário. Defina `false` somente para um relay não criptografado, como um servidor local em `25` |
| `SMTP_TLS_MODE` | `auto` | Como a conexão criptografada é aberta. `auto` deixa a porta escolher; `implicit` abre TLS desde o primeiro byte e `starttls` negocia a atualização, qualquer que seja a porta. Ignorado quando `SMTP_TLS=false` |
| `EMAIL_FROM` | `noreply@agenticos.com` | O endereço `From` em cada mensagem |
| `EMAIL_FROM_NAME` | `agenticos` | O nome de exibição mostrado ao lado desse endereço |

!!! note "Como a conexão é criptografada"

    `SMTP_TLS` é o toggle ligado/desligado; a porta escolhe o esquema. O padrão entregue
    — `587` com `SMTP_TLS=true` — negocia STARTTLS, que é o que um
    servidor de submissão conforme aos padrões espera. Use `465` para um servidor que
    quer TLS implícito em vez disso, e `SMTP_TLS=false` em `25` para um relay em texto simples.

    Um servidor que fala TLS implícito em uma porta diferente de `465` — `8465`, digamos —
    precisa de `SMTP_TLS_MODE=implicit`, porque `auto` lhe ofereceria um handshake em texto simples
    e cada envio falharia. `starttls` é o caso espelho.

## Trabalho em segundo plano { #background-work }

Jobs enfileiram no PostgreSQL e rodam em um worker, `python -m app.worker`, a partir da
mesma imagem que a API. Não há servidor para apontá-lo e nenhuma chave: o worker
tem acesso ao banco de dados a que a API tem acesso. Cada configuração abaixo é por processo worker.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `WORKER_POOLS` | `agent,eval,ingest,system,workflow` | Os pools que este processo serve. Rode um segundo worker com `ingest` para colocar análise em um host próprio. Algum worker tem de servir `eval`, ou execuções de avaliação esperam enfileiradas até serem falhadas um dia depois, e uma lista definida antes de o pool `workflow` existir precisa que ele seja adicionado, ou nenhum worker roda nós de fluxo de trabalho; `agenticos cmd doctor` referencia um pool que nenhum worker ao vivo serve |
| `WORKER_AGENT_CONCURRENCY` | `10` | Execuções de agente e disparos de gatilho de uma vez |
| `WORKER_EVAL_CONCURRENCY` | `4` | Execuções de avaliação de uma vez. Cada uma mantém sua vaga pela execução inteira, de modo que avaliações têm um pool próprio e nunca mantêm uma que uma execução de agente precisa |
| `WORKER_WORKFLOW_CONCURRENCY` | `5` | Nós de fluxo de trabalho de uma vez. Dimensione a memória do worker para esse número deles no maior arquivo que um nó pode conter |
| `WORKER_SYSTEM_CONCURRENCY` | `4` | Varreduras, limpezas e relatórios de uma vez |
| `WORKER_INGEST_CHILDREN` | `2` (`1` nos arquivos compose entregues) | Processos filhos para análise e embedding, um job cada por vez |
| `WORKER_INGEST_MEMORY_MB` | `1536` | O que um filho pode conter, com o que quer que ele iniciou, antes que o watchdog o pare |
| `WORKER_INGEST_MAX_JOBS` | `100` | Jobs que um filho roda antes de ser substituído |
| `WORKER_INGEST_IDLE_SECONDS` | `0` | Segundos sem um job após os quais um filho é parado, devolvendo sua memória. O próximo arquivo espera enquanto um novo começa e importa o aplicativo. `0` mantém os filhos rodando |
| `WORKER_LEASE_SECONDS` | `60` | Quanto tempo um job reivindicado é mantido sem um heartbeat |
| `WORKER_BREAKER_DEATHS` | `5` | Mortes de worker em sequência, em jobs de um tipo, que pausam o tipo |
| `WORKER_HEALTH_FILE` | `/tmp/agenticos-worker-alive` | O arquivo que a sonda do contêiner lê |
| `WORKER_MEMORY_LIMIT` | `4g`, `2560M` no compose de produção | O próprio limite de memória do contêiner — uma variável compose, não uma configuração |
| `BACKGROUND_JOB_RETENTION_DAYS` | `14` | Jobs terminados mantidos para a página Jobs em segundo plano |

**Dimensione memória a partir dos filhos, não da contagem de jobs.** Um worker contém
cerca de 450 MB para seu aplicativo importado, e cada filho de ingestão outro tanto
mais o documento que está analisando. `WORKER_INGEST_MEMORY_MB` fica abaixo do
limite do contêiner de propósito: o watchdog para um filho que o ultrapassa e
escreve por quê no job, onde o assassino por falta de memória do kernel deixaria somente
um processo morto. Aumente `WORKER_INGEST_CHILDREN` em um host com memória de sobra,
e o limite do contêiner com ele.

**Um job que mata seu processo não pode entrar em loop.** Sua tentativa é contada quando é
reivindicada, de modo que um filho que o kernel mata no meio da análise gastou uma, e após
`max_attempts` o job está morto. Um tipo cujos jobs matam seu worker
`WORKER_BREAKER_DEATHS` vezes em sequência é pausado, e cada proprietário da
implantação é informado; nada o reivindica até que um deles o retome na
página Jobs em segundo plano. A contagem é mantida por organização: um tenant cujos jobs
continuam matando seu worker pausa o tipo somente para si, e jobs que pertencem a
nenhuma organização compartilham uma contagem para a implantação inteira.

**O que um job deixa para trás é fechado mesmo quando isso falha uma vez.** Um job que
termina para sempre pode deixar um documento `processing` ou um log de sincronização `running`. O
worker os fecha conforme o job termina, e o processo de recuperação tenta novamente um fechamento que falhou -
o banco de dados fora do ar na época — por um dia.

Um worker que morre devolve seus jobs dentro de `WORKER_LEASE_SECONDS`: o resgate de outro
worker aceita o arrendamento expirado e escreve o job como uma morte de worker.
Uma implantação não custa a um job uma tentativa — o worker para de reivindicar,
deixa jobs em execução terminarem por 30 segundos, e devolve o restante. Os arquivos compose
permitem 45 segundos antes de matá-lo.

A health check do contêiner lê `WORKER_HEALTH_FILE`, que o heartbeat
toca após cada batida que chegou ao banco de dados, de modo que um worker vivo
mas cortado do Postgres lê `unhealthy`. É um arquivo, em vez de um endpoint HTTP,
porque o worker não serve nada.

Não há `HEALTHCHECK` em `backend/Dockerfile`. A imagem é iniciada como
processos diferentes — a API, o worker e as migrações — e uma sonda para
um é um alarme falso permanente em outro, de modo que cada definição de serviço carrega
a própria.

### Validade de aprovação { #approval-expiry }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `APPROVAL_EXPIRY_HOURS` | `72` | Quanto tempo uma chamada de ferramenta em espera espera antes que a varredura horária a negue por timeout |
| `QUESTION_EXPIRY_HOURS` | `24` | Quanto tempo uma execução espera na pergunta não respondida de um agente antes que a mesma varredura a encerre |

Três dias porque tem de abranger um fim de semana: a aprovação que chega na sexta-feira à
tarde é aquela que ninguém decide, e expirá-la no sábado seria expirá-la
por ter sido pedida na hora errada. Encurte-o onde uma fila é assistida
durante o dia de trabalho e um pedido obsoleto é pior que um lento; alongue-o onde
aprovações são um ritual semanal. Expirar uma chamada também **encerra sua execução** — veja
[Governança](governance.md#a-decision-nobody-makes) para o que isso resolve e o que
deliberadamente deixa sozinho.

### Colheita de execuções obsoletas { #stale-run-reaping }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `RUN_HEARTBEAT_SECONDS` | `15` | Com que frequência o processo executando uma execução a carimba viva enquanto seu modelo trabalha |
| `STALE_RUN_REAPED_AFTER_SECONDS` | `120` | Quanto tempo uma execução `running` pode ficar sem um sinal de vida antes que a varredura por minuto decida que seu processo morreu e a encerre como `failed`. Pelo menos três `RUN_HEARTBEAT_SECONDS`, que a inicialização verifica; zero ou abaixo desliga a varredura |

A linha de uma execução é confirmada antes que seu modelo seja chamado, de modo que um worker morto no meio da execução
a deixa `running` sem nada restante para terminá-la. O teto não tem de
ser exato — uma execução ao vivo que a varredura encerra mesmo assim é revertida por sua própria escrita terminal
— de modo que defina-o bem além de sua execução legítima mais longa e não mais perto. Veja
[Governança](governance.md#a-run-whose-process-died).

### Execuções de fluxo de trabalho { #workflow-runs }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `WORKFLOW_RUN_MAX_INPUT_BYTES` | `262144` | A maior carga com a qual uma execução pode ser iniciada, como JSON compacto. Ela é mantida na execução para seu nó `core.input`, de modo que uma maior é recusada com `413` antes que a execução seja admitida |
| `WORKFLOW_RUN_MAX_FILE_BYTES` | `1073741824` | Os mais bytes de arquivo que uma execução pode armazenar, todas as suas etapas de arquivo juntas. Uma etapa cujo arquivo passaria disso falha com `FILE_QUOTA_EXCEEDED` e não armazena nada |
| `WORKFLOW_ORG_MAX_FILE_BYTES` | `21474836480` | O mesmo para uma organização, em cada execução que ainda contém seus arquivos |
| `WORKFLOW_WEBHOOK_RESPONSE_TIMEOUT_SECONDS` | `30` | Quanto tempo uma entrega de webhook cujo grafo tem uma etapa Responder ao webhook espera por sua resposta antes de ser respondida `202` e a execução continuar. Um proxy na frente com um timeout de leitura mais curto corta a espera primeiro |
| `WORKFLOW_DISPATCH_LEASE_SECONDS` | `120` | Quanto tempo a reivindicação de um worker em um nó de fluxo de trabalho se mantém antes de ser tratada como abandonada. O worker a renova a cada terço de um arrendamento enquanto o nó roda, de modo que ela limita quanto tempo um worker morto fica despercebido, não quanto tempo um nó pode levar |
| `WORKFLOW_RETRY_CEILING` | `3` | As mais tentativas falhadas ou interrompidas que um nó recebe: tentativas que falharam, e tentativas cortadas por um worker morrendo. Uma tentativa que espera — em uma aprovação, ou um backoff que o nó pediu — não conta, de modo que somente o prazo, orçamento ou um cancelamento da execução limita com que frequência um nó espera |
| `WORKFLOW_RETRY_BACKOFF_BASE_SECONDS` | `5` | A espera antes da primeira nova tentativa de um nó; a espera antes de cada nova tentativa posterior dobra |
| `WORKFLOW_RETRY_BACKOFF_MAX_SECONDS` | `300` | O mais longo que qualquer uma espera pode crescer. Estes três se aplicam a um nó cujo `policy.retry` não define nenhum |
| `WORKFLOW_NODE_MAX_OUTPUT_BYTES` | `10485760` | JSON UTF-8 compacto combinado de um resultado de tentativa, saída de execução e resposta de webhook. Resultados maiores falham com `NODE_OUTPUT_TOO_LARGE` sem nova tentativa automática; taxas incorridas sobrevivem. Dividir também verifica no máximo 10.000 itens expandidos e bytes projetados conservadores antes de copiá-los |
| `WORKFLOW_RUN_MAX_INLINE_RESULT_BYTES` | `67108864` | Reservas retidas de entrada compacta, snapshot de rascunho, carga Wait e resultado por execução; pequenos registros de controle terminal são isentos |
| `WORKFLOW_ORG_MAX_INLINE_RESULT_BYTES` | `1073741824` | Reservas de carga inline em execuções retidas de uma organização; retenção libera reservas por meio de contadores |
| `WORKFLOW_FOREACH_MAX_ITEMS` | `1000` | A lista mais longa que um `control.foreach` itera. Uma mais longa falha o loop com `FOREACH_TOO_MANY_ITEMS`, em vez de ser truncada |
| `WORKFLOW_FOREACH_MAX_MANIFEST_BYTES` | `1048576` | A maior lista que um loop congela, como JSON. Uma maior falha o loop com `FOREACH_LIST_TOO_LARGE` |
| `WORKFLOW_FOREACH_MAX_OUTPUT_BYTES` | `10485760` | Resultados produzidos mais recentes e erros não tratados mais sobrecarga de coleta, medidos antes de carregar seu JSON. Coletas maiores falham com `FOREACH_OUTPUT_TOO_LARGE`; produza valores menores ou referências de arquivo |
| `WORKFLOW_FOREACH_MAX_DEPTH` | `3` | Quão profundo loops podem aninhar. Um grafo com loops mais profundos não pode ser publicado |
| `WORKFLOW_RUN_MAX_NODE_RUNS` | `10000` | As mais execuções de nó que uma execução pode criar, iterações de loop incluídas. Uma iteração que passaria disso falha a execução com `NODE_RUN_LIMIT` |
| `WORKFLOW_MAX_ACTIVE_NODE_RUNS_PER_ORG` | `5000` | O mais trabalho de nó enfileirado ou em execução que uma organização pode conter de uma vez. Um início reserva a contagem de nós de seu grafo contra isso, e um acima disso é recusado com `429` até o trabalho em execução drenar. Deve ser pelo menos `WORKFLOW_GRAPH_MAX_NODES` |
| `WORKFLOW_MAX_ACTIVE_NODE_RUNS_PER_PRINCIPAL` | `2000` | O mesmo teto para um único chamador, contado em cada organização em que ele roda, de modo que uma pessoa que pode criar organizações não pode multiplicar sua franquia espalhando execuções entre elas. Deve ser pelo menos `WORKFLOW_GRAPH_MAX_NODES` |

O limite de execução por chamador (`RATE_LIMIT_RUN_PER_MINUTE`) cobra um token por
início, que não pode distinguir um grafo de um nó de um de quinhentos nós. Estes dois
tetos podem: eles limitam o trabalho de nó enfileirado e em execução atrás do executor compartilhado,
de modo que um chamador não pode iniciar muitos grafos largos abaixo do limite de taxa e crescer um
acúmulo que mata de fome outros tenants.

Uma execução de fluxo de trabalho é uma cadeia de jobs. Cada tentativa de nó é um job `workflow-dispatch-node`
no pool de fluxo de trabalho, enfileirado na mesma transação que a linha de despacho do nó,
de modo que uma execução nunca começa sem seu job e um início revertido não deixa nenhum. Um
temporizador ou o backoff de uma nova tentativa é o mesmo job com seu `run_after` definido para o tempo
em que é devido.

A linha no banco de dados, não o job, contém a posição da execução: o
job roda uma vez, e um worker que morre no meio do nó é recuperado pelas varreduras abaixo,
não tentando novamente o job.

Cinco varreduras rodam no pool de sistema:
`workflow-dispatch-poll` (a cada minuto) enfileira um job para um nó devido cujo próprio job
nunca rodou, `workflow-reconcile` (a cada 30 segundos) recupera as reivindicações e
tentativas que um worker morto deixou para trás, `workflow-schedules-check` (a cada minuto)
dispara agendamentos de fluxo de trabalho, `workflow-table-triggers` (a cada 10 segundos) roda os
gatilhos em registros de tabela, e `workflow-run-retention` (diariamente) remove execuções além da
retenção de seu fluxo de trabalho.

Jobs de nó têm um pool próprio, de modo que um fan-out não pode conter as vagas pelas quais execuções de agente
esperam, e um agente que chama um fluxo de trabalho e espera por ele não pode esperar em
uma vaga de seu próprio pool. `WORKER_WORKFLOW_CONCURRENCY` limita os nós em andamento em
cada worker. Uma execução pela qual alguém está esperando (um webhook respondendo, um chat, a API)
vai à frente de uma que começou sozinha, e um fluxo de trabalho que outro chama aceita a
prioridade da execução que o chamou.

Um nó roda no próprio loop de eventos e memória do worker:
dimensione a memória do worker para nós `WORKER_WORKFLOW_CONCURRENCY` cada um contendo o
maior arquivo que um nó pode conter (`WORKFLOW_RUN_MAX_FILE_BYTES`), porque um worker que o
kernel mata perde cada job que estava rodando. Essas mortes não são contadas para
`WORKER_BREAKER_DEATHS`: uma falha encerra cada nó que o worker continha, e um nó
que continua matando seu worker é parado pelo próprio teto de nova tentativa do fluxo de trabalho. A página Jobs em segundo plano mostra um job por tentativa de nó,
e as varreduras adicionam cerca de 14.400 linhas por dia, mantidas por
`BACKGROUND_JOB_RETENTION_DAYS`. Cancelar um job de nó enfileirado ali não é
oferecido: cancele a execução em vez disso.

### Um turno de chat deixado rodando { #a-chat-turn-left-running }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `CHAT_DETACHED_TURN_MINUTES` | `60` | Quanto tempo um turno de chat continua depois que a pessoa que o pediu saiu — uma aba fechada, um app encerrado, uma conexão caída — antes de ser parado; no máximo `120`, além do qual a lista de conversas não mostra mais o turno como trabalhando |

A resposta cai na conversa e sua pessoa é notificada, de modo que isso limita
gasto em uma resposta que pode nunca ser lida, em vez de desligar qualquer coisa. Ele
precisa cobrir seu turno de pesquisa ou navegação mais longo; uma execução ainda é mantida no
orçamento de seu agente de qualquer forma. Veja [Console](console.md#chat).

Cotas de arquivo e tabela por organização não limitam armazenamento em uma implantação.
Com `max_organizations_per_user` não definido, uma conta pode ser proprietária de organizações ilimitadas
e multiplicar franquias de tenant. Defina um limite finito de propriedade nas configurações da implantação,
provisione e monitore armazenamento compartilhado, e leve em conta histórico de execução retido. Um
orçamento de armazenamento para toda a implantação não é atualmente imposto.

## Modelos de IA — configurados no app, não aqui { #ai-models-configured-in-the-app-not-here }

Modelos de chat não são variáveis de ambiente. Cada organização armazena suas próprias
chaves de provedor no cofre (Configurações → Modelos), e a spec de cada agente referencia
o perfil de modelo no qual ele roda. `AI_MODEL`, `AI_TEMPERATURE`,
`AI_THINKING_ENABLED`, `AI_THINKING_EFFORT`, `AI_AVAILABLE_MODELS`,
`AI_FRAMEWORK` e `LLM_PROVIDER` foram removidos junto com o
assistente geral do modelo; defini-los agora não faz nada.

A única credencial de modelo que permanece no ambiente é a chave de embeddings —
veja RAG abaixo.

## Observabilidade (Logfire) { #observability-logfire }

Opcional, e desligado até um token ser definido. Nada nesta seção tem de ser
configurado: com `LOGFIRE_TOKEN` não definido, a plataforma roda por completo, e uma execução ainda
registra seu próprio id de rastreamento localmente. O que um token compra são os rastreamentos, e um rastreamento é
uma cópia da execução — a mensagem do usuário, a saída do modelo e cada argumento e resultado de ferramenta
— porque registrar exatamente isso é para o que um backend de observabilidade serve. Definir o token é, portanto, uma decisão sobre para onde conteúdo de execução
pode ir, não somente sobre painéis. Uma implantação sobre dados de saúde, jurídicos ou de RH
lê [o que sai da máquina](data-protection.md#traces) antes de defini-lo.

Três coisas podem apontar execuções para um projeto, e elas se empilham:

- `LOGFIRE_TOKEN` aqui instrumenta Pydantic AI globalmente, de modo que cada execução exporta
  para o próprio projeto da implantação. Dois processos o configuram: a API na
  inicialização (`app/main.py`), e o worker, uma vez no início
  (`app/worker/__main__.py`), já que ele nunca roda a vida útil da API. Os
  spans do worker carregam `<service name>-worker`, de modo que um projeto pode distinguir uma execução agendada lenta de um turno de chat lento.
- Um [ambiente](environments.md#tracing-per-environment) pode carregar seu próprio
  token de escrita, selado no cofre, que redireciona as execuções vinculadas a ele.
- O bloco [`observability`](reference/spec.md#observability) de um agente referencia um
  projeto próprio — de um cliente, geralmente.

O modo `content` do agente decide quanto cada span carrega: `full`, o
padrão, registra a mensagem, a saída e cada chamada de ferramenta; `none` registra
tempo, tokens, custo e nomes de ferramenta somente. Ele é aplicado onde o agente é
instrumentado, de modo que se mantém qualquer que seja o token que rastreia a execução — sob o
de toda a implantação, o agente é fixado em instrumentação sem conteúdo em vez disso,
e um especialista ao qual o agente delega — escrito inline ou inventado no meio da execução pelo
modelo — herda o modo. Um limite
antes de confiar nele: anexar essa instrumentação é melhor esforço, e uma
falha é registrada enquanto a execução continua.

Logs de aplicativo da API, worker, filhos de ingestão e CLI vão para stderr
com data/hora, nível e nome do logger. Eles funcionam sem um token Logfire e
são visíveis por meio de `docker compose logs -f`. `LOG_LEVEL` padroniza para `INFO`;
defina-o para `DEBUG`, `WARNING`, `ERROR` ou `CRITICAL` para ajustar verbosidade. A redação existente de
PII e credencial também cobre rastreamentos de exceção.

Registro de consulta SQL permanece desligado, a menos que `DB_ECHO=true`. Mensagens INFO/DEBUG de transporte HTTP
são suprimidas. Spans Logfire também ficam desligados no console por padrão
em cada ambiente; defina `LOGFIRE_CONSOLE=true` para imprimi-los enquanto depura.
Isso não altera exportação de rastreamento para Logfire. Sem um token, spans não são
exportados; `agenticos cmd doctor` relata isso em sua linha `tracing`.

Dê a cada implantação seu próprio `LOGFIRE_ENVIRONMENT`, como `local` em um laptop
e `production` no servidor. Um projeto pode então conter ambos e ainda mantê-los
separados.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `LOG_LEVEL` | `INFO` | Nível de log de aplicativo: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| `LOGFIRE_CONSOLE` | `false` | Imprimir spans Logfire no console para depuração |
| `LOGFIRE_TOKEN` | (nenhum) | Token Pydantic Logfire. Obtenha um em https://logfire.pydantic.dev |
| `LOGFIRE_SERVICE_NAME` | `agenticos` | Nome de serviço no painel Logfire |
| `LOGFIRE_ENVIRONMENT` | `development` | Etiqueta de ambiente |
| `LOGFIRE_ORGANIZATION` | (nenhum) | Slug de organização, para construir um link **para dentro de** um rastreamento armazenado. O token é uma credencial de _escrita_ e não carrega nenhum slug |
| `LOGFIRE_PROJECT` | (nenhum) | Slug de projeto, ao lado da organização. Com qualquer um não definido, o `logfire_trace_id` de uma execução ainda é registrado e nenhum link é oferecido |
| `LOGFIRE_BASE_URL` | `https://logfire-us.pydantic.dev` | A qual implantação Logfire esses slugs pertencem. `logfire-eu` é um host diferente, e um link construído para o errado dá 404 |

## Busca na web { #web-search }

| Variável | Padrão | Descrição |
| --- | --- | --- |

## RAG (Retrieval Augmented Generation) { #rag-retrieval-augmented-generation }

### Banco de dados vetorial { #vector-database }

pgvector usa a conexão PostgreSQL existente. Nenhuma configuração adicional
é necessária — mas a **imagem** deve ser `pgvector/pgvector:pg16`, que cada
arquivo compose aqui fixa.

!!! note "\"Armazenamento vetorial: não configurado\" em uma implantação nova não é uma falha"

    A extensão é criada na primeira vez que uma coleção é escrita, de modo que
    antes do primeiro documento ela está genuinamente ausente e a página Sistema do admin
    e `agenticos cmd doctor` ambos dizem isso. Ela se resolve sozinha na primeira
    ingestão.

    O que é uma falha é `unhealthy` ali, e ele informa qual de três: a imagem
    não entrega pgvector; o papel conectando pode não criá-la; ou o diretório de dados
    carrega a linha de extensão enquanto a imagem na qual ele agora roda perdeu
    a biblioteca. Todos os três falham um envio depois que os bytes foram aceitos, e
    todos os três costumavam ler o mesmo que um primeiro dia saudável
    ([#1504](https://github.com/vstorm-co/agenticos/issues/1504)).

### Embeddings { #embeddings }

Nada aqui. Cada coleção referencia o provedor por meio do qual faz embedding, o modelo,
e ou a chave do cofre da organização que paga por ele ou — para o provedor sem chave
`ollama` — uma **conexão de serviço**, uma linha sob Conhecimento → Integrações
que diz onde o Ollama da implantação ou da organização responde. O provedor personalizado
`openai_compatible` também aceita uma conexão, com um modelo digitado como texto e uma chave opcional do
Cofre da organização; somente uma conexão de propriedade da organização pode conter uma chave, uma conexão que tem
uma não pode perdê-la, e uma conexão para toda a implantação é sem chave. A API é
`/api/v1/service-connections`. Veja
[Processamento de arquivos](file-processing.md#embeddings-the-model-whose-endpoint-answers-and-whose-key-pays).

Costumava haver duas variáveis. `EMBEDDING_MODEL` pré-selecionava um modelo para novas
coleções e se foi: o formulário oferece os modelos que o provedor escolhido serve.
`EMBEDDING_OLLAMA_BASE_URL` nomeava um Ollama para a implantação inteira e é uma
conexão de serviço agora, por organização ou para toda a implantação.

### Análise de documentos — configurada por coleção, não aqui { #document-parsing-configured-per-collection-not-here }

Analisador, OCR, tamanho de trecho, sobreposição de trecho, estratégia de divisão em trechos e o
modelo de descrição de imagem **não** são variáveis de ambiente. Eles são armazenados em
cada base de conhecimento (`knowledge_bases.ingestion_config`) e editados em `/rag`,
e qualquer um deles pode adicionalmente ser substituído para um único envio.

O motivo é que um valor para toda a instalação fazia o mesmo formulário produzir
coleções diferentes em duas implantações, sem nada no produto mostrando
qual — e um arquivo de contratos digitalizados e uma pasta de notas Markdown querem
respostas diferentes na mesma implantação. `PDF_PARSER`, `CHAT_PDF_PARSER`,
`LLAMAPARSE_TIER`, `LITEPARSE_OCR_LANGUAGE`, `LITEPARSE_TIMEOUT_SECONDS`,
`RAG_ENABLE_OCR`, `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP` e
`RAG_CHUNKING_STRATEGY` foram removidos; defini-los agora não faz nada.

Duas coisas que costumavam ficar aqui são linhas no produto agora. Uma chave LlamaParse
é uma entrada do cofre que a configuração de ingestão da coleção referencia
(`llamaparse_secret_id`), e uma coleção em LlamaParse sem uma é recusada
no formulário — `LLAMAPARSE_API_KEY` se foi. Um servidor OCR para o qual LiteParse envia páginas
é uma conexão de serviço do tipo `ocr` sob Conhecimento → Integrações, escolhida por
coleção (`ocr_endpoint_id`), registrada por um operador da organização ou, para
cada organização, pelo administrador da implantação — `LITEPARSE_OCR_SERVER_URL`
também se foi. Nenhum era visível ao tenant sobre cujos documentos decidia.

Anexos de chat são lidos pelo leitor que a organização escolhe sob suas
configurações, que a spec de um agente pode substituir: os leitores incorporados, uma conexão de analisador de documentos,
ou nenhum. Veja
[Quem lê um anexo](file-processing.md#who-reads-an-attachment).

### Sincronização do Google Drive { #google-drive-sync }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `GOOGLE_DRIVE_CREDENTIALS_FILE` | `credentials/google-drive-sa.json` | Caminho para credenciais de conta de serviço Google, somente para `rag-sync-gdrive` |

**Esta é a credencial da CLI, não uma alternativa de contingência para uma fonte de sincronização.** Uma fonte de sincronização `gdrive`
referencia um segredo `gcp_service_account` no cofre de sua organização e
roda nele ou não roda: uma chave para toda a implantação substituindo uma ausente
significava que o `folder_id` de um tenant escolhia o que era listado sob a conta de serviço do operador.
A credencial da fonte não é uma configuração e não é um campo de configuração — veja
[Segredos e o cofre](secrets.md).

O arquivo é a chave de uma conta de serviço: [console Cloud](https://console.cloud.google.com/iam-admin/serviceaccounts)
→ criar uma conta de serviço → Chaves → Adicionar chave → JSON. Depois **compartilhe a pasta do Drive
com o próprio endereço de e-mail da conta de serviço** — ela é um principal como
qualquer outro, e uma pasta que ninguém compartilhou com ela lista como vazia, em vez de como
recusada.

## Arquivos enviados em repouso { #uploaded-files-at-rest }

Onde anexos de chat, avatares, imagens de marca e os originais de
documentos de base de conhecimento são armazenados. Um backend por implantação, nunca por
organização, e trocá-lo não move o que o outro já contém.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `FILE_STORAGE_BACKEND` | `local` | `local` escreve sob `MEDIA_DIR`; `s3` escreve para um bucket compatível com S3 |
| `FILE_STORAGE_S3_BUCKET` | (vazio) | O bucket. Exigido quando o backend é `s3`; a API recusa iniciar um envio sem ele |
| `FILE_STORAGE_S3_ENDPOINT` | (nenhum) | Vazio para AWS. O endereço do serviço para MinIO ou outro armazenamento compatível |
| `FILE_STORAGE_S3_REGION` | `us-east-1` | Região AWS |
| `FILE_STORAGE_S3_ACCESS_KEY` | (vazio) | Deixe **vazio na AWS**: a própria cadeia de credenciais do boto3 então responde, que é um perfil de instância ou um papel IRSA, em vez de uma chave de longa duração em um arquivo de ambiente |
| `FILE_STORAGE_S3_SECRET_KEY` | (vazio) | A outra metade, o mesmo |
| `FILE_STORAGE_S3_PATH_STYLE` | `false` | `true` para MinIO e a maioria dos armazenamentos compatíveis, que endereçam um bucket por caminho. Uma requisição virtual-host para um falha DNS, em vez de S3 |
| `FILE_STORAGE_S3_PREFIX` | (vazio) | Cada chave que esta implantação escreve fica sob ele, de modo que um bucket pode conter mais de uma implantação sem suas chaves se encontrarem |
| `FILE_STORAGE_S3_ENCRYPTION` | `sse-s3` | O que é pedido ao armazenamento em cada escrita: `sse-s3` (a própria chave do bucket), `sse-kms` (a chave abaixo), ou `none` |
| `FILE_STORAGE_S3_KMS_KEY_ID` | (nenhum) | O id ou ARN da chave KMS. **Exigido** quando o modo é `sse-kms`: S3 lê um `aws:kms` não nomeado como sua própria chave gerenciada pela AWS `aws/s3`, em vez de como o padrão do bucket, de modo que deixá-lo vazio criptografaria sob uma chave que ninguém escolheu |

!!! warning "`none` é para um armazenamento sem KMS atrás dele, e não é criptografia"

    MinIO recusa SSE-S3, a menos que um servidor KES esteja configurado, de modo que um armazenamento compatível
    sem KMS só funciona com `none` — e uma implantação rodando dessa forma
    tem a criptografia que seus volumes lhe dão e nada mais.
    `agenticos cmd doctor` relata essa configuração como não configurada, em vez de
    saudável, e a linha em repouso em [segurança](security.md#what-is-encrypted-where)
    diz o mesmo.

Um bucket para o qual a implantação escreve precisa de `s3:PutObject`, `s3:GetObject`,
`s3:DeleteObject` e `s3:ListBucket` nele, além de `kms:Encrypt`,
`kms:Decrypt` e `kms:GenerateDataKey` na chave quando o modo é `sse-kms`.
Para um MinIO local, `make docker-minio` inicia um em `:9000` com
`minioadmin` / `minioadmin`.

### Mídia gerada { #generated-media }

Imagens, fala e vídeo que agentes geram são mantidos no mesmo armazenamento, sob
`generated_<org>/`, e cada um é registrado contra sua organização e a
conversa em que foi feito. O que uma organização mantém é limitado duas vezes. Veja
[Proteção de dados](data-protection.md#generated-media) para o que é excluído quando.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `GENERATED_MEDIA_QUOTA_MB` | `5120` | Mídia gerada que uma organização pode manter, em MiB. Cada arquivo conta, inclusive um feito sem conversa — uma prévia ou uma execução de teste, um `/btw` de canal à parte, uma execução de API que não referencia conversa; a varredura exclui esses após 7 dias. Verificado antes de cada chamada de geração paga: além disso, a ferramenta responde que a organização usou seu armazenamento e não gasta nada. Uma chamada admitida contém uma estimativa de seu arquivo contra a cota até o arquivo ser armazenado — 16 MiB para uma imagem, 8 KiB por caractere de fala, 2 MiB por segundo de vídeo — de modo que uma chamada cuja estimativa levaria a organização além disso é recusada, e execuções concorrentes ou chamadas paralelas em uma resposta não podem todas passar no mesmo valor. Um arquivo maior que sua estimativa conta em seu tamanho real. `0` é nenhuma cota |
| `GENERATED_MEDIA_RETENTION_DAYS` | `90` | Idade na qual o job diário `sweep-generated-media` exclui um arquivo gerado e seu registro, quer sua conversa ainda esteja ali ou não. `0` os mantém até sua conversa ou organização ser excluída. Um arquivo sem conversa se vai após 7 dias de qualquer forma |

Um arquivo é servido transmitindo somente o intervalo de bytes que um reprodutor pede, do disco
ou por um `GetObject` com intervalo, de modo que um clipe longo nunca é contido inteiro na API ou no
servidor do console.

### Sincronização S3/MinIO { #s3minio-sync }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `S3_RAG_ENDPOINT` | (nenhum) | URL de endpoint S3/MinIO. Uma fonte de sincronização pode substituí-la |
| `S3_RAG_ACCESS_KEY` | (vazio) | Chave de acesso, somente para o comando CLI `rag-sync-s3` |
| `S3_RAG_SECRET_KEY` | (vazio) | Chave secreta, o mesmo |
| `S3_RAG_BUCKET` | `agenticos-rag` | Nome do bucket |
| `S3_RAG_REGION` | `us-east-1` | Região AWS. A própria região de uma credencial vence onde ela tem uma |

Este é o _conector de sincronização_, que lê um bucket de propriedade de um tenant — não o
próprio armazenamento de arquivos da implantação acima. Os dois são configurados separadamente e
deliberadamente: um é infraestrutura, o outro são dados de um tenant.

**O par de chaves aqui é da CLI, não de uma fonte de sincronização.** Uma fonte de sincronização `s3` referencia
um segredo `aws_credentials` no cofre de sua organização, da mesma forma que uma `gdrive`
referencia uma conta de serviço. O endpoint e a região ainda recorrem a estas configurações
porque nenhum referencia um principal — eles dizem onde o armazenamento está, não quem está pedindo.

## Apps publicados { #published-artifacts }

Páginas que agentes publicam com a capacidade `artifacts`. Seus bytes vivem no
armazenamento de arquivos acima; estes os limitam e dizem de onde são servidos. Veja
[Apps](artifacts.md).

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `ARTIFACT_MAX_BYTES` | 5 MiB | Uma versão de uma página. Uma publicação acima disso é recusada com uma mensagem que o modelo lê |
| `ARTIFACT_MAX_VERSIONS` | `20` | Versões mantidas por app. A mais antiga é removida quando uma mais nova cai, a menos que o link público esteja fixado nela |
| `ARTIFACT_VIEW_TTL_SECONDS` | `300` | Quanto tempo um endereço de conteúdo assinado abre, no máximo 3600. Também quanto tempo uma página aberta sobrevive a uma concessão ou link revogado |
| `ARTIFACT_PUBLIC_DATA_CACHE_BYTES` | 32 MiB | Os mais bytes de registros que um processo de API mantém, por 30 segundos, para [links públicos e embeds de páginas](artifacts.md#the-cache-and-the-cap). Somente em memória de processo, nunca Redis. As leituras menos recentemente usadas se vão primeiro, e uma leitura acima do orçamento não é mantida. Pelo menos 1024 |
| `ARTIFACT_ORIGIN` | (vazio) | De onde conteúdo é servido — as páginas, seu [conjunto de biblioteca](artifacts.md#the-library-set) e o documento de embed. Vazio o serve de `PUBLIC_BASE_URL`, isolado por sua política `sandbox`. Defina-o para um host em um domínio registrável separado, roteado para esta API, para também colocar a página em outro site |
| `ARTIFACT_RENDER_CDP_URL` | (vazio) | O endpoint Chromium DevTools em que [`preview_artifact`](artifacts.md#seeing-the-page-preview) desenha páginas, como `http://artifact-render:9222`. Somente configuração da implantação: ele não é verificado contra `BROWSER_CDP_ALLOWED_HOSTS`, que lista o que autores de agente podem dirigir, e um agente de navegação é recusado seu host mesmo quando essa lista o referencia. O backend precisa do extra `browser`. Vazio, uma prévia retorna seu relatório sem uma figura |
| `VISUAL_MAP_TILES` | (vazio) | O único servidor de blocos em que um [visual](artifacts.md#visuals) ou um app pode desenhar um mapa: `openstreetmap`, `usgs-topo`, ou um modelo de URL `https://` com `{z}`, `{x}` e `{y}` uma vez cada. A implantação busca cada bloco e o serve para páginas a partir de seu próprio caminho de bloco; nenhuma página fala com o servidor. Sem esta configuração, novos mapas usam contornos SVG de país incluídos, pinos e rotas. Páginas de itinerário existentes podem mostrar um contorno de suas paradas. Um valor que não pode ser servido é recusado na inicialização |
| `VISUAL_MAP_TILES_ATTRIBUTION` | (vazio) | O crédito mostrado sob um mapa em um servidor de blocos próprio, por exemplo `© OpenStreetMap contributors`. Exigido com um modelo de URL; uma predefinição traz o próprio |

**Blocos de mapa são buscados pela implantação, não pelo navegador do leitor.** Uma página
pede `/api/v1/artifact-content/tiles/{z}/{x}/{y}`; a API verifica os números,
busca o bloco do servidor, mantém os últimos 2.048 em memória e responde, de modo que
uma chave no modelo nunca sai do servidor. A rota não aceita sessão -
cada página a carrega — de modo que é limitada por endereço
(`RATE_LIMIT_MAP_TILES_PER_MINUTE`). Atente aos termos do provedor: blocos públicos do OpenStreetMap
são para uso leve, e uma implantação movimentada deveria rodar seu próprio servidor
ou pagar um provedor. _Admin → Sistema_ mostra se o servidor responde.

**`ARTIFACT_ORIGIN` é lido duas vezes, e ambos têm de vê-lo.** O backend assina
endereços de conteúdo nele, e o frontend adiciona sua rota de conteúdo,
`/api/v1/artifact-content/`, ao `frame-src` do console.
Defina-o no ambiente do backend e no do frontend; os arquivos compose
o passam para ambos. Um valor em somente um deles mostra um quadro vazio, porque o
navegador recusa carregar a página de uma origem que o console não permitiu.

## Conjuntos de dados { #datasets }

Os casos de teste sobre os quais avaliações rodam. Veja [Conjuntos de dados](datasets.md).

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `DATASET_MAX_VERSION_ROWS_PER_ORG` | `5000000` | Revisões de caso que os conjuntos de dados de uma organização podem armazenar juntos. Cada caso adicionado e cada edição é uma revisão, mantida para as versões que a contêm; uma versão armazena somente o que alterou, de modo que um conjunto de dados de 10.000 casos editado 500 vezes armazena 10.500, não 5 milhões. Uma adição ou uma edição além do limite é recusada, informando quantas são armazenadas; remover um caso não armazena nada e sempre é permitido, e excluir conjuntos de dados que ninguém precisa libera suas revisões. O nome é mais antigo que este significado: ele contava cada caso de cada versão até versões pararem de copiar seus casos. O limite é aproximado: cada alteração é verificada por conta própria, de modo que alterações feitas no mesmo momento em conjuntos de dados diferentes podem passá-lo por um pouco. Ele protege armazenamento; não é uma conta |
| `DATASET_IMPORT_MAX_BYTES` | `104857600` | O maior arquivo que uma importação de conjunto de dados lê (100 MiB). Um envio maior é lido somente um byte além do limite e recusado como grande demais, referenciando o arquivo; divida-o em várias importações |
| `DATASET_IMPORT_MAX_ROWS` | `10000` | As linhas que uma importação de conjunto de dados pode conter. O arquivo é lido linha por linha e recusado na primeira linha além do limite, de modo que um arquivo de muitas linhas minúsculas não custa mais que um no limite. O próprio teto do conjunto de dados de 10.000 casos ainda se aplica ao que uma importação adiciona |

**Com `ARTIFACT_ORIGIN` vazio, o `PUBLIC_API_URL` do frontend deve igualar o
`PUBLIC_BASE_URL` do backend exatamente, caminho incluído.** O backend então assina
endereços de conteúdo em `PUBLIC_BASE_URL`, e o `frame-src` do console referencia a
rota de conteúdo sob `PUBLIC_API_URL`, de modo que `https://example.com/agenticos` de um
lado e `https://example.com` do outro é o mesmo quadro vazio.

**O renderizador é seu próprio navegador, sem rede.** Compose o entrega como o
perfil opt-in `artifact-render`: um Chromium headless fixado em uma rede interna
à qual somente a API e o worker se juntam. Cada requisição que uma renderização
faz é respondida pela API — a página, seus arquivos de biblioteca e um documento host -
ou recusada, de modo que o navegador não precisa de rota para fora, e ele renderiza registros de pessoas,
de modo que não deve ser o navegador que um [agente de navegação](reference/capabilities.md#browser-automation)
dirige. Inicie-o com `docker compose --profile artifact-render up -d`, depois defina
`ARTIFACT_RENDER_CDP_URL=http://artifact-render:9222`. Não adicione
`artifact-render` a `BROWSER_CDP_ALLOWED_HOSTS`: essa lista é para agentes de navegação,
e o renderizador não precisa de entrada ali. Um processo desenha duas páginas por
vez, cada uma dentro de 15 segundos.

## Workspaces (espaços de trabalho) dos agentes { #agent-workspaces }

O workspace `state` não precisa de nada aqui. Ele é armazenado neste banco de dados, funciona em
toda implantação e é o que um agente recebe por padrão — portanto, as configurações abaixo
são apenas para um workspace baseado em contêiner.

| Variável | Padrão | Notas |
| --- | --- | --- |
| `SANDBOXD_MAX_READ_BYTES` | `104857600` | Leitura ou escrita nativa em um host sandboxd nos arquivos Compose fornecidos, em bytes. Verifique hosts remotos separadamente |
| `SANDBOX_STATE_MAX_BYTES` | 160 MiB | Por workspace **armazenado**: seus arquivos, diretórios e o resumo SHA-256 mantido para cada arquivo. Acima disso, uma escrita é recusada com uma mensagem que o modelo lê |
| `SANDBOX_INLINE_IMAGE_MAX_BYTES` | 5 MiB | Acima disso, uma imagem anexada é escrita no workspace e não é também enviada em linha |
| `PROJECT_STALE_FILE_NOTICES` | `false` | Antes de cada solicitação ao modelo, verificar os arquivos do projeto que a execução (run) leu e nomear aqueles que outro membro alterou ([projetos](projects.md#when-a-shared-file-changes-during-a-run)). As verificações param após dois segundos. Desligado por padrão: cada verificação adiciona 20-400 ms a uma solicitação ao modelo ([medido](projects.md#what-a-check-costs)) |

**A porcentagem no chat são dois tetos diferentes, e ela diz qual.** Um
workspace armazenado enche em relação a `SANDBOX_STATE_MAX_BYTES` acima — bytes, e
ficar sem espaço _recusa uma escrita_. Um contêiner relata **memória** residente em relação ao
teto que seu host definiu para aquele ambiente de execução, que é `1g`, a menos que a lista de permissões diga
o contrário, e ficar sem isso é um encerramento por OOM, e não uma recusa. Portanto, a
faixa diz `workspace 12% full` para o primeiro e `sandbox memory 12% full` para o
segundo; relatar um como o outro nomearia um limite que não se aplica.

**Onde as sandboxes rodam não é uma configuração.** É uma linha por organização — Sandboxes
no aplicativo, `sandbox_connections` no banco de dados — com o token de serviço no
cofre (vault). Dois motivos, e nenhum é expressável em uma variável de ambiente: uma
implantação pode ter mais de um host, e um endereço por implantação dava a toda
organização o mesmo; e o token autoriza abrir uma sessão, que executa
comandos no host que tem acesso ao socket do Docker, portanto ele pertence ao lugar onde toda outra
credencial em repouso vive.

Um operador registra uma conexão com um nome, um endereço e uma chave do
cofre. Um agente referencia uma por id, exatamente como referencia um perfil de modelo, ou não referencia
nenhuma e assume o padrão da organização — portanto, mudar para outro host é uma edição,
e não uma republicação de todos os agentes.

**O token de serviço vale o que vale o socket do Docker.** O serviço tem acesso a
esse socket, o socket é uma API não autenticada para root no host, e o
token é o que abre uma sessão nele. Nunca em um navegador, nunca em um log, nunca
versionado — razão pela qual a tela do operador mostra apenas que uma credencial está
anexada, e pela qual `GET /policy` é intermediado por esta API, e não buscado pelo
navegador. O painel próprio do serviço (`SANDBOXD_UI_ENABLED`) está desligado em todo
arquivo compose distribuído pelo mesmo motivo: ele pede a uma pessoa que cole esse valor em
um navegador.

`SANDBOXD_TOKEN` em `backend/.env` é o do _serviço_ — o que o daemon no
arquivo compose aceitará.

`make sandbox-token` o gera, e o formulário de conexão armazena o mesmo valor no
cofre para você. A API lê essa configuração com exatamente uma finalidade: oferecê-la ao
cofre. Pedir a alguém que copie um segredo de um arquivo que a própria stack já está
lendo é atrito sem nada por trás.

Ele **nunca** é usado para ter acesso a um host — resolver uma conexão abre a entrada do cofre
que essa conexão referencia, e esse continua sendo o único caminho. Portanto, uma implantação que o deixa
não definido perde um botão e nada mais, e cola o token em vez disso.

O mesmo formulário pergunta se um serviço já está respondendo, em vez de fazer um
operador saber que um serviço sandbox de `make dev` fica em `http://sandboxd:8080`.
Esse endereço não é configuração, e deliberadamente — é uma linha, porque uma
implantação pode ter vários hosts — portanto, a API sonda o `/healthz` não autenticado
no endereço que o arquivo compose deste projeto usa e pré-preenche o que
respondeu. Nada é decidido ao perguntar: nenhum serviço significa um campo vazio, e uma
conexão já apontando para lá é nomeada para que ninguém registre um host duas vezes.

**O endereço é buscado por esta API, portanto é validado como tal.** Registrar ou
sondar uma conexão faz o contêiner da API emitir um `GET` autenticado e devolve
o corpo JSON, o que é uma primitiva de falsificação de solicitação se o endereço for aceito
com base na confiança. Portanto, `base_url` recusa qualquer coisa que não seja `http(s)` com um host, e recusa
endereços link-local e os nomes de host de metadados da instância de imediato —
`169.254.169.254` e `metadata.google.internal` nunca são um serviço sandbox.

Endereços privados continuam permitidos, e têm de continuar: `http://sandboxd:8080` dentro do compose
e `http://localhost:8080` para um desenvolvedor executando a API em seu host são ambos
privados, portanto uma lista de negação de faixa privada recusaria a implantação que esta página
descreve. Isso significa que o validador estreita o buraco, em vez de fechá-lo — um
nome de host que resolve para algo interno ainda resolve. **A fronteira que
realmente se sustenta é `connections:manage` mais a política de saída no contêiner da API**:
quem pode registrar um host é confiável para ter um, e uma implantação em uma rede
que abriga APIs internas não autenticadas deve dizer isso na rede, e não aqui.

### Quais ambientes um agente pode pedir { #which-environments-an-agent-may-ask-for }

Dois ambientes de execução são distribuídos. `workbench` (1.93 GB) tem Python 3.12, Node 24, LibreOffice e
as bibliotecas de que um agente precisa para ler, escrever, converter e plotar os arquivos de que uma
conversa trata, incluindo liteparse com OCR. `desktop` é uma área de trabalho Linux,
XFCE e Firefox, para uso do computador. Ambos são definidos em
`backend/app/core/catalog/sandbox_runtimes.json`. Adicionar um é uma edição ali e
`make sandbox-runtimes`, que escreve `SANDBOXD_RUNTIMES` em todos os três arquivos compose;
essa variável é o único canal pelo qual o serviço aceita ambientes de execução, e
`PUT /policy` deliberadamente recusa a composição da lista.

`sandbox.md#which-environments-an-agent-may-ask-for` tem o formato campo a campo,
as três armadilhas (a primeira entrada é o padrão, `network_mode` não é
herdado, um build é pago na inicialização por `prewarm`) e por que a cópia gerada
nos arquivos compose não pode divergir do catálogo.

### As configurações próprias do serviço { #the-services-own-settings }

Cada campo da configuração do serviço é `SANDBOXD_` mais seu nome, portanto isto é
um subconjunto, e não um vocabulário. Estas são as que os arquivos compose distribuídos definem
ou que decidem se os arquivos sobrevivem:

| Variável | Distribuído | O que decide |
| --- | --- | --- |
| `SANDBOXD_WORKSPACE_ROOT` | um caminho do host | Onde vive o diretório de trabalho de cada sessão, montado por bind a partir do _host_. **Não definido, os arquivos existem apenas dentro de um contêiner em execução** — uma coleta de ociosos os descarta e a próxima solicitação abre um workspace vazio, sem nada em um log. É também o que torna a navegação possível: ler um workspace nunca inicia um contêiner |
| `SANDBOXD_SANDBOX_UID` | `10001` | O usuário sem privilégios como o qual uma sandbox roda, em vez de root — uma fuga de contêiner começa a partir de quem quer que o contêiner rode como, e todo arquivo que um agente escreve pertence a esse uid no host. **Tem de ser o uid do próprio serviço**: abrir uma sessão faz `chown` do workspace para esse usuário, o que um serviço sem privilégios só pode fazer para si mesmo. Aplica-se a um ambiente de execução que a implantação _constrói_, já que uma imagem pronta não tem tal conta e um agente dentro de uma não poderia instalar nada |
| `SANDBOXD_CONTAINER_TTL` | 86400s | Por quanto tempo um contêiner persistido _parado_ é mantido. Recupera o que uma sessão instalou — o build, os wheels, `node_modules` — e deixa o workspace intocado, porque os arquivos são o trabalho. Não definido, eles são mantidos para sempre |
| `SANDBOXD_PERSIST_CONTAINERS` | `true` | O contêiner de uma sessão encerrada é mantido, e não removido, para que a próxima sessão nesse workspace comece sem um build. Custa um contêiner parado por workspace; `SANDBOXD_CONTAINER_TTL` o limita |
| `SANDBOXD_MAX_SESSIONS_PER_TENANT` | `5` | Uma organização não pode tomar o pool. `SANDBOXD_MAX_SESSIONS` (20) é o pool |
| `SANDBOXD_NETWORK_MODE` | `none` | A rede padrão para uma sandbox. `none` é nenhuma rede; um ambiente de execução pode nomear `bridge` para si mesmo |
| `SANDBOXD_UI_ENABLED` | `0` | O painel próprio do serviço. Desligado porque pede a uma pessoa que cole um token equivalente a root em um navegador |
| `SANDBOXD_IDLE_TIMEOUT` | 1800s | Por quanto tempo uma sessão ociosa vive antes de ser encerrada e coletada |
| `SANDBOXD_MEM_LIMIT` | `1g` | O teto de memória padrão e, portanto, o número do qual a porcentagem `sandbox memory` do chat é uma parte |

### Executar o serviço em outro host { #running-the-service-on-another-host }

Nada em uma conexão pressupõe um endereço local — é uma linha contendo uma URL e uma
credencial do cofre, e o formulário sonda o que lhe for dado. Um host em outro lugar
precisa de três coisas e nenhum código:

1. **O socket do Docker**, porque o serviço inicia contêineres. Isso é root naquela
   máquina, razão pela qual o token abaixo vale o que vale.
2. **`SANDBOXD_WORKSPACE_ROOT` em disco real, montado no mesmo caminho dos dois
   lados.** O serviço cria o diretório e então pede ao _daemon_ que o
   monte por bind, e o daemon resolve o caminho no host — portanto um volume nomeado,
   ou um caminho existente apenas dentro do contêiner do serviço, é recusado com `mounts
denied`.
3. **TLS e um token que ninguém compartilha.** Dentro do compose, o endereço é
   `http://sandboxd:8080` em uma rede privada; pela internet, é um serviço
   que executará comandos para quem detiver o token, portanto pertence atrás de HTTPS
   com seu próprio valor.

Então registre-o em Sandboxes como qualquer outro, e aponte um agente para ele pelo nome. O
serviço compose é uma implantação da mesma imagem.

### Quando uma sessão está aberta { #when-a-session-is-open }

A aba **Running** (Em execução) lista as sessões que o serviço mantém, buscadas novamente a cada dez
segundos, e uma sessão é um workspace em um host. Três estados, e apenas os
dois primeiros aparecem:

- **running** — o contêiner existe e está residente. Aberta pela primeira
  chamada de ferramenta de um agente em uma conversa, não quando a conversa começa.
- **hibernated** — a linha existe e o contêiner não. Uma sessão ociosa além de
  `SANDBOXD_EVICT_IDLE_AFTER` é hibernada para liberar uma vaga, e sua próxima solicitação
  a desperta. Isso precisa de `WORKSPACE_ROOT`, ou despertar uma abriria um workspace vazio,
  e o serviço recusa a combinação em vez de fazer isso.
- **gone** — além de `SANDBOXD_IDLE_TIMEOUT`, a sessão é encerrada e coletada. Com
  `PERSIST_CONTAINERS`, o contêiner sobrevive a isso, portanto a próxima sessão no mesmo
  workspace começa sem um build.

Portanto, uma aba Running vazia significa que nenhum agente usou um shell recentemente, não que nada
esteja configurado — e um workspace com arquivos nele e nenhuma sessão é o estado
normal de repouso.

O serviço roda atrás do perfil compose `sandbox`, que está ligado por padrão em
desenvolvimento local e desligado em outros lugares até um operador optar por ele — montar o socket do Docker
em um host compartilhado é um ato deliberado. `COMPOSE_DEV_PROFILES` no Makefile é
o único lugar para mudar isso. `uv run agenticos cmd doctor` sonda cada conexão registrada:
se ela responde, se aceita sua credencial e se
permite algum ambiente de execução. Nenhuma conexão registrada é um aviso, não uma falha —
o workspace `state` não precisa de nenhuma.

**Navegar pelo que os agentes mantiveram.** Workspaces é sua própria tela — não faz parte de
Sandboxes, que trata de _hosts_.

Cada linha informa o agente, a conversa à qual os arquivos pertencem (ou quantos chats
os acessam, para um workspace de que nenhuma conversa única é dona), quem pode vê-los, qual o seu tamanho
e quando foi usado pela última vez.

**Open** (Abrir) vai para a página própria desse workspace, no formato que o editor de skills usa: a
árvore à esquerda — pastas percorridas uma de cada vez, com uma caixa de busca sobre toda a
árvore, e não sobre a pasta na tela — e o arquivo em si renderizado ao lado dela. Portanto,
ler três arquivos são três cliques, e a lista nunca fecha.

O download fica na linha, e não ao lado do leitor, porque selecionar um arquivo
o lê e um arquivo grande é algo de que alguém quer uma cópia sem pagar por isso.

Uma segunda vista na listagem achata cada arquivo que o leitor pode ver em uma única grade —
a pergunta "quem está detendo uma cópia daquele CSV" que a página por workspace não pode
responder.

**Clicar em um arquivo o abre em um visualizador, e é o mesmo visualizador no painel do chat.**
Uma imagem é uma figura, um PDF é a vista de PDF do próprio navegador, áudio e vídeo tocam no
reprodutor do próprio navegador, markdown oferece _Preview_
e _Source_ — ambos são o arquivo, e um `#` que silenciosamente virou texto grande é como
alguém deixa de notar que seu agente está escrevendo markdown em algo que nada lê
como markdown — e qualquer outra coisa é seu texto. Download está sempre ali, inclusive para
o que não pode ser mostrado de forma alguma. Um componente, porque "abrir este arquivo" significar duas
coisas diferentes em duas telas é como a segunda acaba perdendo um caso.

Os bytes vêm de `GET /sandbox-workspaces/{id}/raw?path=…`, ou de
`GET /conversations/{id}/workspace/raw?path=…` para o painel ao lado de um chat.

Duas rotas, e não uma, porque autorizam chamadores diferentes — a rota da
conversa é acessada buscando a conversa, portanto alguém com quem um chat foi
_compartilhado_ mantém o acesso — e um módulo decidindo o que pode ser exibido, para que a
resposta não possa diferir por superfície.

Quase tudo é servido como anexo. **Imagens raster, PDFs, áudio e vídeo** (MP3, WAV, Ogg, Opus, M4A, MP4, WebM) são servidos para exibição: um raster porque ele
não pode executar, um PDF porque o navegador o renderiza em seu próprio visualizador, que nunca
obtém o DOM da página, e áudio e vídeo porque o navegador os entrega ao seu pipeline de mídia,
que os reproduz e não executa nada na página.

!!! danger "SVG e HTML são baixáveis e nunca exibíveis"

    Um SVG servido em linha a partir desta origem é cross-site scripting armazenado, escrito pelo que quer que
    o agente tenha decidido salvar, e "o agente escreveu isso" não é uma fronteira de
    confiança.

Todo o resto é tipado como `application/octet-stream` com
`X-Content-Type-Options: nosniff`, para que um navegador não possa decidir que tal corpo é HTML
afinal. O nome do arquivo viaja apenas como `filename*`, porque um caminho de workspace pode
conter qualquer UTF-8 e a forma simples não tem como dizer isso.

Apenas um workspace **armazenado** pode servir bytes arbitrários. Um baseado em contêiner é lido
por meio do arquivo do workspace, cujo único leitor é textual, portanto um arquivo de texto é servido
codificando-o e qualquer outra coisa é recusada, em vez de silenciosamente mutilada — o navegador
oferece o download ao lado da recusa, para que a resposta nunca seja um beco sem saída.

Os arquivos são lidos apenas quando um workspace é aberto, ou quando a vista plana é ligada:
uma implantação pode ter um por conversa aquecida, portanto ler cada um para renderizar a
tabela seria uma solicitação por linha para uma página sobre a qual ninguém ainda fez uma pergunta. A
vista plana é limitada pelo mesmo motivo, e diz isso — quantos workspaces leu,
quantos não pôde e se existem mais. Uma lista mais curta é, de outra forma,
indistinguível de menos arquivos.

**Quem vê qual workspace é decidido por leitor, na consulta.** Um chamador detendo
`connections:manage` vê os da organização — a barra honesta para uma listagem que
cruza chats que não são dele. Todos os outros veem os workspaces dos quais fazem parte:
seus próprios arquivos com escopo `user`, os workspaces de suas próprias conversas e o
workspace compartilhado de um agente com quem conversaram. "Conversaram com", e não
"poderiam abrir", deliberadamente: o escopo `agent` compartilha um workspace entre os usuários de um agente
e o painel do chat já mostra esses arquivos a qualquer pessoa em uma conversa
com ele, portanto ser _capaz_ de abrir o agente é uma afirmação mais ampla do que esta listagem faz.

O escopo `channel` é visível apenas para um operador, o que é correto, e não um
descuido — ele é associado a um chat do Slack ou Telegram, portanto as pessoas que o compartilham são
identificadas por essa plataforma, e não por uma linha em `users`.

Um workspace buscado por id aplica os mesmos três predicados e responde **não
encontrado**, e não proibido, quando eles falham: um id não deve ser utilizável para descobrir
quais workspaces existem na conversa de um colega. Nada aqui cruza uma
organização — um administrador do aplicativo navegando pelos arquivos de outro tenant seria a única leitura
que esta plataforma recusa, portanto eles trocam de organização como qualquer outra pessoa.

**Um workspace baseado em contêiner é lido do volume do host, o que precisa de um.** O
serviço sandbox serve esses arquivos a partir de `SANDBOXD_WORKSPACE_ROOT`, e é isso que
permite a uma conversa do mês passado listar seus arquivos depois que sua sessão foi coletada —
nenhum contêiner é iniciado para responder. Um serviço configurado _sem_ um não mantém nada
em disco, portanto seus arquivos existem apenas enquanto uma sandbox está rodando e não podem ser lidos
sem iniciar uma: o painel Files poderia então apenas dizer isso, para um arquivo que o agente
tinha comprovadamente acabado de escrever.

Todo arquivo compose, portanto, define um, substituível com `SANDBOX_WORKSPACE_ROOT` —
uma variável de ambiente onde o compose a interpola, portanto a raiz do projeto, e não
`backend/.env`, exceto nos alvos `dev` e `prod`, que passam esse arquivo
explicitamente.

Um caminho do host, montado por bind no mesmo local dos dois lados, porque o serviço
cria o diretório e então pede ao _daemon_ que o monte — e o daemon
resolve o caminho no host. Um volume nomeado, ou qualquer caminho existente apenas dentro do
contêiner do serviço, é recusado com `mounts denied`.

|  | Padrão |  |
| --- | --- | --- |
| Desenvolvimento local | `/tmp/agenticos-sandbox-workspaces` | `make dev` o cria gravável por todos antes de a stack começar. O Docker no Linux, incluindo Docker Desktop sob WSL, cria um ausente como root, que o uid 10001 não pode gravar, e toda sandbox então falha com `SANDBOX_START_FAILED`; `make dev` relata tal diretório com o `sudo chown 10001` + `sudo chmod u+wx` que o corrige |
| Os arquivos do servidor | `/var/lib/agenticos/sandbox-workspaces` | Tem de existir e ser gravável pelo uid 10001 — `sudo mkdir -p <path> && sudo chown 10001:10001 <path>`, uma vez. Não `install -d -o 10001`: `install` resolve o proprietário por meio do banco de dados passwd e recusa um uid que nenhuma conta possui. Ele pertence a armazenamento do qual alguém faz backup |

Uma reinicialização varre `/tmp`, que é o único motivo para não apontar uma implantação real
para lá.

Isso é relatado, e não levantado. Cada listagem carrega `unreadable_reason`, e um
cliente o mostra como uma explicação, em vez de um erro — porque nenhuma das causas é uma
falha: um serviço que não mantém nada em disco é uma configuração com uma correção de uma linha que a
mensagem informa, e um host que está fora do ar estará no ar mais tarde.

Levantar isso o tornava um 500, que um navegador só poderia renderizar como "algo deu errado",
ao lado de uma lista vazia, que parece "não há arquivos". Duas respostas erradas de uma vez.

Ler _um arquivo_ de tal host é recusado com a mesma frase, em vez de
relatado como "nenhum arquivo desse tipo", o que diria que o arquivo está ausente quando não está.

**O que está rodando também é lido do serviço.**

A tela Sandboxes o mantém em sua própria aba, separada da tabela de conexões, e
lista as sandboxes abertas desta organização no host que ela referencia — a conexão padrão
até o operador escolher outra.

Cada linha carrega o ambiente de execução, o que compartilha aquela sandbox, seu tempo ocioso e sua memória
em relação ao seu próprio teto, quando solicitado. Ordenável por tempo ocioso e memória. Ao lado delas está
o registro de atividade por sandbox: quais caminhos foram lidos, quais comandos rodaram e como cada um
se saiu.

Nem o conteúdo dos arquivos nem a saída dos comandos são registrados pelo serviço, o que é o que
impede uma trilha de auditoria de se tornar uma forma de ler o trabalho de outro agente.

O painel responde às mesmas três perguntas em sua própria seção, para um chamador
detendo `connections:manage`. A memória fica atrás de um toggle ali pelo mesmo motivo que
está na tela: o serviço amostra cada sandbox individualmente para isso.

**Todos os três tetos agora dividem.**

A listagem de sessões é filtrada para a organização do chamador, mas carrega
`SANDBOXD_MAX_SESSIONS` e `SANDBOXD_MAX_OPEN_SESSIONS` do serviço
intocados — portanto esses dois contam todo tenant no host, enquanto as linhas contam um.
`len(sessions)` divide apenas contra `SANDBOXD_MAX_SESSIONS_PER_TENANT`.

Portanto, a resposta carrega dois numeradores de todo o host para o outro par, retirados da
lista não filtrada antes de o filtro estreitá-la:

- `host_session_count` — as sandboxes residentes que o serviço marca
  `state == "running"`, contra `limit`;
- `host_open_count` — cada sessão que existe, residente ou hibernada, contra
  `open_limit`.

Agora o cartão de capacidade pode dizer por que uma sessão foi recusada enquanto esta organização está
aquém de seu próprio teto: o próprio host está cheio do trabalho de outra pessoa.

Que os dois sejam de todo o host é uma divulgação deliberada e estreita — dois inteiros agregados
que não referenciam nada, muito longe das linhas de sessão que o filtro retém — e
a listagem é protegida por `connections:view`, a autoridade para observar um host, e não a de
qualquer membro.

Eles são `None` em uma conexão Daytona, que não impõe nenhum teto nosso para
dividir.

Essa listagem é **filtrada, não encaminhada**. Um `sandboxd` responde por toda
organização que registrou uma conexão em seu endereço, portanto passar sua resposta
adiante mostraria a um tenant os contêineres de outro tenant. As sessões são correspondidas pelo
rótulo `tenant` que esta plataforma define quando abre uma, e nomeadas a partir de
`agent_workspaces`, e não decodificando o id da sessão — o id codifica a
chave de escopo, e analisá-lo de volta tornaria esse formato um esquema.

**O que o serviço permite é lido do serviço.** A lista de permissões de ambientes de execução e o
teto atrás de cada apelido (`SANDBOXD_RUNTIMES`, `SANDBOXD_MEM_LIMIT`,
`SANDBOXD_NETWORK_MODE`, `SANDBOXD_MAX_SESSIONS_PER_TENANT` e o resto) são sua
própria configuração de inicialização, e deliberadamente não há endpoint para escrevê-los: um
navegador que pudesse reconfigurar o processo que tem acesso ao socket do Docker teria o controle do
host. A tela Sandboxes e o cartão de ambientes de execução do painel ambos os _leem_, para que
o que está em vigor seja visível, e o Builder (construtor) oferece a um agente apenas os apelidos que o
serviço realmente aceitará.

Nenhuma das vistas pergunta nada disso a uma conexão Daytona. Ela não publica nenhuma lista de permissões
própria e não mantém nenhuma de nossas sessões para enumerar — o que ela permite é uma configuração naquela
conta, e o que roda ali é visível em seu próprio painel.

## Canais de mensagens { #messaging-channels }

| Variável | Padrão | Descrição |
| --- | --- | --- |

As credenciais de bot não são configuradas aqui: cada bot é registrado no aplicativo
com seu token selado no cofre, e um bot do Slack adicionalmente carrega o
segredo de assinatura do seu próprio aplicativo e o token `xapp-` (`SLACK_BOT_TOKEN`,
`SLACK_SIGNING_SECRET` e `SLACK_APP_TOKEN` foram removidos — cada bot é seu
próprio aplicativo Slack agora). As URLs de webhook do Telegram
são construídas a partir de `PUBLIC_BASE_URL` (`TELEGRAM_WEBHOOK_BASE_URL` foi
removido), perfis de modelo podem apontar para endpoints locais como Ollama sem
nenhuma flag (`ALLOW_INTERNAL_MODEL_ENDPOINTS` foi removido), e os limites da sandbox `run_python`
são configuração de capacidade (capability) por agente
(`CODE_EXECUTION_TIMEOUT_SECS` / `CODE_EXECUTION_MAX_MEMORY_MB` foram removidos).

## Chamadas de voz { #voice-calls }

[Chamadas de voz](voice.md) são ligadas em cada agente, e limitadas por sua chamada mais longa
e pelos orçamentos. Dois tetos são da implantação:

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `VOICE_MAX_CALLS_PER_USER` | `1` | Chamadas que uma pessoa pode manter de uma vez. A chamada de uma segunda aba é quase sempre um engano, e cada uma é cobrada; um segundo início é recusado como `busy` |
| `VOICE_MAX_CALLS_PER_EMBED` | `3` | Chamadas que um widget ou página hospedada pode manter de uma vez, de todos os visitantes juntos; a próxima é recusada como `line_busy`. Visitantes não têm conta contra a qual contar, portanto é isso que impede um link vazado de gastar o orçamento da organização em paralelo |

Ambos contam chamadas cujo heartbeat está fresco, portanto uma chamada cujo processo morreu para de
contar em 45 segundos. Iniciar chamadas em um embed também é limitado por taxa
(`RATE_LIMIT_EMBED_VOICE_*`, [abaixo](#rate-limiting)). O próprio `rate_limit_per_minute` de um embed,
definido no Builder, conta as **mensagens** de um visitante, não
inícios de chamada, portanto não limita chamadas.

O resto é fixo no código, e não configurado: uma chamada nunca é mais longa que
50 minutos, heartbeats rodam a cada 15 segundos, e a varredura de voz roda a cada
minuto, como o agendamento `reap-voice-calls` do worker.

## CORS { #cors }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `CORS_ORIGINS` | `["http://localhost:3000","http://localhost:8080"]` | Origens permitidas (array JSON) |
| `CORS_ALLOW_CREDENTIALS` | `true` | Permitir credenciais (cookies) |
| `CORS_ALLOW_METHODS` | `["*"]` | Métodos HTTP permitidos |
| `CORS_ALLOW_HEADERS` | `["*"]` | Cabeçalhos HTTP permitidos |

Validação de produção: `CORS_ORIGINS` não pode conter `"*"` em
`ENVIRONMENT=production`.

## Limitação de taxa { #rate-limiting }

Limites de taxa protegem a API pública de execução, o widget, páginas hospedadas, handshakes de socket e uploads de visitantes, ditado e chamadas. O console com sessão iniciada também limita escritas selecionadas, incluindo [Virtual Tables (tabelas virtuais)](virtual-tables.md) e mensagens em [salas](console.md#rooms).

O socket do chat permite oito conexões por pessoa e 256 por organização, separadamente das atualizações ao vivo. Em todas as salas e abas, uma pessoa pode enviar dez mensagens em dez segundos e uma organização pode enviar 100. No máximo duas escritas por pessoa e seis por organização podem rodar de uma vez. O Redis compartilha esses limites entre workers. Se o Redis estiver indisponível, cada worker os impõe localmente.

Definir e limpar um status compartilham um limite de 12 tentativas por pessoa e 120 por organização por minuto. Salvar o mesmo status, horário de término e nota novamente não envia nenhuma atualização. Criar salas permite dez tentativas por pessoa e 100 por organização por hora. Esses limites usam Redis, com um limite local por worker durante uma interrupção.

Alterações de vínculo e configurações de sala compartilham um limite de 30 tentativas por pessoa e 300 por organização por minuto. Uma entrada repetida, convite ou edição inalterada não envia nenhuma atualização. Uma pessoa pode habilitar o status de reunião seis vezes por minuto. Ela sempre pode desligá-lo.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `RATE_LIMIT_RUN_PER_MINUTE` | `30` | `POST /api/v1/agents/{id}/run`, por chamador |
| `ROOMS_MAX_PER_MEMBER` | `50` | Salas que uma pessoa pode criar em uma organização. Sair ou transferir a propriedade não libera uma vaga. |
| `ROOMS_MAX_PER_ORGANIZATION` | `500` | Salas que a organização pode reter, incluindo salas privadas e arquivadas. Excluir uma sala libera sua vaga em ambas as cotas. |
| `ROOM_MAX_STORAGE_BYTES_PER_ORGANIZATION` | `1073741824` | Bytes reservados para mensagens humanas de sala em toda a organização. Cada postagem conta seu texto, ID do cliente e nomes de menções em UTF-8, os bytes originais dos anexos e 1 KiB para a postagem, cada menção e cada anexo. Uma nova tentativa salva não usa espaço extra. A cobrança permanece até a sala ser excluída. |
| `ROOM_CALL_STUN_URLS` | `[]` | Lista JSON de servidores STUN para chamadas de voz em salas, como `["stun:stun.example.com:3478"]`. Eles dizem a um navegador seu próprio endereço público. Vazio por padrão, porque um servidor STUN público aprende o endereço de todos que entram em uma chamada. |
| `ROOM_CALL_TURN_URLS` | `[]` | Lista JSON de relés TURN, para navegadores cujas redes não podem ter acesso uma à outra diretamente. Usado apenas junto com o segredo. |
| `ROOM_CALL_TURN_SECRET` | vazio | O segredo compartilhado do relé (`static-auth-secret` no coturn). Ele fica no servidor; cada navegador recebe uma senha feita a partir dele que termina após seis horas. |
| `RATE_LIMIT_AUTH_PER_MINUTE` | `10` | Cada rota de `auth.py` — login, register, refresh, as rotas de solicitação e verificação de redefinição/link mágico. Contado **por IP e, onde o corpo carrega um, por endereço enviado**. Veja abaixo |
| `RATE_LIMIT_EMBED_PER_MINUTE` | `20` | Por endereço, e **dois contadores separados desse tamanho**: um para `widget.js`, um para admissão — o `/config` do widget mais o handshake de socket de qualquer superfície. Veja abaixo |
| `RATE_LIMIT_HOSTED_PAGE_PER_MINUTE` | `240` | A configuração de uma página hospedada, **por página** — e seu logotipo, em um contador próprio. Um [formulário](workflows.md#from-a-form) de fluxo de trabalho (workflow) é lido em um contador desse tamanho por formulário. Veja abaixo |
| `RATE_LIMIT_FORM_SUBMISSIONS_PER_MINUTE` | `20` | Respostas que um [formulário](workflows.md#from-a-form) de fluxo de trabalho recebe, **por formulário**: cada uma é uma execução pela qual seu publicador paga, e o servidor do console as encaminha todas, portanto um endereço não contaria ninguém |
| `RATE_LIMIT_WORKFLOW_WEBHOOK_PER_MINUTE` | `60` | Entregas que um [webhook](workflows.md) de fluxo de trabalho ou gatilho do GitHub recebe, **por webhook**, contado uma vez que a assinatura tenha sido verificada e a entrega iniciaria uma execução, para que estranhos e entregas ignoradas não gastem nada disso: cada uma é uma execução |
| `RATE_LIMIT_WORKFLOW_WEBHOOK_IP_PER_MINUTE` | `600` | Solicitações por minuto de um endereço IP em webhooks de fluxo de trabalho, gatilhos do GitHub de fluxo de trabalho e URLs reutilizáveis de fonte de eventos. O limite se aplica antes de o corpo da solicitação ser lido. O padrão acomoda provedores como o GitHub, que entregam muitos hooks de poucos endereços |
| `WORKFLOW_EMAIL_MAX_PER_PRINCIPAL_PER_HOUR` | `100` | Destinatários únicos de e-mail de fluxo de trabalho por emissor, entre chaves e organizações; [email.send](reference/workflow-nodes.md#email-send) |
| `WORKFLOW_EMAIL_MAX_PER_ORG_PER_HOUR` | `500` | Destinatários únicos de e-mail de fluxo de trabalho por organização; [email.send](reference/workflow-nodes.md#email-send) |
| `WORKFLOW_EMAIL_MAX_PER_DEPLOYMENT_PER_HOUR` | `1000` | Destinatários únicos de e-mail de fluxo de trabalho em toda a implantação; [email.send](reference/workflow-nodes.md#email-send) |
| `RATE_LIMIT_MAP_TILES_PER_MINUTE` | `600` | Blocos de mapa que um endereço pode buscar pelo [caminho de blocos](artifacts.md#visuals) da implantação, **por endereço**. Um mapa é algumas dezenas de blocos e deslocar adiciona mais; o limite impede a implantação de ser o proxy gratuito de qualquer pessoa para seu servidor de blocos |
| `RATE_LIMIT_EMBED_UPLOAD_PER_MINUTE` | `5` | Arquivos que um visitante pode armazenar em uma página hospedada. Contado **por endereço e por chave de visitante**, e ambos têm de permitir — a chave é cunhada pelo navegador, portanto contar apenas isso não limita nada |
| `RATE_LIMIT_ML_PER_MINUTE` | `30` | Os [serviços de ML](ml-services.md), por chamador. Esses endpoints fazem seu trabalho sincronamente, portanto um chamador ilimitado ocupa o pool de análise, e não um orçamento. O **Test** (Testar) de uma conexão de serviço conta contra a mesma cota, em um contador próprio |
| `RATE_LIMIT_DICTATION_PER_MINUTE` | `10` | [Ditado no chat](ml-services.md#dictation-in-chat), por pessoa, em seu próprio contador, para que ditar e uma integração chamando os serviços de ML não gastem a cota um do outro. Cada um é uma chamada ao provedor pago da organização |
| `RATE_LIMIT_VOICE_PREVIEW_PER_MINUTE` | `6` | [Ouvir uma voz](voice.md#turn-it-on) no Builder, por pessoa. Cada prévia não armazenada em cache é uma curta sessão paga no provedor em tempo real do agente, fora de todo orçamento de modelo; uma voz ouvida uma vez é armazenada em cache por uma semana |
| `RATE_LIMIT_EMBED_DICTATION_PER_MINUTE` | `6` | [Ditado em um widget ou página hospedada](channels.md#dictation-on-a-widget-or-a-hosted-page), por endereço, e por visitante em um widget `jwt`. Cada um é uma chamada ao provedor pago da organização, fora de todo orçamento de modelo |
| `RATE_LIMIT_EMBED_DICTATION_PER_LINK_PER_MINUTE` | `10` | O mesmo, por página ou widget, de todos os visitantes juntos — o teto do que um link vazado custa: esse número de gravações por minuto, cada uma até o duração máxima de ditado da organização. Gasto apenas uma vez que um visitante é admitido |
| `RATE_LIMIT_EMBED_VOICE_PER_MINUTE` | `3` | [Chamadas de voz](channels.md#voice-calls-on-a-widget-or-a-hosted-page) iniciadas em um widget ou página hospedada, por endereço, e por assunto do token do visitante em um widget `jwt`. O endereço é contado antes de a chave ser consultada; cada chamada é uma sessão paga em tempo real |
| `RATE_LIMIT_EMBED_VOICE_PER_LINK_PER_MINUTE` | `6` | O mesmo, por página ou widget, de todos os visitantes juntos, gasto apenas uma vez que um visitante é admitido. Com `VOICE_MAX_CALLS_PER_EMBED` acima, o teto do que um link vazado custa |
| `RATE_LIMIT_ARTIFACT_PUBLIC_DATA_PER_MINUTE` | `60` | Vezes que os dados de uma página podem ser lidos de suas tabelas para visitantes de seu link público ou embeds, **por página entre todos os visitantes**. Um carregamento que tem de ler das tabelas conta uma vez, e um servido do [cache](artifacts.md#the-cache-and-the-cap) de 30 segundos não; além do limite, a página carrega com esses dados indisponíveis |
| `RATE_LIMIT_ARTIFACT_ACTIONS_PER_MINUTE` | `10` | Execuções que um membro pode iniciar a partir das [ações](artifacts.md#actions) de uma página por minuto, **por membro, organização e página**. Cada execução é confirmada primeiro pelo membro; isso limita uma página que pede em loop. Além disso, a chamada da página é rejeitada como `rate_limited` |
| `RATE_LIMIT_TABLE_WRITES_PER_MINUTE` | `300` | Escritas em [Virtual Tables](virtual-tables.md), **por membro e organização**: uma criação, atualização, upsert ou exclusão de registro, uma criação, renomeação, arquivamento ou alteração de esquema de tabela, salvar, alterar ou excluir uma vista salva, e iniciar ou parar um preenchimento de coluna. Aplica-se ao console tanto quanto a um script. Leituras não são contadas |
| `RATE_LIMIT_TRUST_FORWARDED_FOR` | `false` | Se `X-Forwarded-For` referencia o chamador |

**O que um chamador recusado recebe** é o envelope de erro próprio desta API com
`code: "RATE_LIMIT_EXCEEDED"`, o intervalo em
`error.details.retry_after_seconds`, e o mesmo intervalo no cabeçalho `Retry-After`
— que é aquele em que um wrapper de fetch ou uma CDN realmente recua. O
handshake de socket é a exceção, porque um WebSocket não tem status com que responder:
ele fecha com `4029` (veja [canais](channels.md#the-raw-websocket)).

**Dois contadores, não um, e o motivo é aritmética.**

Carregar uma página com um widget nela custa três solicitações a esta API: o script, a
configuração e o socket. Contados juntos, `20` comprava cerca de sete carregamentos de página para um
navegador frio, e não vinte admissões — e um limite errado por um fator de três
é pior que nenhum limite, porque parece o número que você definiu.

Portanto, `widget.js` tem seu próprio contador. Ele é armazenável em cache, e uma recusa ali quebra o
widget por completo, em vez de atrasar uma mensagem.

A configuração e o handshake ficam juntos, porque juntos eles _são_ uma
admissão: um navegador que leu uma configuração e não abriu nenhum socket não entrou.

As contagens vivem no Redis da implantação, portanto se mantêm entre workers —
produção roda quatro, e uma contagem mantida por processo deixaria passar quatro vezes
o que diz. Se o Redis não puder ser acessado, o limite não é aplicado e um aviso
é registrado: recusar a um visitante sua resposta porque um cache falhou é a pior
falha das duas.

O que um visitante pode _dizer_ uma vez admitido é um número diferente, definido por widget no
Builder (`rate_limit_per_minute`) e contado por visitante. Esses dois são o
teto para entrar.

### `RATE_LIMIT_HOSTED_PAGE_PER_MINUTE`, e por que não é por endereço { #rate_limit_hosted_page_per_minute-and-why-it-is-not-per-address }

A configuração de uma página hospedada é buscada **no lado do servidor**, pelo frontend, para que a página
pinte com a marca no primeiro quadro. Isso significa que o endereço na solicitação é o do
contêiner do frontend, e não o do visitante — portanto contá-lo colocava todo carregamento de página hospedada
na implantação em um único contador, e o visitante que o disparava era
servido com um 404 sem nada dizendo por quê. `RATE_LIMIT_TRUST_FORWARDED_FOR` não pode
ajudar: um `fetch` no lado do servidor não envia tal cabeçalho para ninguém confiar.

Portanto, este é contado por chave pública. Ele limita uma única página, em vez de
racionar um visitante, razão pela qual o padrão é amplo — **não é o que limita o
gasto.** O gasto começa no socket que a página abre em seguida, que o navegador faz,
que é contado por endereço sob `RATE_LIMIT_EMBED_PER_MINUTE`. E adivinhar uma
chave não é uma estratégia contra 192 bits de `secrets.token_urlsafe`.

### `RATE_LIMIT_AUTH_PER_MINUTE`, e por que a superfície de autenticação tem o seu próprio { #rate_limit_auth_per_minute-and-why-the-auth-surface-has-its-own }

Cada rota em `auth.py` carrega esse limite, contado **por IP** e — onde o
corpo carrega um endereço (login, register, as solicitações de redefinição e link mágico) —
**por endereço enviado também**, ambos contra essa cota. Os dois param
ataques diferentes: o IP limita uma inundação de uma fonte, o endereço limita uma
força bruta contra uma conta.

Ele é separado da cota de execução, e mais baixo que ela, porque o custo de uma
**única tentativa** é o que ele defende. `verify_password` é bcrypt, ~170ms sem nenhum
ponto de suspensão, portanto uma inundação não medida de `/login` para qualquer endereço que tenha uma conta
satura o loop de eventos de um worker sem nenhuma credencial.

Mais duas coisas fecham o resto dessa superfície, e não precisam de configuração:

- bcrypt roda em uma thread, portanto nunca bloqueia o loop;
- um endereço **sem** conta é verificado contra um hash fictício, em vez de
  ignorado, para que um endereço conhecido e um desconhecido levem o mesmo tempo para recusar e o
  tempo não diga mais quais endereços existem.

### `RATE_LIMIT_TRUST_FORWARDED_FOR`, e por que está desligado { #rate_limit_trust_forwarded_for-and-why-it-is-off }

Limites por endereço contam `request.client.host`. **Atrás de um proxy ou CDN, esse
é o endereço do proxy, não o do visitante** — todo visitante compartilha um contador, portanto
um site movimentado atrás da Cloudflare esgota as vinte admissões por minuto do widget
para todos de uma vez. Ligar isso lê o salto `X-Forwarded-For` **mais à direita**
em vez disso — o endereço que o próprio proxy confiável anexou.

Está desligado por padrão porque o cabeçalho é definido por quem está chamando. Confiado
incondicionalmente, um limite por endereço se torna um limite por cabeçalho que qualquer pessoa contorna
variando uma string.

O salto **mais à direita** é lido, e não o mais à esquerda, pelo mesmo motivo:
`X-Forwarded-For` é uma lista que o cliente inicia e cada proxy anexa, portanto a cabeça
é o que o cliente digitou e apenas a cauda é o que um proxy que você controla escreveu.

**A superfície de autenticação também precisa disso, e o frontend agora o torna possível.** Solicitações de autenticação
têm acesso à API no lado do servidor por meio das próprias rotas `/api/auth/*` do frontend,
portanto, sem ajuda, o endereço nelas é o do contêiner do frontend e
a metade por IP de `RATE_LIMIT_AUTH_PER_MINUTE` coloca toda a implantação em um contador —
cerca de onze logins então bloqueiam todos por um minuto, e um contador de refresh esgotado
encerra sessões. Ao contrário da busca de configuração de uma página hospedada, essas rotas
**encaminham o `X-Forwarded-For` do chamador**
([#1047](https://github.com/vstorm-co/agenticos/issues/1047)), portanto, com essa configuração ligada,
o limite se associa ao cliente real. Ligue-o para o limite de autenticação sob a mesma regra
que tudo o mais — um proxy que você controla na frente, anexando o cliente como o
salto mais à direita — que é a decisão de implantação que essa configuração é; deixado desligado, o limite
permanece seguro, mas compartilhado.

!!! danger "Ligue-o apenas quando um único proxy que você controla é a única coisa que pode ter acesso à API"

    Se a porta do contêiner também for publicada, um chamador pode definir o cabeçalho
    ele mesmo e o limite para de significar qualquer coisa.

    **A porta do frontend conta como a da API aqui.** Suas rotas `/api/auth/*`
    encaminham qualquer `X-Forwarded-For` que lhes foi entregue, portanto um chamador que pode
    ter acesso à porta 3000 além do proxy escolhe o endereço contra o qual suas tentativas de login são
    contadas tão seguramente quanto um que pode ter acesso à porta 8000 — e cada
    tentativa aceita contra um endereço que ninguém possui ainda custa um bcrypt. Tanto
    `docker-compose-prod.yml` quanto `docker-compose-prod.frontend.yml`, portanto,
    publicam em `127.0.0.1` por padrão, onde o proxy reverso do host os acessa
    e nada mais o faz. `BIND_HOST=0.0.0.0` os abre novamente, para um
    proxy que genuinamente roda em outro lugar — com a própria rede desse proxy como a
    coisa mantendo a promessa.

    Com dois proxies na frente, colapse o cabeçalho para um salto em sua borda — apenas
    o último salto é confiável.

## Limites e retenção de Virtual Tables { #virtual-tables-limits-and-retention }

O que uma organização pode armazenar em [Virtual Tables](virtual-tables.md#limits-and-retention),
e por quanto tempo as cópias que uma escrita deixa para trás são mantidas. Uma escrita acima de um limite é recusada
com `QUOTA_EXCEEDED` (402) e uma entrada de auditoria que referencia a cota, nunca o conteúdo.

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `TABLES_MAX_PER_ORGANIZATION` | `200` | Tabelas por organização. As arquivadas contam, porque nada exclui uma tabela |
| `TABLES_MAX_RECORDS_PER_TABLE` | `100000` | Registros em uma tabela |
| `TABLES_MAX_IMPORT_BYTES` | `5368709120` | Tamanho de um arquivo CSV importado para uma tabela em segundo plano, em bytes |
| `TABLES_MAX_STAGED_IMPORT_BYTES_PER_ORGANIZATION` | `10737418240` | Armazenamento de arquivos que as importações em segundo plano de uma organização podem reter de uma vez, em bytes: uma importação inacabada reserva seu arquivo inteiro, uma encerrada o que recebeu até suas partes serem removidas |
| `TABLES_MAX_RECORD_BYTES` | `1000000` | Tamanho serializado dos valores de um registro, em bytes. Mínimo `1`. Ele também limita o que uma linha de histórico de criação e de exclusão e um recibo detêm; um registro já acima do limite ainda exclui, mantendo um marcador de contagem de bytes em vez de seus valores |
| `TABLES_MAX_STORAGE_BYTES_PER_ORGANIZATION` | `1073741824` | Bytes de payload PostgreSQL armazenados por organização entre registros (seus valores e o que um preenchimento de agente anotou sobre cada célula), histórico, recibos, caixa de saída e comentários de registro; a sobrecarga física de tabela/índice é separada |
| `TABLES_RECEIPT_TTL_HOURS` | `24` | Por quanto tempo um recibo de idempotência responde a uma nova tentativa. Depois, a mesma chave é uma nova escrita |
| `TABLES_OUTBOX_RETENTION_DAYS` | `3` | Por quanto tempo uma linha de caixa de saída despachada é mantida |
| `TABLES_OUTBOX_UNDISPATCHED_RETENTION_DAYS` | `30` | Por quanto tempo uma linha de caixa de saída não despachada é mantida. O heartbeat do [gatilho de tabela](virtual-tables.md#triggers) marca cada linha que julga, portanto uma linha tão antiga significa que o worker esteve fora do ar por esse tempo. Este é um limite de descarte (dead-letter), não uma afirmação de que o evento foi entregue — além dele, a linha se foi e nenhum gatilho começa para aquele registro |
| `TABLES_HISTORY_RETENTION_DAYS` | `365` | Por quanto tempo o histórico de um registro é mantido, contado a partir da alteração, para um registro excluído também |
| `TABLES_MAX_CONCURRENT_QUOTA_AUDITS` | `4` | Quantas entradas de auditoria de recusa por cota este processo escreve de uma vez, para que uma rajada de recusas não possa abrir um número ilimitado de conexões de banco de dados. O resto de uma rajada espera nesse limite em vez disso |

Os três períodos de retenção são aplicados pela diária
[varredura de retenção](governance.md#retention), para toda organização, e não são
configurações por organização.

O orçamento por passagem da varredura para essas três classes escala com
`RATE_LIMIT_TABLE_WRITES_PER_MINUTE`, e não com um número fixo de lotes — mas esse limite é
por _membro_ (`limit_table_write` conta as escritas de cada membro em sua própria cota), portanto o
orçamento também escala com quantos membros ativos a organização tem: até
`RATE_LIMIT_TABLE_WRITES_PER_MINUTE * 60 * 24` linhas por membro ativo por dia, em lotes de 500.

Esse número é recolhido para margem, para que um acúmulo preexistente encolha, em vez de meramente
manter o nível, e limitado ao equivalente a 50 membros, para que uma organização incomumente grande não possa fazer
sua própria passagem crescer sem limite — ela ainda drena, apenas em mais passagens, o mesmo que toda
outra classe de retenção uma vez que um acúmulo supera seu orçamento.

## Um worker cujo loop de eventos parou de girar { #a-worker-whose-event-loop-has-stopped-turning }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `EVENT_LOOP_WEDGED_AFTER` | `15` | Segundos que o loop de eventos pode parar de girar antes de o worker ser encerrado e substituído. `0` ou abaixo desliga a verificação |
| `UVICORN_WORKER_HEALTHCHECK_TIMEOUT` | `60` | Segundos que o supervisor do uvicorn espera um worker responder ao seu ping antes de substituí-lo, onde quer que `--workers` esteja acima de 1. Lido pelos arquivos compose, não pelo aplicativo |

Um worker que está _vivo, mas não respondendo_ — em deadlock em um bloqueio, girando em uma
chamada síncrona, bloqueado em um socket que nunca responde — não tem código de saída, portanto
todo caminho de recuperação em toda stack costumava lê-lo como saudável enquanto solicitações
expiravam. O contêiner fica `unhealthy`, e um status não é um mecanismo.

Portanto, o worker julga seu próprio loop de eventos. Um retorno de chamada de temporizador carimba o loop uma vez por
segundo; uma thread lê o carimbo, e se o loop não girou por
`EVENT_LOOP_WEDGED_AFTER` em duas verificações consecutivas, ela encerra o processo —
`SIGKILL`, ou `os._exit(137)` onde o worker é PID 1, porque o kernel
não entrega nenhum sinal a um init de namespace para o qual o init não tem tratador. De qualquer
forma, `docker inspect` relata `137`, e "travado", que nada tratava, se torna
"sumido", que toda stack já trata:

| Stack | O que substitui o worker |
| --- | --- |
| `docker-compose.yml` | o supervisor de recarga, em sua próxima sondagem |
| `docker-compose-dev.yml` | PID 1 é o servidor, portanto o contêiner sai e `restart: unless-stopped` age |
| `docker-compose-prod.yml` | o `Multiprocess` do uvicorn, em cerca de meio segundo; os outros três workers continuam servindo |

Duas propriedades são o motivo do desenho, e ambas valem conhecer antes de
mudar o número:

- **Ele mede vivacidade, não prontidão.** O carimbo é um retorno de chamada de temporizador, não uma
  solicitação, portanto um banco de dados lento ou um provedor de modelo que leva vinte segundos não
  é um travamento — o loop está girando, ele está esperando. Uma sonda HTTP teria
  sido menos partes móveis e reiniciaria em loop um servidor saudável contra uma
  dependência quebrada.
- **Duas verificações, não uma.** `docker pause`, um cgroup congelado e um laptop despertando
  do sono param o watchdog tão completamente quanto o loop, portanto a primeira verificação
  depois de um lê um carimbo obsoleto que não diz nada.

O supervisor de recarga da stack local lê a mesma variável para o julgamento que
faz de _fora_ do worker, portanto um número cobre ambos.

!!! tip "Defina-o como `0` enquanto depura"

    Um ponto de interrupção bloqueia o loop de eventos e nada pode distinguir isso de um deadlock,
    portanto um worker sentado em um é, de outra forma, encerrado sob você.

Ele não pode ver um processo que não está rodando de forma alguma — `kill -STOP`, um cgroup congelado
— porque um watchdog dentro de um processo parado também está parado. Esse caso
é aquele que os supervisores já cobrem: a batida do supervisor de recarga fica
obsoleta e o ping de pipe de produção fica sem resposta.

Esse ping espera `UVICORN_WORKER_HEALTHCHECK_TIMEOUT` segundos, 60 por padrão.
O próprio padrão do Uvicorn é 5, e um host com pouca CPU — roubo em um VPS compartilhado, um
build de imagem, um acúmulo de execuções de fluxo — perde 5 segundos com workers que estão
vivos e servindo.

O supervisor então os encerra e encerra seus substitutos
antes de terminarem de importar o aplicativo, e cada reinício adiciona a CPU de uma importação
à pressão que o causou. O log o mostra como
`Child process [N] died` sem nenhuma linha de watchdog acima dele. Como um loop bloqueado
é do watchdog julgar, o ping só tem de notar um processo parado, e um
minuto é cedo o suficiente para isso.

## Docker / produção { #docker-production }

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `DOMAIN` | `example.com` | Domínio de produção (para Traefik) |
| `ACME_EMAIL` | `admin@example.com` | E-mail Let's Encrypt para certificados SSL |
| `REDIS_PASSWORD` | `change-me-in-production` | Senha do Redis para produção |
| `SESSION_COOKIE_NAMESPACE` | (vazio) | Lido pelo contêiner do console. Letras minúsculas, dígitos e hífens, no máximo 48: os cookies de sessão se tornam `agenticos_<namespace>_access_token` e `agenticos_<namespace>_refresh_token`. Defina um diferente em cada implantação que compartilha um nome de host com outra em uma porta diferente — um navegador indexa cookies por host, não por porta, portanto, de outra forma, entrar em uma o tira da outra. Mudá-lo tira todos do console uma vez. A alternativa de cookie WebSocket da API lê apenas o nome sem prefixo; o console autentica seus sockets com o próprio token, portanto não é afetado |

## Lista de verificação de produção { #production-checklist }

!!! danger "Cada uma destas é distribuída com um padrão que está errado em produção"

    Uma implantação acessível de qualquer outro lugar tem todas as nove definidas deliberadamente.

- [ ] `SECRET_KEY` — uma chave hexadecimal única de 64 caracteres: `openssl rand -hex 32`
- [ ] `API_KEY` — uma chave única: `openssl rand -hex 32`
- [ ] `VAULT_MASTER_KEY` — uma chave única: `openssl rand -hex 32`. A configuração
      recusa uma vazia fora de `local`/`development`
- [ ] `ENVIRONMENT` — `production`
- [ ] `DEBUG` — `false`
- [ ] `POSTGRES_PASSWORD` — uma senha forte e única
- [ ] `REDIS_PASSWORD` — uma senha forte
- [ ] `CORS_ORIGINS` — apenas seu(s) domínio(s) real(is) de frontend

E-mail deliberadamente **não** está nesta lista: uma implantação roda sem ele. Mas
convites, redefinições de senha e notificações todos vão silenciosamente não enviados até
`SMTP_HOST` e o resto de [E-mail (SMTP)](#email-smtp) apontarem para um servidor real —
portanto uma implantação que o pula deve estar pulando-o conscientemente.

## Diagnósticos de implantação { #diagnostics }

`DIAGNOSTICS_ENABLED` é `true` por padrão, incluindo atualizações cujo `.env` existente
não o contém. Defina `DIAGNOSTICS_ENABLED=false` nos ambientes backend e frontend
e reinicie os serviços para desabilitar o relato. A página de configurações da implantação
mostra o status e o último relatório bem-sucedido; ela não tem toggle.

`DIAGNOSTICS_COLLECTOR_URL` é a origem do coletor do servidor;
`DIAGNOSTICS_PUBLIC_URL` é a origem acessível pelo navegador, também lida pelo frontend
para sua Política de Segurança de Conteúdo. Ambas são `https://analytics-agenticos.testapp.ovh` por padrão.
Para um coletor rodando localmente acessado a partir do Docker Desktop, use
`http://host.docker.internal:8010` para a origem do servidor e mantenha a origem pública
em `http://localhost:8010`. Origens remotas exigem HTTPS. Não inclua caminhos,
credenciais ou strings de consulta.

O worker durável existente envia de hora em hora. Sua semente Ed25519 é selada pelo cofre,
persistida antes da primeira chamada de rede, compartilhada por réplicas e criptografada novamente por
`vault-rotate`. Um coletor ausente não bloqueia entrada, chat ou inicialização do worker.
Relatórios contêm a versão, saúde do banco de dados/worker, saúde do Redis explicitamente desconhecida,
contagens de execuções de 30 dias e contagens de criação de projeto/skill/documento em faixas. Apenas
nomes de recursos fechados deixam a implantação. Erros são execuções falhas agrupadas, trabalhos mortos
e ingestão falha na hora UTC completa precedente, limitados a 1.000 por
categoria. Exceções de API de forma livre não são exportadas.

Atividade web, desktop e móvel em primeiro plano usa afirmações assinadas de 60 segundos para a
conta autenticada. Um pseudônimo específico da instalação substitui o ID da conta.
Janelas visíveis e focadas relatam após interação e no máximo a cada cinco minutos;
abas em segundo plano ou ociosas não mantêm um usuário online. O navegador envia a afirmação
diretamente sem cookies ou referenciadores, permitindo agrupamento aproximado por país/região
no coletor. Nenhum prompt, conversa, nome de arquivo, nome de conta, endereço de e-mail,
chave de provedor ou mensagem de exceção é enviado.

O [coletor de análises](https://github.com/vstorm-co/agenticos-analytics) companheiro
armazena eventos brutos por sete dias e atividade pseudônima diária e agregados
por 90 dias. Online significa atividade nos últimos dez minutos; uma instalação ativa
significa contato nas últimas 24 horas. Nenhum contato significa desconhecido, não uma
interrupção confirmada. O código do coletor não armazena endereços IP ou posições GPS; a retenção de log de acesso do proxy
é responsabilidade do operador. Use seu modo demo separado para pré-visualizar o
mapa com dados sintéticos; o AgenticOS nunca semeia registros de produção de diagnóstico.

## Atualizações a partir do painel de administração { #updates-from-the-administration-panel }

A página Deployment (Implantação) vincula o changelog da versão mais nova e mostra preparação de atualização,
agendamento e status de recuperação. Atualizações são opt-in: instale o auxiliar do host uma vez
em uma implantação Compose Linux/systemd de host único suportada, então conecte API e
worker com o override do atualizador. Veja o [guia de configuração e recuperação do operador](https://github.com/vstorm-co/agenticos/tree/main/deploy/updater).

Defina `UPDATE_STATE_DIR=/run/agenticos-updater` em `backend/.env` uma vez que o auxiliar
esteja instalado: `make prod` e `scripts/deploy.sh` então mantêm a sobreposição em cada
implantação, para que uma implantação de pipeline não desconecte o painel. Um workspace que o
[aplicativo desktop](desktop.md) roda em um computador é atualizado a partir do menu do aplicativo
(**Update local workspace…** (Atualizar workspace local…)), e o painel diz isso em vez de oferecer o
auxiliar do servidor.

A preparação verifica configuração e espaço em disco, baixa e fixa imagens publicadas,
e faz um backup preliminar sem reiniciar o aplicativo.
Aplique imediatamente ou agende dentro de sete dias. O auxiliar pausa a admissão,
espera execuções, trabalhos e chamadas ativos, para escritores do aplicativo, faz o backup final de
PostgreSQL/mídia/configuração, migra e verifica a prontidão antes de
reabrir o tráfego. O progresso sobrevive a reinícios do aplicativo; o painel reconecta
quando a API se torna disponível novamente.

Uma falha depois que a migração começa deixa a manutenção habilitada para recuperação do operador;
não há downgrade automático do banco de dados. Backups ficam no host até o
operador removê-los e não substituem backups fora do host. Teste a restauração em uma
implantação descartável antes de habilitar atualizações de produção. Múltiplos hosts, sobreposições Compose personalizadas
e armazenamento externo usam seu próprio pipeline em vez disso:
`UPDATE_PIPELINE_URL` expõe seu link HTTPS sem disparar uma implantação.

## Contas de assinatura { #subscription-accounts }

O serviço `subscription-gateway` roda as próprias entradas de assinatura das pessoas
([Contas de assinatura](models.md#subscription-accounts)). Ele usa a imagem backend
com `python -m app.subscription_gateway`, não publica nenhuma porta e mantém
entradas no volume `subscription_accounts`.

| Variável | Lido por | Significado |
|---|---|---|
| `SUBSCRIPTION_GATEWAY_URL` | API, worker | O endereço do gateway, `http://subscription-gateway:8400` no compose. Não definido desliga contas de assinatura. |
| `SUBSCRIPTION_GATEWAY_TOKEN` | API, worker, gateway | O token compartilhado, pelo menos 32 caracteres. O gateway recusa cada solicitação sem ele, e a API recusa iniciar com uma URL mas sem tal token. |
| `SUBSCRIPTION_GATEWAY_IDLE_SECONDS` | gateway | Por quanto tempo o processo de uma pessoa pode ficar ocioso antes de parar. Padrão 600. |
| `SUBSCRIPTION_GATEWAY_MAX_PROCESSES` | gateway | Quantos processos de pessoas podem rodar de uma vez. Padrão 64; além disso, o ocioso menos recentemente usado para. |

O token é gerado para você. `make dev` e `scripts/deploy.sh` cada um escrevem um
`SUBSCRIPTION_GATEWAY_TOKEN` aleatório em `backend/.env` na primeira vez que rodam
e o mantêm depois; `make dev` o entrega a `docker-compose.yml`. Para escolher
o seu próprio, escreva-o lá primeiro (`openssl rand -hex 32`).

Em `docker-compose-prod.yml` e `docker-compose-dev.yml`, o serviço está no
perfil `subscriptions`. `scripts/deploy.sh` e o atualizador do host habilitam esse
perfil e definem `SUBSCRIPTION_GATEWAY_URL` sempre que `backend/.env` contém um
token, portanto um servidor roda o gateway por padrão. Para mantê-lo desligado, deixe a linha
em `backend/.env` vazia: `SUBSCRIPTION_GATEWAY_TOKEN=`.

`docker-compose.yml` iniciado por conta própria, sem um clone, recorre a um token local fixo.
Defina seu próprio `SUBSCRIPTION_GATEWAY_TOKEN` em `.env` para qualquer tal
implantação a que outras pessoas têm acesso.

## OAuth do GitHub Copilot { #github-copilot-oauth }

Defina `GITHUB_COPILOT_OAUTH_CLIENT_ID` (vazio por padrão) para o ID de cliente do aplicativo OAuth do GitHub próprio da implantação e habilite o fluxo de dispositivo nesse aplicativo. Sem ele, a entrada pessoal do Copilot é recusada. Essa configuração é separada das credenciais do GitHub Models e do conector GitHub. A autorização do GitHub não estabelece direito ao Copilot; a verificação de modelo de chat específica da conta também deve passar. Concessões expirantes de aplicativo GitHub e gateways Enterprise personalizados não são suportados. Veja [Contas Copilot](models.md#github-copilot-accounts).

## Ambientes privados de chat { #conversation-environment-limits }

| Configuração | Padrão | Significado |
| --- | --- | --- |
| `CONVERSATION_ENVIRONMENT_MAX_IDLE_SECONDS` | `900` | Teto da implantação para retenção ociosa de Browser use e Computer use, 60–86400 segundos. O painel mostra o menor deste teto e do `session_idle_seconds` da capacidade. |
| `CONVERSATION_ENVIRONMENTS_PER_USER` | `4` | Ambientes pendentes por membro da organização, 1–100. Recursos remotos conhecidos ainda aguardando descarte contam até a limpeza ter sucesso. |

Vínculos de capacidade escolhem `session_lifetime` (`run` ou `conversation`). Vínculos existentes sem esses campos mantêm o tempo de vida de execução; novos vínculos do console explicitamente escolhem retenção de conversa com 900 segundos. Um ambiente de tempo de vida de execução aberto manualmente termina após uma execução que realmente o usa. Não aumente a retenção ociosa sem considerar o custo de recurso do provedor remoto. Nenhuma chamada de modelo é necessária para abrir ou ver um ambiente.

Mantenha o worker rodando para provisionamento, varreduras de expiração e limpeza durável. Um proprietário de API/worker continuamente anexado de um navegador impõe a política de solicitações de saída; a perda desse proprietário deliberadamente descarta seu contexto isolado. Um reinício pode, portanto, expirar um navegador mesmo antes de seu prazo ocioso, em vez de restaurar uma sessão desprotegida ou copiada. Veja [tempos de vida de navegador e desktop](sandbox.md#conversation-environments).
