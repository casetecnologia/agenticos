---
source_sha: "c1f451db1dd9"
---

# Integrações integradas { #built-in-integrations }

Contas pessoais são conectadas em **Controles de chat → Preferências → Suas contas** sob `/chat`, ou **Integrações** (`/mcp-servers`), onde serviços integrados aparecem primeiro. Contas de organização são conectadas em **Cofre → Conectar conta**. Você pode conectar várias contas para o mesmo provedor. Cada produto Google, Microsoft ou Slack é uma capacidade separada na **Caixa de ferramentas** de um agente. Essas integrações usam APIs de provedor diretamente; servidores MCP de fornecedores, a prévia do Google Workspace MCP e uma licença Microsoft Copilot não são necessários.

Você também pode conectar sua própria conta diretamente das configurações do produto na **Caixa de ferramentas** de um agente.


## Continuar com AgenticOS { #continue-with-agenticos }

A opção compartilhada **Continuar com AgenticOS** pode ser selecionada durante a configuração da conta para ver como obter acesso. O consentimento do provedor exige o código de acesso Bridge de sua implantação. Para solicitar um código de acesso, envie e-mail para **kacper.wlodarczyk@vstorm.co** com sua organização, URL pública exata do AgenticOS, provedores pretendidos e contato de incidente. A Vstorm revisa solicitações individualmente; o acesso não é automático. Depois da aprovação, configure no backend `OAUTH_BRIDGE_URL=https://bridge-agenticos.testapp.ovh` e a `OAUTH_BRIDGE_ACCESS_KEY` emitida. Mantenha a chave em configuração de segredo do lado do servidor, nunca em variáveis de frontend, uma especificação (spec) de agente ou controle de código-fonte. O consentimento é habilitado apenas quando a chave, o destino e o provedor são aceitos. **Usar suas próprias credenciais** permanece disponível sem aprovação da Vstorm ou uma chave bridge.

Apenas a troca de código OAuth e a renovação passam pela bridge. Tokens são selados no cofre vinculado ao proprietário desta implantação; dados de negócio vão diretamente para Google, Microsoft ou Slack. A bridge mantém suas credenciais de aplicativo e uma chave de criptografia em configuração do servidor, sem banco de dados de tokens de usuário. Seus tickets de entrega criptografados e com expiração exigem PKCE; a renovação exige um recibo vinculado ao token e ao aplicativo OAuth. O operador da bridge é uma parte confiável porque tokens existem transitoriamente em sua memória. Políticas de verificação, distribuição e consentimento de tenant do provedor ainda se aplicam.

**Google:** O uso externo de escopos sensíveis ou restritos exige verificação do Google, a menos que uma exceção se aplique. Gmail e Drive podem solicitar escopos restritos. Se seu aplicativo acessa dados restritos de ou por um servidor de terceiros, o Google exige uma avaliação de segurança anual (CASA). Veja [requisitos de verificação do Google](https://developers.google.com/identity/protocols/oauth2/production-readiness/restricted-scope-verification).

**Slack:** O aplicativo compartilhado está disponível para testes internos aprovados. A distribuição comercial exige autorização do Slack. Para novas instalações afetadas fora do Slack Marketplace, o Slack limita leituras de histórico e threads a uma requisição por minuto e 15 itens por requisição. O Slack também limita exportações em massa de terceiros. Revise os [termos da API do Slack](https://slack.com/terms/api) e os [limites de taxa do Slack](https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps/) antes de habilitar sincronização de conhecimento ou consulta periódica em workspaces (espaços de trabalho) externos.

A bridge suporta capacidades nativas de produto e contas pessoais/de organização, incluindo várias contas de uma vez. Montagens Mirage que exigem o segredo de cliente do aplicativo OAuth continuam a usar suas próprias credenciais. Reconectar preserva a fonte original da credencial. Alterar a origem configurada do broker exige reconectar contas gerenciadas; tokens nunca são encaminhados para um broker diferente.

O acesso à bridge é gerenciado exclusivamente pela CLI do operador. Chaves são vinculadas a uma origem exata de implantação, provedores aprovados e uma expiração; seus hashes e metadados de inscrição/contato são armazenados separadamente dos tokens de usuário.

A revogação bloqueia inícios, callbacks, trocas de token e renovações subsequentes, mas não pode retrair tokens de acesso do provedor já emitidos ou parar uma operação do provedor em andamento. Revogue também a concessão do provedor depois de um comprometimento suspeito. Uma chave de substituição exige reconectar contas gerenciadas. Operadores de bridge auto-hospedada emitem suas próprias chaves de implantação. Revise a política de privacidade da bridge, os termos e as políticas de sua implantação antes de conectar; a bridge é uma parte confiável porque trata tokens em memória.

Ao exportar um pacote de agente, vínculos de conta de organização se tornam referências. Selecione uma conta de organização existente para o mesmo provedor ao importar; o pacote não carrega credenciais OAuth.

## Configurar uma conta { #set-up-an-account }

Ao usar suas próprias credenciais, um administrador primeiro abre **Cofre → Integrações**, configura o aplicativo do provedor e salva um cliente OAuth visível à organização. Esta configuração mostra a URL exata de callback, o console do provedor e as permissões. “Cliente OAuth salvo” apenas confirma um cliente armazenado; o provedor ainda pode exigir consentimento ou aprovação do aplicativo. Clientes ausentes ou múltiplos bloqueiam o consentimento da conta com orientação ao administrador. Membros então escolhem aplicativos e entram a partir do chat ou de seu perfil, sem configurar o console do provedor. Acesso de leitura é o padrão; permissões de escrita são opcionais.

Em **Conectar uma conta**, escolha um serviço específico como Gmail, Google Calendar, e-mail do Outlook ou Excel. Os serviços do Google e da Microsoft têm, cada um, sua própria entrada e logotipo. O formulário de consentimento pré-seleciona apenas esse serviço; você pode adicionar outros serviços antes de entrar. Escolher um serviço não concede acesso até você aprovar a tela de consentimento do provedor.

Google: crie um projeto Cloud, habilite as APIs listadas (o assistente fornece um comando `gcloud services enable`), configure a tela de consentimento e crie um cliente OAuth **Aplicativo web**. Copie o callback exatamente e armazene `google_oauth_app`. Escolha Interno apenas para uma organização Workspace que detém o projeto. Aplicativos externos em Teste podem emitir tokens de renovação que expiram depois de sete dias. Uma integração de API normal não precisa de um cliente de agente com IA ou das APIs MCP hospedadas.

Microsoft: registre um aplicativo Entra, escolha os tipos de conta suportados e o tenant, adicione o redirecionamento Web exato mostrado na configuração e as permissões delegadas do Graph exibidas, e salve `microsoft_oauth_app`. Contas de trabalho ou escola e pessoais podem usar as operações que o Graph suporta para esse tipo de conta. Teams e livre/ocupado do Outlook Calendar exigem uma conta de trabalho ou escola.

Selecionar Teams solicita `ChannelMessage.Read.All` para leituras de canal. Um administrador de tenant deve conceder essa permissão, incluindo para o aplicativo Bridge compartilhado. A política do tenant também pode exigir aprovação para outras permissões delegadas. Veja a [referência de permissões do Microsoft Graph](https://learn.microsoft.com/en-us/graph/permissions-reference#channelmessagereadall).

O consentimento de arquivo e Word no assistente de conta solicita acesso aos próprios arquivos do usuário conectado. O acesso a bibliotecas compartilhadas pode exigir permissões delegadas de arquivo mais amplas, que o assistente não solicita. Para sincronização do SharePoint restrita a um site, use um aplicativo Entra com `Sites.Selected` e uma concessão explícita de site. Com essa permissão, use listagem de pastas ou IDs de item conhecidos para ferramentas, porque a busca de drive do Graph exige uma permissão mais ampla. [Escopos do OneDrive](https://learn.microsoft.com/en-us/onedrive/developer/rest-api/concepts/permissions_reference) · [Busca de drive do Graph](https://learn.microsoft.com/en-us/graph/api/driveitem-search?view=graph-rest-1.0#permissions)

Leituras de planilha do Excel exigem `Files.ReadWrite` delegado no Microsoft Graph. Uma conta conectada em modo somente leitura pode listar planilhas, e o AgenticOS bloqueia anexar linhas. [Permissões de planilha do Excel](https://learn.microsoft.com/en-us/graph/api/worksheet-list?view=graph-rest-1.0#permissions)

Slack: o botão do console do provedor abre um manifesto com o redirecionamento desta implantação e os escopos de usuário suportados. Revise os escopos antes de registrar o aplicativo; o consentimento de cada conta ainda solicita apenas seu acesso de leitura/escrita selecionado. Salve `slack_oauth_app`. Um aplicativo de bot de canal existente pode ser reutilizado adicionando o redirecionamento e escopos de usuário. Limites de aplicativo do workspace e aprovação do administrador ainda se aplicam. O toggle **Agentes → Servidor MCP** é necessário apenas para o servidor MCP hospedado do Slack.

## Alternativas ao OAuth { #alternatives-to-oauth }

Escolher uma identidade de aplicativo exige acesso de edição a sua credencial do cofre, incluindo para contas pessoais. Ver uma credencial compartilhada não autoriza personificação. Contas pessoais verificam novamente esse acesso de edição antes de cada troca de token.

O Google suporta um `gcp_service_account` do cofre, com uma identidade para delegação em todo o domínio Workspace. O administrador do Workspace deve autorizar os escopos exibidos. Uma conta de serviço simples acessa apenas recursos compartilhados com ela; ela não se torna uma conta pessoal do Gmail.

A Microsoft suporta um segredo de cliente `entra_app` do cofre e permissões de aplicativo com consentimento do administrador. Configure a caixa de correio de destino para e-mail/calendário; o Teams exige o ID de objeto de diretório dessa identidade para que menções possam ser correspondidas sem permissão de leitura de todo o diretório. APIs de pasta de trabalho do Excel exigem OAuth delegado. Permissões de aplicativo do Graph não suportam postagem normal no Teams; use OAuth delegado para essa operação. Escopos de aplicativo diferem de escopos delegados e o assistente exibe a lista apropriada.

Contas de aplicativo Microsoft registram apenas papéis do Graph retornados pelo tenant, limitados aos produtos selecionados. Selecionar somente leitura também bloqueia escritas localmente, mesmo se o Entra concedeu um papel mais amplo. Cada renovação verifica que os papéis registrados permanecem concedidos; reconecte depois de alterar o consentimento.

Esta configuração exige uma reivindicação legível de papel do Graph no token retornado pelo endpoint fixo de token da Microsoft. Tokens de aplicativo opacos ou criptografados são recusados com uma alternativa OAuth delegada; o AgenticOS não solicita permissões de todo o diretório para inspecionar o consentimento. Essa reivindicação é metadado de configuração, não autenticação de um usuário da plataforma; o Microsoft Graph valida o token bearer.

O Slack aceita tokens de usuário `xoxp-` existentes ou tokens de bot `xoxb-`. Um bot pode postar como o aplicativo, mas não pode usar APIs de busca apenas para usuário. Escopos realmente concedidos são verificados antes de cada operação. Tokens e chaves de conta de serviço são selados no cofre, nunca armazenados em uma spec de agente.

Antes de salvar um gatilho, vigilância ou fonte de conhecimento do Slack, o AgenticOS verifica o acesso ao histórico para cada conversa selecionada. Isso verifica o escopo correspondente de canal público/privado ou mensagem direta/de grupo e o vínculo, sem solicitar permissões extras de diretório. Conversas ilegíveis são recusadas na configuração.

**IMAP** é uma conexão de e-mail separada somente leitura usando um host, porta TLS verificada, nome de usuário, senha de aplicativo e pasta fixa. O operador deve permitir o host exato em `MIRAGE_ALLOWED_HOSTS`. Ele reutiliza o cliente de e-mail Mirage instalado. IMAP de autenticação básica do Microsoft 365 não é uma alternativa ao OAuth da Microsoft aqui.

## Escolha o que um agente pode fazer { #choose-what-an-agent-can-do }

Produtos Google: Gmail (buscar/ler, rótulos, rascunhar/enviar), Calendar (eventos e livre/ocupado), Drive (buscar, metadados, ler/enviar/copiar), Docs, Sheets e Slides (ler/criar/atualizar). Sheets inclui leituras de intervalo, anexação e atualizações de célula.

Para threads longas, chame `gmail_read_thread` com `format=metadata`, `metadataHeaders=From,Subject` e `fields=messages(id,payload/headers)` em `query`. Depois chame `gmail_read_message` para um ID. Ambas as leituras suportam `minimal`, `metadata` e `full` (padrão). Use nomes de cabeçalho separados por vírgula apenas com `metadata`.

Produtos Microsoft: e-mail do Outlook, Calendar, arquivos OneDrive/SharePoint, documentos Excel e Word, e chats/canais do Teams. O Slack oferece busca, minhas menções, histórico/threads, canais/usuários, consulta, postagem/respostas, DMs e reações. O IMAP oferece busca e leituras de mensagem sem marcá-las como vistas.

Um calendário Google ou Outlook conectado pode mostrar você como **Em uma reunião** ([Quem pode ser contatado](console.md#presence)). Depois que você optar, o AgenticOS verifica as próximas oito horas de dados livre/ocupado cerca de a cada cinco minutos e armazena apenas quando a reunião atual termina. O Outlook exige uma conta de trabalho ou escola. O compartilhamento de reuniões está desligado por padrão. Ligue **Mostrar reuniões do meu calendário** sob **Status** para habilitá-lo para todas as suas organizações. Apenas colegas na organização onde você conectou o calendário podem ver seus horários ocupados.

Escolha **pessoal** para usar as contas da pessoa que fala com o agente. A capacidade não pergunta a seu autor nomes de conta de usuário. Filtros de nome existentes em specs salvas permanecem visíveis e podem ser explicitamente removidos. Ferramentas pessoais exigem uma conversa privada que ninguém mais lê e vínculo atual com a organização: uma sala, um chat de projeto, um chat compartilhado para edição, uma resposta a um comentário de registro e um agente preenchendo uma coluna de tabela nunca as acessam; o agente nunca toma emprestada a conta de outro membro ou de seu publicador.

Escolha **organização** e selecione as contas que o agente pode usar. Specs existentes com um `connection_id` permanecem válidas; `connection_ids` admite várias contas. A publicação verifica cada conta selecionada e suas operações habilitadas. Cada operação verifica novamente o acesso atual do autor do vínculo.

O modelo recebe nomes e rótulos de conta antes de responder, como informação em vez de instruções, porque membros os escolhem ([autoridade de instrução](security.md#instruction-authority)). Ele seleciona uma conta com o argumento `account_name` da ferramenta e pode usar várias contas em uma solicitação. Se a solicitação não identifica uma conta, ele pergunta antes de acessar dados. Acesso ausente é explicado com direções para Configurações de chat ou Cofre. Operações de fluxo de trabalho também aceitam `account_name` em sua entrada quando várias contas estão configuradas. Adicionar ou reautorizar uma conta exige revisar as fontes de uma rotina antes que essa rotina possa usá-la.

Cada escrita exige aprovação humana em execuções de agente, mesmo se um override por ferramenta solicitar o contrário. Desabilite ferramentas individualmente para removê-las. Fluxos de trabalho expõem as mesmas operações como nós `integration.<product>.<operation>`, com as mesmas verificações de conta e transporte. Escritas não são repetidas automaticamente; coloque um nó de aprovação antes de escritas que precisam de revisão humana em um fluxo de trabalho.

Nós de arquivo aceitam conteúdo base64, nunca um caminho local do servidor. Escritas Word aceitam um título e parágrafos e criam um `.docx`. Uploads/downloads são limitados a 20 MB, JSON a 2 MB e texto extraído a 100.000 caracteres. Uma escrita com falha pode já ter chegado ao provedor: inspecione o resultado remoto antes de tentar novamente.

A escolha somente leitura é um teto local para contas OAuth, de aplicativo e de token Slack colado. Escopos de escrita do provedor previamente concedidos não a substituem, incluindo consentimento incremental do Google. Reconecte e habilite explicitamente escritas para alterar essa escolha.

Publicar um vínculo de organização verifica os escopos de cada ferramenta habilitada. Com uma conta somente leitura, desabilite ferramentas de escrita antes de publicar ou reconecte com permissões de escrita.

## Conhecimento, gatilhos e vigilâncias { #knowledge-triggers-and-watches }

Fontes Drive e SharePoint podem selecionar a mesma conexão de organização em vez de uma credencial separada. O OneDrive usa o conector SharePoint com o drive/pasta selecionado. A sincronização Slack indexa apenas canais selecionados e suas threads. A conta é revalidada a cada sincronização; contas privadas de membros não são silenciosamente gastas por uma fonte de conhecimento compartilhada.

Leitores conectados Drive, SharePoint e Slack readquirem o token de conta autorizado antes de cada requisição ao provedor, de modo que uma sincronização longa pode renovar credenciais OAuth sem reter segredos de renovação em configuração de conector. Revogar a concessão da conta de entrada também para a consulta periódica de gatilho nativo antes de abrir o token. Gatilhos de arquivo de aplicativo Microsoft identificam edições pela identidade configurada e pelo ID do aplicativo; seu filtro padrão de própria mudança suprime essas edições.

Gatilhos de rotina reutilizam a fila transacional existente, deduplicação e política de fonte aprovada. Filtros Gmail/Outlook, antecedências de calendário e mudanças de arquivo funcionam em contas nativas. O Slack adiciona mensagens de canal, menções e DMs; o Teams adiciona mensagens e menções; o IMAP adiciona novo e-mail. O Sheets rastreia **linhas anexadas** em uma planilha e folha selecionadas, estabelecendo como referência inicial a última linha preenchida entre as colunas A:ZZ; inserção/exclusão de linha e edições em linhas existentes não são eventos de anexação.

Uma vigilância seleciona uma conexão pessoal e produto, com apenas uma ferramenta fixa de mudança somente leitura. Habilite esse produto no agente primeiro. Conversas Slack e chats delegados do Teams devem ser selecionados na capacidade. Canais do Teams usam `channel/team-id/channel-id`; um feed do Teams apenas de aplicativo sem conversas lê todos os chats de sua identidade configurada.

Cada vigilância tem um cursor durável independente; ele avança apenas depois de uma verificação consumida bem-sucedida. Cursores novos/redefinidos estabelecem uma referência inicial silenciosa em vez de reproduzir histórico. O Gmail usa IDs de histórico, Outlook e calendários usam cursores do provedor, o Slack usa uma data/hora por conversa e o IMAP usa UIDVALIDITY/UID. Chats delegados do Teams usam `lastModifiedDateTime`; feeds de canal e aplicativo usam delta do Graph. Estreite uma fonte se uma leitura limitada informar backlog demais.

Reconecte a partir da linha da conta afetada para substituir as credenciais na conta existente. O ID da conta e o nome estável permanecem, preservando referências de agente, fonte e gatilho; sua geração de autorização muda e rotinas existentes precisam de uma revisão de fonte. Use o mesmo método de autenticação. Erros de consulta periódica aparecem na conta e limpam depois de uma consulta bem-sucedida. Uma planilha inacessível mantém seu próprio cursor enquanto planilhas saudáveis continuam. Feeds de mudança do Slack excluem mensagens enviadas pelo usuário ou bot conectado para evitar loops de resposta.

Veja [capacidades](reference/capabilities.md), [gatilhos](triggers.md), [governança e vigilâncias](governance.md#proactive-work) e [MCP](mcp.md) para seus controles existentes.

Defina um rótulo como Trabalho ao conectar; use o mesmo rótulo para a conta correspondente de cada pessoa.

Gatilhos nativos criados pela API exigem `connection_id`. Edições de filtro verificam novamente a conta, permissões e seleção de conversa. Cada seleção distinta de conversa Slack/Teams mantém seu próprio cursor e apenas alimenta seus gatilhos associados; uma seleção pode conter até 20 conversas.

Com contas delegadas do Teams, a consulta periódica pula mensagens do usuário conectado. A resposta de um agente, portanto, não dispara a mesma rotina novamente.

## Conectar sem um navegador { #connect-without-a-browser }

IMAP e Odoo podem ser conectados pela API HTTP. Copie o [payload IMAP](assets/setup/imap-account.example.json) ou [payload Odoo](assets/setup/odoo-account.example.json) e o [modelo de autenticação curl](assets/setup/agenticos-auth.example.conf) fora do repositório. Substitua cada valor de exemplo pela conta de teste autorizada e um [token de acesso AgenticOS](api.md). Restrinja ambos os arquivos locais ao operador (`chmod 600 account.json auth.conf`); nunca faça commit de credenciais preenchidas. Os modelos não contêm credenciais funcionais.

Permita o host IMAP exato em `MIRAGE_ALLOWED_HOSTS` do backend, ou o host Odoo em `ODOO_ALLOWED_HOSTS`, preservando entradas existentes. O IMAP usa TLS verificado; o Odoo exige HTTPS e JSON-2 da versão 19+. Execute a requisição contra sua implantação AgenticOS:

```bash
curl --fail-with-body --config auth.conf --json @account.json \
  https://agenticos.example.com/api/v1/me/connected-accounts/imap
```

Para Odoo, altere o caminho final para `/odoo`; o modelo mantém o acesso de escrita desligado. Para uma conta de organização, use `/api/v1/connected-accounts/imap` ou `/odoo` em vez disso; o chamador precisa de `mcp:manage`. O sucesso retorna o ID da conexão, não suas credenciais. Reconecte a conta existente adicionando `connection_id` ao payload. Um nome de host recusado ou credencial inválida deve ser reparado antes que a conta seja utilizável. Modelos e testes locais não estabelecem uma conexão ao vivo.

### Configurar rotinas consultadas periodicamente a partir do terminal { #configure-polled-routines-from-the-terminal }

Para uma conta já conectada, `integration-trigger-setup --list` lista as predefinições nativas de consulta periódica do catálogo da plataforma sem acesso à rede. `--accounts` lê IDs de conta acessíveis, propriedade e status de reconexão/consulta periódica de sua própria instância; ele não contata Google, Microsoft ou outro provedor. Use seu token pessoal de acesso AgenticOS, inserido no prompt oculto ou lido com `--access-token-file`. A listagem de contas exige `agents:view`; a criação verifica o acesso ao agente e conta selecionados pela API existente.

```bash
uv run agenticos cmd integration-trigger-setup --list
uv run agenticos cmd integration-trigger-setup --accounts --portal google \
  --base-url https://agenticos.example.com --org ORGANIZATION_UUID
uv run agenticos cmd integration-trigger-setup \
  --portal google --preset inbox_only --agent AGENT_UUID \
  --connection CONNECTION_UUID --prompt-file prompt.txt
```

O último comando apenas imprime uma requisição JSON localmente, incluindo o prompt; ele não cria ou executa uma rotina. Substitua os marcadores UUID e forneça um arquivo de instruções UTF-8. O opcional `--filter-file filters.json` fornece um objeto JSON de overrides de predefinição. A preparação offline valida o formato da solicitação, não a disponibilidade da conta ou a semântica de filtro específica da fonte. Por exemplo, Sheets exige seu filtro de planilha; Slack e Teams exigem seleção de conversa onde aplicável. O servidor valida esses campos na criação.

Adicione `--apply --base-url https://agenticos.example.com --org ORGANIZATION_UUID` para criar a rotina **pausada**, com revisão de fonte exigida antes da ativação. A criação usa uma única requisição autenticada sem nova tentativa automática ou execução de agente. Se o resultado for incerto, inspecione rotinas existentes antes de repeti-la. A consulta periódica usa workers existentes e cursores duráveis; este comando não cria nenhum tópico Pub/Sub, webhook de provedor ou assinatura push com expiração, e não altera a frequência de consulta periódica. Uma conexão OAuth ausente ainda exige consentimento; o comando de terminal não o contorna.

## Odoo { #odoo }

Conecte Odoo 19+ por JSON-2 com a origem HTTPS, nome do banco de dados e chave de API de um usuário de negócio. O operador deve listar o host exato em `ODOO_ALLOWED_HOSTS`; caminhos, redirecionamentos e portas personalizadas são recusados. O Odoo Online exige um plano Custom para acesso externo à API. Instale os módulos de negócio que você pretende usar e restrinja as ACLs e regras de registro do usuário no Odoo. Chaves expiram: rotacione-as e reconecte a conta. O acesso de escrita é opcional e cada escrita de agente ainda precisa de aprovação.

Capacidades da caixa de ferramentas cobrem Contatos, CRM, Vendas, Faturamento, Inventário e Projetos. Cada uma expõe inspeção de campo, busca/leitura de registro limitada e ferramentas explícitas de criação/atualização onde suportado. Níveis de estoque são somente leitura; use transferências e movimentos de estoque para operações de inventário. Ferramentas e nós de fluxo de trabalho usam a mesma conta e adaptador JSON-2. Modelos arbitrários, métodos e contexto fornecido pelo usuário não são aceitos.

Vigilâncias e gatilhos de rotina leem registros criados/modificados em sua área de negócio selecionada. Cada modelo tem um cursor `(write_date, id)` independente; a primeira verificação estabelece uma referência inicial silenciosa. Verificações subsequentes consomem no máximo 100 registros por modelo e mantêm o backlog restante. Exclusões não são eventos. Carimbos de data/hora do Odoo têm precisão de segundo, de modo que atualizações repetidas no mesmo registro dentro de um segundo podem coalescer. A sincronização de conhecimento indexa apenas campos explicitamente selecionados por uma conta de organização; listagens limitadas nunca removem documentos não vistos.

Confirmação de vendas do Odoo, postagem de fatura e confirmação/reserva/validação de transferência têm ferramentas dedicadas com trava de aprovação. Use essas ações de negócio em vez de escrever um campo de estado. Ações podem retornar um assistente que precisa de conclusão no Odoo; leia o registro depois antes de informar sucesso. Crie faturas com um `move_type` explícito (cliente, fornecedor, reembolso ou recibo). Campos escalares e IDs de relação link/set/clear são suportados. Crie ou atualize registros relacionados com suas próprias ferramentas; mutações ORM aninhadas e valores de campo de objeto JSON são recusados.

O cursor do Odoo também mantém um snapshot deduplicado de seu limite de data/hora, de modo que uma atualização posterior em um registro de ID menor é lida novamente. Impressões digitais cobrem o ID retornado, nome de exibição e data de escrita. Instantâneos são limitados a 2.000 registros por modelo/data/hora; divida atualizações em massa se este limite for excedido.

## Exchange Online { #exchange-online }

E-mail do Outlook e Outlook Calendar se conectam ao Microsoft Exchange Online pelo Microsoft Graph. Use o assistente Microsoft com OAuth delegado, ou uma conta de aplicativo Entra com permissões de aplicativo consentidas pelo administrador e a caixa de correio de destino. Nenhuma senha IMAP separada ou licença Work IQ é necessária. Este caminho mira o Exchange Online; ele não adiciona suporte a Exchange local ou EWS.
