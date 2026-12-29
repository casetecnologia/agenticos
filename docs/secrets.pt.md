---
source_sha: "de335be72656"
---

# Segredos e o cofre (vault) { #secrets-and-the-vault }

!!! abstract "Um módulo, e deliberadamente nenhum segundo mecanismo"

    Cada chave de provedor, token de bot de canal, credencial MCP e chave de API de
    terceiros nesta plataforma passa por `app/core/vault.py`. Adicionar uma segunda forma de manter uma credencial em repouso foi o defeito que duas migrações corrigiram.

    O armazenamento nativo de assinaturas do CLIProxyAPI é a exceção explícita descrita abaixo.

## Armazenamento nativo de assinaturas { #native-subscription-store }

As contas de assinatura do CLIProxyAPI são uma exceção aprovada pelo mantenedor à regra do cofre. O armazenamento nativo em `subscription_accounts` mantém tokens de provedor, estado da conta, diários de atualização, `keys.json` e `config.yaml`. O binário é responsável pelo login, pela atualização e pela recuperação; salvar no cofre apenas no desligamento poderia perder tokens rotacionados ou recibos de atualização após uma falha. Um adaptador completo do cofre deve cobrir todas as mutações persistentes e o diário antes de substituir esse armazenamento.

Diretórios usam `0700` e arquivos de configuração/chave `0600`; processos são isolados por organização, pessoa e geração de vínculo e se vinculam ao loopback. Esses controles não criptografam o volume nem os backups, não vinculam criptograficamente arquivos a um proprietário, nem participam da rotação de chaves do cofre. Proteja o volume inteiro como credenciais e criptografe seu armazenamento/backups onde exigido. Outras chaves de modelo e credenciais de conector continuam usando o cofre.

## No console { #in-the-console }

O Vault lista chaves, suas contas conectadas e contas da organização em uma tabela. **Add key (Adicionar chave)** armazena uma credencial; **Conectar conta** permite escolher sua própria conta ou, com permissão, uma conta da organização. Cada linha mantém seu próprio acesso e ações: compartilhamento/rotação de chave, ou reconexão/desconexão de conta. Tokens OAuth permanecem ocultos, e desconectar uma conta pede confirmação.

## Criptografia de envelope { #envelope-encryption }

Cada segredo é selado com sua própria chave de dados aleatória. Essa chave de
dados é selada com uma chave derivada da chave mestra **e do escopo responsável pelo
segredo** — uma organização, ou o membro ao qual uma conexão pessoal pertence.

```mermaid
flowchart LR
    M["VAULT_MASTER_KEY<br/><i>version n</i>"] --> K
    S["the owning scope<br/><i>org id, or member id</i>"] --> K
    K["derived key"] -->|wraps| D["a random data key<br/><i>one per secret</i>"]
    D -->|seals| C["the ciphertext<br/><i>+ key_version</i>"]
```

Duas propriedades decorrem disso, e ambas são o motivo da forma:

!!! success "Um texto cifrado não pode ser movido entre proprietários"

    Mesmo com acesso total ao banco de dados, uma linha copiada da organização A
    para a organização B falha ao desencapsular. O isolamento de tenant (organização)
    aqui é criptográfico, não uma cláusula `WHERE` que alguém poderia esquecer.

**A chave mestra pode ser rotacionada.** Ela nunca criptografa um payload
diretamente, apenas chaves de dados, por isso rotacioná-la reencapsula um pequeno
blob por segredo em vez de recriptografar cada valor. Cada envelope registra a
`key_version` que o selou, que é o que torna uma rotação em etapas possível.

O cofre não decide nada sobre *quem* pode ler um segredo — isso é a
[camada de permissão](permissions.md). Ele garante apenas que um segredo em
repouso é ilegível sem a chave mestra e inutilizável fora do escopo para o qual
foi selado.

## Como se tornou um mecanismo { #how-it-became-one-mechanism }

Aquela frase no topo levou duas rodadas para se tornar verdadeira, e a história
vale um minuto porque ela é a forma do erro.

**Três mecanismos costumavam manter segredos em repouso, e apenas um vinculava um
texto cifrado ao seu proprietário.** Chaves de provedor passavam pelo cofre,
tokens de bot de canal por uma única chave Fernet de toda a implantação, tokens
MCP por outra. Um token do Slack podia ser copiado da linha de uma organização
para a de outra e ele descriptografava. Uma migração removeu esses dois, antes que
a cadeia fosse achatada em `0001_baseline`.

**Um quarto sobreviveu a ela, e viveu mais que a frase acima dele por alguns
meses.**
`app/core/crypto.py` mantinha uma chave Fernet de toda a implantação sobre os
campos de credencial de `sync_sources.config` — o JSON da conta de serviço do
Google e o par de chaves AWS com o qual um conector de sincronização RAG se
autentica.

Ele era honesto sobre si mesmo em sua própria docstring, e ainda era um segundo
mecanismo, por isso um leitor que acreditasse que "não há segundo mecanismo"
estava errado sobre uma tabela.

O que o manteve vivo foi um problema de ordenação, e não uma discordância: um
envelope é derivado do id do seu proprietário, e `sync_sources.organization_id`
era anulável porque a CLI criava linhas sem um.
[#707](https://github.com/vstorm-co/agenticos/issues/707) deu ao `rag-source-add`
uma organização, `0042_sync_source_secret_id` fez a coluna dizer isso, e
[#937](https://github.com/vstorm-co/agenticos/issues/937) excluiu o módulo.

**Uma fonte de sincronização agora referencia um segredo do cofre por id**, da
forma como `ModelProfile.secret_id` e `CapabilityBindingSpec.secret_id` fazem, e
sua `config` mantém apenas o que um conector precisa para *encontrar* os
documentos.

Duas consequências além da criptografia, e elas são as que um operador nota: uma
credencial é adicionada uma vez e reutilizada por cada fonte que precisa dela, em
vez de colada por fonte e rotacionada em tantos lugares; e ela aparece na página
do Vault como todo o resto, por isso "esta organização detém uma credencial do
Google" tem uma resposta.

## Tipos { #kinds }

Um segredo nem sempre é uma string, e forçar cada credencial em um campo "chave de
API" produz um formulário que alguém preenche corretamente e ainda termina com uma
credencial que falha na primeira execução. Por isso um segredo tem um **tipo**, e
o tipo decide quais campos existem.

| Tipo | Campos |
|---|---|
| `api_key` | Um token opaco |
| `azure_openai` | Chave, endpoint, versão de API fixada |
| `aws_credentials` | ID da chave de acesso, chave de acesso secreta, região, token de sessão opcional |
| `gcp_service_account` | O JSON da conta de serviço, validado na entrada |
| `github_oauth_app` | O ID de cliente público de um GitHub OAuth App e seu segredo |
| `git_token` | Um token de acesso para git sobre HTTPS, e o único host para o qual ele pode ser enviado |
| `entra_app` | O ID de tenant, ID de cliente e segredo de cliente de um registro de aplicativo do Microsoft Entra |
| `dropbox_app` | A chave e o segredo de um aplicativo Dropbox, e o token de atualização que uma conta Dropbox concedeu a ele |
| `http_credential` | Um token que a etapa HTTP de um fluxo de trabalho (workflow) envia, um nome de usuário opcional, e as origens para as quais ele pode ser enviado |
| `webhook_credentials` | Nome de usuário e senha somente de escrita para Basic Auth de webhook de entrada, sem dica de valor; não é uma credencial HTTP de saída |
| `smtp_account` | Host SMTP, porta, modo TLS, remetente e credenciais de login, selados juntos para e-mail de fluxo de trabalho |
| `microsoft_oauth_app` | Os mesmos três campos, para um registro de aplicativo pelo qual as pessoas entram |
| `openai_codex` | Um login do ChatGPT: um token de acesso, um token de atualização e o ID da conta |
| `none` | Não é um segredo — o marcador para um endpoint que não precisa de credencial |

`github_oauth_app` é gasto pela plataforma, e não escolhido por uma pessoa — o
fluxo de conexão do GitHub o lê no lado do servidor para executar a troca de
token — por isso ele deve ser **visível para a organização, e deve haver
exatamente um**: uma credencial privada de um membro nunca é usada silenciosamente
para a conexão de toda a organização, e com dois aplicativos visíveis para a
organização armazenados a conexão é recusada (referenciando ambos) em vez de ser
vinculada ao nome que vier primeiro na ordenação.

A mesma regra — **apenas visível para a organização** — cobre a chave de API com a
qual o padrão de fala para texto da organização e o par próprio de transcrição de
um bot de canal são enviados: a plataforma a gasta para o ditado de cada membro e
cada nota de voz que um bot recebe, por isso a chave privada de um membro é
recusada quando qualquer um deles é salvo, e uma chave que se torna privada depois para
de ser usada. Diferentemente de `github_oauth_app`, essas chaves são nomeadas por
id, por isso várias podem ser armazenadas lado a lado.

O seletor de chave de fala lista chaves visíveis que não podem ser selecionadas
porque são privadas ou compartilhadas apenas com pessoas selecionadas, e explica
que elas devem ser compartilhadas com a organização primeiro. Um login do ChatGPT é
identificado separadamente: ele fornece acesso ao modelo por meio de uma
assinatura do ChatGPT e não pode substituir uma chave de API da OpenAI para
recursos de voz. O seletor nunca muda o acesso de uma credencial automaticamente.

`git_token` carrega seu host porque uma fonte de sincronização Git envia o token
para uma URL que quem edita a fonte escolhe. Vinculado ao host com o qual o token
foi adicionado, o token não pode ser direcionado a outro servidor editando a
fonte, e nenhuma outra chave pode substituí-lo.

`http_credential` é a regra do `git_token` para a etapa
[`http.request`](reference/workflow-nodes.md#http-request) de um fluxo de
trabalho: a URL da etapa é digitada por quem edita o fluxo de trabalho, e pode ser
vinculada a partir da entrada de uma execução, por isso as origens para as quais o
token pode ir são seladas com ele, como `https://api.example.com`.
O passo verifica a origem da URL que está prestes a chamar, e de cada
redirecionamento que segue, e envia o token para nenhum outro lugar. Nenhum outro
tipo de segredo pode substituí-lo.

O campo de segredo de uma etapa de fluxo de trabalho oferece **New secret (Novo
segredo)**: o próprio formulário do Vault, fixado no tipo que o campo aceita e
armazenado como `custom`, a única finalidade que aceita qualquer forma. O novo
segredo é escolhido ao salvar. Seu valor vai para o cofre e para nenhum outro
lugar, e o grafo mantém apenas seu id.

`entra_app` é como uma fonte de sincronização do SharePoint ou OneDrive entra. Seu
alcance é definido no Microsoft Entra, não aqui: as permissões do Graph às quais
um administrador consentiu decidem quais sites ele pode ler, e um token não diz
quais são eles. Conceda a ele `Sites.Selected` no único site que a fonte lê — veja
[Configuração do SharePoint e OneDrive](howto/configure-sync-sources.md#sharepoint-and-onedrive-setup). Sua dica são os
últimos quatro caracteres do ID de cliente, que é público, e não do segredo.

`dropbox_app` é como uma fonte de sincronização do Dropbox entra. Seu alcance é
definido no Dropbox App Console e pela conta que o autorizou: um aplicativo App
folder lê apenas sua própria pasta, e um aplicativo Full Dropbox lê tudo que aquela
conta pode abrir. Veja [Configuração do Dropbox](howto/configure-sync-sources.md#dropbox-setup). Os
três campos são selados juntos, porque um token de atualização é inútil sem o
aplicativo para o qual foi emitido. Sua dica são os últimos quatro caracteres da
chave do aplicativo, que é pública. Ele é armazenado [autorizando o aplicativo](#authorizing-a-dropbox-app), ou
colando um token de atualização. Um token de acesso de curta duração, que começa
com `sl.`, é recusado.

`microsoft_oauth_app` tem os mesmos campos e é gasto de forma diferente: o fluxo
de conexão do gatilho do Outlook faz uma pessoa entrar por meio dele, com o
`Mail.Read` e `Mail.ReadWrite` delegados de quem consente — sua própria caixa de
correio e as compartilhadas que já pode abrir — onde um `entra_app` atua com as
permissões de aplicativo concedidas para todo o tenant. Como `github_oauth_app`,
ele deve ser visível para a organização, e deve haver exatamente um. Veja
[Outlook](triggers.md#outlook-1-minute-and-no-secret-anywhere).

`openai_codex` é o único tipo que ninguém digita. Ele é armazenado [entrando com o
ChatGPT](models.md#running-on-a-chatgpt-subscription), e muda enquanto é usado:
cada atualização gasta o token de atualização, por isso o novo par é selado de
volta sob o mesmo id. Sua dica são os últimos quatro caracteres do ID da conta.
Quando um login para de funcionar, **Reconnect (Reconectar)** entra de novo em seu
lugar.

`aws_credentials` é o caso mais claro para os tipos existirem: o ID da chave de
acesso não é secreto e a chave de acesso secreta é, e um único campo não pode
expressar isso. `gcp_service_account` é validado no momento de colar porque o modo
de falha de um malformado é um erro de autenticação horas depois, sem nada
apontando de volta para a colagem que o causou.

`none` é o que você armazena para o Ollama em localhost. É um tipo, e não uma
string vazia, para que o resolvedor possa alternar em um conjunto total — e porque
o cofre se recusa a selar um valor vazio. Apenas o runtime pode deter `none`;
ninguém pode salvar um, que é o que mantém "um segredo sem valor" fora do esquema
da API.

Cada campo que autentica — uma chave de API, uma chave de acesso secreta, um
segredo de cliente — deve ter pelo menos oito caracteres. A listagem mostra os
últimos quatro caracteres de uma credencial como sua dica, por isso um valor mais
curto seria publicado inteiro pela sua própria dica; o piso também captura uma
colagem truncada enquanto o formulário ainda está aberto.

### Autorizando um aplicativo Dropbox { #authorizing-a-dropbox-app }

Uma credencial `dropbox_app` é adicionada autorizando o aplicativo no Dropbox, não
copiando um token. O diálogo do Vault pede um nome, a chave do aplicativo e seu
segredo, e mostra o URI de redirecionamento para registrar no aplicativo.
**Authorize with Dropbox (Autorizar com o Dropbox)**
envia o navegador para o Dropbox, que pede à conta que permita ao aplicativo ler
metadados de arquivos, conteúdo de arquivos e as informações da conta (`files.metadata.read`,
`files.content.read`, `account_info.read`). Adicionar um precisa de `secrets:create`. O
aplicativo deve existir primeiro: [Configuração do Dropbox](howto/configure-sync-sources.md#dropbox-setup)
percorre a criação dele.

Quando o Dropbox envia o navegador de volta, nada é armazenado ainda. O diálogo diz
**Authorized with Dropbox (Autorizado com o Dropbox)**, e a concessão espera, selada, por 15 minutos:

- **Salvar** armazena a credencial, com o nome e o acesso escolhidos no
  diálogo. A credencial existe apenas a partir deste momento.
- **Cancelar**, ou fechar o diálogo, descarta a concessão e pede ao
  Dropbox que a revogue.
- Uma aba fechada deixa a concessão sem uso. Após 15 minutos o AgenticOS a esquece,
  e cerca de 5 minutos depois ele a revoga no Dropbox, por isso uma autorização
  que ninguém salvou não permanece válida. Iniciar outra autorização substitui e
  revoga uma concessão ainda esperando.

Uma autorização que falha, ou que a pessoa recusa no Dropbox, não armazena
nada. O diálogo abre de novo com o nome, a nota, o acesso e a chave do aplicativo
preenchidos. O segredo do aplicativo nunca é mantido no navegador, por isso digite-o de novo.

**Authorize again (Autorizar de novo)** na linha de uma credencial Dropbox a renova
no local, quando o Dropbox para de aceitá-la ou após uma permissão ter sido
adicionada ao aplicativo. Ele precisa de `secrets:edit` naquela credencial, e a
mesma conta Dropbox deve aprovar: uma autorização por outra conta é recusada e não
armazena nada.

Substituir o token de atualização de uma credencial — autorizando de novo ou
rotacionando-o — ou excluir a credencial revoga a autorização anterior no Dropbox.
A própria requisição não chama o Dropbox. Ela enfileira um trabalho em segundo
plano na mesma transação, por isso o trabalho existe apenas se a mudança for salva.
O trabalho revoga a autorização anterior após o salvamento, funcione o novo token
ou não, por isso uma credencial mudada para algo errado não deixa o acesso
anterior vivo.
Ele tenta até 5 vezes ao longo de vários minutos. A única exceção é um token que
outra credencial nesta organização também detém: ele é mantido, porque revogá-lo
quebraria aquela credencial.

O Vault diz qual dos dois aconteceu: **revoking (revogando)**, ou **kept (mantido)**. Se o trabalho
falhar em sua última tentativa, os administradores da organização recebem uma
notificação de segurança e uma entrada de auditoria, `secret.dropbox_revocation_failed`. A autorização anterior pode então ainda ser válida no Dropbox. Para encerrá-la, desconecte o aplicativo
em **Connected apps (Aplicativos conectados)** no Dropbox, depois autorize de novo aqui.

Até o trabalho terminar, o cofre mantém o token anterior selado no trabalho. O
trabalho o apaga quando termina. Uma rotação de chave mestra reencapsula trabalhos enfileirados.

Não armazene o mesmo token de atualização do Dropbox como credencial em duas
organizações. Cada organização compara tokens apenas dentro de si mesma, por isso
substituir ou excluir o token em uma organização o revoga para ambas. Use
uma autorização por organização.

A autorização é vinculada à pessoa que a iniciou: um estado de uso único que
expira após 15 minutos, um nonce mantido no navegador, e um verificador PKCE que
permanece no servidor, selado com o segredo do aplicativo. Nenhum estado, código,
verificador ou token é registrado, e uma autorização não pode ser iniciada nem
concluída enquanto se personifica um membro.

## Para onde uma chave pode ser enviada { #where-a-key-may-be-sent }

A própria API de um provedor é um endereço fixo, e uma chave armazenada para
aquele provedor pode ir para lá. Vários formulários, em vez disso, aceitam um
endereço ao lado de uma chave, digitado por quem os edita: o endpoint de um perfil
de modelo, o endpoint de embedding de uma coleção, uma conexão de serviço, um
serviço sandbox, um agente remoto, o gateway do agente de codificação, o serviço
hospedado ou proxy de um navegador, e um daemon `computerd`. Ver uma chave não é
lê-la, por isso um endereço digitado ao lado de uma chave deve ser um armazenado
com o valor da chave.

Esses endereços são os **endpoints** da chave: URLs base inseridas com o valor,
quando a chave é adicionada ou seu valor é substituído, e listadas no cofre. Uma
requisição sai com a chave apenas sob um deles, correspondido por esquema, host,
porta e segmentos inteiros de caminho, por isso `https://gateway.example.com/v1/acct-1` não
cobre `.../acct-2`. Mudá-los sem o valor é recusado para todos os papéis,
e a entrada de auditoria registra seus hosts. Uma chave adicionada de um formulário
ao lado de um endereço é armazenada para aquele endereço.

## Onde eles são usados { #where-they-are-used }

**Provedores de modelo.** Nomeados por um [perfil de modelo](models.md). O gasto é
atribuído ao segredo para o qual a execução foi resolvida, que é como "qual chave
está custando mais" ganha uma resposta. Vincular uma chave a um perfil empresta a
chave para todos que executam nele, por isso criar ou editar um — sua chave ou seu
endpoint — precisa de `secrets:view` naquela chave, e um endpoint próprio deve ser
[um para o qual a chave é armazenada](#where-a-key-may-be-sent). Uma chave excluída deixa seus perfis marcados como `missing_key` até que eles ganhem outra,
inclusive um diante de um gateway. Apenas um perfil salvo sem chave de propósito
continua executando sem uma ([Um perfil sem chave](models.md#a-profile-without-a-key)).

**Conexões de serviço.** Uma conexão de embedding do estilo compatível com OpenAI pode indicar uma chave do cofre, uma chave de API cuja finalidade é `openai_compatible`. Apenas uma conexão de propriedade da organização pode deter uma; uma conexão de toda a implantação não tem chave. Vincular uma chave é emprestá-la, como para um perfil de modelo: escolhê-la, na criação e em cada mudança de chave, precisa de `secrets:view` naquela chave. Uma chave excluída deixa a conexão recusando pelo nome em vez de enviar requisições sem ela, e o valor da chave nunca está na linha da conexão, em suas respostas de API ou em suas entradas de auditoria. Rotacionar o valor no local não testa a conexão de novo.

**Fala para texto.** Uma chave de API cuja finalidade é o provedor, nomeada por id
ao lado do provedor e do modelo onde quer que a fala para texto seja configurada: o
padrão da organização, o override de um agente e o par próprio de um bot de
canal. Nada procura uma chave no momento da execução. A chave da organização e a de
um bot devem ser visíveis para a organização; a de um agente segue a regra de
empréstimo — o publicador deve poder vê-la. O [registro de uso](ml-services.md#what-is-recorded) de cada transcrição referencia a chave com a qual ela
foi enviada. Veja [a qual mecanismo uma gravação tem acesso](ml-services.md#which-engine-a-recording-reaches).
A lista de agentes que usam uma chave não mostra esse uso.

**Chamadas de voz.** A chave com a qual uma [chamada de voz](voice.md) é mantida é
nomeada no cartão Voice do agente, ao lado do provedor e modelo em tempo real. Sua
finalidade deve ser o provedor e seu tipo o do provedor: um `api_key`, ou um
segredo `azure_openai` para o Azure, que também carrega o endpoint e a versão da
API. Ela segue a regra de empréstimo — o publicador deve poder vê-la — e nada
procura uma chave no momento da execução. A chave é desselada para abrir uma
chamada e nunca chega ao navegador: o servidor responde à oferta WebRTC e nenhum
segredo de cliente é gerado.
Para desligar uma chamada cujo processo morreu, a varredura de voz a lê por meio de
`OrganizationSecretService.voice_call_key`, um leitor cujo texto em claro vai para o
endpoint de desligamento do provedor e para nenhum outro lugar. Uma linha de
chamada mantém apenas o id da chave, e uma chave excluída deixa o agente incapaz
de receber chamadas até que outra seja escolhida.

**Capacidades.** Uma capacidade declara que precisa de uma credencial de um dado
*tipo* — nunca uma instância. O código diz "preciso de uma chave de API"; o `secret_id` de um vínculo
diz qual. Se o vínculo referencia o serviço para o qual a chave é — o provedor que
ele escolheu, ou o único serviço que a capacidade usa, como LlamaParse — a
publicação recusa uma chave armazenada para outro serviço, já que ela seria enviada
ao provedor errado em cada chamada. Uma chave `custom`, que toda chave armazenada
antes de as finalidades existirem é, é aceita. Veja
[o catálogo de capacidades](reference/capabilities.md#what-a-binding-may-change).

**Conexões MCP.** Tokens bearer e payloads OAuth, selados para a organização
ou para o membro. Veja [MCP](mcp.md#authentication).

<a id="connected-accounts"></a>

**Contas conectadas.** Uma conta Google como a qual uma pasta de
[terminal virtual](reference/capabilities.md#mirage) lê, conectada a partir da
página do Vault. Uma pessoa conecta suas próprias contas, e um agente que monta
"as próprias contas de cada pessoa" as encontra quando aquela pessoa fala com ele.
As contas da organização levam `mcp:manage` para conectar ou desconectar e
`connections:view` para listar, e uma pasta referencia uma por id. O consentimento usa
o segredo `google_oauth_app` da organização e pede Drive, Gmail, Calendar,
Docs, Sheets e Slides de uma vez. O Google permite que uma pessoa retenha qualquer
um deles, e uma pasta que precisa de um retido diz isso. A concessão é uma carga
útil OAuth selada como a de uma conexão MCP, e uma resposta referencia o endereço da
conta e seus escopos concedidos, nunca um token.

**Bots de canal.** Cada credencial na linha, selada para a organização do bot em
uma `key_version` compartilhada: o token do bot, o segredo de assinatura e o token
de aplicativo de um aplicativo Slack, e o segredo compartilhado contra o qual um
webhook de entrada é autenticado —
o `X-Telegram-Bot-Api-Secret-Token` do Telegram, o token de um webhook de saída do
Mattermost, o segredo de aplicativo Meta e o token de verificação de um bot do
WhatsApp, e o App Secret de um bot Feishu ou Lark e, apenas para webhooks, o
Verification Token selado com ele e uma Encrypt Key separada. Veja [Canais](channels.md).

**Gatilhos de eventos.** O segredo contra o qual o webhook de entrada de um gatilho de eventos é verificado -
a chave HMAC do GitHub, ou o segredo de assinatura que um relé de e-mail ou API envia — selado para a organização e armazenado em linha na linha do gatilho com a `key_version` que o selou, a mesma forma que o segredo de assinatura de um bot de canal. Ele nunca é retornado nem registrado em claro; a verificação o dessela, compara em tempo constante, e uma entrega que falha é um 403.
Veja [Conceitos](concepts.md#trigger).

**Fontes de eventos reutilizáveis.** A fonte pode referenciar um segredo do cofre visível para a organização com `credentials.vault_secret_id`. A autenticação de provedor, HMAC e chave de API usa `api_key`; Basic Auth de entrada usa `webhook_credentials`. A fonte resolve o valor ao vivo para cada entrega, por isso a rotação do cofre se aplica sem copiar credenciais para fontes ou definições de fluxo de trabalho. Selecionar a chave exige `secrets:view`; chaves pessoais, de outra organização e incompatíveis são recusadas. `webhook_credentials` não substitui o `http_credential` restrito por origem usado para requisições HTTP de saída.

**Webhooks de fluxo de trabalho.** A chave HMAC com a qual as entregas de um
webhook de fluxo de trabalho são assinadas, gerada pela plataforma, selada para a
organização e armazenada na linha do webhook com sua `key_version`. Ela é mostrada
uma vez, quando é feita ou substituída, e nunca de novo; uma rotação de chave
mestra a reencapsula com o resto. Veja [Fluxos de trabalho](workflows.md#a-webhook-or-a-schedule).

**Embeds.** Um widget `jwt` verifica tokens de visitante contra um segredo de
assinatura HS256 que o backend do cliente detém. Ele é selado para a organização
do agente e registra sua `key_version` como cada outra linha selada, por isso uma
rotação de chave mestra pode `rewrap` ele e o widget continua verificando — onde um
embed que não registrasse sua versão nunca poderia ser aberto após uma rotação.

Uma linha com várias colunas de texto cifrado — as quatro de um bot de canal e a coluna única de um embed — as sela por meio de `vault.seal_fields`, que sela cada campo em uma
versão e devolve aquela versão para armazenar: a única forma de escrever tal linha,
para que "nenhuma coluna de versão" e "redefinir um campo para v1" não possam ser
escritos à mão.

**Serviços de terceiros.** Um pequeno catálogo de serviços para os quais uma
organização pode trazer sua própria chave:

| Serviço | Usado por |
|---|---|
| Tavily | [`web_research`](reference/capabilities.md#web-search) |
| Brave Search | `web_research` |
| Exa | `web_research` |
| Logfire | [Observabilidade](reference/spec.md#observability) por agente — rastros para um projeto próprio |
| LlamaParse | Análise de PDF, cobrada na própria chave da organização |
| Docling Serve (finalidade `docling`) | Análise de documentos em um Docling Serve que a organização hospeda; a chave é opcional, pertence a uma conexão de propriedade da organização e é enviada como `X-Api-Key` |
| ElevenLabs | [`text_to_speech`](reference/capabilities.md#text-to-speech) — fala nas vozes da conta ElevenLabs da organização |
| BytePlus ModelArk | [`video_generation`](reference/capabilities.md#video-generation) — modelos de vídeo Seedance da ByteDance |
| Giky API | [`video_generation`](reference/capabilities.md#video-generation) — modelo de vídeo Wan da Alibaba, cobrado em uma conta Giky API |

## O que nunca acontece { #what-never-happens }

!!! success "Quatro garantias, fixadas por testes e não por convenção"

    Não há texto em claro em uma resposta, em uma linha de log, em uma entrada de
    auditoria, ou em uma especificação exportada — e uma capacidade nunca aprende
    de onde sua credencial veio.

- **Nenhuma resposta de API retorna um texto em claro.** Não há endpoint para isso.
  O serviço responsável pelos segredos da organização tem dois leitores que produzem
  um, e nenhum o entrega a um chamador: o do executor, enquanto constrói um
  agente, e o do catálogo de modelos, que gasta um token bearer em uma requisição
  de saída para um provedor e retorna os nomes de modelos que voltaram. Nada fora
  daquele serviço abre um segredo — a rota de listagem de modelos costumava abrir,
  e esse era o defeito de camadas.
- **Nenhuma linha de log ou entrada de auditoria contém um.** Cada campo que
  carrega segredo é um `SecretStr` do Pydantic, por isso as dataclasses que
  carregam credenciais se mascaram em um repr — que é a forma como uma chave em
  texto em claro geralmente escapa.
- **Nenhuma especificação carrega um.** Uma especificação de agente exportada
  referencia segredos por id. É isso que a torna segura para confirmar no
  repositório git de um cliente.
- **Uma capacidade nunca aprende de onde sua credencial veio**, e o modelo nunca
  a vê.

Essas quatro são fixadas por testes, não por convenção.

Uma credencial que alguém digita ou cola em um chat não é um segredo do cofre. Sem
uma barreira de proteção (guardrail), ela é armazenada com a conversa e enviada ao
modelo como foi digitada. Com o `redact_secrets_in` da capacidade de
[barreiras de proteção](reference/capabilities.md#guardrails) ligado, ela chega
ao modelo e a conversa armazenada como um marcador. Uma credencial de que um agente
precisa pertence ao cofre ou a uma conexão.

## Acesso { #access }

| Permissão | Concede |
|---|---|
| `secrets:view` | Ver que um segredo existe, seu tipo, seu rótulo |
| `secrets:create` | Armazenar um novo segredo |
| `secrets:edit` | Rotacionar, excluir |
| `mcp:manage` | Conexões MCP da organização e suas credenciais |
| `connections:manage` | Credenciais de toda a organização: integrações de fonte de sincronização e hosts sandbox |
| `models:manage` | Perfis de modelo: seu provedor, endpoint e chave |

Os escopos diferem por papel — um Owner (proprietário) edita qualquer segredo na
organização, um Member (membro) edita apenas os seus próprios. Um segredo também
pode ser compartilhado com um membro ou agente específico com uma concessão de
recurso, que amplia o acesso àquela única linha sem promover ninguém. Veja
[Permissões](permissions.md).

Rotacionar uma credencial do cofre usada por um perfil de modelo com preços
personalizados também exige `budgets:manage`.

## Operações { #operations }

A chave mestra é `VAULT_MASTER_KEY`. Ela recorre a `SECRET_KEY` para que um
checkout novo execute sem configuração extra, e a configuração recusa uma chave não
definida em qualquer lugar exceto `local`/`development` — staging é uma
implantação de primeira classe e rotineiramente detém chaves reais de provedor,
por isso recebe a mesma recusa que a produção recebe.

!!! danger "Perder cada chave configurada significa que cada credencial armazenada foi perdida"

    Não há caminho de recuperação e nenhuma cópia em custódia: cada segredo tem de
    ser inserido de novo à mão. Faça backup da chave em algum lugar onde o backup
    do banco de dados não esteja.

Rotacionar é uma operação em etapas, e `VAULT_MASTER_KEYS` é a forma em etapas: um
mapa JSON de cada versão ainda em uso. A versão mais alta sela novos segredos; as
mais antigas mantêm linhas existentes legíveis até serem reencapsuladas.
`key_version` em cada linha selada registra qual versão a encapsulou, e pedir uma
versão sem chave configurada falha informando a entrada ausente em vez de como um
erro genérico de descriptografia.

```bash
# 1. Configure both keys — the old one as the version that sealed today's rows,
#    the new one above it — and unset the single VAULT_MASTER_KEY.
#    VAULT_MASTER_KEYS={"1": "<old>", "2": "<new>"}
# 2. Prove every stored envelope opens before anything moves:
uv run agenticos cmd vault-rotate --dry-run
# 3. Re-wrap every sealed row to the new version:
uv run agenticos cmd vault-rotate
# 4. Once it reports zero failures, drop version 1 from VAULT_MASTER_KEYS.
```

!!! warning "Não descarte a chave antiga até que `vault-rotate` relate zero falhas"

    Uma linha que falha é nomeada e deixada como estava, e o comando sai com código
    diferente de zero — descartar a versão 1 em uma rotação parcial torna aquelas
    linhas ilegíveis.

`vault-rotate` percorre cada tabela que detém envelopes e move os textos cifrados
de cada linha junto com sua coluna de versão, ou não move nada. Uma linha que não
detém envelope, mas informa uma versão — uma conexão cujas credenciais foram limpas
— tem essa afirmação movida para a versão atual também, para que o próximo segredo
selado nela caia em uma chave que ainda existe. Apenas a chave de dados encapsulada
é resselada — os payloads ficam intocados, que é o que torna a rotação barata.

```bash
uv run agenticos cmd doctor    # says whether a dedicated key or the SECRET_KEY fallback seals the vault
```

`make platform-bootstrap BOOTSTRAP_API_KEY=sk-...` armazena a primeira chave de
provedor para você. Veja [Configuração](configuration.md) para o ambiente, e a
[lista de verificação de produção](configuration.md#production-checklist) antes de
entrar em produção com um padrão gerado.

## Resumo { #recap }

- **Um módulo**, `app/core/vault.py`. Não há segundo mecanismo, e adicionar um é o
  defeito que duas migrações removeram.
- Um segredo é selado com sua própria chave de dados, encapsulada por uma chave
  derivada da chave mestra **e do escopo proprietário** — por isso um texto cifrado
  não pode ser transferido entre proprietários.
- Um segredo tem um **tipo**, porque `aws_credentials` é quatro campos e um deles
  não é secreto.
- Quatro garantias, fixadas por testes: nenhum texto em claro em uma resposta, um
  log, uma entrada de auditoria ou uma especificação exportada.
- A rotação é **em etapas** — configure ambas as versões, `vault-rotate --dry-run`,
  rotacione, depois descarte a chave antiga uma vez que ele relate zero falhas.


O consentimento de fonte A2A externa também vincula a geração de autorização da credencial do cofre referenciada. Substituir seu valor invalida uma revisão permanente, mesmo quando o ID do segredo permanece o mesmo. Renomeá-la e a manutenção da chave de criptografia do cofre preservam aquela geração. Revisões A2A existentes exigem nova revisão após esta atualização.

## OAuth do Copilot { #copilot-oauth-storage }

Tokens de acesso OAuth pessoais do Copilot usam o armazenamento existente de credenciais de modelo selado para o usuário; nenhum recurso alternativo de chave da organização ocorre. O estado de autorização de dispositivo é vinculado a proprietário/tenant/agente e expira no Redis; tokens nunca chegam a respostas de API ou detalhes de auditoria. Novos logins, substituição de chave e desconexão avançam uma geração no banco de dados na mesma transação. Esses metadados sobrevivem à exclusão da chave para recusar concessões pendentes mais antigas, são incluídos na exportação de dados pessoais do proprietário sem o valor da geração, e são removidos com a exclusão do vínculo ou do usuário. Desconectar remove a credencial local; revogue o aplicativo OAuth separadamente no GitHub.

Antes de cada requisição ao modelo, credenciais pessoais do Copilot são verificadas contra a revisão de conexão armazenada. Desconectar ou substituir a conexão interrompe requisições subsequentes em uma execução ativa; uma requisição já enviada não pode ser retirada.


## Armazenamento de cliente OAuth MCP { #mcp-oauth-client-storage }

O tipo `mcp_oauth_client` sela uma URL de servidor, ID de cliente público e segredo de cliente opcional juntos. Selecione a finalidade `custom` ao adicioná-lo no Vault. Apenas instâncias visíveis para a organização participam do login MCP automático. O banco de dados mantém uma identidade de servidor normalizada para correspondência única; ele nunca armazena o segredo de cliente em texto em claro. Tornar um cliente privado visível para a organização é recusado se outro cliente já ocupar o espaço daquele servidor.

Concessões OAuth pessoais registram a organização de origem, o ID do segredo e a geração de autorização dentro de seu próprio payload selado. Rotação, exclusão ou perda de visibilidade para a organização da origem invalida essas concessões. Veja [clientes OAuth MCP compartilhados](mcp.md#shared-mcp-oauth-clients) para o comportamento de conexão.

Chaves privadas de perfil de navegador gerenciado usam `VaultScope.user`, inclusive sua organização, conexão e identidade lógica de perfil dentro do envelope criptografado. Elas não são segredos da organização e nunca entram em uma especificação, resposta de API ou payload de auditoria. A rotação do cofre cobre recibos de limpeza de órfãos bem como perfis ao vivo. O arquivo criptografado do navegador permanece no armazenamento do sandboxd; [sono e apagamento do navegador](sandbox.md#state-after-browser-and-desktop-sleep) descrevem sua vida útil.

A credencial sandbox de implantação armazenada automaticamente tem um nome reservado do cofre. Criação, renomeação e rotação manual comuns do cofre não podem reivindicar nem alterar aquela identidade; a configuração da implantação a rotaciona por meio de seu caminho confiável. Ela é aceita apenas para as URLs locais conhecidas do sandboxd desta implantação, inclusive na verificação e na resolução em runtime. Um host remoto exige uma entrada separada do cofre explicitamente selecionada, mesmo quando um operador configura intencionalmente valores de token iguais. Remover a credencial de uma conexão permanece possível e desabilita seu uso. Entradas mais antigas renomeadas antes dessa proteção não têm proveniência imutável e não podem ser classificadas retrospectivamente como credenciais automáticas.
