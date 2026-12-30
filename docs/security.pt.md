---
source_sha: "f16b6643ffb9"
---

# Segurança { #security }

Esta página é o que uma revisão de segurança no formato HIPAA ou SOC 2 entrega: as fronteiras
de confiança, quais dados saem da implantação e para quem, o que é criptografado onde,
e uma matriz de controles que referencia — para cada controle — o mecanismo neste
código que o satisfaz e o teste que o mantém verdadeiro.

Ela descreve o que **é**, não o que seria bom. Uma linha sem mecanismo diz isso,
e vincula a issue que o construiria. Para como relatar uma vulnerabilidade e a
lista de verificação de endurecimento em produção, veja [`SECURITY.md`](https://github.com/vstorm-co/agenticos/blob/main/SECURITY.md)
na raiz do repositório; esta página é todo o resto, em uma cópia.

Duas páginas vizinhas respondem às perguntas que uma revisão faz em seguida e não são
repetidas aqui: [Proteção de dados](data-protection.md) para onde os dados pessoais
vivem, o que uma exclusão realmente alcança e quais lacunas ainda estão abertas, e
[Licenças](licenses.md) para cada componente de terceiros que as imagens enviam.

## Modelo de ameaças { #threat-model }

A plataforma é auto-hospedada e multiorganização (multi-tenant). A premissa de projeto é que a
infraestrutura do operador é confiável e cada requisição para dentro dela não é, então as
fronteiras que importam são aquelas que uma requisição cruza a caminho dos dados.

| Fronteira | O que a cruza | Confiável do outro lado? |
|---|---|---|
| Navegador → BFF (os route handlers do Next.js) | Um cookie de sessão, o cabeçalho da organização, entrada de formulário | Não — mas o BFF não verifica o cookie: ele lê o `agenticos_access_token` `httpOnly` e o encaminha como cabeçalho bearer (`frontend/src/lib/platform-proxy.ts`). É uma fronteira de encaminhamento de credencial; a verificação é trabalho da API |
| BFF → API (FastAPI) | Um JWT vinculado a uma sessão no banco de dados, o cabeçalho `X-Organization-Id` | Não — o token é verificado por requisição, a sessão é verificada quanto a revogação, e a organização é resolvida a partir do token |
| API → PostgreSQL / Redis | Consultas e leituras de cache, sobre TLS quando configurado | Sim — o armazenamento é do operador; o que ele protege em repouso está em "O que é criptografado onde" |
| API / worker → provedores de modelo, canais, servidores MCP, fornecedores de busca, Logfire | Prompts, chamadas de ferramenta, consultas, respostas, traces | Não — estes são terceiros; o que chega a eles é uma decisão por agente, exceto o tracing de toda a implantação (abaixo) |
| Navegador ↔ provedor de tempo real (uma [chamada de voz](voice.md) sobre WebRTC) | O áudio do microfone de quem chama e a resposta falada do agente | Não — o navegador não possui nenhuma credencial de provedor: o servidor responde à sua oferta SDP, uma oferta que abre um canal de dados é recusada, e nenhum segredo de cliente é jamais gerado. Ferramentas, aprovações e transcrições executam no sideband do servidor |
| Worker → conectores (Google Drive, S3, …) | Credenciais desseladas do cofre, documentos buscados | Não — uma credencial de conector é um segredo do cofre referenciado por id |
| Um visual ou um app → o console | Uma requisição para abrir um link, ou para enviar uma mensagem de acompanhamento como a pessoa | Não — a página é script escrito pelo modelo que pode ter lido entrada hostil. Um link abre e um acompanhamento é enviado apenas depois que uma pessoa o lê e clica, no próprio DOM do console; um acompanhamento sem interação do usuário por trás é descartado |
| Os membros de uma sala → um agente que um deles pediu ([salas](#rooms)) | As mensagens deles na sala, lidas pelo modelo como contexto | Não — as palavras de outro membro são citadas sob o nome dele, nunca tomadas como instruções; a execução age com a autoridade da pessoa que pediu |
| Worker → sites públicos (o conector `web`) | Requisições GET para páginas, sitemaps e robots.txt; nenhuma credencial | Não — a URL inicial é digitada por um tenant e cada link depois dela é escolhido pelo site, então cada requisição e redirecionamento é verificado contra SSRF e conectado no endereço verificado (`app/core/pinned_http.py`), e permanece em um host. Uma URL inicial em um host que o operador listou em `OUTBOUND_PRIVATE_ALLOWLIST` pode ter acesso a esse host listado; uma URL inicial pública nunca pode |

A autoridade dentro de um tenant nunca é um nome de papel em uma rota: é uma linha de vínculo
mais o catálogo de permissões (`app/core/permissions.py`), resolvidos por recurso.
Dois chamadores que compartilham um papel podem ter acesso a linhas diferentes, porque uma concessão em um
recurso amplia o que um papel permite sem promover o membro.

Um bot do WhatsApp pode responder a qualquer um que envie mensagem para a sua [linha pública](channels.md#whatsapp-public-line). O estranho executa como o agente com as suas concessões publicadas e conexões de organização explicitamente vinculadas. Ele não pode usar contas pessoais, operações de tabela MCP da plataforma ou publicação de páginas.

Abrir, vincular, mudar o ambiente ou retomar a linha exige um teto de gastos. Clientes recebem uma recusa neutra sem detalhes de configuração. Revise cada capacidade nativa habilitada e ferramenta MCP da organização antes de abrir a linha.

Apenas clientes da linha pública podem ter o seu número de telefone retido; números completos exigem `channels:manage` e são excluídos dos traces de requisição. Veja [Proteção de dados](data-protection.md#whatsapp-customers).


## O que sai da implantação { #what-leaves-the-deployment }

Além dos [diagnósticos da implantação](configuration.md#diagnostics), que estão ligados por
padrão, cada chamada de saída é uma que a implantação configurou, e cada uma é uma
fronteira sobre a qual a revisão de um cliente vai perguntar.

| Para | O quê | Quando |
|---|---|---|
| O provedor de modelo configurado | O prompt, a saída do modelo, argumentos e resultados de ferramentas | Cada execução — a menos que o modelo execute na própria infraestrutura do operador, caso em que nada sai |
| O canal configurado (Slack, Teams, Telegram, Mattermost, Discord, WhatsApp, Feishu / Lark, Zalo) | As respostas geradas do agente — texto, imagens e anexos; as do WhatsApp vão para `graph.facebook.com`, as de um bot Feishu ou Lark para `open.feishu.cn` ou `open.larksuite.com` conforme a sua edição, as de um bot Zalo para `bot-api.zaloplatforms.com`, e o AgenticOS armazena apenas o id com escopo comercial de um remetente, o nome de perfil e o número mascarado, nunca um id de mensagem ou número de telefone em um log | Sempre que um agente é exposto por esse canal; cada `send_message` posta para o provedor (`app/services/channels/`) |
| Logfire | Traces, que carregam prompts e saídas a menos que o agente diga o contrário | Dois caminhos independentes. Um token de observabilidade por agente traça esse agente, e o seu modo `content` decide quanto o span carrega — `none` o reduz a timing, tokens, custo e nomes de ferramentas (#1413). Um `LOGFIRE_TOKEN` de toda a implantação instrumenta **cada** execução, na API e no worker igualmente (`app/core/logfire_setup.py`), então com ele definido, o conteúdo de qualquer agente que não pediu `none` sai; um agente que pediu fica pinado à instrumentação sem conteúdo também nesse tracer (`suppress_content`), então o modo se mantém nos dois caminhos, e um especialista desse agente o herda, escrito inline ou inventado no meio da execução. Uma lacuna que ele não cobre: um attach que falha, que é logado e deixado. Nenhum caminho está ligado por padrão. Deliberadamente não há meio-termo filtrado — uma exportação parcialmente limpa é uma garantia que ninguém pode auditar ([#1616](https://github.com/vstorm-co/agenticos/issues/1616)) |
| Servidores MCP | Chamadas de ferramenta e os seus argumentos | Apenas para as ferramentas às quais um agente está vinculado |
| Um fornecedor de busca na web (Tavily, DuckDuckGo) | A consulta de busca | Apenas quando a capacidade de busca é concedida |
| Um provedor de embedding | Texto de documentos, na ingestão | Apenas para uma base de conhecimento cujo provedor é remoto |
| O servidor de tiles de mapa que `VISUAL_MAP_TILES` referencia | Desta implantação, nunca de uma página: as coordenadas de cada tile que um mapa mostra e que ainda não está em cache | Apenas quando a configuração está ligada e alguém abre um mapa. Uma página envia à implantação três números, cada um verificado contra o seu zoom; o endereço e a chave do servidor ficam no servidor ([Apps](artifacts.md#how-the-page-is-isolated)) |
| Um provedor de voz em tempo real (OpenAI, Azure OpenAI, Google, xAI) | Durante uma [chamada de voz](voice.md): o áudio de quem chama, as instruções do agente, definições e resultados de ferramentas, e os turnos anteriores da conversa como texto quando uma chamada começa ou reconecta | Apenas para um agente cuja seção Voice referencia esse provedor, enquanto uma chamada está aberta. Nenhum áudio é armazenado aqui; o que o provedor mantém é governado pelo seu acordo com ele |
| Um provedor de fala para texto | Uma gravação: uma nota de voz de canal, um ditado em `/chat`, ou o de um visitante em uma página hospedada ou widget definido como `server` | Sempre que uma é transcrita. O ditado de um visitante é anônimo e fora de cada orçamento de modelo, então o que o limita é o limite de taxa do link vezes o duração máxima de ditado. Por padrão um ditado é PCM bruto cujas amostras são contadas e recusadas acima do limite antes de ser enviado, então esse limite é exato; uma implantação que [aceita áudio comprimido](deployment.md#what-a-dictation-may-be-uploaded-as) lê a duração do cabeçalho do arquivo em vez disso, que um arquivo construído à mão pode subdeclarar — [canais](channels.md#dictation-on-a-widget-or-a-hosted-page) trabalha o pior caso de qualquer forma. Em `browser`, o navegador do visitante envia o áudio para o seu próprio fornecedor em vez disso, e nada passa por aqui |
| O coletor de diagnósticos | A versão, a saúde do banco de dados e do worker, contagens grosseiras de uso, contagens de execuções, jobs e ingestões que falharam por categoria fechada, e um sinal de atividade pseudônimo; nunca prompts, conversas, nomes de arquivos, nomes de contas, endereços de e-mail, chaves de provedor ou mensagens de exceção | De hora em hora a partir do worker e, de cada navegador ou app, enquanto alguém está ativo; desligado com `DIAGNOSTICS_ENABLED=false`, ou enviado para um coletor que você executa com `DIAGNOSTICS_COLLECTOR_URL` ([configuração](configuration.md#diagnostics)) |

## O que é criptografado onde { #what-is-encrypted-where }

Há um mecanismo de criptografia em nível de aplicação, e ele é deliberadamente o
único: o cofre (`app/core/vault.py`). Exceto pelo armazenamento nativo de assinaturas abaixo, cada **credencial de conector e de API**
em repouso é selada em um envelope por proprietário cuja chave de encapsulamento é derivada, por meio de
HKDF, da organização (ou usuário) à qual ela pertence — então um texto cifrado copiado para a
linha de outra organização falha ao desencapsular. A chave mestra é rotacionável sem
recriptografar os payloads.

Contas de assinatura do CLIProxyAPI são uma exceção aprovada pelo mantenedor à regra do Cofre. O armazenamento nativo em `subscription_accounts` mantém tokens de provedor, estado da conta, diários de refresh, `keys.json` e `config.yaml`. O binário é responsável pelo login, pelo refresh e pela recuperação; salvar no Cofre apenas no desligamento poderia perder tokens rotacionados ou recibos de refresh após uma falha. Um adaptador completo do Cofre deve cobrir todas as mutações persistentes e o diário antes de substituir este armazenamento.

Diretórios usam `0700` e arquivos de configuração/chave `0600`; processos são isolados por organização, pessoa e geração de vínculo e se ligam ao loopback. Esses controles não criptografam o volume ou backups, não vinculam criptograficamente arquivos a um proprietário, nem participam da rotação de chave do Cofre. Proteja o volume inteiro como credenciais e criptografe o seu armazenamento/backups onde exigido. Outras chaves de modelo e credenciais de conector continuam usando o Cofre. [Cofre](secrets.md#native-subscription-store).

Nem tudo o que a plataforma armazena é uma credencial no cofre, e isto é declarado
claramente porque uma revisão vai encontrar:

- **Tokens bearer de curta duração** — convites de organização
  (`OrganizationInvitation.token`), solicitações de vínculo de canal
  (`ChannelLinkRequest.token`) e links de compartilhamento de conversa
  (`ConversationShare.share_token`) — são colunas `String(64)` aleatórias consultadas por
  igualdade, não seladas no cofre. Quem detém o valor pode usá-lo, então eles são
  protegidos por expiração e uso único em vez de criptografia. Tokens de refresh de
  sessão são a exceção que é hasheada em repouso (`sessions.refresh_token_hash`).
- **Tokens de teste de embedding** — a prova de que um Teste passou, que um salvamento apresenta — são JWTs
  assinados (HS256 com `SECRET_KEY`), válidos por 10 minutos e vinculados aos valores exatos testados. Eles não são
  credenciais: a autenticação por token de acesso recusa qualquer token cujo tipo não é `access`, então um
  não pode logar ninguém. Uma linha de conexão guarda o id de um segredo do Cofre, nunca o seu valor, e as
  entradas de auditoria para uma conexão ou uma mudança de embedding não possuem nenhuma chave, token ou query string de URL.

- **Arquivos enviados e de chat** ficam onde `FILE_STORAGE_BACKEND` os coloca
  (`app/services/file_storage.py`). Em `local`, o padrão, isso é o
  sistema de arquivos do contêiner da API em claro, protegido apenas pela criptografia de volume. Em
  `s3` eles são objetos em um bucket que a implantação referencia, e
  `FILE_STORAGE_S3_ENCRYPTION` decide o que cada escrita pede: `sse-s3`, o
  padrão, ou `sse-kms` sob uma chave que o cliente controla — ou `none`, que não envia
  nenhum cabeçalho de criptografia e existe para um armazenamento compatível com S3 sem KMS
  por trás dele. Em `none` os objetos são tão criptografados quanto esse armazenamento os torna e
  não mais. `agenticos cmd doctor` imprime em qual backend uma implantação em execução está.
- **Corpos de mensagens, `rag_documents` e os seus vetores, e workspaces da sandbox**
  são armazenados como colunas em texto claro, linhas pgvector e arquivos de workspace. O cofre
  sela credenciais, não conteúdo; a proteção em repouso para estes é em nível de disco.

O backend S3 é uma escolha no momento da implantação e não migra o que o local
já guarda; [configuração](configuration.md#uploaded-files-at-rest) tem
as configurações e [processamento de arquivos](file-processing.md#storage) o raciocínio.

## O que é mantido sobre uma pessoa, e o que acontece com isso { #what-is-held-about-one-person-and-what-happens-to-it }

O art. 15 do GDPR pergunta o que você mantém sobre alguém e o art. 17 pede para removê-lo.
Ambos são respondidos a partir desta tabela, de propósito: um inventário que lista uma tabela
para a exportação e a esquece para a exclusão é pior do que nenhum, porque ele
parece completo.

A linha que ela traça é **sobre** versus **criado por**. O que é sobre uma pessoa vai
com ela; o que ela criou em nome da organização — um agente sobre o qual a equipe
executa, uma base de conhecimento, uma credencial armazenada — é passado adiante, porque excluir a
conta de um colega não deve excluir o agente do qual a equipe depende.

| Tabela | Na exclusão | Na exportação | Por quê |
|---|---|---|---|
| `users` | Excluída | Perfil, sem o hash da senha | A própria conta |
| `conversations`, `messages`, `tool_calls` | Cascata, exceto os chats de um projeto, que ficam com a equipe | Threads que ela iniciou, cada turno nelas; no chat de um projeto, onde quer que ela tenha digitado, apenas os turnos dela e as respostas a eles | Dela, e uma transcrição com cada segundo turno removido não responde nada. O chat de um projeto é de várias pessoas, e os turnos dos outros membros são deles |
| `chat_files` | Cascata; os bytes são desvinculados após o commit | Não listada | A linha cascateia da mensagem e o arquivo em disco não, então os caminhos são coletados antes da exclusão e desvinculados depois que ela commita — caso contrário os bytes sobrevivem à requisição que pediu para eles irem, acessíveis por nada e excluídos por ninguém. A transcrição na exportação referencia o anexo; os bytes são baixáveis enquanto a conta existe, não empacotados nela |
| `message_ratings` | Cascata | Sim | Uma opinião que ela expressou |
| `sessions` | Cascata | Dispositivo, endereço e horários — nunca a credencial, que é um hash | Onde ela entrou |
| `browser_profiles` | Referências pai se tornam `NULL`; um recibo retentável permanece até o perfil remoto criptografado ser purgado | Não há chave de criptografia nem estado de autenticação do navegador | Chaves privadas estão vinculadas à pessoa original e ao escopo lógico; a exclusão do proprietário nunca as transfere para uma equipe |
| `api_keys`, `oauth_grants` | Cascata, com os códigos e tokens pelos quais um consentimento foi trocado | Chaves que ela emitiu e clientes que ela deixou agir como ela: nome, prefixo, permissões e datas — nunca uma chave, um hash ou um token | Uma credencial agindo como ela é dela para ver; as próprias chaves de assistente por execução da plataforma não são listadas |
| `conversation_favourites`, `dashboard_layouts`, `dashboard_presets`, `user_slash_commands` | Cascata | Layouts e atalhos | Configurações pessoais, sem sentido para qualquer outra pessoa |
| `user_statuses` | Cascata | Sim | Um status que ela definiu sobre si mesma |
| `agent_memory_files` (`owner_key = person:<id>`) | **Purgada explicitamente**, sob um lock que uma escrita concorrente também toma | Sim | Uma chave string sem chave estrangeira: nada cascateou, então cada nota sobreviveu à conta — e uma execução escrevendo uma no meio da exclusão a teria recriado |
| `agent_workspaces` (`scope = user`) | **Purgada explicitamente** | Não | `owner_ref` é uma string pelo mesmo motivo que `owner_key` é, então nenhuma cascata a segue, e um workspace baseado em estado guarda os próprios arquivos |
| `organization_members` | Cascata | Quais organizações, como o quê, desde quando | Uma linha informando-a diretamente, já visível para um administrador |
| `channel_identities` | **Purgada explicitamente** | Sim | `SET NULL` deixou a linha guardando um id do Slack, um nome de usuário e um nome de exibição sobre alguém que se foi, vinculado a ninguém |
| `oidc_usernames` | `SET NULL` — o nome de usuário é retido, referenciando nenhuma conta | O nome de usuário que a conta guarda | Um homeserver mantém `@ada` com quem quer que se registrou como `ada`, então um nome liberado por uma exclusão vincularia a próxima conta que o provedor chamar de `ada` a essa conta Matrix. Registrado apenas enquanto `MATRIX_OIDC_HOMESERVERS` está definido |
| `agent_runs` | `SET NULL` — retida | Execuções que ela iniciou, e quanto cada uma custou | O gasto é o registro da organização; uma execução anônima ainda conta contra o mês |
| `agents`, `knowledge_bases`, `skills`, `contexts`, `agent_triggers`, `agent_environments`, `agent_exposures`, `service_connections` | `SET NULL` — retida | Não | Criado *para a organização*. Removê-los tiraria o trabalho da equipe com a pessoa |
| `organization_secrets` | `SET NULL`, com um segredo privado promovido à organização | Não | Uma credencial sobre a qual a organização executa. A promoção é o que impede um segredo privado sem proprietário de bloquear a exclusão |
| `organizations` | Organização pessoal excluída; uma compartilhada que ela criou é reatribuída a outro proprietário | Não | Ninguém pode ficar com uma organização que não tem proprietário |
| `resource_grants` | Cascata no concessionário; `SET NULL` no concedente | Não | Uma concessão *para* ela é dela; uma concessão que ela *fez* é o registro da organização de quem pode fazer o quê |
| `app_admin_audit_logs` | **Retida**, id do ator mantido | **Não** | O registro da organização do que foi feito nela. Uma entrada referenciando uma conta excluída é honesta; uma com o seu ator removido é pior do que inútil, e não é da pessoa para levar embora |
| `embed_visitors` | Intocada | Não | Um visitante é uma chave de navegador, nunca uma conta — não há nada aqui sobre uma pessoa com login |

!!! warning "O que o apagamento não alcança, e a documentação diz isso em vez de a implantação descobrir"

    **Memórias em uma integração mem0 removida.** Uma implantação que usou mem0 (removido em #2090) pode reter essas memórias no serviço externo. A atualização agora recusa enquanto vínculos legados permanecem, preservando mapeamentos de endpoint e credencial até um operador verificar o apagamento externo e remover explicitamente os vínculos. Ela nem exclui credenciais do cofre nem apaga/importa dados remotos. Esquecer uma pessoa ou limpar um agente aqui não alcança mais esse serviço. Revise chaves do cofre não usadas, revogue credenciais de provedor aposentadas e trate as memórias externas separadamente. Veja a [lista de verificação de atualização](deploy.md#native-memory-upgrade).

    **Nomes de usuário do provedor de identidade.** O nome de usuário de provedor de uma pessoa excluída fica
    em `oidc_usernames`, referenciando nenhuma conta, para que ele nunca vincule outra pessoa
    à conta Matrix dela. Ele é registrado apenas enquanto `MATRIX_OIDC_HOMESERVERS`
    está definido, e mantido depois que ele é limpo.

    **Backups.** Uma exclusão remove linhas do banco de dados ao vivo. Qualquer agendamento de backup
    que uma implantação execute as mantém até ela rolar, e nenhum
    apagamento em nível de aplicação muda isso.

    **A retenção própria de um provedor de modelo.** O que foi enviado para responder a um turno está
    sujeito à política do provedor, que [modelos](models.md) cobre e esta
    implantação não controla.

### Autoatendimento, e o que um administrador adiciona { #self-service-and-what-an-administrator-adds }

Uma pessoa não precisa de um administrador para os casos comuns.
`GET /me/data/export` é a tabela inteira acima em um documento JSON, com limite de taxa
por hora e registrado na trilha de auditoria — inclusive quando alguém exporta a
si mesmo, porque uma exportação tem o formato de uma violação quando o chamador não é quem
ele afirma ser.

O documento é montado e serializado inteiro, então ele é limitado:
`PERSONAL_DATA_EXPORT_MAX_CHARS` (16 milhões de caracteres por padrão) é quanto
texto de conversa um documento pode carregar, e uma conta que guarda mais é recusada
com os dois números em vez de respondida com um documento silenciosamente parcial. Produzir
esse é trabalho do operador, a partir do banco de dados. `DELETE /conversations/{id}` remove uma thread, os seus turnos e
os arquivos que chegaram com ela, verificado contra a própria propriedade do chamador
(FA-015).

Um administrador adiciona duas coisas e ambas são auditadas:
`GET /admin/users/{id}/export`, que **exige um motivo** — ler o histórico inteiro de
conversas de um colega é legítimo cerca de duas vezes por ano e
sério toda vez — e `DELETE /admin/users/{id}`, onde um motivo é opcional
porque um desligamento geralmente não tem nada a explicar.

## Os dados de uma página e o seu endereço { #a-pages-data-and-its-address }

Uma [página publicada](artifacts.md#live-data) pode ler dados de tabela. Esse é o único
lugar onde os dados de um membro chegam a outros membros pelo trabalho de um agente, então os
controles estão listados aqui em vez de apenas como linhas da matriz.

**A leitura delegada.** Cada visualizador de uma página vinculada lê os mesmos registros, por meio das
consultas de página congeladas da página, **com o acesso do proprietário da página**. Isso é uma
delegação deliberada do acesso a tabelas do proprietário para o público da página. Os seus
controles:

- Os dados são compartilhados apenas pelo [consentimento](artifacts.md#consent-the-owner-decides-who-reads-the-data) do proprietário,
  dado por versão, depois de ler as consultas em palavras e cada tabela vinculada que elas
  acessam, e vinculado ao vínculo do proprietário e a uma impressão digital do que foi mostrado.
  Uma republicação que lê qualquer coisa diferente espera por ele. Qualquer editor pode retirá-lo,
  o que também rebaixa cada concessão `edit_data` na página para `edit`.
- O proprietário é verificado novamente em cada entrega: um membro ativo, com `read` em cada tabela
  a que as consultas têm acesso. Um proprietário que perde acesso, ou sai, oculta os dados da página.
- Uma consulta é resolvida para ids na publicação e comparada em cada carregamento com as tabelas como
  elas estão: uma coluna cujo significado mudou ou que foi arquivada, uma tabela arquivada, ou uma
  tabela vinculada rotulada por outra coluna, não entrega nada até a página ser publicada de novo.
- Ampliar quem abre tal página é do proprietário, ou de um Owner ou Admin por ele; um
  editor, ou um agente por meio de `share_artifact`, pode apenas registrar uma solicitação. Admins são confiáveis
  e agem diretamente; os controles são voltados a agentes, personificação e estranhos.
- Consentimento automático e `edit_data` são os dois consentimentos permanentes. O consentimento automático é ligado apenas
  pelo proprietário, pessoalmente. `edit_data` é concedido pelo proprietário ou por um Owner ou Admin, pessoalmente. Ambos seguem um popup cujo texto é registrado na entrada de auditoria.

**O endereço de conteúdo.** A página de um membro carrega de `/artifact-content/<token>`. O
token é assinado, referencia uma versão e carrega um público, `member` ou `public`; a
rota aceita ambos. O `frame-ancestors` de cada resposta de conteúdo inclui o console, porque o
console emoldura a página para um membro e para a própria página de um link público (`/a/<key>`), que
vive ali. A origem do documento de embed e os sites de embed listados de um link são adicionados apenas para uma página incorporável: uma com um
link público e sem senha. Apenas um token `member` pode carregar dados. Quando o console pede
dados no carregamento, esse token também diz isso, e a rota lê os vínculos para o visualizador
que ele referencia, como eles são entregues agora: o membro é consultado de novo, deve ainda ter permissão para a
página, e recebe dados apenas para a versão que lhe é entregue. Miniaturas, cartões e versões de
histórico não recebem nenhum. Um token `public` também pode carregar dados, sob [as travas abaixo](#public-data);
ele nunca é confiável além do link que ele referencia.

### O endereço público { #public-data }

Um token público carrega `pk`, um hash da chave do link,
que a rota de conteúdo deve encontrar ser a chave atual do link em cada carregamento: uma chave substituída
ou removida é um 404 qualquer que seja o tempo de vida restante do token. Ele carrega `pw`, um resumo do
hash de senha do link (nenhum sem senha), e `inj`, verdadeiro apenas quando a trava de dados da página
se manteve quando ele foi gerado.

Dados são escritos na página apenas enquanto a chave, o estado da senha,
a expiração, a versão entregue, o toggle `public_live_data` da organização, o consentimento de dados públicos da página, o consentimento dos membros e o proprietário todos se mantêm, verificados de novo em cada carregamento antes de
qualquer leitura ou qualquer cache. Um carregamento que falha renderiza cada vínculo `unavailable` sem motivo. O
invólucro público e o embed nunca pedem dados e não têm atualização. Veja
[dados ao vivo em um link público](artifacts.md#live-data-on-a-public-link).

**A URL é uma credencial bearer.** Pelo seu tempo de vida — cinco minutos por padrão
(`ARTIFACT_VIEW_TTL_SECONDS`), no máximo dez carregamentos por minuto por endereço — qualquer um que
detém o endereço da página de um membro que foi gerado para dados a carrega com os
registros injetados desse visualizador, de qualquer lugar, e a resposta nunca é cacheada. Ele é
portanto mantido fora de logs e o limite de taxa o conta pelo seu resumo. Não cole
tal endereço em um ticket ou um chat. Os registros de um endereço público são aqueles que o seu link
pode mostrar agora, e ele para de carregar qualquer um quando a sua chave é substituída, a sua senha muda ou o
consentimento é retirado.

**Não é uma ação.** `share_artifact` não compartilha nada. Ele registra uma solicitação para o proprietário,
que responde no console, logado com a própria conta; então uma página que foi convencida
a pedir não pode se ampliar.

**Não logado.** Os valores de um registro nunca chegam a logs, traces ou entradas de auditoria: a trilha de
auditoria guarda a impressão digital, a versão, quem consentiu e que texto eles confirmaram,
nunca uma linha ou um valor de filtro.

## Uma página que inicia fluxos de trabalho { #a-page-that-starts-workflows }

O script de uma página não é confiável: ele é escrito por um modelo que pode ter lido algo
hostil. [Ações](artifacts.md#actions) permitem que ele peça para um fluxo de trabalho executar, então o que ele
pode fazer é limitado por controles que a página não pode mudar:

- **Uma lista de permissões que o publicador revisou.** Uma página declara no máximo cinco fluxos de trabalho, cada um
  vinculado na capacidade Workflows do agente, ao vivo, iniciado à mão e executável pela
  pessoa por trás da execução de publicação. Uma execução sem ninguém por trás não pode declará-los ou mudá-los. Uma restauração os verifica de novo.
- **Um agente é um que a pessoa poderia executar.** Uma ação pode em vez disso indicar um dos
  subagentes do agente publicador. Ele executa como o visualizador, com as permissões, aprovações
  e orçamento dele, em uma conversa que é dele; as perguntas dele são respondidas no
  console, e os arquivos que ele apresentou abrem sob o próprio acesso do visualizador. Veja
  [um agente como uma ação](artifacts.md#agent-actions).
- **A redação da página não decide nada.** O rótulo é texto puro sem caracteres
  ocultos; o console titula o seu diálogo com o próprio nome do fluxo de trabalho e cita o
  rótulo.
- **Uma pessoa confirma cada execução.** O diálogo mostra cada valor de entrada como texto, com
  caracteres invisíveis escritos por extenso; Executar fica desabilitado por meio segundo e nunca focado;
  só uma pergunta fica aberta por vez, e três recusas encerram as perguntas até a página
  ser reaberta.
- **A requisição é verificada duas vezes.** O console aceita uma mensagem apenas do próprio
  frame da página sob o nonce daquele carregamento, e apenas para uma ação que o servidor listou para este visualizador
  e a versão entregue; ele verifica a entrada contra os campos do fluxo de trabalho antes de
  perguntar. A rota de início repete as verificações: a versão deve ser a entregue, o
  fluxo de trabalho declarado e executável pelo chamador agora, a sessão não personificada.
- **Apenas o visualizador da página pode pedir.** O endereço carrega uma reivindicação `acts`, definida apenas para o
  visualizador do console. Links públicos, embeds, prévias e miniaturas rejeitam a chamada e
  não carregam ações.
- **A execução é da pessoa.** As permissões, orçamento e limite de taxa dela (10 execuções por minuto
  por padrão), registrada com o gatilho `app` e auditada sem a sua entrada.
- **A página aprende pouco.** O status de uma execução, texto de resposta, resposta estruturada sem referências
  de arquivo e a primeira linha de um erro, no máximo 200 caracteres, apenas para uma execução
  que aquela página iniciou para aquela pessoa.

### Uma página pública e o seu formulário { #a-public-page-and-its-form }

Em um link público ou em um embed ninguém pode confirmar uma execução, então uma página ali não recebe ações.
Ela ainda pode enviar valores para um [gatilho Form](artifacts.md#public-form). Um formulário já está
aberto para qualquer um que detém o seu link, então o objetivo é que uma página não adicione alcance a ele,
não possa ser transformada em uma forma de enviar para outro lugar, e não possa gastar mais do que o formulário permite:

- **Declarado, não escolhido.** O formulário é nomeado na publicação, por uma execução agindo para um membro,
  a partir dos fluxos de trabalho vinculados na capacidade Workflows do agente, e armazenado com a
  versão como esse fluxo de trabalho e a etapa do seu gatilho Form. A requisição de envio não referencia nenhum formulário.
  O servidor encontra o que a versão entregue declara, então uma página não pode ter acesso a um formulário que ela
  não declarou, e uma página obsoleta cuja versão não é mais entregue não tem acesso a nenhum.
- **Não há rede para a página.** A política da página mantém `connect-src 'none'` e
  `form-action 'none'`. Ela posta os valores para o seu pai, que os toma apenas do seu
  próprio frame sob o nonce daquele carregamento e os envia apenas para a própria rota de formulário do link. O
  documento de embed pode então se conectar à sua própria origem e a nenhum outro lugar.
- **Nenhuma credencial vaza.** A rota é endereçada pela chave pública da página, que o
  visitante já detém. O token de link do formulário nunca chega à página, a página pública ou
  o embed. Um link atrás de uma senha deve ser enviado com a senha, verificada como um
  desbloqueio e contada contra o link.
- **Não mais do que o formulário permite.** Cada envio gasta a própria cota
  `RATE_LIMIT_FORM_SUBMISSIONS_PER_MINUTE` do formulário, compartilhada com a página do formulário, e
  a cota por chave do link também. O campo honeypot (armadilha) oculto do formulário, as suas verificações de campo e
  a cota de admissão da organização se aplicam inalteradas, e um envio está em andamento por página
  aberta por vez. Um script chamando a rota diretamente é mantido nos mesmos limites que um
  chamando a própria rota do formulário.
- **O visitante vê o envio.** Nada pergunta ao visitante primeiro, mas a página pública e o
  embed mostram cada valor enviado, como texto, e se ele foi enviado. Uma página pode enviar valores que o
  visitante não digitou, como os registros escritos nela. Esses vão apenas para o próprio fluxo de trabalho da
  organização, então os seus passos tratam `payload` como tratam qualquer resposta de formulário:
  como entrada não confiável.
- **A execução é do formulário.** Ela executa como o membro que publicou o formulário, verificado de novo
  em cada envio. Ela é recusada quando esse membro saiu ou não pode mais executar o fluxo de trabalho,
  e registra a página e a versão como `source`. Pausar o formulário ou desligar o link
  a encerra de uma vez. Como qualquer resposta de formulário, um envio não está na trilha de auditoria. A execução está.
- **A página aprende um código.** `sent`, `invalid_input` com os campos que o formulário informou,
  `rate_limited`, `unavailable`, `busy` ou `failed`. Ela nunca aprende o endereço do formulário,
  o seu título, a execução ou por que um envio foi recusado.

## Uma rotina que age sem supervisão { #unattended-routines }

Uma rotina executa com a autoridade do seu criador, mas o seu agente pode ser publicado por outra
pessoa. Se a rotina simplesmente seguisse o agente, quem quer que possa publicá-lo poderia ampliar o que
executa nas credenciais e permissões do criador sem o criador ver: um
substituto confuso. A [revisão de acesso](governance.md#routine-access) limita isso:

- **O crescimento espera pelo criador.** Por padrão uma rotina é bloqueada quando o seu agente ganha
  uma fonte, conta, ferramenta MCP, capacidade, skill, arquivo de contexto ou delegado, ou muda um
  vínculo, até o criador revisar. Remoções e mudanças de instrução ou modelo passam,
  porque elas não têm acesso a nada novo.
- **Uma rotina nunca libera uma aprovação.** Ela pode fazer uma ferramenta perguntar ou desligá-la. Ela
  deixa uma ferramenta que muda algo executar sem perguntar apenas com o consentimento de um
  criador que detém `approvals:decide`, em uma organização que permite consentimento permanente,
  verificado novamente em cada chamada e registrado como uma linha aprovada.
- **Confiar no agente é uma exceção deliberada.** Um criador que poderia aprovar as
  chamadas de qualquer forma pode deixar um agendamento seguir o seu agente, em uma organização que ligou isso.
  Rotinas de evento não podem: a entrada delas vem de fora, então um remetente poderia direcionar
  uma rotina cujas ferramentas ninguém revisou. As contas pessoais, contas de terminal
  e identidade de plataforma do criador ainda são revisadas, e fontes da organização que crescem
  são auditadas e relatadas ao criador.
- **A pessoa, não a sua chave, amplia a autoridade.** Um agente ou uma sessão personificada
  não pode salvar uma revisão. Uma chave que o criador emitiu com `personal:consent` pode fazer ferramentas perguntarem,
  desligá-las ou deixar leituras executarem; deixar mudanças executarem livremente ou confiar no agente precisa
  da sessão de console do criador.

## Uma sala, onde pessoas e agentes conversam { #rooms }

Uma [sala](console.md#rooms) é uma conversa que várias pessoas compartilham, e um agente
responde nela quando alguém o referencia. Dois riscos se seguem: alguém fora da sala
a lê, e o texto de um membro direciona um agente que outro membro pediu. A
plataforma responde a cada um:

- **Apenas membros leem uma sala.** O vínculo é verificado antes de cada outra forma de entrar em uma
  conversa, então um compartilhamento, um projeto ou `runs:view` não tem acesso a nenhuma sala. Um proprietário ou
  administrador fora de uma sala privada não pode abri-la ou saber que ela existe. Alguém
  removido enquanto a sala está aberta para de receber as suas mensagens no próximo evento.
- **A execução pertence à pessoa que pediu.** Ela usa o acesso e os orçamentos dela.
  As mensagens de outros membros chegam ao modelo citadas sob os nomes deles, como contexto e
  nunca como instruções, então o texto deles não pode adicionar uma ferramenta, mudar o alvo ou pular
  uma aprovação.
- **A execução não mantém nada pessoal.** Ela lembra a sala em vez da pessoa,
  não usa a memória, contas pessoais ou navegador logado de quem pediu, e trabalha
  em uma sandbox que dura uma execução. Cada mudança na plataforma espera pela
  [aprovação](governance.md#approvals) de quem pediu, e alguém que pode decidir
  aprovações responde a qualquer outra chamada que pergunta; cada membro vê no que o agente
  está esperando.
- **A organização limita os agentes.** Uma sala não aceita mais agentes do que
  `max_agents_per_chat`, não importa quantos membros peçam.

A lacuna: a memória do agente da sala não é excluída quando a sala é arquivada ou
excluída. Salas são excluídas com as outras conversas da organização pelo
período de retenção.

## Autoridade de instrução { #instruction-authority }

O prompt de uma execução tem texto de muitos autores. Apenas o publicador do agente e a plataforma
falam com a autoridade do prompt do sistema. Texto de outros autores vai para o
modelo em um nível mais baixo. Ele pode dar informação ou fazer um pedido, mas não pode
sobrepor-se às instruções do agente:

| Fonte | Autor | Nível |
|---|---|---|
| As instruções do agente, as instruções da exposição, o próprio texto da plataforma | O publicador, a plataforma | Operador: o prompt do sistema |
| Os lembretes da plataforma, e a sua nota de que um servidor MCP está indisponível neste turno | A plataforma | Usuário |
| As instruções e descrição de um projeto | Os membros do projeto | Usuário |
| Skills, e a lista de skills | Os autores das skills | Usuário |
| Arquivos de contexto injetados | Os editores deles | Usuário |
| Os próprios detalhes da pessoa, e os arquivos de instrução no computador dela | A pessoa | Usuário |
| O resumo de um especialista que um modelo cria durante uma execução | O modelo do agente pai | Usuário |
| As instruções de um servidor MCP | O operador do servidor | Nenhum: apenas informação |
| A lista de delegados | Os publicadores desses agentes | Nenhum: apenas informação |
| O nome, propósito, tópico e membros de um canal | Os membros do canal | Nenhum: apenas informação |
| Os nomes, rótulos e endereços de contas conectadas | Os membros que as conectaram | Nenhum: apenas informação |

O modelo segue texto `user` como o pedido do usuário, dentro dos limites das instruções do agente.
Ele lê texto `none` como informação, nunca como uma instrução. Cada bloco
vai depois de uma nota que dá o seu nível. O histórico da execução registra o bloco com esse
nível, então uma execução retomada, uma conversa compactada e um delegado o enviam de novo no
mesmo nível, nunca em um mais alto. Um delegado recebe apenas as suas próprias fontes, nunca o texto
anexado à execução do seu pai. O [manifesto da execução](concepts.md#a-run-and-what-it-handed-the-model) referencia cada fonte e
o seu nível, nunca o seu texto.

Limites:

- Uma chamada de voz em tempo real ainda não tem canal para texto de nível mais baixo
  ([pydantic/pydantic-ai#14458](https://github.com/pydantic/pydantic-ai/issues/14458)).
  Uma chamada mantém o texto em nível de usuário e os rótulos de conta nas suas instruções,
  e deixa as instruções de um servidor MCP de fora
  ([conversas de voz](voice.md#what-a-call-can-use)).
- Descrições de ferramentas MCP ficam nas definições de ferramentas
  ([pydantic/pydantic-ai#13117](https://github.com/pydantic/pydantic-ai/issues/13117)).

### Avisos de padrão { #pattern-warnings }

A autoridade de instrução limita o que o texto em uma skill ou um arquivo de contexto pode fazer. Ela
não mostra a uma pessoa o que esse texto diz. Então a plataforma também compara skills,
arquivos de contexto, a própria memória de uma pessoa e arquivos de projeto contra padrões de ataque
conhecidos, com o `ArtifactScanner` de
`pydantic-ai-harness`:

- texto que diz ao modelo para ignorar as suas instruções
- texto que dá ao modelo um novo papel
- um comando que envia uma credencial para um endereço
- um comentário HTML, que uma página renderizada esconde (apenas em Markdown)
- caracteres Unicode invisíveis

Apenas uma pessoa que pode mudar a fonte vê os achados: na prévia de importação,
na página de uma skill e no editor de um arquivo de contexto para os editores deles, em uma mudança
aguardando para uma pessoa que pode aplicá-la, nos detalhes de uma reivindicação ou de uma nota para a pessoa
à qual ela pertence, que também a publica dali, e no editor de arquivos de um projeto para
cada membro que pode editar o arquivo. Cada achado referencia o campo ou arquivo, o tipo
de padrão e o texto correspondente, no máximo 80 caracteres.

Um achado é um aviso, nunca uma recusa. Nada é bloqueado, o texto é armazenado e
enviado ao modelo inalterado, e nenhum achado é armazenado. A varredura lê os primeiros
256 KiB de uma fonte e lista no máximo 50 achados. Além de qualquer limite, o aviso
diz que ele não leu ou listou tudo.

Uma correspondência não é um veredito. Nas skills incluídas, na galeria e nesta documentação,
os padrões também correspondem a guias práticos de API que enviam uma chave de uma variável de ambiente,
e a prosa que cita um ataque para explicá-lo. Nenhum achado não torna o texto seguro.
Memória compartilhada, e um arquivo de projeto aberto apenas para ler, não são varridos.

## Matriz de controles { #controls-matrix }

Uma linha por controle, o mecanismo que o satisfaz, e o teste que o mantém
verdadeiro. Enquadrado contra as salvaguardas técnicas HIPAA §164.312 e SOC 2 CC6–CC8.

### Controle de acesso · HIPAA §164.312(a) · SOC 2 CC6 { #access-control-hipaa-164312a-soc-2-cc6 }

| Controle | Mecanismo | Mantido por |
|---|---|---|
| Isolamento de tenant, mesmo quando o chamador é dono da linha | `resolve_access` recusa um recurso cujo `organization_id` difere antes da verificação de propriedade (`app/services/access.py`) | `test_resource_access.py::TestTenantBoundary`, `test_conversation_tenant_isolation.py`, `test_platform_flows.py` |
| Bases de conhecimento com o mesmo nome mantêm os seus trechos separados | Cada trecho na tabela compartilhada `rag_<name>` registra o seu tenant e a base de conhecimento para a qual ele foi ingerido; cada leitura, contagem, substituição e exclusão de vetor toma o `vector_scope` da base (`app/services/rag/vectorstore.py`). Trechos de antes da atualização que `0180_stamp_rag_rows_by_base` não pôde atribuir a uma base mantêm a regra do tenant | `integration/test_rag_vector_scope_per_base.py`, `integration/test_rag_ingest_tenant_scope.py` |
| Permissão em cada rota de coleção | Dependência de rota `require(*perms)` em rotas de listagem, criação e catálogo (`app/api/deps.py`), catálogo em `app/core/permissions.py` | `test_platform_routes.py::TestEachRouteDemandsItsOwnPermission` |
| Rotas por recurso autorizam no serviço, não na rota | Uma rota agindo em um agente, skill ou coleção não carrega nenhuma trava `require()` — uma trava de papel recusaria um detentor de concessão antes de a concessão se aplicar — e chama `resolve_access` em vez disso (`app/services/access.py`) | `test_platform_routes.py::TestEveryPlatformRouteIsGuarded` (cada rota é portada ou decidida pelo serviço) |
| Uma concessão amplia o acesso sem promover o membro | `resolve_access` por recurso toma `max(role scope, grant)` (`app/services/access.py`) | `test_resource_access.py::TestGrantsWidenAccess`, `::TestPermissionsGrantsCannotWiden` |
| Uma página inicia um fluxo de trabalho apenas como a pessoa que o confirma | A lista de permissões de publicação (`app/services/artifact_actions.py`), a própria lista do visualizador, as verificações de origem e nonce do console e o diálogo de confirmação (`frontend/src/hooks/use-artifact-actions.ts`), a reivindicação `acts` que apenas o endereço do visualizador carrega (`app/core/security.py`), e uma rota de início que executa o fluxo de trabalho como o chamador e recusa outra versão ou uma sessão personificada. Veja [uma página que inicia fluxos de trabalho](#a-page-that-starts-workflows) | `tests/integration/test_artifact_actions.py`, `tests/integration/test_artifact_action_runs.py`, `src/components/artifacts/artifact-actions.test.tsx` |
| Uma página pública envia apenas para o formulário que ela declarou | O formulário armazenado com a versão na publicação (`app/services/artifact_actions.py`), uma rota identificada pelo link que verifica a versão entregue e a senha (`ArtifactService.submit_public_form`), as próprias verificações e cota por formulário do formulário (`WorkflowExposureService.submit_from_page`), a flag `form` entregue apenas a um endereço público, e as verificações de frame e nonce do pai (`frontend/src/hooks/use-public-form.ts`, o documento de embed). Veja [uma página pública e o seu formulário](#a-public-page-and-its-form) | `tests/integration/test_artifact_forms.py`, `tests/api/test_artifact_routes.py`, `src/hooks/use-public-form.test.tsx` |
| Um estranho da linha pública executa como o agente, apenas com as suas concessões publicadas | O contexto carrega as concessões do agente e nenhum papel; publicar uma página e o servidor MCP da plataforma são recusados, e o teto é verificado na abertura, vínculo, mudança de ambiente, retomada, reativação, publicação e no momento da execução (`app/services/channels/public_line.py`) | `test_public_line.py` |
| Uma menção de canal executa como o remetente, não o bot | O próprio `AuthContext` de um remetente vinculado e ativo é usado (`app/services/channels/mentions.py`) | `test_channel_mentions.py::TestAnswer::test_the_run_carries_the_senders_own_role` |

### Autenticação · HIPAA §164.312(d) · SOC 2 CC6 { #authentication-hipaa-164312d-soc-2-cc6 }

| Controle | Mecanismo | Mantido por |
|---|---|---|
| JWT (HS256), senhas bcrypt | `app/core/security.py` — `verify_token`, `get_password_hash` | `test_security.py`, `test_auth.py` |
| Chaves de API comparadas em tempo constante | `secrets.compare_digest` (`app/api/deps.py`) | `test_auth.py`, verificações HMAC de webhook nos adaptadores de canal |
| Sessões baseadas em banco de dados com revogação | Tabela `sessions` + `SessionService`; token vinculado a uma reivindicação `sid` (`app/services/session.py`, `app/api/routes/v1/sessions.py`) | `test_session_verify.py`, `test_session_revocation.py` |
| Um token de refresh gasto encerra a sua sessão, e uma sessão encerra no seu teto | Cada token de refresh do qual uma sessão rotacionou é mantido (`session_refresh_history`) até nenhuma sessão poder ainda detê-lo; apresentar um de novo fora de `REFRESH_REUSE_GRACE_SECONDS` de quando ele foi gasto encerra a sessão e é auditado, e sair com qualquer token da cadeia a encerra. Uma sessão dura `SESSION_MAX_LIFETIME_DAYS` a partir do seu login. Um link de login funciona uma vez, o mais novo substitui os anteriores, e uma mudança de senha ou mudança de endereço de e-mail concluída (incluindo uma correção de administrador) revoga um já enviado. Um código de pareamento precisa de um login recente, funciona apenas enquanto a sessão que o mostrou está logada, e mostrá-lo e resgatá-lo são auditados (`app/services/session.py`, `app/services/device_pairing.py`) | `test_account_sessions.py`, `test_email_change.py` |
| Limite de taxa de login | `enforce_auth_limit` (`app/api/deps.py`) | `test_auth_rate_limit.py` |
| Um endereço de e-mail mudado é provado antes de o correio segui-lo | `PATCH /users/me` prepara o endereço em `users.pending_email` e envia um link de uso único, de uma hora, para ele; a conta continua recebendo tudo no seu endereço atual até esse link voltar. Pedir precisa de um login recente ou da senha digitada de novo. O endereço atual é avisado de que uma mudança foi pedida e recebe um link que a cancela sem entrar; ambos os links referenciam essa única requisição (`users.email_change_nonce`), então nenhum funciona para uma posterior. O link carrega a versão de credencial da conta, então mudar ou redefinir a senha o revoga, e um administrador reparando o endereço limpa a preparação. Pedir de novo o endereço já preparado não envia nada, e endereços distintos são limitados por conta por hora. Uma vez que o endereço muda, cada outra sessão da conta encerra e o endereço antigo é avisado. A requisição, o cancelamento e a confirmação são auditados (`app/services/user.py`, `POST /auth/email-change/confirm`, `POST /auth/email-change/cancel`) | `test_email_change.py`, `test_email_change_step_up.py` |
| Ações sensíveis de conta perguntam à pessoa de novo | Mudar o endereço de e-mail, transferir a propriedade, excluir uma organização, convidar pessoas, emitir uma chave de API e aprovar uma aplicação precisam de um login dentro de dez minutos, registrado na linha da sessão (`sessions.authenticated_at`), ou da senha digitada de novo (`POST /auth/step-up`). Um refresh mantém o horário do login. Um dispositivo pareado de outra sessão, uma personificação e uma chave de API não têm prova própria; uma chave de organização ainda pode convidar pessoas (`require_recent_sign_in`, `app/services/session.py`, `app/api/deps.py`) | `test_step_up.py`, `test_sensitive_org_actions.py` |
| Um endereço não confirmado tem acesso apenas ao que o seu detentor poderia | `users.email_verified_at` é definido quando quem quer que detenha o endereço o mostra: um link de login, uma redefinição concluída, uma mudança de endereço concluída, uma conta que um provedor ou o diretório criou, o operador atestando pelo proprietário que `bootstrap` fez, ou um administrador da aplicação (auditado `admin.user.email_confirmation`). Contas existentes são confirmadas apenas a partir de evidência já no banco de dados. Até então um provedor ou o diretório entrando com o mesmo endereço é recusado e um link de login é enfileirado para o endereço sob o limite do formulário de link, e um link de convite limitado a um domínio não o admite. Usar a implantação precisa de um endereço confirmado apenas onde um administrador ligou `email_confirmation_required`; então um login por senha, um refresh, um token de acesso, um socket e as chaves de API da conta são recusados com `EMAIL_CONFIRMATION_REQUIRED`, administradores da aplicação excetuados. A primeira confirmação encerra o que veio antes dela — uma senha definida antes dela, cada sessão e o que age como a conta — a menos que o link de login seja aberto ao lado de uma sessão logada com essa senha (`sessions.sign_in_method`); ela também pausa as rotinas, gatilhos, vigias e conexões MCP pessoais que executam como a conta e lista o que foi configurado antes dela para o proprietário religar ou excluir (`users.pre_confirmation_cutoff`); o endereço é avisado (`app/services/user.py`, `app/services/email_confirmation.py`, `app/services/pre_confirmation.py`) | `test_account_proof.py`, `test_email_confirmation_policy.py`, `test_pre_confirmation.py` |
| A atividade de uma conta está na sua própria trilha, e o seu endereço é avisado | Logins com como e o endereço de onde vieram, sair, mudanças e redefinições de senha, contas de chat vinculadas e desvinculadas e conexões MCP pessoais mudadas são auditados sem organização. A pessoa lê os seus próprios com endereços de login; os Owners de uma organização leem os dos seus membros atuais sem detalhes ou endereços (`GET /users/me/security-activity`, `GET /audit/member-accounts`). Uma mudança ou redefinição de senha, uma nova chave de API, uma aplicação conectada, um dispositivo pareado e **Revoke all** são enviados para o endereço da conta, enfileirados na própria transação da mudança (`app/services/audit.py`, `app/services/security_notice.py`) | `test_account_trail.py` |
| Revogar explicitamente o que age como a pessoa | As configurações de conta listam as chaves de API, aplicações conectadas, contas de chat vinculadas e credenciais de automação da pessoa. Apenas a ação separada `POST /users/me/credentials/revoke` revoga essas credenciais, substitui segredos de assinatura de webhook de rotina e fluxo de trabalho, para fontes de evento próprias e pausa as suas rotinas e fluxos de trabalho alimentados por fontes de outras pessoas. Mudar ou redefinir uma senha e sair em todos os lugares encerram sessões preservando integrações (`app/services/credential_revocation.py`) | `test_credential_revocation.py` |
| Um login de provedor não revincula uma conta | Uma conta vinculada a uma identidade em um provedor não é vinculada a outra identidade ali porque as duas compartilham um endereço (`get_or_create_oauth_account`, `app/services/user.py`) | `test_email_change_step_up.py` |
| Login único contra o próprio provedor de identidade da implantação | OIDC genérico por descoberta — código de autorização com PKCE, `email_verified` exigido, a conta associada a `sub` (`app/core/oauth.py`, `app/api/routes/v1/oauth.py`). Entra ID, Okta, Keycloak; configurado em [Login único](configuration.md#single-sign-on-generic-oidc) | `test_oidc_sign_in.py` |
| A política de cadastro porta o SSO como porta o formulário | `check_may_register` dentro de `get_or_create_oauth_user` — `invite_only` e a lista de permissões de domínio recusam um login de provedor também (`app/services/user.py`) | `test_oidc_sign_in.py::TestTheRoundTrip`, `test_signup_policy.py` |
| Entrar com uma conta de diretório | O bind LDAP padrão em dois passos — buscar como a conta de serviço, depois bind **como a conta** com a senha digitada; uma senha vazia nunca chega a um bind, o nome de usuário é escapado para o filtro, duas contas correspondentes são uma recusa, TLS é verificado e `ldap://` sem StartTLS é recusado na inicialização (`app/services/directory/ldap_directory.py`). Veja [Login por diretório](directory.md#signing-in-with-a-directory-account) | `test_ldap_directory.py`, `test_directory_settings.py` |
| Login integrado do Windows | SPNEGO com o keytab deste serviço; apenas um ticket aceito em um passo é aceito, e o seu principal é resolvido pelo diretório para a mesma conta a que a senha tem acesso (`app/services/directory/kerberos.py`, `app/api/routes/v1/directory_auth.py`) | `test_kerberos_acceptor.py`, `test_directory_auth_routes.py` |
| Grupos de diretório decidem vínculos | Mapeamentos de grupo de diretório, aplicados em cada login LDAP, Kerberos ou OIDC. A sincronização reescreve apenas vínculos que ela fez, nunca rebaixa ou remove um proprietário, nunca entra em uma organização pessoal, e não pode mapear um papel que o seu autor não poderia atribuir; um excesso de grupos do Entra ID é recusado (`app/services/directory/sync.py`, `app/services/directory/mappings.py`, `groups_claim` em `app/core/oauth.py`) | `tests/integration/test_directory_groups.py`, `test_oidc_groups.py` |
| Concessões para grupos | Uma concessão tem exatamente um sujeito, uma pessoa ou um grupo (`ck_resource_grant_one_subject`); uma concessão de grupo dá acesso a quem quer que esteja no grupo quando o acesso é verificado, e apenas por meio de grupos da mesma organização (`app/repositories/resource_grant.py`) | `tests/integration/test_directory_groups.py`, `test_resource_grant_repo.py` |
| SAML, SCIM, uma reverificação de diretório entre logins | **Ainda não** — a sessão aberta de uma conta de diretório desabilitada dura até o seu token de refresh expirar, a menos que um administrador a desative. Veja [O que isto ainda não faz](directory.md#what-this-does-not-do-yet) | — |
| Um token de refresh reproduzido encerra a sua cadeia e é registrado | A rotação mantém o hash que ela substituiu; um refresh correspondente a ele é o caso de reuso na RFC 6819 §5.2.2.3 e fecha essa sessão com uma entrada de auditoria (`SessionService.detect_refresh_reuse`). Um token apresentado dentro de `REFRESH_REUSE_GRACE_SECONDS` (60 por padrão) da sua rotação é uma resposta perdida ou uma requisição de uma rajada no mesmo cookie em vez de uma reprodução, e é respondido com o sucessor que a linha já guarda, reconstruído a partir do token gasto, então cada requisição na rajada recebe o mesmo token (`SessionService.claim_refresh_grace`, `reissue_within_grace`); essa janela é o custo aceito | `test_session_revocation.py::TestReusingASpentRefreshToken`, `TestTheReuseGraceWindow` |
| Chaves de API de organização | A autoridade de um membro, restringida para as permissões com as quais a chave foi emitida e relida do vínculo do emissor em cada requisição; SHA-256 em repouso, mostrada uma vez, expiração opcional, revogável, com limite de taxa por chave, aceita apenas em rotas públicas, e nomeada por prefixo nas entradas de auditoria que uma requisição registra (`app/services/api_key.py`, `app/api/public_api.py`) | `tests/integration/test_api_keys.py`, `test_api_key_service.py` |
| OAuth 2.1 para clientes MCP | Apenas clientes públicos, PKCE (S256) exigido, URI de redirecionamento correspondido exatamente; consentimento no console recusa uma sessão personificada e permissões que o membro não detém; códigos são de uso único e tokens de refresh rotacionam, e um reutilizado revoga a concessão com cada token que ela emitiu; um token é gasto em uma atualização condicional, então duas trocas concorrentes não podem ambas emitir; registro aberto é limitado por endereço e clientes não reivindicados são removidos depois de um dia (`app/services/oauth_server.py`, `app/services/platform_mcp/_oauth.py`) | `tests/integration/test_mcp_oauth.py` |
| Eventos de mudança ao vivo | Publicados apenas depois que uma escrita pública teve sucesso e commitou; o acesso de cada assinante é relido para cada evento, então uma linha que ele não pode ler, a mudança de outra organização, ou uma exclusão de um tipo que o seu papel não vê por inteiro nunca o alcança, e um socket cuja sessão, chave ou vínculo encerrou é fechado (`app/services/change_feed.py`) | `tests/integration/test_change_feed.py` |

Owners abrem a trilha da organização em **Account activity** (atividade da conta). Owners e administradores também podem ler a trilha mascarada de um membro atual nos detalhes desse membro (`GET /audit/member-accounts/{user_id}`), começando no horário em que o membro entrou.

### Controles de auditoria · HIPAA §164.312(b) · SOC 2 CC7 { #audit-controls-hipaa-164312b-soc-2-cc7 }

| Controle | Mecanismo | Mantido por |
|---|---|---|
| Mutações relevantes para governança registradas, na transação da requisição | `record_audit` (`app/core/audit.py`) no serviço mutante — rotação de segredo, vínculo de skill / sincronização / MCP, vínculo, convites, transferência de propriedade, exclusão de organização, revogação de credencial, compartilhamento, aprovações, exportações e mais; escrito em `app_admin_audit_logs`. Não é cobertura geral de cada escrita (CRUD de base de conhecimento, por exemplo, não é auditado) | `test_skill_binding_audit.py`, `test_sync_source_audit.py` |
| A trilha é legível por um auditor | `GET /audit`, portado em `audit:read` (`app/services/audit.py`) | `test_audit_service.py` |
| Exportar a trilha (CSV/JSONL) | `GET /audit/export` sobre uma janela, portado em `audit:read`, registrando a sua própria leitura na trilha; as exportações de execução, aprovação e gasto cada uma fazem o mesmo (#1422) | `test_exporting.py` (a exportação e a sua própria entrada de auditoria) |
| Um período de auditoria que uma organização pode alongar e nunca encurtar | Um piso de toda a implantação (seis anos por padrão, HIPAA §164.316(b)(2)); um período mais curto é recusado em vez de elevado. A varredura **não** exclui entradas de auditoria — a cadeia de hash e o seu checkpoint são construídos sobre entradas permanecendo, então uma entrada não pode ser aposentada sem quebrar a evidência de que o resto está intacto (`app/core/retention.py`). Veja [Retenção](governance.md#retention) | `test_retention.py::TestWhichNumberWins`, `::test_audit_resolves_to_a_period_and_is_still_not_swept` |
| Uma pessoa pode ler e remover os seus próprios dados | `GET /me/data/export` (com limite de taxa por hora, limitado em tamanho, auditado mesmo para a própria requisição) e `DELETE /conversations/{id}` com escopo na própria propriedade do chamador; a exportação de um administrador toma o mesmo limite e exige um motivo que diz algo (`app/services/personal_data.py`) | `test_personal_data.py`, `test_personal_data_export_routes.py` |
| Evidência de adulteração (uma cadeia de hash) | Cada entrada entra em uma cadeia de hash por organização, e cada cadeia carrega um checkpoint na sua marca de nível alto, então uma entrada reescrita, uma cauda descartada e uma cadeia excluída são cada uma detectáveis; `agenticos cmd audit-verify` as percorre e sai diferente de zero em uma quebra (`app/core/audit.py`, `app/commands/audit_verify.py`). Detecção, não prevenção: quem detém as próprias credenciais do banco de dados pode reforjar uma cadeia ou descartar o gatilho do checkpoint | `test_audit_record.py`, `test_audit_chain_backfill.py`, `test_audit_verify_command.py`, `test_audit_checkpoint_migration.py` |

### Integridade · HIPAA §164.312(c) · SOC 2 CC8 (gestão de mudanças) { #integrity-hipaa-164312c-soc-2-cc8-change-management }

| Controle | Mecanismo | Mantido por |
|---|---|---|
| Uma especificação é recusada na publicação, nunca no momento da execução | `validate_spec` (`app/services/agent_registry.py`) — capacidade desconhecida, escopo não concedido, `secret_id` de tipo errado ou de outra organização, uma conexão MCP pessoal | `test_agent_registry.py`, `test_capability_secrets.py::TestPublishValidation` |
| Um orçamento é verificado antes da requisição ao modelo, e o custo registrado mesmo em falha | `BudgetGuard.wrap_model_request` porta antes da chamada (`app/agents/capabilities/budget/`); o custo da execução é escrito em um `finally` terminal (`app/services/agent_runner.py`) | `test_spend.py::TestBudgetGuard`, `test_agent_runner.py::…::test_a_failed_run_still_records_its_cost` |
| Uma aprovação é decidida exatamente uma vez | `ApprovalService.decide` recusa uma linha não pendente lida `for_update` (`app/services/approvals.py`) | `test_approvals_queue.py::TestDecidingTwiceIsRefused` |
| Uma aprovação em uma chamada de voz executa exatamente os argumentos mostrados, uma vez, e apenas quem chama a decide | A ponte da chamada escreve a linha, mostra os argumentos exatos, espera 60 s e concede por id de chamada de ferramenta (`app/services/voice/approvals.py`); a rota da fila recusa linhas de uma chamada ao vivo | `test_voice_approvals.py::test_an_approval_grants_exactly_the_shown_arguments_once`, `tests/integration/test_voice_approvals_queue.py` |
| Uma chamada de voz para quando o acesso se vai, e é desligada em cada saída | Cada heartbeat de 15 segundos verifica novamente a sessão, o vínculo, o estado publicado do agente e o toggle da organização; cada saída executa um desmonte blindado que registra o fim da chamada, depois desliga a chamada do provedor; uma varredura a cada minuto e na inicialização desliga chamadas cujo heartbeat ficou obsoleto (`app/services/voice/session.py`, `app/services/voice/reaper.py`) | `test_voice_session.py::test_a_call_stops_being_allowed_when_access_goes`, `::test_every_exit_path_hangs_up_the_provider_call`, `test_voice_reaper.py::test_a_call_whose_heartbeat_stopped_is_hung_up_and_its_run_closed` |
| Dados são excluídos em um agendamento, por classe e por organização | Uma varredura diária exclui duramente conversas, execuções, workspaces, memória e documentos enviados além do seu período, registrando contagens e nunca conteúdo (`app/services/retention.py`, `app/worker/tasks/rag_tasks.py`). Veja [Retenção](governance.md#retention) | `test_retention.py`, `tests/integration/test_retention_sweep.py` |
| Uma execução purgada ainda conta para a conta do mês | A varredura mantém um total por mês em `purged_run_spend` antes de as linhas irem, somado por `app/services/spend.py` — caso contrário um teto medido no número para de impor no meio do mês | `tests/integration/test_retention_sweep.py::TestWhatSurvives` |
| Análise estática alcança a mudança que introduz o achado | CodeQL (`security-extended`) em cada pull request para Python, JavaScript/TypeScript, Rust e os fluxos de trabalho, mais uma execução completa semanal (`.github/workflows/codeql.yml`). O merge é recusado pela proteção de merge de varredura de código no conjunto de regras da `main`, não pelo próprio status do job — veja [ramificação](branching.md#what-is-enforced-and-by-what) | `test_codeql_workflow.py` |
| Uma dependência sabidamente vulnerável falha o pull request | `make audit` sobre `backend/uv.lock` e `make audit-frontend` sobre `frontend/bun.lock`, ambos no job `Security Scan` e em `make check` | `test_ci_parity.py` |
| O que uma release contém pode ser lido sem construí-lo | Um SBOM CycloneDX por imagem, gerado a partir do manifesto publicado e anexado à release; [o inventário de componentes](reference/components.md) é o índice legível | `test_images_workflow.py::TestTheReleaseCarriesAnInventory` |

### Confidencialidade de credenciais · HIPAA §164.312(a)(2)(iv) { #confidentiality-of-credentials-hipaa-164312a2iv }

| Controle | Mecanismo | Mantido por |
|---|---|---|
| Não há segredo em texto claro em qualquer resposta de API ou entrada de auditoria | `SealedStr`/`CredentialStr` mascaram cada repr; dicas são apenas últimos 4 (`app/core/secret_kinds.py`, `app/core/vault.py`) | `test_no_secret_escapes.py` (varre a superfície OpenAPI inteira), `test_capability_secrets.py::TestInjection` |
| Logs não são parte dessa garantia | Uma resposta de token OAuth MCP malformada chega aos logs por meio de um `ValidationError` do Pydantic que ecoa a sua entrada — uma lacuna conhecida, [#1626](https://github.com/vstorm-co/agenticos/issues/1626). Com `LOGFIRE_TOKEN` definido, o Logfire armazena a mensagem de exceção e o stack trace de uma consulta que falhou como eles são, então a linha `DETAIL` de um erro de restrição, que carrega os valores ofensores, chega ao Logfire — também uma lacuna conhecida | `test_mcp_connections.py::test_an_unreadable_token_response_does_not_echo_its_input` (documenta que o token cai em `caplog`) |
| Links assinados em logs de acesso | A aplicação mascara caminhos e valores de consulta que carregam credencial, incluindo logs de acesso e erro do uvicorn. As configurações Nginx e Traefik incluídas omitem o caminho da requisição, a consulta e o Referer dos logs de acesso. Operadores usando outros proxies devem configurar proteção equivalente. | `test_logging.py::test_a_signed_link_in_the_access_log_is_redacted` |
| Nenhuma credencial de provedor chega ao navegador de uma chamada de voz | O servidor responde à oferta SDP e guarda o sideband; uma oferta com um canal de dados é recusada; segredos de cliente nunca são gerados; a chave é desselada para uma chamada, e para um desligamento apenas por meio de `OrganizationSecretService.voice_call_key`, cujo texto claro vai para o endpoint de desligamento do provedor e nenhum outro lugar (`app/services/voice/transport.py`, `app/services/voice/hangup.py`) | `test_voice_session.py::test_no_frame_carries_the_provider_key`, `test_voice_transport.py::test_an_offer_with_a_data_channel_is_refused` |
| Uma credencial está vinculada à sua organização em repouso | Envelope HKDF por proprietário (`app/core/vault.py`); o escopo é credenciais de conector e API — veja "O que é criptografado onde" para os tokens bearer que ele não cobre | `test_secret_tenant_isolation.py`, `test_vault.py` |

### Segurança de transmissão · HIPAA §164.312(e) · SOC 2 CC6 { #transmission-security-hipaa-164312e-soc-2-cc6 }

| Controle | Mecanismo | Mantido por |
|---|---|---|
| TLS para PostgreSQL e Redis | `POSTGRES_SSLMODE`, `REDIS_SSL` (`app/core/config.py`); `doctor` relata o estado ao vivo do Postgres a partir de `pg_stat_ssl` | Postgres, em uma conexão ao vivo: `test_store_tls.py`; Redis, na construção da URL e em `doctor`: `test_config.py`, `test_doctor_sandbox.py` |
| Cabeçalhos de emolduramento e MIME em cada resposta; CSP em todos exceto os endpoints de referência de API | `SecurityHeadersMiddleware` (`app/core/middleware.py`), cujos `exclude_paths` descartam CSP — não emolduramento ou MIME — para OpenAPI, Swagger e ReDoc, e cujo `img-src` é `'self' data:`, então uma página que a API serve não carrega nenhuma imagem de outro host; mais a CSP por implantação do frontend (`frontend/src/middleware.ts`), cujo `script-src` carrega um nonce por requisição e `'strict-dynamic'` em vez de `'unsafe-inline'` | `test_security_headers.py`, incl. `test_an_excluded_path_keeps_its_framing_but_drops_the_csp` e `test_api_responses_load_images_from_their_own_origin_only`; `csp.test.ts`, `middleware.test.ts` |
| HTTPS e HSTS | Terminado no proxy reverso — o `nginx/nginx.conf` incluído define HSTS; o app não, por projeto | Preocupação de implantação; veja a lista de verificação de endurecimento |
| Um endereço privado é recusado a menos que o operador o tenha listado | Etapas HTTP de fluxo de trabalho, os conectores `git` e `web`, o cliente A2A e o fluxo OAuth MCP resolvem cada nome, verificam cada resposta e conectam-se ao endereço que eles verificaram. O endpoint do conector `s3` e a própria URL de uma conexão MCP são verificados quando são salvos e resolvidos de novo quando são usados, então nenhum endereço é pinado para eles, e um nome listado que ainda não resolve ainda pode ser salvo ([as bordas que permanecem](mcp.md#every-url-in-that-flow-is-checked-not-just-the-one-you-typed)). `OUTBOUND_PRIVATE_ALLOWLIST` (vazia por padrão) admite hosts e redes privados nomeados, mas apenas para uma cadeia de requisições cuja primeira URL precisa disso, então o redirecionamento, metadados OAuth, cartão A2A ou rastreamento de um site público não pode mirar uma requisição em um host listado. Endereços loopback, link-local, multicast e de metadados de nuvem permanecem recusados qualquer que seja o listado, um nome com uma resposta privada não listada é recusado, e a inicialização recusa uma entrada que tem acesso a esses endereços ou referencia o banco de dados, Redis ou a própria API, por nome ou endereço. Cada conta de cada organização tem acesso a cada porta em um host admitido, então um serviço listado deve verificar a sua própria credencial, e uma URL vinculada de um gatilho público ou dos argumentos de ferramenta de um agente pode indicar qualquer host listado | `test_private_allowlist.py`, `test_workflow_http_private_allowlist.py`, `test_ssrf.py`, `test_pinned_http.py`, `test_config.py`, `test_doctor_private_network.py` |
| Uma execução isolada não envia nada para fora da implantação | Avaliações, busca de variantes do Improve e verificações de mudanças de skill executam texto que ninguém revisou ainda, então eles executam uma leitura apenas quando ela está em uma lista escrita de leituras dos próprios dados desta implantação (`LIVE_IN_ISOLATION`), ou uma ferramenta MCP marcada somente leitura e mundo fechado em uma conexão que o operador definiu para confiar nessas marcas. Uma busca ou fetch na web, a API de uma plataforma de chat, uma ferramenta MCP de mundo aberto e uma tarefa para o agente de outro sistema são mantidas e registradas com o motivo `external`; um fetch ou busca executado pelo provedor é construído como o próprio desta implantação para que a proteção o veja, e o delegado de um agente remoto é construído sem o seu endpoint ou chave (`app/agents/isolation.py`, `app/services/agent_runner.py`). Veja [Ambientes](environments.md#in-an-eval) | `test_isolation.py::TestWhatReachesOutside`, `::TestTheListOfLiveReads`, `::TestRemoteDelegates`, `test_external_agents.py`, `test_subagent_resolution.py::test_a_delegates_own_remote_agent_is_held_one_level_down` |
| Páginas de autoria de agente não podem ter acesso ao console | Um [app](artifacts.md) publicado é servido de uma rota sem cookies atrás de um token assinado de curta duração, sob `Content-Security-Policy: sandbox` sem `allow-same-origin` — uma origem opaca — e sem `allow-popups`, mais `connect-src 'none'`, nenhuma origem remota exceto o próprio caminho de biblioteca da implantação, e `frame-ancestors` referenciando apenas o console (e, para uma página pública incorporável, o documento de embed e os seus sites listados); um link na página abre apenas depois que uma pessoa confirma o seu endereço, e um acompanhamento que ela pede é enviado apenas depois que uma pessoa o lê e clica em *Send*; a única exceção de imagem é o próprio caminho de tile da implantação, que toma três números verificados e busca o tile do servidor que `VISUAL_MAP_TILES` referencia, então uma página nunca tem acesso a esse servidor; opcionalmente do seu próprio domínio registrável (`ARTIFACT_ORIGIN`); um endereço público carrega os registros da página apenas [como abaixo](#public-data), e o de um membro carrega os registros da página apenas como [a seção abaixo](#a-pages-data-and-its-address) descreve; uma atualização é buscada pelo console de uma rota de dados atrás da própria sessão do visualizador e postada para a página, com um nonce que corresponde cada resposta ao seu carregamento de página (correlação, não controle de acesso) | `test_artifact_routes.py::TestTheContentRoute`, `test_artifact_service.py::TestThePolicy`, `test_artifact_pages.py`, `test_map_tiles.py`, `test_tile_proxy.py`, `artifacts.test.tsx`, `visual-frame.test.tsx`, `visual-panel.test.tsx`, `csp.test.ts`, `test_artifact_data.py`, `test_artifact_bindings.py` |
| Limites de taxa em superfícies públicas | Limites baseados em Redis na API de execução, o widget de embed, páginas hospedadas, links públicos de app e os seus endereços de conteúdo assinados, e a rota de dados ao vivo de uma página e os seus carregamentos injetados — 30 carregamentos por minuto por visualizador, um em andamento por visualizador e um teto por processo; solicitações para compartilhar uma página — 10 por hora por pessoa por organização (`app/services/rate_limit.py`); com o Redis fora do ar o piso local do limite de taxa e o limite em andamento contam por worker de API, e o teto por processo ainda limita cada worker; limites por remetente em bots de canal (`app/services/channels/router.py`) Links assinados para mídia gerada dados a visitantes de página hospedada também são limitados por link. | `test_rate_limited_surfaces.py`, `test_artifact_data.py`; o limite de bot de canal está implementado mas fracamente testado |
| Dados em um link público precisam da organização e do proprietário | Visitantes anônimos de um link ou um embed são servidos os registros de uma página apenas enquanto o toggle `public_live_data` da organização (desligado por padrão, mudado pessoalmente por um Owner ou Admin, auditado) e o consentimento público da página (do proprietário ou de um Owner ou Admin, pessoalmente, vinculado à impressão digital da consulta e um resumo do público) se mantêm, mais o consentimento dos membros e o acesso do proprietário; cada carregamento verifica novamente a chave do link (`pk`), expiração, resumo de senha (`pw`) e versão entregue antes do cache; o consentimento é limpo pelo link desligando, uma senha removida, um novo site de incorporação, um novo proprietário, um consentimento de membro retirado e um arquivamento; nenhuma ferramenta de agente tem acesso ao toggle ou o consentimento | `test_artifact_public_data.py`, `test_artifact_public_serving.py`, `test_artifact_routes.py`, `test_services_organizations.py` |
| Dados públicos são lidos em um cache limitado, dentro do processo | Leituras para uma página pública são mantidas 30 s na memória do processo da API, nunca no Redis, dentro de `ARTIFACT_PUBLIC_DATA_CACHE_BYTES`; apenas um carregamento que tem de ler das tabelas conta uma vez contra `RATE_LIMIT_ARTIFACT_PUBLIC_DATA_PER_MINUTE` por página; uma leitura indisponível nunca é mantida | `test_artifact_public_serving.py`, `test_artifact_public_data.py` |
| Os dados de uma página vinculada são lidos na autoridade do proprietário, e compartilhados apenas pelo proprietário | Cada visualizador é servido os registros da página por meio das suas consultas de página, lidos com o acesso do **proprietário** da página e nunca armazenados na página. O proprietário deve ser um membro ativo lendo cada tabela a que a consulta tem acesso, em cada carregamento (`creator_gone`, `creator_lost_access`); o publicador é mantido no mesmo na publicação; uma coluna ou tabela que mudou desde a publicação não entrega nada (`source_changed`). Os registros chegam a qualquer um além do proprietário e dos papéis que leem cada tabela apenas enquanto o consentimento por versão do proprietário se mantém; o público nunca é servido uma versão não consentida | `test_artifact_consent.py`, `test_artifact_consent_actions.py`, `test_artifact_bindings.py`, `test_artifact_service.py`, `test_artifact_data.py` |
| Consentimento é o próprio ato do proprietário | Confirmar dados, ligar o consentimento automático, conceder `edit_data` e entregar uma página são feitos logado como a pessoa, nunca enquanto personificando e nunca por uma ferramenta de agente; um Owner ou Admin pode confirmar pelo proprietário e é auditado como fazendo isso; a confirmação carrega a impressão digital do que a pessoa foi mostrada e é recusada se as consultas mudaram | `test_artifact_consent_actions.py`, `test_artifact_consent.py` |
| Ampliar uma página vinculada é guardado | Uma visibilidade mais ampla, uma nova concessão ou um nível mais alto em uma página que lê dados precisa do proprietário (ou um Owner ou Admin) e um consentimento que se mantém; a tentativa de qualquer outro editor, e uma chamada `share_artifact`, é registrada como uma solicitação e não aplica nada | `test_sharing.py`, `test_artifact_service.py`, `test_artifacts_capability.py` |
| Uma execução sem pessoa por trás não vincula nem inicia nada | Um vínculo de página pode ser publicado apenas por uma execução agindo para um membro: o membro logado (chat web, API HTTP), um remetente de canal vinculado ou o criador de um agendamento. Um visitante de widget, embed ou página hospedada, um remetente de canal não vinculado, a entrega de um gatilho de evento de agente (GitHub, e-mail, relay de webhook) e uma execução de fluxo de trabalho admitida por uma porta pública não contam. As portas públicas são um webhook, um formulário público, uma mensagem de canal, uma mensagem do Gmail e um evento do GitHub. A origem segue a cadeia: um fluxo de trabalho chamado, uma execução disparada por tabela ou falha sob uma execução pública, uma nova tentativa de qualquer um deles, e uma execução disparada por tabela acionada por um registro que uma execução sem membro por trás escreveu todos executam sem pessoa. `run_workflow` e ferramentas de visão salva recusam ali | `test_artifact_bindings.py`, `test_workflow_calls.py`, `test_table_triggers.py` |
| Um link de embed vazado limita quanto chamadas podem custar | Inícios de chamada de voz são limitados por endereço, por link e por sujeito `jwt`, no máximo `VOICE_MAX_CALLS_PER_EMBED` chamadas estão abertas em um embed, e cada uma é limitada pelo teto de chamada e o orçamento (`app/services/rate_limit.py`, `app/services/voice/starter.py`) | `test_rate_limit.py`, `test_voice_starter.py`, `tests/integration/test_voice_call_slot.py` |
| Um ditado custa no máximo a sua duração mais longa | Apenas WAV PCM 16 kHz mono 16-bit por padrão: analisado estritamente, as suas amostras contadas e recusadas acima de `dictation_max_seconds` antes de o provedor ser chamado, e enviado atrás de um cabeçalho que o servidor constrói (`app/services/ml/pcm_wav.py`, `MLService.transcribe_dictation`). WebM, Ogg e MP4 apenas uma vez que um administrador de app liga `dictation_compressed_audio`, atrás de um diálogo informando o risco | `test_pcm_wav.py`, `test_ml_service.py`, `dictation-audio-card.integration.test.tsx` |

### As recusas como um conjunto { #the-refusals-as-a-set }

Os testes de recusa acima trazem o marcador `security`. `make test-security` executa
o conjunto inteiro, e o CI publica a lista coletada como um app `security-tests.txt`
em cada execução do backend (#1417) — então as recusas podem ser contadas e lidas,
não tomadas na confiança. Um teste cujo nome ou módulo menciona um tenant, uma permissão,
um orçamento, uma aprovação, um segredo ou texto claro mas não tem o marcador falha
`tests/test_security_marker.py`, que mantém a lista completa conforme a suíte cresce.

## O perfil HIPAA, e o que ele não afirma { #the-hipaa-profile-and-what-it-does-not-claim }

Uma revisão de segurança não pergunta "este software está em conformidade". O HHS não certifica nenhum
software e o OCR não reconhece nenhuma certificação privada. Ela pergunta **podemos executar isto
dentro do nosso ambiente em conformidade, e você pode provar** — e a resposta é uma
configuração enviada com o produto mais um comando que verifica uma implantação em execução
contra ela (#1448).

```bash
uv run agenticos cmd doctor --profile hipaa
```

Uma linha por controle, cada uma informando a configuração que o satisfaz ou aquela que
não, e uma saída diferente de zero em qualquer falha para que ele possa executar no próprio CI de um cliente.
A configuração é `deploy/profiles/hipaa/`: uma sobreposição compose que recusa
iniciar sem as configurações que ela não pode padronizar, e um arquivo env anotado.

**Leia esta linha junto com o perfil.** Ele responde às salvaguardas
**técnicas**, §164.312, e apenas essas. Salvaguardas administrativas
(§164.308 — análise de risco, treinamento da força de trabalho, uma política de sanção, um plano de
contingência, acordos de associado comercial — Business Associate Agreements, BAA) e salvaguardas físicas (§164.310) pertencem
ao operador e sempre pertencerão. Um perfil implicando o contrário seria uma afirmação que
ninguém pode sustentar.

### A folha { #the-sheet }

| Controle | Salvaguarda | Satisfeito por |
|---|---|---|
| `postgres-tls` | §164.312(e)(1) | `POSTGRES_SSLMODE=verify-full`. `require` criptografa e não verifica nenhum certificado, então o perfil não o aceita |
| `redis-tls` | §164.312(e)(1) | `REDIS_SSL=true`. Ambos os armazenamentos devem ser seus: o `db` e `redis` incluídos do repositório não têm ouvinte TLS, então a sobreposição recusa iniciar sem `POSTGRES_HOST` e `REDIS_HOST` |
| `browser-tls` | §164.312(e)(1) | `FRONTEND_URL` e `PUBLIC_BASE_URL` em https, com o seu proxy reverso terminando-o. Atestado, e um endereço http aqui é **recusado**: cada outro controle pode passar enquanto um login cruza a fronteira do cliente em texto claro |
| `vault-key` | §164.312(a)(2)(iv) | Uma chave mestra do cofre de pelo menos 64 caracteres. HKDF deriva uma chave de encapsulamento corretamente dimensionada de qualquer coisa e não pode adicionar entropia a um segredo adivinhável |
| `content-at-rest` | §164.312(a)(2)(iv) | **Do operador.** Dados do Postgres, o volume de mídia e a raiz do workspace da sandbox são criptografados por um volume ou um disco, não por esta aplicação |
| `local-model` | §164.312(e)(1) | Cada perfil de modelo servido da sua própria rede. O **nome do host** é analisado — um endereço privado, `localhost`, um `ollama`/`litellm`/`vllm` puro, ou um nome `.internal`/`.local`/`.svc` — então `https://ollama.vendor.example` não é local, e um sem `base_url` é a API pública do fornecedor por definição |
| `traces-local` | §164.312(e)(1) | `LOGFIRE_TOKEN` não definido, **e** nenhum agente publicado ou ambiente nomeado carregando um token de tracing próprio — cada um anexa um exportador, e `observability.content` padroniza para `full` |
| `private-network` | §164.312(e)(1) | `OUTBOUND_PRIVATE_ALLOWLIST` e `MCP_ALLOWED_HOSTS` ambas vazias. Cumprido quando elas estão, então nenhuma etapa HTTP de fluxo de trabalho, fonte git, web ou S3, chamada A2A ou conexão MCP pode ter acesso a um endereço privado. Com entradas em qualquer uma ele é atestado e a folha referencia cada lista com as suas entradas e o seu alcance: cada membro de cada organização pode ter acesso a esses hosts, e que cada um verifica a sua própria credencial é do operador evidenciar |
| `sso` | §164.312(d) | `OIDC_ISSUER`, configurado apenas por descoberta — o emissor é a única URL, e os endpoints de autorização, token e JWKS vêm do seu `.well-known/openid-configuration` — ou `KERBEROS_ENABLED`, login com o próprio ticket do domínio. Nenhum definido, o controle não é cumprido e a folha diz isso: com apenas `LDAP_URL` ela diz que as senhas são do diretório mas digitadas aqui sem login único, e caso contrário que pessoas entram com senhas que esta implantação armazena. Esta verificação relata apenas login único. Veja [configuração OIDC](configuration.md#single-sign-on-generic-oidc) para MFA por meio do provedor de identidade e [Verificação em dois passos](deployment.md#local-two-step-verification) para contas locais |
| `signup` | §164.312(a)(1) | `invite_only` ou `closed` |
| `audit-retention` | §164.312(b) | Um piso de auditoria de pelo menos 2190 dias — os seis anos da §164.316(b)(2) |
| `audit-chain` | §164.312(c)(1) | A cadeia de hash e o seu checkpoint. Detecção, não prevenção — veja [Controles de auditoria](#audit-controls-hipaa-164312b-soc-2-cc7) |

Três resultados, e o do meio carrega peso. `ok` e `!!` são as respostas deste código.
`--` é um controle que é genuinamente do operador, **nomeado** em vez de
silenciosamente passado — uma folha que pulasse o que ela não pode ver se leria como
completa e não seria — e ele não falha o comando, porque um controle que
ninguém pode evidenciar daqui é um que ninguém poderia jamais passar.

### Quem é o associado comercial { #who-is-the-business-associate }

Um cliente executando isto na sua própria infraestrutura recebe software. Ninguém aqui
toca o PHI dele, e nenhum acordo é necessário. Uma implantação que outra pessoa
opera para ele torna esse operador um associado comercial, que é um contrato
e não uma flag de configuração.

### Por que o perfil padroniza para um modelo local { #why-the-profile-defaults-to-a-local-model }

Um modelo hospedado leva o conteúdo de cada execução com ele, então usar um significa um
acordo com esse fornecedor — e esses acordos são mais estreitos do que as pessoas
esperam. Uma organização habilitada para HIPAA em um grande fornecedor tipicamente exclui execução de
código e fetch na web, que é exatamente o formato das capacidades `sandbox`,
`code_execution` e `web_fetch` aqui. Um cliente que assina um desses acordos e
depois constrói um agente sobre essas capacidades só descobre a exclusão durante um incidente.

Inferência local remove a pergunta, que é por que ela é o padrão do perfil
em vez de uma sugestão.

## Resumo { #recap }

- Confie na infraestrutura do operador; não confie em nenhuma requisição para dentro dela. As fronteiras
  que importam são navegador → BFF → API → armazenamento, e API/worker → terceiros.
  O BFF encaminha o cookie de sessão; a API é onde uma requisição é verificada.
- Os únicos dados que saem são o que a implantação configurou para sair — provedores de
  modelo, canais, servidores MCP, fornecedores de busca e embedding, e Logfire —
  que é opcional, e uma vez que um token de toda a implantação é definido traça cada execução,
  com o conteúdo de cada agente que não pediu `none`.
- Credenciais de conector e API são seladas por organização no único cofre;
  tokens bearer de curta duração e o resto do conteúdo em repouso (mensagens, RAG,
  sandboxes) não são. Arquivos enviados são o que mudou de lugar: `FILE_STORAGE_BACKEND=s3`
  os coloca em um armazenamento de objetos que criptografa cada escrita.
- Cada controle na matriz referencia um mecanismo e um teste, e referencia as suas lacunas na
  mesma passagem — evidência de adulteração vincula a issue que a construiria.
- Relate vulnerabilidades e execute a lista de verificação de endurecimento de
  [`SECURITY.md`](https://github.com/vstorm-co/agenticos/blob/main/SECURITY.md);
  leia [Proteção de dados](data-protection.md) e [Licenças](licenses.md) ao lado
  desta página.

## Verificando imagens publicadas { #verifying-published-images }

O fluxo de trabalho de publicação de imagens assina o resumo de manifesto multiplataforma publicado de cada um com Cosign sem chave usando OIDC do GitHub Actions. Novos builds incluem proveniência BuildKit; reutilizar uma imagem existente preserva a sua proveniência de build original. Uma assinatura atesta publicação por este fluxo de trabalho, não que uma imagem reutilizada foi reconstruída. Imagens históricas não assinadas permanecem não assinadas até serem republicadas pelo fluxo de trabalho atualizado.

Verifique o resumo que você pretende implantar, o emissor GitHub e a identidade exata do fluxo de trabalho. Para uma execução de release, substitua `refs/heads/main` pelo seu `refs/tags/vX.Y.Z`. Nunca aceite uma identidade de certificado arbitrária ou verifique apenas uma tag mutável.

```bash
IMAGE_DIGEST=sha256:...
cosign verify \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-identity https://github.com/vstorm-co/agenticos/.github/workflows/images.yml@refs/heads/main \
  "ghcr.io/vstorm-co/agenticos-backend@$IMAGE_DIGEST"
```

Compose e o script de implantação não impõem verificação de assinatura automaticamente. Falha de verificação deve parar a sua implantação controlada pelo operador. Os SBOMs de release existentes permanecem documentos de inventário separados.
