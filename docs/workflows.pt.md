---
source_sha: "f4436d9115c8"
---

# Fluxos de trabalho (workflows) { #workflows }

Escolha o ícone de um fluxo de trabalho ao lado de seu nome no editor. O mesmo bloco neutro aparece no catálogo. Uma marca selecionada sobrevive à recarga; **Use default icon** (usar ícone padrão) a redefine. Isso altera metadados de apresentação, não a revisão do rascunho nem o grafo publicado.

Um **fluxo de trabalho** encadeia etapas em uma automação que seus agentes realizam: ler uma
[tabela](virtual-tables.md), chamar um agente, ramificar no resultado, repetir sobre uma
lista. Você o constrói em uma tela, liga as etapas juntas e o publica como uma
versão imutável — a mesma forma que um [agente](concepts.md) tem, um rascunho que você edita
e uma versão publicada que executa.

Esta página é o editor visual: a lista, a tela e o seletor de etapas, como um nó é configurado, salvamento automático e publicação, e os caminhos de teclado por tudo isso.
O editor vive sob **Workflows** (fluxos de trabalho) no console. A página de **lista** de Workflows
carrega um **"?"** que repete um passo a passo daquela lista; o próprio editor não tem
passo a passo.

## Criar e duplicar um fluxo de trabalho { #creating-and-duplicating-a-workflow }

**New workflow** (novo fluxo de trabalho) pede um nome e quem pode usá-lo, usando o mesmo seletor de público da criação de agente: todos, apenas você, ou pessoas e departamentos selecionados. Escolha seu gatilho inicial, opcionalmente adicione uma descrição e tags, depois pressione **Criar**. Selecionar um gatilho nunca cria um fluxo de trabalho por si. **Workflow templates** (modelos de fluxo de trabalho), no menu **Mais ações** da página com **Importar** e **Execuções**, é uma galeria de categorias separada; escolher um modelo abre este formulário com seu nome e descrição pré-preenchidos. Uma lista vazia oferece **Start from a template** (começar a partir de um modelo) ao lado de **New workflow**.

Para alterar quem pode acessar um fluxo de trabalho existente, abra-o e escolha **Mais → Configurações → Access**. Sob **General access** (acesso geral), escolha **Only people with access** (apenas pessoas com acesso) ou **Everyone in the organization** (todos na organização). Se você pode editar o fluxo de trabalho, você também pode adicionar ou remover concessões (grants) para pessoas e grupos aqui. Alternar para privado mantém concessões explícitas. Pessoas cujo papel tem acesso apenas a fluxos de trabalho compartilhados podem perder acesso; papéis que têm acesso a todos os fluxos de trabalho o retêm. O compartilhamento também controla o acesso a execuções passadas; ele não pausa agendamentos nem desativa webhooks.

O catálogo mantém seus cartões e pesquisa dentro de um painel. **Filters** (filtros) revela status, tags e classificação, com uma contagem de filtros ativos. Carregamento falhado oferece **Tentar novamente** em vez de um catálogo vazio. Importar começa com um seletor de arquivo; **Or paste the file's JSON here** (ou cole o JSON do arquivo aqui) revela um campo de texto rotulado.

A lista mostra todo fluxo de trabalho que você pode ver como um cartão: seu status, quem pode acessá-lo,
se uma versão está ativa, e quando ele foi editado por último. **Filter by status** (filtrar por status) a restringe a **Drafts** (rascunhos) que você ainda está construindo, os **Published** (publicados) que executam,
ou os **Archived** (arquivados). A partir de um cartão você abre o editor, as execuções do fluxo de trabalho, ou
uma cópia.

**Duplicate** (duplicar) copia o rascunho atual de um fluxo de trabalho em um novo nomeado
*{name} (copy)*. Um duplicado é um novo fluxo de trabalho com seu próprio rascunho, nunca uma cópia
de uma versão publicada.

!!! info "Uma lista vazia pode ser um filtro, não uma organização vazia"

    **No workflows yet** (nenhum fluxo de trabalho ainda) e **Nothing matches** (nada corresponde) são estados diferentes: o primeiro
    é uma organização com nenhum, o segundo um filtro de status sem linhas sob
    ele. **Clear filter** (limpar filtro) retorna a lista completa. Um fluxo de trabalho compartilhado com você aparece
    sob a mesma lista uma vez que você tem `workflows:view`.

### Modelos, exportação e importação { #templates-exporting-and-importing }

A exportação mantém filtros de tabela, inclusive seus IDs de coluna. Se você selecionar uma tabela diferente
durante a importação, verifique cada filtro contra suas colunas antes de publicar. Uma referência de recurso malformada
em uma etapa relata sua posição e tipo.

Os modelos com tabelas são **Public API → table** (API pública → tabela) e **Markdown notebook** (caderno Markdown). O servidor prepara uma tabela e um rascunho totalmente configurado em uma transação. Modelos começam privados; um público explícito se aplica tanto ao fluxo de trabalho quanto à sua tabela. Nenhuma conta, chave de API ou seleção de tabela é necessária. O primeiro busca uma publicação de exemplo de [JSONPlaceholder](https://jsonplaceholder.typicode.com/) e salva seu título e corpo; o segundo escreve uma nota Markdown. Execuções posteriores reutilizam a tabela e fazem upsert do mesmo registro de exemplo. Criá-los requer permissão para criar e editar tabelas. **Starter** (inicial) e **Two-step sequence** (sequência de duas etapas) permanecem exemplos locais pequenos.

**Await a reply** (aguardar uma resposta) inicia um fluxo de trabalho manual privado contra uma caixa de correio Gmail ou
Outlook conectada que você seleciona explicitamente durante a criação. Ele não precisa de permissão de tabela,
modelo ou credencial de remetente além da concessão de leitura existente. Publique o rascunho, depois
**Run** (executar) pede o ID da conversa do provedor, remetente exato, data/hora de início e prazo
(ISO 8601 com fuso horário). Uma resposta verificada termina pela ramificação de resposta; caso contrário,
uma verificação final bem-sucedida da caixa de correio escreve um lembrete para o criador revisar a
conversa e preparar um acompanhamento. Nenhum acompanhamento é enviado automaticamente.

Para Outlook, o formulário de criação também pode nomear uma caixa de correio compartilhada que a conta conectada pode ler.

A notificação por padrão é no aplicativo. Sua etapa **Notify members** (notificar membros) pode selecionar os
outros canais de notificação oferecidos, sujeitos às preferências de cada destinatário
e ao consentimento de canal privado. A [etapa de resposta aguardada](reference/workflow-nodes.md#flow-await-reply)
mantém semântica de correspondência, pausa/correção, cancelamento e prazo.

O histórico de execuções preenche a área disponível da página por padrão, sem um controle de expansão. O catálogo preenche a área disponível da página. A paginação aparece apenas quando há outra página. A importação de arquivo tem uma área de upload rotulada que aceita um seletor de arquivo ou um arquivo JSON solto.

O histórico de execuções mantém a paginação na parte inferior de seu painel. Um detalhe de execução usa um resumo compacto, uma tela que preenche o workspace e um painel lateral com Steps (etapas), Output (saída) e arquivos disponíveis. Clique em uma etapa para inspecionar seus dados registrados. Importações de arquivo e JSON colado têm abas separadas; JSON colado tem um campo de código e uma ação de formatar que relata JSON inválido sem descartá-lo.

Use **Cancel run** (cancelar execução) em uma linha ativa em qualquer histórico de execuções. Um editor de fluxo de trabalho pode cancelar qualquer uma de suas execuções. A pessoa que iniciou a execução pode cancelá-la enquanto ainda tem permissão para executar o fluxo de trabalho. No editor, abra **Active runs** (execuções ativas) para ver o ID e a fonte de cada execução elegível antes de escolher **Cancel run**. Isso funciona para execuções iniciadas fora do editor e após você fechar a sobreposição da tela.

**Export workflow** (exportar fluxo de trabalho), sob **Mais**, abre um pacote de recursos selecionável. Escolha definições vinculadas, depois use ZIP para incluir originais selecionados de base de conhecimento ou texto analisado. O **Importar** da lista de fluxos de trabalho revisa essas dependências antes de criar rascunhos privados. Vínculos ausentes são mostrados antes da importação e em seu recibo; versões publicadas de delegado devem ser escolhidas sob seu agente de destino.

**Export an older workflow file** (exportar um arquivo de fluxo de trabalho mais antigo) mantém o formato `.workflow.json`: IDs de recursos, saída de teste fixada e o fluxo de trabalho de erro são deixados de fora. **Import an older workflow file** (importar um arquivo de fluxo de trabalho mais antigo) mantém seu fluxo original, listando recursos para escolher novamente antes da publicação. Tipos de etapa não oferecidos são recusados sem criar um fluxo de trabalho.

A aba pode restaurar uma transferência após uma atualização de página para a mesma pessoa conectada e organização. Apenas seu ID de operação é mantido no armazenamento de sessão. O servidor verifica o acesso novamente antes de mostrar seu resultado. Um upload interrompido precisa do ZIP original selecionado novamente e faz upload desde o início; bytes de arquivo e deslocamentos de upload não são salvos no navegador. Uma transferência expirada ou inacessível oferece um novo início.

### Encontrar, nomear e aposentar um fluxo de trabalho { #finding-naming-and-retiring-a-workflow }

Cada cartão diz o que inicia o fluxo de trabalho e quantas etapas ele tem, e como sua última execução
foi e quando — sua data de edição até que ele tenha executado. O anel ao redor de seu ícone é verde quando ele
está ativo, âmbar para um rascunho e tracejado quando ele está arquivado; o filtro de status mostra as
mesmas cores.

Acima dos cartões, uma pesquisa encontra um fluxo de trabalho por seu nome, descrição ou tags, um filtro de tag
restringe a lista a uma tag, e a ordem é a última edição, o nome ou o
mais novo primeiro. Tudo isso é mantido no endereço, então uma recarga ou um link compartilhado mostra
a mesma lista.

**Mais → Configurações** contém o nome, descrição, tags e configurações de tempo de execução do fluxo de trabalho, salvos automaticamente. O editor de etapas preenche a janela disponível: Input (entrada) à esquerda, Parameters (parâmetros) e Configurações no meio, Output (saída) à direita. Gatilhos usam dois painéis porque eles não têm dados de entrada. Cada painel rola independentemente em telas maiores; telefones usam uma coluna de rolagem. Execuções registradas mostram os parâmetros somente leitura ao lado de seus dados. Valores de registro são campos nomeados a partir de colunas de tabela. Notas oferecem predefinições de tamanho e alças de redimensionamento, e uma nota longa rola dentro de seu cartão.

O seletor de aplicativos inclui servidores MCP de catálogo antes que eles estejam conectados; sua entrada genérica Call an MCP tool (chamar uma ferramenta MCP) está oculta, e aqueles que ninguém conectou esperam sob **more apps to connect** (mais aplicativos para conectar) no final de sua seção. Conecte um serviço no local, depois escolha uma de suas ferramentas descobertas. A lista de permissões da conexão permanece imposta.

A tela começa com etapas coloridas e um minimapa. Em um telefone, ela abre com o fluxo inteiro em visualização e o minimapa oculto; **Canvas options** (opções da tela) o mostra novamente.

Etapas de modelo de IA expõem instruções, temperatura e esforço de raciocínio; controles não definidos retêm padrões do provedor. Etapas **Decisions** (decisões), respondidas pelo modelo de decisão Jev, expõem seu modelo, pergunta e limite de confiança. Send an email (enviar um e-mail) usa o remetente da plataforma, ou conecta Gmail ou Outlook e alterna para a ferramenta MCP real daquela caixa de correio após confirmação. Alternar limpa mapeamentos de entrada incompatíveis e é desfazível.

A etapa **Send an email** também oferece **SMTP account → New SMTP account** (conta SMTP → nova conta SMTP). Insira o servidor, porta, nome de usuário, senha e remetente na caixa de diálogo do cofre (vault). STARTTLS geralmente usa 587; TLS implícito geralmente usa 465, com verificação de certificado em ambos os modos. Apenas `smtp_secret_id` é armazenado no fluxo de trabalho. Selecione **Platform sender** (remetente da plataforma) para limpá-lo. Publicação e execução impõem acesso ao segredo; uma conta indisponível falha em vez de alterar remetentes silenciosamente.

Solicitação HTTP, upload e download compartilham um painel **Authentication** (autenticação): nenhuma autenticação, Bearer, chave de API em um cabeçalho, chave de API em um parâmetro de URL, ou Basic Auth. Escolha uma **HTTP credential** (credencial HTTP) existente do cofre ou crie uma no local; sua origem permitida é sugerida a partir da URL da etapa. O fluxo de trabalho armazena apenas `auth.secret_id`. Nomes de cabeçalho personalizados e prefixos opcionais oferecem suporte a APIs como `Authorization: Token …`. Basic Auth usa o nome de usuário e token da credencial do cofre como seu nome de usuário e senha. Alternar métodos limpa configurações irrelevantes enquanto preserva a referência escolhida; desativar autenticação limpa a referência.

Pesquisar aplicativos também pesquisa o registro MCP espelhado, inclusive serviços ainda não conectados. Um servidor conectado sem um inventário de ferramentas oferece **Refresh tools** (atualizar ferramentas) para gerenciadores de conexão. Etapas de canal podem criar e selecionar uma conta de bot inline; apenas membros permitidos a gerenciar canais veem aquela ação.

O Architect pode descobrir o catálogo de nós, criar e revisar rascunhos privados de fluxo de trabalho, testá-los e inspecionar resultados de execução. Ele também cria Virtual Tables tipadas e consulta ou atualiza registros. Suas skills de construtor de fluxo de trabalho e tabelas virtuais explicam quando usar esses recursos. Se um serviço estiver ausente da galeria MCP, o Architect pode encapsular sua API documentada usando uma etapa de solicitação HTTP e expor um fluxo de trabalho chamável publicado por meio do servidor MCP do AgenticOS. Credenciais permanecem no cofre. Testes podem realizar ações reais; publicar autoridade sem supervisão ainda requer uma sessão humana.

Sob seu nome, o editor diz onde o fluxo de trabalho está: **Draft, not published** (rascunho, não publicado),
ou **Live · version 3** (ativo · versão 3), com **Unpublished changes** (alterações não publicadas) ao lado dele uma vez que o rascunho
difere daquela versão de uma forma que a publicação carregaria. Mover uma etapa ou fixar
dados de teste não conta.

Um fluxo de trabalho publicado cujo gatilho executa por si — um webhook, um agendamento ou um novo
registro de tabela — tem um toggle **Active** (ativo) no cabeçalho do editor, e seu cartão diz
**Active** ou **Paused** (pausado). Desligá-lo pausa o gatilho de uma vez; ligá-lo
o retoma como seu publicador, então ele precisa de permissão para executar o fluxo de trabalho. O menu
**...** de um cartão arquiva um fluxo de trabalho, o que pausa seu gatilho também. Um arquivado pode
ser restaurado, ainda pausado, ou excluído com suas versões, execuções e compartilhamentos; um cujas
execuções não terminaram é recusado com `WORKFLOW_IN_USE`.

Etapas de agente mantêm conversas privadas para seu histórico de modelo e workspaces com escopo de conversa. Turnos de chat reutilizam o mesmo contexto de etapa; o chat visível recebe o resultado do fluxo de trabalho e quaisquer perguntas do agente. Chats de teste têm sessões isoladas, e iniciar um novo chat de teste redefine aquele contexto. Essas conversas internas estão ausentes da lista de chats e são removidas com seu fluxo de trabalho ou chat de fonte.

Uma etapa de agente pode chamar `ask_user_question` para pausar com **Waiting for user** (esperando pelo usuário). Responda seu cartão de pergunta no chat de origem ou na página de execução. Sua resposta completa a chamada de ferramenta pendente, e o worker do fluxo de trabalho retoma a mesma conversa do agente. O agente pode perguntar novamente antes de retornar seu resultado final. Outras ramificações independentes podem continuar enquanto esta etapa espera.

Agentes chamados a partir de fluxos de trabalho podem usar suas ferramentas MCP do AgenticOS no worker em segundo plano assim como no chat da web.

## A tela e adicionar etapas { #the-canvas-and-the-palette }

Após **Testar rascunho**, a tela mostra o status da execução e a contagem de etapas concluídas. **Open run** (abrir execução) abre seus detalhes. Em telas estreitas, a barra de status quebra dentro da tela para que o link e o botão de fechar permaneçam acessíveis.

O editor mantém **Execuções**, **Testar rascunho** e **Publicar** visíveis. **Mais** contém **Versions** (versões) e o toggle de editar/visualizar. **Canvas options** contém o minimapa, estilo de conexão e atalhos. Uma etapa sem conexão de entrada deixa mais espaço para parâmetros omitindo o painel Input vazio; **Expected output fields** (campos de saída esperados) expande o esquema de saída. **Revisar setup before testing** (revisar configuração antes de testar) abre a configuração inacabada.

A **tela** é onde as etapas e conexões de um fluxo de trabalho aparecem, abaixo do
cabeçalho. Um **nó** é uma etapa; uma **aresta** é uma
conexão que define a ordem: a etapa para a qual ela aponta executa após a que ela deixa.

Em uma tela larga, um **resumo** fica à direita da tela enquanto nenhuma etapa está
selecionada: o nome e a descrição do fluxo de trabalho, uma lista de verificação do que está entre
o rascunho e uma publicação, e seus detalhes — se ele é um rascunho ou ativo, o que
o inicia, quantas etapas ele tem, quando ele executou por último (uma execução de teste conta) e quantas
execuções ele teve. Selecionar uma etapa dá à tela aquele espaço de volta para as configurações da etapa.
O painel dobra para um trilho estreito com seu botão e permanece recolhido naquele
navegador. Abaixo de 1280 px de largura, ele não é mostrado.

A tela abre em um tamanho em que seus cartões podem ser lidos. Um fluxo longo demais para caber naquele
tamanho abre em seu início — o gatilho e as etapas após ele que cabem — e
o resto está a um deslocamento de distância; **Fit to view** (ajustar à visualização) enquadra tudo. Em um telefone, a primeira olhada
mostra o fluxo inteiro e um pinçamento o lê.

Cada nó é um cartão com o ícone da etapa, seu nome e uma linha sob ele: o que ele
está configurado para fazer — uma condição, uma URL, o número de campos mapeados — após o
agente, modelo ou tabela com o qual ele trabalha. Uma etapa com mais de uma forma
de sair lista suas portas por nome: **true** e **false**, o **Concluído** de um loop,
e uma porta vermelha **Error** (erro) em uma etapa que trata seus erros. Uma etapa que para uma
publicação carrega uma marca de configuração (vermelha após testar ou publicar): passar o mouse lista os primeiros itens, e clicar nela
abre a etapa.

Um trackpad ou uma roda do mouse move a tela, e um
pinçamento — ou Ctrl ou Cmd com a roda — a amplia. A barra no centro inferior mostra o zoom, cujo menu amplia, reduz, para 100% ou para ajustar; ao lado dela estão a ferramenta de mão, com a qual um arrasto move a tela em vez de selecionar etapas, a ferramenta de seleção, **Fit to view** e **Tidy up** (organizar).

Etapas são escolhidas no **seletor de etapas**. Ele lista seções — **Início**, **AI** (IA),
**Flow** (fluxo), **Data** (dados), **Apps and the web** (aplicativos e a web) — com os grupos sob cada uma. Um grupo como
**Slack**, **Tables** (tabelas) ou **Decisions** abre para suas etapas, e um grupo de uma
etapa é aquela etapa. **Search steps** (pesquisar etapas) encontra qualquer etapa por seu nome, o que ela faz ou seu
grupo. Você adiciona uma etapa de quatro formas:

- **+** no canto superior esquerdo da tela — ou **Add step** (adicionar etapa) no meio de uma tela vazia
  - abre o seletor. A etapa vai após a etapa selecionada, ou no final do
  fluxo em visualização, ligada a ele quando suas portas se encaixam. Uma etapa inicial vai antes do
  início atual em vez disso e se torna ele.
- **+** ao lado da saída de uma etapa abre o seletor para a etapa que vem após aquela
  saída. Quando a saída já leva a uma etapa, o seletor pergunta para onde a nova
  vai: **Insert before** (inserir antes) daquela etapa a coloca na conexão, e **Add a parallel
  branch** (adicionar uma ramificação paralela) mantém a conexão e executa a nova etapa ao lado dela. Uma saída que já
  leva a várias etapas pode apenas receber outra ramificação.
- **Clique com o botão direito** na tela: o mesmo seletor abre onde você clicou, e a etapa
  chega lá. Abaixo dele, **Add a note** (adicionar uma nota) e, uma vez que algo está copiado, **Paste** (colar).
- **Arraste** uma etapa do seletor para colocá-la onde você a solta, ligada a nada.

Os aplicativos do Google Workspace (**Gmail**, **Google Calendar**, **Google Drive**,
**Google Docs**, **Google Sheets**) e do Microsoft 365 (**Outlook**, **Outlook
Calendar**, **OneDrive**, **Excel**) são grupos próprios em **Apps and the web**.
Cada um contém o gatilho nativo do aplicativo, onde a tela pode receber um, e uma entrada por
ferramenta de toda conexão MCP da organização ao servidor correspondente — como **Create
draft** (criar rascunho) ou **Send message** (enviar mensagem). As ferramentas de uma conexão são classificadas nesses grupos por
nome; uma ferramenta que nenhum deles reivindica fica no próprio grupo do servidor (**Google
Workspace**, **Microsoft 365**), que também é onde **Connect** (conectar) e uma conexão não testada
são mostrados. As ferramentas de entrar (`start_google_auth`, `login`,
`verify-login`) não são oferecidas.

Escolher uma entrada adiciona uma [chamada MCP](reference/workflow-nodes.md#mcp-call) já
definida para aquela conexão e ferramenta, de modo que fluxos de trabalho armazenados e o contrato do nó não
mudam. A entrada nunca oculta o que ela é: ela carrega um distintivo **MCP** e o
nome da conexão, e o próprio nome da ferramenta fica em sua própria linha sob ele, com o
servidor nomeado uma vez no título do grupo; nada é encurtado.

**Search steps** a encontra por qualquer nome ou pelo aplicativo. Na tela, a etapa exibe
**Gmail · Create draft** com um distintivo **MCP**, com a conexão e o próprio nome da ferramenta
abaixo, e suas configurações dizem que ela é uma chamada de ferramenta MCP naquela conexão e vinculam
a ela. Toda ferramenta Gmail que o servidor oferece tem um nome simples, como **List labels** (listar rótulos) ou
**Read thread** (ler conversa); uma ferramenta que a lista não referencia mostra seu próprio nome. O gatilho nativo
não é uma chamada MCP e não carrega distintivo.

Sem conexão correspondente, o próprio grupo do servidor mostra uma linha para **Connect** o
servidor. Apenas conexões da organização são listadas, e as ferramentas de uma conexão são as que seu
último teste registrou, então teste-a novamente para listar novas. Um membro que não pode editar
um fluxo de trabalho vê apenas os gatilhos. Um membro que o edita, mas não gerencia
servidores MCP, vê toda ação e não lhe é oferecida uma linha **Connect**: apenas um gerenciador
conecta um servidor. As linhas de ação de um aplicativo são escolhidas, não arrastadas: apenas
as próprias linhas da etapa podem ser arrastadas para a tela.

Uma nova etapa nunca chega sobre outra, é selecionada, abre suas configurações quando ela
tem alguma, e a tela rola até ela quando ela cai fora da visualização. Uma etapa adicionada
ou colada dentro do corpo de um loop pertence àquele corpo, ligada após a última etapa com
uma saída livre ou, quando nenhuma tem uma, deixada para você ligar. Um novo loop já contém
seu **Loop item** (item do loop) e **Loop result** (resultado do loop), então o seletor nunca os oferece; ele oferece um
loop até que loops estejam aninhados tão profundamente quanto a publicação permite.

Clicar com o botão direito em uma etapa oferece **Open settings** (abrir configurações), **Duplicate**, **Switch off** (desligar) e
**Delete step** (excluir etapa). Com várias etapas selecionadas, uma barra na parte inferior as exclui juntas.

**Switch to view only** (alternar para apenas visualização) no cabeçalho mostra a alguém que pode editar o fluxo de trabalho o que um leitor
vê: nada na tela se move, conecta ou é excluído, uma etapa abre somente leitura
com um clique, e **Testar rascunho** e **Publicar** sumiram. **Switch to editing** (alternar para edição) o traz de volta, e o
editor sempre abre em modo de edição. Um salvamento ainda em andamento termina de qualquer forma.

!!! note "O catálogo de etapas cresce com o tempo"

    O seletor é alimentado pelos nós registrados da implantação, não uma lista fixa. Um
    tipo de nó registrado depois aparece nele no momento em que ele é, sem alteração em um
    fluxo de trabalho que você já construiu.

### Notas, organização e atalhos { #notes-tidying-and-shortcuts }

**Add a note** sob o seletor que um clique com o botão direito abre coloca uma nota ao lado das etapas:
markdown, escrita com um clique duplo ou com seu lápis, movida arrastando e redimensionada
a partir de seus cantos; selecionada, seu botão de paleta desenrola amostras para tingi-la — cinza,
amarelo, verde, azul, roxo ou vermelho — de modo que um aviso é lido separado de uma tarefa. Uma nota é mantida no grafo, então versões, restaurações e cópias do
fluxo de trabalho a mantêm, mas nada a executa ou verifica. Selecionar uma conexão oferece um **+**
que coloca a próxima etapa escolhida em seu meio, ligada em ambos os lados onde as portas se encaixam.
**Tidy up** na barra inferior alinha as etapas em visualização da esquerda para a direita como uma edição desfazível.
**Canvas options**, ao lado de **Add step**, mostra um minimapa, alterna as etapas entre cor e Simple (simples, veja [Como uma etapa é desenhada](#how-a-step-is-drawn)) e lista todo
atalho, como **?** faz; **Tab** abre o seletor de etapas. Nenhum deles dispara enquanto você digita em um campo.

### Como uma etapa é desenhada { #how-a-step-is-drawn }

Toda etapa é a mesma forma: um cartão com uma faixa de cabeçalho sobre as linhas da etapa. O
cabeçalho diz que tipo de etapa ela é antes que as linhas digam o que ela faz — **Family · Kind** (família · tipo) em letras maiúsculas pequenas, como em **AI · CLASSIFY** ou **DATA · SAVE A RECORD** — e o cabeçalho é
tingido na família da etapa, o cartão com borda na mesma cor, pelas mesmas seções
que o seletor de etapas usa. Cada saída de uma etapa com várias, como o **True** e
**False** de um If, é uma linha própria na parte inferior do cartão, com sua alça na borda:

| Família | Seu cabeçalho |
|---|---|
| **Início** | Um raio, na cor da tinta — escuro no tema claro, claro no escuro |
| **AI** | Brilhos, em violeta |
| **Flow** | Cinza |
| **Data** | Chaves, em verde-azulado |
| **Apps** (aplicativos) | Azul |
| **Error** | Vermelho |

Cada família tem seu próprio ícone assim como sua cor, então elas ainda se distinguem para
alguém que é daltônico.
O minimapa desenha cada etapa na cor de sua família também. O anel de um cartão nunca é de uma
família, e sua borda é da família apenas até que a execução (veja abaixo), uma alteração ou
desligar a etapa desenhe a sua própria sobre ela. Uma etapa selecionada é contornada, sobre qualquer
borda que ela tenha.

O próprio ícone da etapa fica pequeno e cinza ao lado de seu nome; um aplicativo mantém sua marca e
um agente mostra seu rosto. Pílulas no final do cabeçalho dizem o que vale a pena ver em
um relance: **Active** ou **Paused** em um gatilho que inicia execuções por si, uma vez que uma
versão é publicada; **N rules** (N regras) em um If ou um Filter com mais de uma regra; a
contagem de etapas de um loop; e **Added** (adicionado), **Removed** (removido) ou **Changed** (alterado) quando você compara versões.

Uma etapa cuja única saída ainda não leva a lugar nenhum termina com uma linha **Add step**, que abre
o seletor de etapas e liga a etapa que você escolhe após ela. Conexões correm em ângulos retos
com cantos arredondados e terminam em uma ponta de seta; a conexão de uma ramificação é distinguida por seu
rótulo.

Sob o nome, a linha começa com o que a etapa trabalha — o agente, o
modelo, a tabela — e continua com o que ela está definida para fazer, como em **gpt-4.1-mini · 3
categories**.

Uma etapa que pode pausar a execução tem uma linha sob seu nome, redigida a partir de suas configurações e
nunca a partir de uma execução:

| Etapa | A linha exibe |
|---|---|
| Approval (aprovação) | **Waits for a person** (espera por uma pessoa) |
| Wait (esperar) | **Waits 2 days** (espera 2 dias, ou horas, minutos, segundos), **Waits until a time** (espera até um horário) ou **Waits a set time** (espera um tempo definido) quando uma etapa anterior fornece o horário ou a duração, ou **Waits for a call** (espera por uma chamada) — que prevalece quando tanto uma duração quanto uma chamada estão definidas |
| Run a workflow (executar um fluxo de trabalho) | **Waits for the called workflow** (espera pelo fluxo de trabalho chamado); nenhuma linha quando **Wait for it to finish** (esperar ele terminar) está desligado |
| MCP call (chamada MCP) | **Asks before writes** (pergunta antes de escritas) ou **Asks before every call** (pergunta antes de toda chamada), por sua configuração de aprovação; nenhuma linha quando ela nunca pergunta |

Uma etapa que pergunta a uma pessoa mostra a linha em rosa; um temporizador ou uma chamada a mostra em
cinza. A etapa de agente não tem nenhuma: suas aprovações vêm da própria especificação (spec) do agente, que
o cartão não pode ver.

Na tela de uma execução, uma etapa esperando por uma pessoa é desenhada em rosa, com uma ampulheta em
sua pílula, de qualquer forma que as etapas sejam desenhadas.

**Simple** (simples) desenha todo cabeçalho cinza, com um ícone e rótulo cinza, a borda do cartão simples, e o minimapa cinza também, a forma como a tela parecia
antes que etapas tivessem famílias. Ele mantém o que não depende de cor: o rótulo em
cinza e uma linha de espera neutra. Alterne-o sob **Canvas options**
na tela ou sob **Configurações → Perfil → Appearance → Workflow steps** (configurações → perfil → aparência → etapas de fluxo de trabalho);
ele é lembrado por navegador, como o tema.

Arraste a borda direita, a borda inferior ou o canto inferior direito de uma etapa selecionada para
redimensioná-la. Um cartão tem 300 px de largura para começar, 240 a 560 px de largura e até 400 px de altura, e nunca mais curto que seu
próprio conteúdo precisa. Mais largura cabe mais do nome e do resumo; mais altura deixa o
nome quebrar em até três linhas e depois o resumo em duas, e as portas permanecem na
parte inferior do cartão.

O tamanho é salvo com o rascunho, então desfazer, copiar, colar, duplicar,
versões publicadas e exportação o mantêm. **Reset size** (redefinir tamanho) no menu de clique com o botão direito da etapa o coloca
de volta ao padrão, e **Tidy up** espaça as etapas ao redor dos tamanhos que elas têm. Uma
versão publicada, uma execução e uma comparação mostram o tamanho salvo sem alças.

## Configurar um nó { #configuring-a-node }

O que cada nó faz, com o que ele é configurado e o que suas falhas significam está na
[referência de nós](reference/workflow-nodes.md). O console referencia cada etapa, suas portas e
suas configurações no idioma do leitor; a referência, a API e um fluxo de trabalho exportado mantêm
os nomes em inglês.

Um clique seleciona uma etapa; um clique duplo a abre sobre a tela. Em uma versão publicada ou **View only** (apenas visualização), um clique a abre. O cabeçalho informa a etapa e dobra configuração inacabada em um resumo expansível. Abra-o para ver o que está faltando; escolher um campo o leva à sua entrada. Após uma tentativa de teste ou publicação, o resumo abre com detalhes de validação.

**Connect account** (conectar conta) em uma etapa ou no seletor de aplicativos abre a configuração de conta existente acima do fluxo de trabalho. Conecte uma conta da organização, termine a configuração e selecione-a na etapa. Um seletor de segredo oferece **Add API key** (adicionar chave de API) ou **New secret** (novo segredo), seleciona o segredo armazenado automaticamente e mantém apenas seu id no rascunho. Um gatilho sem credenciais de aplicativo OAuth oferece **Add credentials** (adicionar credenciais) no local; o mesmo formulário do cofre as armazena para a organização.

**Parameters** (parâmetros) é sobre o que a etapa trabalha
e está definida para fazer, em uma lista, com a lista sobre a qual uma etapa trabalha primeiro: os
**Items** (itens) do Filter antes de sua **Condition** (condição). **Configurações** é como ela executa. Toda edição é salva
no rascunho conforme você a faz, então **Concluído** apenas fecha a caixa de diálogo, e **Delete step** remove a etapa. Uma caixa de diálogo somente leitura mostra toda configuração, desativada, em seu valor.

Um parâmetro que recebe texto é uma caixa para texto digitado e valores de etapas anteriores
juntos, como `New lead: {{Form.payload.name}} from {{Form.payload.company}}`.
**Data** ao lado dele insere um valor no cursor, e também um campo arrastado de
**Input** (entrada). Digitar `{{` lista os mesmos valores, e dentro do payload de um gatilho ou do
item de um loop, os campos que a última execução de teste viu lá; o que você digita em seguida restringe a
lista, e `Enter` ou `Tab` escreve o marcador.

Um marcador referencia uma etapa e um
caminho para sua saída, colorido na caixa — vermelho, uma vez que você deixa a caixa, quando ele referencia
nada que esta etapa pode ler — é verificado na publicação como qualquer valor lido de uma etapa, e segue a etapa
quando ela é renomeada.
Com os dados de uma execução de teste, o resultado é pré-visualizado abaixo. Nada é avaliado: quando
a etapa executa, cada marcador se torna o texto de seu valor, JSON para uma lista ou um
objeto, e um sem nada atrás dele falha a etapa com `INVALID_BINDING`,
informando-o.

Qualquer outro parâmetro — um número, uma escolha, um toggle, uma lista digitada como JSON — é seu
próprio controle, e **Data** ao lado dele recebe o valor de uma etapa anterior em vez disso.
**Data** lista apenas os valores acessíveis aqui que carregam um tipo compatível, agrupados
por etapa, cada um com o tipo de valor que ele contém, e diz **No compatible upstream
outputs** (nenhuma saída anterior compatível) quando não há nenhuma.

É uma árvore pesquisável: etapas começam recolhidas, exceto as
das quais o campo já lê ou um modelo referencia, e uma pesquisa abre as
correspondências. Um campo aninhado abre com sua seta. A pré-visualização de um parâmetro de texto mantém suas
quebras de linha e dobra texto longo atrás de **Show more** (mostrar mais). O parâmetro então mostra o que ele lê — *Run an
agent › text* — e **×** volta a um valor digitado.

Um parâmetro obrigatório sem valor ainda é um problema de validação, sinalizado na etapa
em vez de preenchido com um padrão silencioso. Alguns parâmetros contêm valores estruturados: uma
lista de linhas à qual você **Add row** (adiciona linha), reordena e remove, ou uma escolha tipada que troca o
subformulário abaixo dela. A caixa de diálogo recorre neles em vez de enviá-lo a uma
tela separada.

### Condições { #conditions }

**Filter a list** (filtrar uma lista), **If** e **Switch** decidem com uma condição construída a partir de linhas: um
campo do item ou o valor, uma verificação — **is equal to** (é igual a), **is at least** (é pelo menos),
**contains** (contém), **is not empty** (não está vazio) e o resto — e com o que ele é comparado. Um número,
`true` e `false` são comparados como tais, qualquer outra coisa como texto. Com várias linhas,
**Match all of these** (corresponder a todas estas) ou **any** (qualquer) diz como elas se combinam, e os campos que a última execução
ou os dados de teste mostraram são sugeridos. A condição é armazenada como a expressão JMESPath
que a etapa avalia. **Write it as an expression** (escreva-a como uma expressão) a edita como tal, e
uma que as linhas não podem mostrar permanece uma expressão.

Renomear uma regra de **Switch**, uma categoria de classificador, uma ramificação de erro, uma ramificação de **Split**
ou uma escolha de aprovação carrega as conexões, vínculos e registro rápido que usaram o nome antigo, a menos que
entradas sejam reordenadas, inseridas ou excluídas, ou dois nomes mudem de uma vez.

### Nomear uma etapa, anotá-la e desligá-la { #naming-noting-and-switching-off-a-step }

Clicar no nome da etapa no topo de sua caixa de diálogo lhe dá um nome próprio, mostrado
em seu cartão e onde quer que uma etapa posterior escolha o que ler — duas etapas **Send a message** (enviar uma mensagem) se tornam *Tell sales* e *Tell support*. Nenhuma duas etapas podem compartilhar um nome,
ignorando maiúsculas e minúsculas.

Sob **Configurações**, **Note** (nota) mantém uma linha para quem editar o fluxo de trabalho em seguida, marcada
no cartão, e a aba carrega um ponto uma vez que qualquer coisa lá é alterada.

Desligar
**Run this step** (executar esta etapa) lá, ou **Switch off** em seu menu de clique com o botão direito, mantém uma etapa na
tela, esmaecida, e a pula quando uma execução a alcança: ela não faz nada e entrega
o que entrou nela. A publicação recusa o gatilho ou uma etapa conectada que decide o caminho
desligada, e uma etapa que lê uma que está desligada, a menos que o que entra nela -
ao longo de sua única conexão de entrada, de uma etapa que está ligada — tenha o campo lido,
que ela então entrega. Todos os três são salvos no grafo, então versões os mantêm.

Uma etapa que está desligada, conectada ou não, não é verificada quanto às suas entradas ou suas configurações:
ela não lê nenhuma. Ligá-la novamente é uma alteração a publicar, e a publicação os verifica
então.

Você pode deixar de lado uma única etapa ou um grupo de etapas, mesmo dentro de um loop.
Desligue todas elas e desconecte o grupo de toda etapa ativa.
Você pode manter as conexões dentro do grupo e quaisquer vínculos salvos.
**Testar rascunho** e execuções publicadas pulam essas etapas, inclusive **If** e
**Combine lists** (combinar listas). Elas não contam para o limite de etapas da execução. Uma vez que você
conecta o grupo a uma etapa ativa, as etapas devem ser acessíveis novamente.
Gatilhos, **Loop item** e **Loop result** devem sempre permanecer ligados.


Uma etapa desligada pode manter sua política de erro salva e vínculos de arquivo ou tabela mesmo quando o recurso não está mais acessível. Ela não lê nenhum deles; ligá-la novamente os verifica novamente. Uma etapa deixada de lado aparece como **Switched off** (desligada) na aba Steps (etapas) da execução sem uma linha de execução. Conecte-a a um gatilho antes de usar **Test step** (testar etapa).

### Os dados de uma etapa, dados de teste e testar uma etapa { #a-steps-data-pinning-and-testing-one-step }

Pesquise qualquer painel por nome de campo ou caminho. Em **Record** (registro), mova-se entre linhas para ler valores longos
por completo. Arraste a alça em um título para a saída inteira ou solte um campo no
cursor em uma caixa de texto. Em **Data** e marcadores, `records.0.fields.number` seleciona uma
coluna da primeira linha.

Para um cálculo, escolha **Expression** (expressão) ao lado de **Data**, escolha a etapa de fonte e insira
`records[0].fields.number + 1`. O caminho começa na saída selecionada. O editor verifica
a sintaxe conforme você digita. Em **List records** (listar registros), escolha uma coluna de classificação ou insira um rótulo de coluna único.
Uma chave de classificação vazia usa `created_at`.

**Testar rascunho** verifica a ramificação a partir do gatilho selecionado. **Test step** verifica a porção
necessária para o teste. A publicação ainda verifica o fluxo de trabalho inteiro. Se um resultado anterior exceder
64.000 bytes ou os resultados combinados excederiam 262.144 bytes, revise as etapas listadas
antes de confirmar. Elas podem executar novamente, inclusive escritas. Alterar fixações ou desligar etapas
durante um teste afeta a próxima execução.

Editando um fluxo de trabalho, a caixa de diálogo coloca os parâmetros de uma etapa entre dois painéis. **Input** mostra o que uma etapa anterior entregou, a mais próxima primeiro; quando há mais, seu
título escolhe qualquer etapa da qual esta pode ler. **Output** (saída) mostra o que a própria etapa
entregou, ambos da última execução de teste iniciada no
editor, ou a mais recente quando ela abre. **Table** (tabela) dispõe os dados como linhas, uma
lista de registros como uma linha cada. **JSON** o mostra como ele é, e **Fields** (campos) lista
todo campo por caminho com uma palavra simples para o que ele contém — texto, número, lista, ID:
os caminhos que uma etapa posterior lê.

Antes de qualquer execução, ambos os painéis listam os campos que uma etapa entrega da mesma forma, e aqueles
podem ser arrastados também; uma etapa à qual nada leva diz **Not connected yet** (ainda não conectada). Uma tabela
mostra suas primeiras 50 linhas até que **Show more** disponha o resto, e uma célula cortada para sua
coluna mostra o valor inteiro ao passar o mouse.

Em **Input** e **Output**, arraste um campo ou use seu botão de copiar para copiar uma
referência como `{{Manual trigger.payload.thread_id}}`. Cole-a em um
parâmetro compatível, como o valor de um filtro `eq`. A etapa lê o
valor atual em cada execução. Você pode usar **Output** em uma etapa posterior. Uma etapa
não pode ler seu próprio resultado. Em uma lista, copie ou arraste a célula que você quer.
`{{Lookup.records.1.fields.name}}` lê a segunda linha na ordem atual.
Se a linha estiver ausente, o valor é null. Um campo obrigatório pode recusá-lo.

Dentro de um valor de forma livre,
como os `values` de um mapeamento ou a `payload` de um gatilho, o tipo é o que a execução
mostrou. **Data** oferece valores de forma livre a qualquer parâmetro também, com **Field inside
it** (campo dentro dele) para o caminho. Segurar um campo arrastado perto do topo ou da parte inferior do formulário o rola,
de modo que um parâmetro fora de visualização pode ser acessado.

**Pin step** (fixar etapa) mantém a saída na etapa, e **Edit pinned data** (editar dados fixados) digita alguns
como um objeto JSON de no máximo 64.000 bytes. Uma execução de teste entrega dados fixados em vez de
executar a etapa, então uma chamada de modelo lenta ou uma escrita em um sistema ativo é feita uma vez e
reutilizada. Uma etapa que decide a rota não pode ser fixada, e a publicação remove
toda fixação: uma versão publicada sempre executa suas etapas. Um ícone de fixação marca o cartão, e
**Unpin step** (desfixar etapa) o retira. **Pin step** e **Unpin step** também estão no
menu de clique com o botão direito da etapa. Fixar ou desfixar não marca o rascunho como alterado.

Quando as configurações de uma etapa fixada mudam após ela ter sido fixada, **Edited since pinned** (editada desde fixada) aparece sob o cartão, na caixa de diálogo da etapa e no popover de fixação, porque os dados fixados
podem não mais corresponder ao que a etapa faria. Nada é desfixado para você. Mover,
renomear ou desligar a etapa não conta, e fixações feitas antes que esta verificação
existisse nunca avisam.

**Test step** executa a etapa sozinha, e é o botão principal do painel enquanto não há
dados ainda. A execução mantém apenas a etapa e as etapas que levam a ela, e cada uma daquelas
com saída conhecida, dados de teste ou da última execução de teste, entrega isso em vez de
executar. O resto executa, e nada após a etapa faz. Uma etapa que escreve pergunta
primeiro, já que o teste realmente escreve. Uma etapa dentro de um loop não pode ser testada sozinha,
porque ela executa uma vez por item, então teste o loop. Enquanto o teste executa, o quadrado
ao lado de **Test step** o para. Quando ele termina sem executar a etapa — parado, enviado
por outra ramificação, ou terminado antes dela — um sinal de aviso lá diz qual. Pela
API, `step` em `POST /api/v1/workflow-runs` faz o mesmo.

### Seletores de recursos { #resource-pickers }

Uma configuração que fixa um recurso abre um seletor em vez de um campo de texto livre, então uma
etapa referencia uma coisa real que sua organização tem:

| Seletor | O que ele fixa |
|---|---|
| **Agent** (agente) e **Version** (versão) | Um agente, por seu rosto e descrição, depois uma de suas versões publicadas, com a ativa marcada e a data e nota de versão de cada uma, ou **Always the live version** (sempre a versão ativa). Alterar o agente limpa a versão fixada, porque uma versão pertence a um agente. O cartão da etapa então mostra o rosto do agente e "name · v3", ou "name · live" |
| **Table** e **Columns** (colunas) | Uma [tabela virtual](virtual-tables.md), depois as colunas que a etapa lê — com escopo para o esquema atual daquela tabela |
| **Secret** (segredo) | Um segredo do [cofre (vault)](secrets.md), por referência. Uma etapa armazena o id do segredo, nunca seu valor |
| **MCP server** (servidor MCP) e **Tool** (ferramenta) | Um dos [servidores MCP](mcp.md) da organização, com a marca de seu serviço, depois uma das ferramentas que ele listou quando testado por último. Escolhê-lo precisa do direito de editar o fluxo de trabalho — por papel ou por uma concessão nele, como publicar a etapa faz — não `mcp:manage`; apenas um membro que gerencia servidores pode testar um ou adicionar outro |

Cada seletor desambigua linhas de mesmo nome com contexto e marca uma referência
cujo alvo se foi. Os seletores **Agent** e **Secret** também carregam um
link de criar novo — sempre, não apenas quando a lista está vazia — enquanto o seletor **Table**
não tem nenhum.

Quando o esquema de uma tabela muda após uma etapa ter sido vinculada a ela, o editor move a
etapa para o novo esquema por si enquanto toda coluna que a etapa lê ainda
existe com o mesmo tipo — uma coluna adicionada, ou uma alteração em uma que a etapa não
lê, não precisa de nada de você. Quando uma coluna que ela lê foi removida ou mudou de tipo,
a etapa mostra um problema em vez disso, e tanto o campo **Table** da etapa quanto a
lista de problemas da barra de ferramentas oferecem **Update to the current schema** (atualizar para o esquema atual), que mantém toda
coluna escolhida que ainda existe. Verifique o que lê a etapa depois.

Filtros, colunas de classificação e vínculos de valor são verificados também. Remova ou substitua configurações dependentes que usam colunas alteradas antes de atualizar o esquema da tabela; a atualização em massa deixa aquelas etapas inalteradas. Um vínculo de valor de registro inteiro também requer esta revisão manual.

### Avaliações para uma etapa de modelo { #evals-for-a-model-step }

Uma etapa que um modelo responde — um agente, **Ask a model** (perguntar a um modelo), **Classify** (classificar), **Extract data** (extrair dados),
**Summarize or translate** (resumir ou traduzir), ou uma decisão — tem uma aba **Evals** (avaliações): os casos que ela deve
tratar, e o que sua resposta deve então dizer. **Add a case** (adicionar um caso) recebe a entrada com a qual a etapa
foi testada por último — a entrada da execução e o que as etapas antes dela entregaram — então
teste a etapa uma vez primeiro, depois nomeie o caso e diga onde na resposta procurar
(`text`, `category`, um caminho como `structured.amount`, ou nada para a saída inteira)
e se ela deve **contain** (conter), **not contain** (não conter) ou **equal** (igualar) um valor,
ignorando maiúsculas e minúsculas e o espaço ao redor dele.

**Try** (tentar) inicia uma execução de teste da etapa para cada caso, verificada e cobrada como qualquer
outra, e cada caso é marcado como passado ou falhado conforme sua execução termina, com o que a
resposta disse ou por que ela não deu nenhuma. Um caso cuja execução não pode começar — trabalho demais em
voo, o orçamento mensal gasto — é marcado como falhado com o motivo. Tente os casos
após alterar o prompt, o modelo ou as instruções. Uma etapa contém até 50
casos, e tentá-los precisa de `workflows:edit`, como testar o rascunho.

### Agentes de catálogo { #an-agent-configured-in-the-step }

**Run an agent** (executar um agente) seleciona um agente publicado do catálogo. Escolhê-lo fixa sua versão publicada atual; o seletor de versão pode escolher uma mais antiga, ou **Always the live version**. Uma versão fixada é imutável: um fluxo de trabalho publicado continua executando-a. **Always the live version** executa qualquer versão que esteja ativa quando a etapa executa, a que o ambiente padrão do agente serve. Se aquela versão não puder executar, a etapa falha com o motivo e nunca recorre a uma mais antiga. O cartão de execução mostra "live (v4)", a versão que respondeu. Para uma etapa incompleta existente, **Use published version** (usar versão publicada) preenche a fixação ausente antes de testar. Crie ou edite agentes no Agent Builder (construtor de agentes).

Grafos mais antigos contendo um agente configurado dentro de uma etapa permanecem executáveis. O editor preserva aquela configuração até que você deliberadamente a substitua por um agente de catálogo. Novos agentes inline não podem ser construídos em fluxos de trabalho. **Max cost (USD)** (custo máximo) ainda limita uma execução ao lado dos outros orçamentos aplicáveis.


### Quando uma etapa é lenta ou falha { #when-a-step-is-slow-or-fails }

Sob **Configurações** de uma etapa, **When it is slow or fails** (quando ela é lenta ou falha) define sua política. **Handle
errors** (tratar erros) dá à etapa uma porta **Error** (erro): uma falha que suas novas tentativas não resolveram
sai por ela, para uma etapa **Handle error** (tratar erro) ou qualquer outra coisa que você conectar, em vez
de falhar a execução. **Tries** (tentativas) é com que frequência a etapa é tentada no total, e **Wait
between tries** (esperar entre tentativas) e **First wait** (primeira espera) definem a pausa entre tentativas. Uma etapa cuja chamada
não é segura para repetir, como executar um agente, diz isso e nunca é repetida.
**Time limit** (limite de tempo) corta uma chamada após aquele número de segundos. O que cada configuração faz em
tempo de execução está na [referência de nós](reference/workflow-nodes.md#error-handling).

Um vínculo a um valor sem forma declarada — o item atual de um loop, o payload de um gatilho
- oferece uma caixa **Field inside it** (campo dentro dele) sob a fonte, onde você digita o caminho
dentro daquele valor, como `record_id` ou `fields.Email`. A execução verifica aquele caminho
quando a etapa é despachada, já que apenas a execução sabe o que o valor contém.

### Registro rápido { #quick-log }

Um registro rápido escreve uma linha no registro do fluxo de trabalho cada vez que uma etapa termina em uma execução,
de modo que você pode ver o que um fluxo de trabalho fez sem abrir cada execução. É uma configuração da
etapa. Passe o mouse sobre um cartão e escolha **+ Log**: uma faixa **LOG** acopla fora do lado direito do cartão,
as alças de saída da etapa se movem para a borda externa da faixa, e cada saída que
é registrada tem uma barra. Remova o registro rápido para parar de registrar aquela etapa.

A **message** (mensagem) é um modelo de 1 a 500 caracteres,
`{{step}} → {{outcome}}: {{output}}{{error}}` por padrão, então uma linha mostra o que a etapa
entregou ou por que ela falhou. Ela pode usar:

| Referência | Escreve |
|---|---|
| `{{step}}` | O nome da etapa |
| `{{outcome}}` | A saída pela qual a etapa saiu, ou `error` |
| `{{output}}`, `{{output.record.id}}` | A saída inteira da etapa como JSON compacto, ou um campo dela |
| `{{input}}`, `{{input.prompt}}` | Com o que a etapa foi chamada, ou um campo disso |
| `{{error}}` | A mensagem de erro de uma etapa falhada |
| `{{error.code}}`, `{{error.message}}` | O código ou a mensagem do erro |

Um caminho simples como `{{record.id}}` lê a saída, como `{{output.record.id}}` faz.
Uma etapa cuja saída tem um campo nomeado `output` ou `input` o lê por meio da raiz,
como `{{output.output}}`. Uma referência que não se resolve renderiza vazia, e também um
índice de lista: caminhos vão apenas por objetos. A entrada é conhecida quando a etapa termina
ou falha em sua própria tentativa; a linha de fechamento de um loop e um resultado que chegou tarde não têm
entrada, então `{{input}}` não escreve nada lá. Uma linha é cortada em 2.000 caracteres.

Digitar `{{` na mensagem lista `step`, `outcome`, `output`, `input` e `error`;
continue digitando e os próprios campos da etapa aparecem, cada um com o que ele contém. **{ }** ao lado da
mensagem insere um dos cinco no cursor. Uma referência que a etapa não pode ter é
sublinhada.

**Outputs** (saídas) escolhe quais resultados escrevem uma linha. Por padrão, toda saída faz; marque
menos para registrar apenas aqueles, e remova o registro rápido para não registrar nada. Um registro rápido não é
permitido em uma etapa **Loop item** ou **Loop yield** (produção do loop). Coloque-o na própria etapa **For each** (para cada):
ela escreve uma linha, por sua saída `done`, quando seu loop fecha. Uma etapa sem
saídas registra suas falhas.

Falhas são sempre escritas. Uma falha que nenhuma porta `error` roteia é registrada quaisquer que sejam as
saídas marcadas, porque uma execução que falhou silenciosamente é para o que um registro serve. Uma
falha roteada por uma porta `error` segue o filtro **Outputs** como qualquer outro
resultado.

Nenhuma linha é escrita para uma etapa que foi pulada, desligada ou nunca iniciada, ou
que uma [nova tentativa a partir da etapa falhada](#running-a-workflow) reutilizou em vez de executar.
Um registro nunca altera uma execução: uma mensagem que não pode ser escrita é descartada e a execução
continua como teria. Uma execução de teste escreve suas linhas também, marcadas como um teste, e uma
linha de uma etapa fixada é marcada como fixada.

Linhas são mantidas com sua execução e removidas com ela quando a retenção de histórico remove a
execução (veja [Configurações de fluxo de trabalho](#workflow-settings)). Leia-as na
[página de Registros](#the-logs-page) ou, por etapa, na visualização de execução.

## Conexões e escopo foreach { #connections-and-foreach-scope }

Você desenha uma aresta conectando a porta de saída de um nó à porta de entrada de outro nó.
O editor recusa uma conexão entre portas que carregam formas diferentes
antes de desenhá-la, então uma conexão incompatível nunca chega na tela, e desenhar uma
conexão que já está lá não faz nada.

Uma aresta define a ordem em que as etapas executam; ela não move nenhum dado. Os valores que uma
etapa lê são seus **vínculos**, descritos sob
[Configurar um nó](#configuring-a-node).

Para que uma conexão não o deixe vinculando todo campo à mão, conectar duas portas que carregam exatamente a mesma
forma — a saída de um Echo à entrada de um Relay, digamos — também vincula cada uma das
entradas do alvo ao campo de mesmo nome na fonte. Um campo que você já tinha
vinculado é deixado sozinho.

Quando as formas diferem, ou uma porta não carrega dados, uma escolha ainda é feita para você:
uma etapa que trabalha em uma lista, conectada após uma etapa que entrega exatamente uma -
**Filter a list** após **List records** — lê aquela lista. Nada mais é vinculado,
e você escolhe cada fonte você mesmo com **Data**. Desfazer (`Ctrl`/`Cmd` + `Z`) retira
a conexão e seus vínculos juntos, e excluir uma aresta depois deixa
seus vínculos no lugar, então remova-os ou revincule-os nas configurações da etapa.

Para excluir uma conexão, selecione-a: clique na conexão, e ela é desenhada mais pesada e um botão **Delete connection** (excluir conexão) aparece nele. Pressione o botão, ou pressione `Delete` ou `Backspace`, e a conexão sai enquanto as duas
etapas permanecem. As conexões de uma versão publicada não podem ser selecionadas, então elas
não podem ser excluídas.

Uma etapa **For each** executa seu corpo uma vez por item em uma lista. O corpo não é um
documento separado — ele é parte do mesmo grafo plano, mostrado por si. **Edit
loop body** (editar corpo do loop) na etapa, que diz quantas etapas o corpo contém, entra naquela
visualização, e a trilha de navegação **Workflow scope** (escopo do fluxo de trabalho) no canto da tela mostra onde você
está, de **Workflow** (fluxo de trabalho) até o loop que você abriu. Cada migalha navega de volta para fora.

Um corpo começa em **Loop item** e termina em **Loop result**. Toda etapa lembra
o loop ao qual ela pertence, então remover um fio nunca move uma etapa para fora de um corpo; uma etapa à qual
**Loop item** não leva é relatada até que você a conecte. Nenhum fio corre do
loop para seu corpo ou de volta ao loop, que continua por meio de **Concluído** uma vez que
todo item passou pelo corpo. **Loop item** e **Loop result** vão apenas com
seu loop: excluir o loop exclui seu corpo inteiro, e copiá-lo copia o corpo.

O seletor de etapas e as fontes de vínculo seguem o escopo em que você está, e uma etapa em um corpo pode ler
qualquer coisa que executou antes do loop. O que o loop faz está na
[referência de nós](reference/workflow-nodes.md#loops).

### Ramificações paralelas { #parallel-branches }

Qualquer etapa pode enviar uma porta de saída a várias etapas, e aquelas etapas executam ao mesmo
tempo. A etapa **Split** (dividir) faz o mesmo com ramificações nomeadas, e recebe todas elas; ela
não tem condição e não pode rotear erros. Qual ramificação termina primeiro não é definido, então
nada pode depender da ordem. Desenhe as pernas, e traga-as juntas onde uma etapa posterior
precisa do que elas fizeram.

Uma etapa com várias conexões de entrada é uma junção, e não precisa de **Merge** (mesclar). Ela executa
uma vez que toda etapa que leva a ela se resolveu, se pelo menos uma de suas conexões está
ativa: uma perna que um If deixou não tomada não a segura. Ela é pulada quando nenhuma
conexão está ativa, e quando uma etapa que leva a ela falhou sem rota de erro. Seus
vínculos podem ler apenas etapas certas de ter executado antes dela, então uma junção pode ler cada
perna de um grupo paralelo, mas não um braço de um If, que pode não ter executado.

Um **Merge** tem uma configuração **Wait for** (esperar por). **The branch that ran** (a ramificação que executou) passa adiante a saída
da única ramificação que a alcançou, e a publicação a recusa quando duas de suas
entradas podem executar juntas. **All branches** (todas as ramificações) espera por toda entrada e entrega cada uma
por nome como `branches`, então etapas posteriores leem `branches.<name>`; cada fio tem um
**Branch name** (nome da ramificação). A publicação a recusa quando uma entrada pode não executar, informando-a, ou
quando apenas uma entrada jamais pode. Conectar uma segunda perna a uma mesclagem escolhe a configuração
que o grafo precisa, e renomear um nome de ramificação carrega as etapas que o leem, em um
desfazer. Os detalhes estão na [referência de nós](reference/workflow-nodes.md#logic-if-and-logic-merge).

A publicação também recusa um grafo com duas etapas **Output**, ou duas etapas **Respond to
webhook** (responder a webhook), que podem ambas executar em uma execução, e um **Error handler** (tratador de erro) que duas
etapas capazes de falhar na mesma execução alimentam. Dê a cada perna a sua própria.

Uma ramificação que falha sem rota de erro falha a execução. As etapas ao lado dela não iniciam
nada mais, e o que elas tinham em andamento é fechado: aprovações pendentes, temporizadores,
e as execuções de agente nas quais uma etapa está em espera. Uma etapa que termina após isso é registrada
como **Finished after the run stopped** (terminou após a execução parar), seu trabalho mantido, e uma [nova tentativa](#running-a-workflow)
a reutiliza em vez de fazê-la novamente. O status da execução segue suas etapas ativas, então
uma ramificação esperando por uma aprovação aparece mesmo enquanto outra ainda executa.

O orçamento da execução é compartilhado. Toda etapa que gasta, e todo fluxo de trabalho que ela chama,
tira do que o teto deixa após o gasto e do que outras etapas em andamento contêm, e
nunca mais que seu próprio `max_cost_usd`. Uma etapa que encontra o resto contido por seus
irmãos espera e pergunta novamente, um pouco depois cada vez, em vez de receber
o restante inteiro. Uma contenção termina quando a etapa que a tomou se resolve.

Etapas de IA irmãs
executam lado a lado sob um orçamento de execução apenas quando cada uma tem seu próprio `max_cost_usd`:
uma etapa sem um contém tudo o que resta, então seus irmãos esperam até que ela
se resolva.

Quantas ramificações executam de uma vez é definido pelo worker, não pela execução. Não há
limite por execução, então as ramificações de uma execução podem tomar todo slot de fluxo de trabalho de um worker,
`WORKER_WORKFLOW_CONCURRENCY` (cinco por padrão, veja
[Configuração](configuration.md)), e o resto enfileira. Uma execução pela qual alguém está esperando
vai à frente de uma que começou por si. Uma dispersão de muitas ramificações em uma execução
portanto desacelera outras execuções naquele worker; mantenha-a tão larga quanto o trabalho precisa.

## Retorno de validação { #validation-feedback }

O editor verifica o grafo conforme você edita. Antes de testar, etapas incompletas carregam um indicador neutro de configuração e a tela diz **Concluir configuração** (terminar configuração). Abra o indicador para ver a lista de verificação e pular para uma etapa. O resumo ao lado da tela lista os mesmos problemas — atenuados até que um teste ou uma publicação seja tentado, âmbar depois — e clicar em um abre sua etapa. Testar ou publicar revela erros, e deixar um campo obrigatório vazio mostra sua mensagem inline. A publicação permanece bloqueada até que todo problema de validação seja resolvido.

As configurações de uma etapa permanecem curtas. O que a etapa precisa, e o que quer que você já definiu, aparece
de uma vez; configurações opcionais ainda em seus padrões esperam atrás de um botão que as conta
- **3 more options** (mais 3 opções) — que as traz para fora acima de si até **Fewer
options** (menos opções), e como a etapa executa espera sob **Configurações**.
Um valor obrigatório que você ainda não deu não é sinalizado ao lado de seu campo até que você
deixe aquele campo ou tente executar ou publicar: a marca da etapa na tela o diz
desde o início. Uma descrição que apenas repete o nome de seu campo
é uma dica no nome em vez de uma linha sob o campo.

As mensagens informam a falha específica: uma entrada obrigatória sem valor, uma entrada
definida por mais de uma fonte, uma conexão cujas portas carregam formas diferentes, uma
etapa que não pode ser atingida a partir do início, um loop de volta a uma etapa anterior, um
valor que lê uma etapa que não executou em todo caminho que a alcança, ou uma
conexão que cruza para dentro ou para fora do corpo de um loop.

!!! info "A verificação do editor é uma pré-visualização; a publicação é a autoridade"

    A validação no editor é um espelho rápido das regras que o servidor impõe.
    Ela existe para capturar um problema enquanto você está olhando para ele, mas ela nunca é a
    última palavra: a publicação reexecuta a validação completa no servidor, e um
    problema que o editor perdeu é apresentado da mesma forma, contra o nó ou campo
    ao qual ele pertence.

## Salvamento automático e o banner de conflito de revisão { #autosave-and-the-revision-conflict-banner }

Seu rascunho salva a si mesmo. Uma pausa curta após você parar de editar escreve o grafo atual,
e o status sob o título, após suas tags, o reflete — **Alterações não salvas** enquanto um
salvamento está pendente, **Saving…** (salvando…) enquanto ele executa, **Saved** (salvo) uma vez que ele chega, e **Save
failed — will retry** (salvamento falhou — tentará novamente) se ele não fez.

Cada salvamento é escrito contra a revisão que você abriu, então um rascunho editado em dois
lugares de uma vez não pode sobrescrever silenciosamente. Quando isso acontece, o editor levanta um
banner intitulado **Someone else also edited this workflow** (alguém mais também editou este fluxo de trabalho): *They saved changes while you were editing. Keep your changes, or load
their version and lose your unsaved edits.* (Eles salvaram alterações enquanto você estava editando. Mantenha suas alterações, ou carregue
a versão deles e perca suas edições não salvas.) Você escolhe:

- **Keep my changes** (manter minhas alterações) — mantenha sua versão e escreva-a sobre a salva em outro lugar.
- **Load their version** (carregar a versão deles) — descarte suas edições não salvas e receba o rascunho salvo mais recente.

## Publicar uma versão e histórico de versões { #publishing-a-version-and-version-history }

Configurar autoridade sem supervisão requer uma sessão de membro: publicar um gatilho de webhook, agendamento, tabela, formulário, GitHub, e-mail ou canal, habilitar sua exposição, rotacionar seu segredo ou link de formulário, alterar seu agendamento, e escolher um fluxo de trabalho de erro. Chaves de API da organização podem publicar fluxos de trabalho manuais, iniciar execuções permitidas e pausar automação; elas não podem reter a autoridade de usuário de seu emissor para eventos futuros. Para instalações pré-release com automação existente, republique a partir de uma sessão de membro confiável; linhas históricas não registram a procedência da chave de publicação.

Etapas MCP impõem a visibilidade atual da conexão, acesso de grupo/recurso e `allowed_tools` na publicação e no despacho. Uma lista de permissões vazia não permite nenhuma ferramenta. Retirar acesso após a publicação recusa a execução antes que credenciais sejam lidas ou um servidor seja contatado.

A extração DOCX transmite XML de documento e para no orçamento de caracteres configurado, com expansão e aninhamento de arquivo limitados. Ela não constrói a árvore completa do documento antes de impor aquele orçamento.


O histórico de versões carrega 50 entradas de metadados por vez; **Mais** solicita versões mais antigas.
A API aceita `before` e `limit` (1–100), retornando `next_before`
até que não haja versões mais antigas. Grafos são buscados apenas ao abrir uma versão.
Uma página falhada pode ser repetida enquanto preserva entradas já carregadas.

**Publicar** congela o rascunho atual como uma versão imutável que executa — uma
versão nunca é alterada após ela ser criada. A caixa de diálogo de publicação informa a versão que ela faz e recebe uma
**Release note** (nota de versão) opcional descrevendo o que mudou; quando o rascunho não mudou desde a versão ativa,
ela diz isso primeiro. Se o grafo ainda tiver
problemas, a publicação é bloqueada com **Fix the problems below before
publishing** (corrija os problemas abaixo antes de publicar), então uma versão que não validaria nunca é criada.

Algumas coisas valem uma olhada sem estarem erradas, e um sinal âmbar na etapa as marca:
um resultado **Ask for approval** (pedir aprovação) que não leva a lugar nenhum, ou uma etapa que decide
entre saídas quando nenhuma delas leva a qualquer lugar. A execução simplesmente termina lá. A
caixa de diálogo de publicação as lista também, mas elas nunca bloqueiam uma execução de teste ou uma publicação.

Publicar não termina sua edição. O rascunho continua existindo independentemente de
qualquer versão publicada, então você continua editando-o imediatamente. **Versions** sob **Mais** no
cabeçalho do editor abre toda versão publicada com sua nota de versão, a ativa
marcada **Live** (ativa). **View** (visualizar)
abre uma versão passada somente leitura — uma versão publicada é somente leitura, e para fazer
alterações você continua editando o rascunho.

Para voltar a uma versão publicada, abra-a com **View** e escolha **Restore to
draft** (restaurar para rascunho). Após você confirmar, o rascunho recebe o grafo daquela versão, e o que quer que estivesse
não publicado no rascunho é descartado. A própria versão não muda, e
nada é publicado até que você publique o rascunho novamente. Desfazer começa novamente a partir do
grafo restaurado. Se alguém alterou o rascunho desde que você o abriu, a restauração é
recusada com o mesmo banner de conflito que um salvamento levanta, em vez de descartar a
edição deles. Restaurar precisa de `workflows:edit` no fluxo de trabalho, e um fluxo de trabalho arquivado
não pode ser restaurado. Cada restauração é registrada no [registro de auditoria](governance.md) como
`workflow.version_restored`.

**Compare with draft** (comparar com rascunho) na pré-visualização de uma versão desenha a versão e o rascunho em
uma tela: cada etapa que o rascunho adicionou, alterou ou removeu é marcada em seu cartão,
e a lista ao lado dela informa toda etapa alterada com o que mudou nela — uma
configuração, uma entrada, seu nome, nota ou versão, se ela está desligada, e
o que ela faz quando ela é lenta ou falha. Mover uma etapa e dados de teste fixados não são
alterações. **Show this version** (mostrar esta versão) volta à versão sozinha.

## Configurações de fluxo de trabalho { #workflow-settings }

**Configurações** agrupa temporização e tratamento de erro, histórico de execuções e retenção, e limites em seções expansíveis. Seções com valores não padrão começam abertas. A página de execuções começa com histórico; **Live performance** (desempenho dinâmico) expande estatísticas para execuções publicadas. Runs (execuções) e Logs (registros) mantêm controles secundários sob **Filters**. Um filtro de execução recusado em um link abre seu campo e erro automaticamente.

Tanto o histórico em todos os fluxos de trabalho quanto o histórico para um único fluxo de trabalho
mostram um ID de execução curto. Selecione-o para abrir a execução. Use o botão de copiar em uma linha de histórico
ou no cabeçalho de detalhes da execução para copiar o UUID completo.

Resultados inline retidos têm tetos compartilhados: `WORKFLOW_RUN_MAX_INLINE_RESULT_BYTES` (64 MiB por execução) e `WORKFLOW_ORG_MAX_INLINE_RESULT_BYTES` (1 GiB em execuções retidas). Reservas contam resultados compactos de tentativa, inclusive saídas sintéticas de loop, e possíveis cópias de execução/webhook/erro. Elas não medem armazenamento físico PostgreSQL nem substituem política de armazenamento de toda a implantação. Registros pequenos de falha terminal podem exceder uma permissão cheia para que a execução possa fechar. `WORKFLOW_INLINE_RESULT_LIMIT` não pode ser contornado por roteamento de erro; taxas incorridas sobrevivem e efeitos não são repetidos automaticamente. Um tratador pode já ter agido quando seu resultado é recusado. Use referências de arquivo ou configure retenção de histórico para liberar reservas.

Um agente retomado mantém o mais restrito de seu teto de vida útil em espera e a quantia já gasta mais os fundos restantes atuais do fluxo de trabalho. Gasto por ramificações irmãs enquanto a aprovação está pendente não pode restaurar a margem antiga. Cada caso de avaliação consome uma permissão de execução de fluxo de trabalho, inclusive casos dentro de um lote; casos esgotados são registrados como recusados. A primeira reserva da solicitação HTTP é creditada ao seu primeiro caso.

Saídas fixadas importam referências de arquivo aninhadas após verificações atuais de acesso. Admissão e retenção compartilham o bloqueio de ciclo de vida de arquivo: uma importação confirmada protege seu produtor, e a retenção verifica novamente referências após esperar por aquele bloqueio. Exemplos recentes do editor mantêm os dados da execução mais nova apesar de respostas mais antigas atrasadas; colar preserva notas, e alterações mistas de nota/etapa se aplicam juntas.

A migração `0231_workflow_result_bytes.py` preenche contadores a partir de texto JSON não compactado existente, conservadoramente em relação a novas reservas compactas. Pare escritores de API e worker durante este preenchimento. Históricos existentes acima do limite são preservados, mas bloqueiam resultados grandes adicionais até limpeza ou um aumento de limite configurado. Isso não reconstrói conteúdo já excluído.

Reservas de payload retido também incluem a entrada inicial de uma execução, seu snapshot de rascunho em modo de teste e cada payload de retomada de Wait armazenado. Admissão e retomada reservam esses bytes antes de escrever ou acordar etapas; uma recusa retorna `WORKFLOW_INLINE_STORAGE_LIMIT` (429). Links de retomada autenticam antes de ler um corpo. A migração `0232_workflow_input_bytes.py` adiciona esses payloads existentes aos contadores, preservando resultados e taxas. Pare escritores de API e worker durante o preenchimento; uma organização existente acima do limite deve limpar histórico retido ou levantar seu limite antes de admitir mais dados.

Rascunhos armazenados, versões publicadas e importações retidas protegem os arquivos que eles referenciam da retenção. Excluir um fluxo de trabalho produtor é recusado enquanto outro fluxo de trabalho ainda referencia seus arquivos; remova aquelas referências ou arquive-o. Edições de registro, admissão, importações e limpeza usam o mesmo bloqueio de ciclo de vida da organização. A exclusão verifica dependências de execução entre fluxos de trabalho antes de remover gatilhos e tenta desregistrar hooks do GitHub por meio da integração de conta existente; falhas de limpeza do provedor permanecem visíveis em registros.

Combine by key (combinar por chave) aceita valores escalares de junção e recusa listas ou objetos sem novas tentativas. A criação de caso de avaliação serializa o teto de casos e a alocação de posição. Os totais do painel incluem todo fluxo de trabalho visível, mesmo além de 500, e uma execução terminal atualiza sua lista de arquivos independentemente de quando suas etapas chegaram.

Importações aninhadas são deduplicadas por ID de arquivo e limitadas por `WORKFLOW_GRAPH_MAX_BINDINGS` antes da validação do banco de dados.

Uma execução de fonte permanece enquanto uma nova tentativa está ativa ou outra execução retida importa um de seus arquivos. Terminar uma nova tentativa não invalida arquivos que suas etapas posteriores ainda referenciam.

**Configurações**, sob **Mais** no cabeçalho do editor, contém com o que um fluxo de trabalho é executado em vez de
o que ele faz. As configurações são do fluxo de trabalho, não de uma versão: uma alteração se aplica
a toda execução iniciada após ela, e a publicação as mantém.

- **Timezone** (fuso horário) — a expressão cron de um agendamento é lida nele, através do horário de verão
  também, e uma etapa **Date & time** (data e hora) que não referencia fuso horário escreve nele. Uma
  execução mantém o definido quando ela começou. UTC quando não definido. O campo diz que horas
  são lá agora, e recusa uma zona que o navegador não conhece.
- **Default deadline** (prazo padrão) — o prazo que uma execução recebe quando o que quer que a inicie não referencia
  nenhum.
- **Error workflow** (fluxo de trabalho de erro) — um fluxo de trabalho publicado começando a partir de **On failure of a
  workflow** (na falha de um fluxo de trabalho), iniciado uma vez quando uma execução falha. Veja
  [Quando outro fluxo de trabalho falha](#when-another-workflow-fails).
- **Keep runs for** (manter execuções por) e **Keep runs that succeeded** (manter execuções que sucederam) — uma varredura diária remove uma execução
  e os arquivos que ela armazenou aquele número de dias após ela terminar, e uma execução sucedida no dia
  seguinte quando execuções sucedidas não são mantidas. Não definido, execuções são mantidas para sempre.

**Limits** (limites) limitam o que suas execuções fazem de uma vez e gastam, acima dos próprios limites de cada etapa -
o teto de custo de uma etapa de agente entre eles:

- **Runs under way at once** (execuções em andamento de uma vez) — uma execução real iniciada além dele é recusada com `429` até que
  uma termine. Um remetente de webhook ou do GitHub é informado para tentar novamente, um agendamento espera por seu
  próximo tique, e um evento de tabela ou uma resposta de formulário além dele é recusado. Uma caixa de correio é lida
  novamente um minuto depois, qualquer que seja seu intervalo, então a mensagem espera a execução
  terminar — a menos que as execuções que contêm o limite estejam esperando por uma aprovação: a mensagem é
  então pulada para este fluxo de trabalho e o registro de auditoria a registra
  (`workflow.mail_message_skipped`). Execuções de teste não são contadas nem seguradas.
- **Most one run may spend** (máximo que uma execução pode gastar) — o próprio orçamento da execução, o mais restrito dele e o da
  versão: uma execução que o alcança para antes de sua próxima etapa, sem orçamento.
- **Most its runs may spend a month** (máximo que suas execuções podem gastar por mês) — contado sobre o mês de calendário em UTC,
  execuções de teste incluídas. Uma vez alcançado, nenhuma execução começa — `402` — até que o mês vire
  ou o orçamento seja levantado. A página de execuções mostra o gasto do mês contra ele.

Pela API, `PUT /api/v1/workflows/{id}/settings` os substitui.

A retenção de histórico remove conteúdos e arquivos de execução, mas retém quantias sem conteúdo
e datas/horas de admissão para contabilidade de orçamento mensal. Excluir histórico não pode
reabastecer o orçamento mensal do fluxo de trabalho. Taxas excluídas antes que esta contabilidade fosse
introduzida não podem ser reconstruídas.

## Executar um fluxo de trabalho { #running-a-workflow }

**Testar rascunho** no cabeçalho do editor executa o rascunho de imediato, nunca a versão
publicada — `Ctrl`/`Cmd` + `Enter` também — pedindo primeiro os campos que um gatilho Manual ou de API declara. A execução então
aparece no canvas conforme acontece. Uma pílula no canto de cada etapa diz onde ela está -
**Pending**, **Starting**, **Running** com um tempo correndo, **Waiting**, **Failed**,
**Needs attention**, **Skipped** ou **Not reached** — e uma etapa que teve sucesso mostra
quanto tempo levou. O fio que entra numa etapa em execução se move, o caminho percorrido fica verde,
e um ramo que a execução não tomou esmaece. Uma etapa que falhou mostra seu erro sob seu
cartão e treme uma vez. Uma conexão diz quantos itens passaram por ela quando a etapa
anterior entregou uma lista, e uma barra na parte inferior diz como a execução está, com
**Open run** para a página dela. Enquanto a execução continua, o quadrado ao lado de **Testar rascunho** a para,
sem fazer pergunta alguma. O canvas mantém a execução depois que ela termina, e editar o
rascunho mantém os estados das etapas: uma etapa editada desde a execução, ou adicionada, não mostra nenhum, e
a barra diz **Draft changed since last run**, ainda com **Open run**. Mover um cartão,
renomeá-lo ou fixar dados não conta como edição.

Quando uma execução de teste falha, a barra oferece **Continue**. Ela inicia uma execução de teste do
rascunho atual a partir da etapa que falhou: as etapas anteriores a ela que você não alterou
desde então entregam o que produziram na execução que falhou, lendo **Reused**, e a etapa que
falhou e tudo depois dela executam. Assim você corrige uma etapa e continua a partir dela sem executar
as anteriores de novo.

Etapas que decidem a rota — um ramo, um loop, uma aprovação,
uma decisão — executam de novo, então uma aprovação pergunta de novo e uma decisão pode tomar outro
caminho. Uma falha dentro de um loop continua a partir do loop.

Um loop antes da etapa que falhou
executa todo o seu corpo de novo para cada item, então um e-mail, uma requisição ou uma escrita em tabela
dentro dele acontece de novo; uma edição dentro do corpo de um loop conta como edição do loop. **Continue** não é oferecido quando
o próprio gatilho falhou ou a entrada da execução contém um arquivo. **Testar rascunho** sempre executa
desde o início, e **Retry from failed step** reexecuta a própria versão da execução que falhou. Na
lista de execuções, uma execução continuada lê **Draft (test) · continued from** sua etapa.

Uma etapa que esperou e continuou conta uma tentativa, não duas. **Testar rascunho** espera enquanto uma edição ainda está salvando, e diz por que não pode
executar enquanto o rascunho tem problemas.

**Execuções** no cabeçalho do editor, e o ícone de execuções no cartão de um fluxo de trabalho, abrem suas
execuções, mais recentes primeiro, cada uma com seu status, se executou o rascunho ou a versão publicada,
o que a iniciou, quando, por quanto tempo e a que custo. **Start a run**
inicia uma manualmente: **Test the draft** executa o rascunho como está, e **Published
version** executa a versão ao vivo. Sua **Input (JSON)** é o que a etapa **Input** do fluxo de trabalho
entrega como `payload`.

Acima da lista, **How it ran** resume as execuções reais dos últimos 7, 30 ou 90 dias:
quantas executaram e quantas falharam, a parcela daquelas que terminaram que teve sucesso, o
tempo típico e o tempo dentro do qual 95 em 100 terminaram, e quanto custaram por dia. O
cartão de custo também dá o gasto deste mês, execuções de teste incluídas, contra o orçamento mensal do fluxo de trabalho,
em vermelho uma vez que ele é gasto. **By step** lista de onde vieram o tempo, o custo
e as falhas, mais custoso primeiro. Pela API, é
`GET /api/v1/workflows/{id}/stats?days=30`.

Quando o fluxo de trabalho pediu aprovação a uma pessoa naquele período, **Aprovações** resume como
elas decidiram: **Approved as proposed**, **Edited before approval** com a parcela mediana
do texto que as edições alteraram, **Rejected**, quantas solicitações **expired**, e o
**time to decide**, típico e 95 em 100. Uma tabela lista os mesmos números para cada
etapa de aprovação.

A janela é os mesmos dias, contados por quando a pessoa foi solicitada, e execuções de teste são
deixadas de fora. A parcela aprovada e a parcela aprovada como proposta (`acceptance_rate` e
`unchanged_rate` pela API; o cartão mostra a segunda) são das solicitações que
foram decididas, uma aprovação ou uma rejeição: uma solicitação que expirou ou foi cancelada com
sua execução nunca foi decidida, então é contada, mas não faz parte delas. Uma etapa que não pode ser
editada conta como aprovada como proposta. Os números declaram o que aconteceu e não o julgam.

Os números são por etapa e por dia, não por tipo de mensagem. Para comparar categorias, encaminhe
cada uma para sua própria etapa de aprovação.

Quanto uma edição alterou é medido uma vez, quando a pessoa decide, pelo mesmo avaliador
de [`text.compare`](reference/workflow-nodes.md#text-compare), por caractere: `0` quando
ela aprovou a proposta inalterada numa etapa que pode ser editada, até `1` quando
nada dela resta. Uma etapa que não pode ser editada, uma rejeição e uma expiração não têm
tal número. Uma edição decidida antes de as aprovações serem medidas também não tem e é deixada
fora da mediana em vez de contada como nenhuma alteração; quando nenhuma edição no período foi
medida, o cartão lê **Change not measured**.

Os mesmos números chegam pela API no bloco `approvals` das estatísticas. Em todos os
fluxos de trabalho que você pode ver, nas datas que você escolher, `GET
/api/v1/workflow-approvals/stats?from=2026-10-01&to=2026-10-31` dá os totais e os
cinco fluxos de trabalho com mais solicitações, e o cartão [**Approval
outcomes**](console.md#the-dashboard) do dashboard os mostra.

O cartão **Workflows** do dashboard soma o mesmo em todos os fluxos de trabalho que você pode
ver, no período para o qual o dashboard está definido: execuções, falhas, custo e os cinco
mais movimentados. Acima deles, conta as execuções esperando uma pessoa agora — uma aprovação ou uma
etapa que precisa de atenção — sempre que tenham começado. Pela API, é
`GET /api/v1/workflows/summary?from=2026-10-01&to=2026-10-31`.

Uma execução abre em sua duração, seu custo (um gasto abaixo de $0.0001 lê `<$0.0001`, não zero) e quantas etapas levou, depois o erro com que
terminou, se houver. Ao lado deles está o grafo que ela executou, desenhado como o editor desenha
uma execução: a pílula de cada etapa, suas tentativas e seu erro, e as etapas que ela nunca alcançou
esmaecidas. Somente uma página aberta enquanto a execução acontecia se move; uma aberta depois fica parada. **Open loop body** mostra as iterações de um loop da mesma forma.

A resposta da execução — seu texto, seu resultado estruturado, as passagens nas quais se baseou e quantos
arquivos fez, com o próprio JSON sob **Raw output** — e cada etapa que ela
tomou, iteração por iteração, ficam ao lado.

A lista contém as etapas que começaram, na ordem em que começaram. Falhas permanecem
visíveis mesmo se uma etapa falhou antes de começar. Outras etapas que nunca começaram ficam
no canvas; etapas puladas aparecem esmaecidas. Clicar na linha de uma etapa de loop mostra sua
entrada e saída naquela iteração.

Uma execução em andamento atualiza a cada poucos segundos. **Cancel run** impede que mais etapas sejam despachadas e retira trabalho enfileirado como temporizadores. Trabalho externo já iniciado pode continuar, incluindo trabalhos de sandbox. A execução cancelada lista etapas com tentativas pendentes e atualiza enquanto qualquer tentativa estiver em andamento. Ela mantém as etapas visíveis se o resultado delas for incerto.

Use **Arquivos** para baixar o que a execução armazenou, como uma página renderizada ou a saída de um script.

Quando um agente de fluxo de trabalho lhe faz uma pergunta, abra **Answer** a partir de
[Inbox](console.md#the-inbox) sob **All** ou **Urgent**. O link abre a execução
e foca o formulário de resposta da etapa em espera. Se várias etapas estiverem esperando, cada uma
tem sua própria entrada. Você também é notificado: a pessoa a quem uma pergunta é feita recebe uma
notificação **Workflow approvals and questions** que referencia o agente e o
fluxo de trabalho e abre a execução.

Uma execução esperando numa etapa [**Ask for approval**](reference/workflow-nodes.md#human-approval)
aparece em **Caixa de entrada** para seu aprovador e na aba **Aprovações** de Atividade.
Selecione **Review proposal** para abrir o documento e decidir a partir do diálogo de revisão.
Markdown abre como texto formatado. Quando a etapa permite edição, selecione **Editar**
para alterar o Markdown, ou edite uma proposta em texto simples diretamente. Use
**Restore original** ou **Show changes** antes de aprovar sua versão.

Enquanto uma execução espera por uma pessoa, sua página diz isso. Na lista de etapas, uma etapa em espera
lê **Waiting for a decision** ou **Waiting for an answer** sob seu tempo.
**Waiting on your decision**, acima do canvas, lista o que você pode decidir ali:
a solicitação de uma etapa **Ask for approval** ou de uma escrita por meio de
[**Call an MCP tool**](reference/workflow-nodes.md#mcp-call), e uma chamada de ferramenta na qual o
agente de uma etapa de agente parou. Essa última é a própria aprovação do agente, decidida
pelas pessoas que as configurações de aprovação do agente permitem, então ela também está na
aba **Aprovações**. Perguntas mantêm seu formulário de resposta abaixo.

A etapa então entrega `final`, `original` e `edited`, então
uma etapa posterior envia o que a pessoa aprovou. Um decisor que a etapa não referencia vê
a proposta somente para leitura, e uma solicitação decidida com uma versão alterada
mostra um selo **Edited** sob **Decided**.

Na própria execução, uma etapa de aprovação concluída abre com quem a decidiu e quando -
**Approved by** ou **Rejected by** a pessoa e o horário — somente a decisão e o horário
quando a conta não existe mais ou o leitor não pode listar membros — acima da saída da etapa. Quando o aprovador alterou a
proposta, **Show changes** compara as duas. Uma solicitação que expirou ou foi cancelada
com sua execução diz isso em vez disso.

Quando a etapa lista **Ways to approve**, a fila mostra um botão para cada uma, com o
rótulo que seu autor escreveu, no lugar de **Aprovar**; **Rejeitar** permanece. Cada forma é uma porta de saída
da etapa, então o fluxo de trabalho continua pela que o aprovador pressionou, e a
linha decidida a informa. Uma edição vai com qualquer botão que seja pressionado.

Na lista, um teste de todo o rascunho lê **Draft (test)**, um
[teste de uma etapa](#a-steps-data-pinning-and-testing-one-step) **Step test** seguido pelo nome da etapa, e uma
execução real **Published**. **Version** pode mostrar somente testes de etapa ou deixá-los de fora.

Uma execução iniciada a partir do console ou da API HTTP lê **Console or API**. **Status**, **Version**, **Started by** e **Started** (a última hora, dia, semana ou
30 dias) restringem as execuções, e a lista responde uma
página por vez; cada filtro é mantido no endereço, então uma lista filtrada pode ser
vinculada. **Execuções** na lista de fluxos de trabalho mostra as execuções de todos os fluxos de trabalho juntas. Na
página de uma execução, clicar numa etapa mostra sua **Input** e **Output** daquela execução. As linhas que o
[registro rápido](#quick-log) de uma etapa escreveu aparecem sob a etapa.

**Retry from failed step** inicia uma nova execução com a mesma versão e entrada. Ela reutiliza etapas concluídas e as chamadas concluídas de um bloco Python, então não precisa repetir suas escritas. Loops executam de novo e reutilizam etapas bem-sucedidas para cada item. Um link Resume é gerado de novo: o link de uma execução antiga não pode despertar esta execução. Uma etapa reutilizada lê **Reused**, nunca **Running**, com o tempo que levou na execução que a executou e um link para aquela execução; o resumo da execução conta as etapas reutilizadas. Uma etapa que entregou dados fixados numa execução de teste lê **Pinned**.

Uma etapa **Run an agent** que falhou mostra **Open agent run**, que abre a própria execução do agente com cada chamada de modelo e de ferramenta até a falha, e uma **Error reference** para citar ao perguntar sobre ela.

**Debug in editor** fixa
o que cada etapa fora de um loop entregou naquela execução nas etapas do rascunho, então uma
execução de teste começa de onde aquela execução estava. Pela API, `POST
/api/v1/workflow-runs/{id}/retry` tenta de novo, e `GET /api/v1/workflow-runs` aceita
`status`, `mode`, `triggered_by`, `created_after` e `created_before`.

**Resolve** é oferecido numa etapa que precisa de atenção enquanto sua execução ainda está ao vivo.
Uma etapa precisa de atenção quando pode ter agido e ninguém a viu terminar, ou quando ela
parou de esperar sem nada restante para despertá-la. O diálogo informa a etapa e diz
qual. **Run it again** enfileira a etapa para uma nova tentativa na mesma execução, e numa etapa
que pode ter escrito algo, ele avisa que fazê-lo pode fazê-lo duas vezes. **Treat it
as failed** é **Take its error route**, onde a etapa encaminha seus erros ou fica num
loop, ou **Fail the run**. Se a etapa relatou um resultado depois que desistiram dela,
**Use that result** continua a partir dele. Nada mais na execução é tocado, então seus
irmãos, aprovações e temporizadores continuam.

Somente a pessoa que iniciou a execução, ou um editor do fluxo de trabalho, pode resolver uma
etapa, e numa execução de teste somente um editor pode resolver uma etapa ou tentar a execução de novo. Uma execução cancelada
é tentada de novo somente pela pessoa que a iniciou ou um editor, as pessoas que poderiam tê-la
cancelado. Pela
API, é `POST /api/v1/workflow-runs/{id}/steps/{node_run_id}/rerun` com um `choice`, e a
decisão é auditada. Uma execução que foi cancelada, ou que falhou, não tem etapa para resolver:
**Retry from failed step** inicia uma nova execução. Uma etapa que terminou depois que sua execução
parou é marcada **Finished after the run stopped**, e uma nova tentativa a reutiliza.

### A página Logs { #the-logs-page }

**Logs**, sob **Mais** no cabeçalho do editor, lista o que os registros rápidos do fluxo de trabalho
escreveram em suas execuções, mais recentes primeiro: quando, a etapa, seu resultado e a mensagem. Restrinja
as linhas por **Step**, **Outcome** e **Written** (a última hora, dia, semana ou 30
dias), e pesquise a mensagem. Execuções de teste são listadas por padrão, já que um registro rápido
é mais útil durante os testes: o toggle **Test runs** ao lado da pesquisa as oculta.
**Last run only** mostra as linhas da execução mais recente que escreveu alguma, e acompanha uma nova
execução conforme ela começa. Alertas contam somente execuções reais, independentemente do que a página mostra. Para ver as linhas de uma
execução, cole seu id em **Run**, ou digite os primeiros
caracteres dele (pelo menos quatro); **Show only this run** numa linha o preenche, e
**See in Logs** na página de uma execução abre o registro filtrado para aquela execução. Uma linha abre a execução
que a escreveu. Na visualização da execução, as próprias linhas de cada etapa ficam sob ela, na ordem em que
foram escritas. Uma chave de API da organização com `workflows:view` também as lê, para
execuções de origem pública: veja [Ler o registro de um fluxo de trabalho](api.md#reading-a-workflows-log).

Novas linhas de Quick Log mostram nomes de etapa padrão no idioma do leitor, inclusive no dashboard. O grafo de execução salvo identifica nomes padrão, inclusive em linhas mais antigas. Rótulos personalizados e linhas cujo grafo salvo não mais identifica a etapa mantêm suas palavras armazenadas.

### Alertas { #log-alerts }

Um alerta avisa as pessoas quando o registro fica movimentado demais com algo. Abaixo da lista, o
cartão **Alerts** contém as regras de um fluxo de trabalho; **Add alert** abre uma. Uma regra tem um nome
e conta as linhas que correspondem:

- **Outcomes**: os resultados que contam, daqueles que o registro da etapa escolhida escreve, mais
  `error`. Uma linha que saiu por várias portas corresponde a cada uma delas.
- **Step**: uma etapa, ou cada etapa que registra.
- **Message contains**: palavras opcionais, correspondidas em qualquer caixa.
- **Occurrences** e **Within**: pelo menos esse número de linhas correspondentes (1 a 1000) em 5,
  15, 30 ou 60 minutos, 4 horas ou um dia.

Uma regra dispara no máximo uma vez por janela: depois que dispara, fica quieta pela duração de
sua janela, então conta de novo a partir daquele momento, e uma linha nunca é contada para dois
disparos. Somente execuções reais contam; as linhas de uma execução de teste nunca levantam um alerta. Um fluxo de trabalho
contém até 25 regras, e um toggle em cada uma pausa uma.

**Who is told** é o **owner** do fluxo de trabalho, com o qual uma nova regra começa, os
**admins** da organização, ou **specific people** que você escolhe; uma pessoa que deixou a
organização é pulada. Cada uma delas recebe uma notificação no sino e um e-mail, conforme
suas próprias [preferências de notificação](governance.md#alerts) permitem, e uma que não pode mais
ver o fluxo de trabalho não o vê mais. A notificação diz quantas linhas
corresponderam, e seu link abre a página Logs filtrada para a etapa e os resultados da regra. Uma
regra com um resultado que a etapa da versão ao vivo não tem é sinalizada na lista.

Qualquer pessoa que pode ver o fluxo de trabalho vê suas regras; quem pode editá-lo, por papel ou por uma
concessão nele, as adiciona, altera, pausa e exclui. As regras não fazem parte da
API pública.

## Iniciar um fluxo de trabalho de fora do console { #starting-a-workflow-from-outside-the-console }

Um fluxo de trabalho pode ter vários **gatilhos** independentes, por exemplo Manual, Webhook e Schedule. Adicionar um gatilho mantém os inícios existentes e suas conexões. Cada execução escolhe um início e segue somente seu ramo acessível; ela nunca espera outro gatilho disparar. Uma etapa compartilhada pode ler somente dados disponíveis de cada início que a alcança. Normalize entradas separadamente antes de compartilhar etapas quando seus payloads diferirem.

Publicar ativa cada entrada não assistida configurada como o publicador. Há no máximo um de cada tipo não assistido por fluxo de trabalho. Republicar preserva endereços e credenciais para nós retidos e remove registros excluídos. **Trigger** sob **Mais** mostra cada início publicado e seus controles. O toggle **Active** do cabeçalho pausa ou retoma todos os registros. **Testar rascunho** permite escolher um início; requisições de API podem passar `entry_node_id`, mas requisições reais podem selecionar somente entradas Manual/API, nunca um gatilho não assistido.

Uma versão que começa de **Manual** ou **API request**, ou de nenhum gatilho, é iniciada por quem pode executá-la, como si mesmo: **Start a run** sob Runs, a
[API HTTP](api.md#running-a-workflow) ou um WebSocket. Cada execução é verificada, cobrada
e auditada como uma iniciada aqui. Essas portas não iniciam nenhum outro gatilho, e cada
outro gatilho tem uma porta própria. Uma execução de teste do rascunho aceita qualquer gatilho, e
**Start a run** a abre numa entrada no formato daquele gatilho.

**Manual** é o gatilho que uma pessoa inicia com **Testar rascunho**; **API request** é aquele que um sistema chama, e **Trigger** mostra seu endpoint e uma requisição de exemplo. Dê a qualquer um seus **Input fields** e uma execução pede o que precisa: **Testar rascunho** e **Start a run** mostram um formulário com uma caixa por campo em vez do JSON, digitado conforme o
campo é, e uma chamada de API cuja entrada não se encaixa é recusada com os campos que
estão errados. Veja [core.input](reference/workflow-nodes.md#core-input).

Onde não há campos de entrada, o diálogo pede JSON. Um erro informa sua linha, sua
coluna e como corrigi-lo, e **Format JSON** arruma o que você digitou. Com campos, cada
caixa mostra seu tipo. O diálogo começa com a entrada do seu último teste. **Keep this input
for test runs** a fixa no gatilho, então **Testar rascunho** então começa de imediato com os
valores mantidos. Ele pergunta de novo quando a entrada mantida contém um arquivo ou o servidor a recusa.
**Change test input** no popover de etapas fixadas abre o diálogo de novo.

Para objetos e arrays aninhados, configure um JSON Schema Draft 2020-12 opcional
`input_schema` em **Manual**, **API request** ou **Called by a workflow** em vez
de campos simples. O schema é salvo com a versão publicada, e cada execução
deve satisfazer o contrato daquela versão antes de começar. Chamadores de API e MCP podem
inspecionar o mesmo contrato antes de enviar a entrada. Veja
[Contratos de entrada JSON Schema](reference/workflow-nodes.md#json-schema-input-contracts)
para configuração, referências e erros de validação. Entradas de campo simples existentes
e fluxos de trabalho sem um contrato mantêm seu comportamento.

### A partir do chat { #from-the-chat }

O seletor do chat de quem responde lista, abaixo dos agentes, os fluxos de trabalho publicados
que começam de **Chat message**. Com um escolhido, cada mensagem inicia uma execução dele,
e o gatilho entrega às etapas depois dele a mensagem como `prompt`, com o
`conversation_id` e o `user_id` de quem a enviou. O fio mostra um cartão com
o status da execução e um link para suas etapas, e a resposta do fluxo de trabalho o segue uma vez
que a execução termina.

A resposta é escrita na conversa quando a execução termina, esteja ou não o
chat ainda aberto, então reabrir a conversa a lê de volta. Uma execução escreve na
conversa a partir da qual foi iniciada e em nenhum outro lugar: alcançar qualquer outra pessoa exige
uma etapa HTTP ou de notificação no grafo.

**Open chat** no cabeçalho do editor tenta um rascunho que começa de uma mensagem de chat
sem sair dele. Cada mensagem enviada no painel inicia uma execução de teste do
rascunho com aquela mensagem, a execução abre no canvas, e sua resposta — o
texto da etapa Output — aparece sob a mensagem. As execuções são execuções de teste sem
conversa para responder, então nada dito no painel chega a um chat real.
**Novo chat** recomeça com um novo id de conversa.

### Por um WebSocket { #over-a-websocket }

`/api/v1/ws/workflow-runs` inicia uma execução e transmite seus eventos, ou acompanha uma
já em andamento. Um cliente que perdeu sua conexão reconecta com o cursor do
último evento que viu e retoma exatamente onde parou. Eventos são escritos antes
de serem enviados, então nada se perde e nada executa duas vezes. O socket verifica novamente a
sessão e o acesso do membro antes de cada frame e cada leitura do fluxo.
Os frames estão em [A API HTTP](api.md#following-a-run-over-a-websocket).

### Fontes de webhook reutilizáveis { #reusable-webhook-sources }

O seletor de fonte vincula a **Event sources**, que também está disponível na barra lateral. Novas credenciais de fonte são selecionadas ou criadas no Vault: `api_key` visível à organização para chaves de assinatura e tokens, ou `webhook_credentials` para Basic Auth de entrada. O fluxo de trabalho mantém somente seu vínculo de fonte; a rotação de credenciais fica no Vault.

Novas etapas **Webhook** no editor de fluxo de trabalho começam pedindo que você escolha ou crie uma fonte de eventos. Rascunhos podem ser salvos e testados com JSON colado antes que uma fonte seja selecionada, mas publicar exige uma fonte ou uma escolha explícita de **Dedicated endpoint**. Escolha um endpoint dedicado quando o remetente precisa de uma resposta síncrona. Etapas dedicadas existentes mantêm suas configurações e URLs.

Num gatilho **Webhook**, escolha uma **Event source** existente ou crie uma. Publicar inscreve aquela entrada específica de fluxo de trabalho na fonte; publicações posteriores mantêm a inscrição quando a fonte e a entrada estão inalteradas. Dê aos remetentes a URL de webhook da fonte, não uma URL para a entrada do fluxo de trabalho. A fonte contém as credenciais, fora da definição do fluxo de trabalho. Suas outras rotinas e fluxos de trabalho recebem os mesmos eventos autenticados independentemente. [Fontes de eventos](triggers.md#reusable-event-sources) explica a URL, provedores, autenticação, permissões, pausa e retenção.

Você pode substituir uma fonte que não pode mais usar por uma que pode usar; a inscrição ao vivo muda na publicação. Fixar uma amostra altera o rascunho do fluxo de trabalho e exige acesso de edição.

Qualquer pessoa que pode inspecionar as execuções deste fluxo de trabalho pode ver payloads entregues em seu histórico, mesmo se a fonte for privada. Compartilhar o fluxo de trabalho depois pode expor payloads de execuções anteriores. Isso não concede acesso para escutar a fonte ao vivo.

Escolha **Listen for event** para capturar o próximo evento autenticado na URL da fonte ao vivo configurada. A janela dura dois minutos; amostras temporárias duram dez minutos e respeitam o limite de fixação de 64 KB. **Inscritos ativos ainda executam.** A captura não adiciona uma execução nem altera o processamento de entrega. JSON de exemplo colado é uma alternativa, e salvar ou publicar nunca exige uma amostra.

A amostra do gatilho selecionado permanece `{body, delivery_id}`. Fixe-a e use os vínculos de campo e testes de etapa existentes; nós a jusante podem consumir o JSON diretamente. Com várias entradas, capture e fixe o nó Webhook pretendido explicitamente.

Testar um ramo Manual ou usar JSON fixado não precisa de **Usar** na fonte de webhook. Publicar um fluxo de trabalho que se inscreve na fonte e escutar eventos ao vivo ambos exigem **Usar**.

Uma fonte compartilhada confirma recebimento durável assincronamente. Publicar recusa uma entrada de fonte compartilhada cujo ramo acessível contém **Respond to webhook**. Escolha um endpoint de fluxo de trabalho dedicado quando o remetente precisa do status, cabeçalhos ou corpo síncronos daquele nó. URLs de endpoint dedicado, credenciais, detecção de duplicatas e comportamento de resposta permanecem inalterados.

### Um webhook ou um agendamento { #a-webhook-or-a-schedule }

Um gatilho **Webhook** obtém seu endereço e **signing secret** na primeira vez que uma
versão com ele é publicada. A publicação mostra o segredo uma vez, e publicações posteriores
do mesmo nó mantêm ambos; um nó de webhook excluído e adicionado de novo obtém um
novo endereço. O remetente assina o corpo exato da requisição com o segredo, HMAC-SHA256
em `X-Signature-256`, e referencia cada entrega em `X-Delivery-Id`; os próprios cabeçalhos do GitHub
também funcionam. O gatilho entrega o JSON da entrega como `body`, com seu
`delivery_id`. Uma nova tentativa que repete um id é respondida com a primeira execução e não inicia
nada, porque o id é registrado com a execução que ele admitiu, numa transação.

O id não faz parte do que o remetente assina, então a mesma requisição assinada sob outro id
dentro de 24 horas também é uma cópia: ela é respondida com a primeira execução e não inicia nada,
qualquer que seja dos dois cabeçalhos de assinatura que a carregue. Conteúdo idêntico enviado de novo depois de 24
horas inicia uma execução. Um remetente que envia o mesmo corpo mais frequentemente de propósito faz cada um
diferir, com seu próprio id ou horário no corpo, ou assina o horário: com
`X-Signature-Timestamp` (segundos Unix), a assinatura cobre `{timestamp}.{body}` e é
recusada a mais de cinco minutos do relógio do servidor.

Entregas admitidas antes que resumos assinados fossem registrados mantêm a deduplicação por ID de entrega. Suas cópias assinadas sob um ID diferente não podem ser reconhecidas a partir daquelas linhas mais antigas; a detecção de cópia baseada em assinatura começa com entregas registradas pela nova versão.

Um gatilho **Schedule** executa a cada certo tempo, diariamente num horário definido ou numa expressão cron,
no fuso horário do fluxo de trabalho (UTC a menos que suas **Configurações** nomeiem outro)
e no máximo uma vez por minuto. Ele dispara no seu tick, não na varredura do minuto seguinte
depois dele. Sua **Input** é com o que cada execução
começa, entregue como `input` ao lado do `fired_at` do tick. Um tick que
encontra a última execução ainda em andamento é pulado em vez de empilhar uma segunda execução atrás
dele, e um tick que a cota de admissão recusa espera o próximo.

Ambos executam como o membro que publicou a versão, e o acesso daquele membro é
verificado de novo a cada disparo. Um webhook cujo membro não pode mais executar o fluxo de trabalho
recusa suas entregas, e tal agendamento é desligado e registrado na
trilha de auditoria. **Pause** na folha **Trigger** para qualquer um sem uma publicação, e
**New secret** substitui o segredo de um webhook; o antigo para de verificar de imediato.

Corpos de webhook são limitados durante a transmissão, mesmo sem Content-Length. Entregas de teste
param no limite de fixação de 64 KB; entregas ao vivo de webhook e do GitHub usam
`WORKFLOW_RUN_MAX_INPUT_BYTES`. Uma etapa Respond to webhook usando status 204, 205 ou
304 não envia corpo, como o HTTP exige, enquanto preserva seus cabeçalhos permitidos.
A conversão de imagem PDF recusa documentos com mais de 2.000 páginas antes de enumerar seus
tamanhos de página, mesmo quando somente uma página foi solicitada.

### Quando um registro de tabela é adicionado, alterado ou excluído { #when-a-table-record-is-added }

Um gatilho **Table record** referencia uma tabela, os `events` de registro nos quais ele começa — adicionado,
alterado, excluído — e filtros no registro como ele foi adicionado ou alterado para, ou como ele
era antes de sua exclusão, a partir do console, da API, de um agente ou da etapa de tabela de outro fluxo de trabalho.
Uma alteração o inicia somente quando uma coluna escolhida mudou, quando as
colunas da tabela são escolhidas.

Ele entrega o registro: seu `record_id`, o `event`, seus `values` por id de coluna, os
mesmos valores como `fields` por rótulo, uma escolha como o rótulo de sua opção, `before` e as
colunas `changed` para uma alteração ou uma exclusão, e o `author_id` de quem fez isso.
Publicá-lo precisa de acesso de leitura à tabela, e nada feito antes da publicação
o inicia.

Uma execução iniciada dessa forma carrega a cadeia de gatilhos pela qual veio, então um fluxo de trabalho
que escreve de volta numa tabela cujo gatilho o iniciou é bloqueado em vez de
entrar em loop.

Os próprios **Triggers** da tabela listam os fluxos de trabalho que começam a partir dela, os pausam e
retomam, e mostram o que cada um decidiu sobre cada registro. Veja
[Virtual Tables](virtual-tables.md#triggers).

### A partir de um formulário { #from-a-form }

**Testar rascunho** abre uma prévia de formulário autenticada para um único gatilho Form. Sua URL inclui o nó de entrada para que formulários independentes permaneçam distintos. Enviar usa o rascunho salvo e inicia uma execução de teste com as respostas inseridas; abra aquela execução para inspecionar seu resultado. Pré-visualizar não publica um link público. Um leitor pode inspecionar a página, mas não pode executar um rascunho.

A etapa Form mostra links de teste e publicados ao lado de sua configuração. **Appearance** controla o destaque, a largura de página padrão ou larga, e o layout em cartão ou simples. **Preview appearance** usa o mesmo renderizador que a página pública. Descrições suportam Markdown; campos de entrada, texto do botão e a mensagem de sucesso permanecem configuráveis. Execuções de teste ainda podem executar as ações do fluxo de trabalho.

Um gatilho **Form** dá ao fluxo de trabalho uma página pública: um título, uma descrição e uma
caixa por campo que ele declara, digitado como os campos de **Manual** são, com suas próprias palavras no
botão e depois de enviar. Publicar cria a página, e **Trigger** mostra seu
link para copiar ou abrir. Qualquer pessoa com o link o preenche, sem entrar, e
cada resposta que se encaixa nos campos inicia uma execução como o membro que publicou o
formulário. As etapas depois dele leem as respostas como `payload`, e a página de execuções diz que um
formulário a iniciou.

O link é a única credencial da página e sobrevive a cada publicação do mesmo nó.
**New link** o substitui, e o antigo então responde como se não houvesse formulário;
pausar o gatilho fecha a página. Respostas que não se encaixam são nomeadas na página
e não iniciam nada, uma caixa oculta captura scripts, e cada formulário aceita no máximo
`RATE_LIMIT_FORM_SUBMISSIONS_PER_MINUTE` respostas por minuto. Veja
[trigger.form](reference/workflow-nodes.md#trigger-form).

Num gatilho Form, use **From the form's link** para ler o parâmetro de consulta com
o nome do campo. **Filled in from the link** permite ao visitante editar o valor.
**From the link, without a box** o envia sem mostrar o campo. Um campo oculto
deve ser opcional. O formulário omite valores ocultos inválidos.

Por exemplo, `/f/<link>?offer=review&utm_source=newsletter` passa uma oferta
e uma tag de campanha. Qualquer pessoa pode editar um link. Trate esses valores como qualquer outra
resposta de um visitante.

Uma [página publicada](artifacts.md#public-form) pode declarar o formulário e enviar para ele a partir de seu
link público ou um embed. Seus valores passam pelas mesmas verificações e contam contra a mesma
cota, a execução começa como o mesmo membro, e seu `source` referencia a página.

### A partir do GitHub { #from-github }

Um gatilho **GitHub** inicia o fluxo de trabalho quando algo acontece num repositório:
uma issue, um comentário, um pull request ou sua revisão, um push, uma release ou uma execução do Actions
- o que **Starts on** nomear, e somente as **actions** listadas, como
`opened`, quando houver alguma. Publicar lhe dá seu próprio endereço e segredo de assinatura. Com
**Set up the webhook for me** ligado e a conta GitHub da organização conectada
com permissão para gerenciar webhooks, a publicação registra o hook no repositório
e o registra de novo a cada publicação posterior; caso contrário, ela mostra o segredo uma vez,
para colar com o endereço de **Trigger** em **Configurações >
Webhooks** do repositório.

Cada entrega que o GitHub assina para aquele repositório, evento e ação inicia uma execução como
o membro que publicou o fluxo de trabalho, com o `event`, `action`, `repository`,
`sender` e todo o `payload`. Uma reentrega responde com sua primeira execução, e
qualquer outra coisa — o `ping` do GitHub incluído — é pulada. **New secret** substitui o
segredo e registra o hook de novo onde a conta o configurou. Veja
[trigger.github](reference/workflow-nodes.md#trigger-github).

### A partir de um e-mail { #from-an-email }

Um gatilho **Gmail** inicia o fluxo de trabalho quando uma mensagem chega na caixa de correio Gmail da organização
- aquela conectada por meio do portal **Gmail**. O painel da etapa diz
se uma caixa de correio está conectada e conecta uma, e publicar é recusado até que ela
esteja. A caixa de correio é lida pela sondagem que também dispara gatilhos Gmail de agentes, a cada
minuto, e cada nova mensagem que se encaixa em cada filtro definido — **Subject contains** e
**Sender contains**, ignorando caixa, e **Label**, exatamente — inicia uma execução como o
membro que publicou o fluxo de trabalho.

**Check for new mail every**, no bloco de caixa de correio da etapa, altera esse ritmo (1, 5,
15, 30 ou 60 minutos). É uma configuração da caixa de correio e se aplica a cada gatilho
nela.

**Use another account**, no mesmo bloco, conecta a caixa de correio de novo com uma conta diferente, após uma confirmação. Use-o quando a conta conectada não pode abrir a caixa de correio que os gatilhos leem, por exemplo uma conta de convidado. A nova conta substitui a antiga para cada gatilho e etapa naquele portal. Isso exige a permissão para gerenciar conexões. O Google pede que você escolha uma conta mesmo se estiver conectado a somente uma.

**Sender contains** lê o endereço do remetente, nunca o nome de exibição: `@acme.com`
corresponde àquele domínio exatamente e não a seus subdomínios, um endereço completo corresponde àquele
endereço, e outro texto corresponde a parte do endereço. Com ele definido, uma mensagem também deve
passar na verificação de remetente autenticado — DMARC passou, ou o domínio do remetente a assinou
com DKIM — então um `From` que qualquer pessoa pode digitar não inicia uma execução. Mensagens rotuladas
`SENT`, `DRAFT`, `SPAM` ou `TRASH` não são chegadas e não iniciam nada, a menos que
**Label** nomeie um desses.

A execução obtém o `sender`, `to`, `subject`, `text`, `snippet`, `labels` e o
`message_id` da caixa de correio, e o fio ao qual a mensagem pertence: `thread_id`, o
`rfc_message_id` (o cabeçalho `Message-ID`), `in_reply_to`, `references`,
`received_at` e o corpo `html`. O remetente escreve os três campos de cabeçalho, então uma
resposta pode ser encadeada com eles, mas eles não provam nada sobre quem a enviou. Uma mensagem
lida duas vezes inicia sua execução uma vez, e uma para a qual a organização ainda não tinha espaço para executar é lida de novo um minuto depois. Veja
[trigger.gmail](reference/workflow-nodes.md#trigger-gmail). Para ler o corpo `html`
como texto, links ou o que um seletor CSS escolhe, vincule-o a
[`html.parse`](reference/workflow-nodes.md#html-parse).

Um gatilho **Outlook** faz o mesmo para a caixa de correio Microsoft 365 da organização,
conectada por meio do portal **Outlook**. O Microsoft Graph é lido uma pasta por
vez, então a etapa referencia a **Folder** que ela observa — a caixa de entrada, a menos que diga
o contrário — e, para ler uma caixa de correio compartilhada que a conta conectada pode abrir, uma
**Shared mailbox**. Os filtros são **Subject contains**, **Sender contains**,
**Has attachments**, **Importance** e **Category**. Na primeira vez que uma pasta é
lida, ela começa a partir do momento em que o fluxo de trabalho foi publicado ou ligado pela última vez, então
e-mail já ali não inicia nada.

Nomear uma caixa de correio compartilhada que a concessão Microsoft da organização pode abrir exige a permissão
para gerenciar conexões, como acontece para gatilhos de agente Outlook; cada publicação que referencia uma precisa dela, porque quem publica se torna o membro
como o qual a caixa de correio é lida, e uma mensagem que chega a um fluxo de trabalho cujo publicador não a
detém mais não inicia execução. Se o Outlook disser que a pasta não pode mais ser lida, o fluxo de trabalho é
desligado e o registro de auditoria diz por quê.

Antes de atualizar para uma versão com essa verificação, um administrador pode encontrar os
gatilhos Outlook que ela parará: aqueles que leem uma caixa de correio compartilhada para um publicador que não é um owner, admin ou builder,
e assim não tem `mcp:manage`. Cada um precisa de uma republicação por alguém que a detém, ou do
papel de seu publicador elevado. Execute contra o banco de dados da implantação:

```sql
SELECT o.name AS organization,
       w.name AS workflow,
       u.email AS publisher,
       m.role AS publisher_role,
       node -> 'config' ->> 'mailbox' AS shared_mailbox
FROM workflow_exposures AS e
JOIN workflow_versions AS v ON v.id = e.workflow_version_id
JOIN workflows AS w ON w.id = e.workflow_id
JOIN organizations AS o ON o.id = e.organization_id
JOIN users AS u ON u.id = e.execution_principal_user_id
LEFT JOIN organization_members AS m
  ON m.organization_id = e.organization_id AND m.user_id = e.execution_principal_user_id
CROSS JOIN LATERAL jsonb_array_elements(v.graph -> 'nodes') AS node
WHERE e.adapter = 'outlook'
  AND e.is_active
  AND (node ->> 'id')::uuid = e.node_instance_id
  AND coalesce(node -> 'config' ->> 'mailbox', '') <> ''
  AND NOT u.is_app_admin
  AND coalesce(m.role, '') NOT IN ('owner', 'admin', 'builder');
```

A execução obtém os mesmos campos que uma execução Gmail,
com `labels` contendo as categorias da mensagem e `mailbox` a caixa de correio compartilhada
de onde ela veio. Veja
[trigger.outlook](reference/workflow-nodes.md#trigger-outlook).

Ambos os gatilhos de e-mail aceitam entrada externa: qualquer pessoa pode enviar uma mensagem à caixa de correio, então
vincule o que a execução faz com ela como faria para um webhook.

Os `attachments` de uma mensagem listam o nome, tipo declarado e tamanho de cada arquivo; uma caixa de correio
lista no máximo 20 por mensagem, e um corpo `text` ou `html` é lido até 20.000
caracteres. Uma execução que a caixa de correio iniciou os armazena como arquivos da execução, e cada um
carrega seu `file` e `stored: true`. Dos anexos listados, somente os primeiros 10
são considerados, até 25 MiB juntos, e cada um deve se encaixar no limite de tamanho de upload de chat
e na lista de permissão de tipos de arquivo e na cota de armazenamento da organização.

Um que é deixado de fora carrega um `reason`: `too_many` (além dos primeiros 10),
`too_large`, `type_not_allowed`, `quota` ou `unreadable` — a caixa de correio respondeu 400,
401, 403 ou 404 para ele, ou sua concessão está ausente, desligada ou não pode ser renovada.
Uma execução de teste não lê nada da caixa de correio, então seus anexos são `not_fetched`.
Quando a caixa de correio falha de uma forma que uma nova tentativa pode curar, a etapa falha com
`MAIL_ATTACHMENT_UNREACHABLE` e é tentada de novo.

### A partir de uma mensagem de canal { #from-a-channel-message }

Um gatilho **Channel message** entrega as mensagens de um bot Slack, Mattermost ou Telegram
ao fluxo de trabalho. Cada mensagem que o bot teria respondido com seu próprio agente — ela
passou na política de acesso do bot, seu remetente foi admitido, e num canal ela nomeou
o bot — inicia uma execução como o membro que publicou o fluxo de trabalho, quando se encaixa em
**Where** e **Only when the message contains**. Uma mensagem que referencia um agente por
`@handle` ainda chega àquele agente, e uma que não se encaixa é respondida pelo
agente do bot como antes, então um fluxo de trabalho pode aceitar reembolsos e deixar o resto.

O gatilho entrega o `text`, o `sender` — com o membro que eles vincularam, se
vincularam — e o `channel_id` e `thread_id` que uma etapa **Send a message** da
mesma plataforma aceita, então a resposta cai no fio de onde a mensagem veio. Gatilhos Slack
e Mattermost entregam um fio mesmo para uma mensagem de nível superior, porque a
própria mensagem o enraíza, então uma resposta vinculada é encadeada; um gatilho Telegram entrega um
tópico somente dentro de um tópico de fórum.

Uma etapa **Send a message** adicionada após um gatilho **Channel message** começa como o
bot do gatilho, com `channel_id` e `thread_id` vinculados, quando as duas plataformas correspondem. As
mensagens de um bot iniciam no máximo um fluxo de trabalho, e escutar um bot precisa de `channels:manage`, verificado de novo
a cada mensagem: uma vez que o publicador o perde, o próprio agente do bot responde em vez disso.
Uma nota de voz chega como sua transcrição; outros anexos não são entregues. Veja
[trigger.channel_message](reference/workflow-nodes.md#trigger-channel-message).

### Quando outro fluxo de trabalho o chama { #when-another-workflow-calls-it }

Um gatilho **Called by a workflow** torna um fluxo de trabalho que outros executam como uma etapa: lógica compartilhada
- enriquecer um lead, registrar um ticket — mantida num só lugar. Ele declara seus campos como
**Manual** faz, e a etapa **Run a workflow** de outro fluxo de trabalho, que oferece somente
fluxos de trabalho publicados dessa forma, o inicia com a entrada que ele vincula, verificada contra
aqueles campos primeiro.

A etapa espera pela execução chamada e entrega sua `output`, ou continua de
imediato com **Wait for it to finish** desligado. A etapa na página do chamador pode abrir a
execução que ela iniciou. No histórico de execuções e no detalhe da execução, **Called by** vincula de volta ao
chamador imediato por nome do fluxo de trabalho e ID curto de execução. Uma execução disparada por uma falha
vincula à execução que falhou. Esses links aparecem quando você pode abrir a execução de origem.
Uma nova tentativa vincula separadamente à execução que ela tenta de novo.

Uma chamada de volta a um fluxo de trabalho já em execução na cadeia, ou com mais de cinco
chamadas de profundidade, é recusada.

Fluxos de trabalho chamados herdam o orçamento de execução restante do chamador e o prazo mais cedo.
Seu gasto conta para o total do chamador; `own_cost` expõe as taxas diretas do chamador
para consumidores que agregam registros de execução sem contar descendentes duas vezes.
Com um orçamento finito do chamador, **Wait for it to finish** deve permanecer ligado.

Cancelar um chamador, ou ele ficar sem orçamento, cancela cada execução inacabada que ele
chamou e cada execução que aquelas chamaram, com suas solicitações de aprovação e perguntas. Uma execução chamada
cuja etapa está executando naquele momento para antes de seu próximo despacho, assim como uma
cujo chamador perdeu seu acesso; uma requisição externa já em andamento pode terminar.

Tentar de novo uma chamada que falhou reutiliza etapas bem-sucedidas de seu filho original, congelado, em vez de
repetir seus efeitos. Um filho original ainda em execução deve terminar ou ser parado primeiro.
Saídas de arquivo são explicitamente importadas para o chamador, e o acesso do chamado é verificado novamente
quando uma chamada em espera retoma.

O gráfico diário do chamador e as estatísticas por etapa também incluem taxas de execuções chamadas.

A recuperação para se uma etapa bem-sucedida perdeu sua saída, ou uma execução chamada foi
excluída ou tem histórico de nova tentativa cíclico. Ela não repete efeitos para recriar
aquele histórico. Cancelamento de execução chamada, exaustão de orçamento e autoridade revogada
também permanecem falhas que um ramo de erro não pode ocultar.

### A partir de um agente { #from-an-agent }

Para novas ferramentas de agente, vincule o servidor MCP da plataforma AgenticOS e selecione as ferramentas de descoberta de fluxo de trabalho, `run_workflow` e leitura de execução necessárias. A entrada declarada do fluxo de trabalho publicado é passada como `fields`; a execução retornada deve ser lida até terminar. Chamadas MCP usam as permissões do membro solicitante e mantêm a aprovação de escrita. Um agente executando dentro de um fluxo de trabalho deve chamar outro fluxo de trabalho por meio de um nó `workflow.run`. Vínculos de capacidade Workflows existentes permanecem compatíveis: eles mantêm seus IDs de fluxo de trabalho explícitos, limite de espera e concessões de ação de página.

Uma execução sem membro por trás dela (um visitante de widget, embed ou página hospedada, um
remetente de canal não vinculado, a entrega de um gatilho de evento de agente) não inicia nenhuma.

### A partir de um app { #from-an-app }

Uma [página publicada](artifacts.md#actions) pode iniciar um fluxo de trabalho que seu agente vinculou
e que começa de **Manual** ou **API request**. A página somente pede. Ao membro
que a visualiza é mostrado um diálogo com o próprio nome do fluxo de trabalho e cada valor de entrada, e
a execução começa somente quando ele confirma. Ela é dele: seu acesso, seu orçamento e
sua página de execuções, verificada, cobrada e auditada como uma iniciada a partir de **Start a run**,
e sujeita à mesma cota de admissão. Uma execução sem membro por trás dela, ou de uma
sessão que é personificada, não inicia nenhuma.

A página de execuções diz que tal execução foi iniciada por **A page**, e **Started by** filtra
nela; pela API, seu `triggered_by` é `app`. A execução também registra a página e a
versão que o membro estava olhando, e uma nova tentativa as mantém. A página lê de volta somente o
status da execução, sua resposta e a primeira linha de um erro.

As etapas leem aquela página como `source`, ao lado de `payload` na saída do gatilho:
`{"kind": "page", "page_id": "...", "version": 3}`, então uma etapa a referencia como
`{{Manual.source.page_id}}`. O servidor a escreve a partir do que a execução registrou, nunca da
entrada da página, então uma página não pode se passar por outra. Uma execução que nenhuma página iniciou não tem
`source` (`null`). Uma execução que uma [página pública enviou para seu formulário](artifacts.md#public-form)
registra sua página da mesma forma.

### Quando outro fluxo de trabalho falha { #when-another-workflow-fails }

Um gatilho **On failure of a workflow** torna um fluxo de trabalho de erro. Escolhido como o fluxo de trabalho de erro de outro
fluxo de trabalho em suas **Configurações**, ele é iniciado uma vez para cada execução real
daquele fluxo de trabalho que termina falhada, com o `run_id` da execução, seu `workflow_id` e
`workflow_name`, o `step_id` e `step_name` da etapa que falhou, e o
`error` com que ela terminou. Ele executa como o membro que o escolheu, que ainda deve ser capaz
de executá-lo. Uma execução de teste não inicia nada, e nem a falha de uma execução que um
fluxo de trabalho de erro é, então um fluxo de trabalho de erro que falha nunca se inicia de novo.
## Quando algo dá errado { #when-something-goes-wrong }

**O que uma execução promete.** O resultado de uma etapa e o despacho das etapas depois dela
são salvos juntos, então um worker que para entre etapas não perde nada: outro
retoma a execução onde ela estava. Um worker que para dentro de uma etapa deixa uma tentativa
que ninguém viu terminar. Uma etapa que é segura para repetir é tentada de novo. Uma escrita em tabela reproduz
sua primeira escrita por meio de seu recibo em vez de escrever duas vezes, e uma notificação é
enviada uma vez. Uma etapa que pode já ter agido em outro lugar e não promete nada mais -
executar um agente é uma — nunca é repetida por si só: a execução para como **Needs
attention**, então um modelo não é pago duas vezes nem uma mensagem enviada duas vezes sem ninguém
decidir isso.

Nada mais é exatamente uma vez. Uma chamada HTTP, um upload ou uma escrita de arquivo pode ser feita
de novo após tal parada, então um sistema receptor que não deve ver uma requisição duas vezes
precisa de uma chave de idempotência própria. A promessa de nova tentativa de cada etapa está listada na
[referência de nós](reference/workflow-nodes.md).

| O que você vê | Por quê | O que fazer |
|---|---|---|
| **Needs attention** | Uma etapa que pode ter agido foi interrompida, ou parou de esperar sem nada para despertá-la | Verifique se seu efeito aconteceu, então **Resolve** a etapa na execução: execute-a de novo, use um resultado que ela relatou tarde, tome sua rota de erro ou falhe a execução. Cancelar a execução, então **Retry from failed step**, recomeça |
| `PRINCIPAL_REVOKED` | O membro como o qual a execução age perdeu acesso, ou sua conta foi desativada, ou a chave de API que iniciou a execução foi revogada | Faça um membro que pode executar o fluxo de trabalho publicá-lo de novo, para que seu gatilho execute como ele |
| `WORKFLOW_TRIGGER_MISMATCH` | A execução foi pedida por uma porta que seu gatilho ao vivo não é: manualmente ou pela API para um fluxo de trabalho que começa de um webhook, ou no chat para um que não começa de uma mensagem de chat | Inicie-a da forma que seu gatilho diz, ou teste o rascunho, que aceita qualquer gatilho |
| `INVALID_BINDING` | Um valor não se encaixou no campo ao qual estava vinculado | O erro da etapa informa o campo; corrija o vínculo ou o valor a montante |
| `REVISION_CONFLICT` | Alguém alterou um registro depois que a etapa o leu | Encaminhe o erro da etapa para uma leitura nova com `error.handle` |
| O histórico de um gatilho de tabela diz **Blocked** | A execução teria se iniciado de novo, ou sua cadeia foi fundo demais | Veja [Gatilhos](virtual-tables.md#triggers) |
| Um webhook responde `403` | A assinatura não corresponde ao corpo, ou o membro como o qual ele executa não pode mais executar o fluxo de trabalho | Assine os bytes exatos enviados com o segredo atual, ou faça um membro que pode executá-lo publicá-lo de novo |

## Teclado e acessibilidade { #keyboard-and-accessibility }

Cada parte do editor tem um caminho que não precisa de ponteiro. O seletor de etapa é uma lista pela qual você se move com as teclas de seta e da qual escolhe com Enter, cada controle somente de ícone carrega um rótulo falado, e
o canvas aceita foco de teclado para que você possa tabular por suas etapas e conexões.
Uma conexão pode ser feita a partir do teclado: inicie uma a partir de um nó, então complete-a
num alvo compatível.

Os atalhos do canvas disparam somente enquanto o foco está dentro do editor, então eles
nunca roubam uma tecla de um campo em outro lugar da página:

Arraste com o botão esquerdo do mouse para selecionar objetos. Segure Shift enquanto arrasta para deslocar; arrastar com o meio e com a direita também desloca. `Ctrl`/`Cmd` + `A` seleciona cada objeto no escopo atual, incluindo notas na raiz.

Execuções observadas mostram um pulso em movimento para dentro da etapa ativa e uma varredura de borda em seu cartão. Uma varredura de conclusão curta mantém execuções rápidas legíveis sem alterar seu status ou tempo reais. Execuções históricas ficam paradas; preferências de movimento reduzido do sistema desativam o movimento. Duração, custo e etapas concluídas se alinham no resumo, com o horário de início ao lado do status.

| Teclas | Faz |
|---|---|
| `Tab` | Abrir o seletor de etapa |
| `Ctrl`/`Cmd` + `Enter` | Executar o rascunho em teste, onde quer que o foco esteja na página |
| `Ctrl`/`Cmd` + `Z` | Desfazer |
| `Ctrl`/`Cmd` + `Shift` + `Z`, ou `Ctrl`/`Cmd` + `Y` | Refazer |
| `Ctrl`/`Cmd` + `C` | Copiar a seleção |
| `Ctrl`/`Cmd` + `X` | Recortar a seleção |
| `Ctrl`/`Cmd` + `V` | Colar, deslocado para não cobrir o original |
| `Delete` ou `Backspace` | Excluir a seleção |
| `Escape` | Cancelar uma conexão em andamento |
| `?` | Mostrar estes atalhos |

Uma colagem obtém ids novos e remapeia os vínculos entre as etapas copiadas, então etapas coladas
leem umas das outras em vez dos originais. Cada atalho de edição é
inerte enquanto o editor é somente leitura — uma versão publicada, ou **View only**;
`Escape` ainda cancela uma conexão perdida, e `?` ainda mostra os atalhos.

Copiar e colar têm quatro limites:

- **Uma etapa vinculada lê de onde lia antes.** Uma etapa copiada mantém seus
  vínculos. Uma que lê de uma etapa que você não copiou continua lendo do
  original, mas nada conecta a etapa colada a ela, então ela não valida até
  você as conectar. Selecione ambas as etapas para copiar o par, e a cópia lê de sua
  própria etapa a montante.
- **Uma conexão viaja somente com suas duas etapas.** Selecionar uma conexão sozinha e
  copiar não faz nada.
- **Os atalhos pertencem ao canvas.** Eles funcionam enquanto o foco está no canvas, e
  clicar em qualquer lugar nele — uma etapa, canvas vazio, uma conexão — o mantém ali. Foco nas configurações de uma etapa ou no seletor de etapa mantém as teclas para aqueles campos, então clique
  no canvas antes de pressioná-los.
- **Uma colagem cai somente onde a paleta a colocaria.** Dentro de um loop, colar um
  gatilho é recusado, e assim é um loop que aninharia mais de três de profundidade com os
  loops que ele carrega. Toda a colagem é recusada e a área de transferência a mantém, então abra
  o nível superior, ou um loop mais raso, e cole ali.

Anexos de imagem de agente compartilham um teto de bytes de 20 MB, verificado antes que cada arquivo
seja carregado, incluindo referências repetidas. Resultados MCP redigem cabeçalhos de autenticação resolvidos
e credenciais de texto e dados aninhados. Nomes de arquivo de fluxo de trabalho são normalizados
centralmente antes do armazenamento, preservando extensões dentro de 255 caracteres. Campos CSV
podem usar o limite de bytes de arquivo configurado da etapa, até 50 MB; recusas do parser são tipadas.

Um loop mede seus resultados produzidos mais recentes e erros não tratados em SQL antes
de carregá-los. `WORKFLOW_FOREACH_MAX_OUTPUT_BYTES` tem padrão de 10 MiB, incluindo
sobrecarga de coleção; excedê-lo falha com `FOREACH_OUTPUT_TOO_LARGE`. Produza
valores menores ou referências de arquivo para resultados grandes. Um resumo cuja chave gerada
colide com um campo de grupo falha com `SUMMARY_KEY_COLLISION`.

Entradas de execução, configurações de rascunho e saídas fixadas devem se encaixar no JSONB do PostgreSQL.
Um resultado de handler que não pode ser armazenado se torna `INVALID_NODE_OUTPUT`, sem
nova tentativa automática e com taxas incorridas retidas. Uma ação externa pode já
ter concluído, então inspecione-a antes de repetir manualmente o nó.

Resultados de nó inline compartilham `WORKFLOW_NODE_MAX_OUTPUT_BYTES` (10 MiB por padrão), incluindo o resultado da tentativa, a saída da execução e a resposta do webhook juntos. Resultados maiores falham com `NODE_OUTPUT_TOO_LARGE`, retêm taxas e não tentam de novo automaticamente. Split out verifica sua contagem expandida (no máximo 10.000) antes de copiar itens, e limita conservadoramente campos repetidos por bytes projetados; exceder qualquer limite retorna `SPLIT_OUTPUT_TOO_LARGE`. Use referências de arquivo para dados maiores.

Uma pré-verificação rasa de campo de modelo também recusa valores grandes repetidos antes que a serialização copie todo o resultado.

Sockets de fluxo de trabalho preservam a identidade da chave de API da organização e tetos de escopo em cada frame e sondagem de fluxo. Uma chave somente de visualização não pode iniciar execuções, e chaves não podem se anexar às execuções privadas de um membro ou escrever em chats pessoais. Execuções iniciadas por chave mantêm o teto da chave para workers; a revogação fecha o fluxo em sua próxima sondagem.

Galerias de skill e contexto de agente inline carregam cada página de metadados e oferecem Retry em caso de falha. Novas entradas de avaliação compartilham os limites JSONB e de bytes da admissão de execução; casos superdimensionados mais antigos permanecem legíveis para remoção. Lotes de arquivo PDF ou sandbox que falharam removem arquivos salvos anteriormente no lote, preservando arquivos existentes. Um script que relata um erro ainda mantém seu registro de diagnóstico.

## Recapitulação { #recap }

- Um fluxo de trabalho é um **rascunho que você edita e uma versão publicada, imutável, que
  executa** — inicie um a partir de um gatilho ou um template, e **Duplicate** copia um rascunho
  para um fluxo de trabalho novo.
- O **seletor de etapa** adiciona etapas — a partir de **+**, da saída de uma etapa ou de um clique com a direita; o **canvas** as conecta, e ele
  recusa uma conexão entre portas incompatíveis.
- Uma aresta define **ordem** e vínculos carregam **valores**; conectar portas do mesmo
  formato cria os vínculos para você.
- Um parâmetro é **um valor ou dados de uma etapa** — **Data** lê um de uma
  saída a montante acessível, compatível em tipo, ou o coloca em texto.
- O rascunho **salva a si mesmo**, e uma edição de dois lugares levanta um banner com
  **Keep my changes** ou **Load their version**.
- **Publicar** é bloqueado enquanto um problema permanece e revalida no servidor;
  versões passadas permanecem visualizáveis somente para leitura, e **Restore to draft** torna uma o
  rascunho de novo.
- Cada ação tem um **caminho de teclado**, e os atalhos de edição são inertes numa
  versão publicada somente para leitura ou em **View only**.
- Um fluxo de trabalho pode ter vários **gatilhos** independentes, por exemplo Manual, Webhook e Schedule. Adicionar um gatilho mantém os inícios existentes e suas conexões. Cada execução escolhe um início e segue somente seu ramo acessível; ela nunca espera outro gatilho disparar. Uma etapa compartilhada pode ler somente dados disponíveis de cada início que a alcança. Normalize entradas separadamente antes de compartilhar etapas quando seus payloads diferirem.
- A **política** de uma etapa define suas tentativas, seu limite de tempo e se suas falhas
  saem por uma porta **Error**; o corpo de uma etapa **For each** executa de **Loop item** a
  **Loop result** uma vez por item.
- **Execuções** lista cada execução, **Start a run** testa o rascunho ou executa a versão publicada,
  e uma execução mostra seu grafo etapa por etapa como aconteceu.

Novas automações podem ser enviadas por meio de `prepare_workflow_draft`: uma aprovação cria uma tabela privada e um grafo completo atomicamente. Uma validação que falhou não deixa nenhum dos recursos para trás. `check_workflow_draft` verifica o grafo e suas referências de recursos sem executar handlers ou exigir uma aprovação de escrita. Ele relata explicitamente que integrações permanecem não verificadas. Execuções de teste com ações ainda exigem aprovação; testes de agendamento aceitam entrada de amostra simples e fornecem o timestamp do evento e padrões configurados automaticamente. A página de execução distingue verificações de esqueleto de verificação de integração.


### Rascunhos de acompanhamento { #follow-up-drafts }

O diálogo de criação Await reply também pode ativar **Prepare a follow-up draft after the deadline**. Escolha um modelo existente e um custo máximo por rascunho. Ao iniciar o fluxo de trabalho, forneça o contexto que o rascunho deve usar. Somente um ramo de prazo verificado com sucesso executa este agente; uma resposta verificada o pula, e uma falha de caixa de correio falha a verificação. O agente não tem ferramentas. Seu rascunho é salvo no resultado do fluxo de trabalho e você recebe uma notificação apontando para lá. Revise o fio atual antes de enviar qualquer coisa. Esta predefinição não cria um rascunho no Gmail/Outlook nem envia e-mail.

Pacotes de recursos selecionáveis também suportam raízes de fluxo de trabalho por meio de `/workflows/{id}/export-preview`, `/workflows/{id}/bundle-export` e os endpoints de importação de pacote. Escolha quais definições vinculadas copiar, reutilizar ou pular. Fluxos de trabalho importados são rascunhos privados, não publicados; gatilhos nunca são ativados. Vínculos de arquivo enviado e saída de execução fixada não acompanham. O resultado da importação lista caminhos de vínculo omitidos, e a publicação ainda verifica recursos ausentes. Delegados exigem uma versão publicada existente explicitamente selecionada pertencente ao agente mapeado. Fluxos de trabalho de erro devem resolver para um handler de falha publicado acessível; rascunhos importados nunca são publicados automaticamente para satisfazer esse requisito. Ciclos de criação de dependência exigem reutilização explícita ou pular um vínculo.

Vínculos de tabela com colunas selecionadas são omitidos para seleção manual no destino; vínculos de tabela inteira usam a versão de schema do destino.

Vínculos de ação Python usam o schema de recurso de cada ação vinculada. Reutilizar um destino remapeia IDs de tabela e versões de schema juntos. Omitir uma dependência de ação remove todo o seu vínculo; revise o código Python antes de publicar. Exportações com seleções de tabela específicas de coluna são recusadas: limpe a seleção antes de exportar, então escolha as colunas de destino de novo.

Inscrições de fonte de eventos reutilizáveis não acompanham um pacote de fluxo de trabalho. Exportação e importação removem o ID da fonte, relatam seu caminho de vínculo omitido, e deixam a etapa de webhook exigindo uma fonte. Selecione uma fonte autorizada de novo no rascunho privado antes de publicar; importar nunca ativa um endpoint dedicado como fallback.
