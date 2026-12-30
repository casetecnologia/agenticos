---
source_sha: "48969ce4fca7"
---

# O console { #the-console }

O seletor de modelo mantém seu cabeçalho, suas abas de provedor e sua busca no lugar enquanto as listas de modelos e provedores rolam independentemente. Mudanças de aba do painel mantêm sua transição curta; entrar no painel ou restaurar o histórico do navegador não gera animação no painel inteiro. O carrossel de avatar permanece disponível ao lado de uma foto enviada, com uma dica de que mudanças de cor afetam o avatar mostrado quando a foto está indisponível.

**Atualizar modelos** em um catálogo de provedor busca a lista de novo mantendo sua busca e seleção. Ao lado dos modelos salvos da organização, ele recarrega os perfis salvos. Atualizar não salva um modelo nem inicia um agente. Controles de endpoint, chave do Cofre, tipo de API e região aparecem quando o provedor oferece suporte a eles; assinaturas pessoais usam as configurações da conta conectada.

A biblioteca de modelos do chat mantém a busca recolhida atrás da lupa ao lado das abas Models e Account ou Key. Escape limpa e fecha a busca antes de fechar o seletor. Atualizar e a contagem compacta de modelos compartilham a linha de abas; a fonte do catálogo está disponível com a contagem e os detalhes da conta ficam em Account. Modelos de assinatura existentes restauram seu serviço, conta e modelo concretos, em vez de uma escolha combinada de assinaturas.

A tabela de assinaturas mantém os dois primeiros limites informados em uma prévia compacta. **Detalhes** expande todas as janelas, datas de redefinição e o horário de observação. As ações da conta compartilham uma linha, com **Desconectar** no menu de ações.

Títulos de página, controles de lista e cabeçalhos de tabela compartilham uma hierarquia compacta. Tabelas incorporadas em listas usam uma moldura externa e mantêm sua altura de linha enquanto carregam. Cards de agente abrem **Criar** mesmo quando Evals precisa de atenção; seu indicador permanece visível. O histórico de execuções permanece em Atividade, em vez de acima do Builder. A inspeção de execução mostra o motivo de falha registrado e mantém eventos brutos completos atrás de seções expansíveis. O chat mantém o nome do modelo acima de seu provedor ou conta pessoal. Projects precede Build na navegação; Knowledge começa recolhido e abre para sua página ativa ou sua escolha explícita.

Os temas padrão distinguem a tela, a barra lateral, os cards e os painéis flutuantes. Azul identifica links e foco de teclado; toggles ativados usam verde. A navegação usa peso regular com um rótulo ativo médio. Resumos de seção do Builder mostram o modelo atual, variáveis, estado de voz e primeiras mensagens antes de abrir seus editores. Entrar e recuperação de conta usam o mesmo estilo de título conciso e um painel de identidade estático.

Novas propostas geradas da Inbox carregam uma solicitação de ação pronta para enviar, em vez de uma pergunta contendo um ID de item. Trabalho repetido mantém as solicitações de origem e suas datas locais, dias da semana e fuso horário, de modo que um agendamento sugerido possa seguir as evidências. Selecionar uma proposta prepara um rascunho editável e nunca o envia automaticamente. O chat no telefone mostra dois prompts iniciais; telas mais largas mantêm quatro.

Operadores podem planejar uma atualização com `agenticos cmd refresh-inbox --organization-id UUID` e depois adicionar `--queue` para colocá-la na fila. O modelo configurado e os orçamentos existentes ainda se aplicam. Apenas propostas geradas abertas são substituídas, após uma leitura válida; uma leitura que falhou ou foi recusada as deixa intactas. Decisões aceitas ou descartadas, achados, casos vinculados e aprovações permanecem inalterados. Uma decisão tomada enquanto a geração é executada cancela a substituição daquela pessoa.

Os valores agregados de uso e gastos do painel reutilizam a mesma resposta em memória para a mesma janela de tempo por até 30 minutos. Eles não são contadores ao vivo: eventos de execução não atualizam esses valores agregados após cada execução. Um recarregamento completo do navegador começa com um cache frio e pergunta à API de novo. Predefinições de layout salvas são solicitadas apenas na visão da organização, onde seus controles de arranjo estão disponíveis.

Se a configuração da sua organização atual estiver inacabada, uma linha **Concluir configuração** no pé da barra lateral retorna a ela: ao seu próprio início, ou ao estágio da implantação ou da organização enquanto um deles estiver inacabado, como diz sua dica de ferramenta. Seu × adia seu próprio início pelo intervalo efetivo de 1, 3 ou 7 dias (um dia por padrão); as linhas de implantação e organização não têm × e ficam até seu estágio ser concluído. Sua própria linha também sai quando você tiver enviado uma mensagem em um chat naquela organização. Conclusão e adiamento seguem seu vínculo no servidor; verificações de progresso em carregamento ou que falharam nunca rotulam a configuração como incompleta.

Onde o estágio tem mais de uma etapa, o card conta as etapas já concluídas, como **2 de 6**, e preenche uma barra fina na mesma proporção. Um estágio com uma única etapa, ou uma etapa fora de sua ordem usual, não mostra contagem.

**Configurações → Perfil** sempre mantém um link manual de configuração, inclusive quando os lembretes estão desligados. O lembrete é uma linha simples: um ícone, seu título e uma seta. Retornar é sua escolha: nenhum passeio começa automaticamente. No mesmo navegador, o link lembra o último passo permitido para esta conta e organização sem guardar valores de formulário.

Ofertas de configuração e de aplicativo de desktop compartilham o pé da barra lateral. O servidor devolve sua elegibilidade e ordem juntas; o console solicita isso após os dados iniciais da página e nunca mostra uma alternativa de desktop enquanto a configuração está carregando ou indisponível. Ambas são a mesma linha — um ícone, um título e uma seta — e duas ofertas se empilham em um card, de modo que nada se esconda atrás de um carrossel. A barra lateral recolhida mantém apenas a oferta de configuração, como um ícone. Dispensar o convite de desktop o pausa por quatorze dias entre os dispositivos e organizações desta conta.

A configuração guiada registra o passo atual e seu horário de atualização no seu vínculo com a organização. A tabela de membros mostra se a configuração não foi iniciada, está em andamento ou foi concluída, com um rótulo de passo legível. O progresso pertence àquele vínculo; concluir a configuração em uma organização não marca as outras como concluídas. A conclusão registrada existente permanece válida, mas o conteúdo do perfil nunca implica progresso ou conclusão.

Um passo mostrado antes de você escolher ou entrar em uma organização não é registrado como progresso de vínculo. Idioma e aparência da conta são salvos separadamente. Na aba **Assistente** da organização, Architect e os outros serviços assistentes aparecem antes de Chat home, cada um sob o mesmo cabeçalho de card que cada outro card de configurações.

A Inbox mantém a mesma moldura de lista, espaçamento de linha, marcas de fonte, tipografia de título/detalhe e alinhamento responsivo de ações em All, Urgent, Routine results, Suggestions e Done. Done mantém seu selo de decisão e a ação Bring back para itens descartados, com fonte e horário visíveis também nos telefones. Formulários de aprovação mantêm o mesmo recuo externo, mantendo seus campos obrigatórios e verificações de permissão.

O workspace do chat abre a 55% da largura do chat no desktop. Arraste o divisor para ajustá-lo de 35% a 65%. As abas à direita alternam entre Apps, Visuals, Browser, Desktop e Files. Cada painel tem seu próprio título, status e ferramentas. Alternar abas preserva a largura do painel e sua escolha de mostrar ou ocultar a lista de conversas. Nos telefones, o painel preenche a tela, com abas ao longo da parte inferior. Toque em **Chat** para retornar à conversa.

Sources permanece um painel compacto separado, e seguir uma citação rola apenas sua lista, preservando a posição da transcrição. Ao rolar mais de meia tela para cima a partir da mensagem mais nova, uma seta redonda acima do compositor volta a ela e segue a conversa de novo.

Recolhida ao seu trilho de ícones, a navegação mantém o sino, as configurações e seu avatar no pé e deixa a versão do console para a coluna completa, onde uma atualização ainda aparece como uma seta verde; um grupo recolhido é um único ⋯ que o abre, um grupo aberto é apenas um traço separador.

A lista de conversas de /chat começa aberta, com seu controle de recolhimento, New chat e busca no topo. Recolhê-la ao seu trilho é lembrado para sua conta neste navegador até você abri-la de novo. À medida que o espaço estreita, a lista de conversas recolhe antes da navegação do aplicativo. Abrir uma barra lateral recolhida automaticamente usa uma gaveta, mantendo espaço para o chat e o workspace. Alargar a janela restaura o layout sem mudar preferências salvas.

/chat também inicia a navegação do aplicativo como ícones, em qualquer largura de janela, deixando a largura para a conversa. Alargá-la ali é lembrado apenas para o chat; outras páginas mantêm sua própria configuração.

O workspace se torna disponível após a primeira mensagem. O botão de pasta abre ou fecha o painel e lembra a última aba. Selecione a aba ativa para fechar o painel, ou use o ícone de recolher acima das abas de desktop. Quando Desktop está disponível, clicar em uma captura de tela de Computer use abre aquele painel.

Selecione um card de App no chat para abrir sua prévia. Selecione-o de novo para fechar
o painel. O card aparece quando o agente começa a escrever e mantém a
versão daquela resposta. O painel tem atalhos para editar o rascunho atual,
ler comentários e compartilhar o App, dependendo do seu acesso.

Quando um chat tem vários Apps, selecione o título acima da prévia para alternar
entre eles. Uma marca de seleção identifica o App aberto. A lista inclui Apps
que o agente ainda está escrevendo e mostra cada App uma vez. Para ler uma versão de
uma resposta anterior, selecione o card naquela resposta.

Selecione um card de arquivo no chat para abri-lo em **Arquivos** ao lado da conversa.
Selecione o card de novo para fechar o painel. **Baixar** salva o arquivo diretamente.
Links para arquivos que o agente escreveu naquela resposta e entradas em sua lista de arquivos
alterados abrem no mesmo painel. Use a seta de voltar para retornar à lista de arquivos.

**Arquivos** lista Apps da conversa separadamente. Selecione um para pré-visualizar
a versão que o agente compartilhou. O tamanho no cabeçalho conta apenas os arquivos listados.
Quando há vários locais de arquivo, use o nome do local sob o
título para alternar entre eles.

**Arquivos** seleciona automaticamente o local padrão do servidor quando ele se torna disponível pela primeira vez em uma conversa. Se um local previamente selecionado desaparecer, escolha outro explicitamente; o painel nunca redireciona um caminho de arquivo selecionado para outra fonte.

Quando Files relata um workspace que ainda não foi criado ou não é mais retido, isso é distinto de uma falha de conexão e não prova que nenhum arquivo já existiu. Anexos da conversa permanecem disponíveis. Anexe e envie um arquivo pelo compositor, ou peça ao agente para criar um, para usar o workspace; falhas genuínas de conexão e arquivo permanecem explícitas. No chat, um link de arquivo com um recibo de ferramenta bem-sucedido correspondente abre o visualizador do workspace. Caminhos não verificados permanecem links comuns; uma origem de arquivo privado indisponível não se torna um link.

No início de um chat, a Inbox é uma linha dentro do compositor, acima do texto: aprovações pendentes primeiro, depois até três propostas, com as urgentes primeiro. Deslize ou role a linha lateralmente até o próximo item; em um desktop, setas ao lado do contador aparecem ao passar o mouse. Uma proposta é aceita ou recusada no local, e selecionar seu título coloca sua solicitação de ação no compositor para edição sem enviá-la. O **Revisar** de uma aprovação abre onde seus argumentos são mostrados.

Em um telefone, a linha e os prompts iniciais saem de cena enquanto o teclado está aberto, e os iniciais aparecem apenas quando a Inbox está vazia; em um desktop, os iniciais ficam sob o compositor e se ocultam enquanto você digita. Quando uma mensagem é enviada, a linha some daquele chat. **Workspace — projects** é o layout padrão da lista de conversas; `?sidebar=compact` e `?sidebar=comfortable` permanecem disponíveis para comparação.

O chat público hospedado e o widget incorporado aceitam mensagens de várias linhas: Enter envia, Shift+Enter adiciona uma linha, e a composição IME nunca envia cedo. No chat principal, no chat hospedado e no widget, ler mensagens anteriores pausa o acompanhamento automático. Streaming e redimensionamento de conteúdo preservam essa posição; retornar ao fim ou deliberadamente enviar uma nova mensagem retoma o acompanhamento. Reconectar ou carregar o histórico não puxa o leitor para baixo.

Execuções e registros de fluxo de trabalho usam a mesma moldura de coleção, com filtros acima de linhas roláveis e navegação abaixo. Modelos de fluxo de trabalho usam a mesma interação de categoria para biblioteca que modelos de agente. Iniciar um teste com um painel Run embutido usa esse painel para confirmação, em vez de repetir o sucesso em um toast; falhas permanecem explícitas. Campos de texto de fluxo de trabalho mantêm sua cor de superfície ao passar o mouse, enquanto foco e validação permanecem visíveis.

Coleções primárias de tabelas preenchem o workspace restante, mantendo filtros, cabeçalhos de coluna e o rodapé disponíveis enquanto as linhas rolam. Inventários locais completos têm páginas de 50, ordenados antes da paginação. O rodapé permanece visível em **1 / 1**, com direções indisponíveis desativadas. Listas paginadas pelo servidor mantêm sua paginação do servidor; Virtual Tables, chats de projeto e documentos de conhecimento mantêm seu carregamento incremental existente e contagens reais de carregados/total, em vez de um total de páginas inventado. Relatórios incorporados e matrizes de configuração mantêm seu próprio layout.

Categorias, ícones e tags de conjunto de dados usam estilo neutro; erros mantêm sua cor de aviso. **Configurações** separa classificação de geração e melhoria. Mudar um modelo auxiliar mantém **Salvar** e **Cancelar** no lugar, desativados até haver uma alteração, com uma explicação estável de sua alternativa de contingência.

O compartilhamento usa os mesmos campos, menus e linhas compactos que o restante do console. Uma leitura inicial que falhou mostra um erro e Retry. Uma falha posterior de serviço ou rede pode manter pessoas previamente carregadas; uma recusa de autorização ou recurso removido oculta linhas de acesso em cache e a edição. Uma busca de membro que falhou oferece sua própria nova tentativa, em vez de implicar que nenhuma pessoa existe.

Apps resolvem quais alvos de passo a passo existem antes de mostrar o primeiro passo, de modo que sua contagem exclua controles indisponíveis. O último passo visível oferece Finish. Help permanece no cabeçalho persistente do visualizador mesmo quando outras opções estão recolhidas.

Galerias de agentes mostram o estado de publicação como um anel ao redor do avatar. Needs attention usa um pequeno indicador âmbar cujo motivo está disponível ao passar o mouse, no foco de teclado ou ao tocar. Cards de fluxo de trabalho se concentram em nome, descrição, acesso, publicação e ações existentes; gatilhos, nós, tags e estatísticas de execução permanecem em seu editor, filtros ou histórico. A entrada de tags usa um campo e preserva o tratamento de teclado e duplicados.

Galerias de recursos usam espaçamento contido, metadados neutros e ações consistentes. Projetos, bases de conhecimento e conjuntos de dados mantêm acesso, tamanho e links de recursos relevantes sem datas/horas de galeria. Cards de agente, fluxo de trabalho, servidor MCP, app e conjunto de dados mostram seu estado como um anel ao redor do avatar ou ícone, em vez de um selo de status: verde em uso, âmbar um rascunho ou precisando de atenção, tracejado arquivado ou desligado. Apontar para um card mostra o estado em uma palavra sob a imagem, e leitores de tela leem a mesma palavra. Cards se levantam um pouco quando apontados e pressionam para dentro quando clicados.

Tabelas abrem em sua própria página inicial, em vez de uma galeria: uma lista com um filtro por de quem elas são, modelos, tabelas fixadas com uma prévia ao vivo e uma lista de alterações recentes; veja [a página inicial de Tabelas](virtual-tables.md#tables-home).

Em Build, Instructions tem sua própria superfície de escrita; Model e as configurações opcionais Variables, Voice e First messages compartilham um painel com separadores. O modelo primário permanece visível. Thinking e Answer format permanecem dentro das configurações de Model; configuração obrigatória ausente e erros de validação permanecem acessíveis.

Em **Criar**, **First messages** pré-visualiza cards com o ícone, o título e a mensagem. Abra um card para editá-lo. Salvar um exemplo incorporado como mensagem personalizada mantém os outros exemplos no rascunho. Os seletores de busca de Skills, Context e Knowledge em Toolbox usam linhas selecionáveis. Modelos previamente usados permanecem na única lista Models.

Variables, Voice, First messages, Run reviewers, Approval reviewer, Tool-call judge, Alerts e Tracing começam recolhidos, com a configuração atual visível em cada resumo. Abra a seção que você quer mudar; configuração obrigatória e erros de validação permanecem acessíveis. Model permanece aberto, e links de configuração de Voice abrem sua aba correspondente.

O editor de instruções embutido escala para a altura da janela; arraste sua borda inferior para torná-lo mais alto. Para um modelo existente, Provider e Model permanecem visíveis enquanto **Connection settings** contém seu endpoint, autorização, API e região; configuração obrigatória ausente ou um campo recusado o abre.

Criar um projeto pede primeiro seu nome, workspace e público. **Instructions and defaults** contém sua descrição opcional, instruções e agente inicial; uma recusa relativa a um desses campos abre a seção. Em uma tabela com muitas colunas, **Add record** mantém visíveis os primeiros campos, valores obrigatórios, corpos de documento e valores pré-preenchidos pela grade. Expanda **More fields** para preencher as propriedades opcionais restantes.

**Organizações** tem um campo de busca para nomes e slugs de vínculo, com a contagem correspondente na mesma barra de ferramentas. Limpar a busca restaura a lista completa de vínculos.

O card AI Architect controla a disponibilidade na organização sem uma ação separada do Agent Builder. Seu modelo, instruções e conhecimento permanecem editáveis a partir de **Agentes**. Configurações pessoais, da organização e da implantação são uma coluna de cards emoldurados com o mesmo cabeçalho: um título, uma descrição visível e uma ação opcional à direita, sem um bloco de ícone. Linhas colocam o rótulo à esquerda e o controle à direita. Cards estreitos movem seletores maiores para uma linha separada alinhada à direita. A ação primária de uma página de lista — **Invite teammate**, **New group**, **Add mapping**, **New command**, **Create key** — fica à direita de seu cabeçalho.

A visão Me começa com seu resumo do período em um card, seguido de um Briefing compacto com títulos, fontes e ações. Detalhes completos das propostas permanecem na Inbox.

O painel pessoal lê integração inicial e Briefing juntos antes de desenhar sua linha de abertura. Uma única área de carregamento reservada evita layouts de espaço reservado alternantes; outros widgets carregam independentemente. Leituras que falharam mantêm seu estado de nova tentativa. O workspace não tem controle de expandir, nos telefones ou no desktop; redimensionar a janela mantém campos não salvos.

Configurações de Context lista arquivos em linhas compactas com controles de uso por agente. Descrições longas não esticam mais arquivos vizinhos, e contexto apenas injetado usa uma nota informativa. Availability mostra o logotipo da plataforma de cada app de chat ao lado do nome do bot. O compartilhamento de App coloca primeiro o link da página e as pessoas com acesso; configurações de expiração, fixação de versão, incorporação e senha começam recolhidas em Link settings. Restrições ativas permanecem visíveis como selos, e recolher as opções preserva edições.

Nos telefones, o registro de canal usa um seletor de plataforma compacto. Cancelar um novo canal, nova chave de cofre ou rotação de chave limpa suas credenciais inseridas. Formulários de canal e cofre bloqueiam edição e dispensa durante uma escrita; uma escrita recusada mantém os valores para correção e nova tentativa. A edição de canal e a rotação de chave mantêm seu rodapé de ação visível em janelas curtas.

O console é o aplicativo web por meio do qual todo o resto neste site é configurado. Esta página é o mapa: para que serve cada área e qual página a explica
adequadamente.

Nos telefones, novos arquivos de contexto colocam o editor de fonte antes de detalhes opcionais. Detalhes mostra o público efetivo mesmo recolhido; expanda-o para mudar a descrição ou o acesso. Uma descrição recusada expande automaticamente aquela seção para que seu erro possa ser corrigido.

Novos formulários de projeto, arquivo de contexto e conjunto de dados perguntam antes de descartar um rascunho. Stay o preserva; Descartar o redefine. Durante a criação, campos, Cancel, Close e Escape ficam bloqueados até a escrita se resolver. Uma recusa restaura a edição e mantém os valores. A edição da fonte de contexto é somente leitura durante essa escrita.

Quando vários arquivos de contexto foram soltos, fechar pergunta apenas Stay ou Descartar; use Create para processá-los em ordem. Detalhes de conjunto de dados e formulários de caso também travam campos e dispensa enquanto salvam, inclusive a alternância formulário de caso/JSON. Suas ações Save permanecem acessíveis em janelas curtas de telefone.

Iniciar o login MCP mantém o formulário aberto até o destino de consentimento estar pronto. Um início recusado preserva seus valores para correção e nova tentativa.

A edição de comandos slash personalizados pergunta antes de descartar um rascunho. Save congela seus campos e a dispensa até a solicitação se resolver; uma recusa mantém o rascunho. Nos telefones, ações de comando têm sua própria linha e controles de tamanho para toque. Uma alternância pendente bloqueia ações conflitantes, e a remoção pede confirmação. Formulários de conexão MCP também congelam seus campos e a dispensa enquanto salvam.

Quando você edita configurações de projeto, um nome de organização, teto de gasto, padrões de voz ou períodos de retenção de dados, uma skill ou um arquivo de contexto, sair pergunta se deve salvar, descartar ou ficar. Afastar-se de um recurso de skill editado também pergunta. Um salvamento recusado mantém o rascunho aberto; **Save file** o limpa apenas depois que o servidor confirma a escrita. Digitação adicionada enquanto esse salvamento de recurso está em andamento permanece não salva.

Nos telefones, documentos de base de conhecimento e membros da organização usam linhas rotuladas com ações visíveis. A remoção de membro pede confirmação e uma recusa a mantém aberta. Caixas de diálogo de criação, análise e provedor de embedding de base de conhecimento mantêm seus campos desativados e permanecem abertas enquanto salvam, depois restauram edição e dispensa se a escrita for recusada. Um download de documento que falhou mostra um erro e pode ser tentado de novo.

Mudar a pergunta ou o escopo da busca de conhecimento limpa resultados anteriores e cancela a solicitação pendente. Uma resposta tardia não pode substituir os resultados de uma busca mais nova.

O chat hospedado permite compor enquanto conecta, mas ativa Send apenas depois que o WebSocket atual abre. Iniciar uma nova conversa aguarda sua própria conexão; um clique cedo não pode descartar silenciosamente a primeira pergunta.

Se você está procurando uma tela, a rota mais rápida é o **"?"** no cabeçalho de uma página
— ele reproduz o passo a passo daquela página, e uma página cujo cabeçalho não carrega
"?" não tem passo a passo para reproduzir. O chat não tem cabeçalho: suas dicas estão nas configurações do chat,
os controles deslizantes ao lado do microfone.

Listas de recursos, inclusive Inbox e Routines, preenchem a altura restante da página mesmo quando vazias. Routines mantém seus modelos no formulário de criação, em vez de em um painel de ideias separado.

O chat usa retratos de agente maiores, sem anéis. No chat principal, a alternância Files flutua acima da transcrição e fica no lugar enquanto seu painel abre ou fecha. Chats incorporados a mantêm no compositor. Movimento reduzido é respeitado. As configurações do chat mostram primeiro o modelo atual. Expanda **Change model** para editar o provedor e o modelo pré-preenchidos; a escolha se aplica apenas depois de **Run on this model**. Cards de anexo ficam acima do compositor sem um painel sombreado extra.

Nos telefones, editores de skill e contexto mantêm descrições, categorias e gerenciamento de arquivos recolhidos enquanto se escreve. Um botão alterna entre fonte e prévia. Apps usam botões flutuantes de voltar e opções; abrir opções revela os controles de título, versão, tema e compartilhamento.

Introduções de página e explicações de configurações estão disponíveis pelo ícone de informação ao lado de seu título. Resumos ao vivo e avisos de ação destrutiva permanecem visíveis.

Em Agents, Skills, Context e histórico de execuções, **Filters** revela controles secundários em cada tamanho de tela e mostra quantos filtros estão ativos.

Cards de agente mostram publicação e acesso diretamente. Cards de Skills e Context mantêm visíveis a prévia do documento, o resumo, **Used by** com retratos de agentes e **Adicionar a um agente**. Metadados de categoria e público ficam ao lado da ação. Para excluir uma skill ou arquivo de contexto, abra seu editor e use o menu de três pontos ao lado de **Compartilhar**; a exclusão pede confirmação e exige acesso de edição.

Nomes, navegação e valores de formulário usam texto de primeiro plano forte; metadados permanecem
secundários. Ações primárias usam um preenchimento neutro contrastante. Glass mantém o material nativo, dando a conteúdo, cards e menus superfícies mais opacas para leitura.

Abas de organização, construtor de agentes e projeto carregam ícones correspondentes. Linhas de margem de orçamento incluem retratos de agentes.

Um botão desenhado apenas como ícone se identifica em uma dica de ferramenta quando você aponta para ele ou o alcança com o teclado. O ⓘ ao lado de um título de página abre quando você repousa o ponteiro sobre ele e permanece aberto quando clicado; Overview, Configurações e Administration dizem ali para que serve a página.

Retratos gerados são a bolha da página inicial: um corpo macio com um brilho e dois olhos em cápsula, achatado, esticado e olhando um pouco diferentemente por pessoa ou agente, em um de seis pastéis crepusculares (ou a cor escolhida no menu do agente), sobre um disco tingido a partir daquela cor — pálido no tema claro, escuro no escuro. Rostos ociosos piscam e olham quando você aponta para qualquer lugar de seu card ou linha, enquanto agentes trabalhando se movem por conta própria e olham para cima enquanto pensam. Pessoas e organizações sem foto mostram suas iniciais, na cor escolhida no perfil da pessoa.

O rosto em um chat vazio e na tela de página não encontrada segue o ponteiro com os olhos e pula quando clicado. Acoplado à borda, o lançador do assistente fica parcialmente visível, o suficiente para mostrar um olho. Nada disso se move quando Motion está reduzido.

Agentes incorporados ganham o mesmo rosto. Imagens enviadas são preservadas. Novas imagens de agentes iniciais usam a mesma família de retratos; uploads guardados existentes não são substituídos automaticamente.

As configurações do chat mostram Browser e Work on antes de Permissions. Notificações de conversa
e conexões de conta permanecem abaixo dos controles de permissão.

As configurações do chat usam um título fixo e botão de fechar acima de um corpo rolável. Ícones de informação explicam os modos de modelo, Browser, Work on e permissão sob demanda; o modo de permissão selecionado mantém sua explicação visível. Em **Knowledge bases → Integrations**, integrações e conexões de serviço usam painéis compactos que se ajustam ao seu conteúdo, com texto explicativo atrás de ícones de informação.

Agentes da conversa são ordenados por sua mensagem mais recente ou execução de nível superior, mais novos primeiro. O trilho recolhido do chat mantém avatares de tamanho completo, sobrepõe até três e oculta participantes mais antigos; a lista completa de participantes permanece disponível na dica de ferramenta. Até uma conversa identificar um participante, a barra lateral mantém um círculo neutro no espaço do avatar.

Quando **Aprovar tudo** está indisponível, as configurações do chat distinguem permissão ausente de decisão de aprovação de uma política da organização que desativa consentimento permanente. Uma pessoa autorizada a decidir aprovações ganha um link para **Orçamento e aprovações**, onde essa política pode ser mudada explicitamente. O chat nunca muda a política da organização automaticamente.

O compositor mostra o modo de permissão ativo ao lado do agente em cada largura, de modo que aprovações fiquem à vista, em vez de atrás de um menu. Abra-o para mudar o modo salvo antes de enviar. As mesmas verificações de permissão e dispensa da organização se aplicam como nos controles do Chat. Chamadas concedidas automaticamente mantêm entradas de auditoria aprovadas; apenas chamadas genuinamente pendentes mostram prompts de aprovação acionáveis.

Nos telefones, caixas de diálogo abrem como folhas inferiores em toda a largura, com uma alça no topo, e não focam um campo de texto ao abrir, de modo que o teclado fique abaixado até você tocar em um. Cabeçalhos compactos de página colocam o título e as ações em uma linha quando cabem. Descrições de contexto abrem a partir da barra de ferramentas do editor.

O compartilhamento contextual abre perto da parte inferior de uma tela de telefone, dentro da altura disponível acima do teclado. Cabeçalhos permanecem fixos enquanto o conteúdo rola. A lista móvel de conversas edita títulos no local e substitui seu conteúdo por compartilhamento; **Voltar** restaura a lista. A busca substitui a lista temporariamente. Escape cancela uma edição de título embutida antes de fechar a lista. Botões mantêm seu tamanho de desktop nos telefones e um anel invisível de 44px ao redor de cada um recebe o toque; entradas e seleções de formulário têm 40px de altura e entradas de texto usam tipo de 16px. A busca de comandos mantém seu campo de busca e controle de fechar visíveis enquanto os resultados rolam.

Campos de busca de catálogo permanecem visíveis e editáveis enquanto suas linhas carregam; carregar não descarta um filtro digitado. Enquanto Inbox e os prompts iniciais carregam na página de novo chat, ambos mostram esqueletos de seu tamanho final, e uma Inbox vazia ou oculta mantém o espaço de sua linha acima do compositor, de modo que a saudação e o compositor não se movam.

Nos telefones, ações primárias de página permanecem visíveis e comandos secundários ficam recolhidos atrás de **Mais ações da página**, o último botão na linha. Resumos longos de página são limitados a duas linhas, o período do painel se torna um botão de calendário em sua linha de abas, e linhas de tabela descartam a coluna de seleção em massa, mantendo o controle que abre um registro.

Filtros da Inbox e o formato de tabela usam seleções. Configurações pessoais e administração da implantação abrem um menu de seções com descrições curtas nos telefones.

Abrir um arquivo de projeto ou workspace abre seu leitor de tela cheia; a seta de voltar retorna às pastas. Caixas de diálogo de etapa de fluxo de trabalho mostram um painel escolhido por vez: configurações, entrada ou saída. Alternar painéis preserva edições; o desktop mantém os painéis lado a lado.

Campos Markdown e editores de arquivo ficam na página e não têm visão expandida separada; uma nota longa na tela do fluxo de trabalho rola dentro de seu card. Descrições e categorias de skill podem ser expandidas acima do editor. O compositor do chat usa menos espaço e limita rascunhos longos contra a altura de tela disponível. Abrir a navegação foca o painel, enquanto Tab ainda alcança seus controles. Nos telefones, a tela do fluxo de trabalho abre com todo o fluxo em vista e começa com o minimapa oculto.

Cabeçalhos de página usam o espaçamento do layout ao redor uma vez. Cards, linhas de barra lateral, abas e estados vazios usam espaçamento compacto no desktop, enquanto controles interativos mantêm alvos de toque maiores.

Botões secundários e filtros de barra de ferramentas compartilham uma superfície preenchida mais visível, rótulos de contraste total e estados distintos de passar o mouse, pressionado e aberto. O seletor de modelo do chat segue o mesmo estilo de ação secundária.

Configurações pessoais usa abas horizontais no desktop e um menu de seções nos telefones. Texto explicativo abre a partir de botões de informação; requisitos, erros de validação e avisos de ação destrutiva permanecem visíveis. Account contém mudanças de senha e sessões ativas.

Títulos de conversa lideram a lista de chat, com nomes de agente e atividade abaixo. Busca, filtros, o quadro e New chat compartilham seu cabeçalho. As ações de uma linha aparecem sobre seu fim enquanto ela é apontada ou focada, de modo que seu título tenha a largura total caso contrário. Filtros de cabeçalho abrem abaixo de seu botão. Recolhida ao seu trilho, a lista mantém apenas **Novo chat** acima dos rostos; busca, filtros e o quadro retornam quando ela abre. A boas-vindas do chat principal mostra o agente ativo e a saudação.

Quando a lista de conversas tem altura sobrando, ela abre grupos de datas mais antigos até o espaço ser preenchido. Grupos de projeto seguem as mesmas escolhas manuais salvas: um grupo que você recolhe permanece recolhido até você reabri-lo, inclusive quando sua conversa ativa muda.

Campos de perfil compartilham uma linha quando há espaço.

Páginas de configurações salvam por meio de uma barra mantida no pé da coluna de configurações enquanto algo está não salvo — **Alterações não salvas**, **Descartar** e **Salvar** — e ausente caso contrário. Em uma página com vários formulários, como Profile ou AI & services, **Salvar** salva os alterados por vez e para no primeiro que é recusado, que mantém seu rascunho. Controles que se aplicam à medida que você os muda nunca chegam à barra. A chave APNs, **Update password**, o editor de comandos slash, o catálogo do console e editores de papel mantêm seus próprios botões.

Cards de capacidade têm um alvo de configurações e um toggle de ativação separado; painéis de configurações mantêm exemplos atrás de um ícone de informação, em vez de repetir a ilustração da galeria.

Caixas de diálogo de categoria de modelo se ajustam ao seu conteúdo; escolher um setor de agente ou skill abre a biblioteca maior. Nos telefones, escolhas de aparência usam linhas compactas com miniaturas.

Instruções de agente e projeto compartilham uma barra de ferramentas compacta para seu título, ajuda e fonte/prévia. Variáveis de prompt começam recolhidas com um resumo das variáveis configuradas; abrir e fechar a seção preserva seu rascunho. Editores de texto e arquivo mantêm calhas consistentes nos telefones; entradas de texto de telefone usam tipo maior sem ampliar campos de desktop.

Nos telefones, focar a mensagem do chat alterna para uma linha compacta de escrita com controles de anexo e envio. Seleção de agente e entrada de voz permanecem disponíveis em **+**. As sugestões de boas-vindas e sugestões de conexão saem de cena enquanto se compõe, e menus de conclusão ficam dentro da altura disponível. Mover o foco do rascunho para Send mantém o layout estável.

Entrar no chat principal foca o compositor assim que ele se torna gravável, inclusive quando o botão de navegação ainda detém o foco durante a conexão. Um controle deliberadamente usado enquanto conecta mantém seu foco.

Cada ação explícita **Novo chat** foca o compositor de novo, inclusive começar de novo a partir de um rascunho vazio; receber um ID de conversa enquanto digita não solicita foco.

Em um telefone, toque em **Responder** sob a resposta mais recente ou segure ao lado de uma mensagem para abrir suas ações. Veja [Reações e ações de mensagem](#reactions). Em um desktop, passe o mouse sobre uma mensagem para ver suas ações.

Prévias HTML carregam caminhos relativos de imagem a partir da pasta do arquivo HTML usando seu acesso existente. Se uma imagem está ausente, o restante da página permanece visível.

Importações CSS, imagens e fontes da prévia resolvem relativamente à sua folha de estilo por meio da mesma fonte de arquivo autorizada. Prévias limitam a recursão a quatro níveis aninhados, 64 ativos, 8 MiB de ativos de entrada e 16 MiB de saída expandida. Links de arquivo de turno mantêm sua conversa ou pasta local original, registrada com a linha do tempo salva; mudar Work on não pode redirecioná-los. Turnos mais antigos sem uma origem registrada não têm links inferidos. Abrir um arquivo local ainda exige sua concessão atual de pasta nativa.

Metadados de link de arquivo guardam apenas um identificador opaco de origem para turnos locais. O mapeamento de pasta fica no desktop que iniciou, com escopo de sua conta e organização; outros participantes e computadores não podem resolver esses links. Origens legadas contendo um caminho local são omitidas ao ler turnos guardados.

O **Visual map** do Builder de agente ajusta toda a configuração ao abrir e quando a tela muda de tamanho. **Redefinir visualização** a ajusta de novo após panorâmica ou zoom. Grupos grandes mostram seis itens e sua contagem restante; selecione um grupo para ler sua lista completa e rolável. O minimapa do fluxo de trabalho mostra todo o grafo e permite mover-se para outra parte sem mudar o zoom.

O painel de teste do Builder pode expandir para um workspace completo sem redefinir sua conversa ou texto não enviado. Comparar duas versões abre esse workspace automaticamente; o botão de tela cheia ou Escape retorna ao Builder. Seletores de versão têm sua própria linha, de modo que os controles de teste permaneçam utilizáveis em painéis estreitos. Nos telefones, alterne entre os chats comparados usando seus botões de versão; ambas as conversas continuam sendo executadas e mantêm seus rascunhos. O prompt compartilhado ainda pergunta a ambos de uma vez.

A navegação mantém layouts de página compartilhados montados sem desvanecer ou animar seções estáticas de configurações ao entrar. A barra de progresso superior também cobre navegação iniciada por botões de ação. A seleção de aba move seu sublinhado entre os rótulos reais; movimento reduzido o mantém estático. Widgets do painel aguardam seu arranjo salvo, páginas dependentes de permissão aguardam o resultado da permissão, e listas de administração começam a carregar em vez de afirmar estarem vazias. Filtros de grupo e publicador de app reservam seu espaço enquanto carregam.

Nos telefones, mensagens enviadas param abaixo dos botões flutuantes do chat, mantendo o retrato do usuário visível. A transcrição inicial e o espaço reservado para uma resposta usam a mesma folga de barra de ferramentas; chats de desktop e incorporados mantêm seu recuo menor.

Agentes padrão concluem uma solicitação avulsa sem manter a resposta aberta para uma pergunta opcional de automação. Perguntas resolvem decisões necessárias para a tarefa atual ou uma automação que a pessoa solicita ou aceita. Cards opcionais de configuração permanecem propostas não bloqueantes.

O botão compacto de fontes abaixo de uma resposta alterna Sources ao lado da conversa, com um painel de largura total nos telefones. Clicar nele de novo fecha o painel; escolher outra resposta alterna suas fontes. Citações embutidas abrem o painel e focam a passagem citada. Cards de navegador igualmente alternam seu próprio painel lateral; escolher uma aba de navegador o mantém aberto. Files e Sources compartilham o espaço lateral: abrir um substitui o outro. Fontes web usam o favicon do site, solicitado sem um referenciador, ou um logotipo de serviço conhecido; um globo permanece quando o ícone está indisponível. Fontes de base de conhecimento mantêm suas marcas de arquivo e visualizador do documento original.

Links web embutidos usam a mesma política de favicon independentemente de conexões MCP. Ícones de sites desconhecidos passam pelo proxy de mesma origem do console e pelo serviço fixo de ícones do DuckDuckGo. Apenas o nome de host é enviado àquele serviço, nunca os cookies, endereço IP, caminho de URL ou consulta do leitor. O proxy recusa redirecionamentos, conteúdo não raster e ícones acima de 64 KiB, e expira após três segundos. Ícones ausentes ou indisponíveis voltam a um globo. Visões inertes de transcrição mantêm imagens remotas e ícones de sites desconhecidos não carregados.

Uma execução de chat que falhou mostra sua falha separadamente da resposta do assistente, fora do trabalho de ferramenta recolhido, inclusive após recarregar a conversa. Um filtro de conteúdo de provedor é identificado explicitamente; respostas brutas de provedor e strings históricas desconhecidas de erro não são copiadas para transcrições compartilhadas. Trabalho parcial permanece disponível, e trabalho que falhou não é rotulado como concluído.

A busca de conversas verifica títulos e texto de mensagem indexado, inclusive chats arquivados que você pode ler. Resultados mostram trechos em texto simples com correspondências destacadas e contagens de mensagens. Use as teclas de seta e Enter para abrir um resultado. Falhas de busca oferecem uma nova tentativa, em vez de aparecer como um resultado vazio.

## Experiência do console { #console-experience }

Administradores da implantação escolhem a disponibilidade em **account menu → Admin → Implantação → Identity**. Administradores da organização definem padrões iniciais nas configurações **IA e serviços** da organização. Cada membro pode substituir esses padrões em **Configurações → Perfil**, apenas para o workspace atual. **Inbox preview**, **Prompt suggestions**, **Welcome greeting** e **Feature hints** são escolhas independentes. Um elemento desativado pela implantação permanece indisponível; um membro pode substituir um padrão da organização. Tema, estilo e idioma permanecem para toda a conta.

Ocultar a prévia da Inbox deixa a Inbox completa e a fila de aprovações disponíveis. Dicas de recurso controlam texto genérico de descoberta e a dica do compositor `/` e `@`; rótulos essenciais de campo e dicas de ferramenta permanecem disponíveis. Essas escolhas mudam a apresentação, não permissões de recurso ou comportamento do agente.

**Setup reminders** segue a mesma hierarquia: disponibilidade da implantação, padrões da organização, depois escolhas pessoais. Escolha se eles aparecem e se a dispensa dura 1, 3 ou 7 dias. O padrão é um dia. O servidor calcula o horário de retorno para este vínculo; nenhum agendamento de notificação ou tarefa bem-sucedida é criado. Desligar lembretes deixa o link manual de configuração em Profile.

Configurações da implantação também oferecem um horário opcional **Announcement expires**. O servidor para de devolver aquele anúncio após o prazo; páginas abertas recebem isso por meio de sua consulta regular de avisos. **Planned maintenance end** é informativo: ele nunca reabre o aplicativo. Um administrador encerra a manutenção explicitamente. Campos de data mostram o fuso horário do dispositivo e guardam instantes UTC cientes.

A administração é acessada a partir do menu da conta. Suas configurações usam as abas compartilhadas e preservam rascunhos ao mudar de seção. Memory e Notes preenchem seu workspace restante, rolam suas próprias linhas e mantêm um rodapé **1 / 1**. O Architect comum agora usa a mesma família de retratos gerados que outros agentes; uploads personalizados permanecem intactos. Visões da Inbox compartilham seu tratamento de linha, e arrastar no Kanban pré-visualiza o card real. A configuração guiada mantém um layout consistente de título, formulário e ilustração por seus passos posteriores; continuar um perfil inalterado não relata um salvamento.

### Navegação e prompts do produto { #console-presentation }

Em **Admin → Implantação → Identity → Console availability**, um operador escolhe quais entradas de navegação e prompts opcionais do produto as organizações podem oferecer. Organizações configuram **Console for each role** em **IA e serviços**: selecione um papel incorporado, esboce sua navegação, revise a prévia e salve. **Simple assistant** seleciona Chat, Inbox, Projects e Documents; é uma predefinição opcional, não um novo padrão para contas existentes.

Naquele editor de papel, **Search → Configurações** controla se páginas de configurações pessoais aparecem na busca de comandos. **Simple assistant** deixa esta escolha desligada. Membros ainda podem abrir **Configurações** a partir de seu menu de conta.

Membros podem estreitar essa seleção em **Configurações → Perfil → My navigation**. Seu editor coloca **Usar**, **Construir** e **Administrar** em uma escolha acima da lista — os papéis sobre os quais o passo de papel da integração inicial pergunta, produzindo a mesma navegação. **Usar** mantém Overview, Chat, Inbox, Projects, Apps e Documents. **Construir** é o padrão da organização: a seleção herdada, que segue a organização e a implantação à medida que elas mudam. **Administrar**, oferecido a pessoas que detêm as configurações da organização, salva cada página que a organização oferece como a lista própria da pessoa.

O editor não tem prévia própria: a barra lateral ao lado dele é o resultado. Ele lista as seções em uma coluna, de cima para baixo como a barra lateral que ele edita, mantém apenas Descartar e Save em seu rodapé e abre como uma folha inferior nos telefones.

Uma seleção vazia intencionalmente oculta cada entrada primária. Páginas que a organização oferece, mas a seleção oculta, ficam a um clique em **Mais**, a última linha da barra lateral: ela abre ao lado da barra lateral e lista apenas as páginas que a pessoa pode abrir, sob os títulos que a barra lateral completa usa, aparece como um ícone com seu nome na dica de ferramenta no trilho recolhido, aparece também na gaveta do telefone e está ausente quando nada está oculto.

Rascunhos de navegação exigem **Salvar** e avisam antes de sair com alterações não salvas. Configurações da conta, troca de organização e recuperação de administrador permanecem acessíveis. Ocultar uma página não revoga sua permissão: uma pessoa autorizada ainda pode abrir sua URL. Verificações normais de permissão são executadas após a filtragem de apresentação.

A prévia embutida de papel mostra navegação filtrada pelo papel selecionado e pelas próprias permissões do administrador. **Open console preview** também mostra juntos os cards de painel permitidos, restrições de galeria e visibilidade de prompts do produto. Ela usa o rascunho atual de navegação e padrões de papel salvos, antes das escolhas pessoais de qualquer membro. Cards de painel são espaços reservados: a prévia não personifica uma pessoa nem carrega dados privados de widget. Contagens de galeria são limites superiores antes da disponibilidade conectado/instalado e permissões de recurso, não totais ao vivo de catálogo.

**Product prompts** controla independentemente o convite de desktop e sugestões automáticas de versão/instalação móvel, nos níveis de implantação, organização e vínculo. Uma preferência pessoal não pode substituir uma restrição da organização ou da implantação. Avisos de manutenção, disponibilidade de serviço e segurança mantêm seu comportamento existente; um app instalado não é desativado ao ocultar seu convite.

### Catálogos e painéis de papel { #console-catalogs }

**Console for each role** também controla as galerias MCP e Skill. Escolha todas as entradas disponíveis, uma lista de permissões explícita, ou apenas servidores conectados pela organização / skills instaladas visíveis. Limites de galeria da organização se aplicam a papéis sem gerenciamento de catálogo; gerentes ainda obedecem a tetos da implantação e pessoais. Membros podem estreitar suas próprias galerias em **Configurações → Perfil → Catalogs**. Listas de permissões vazias deliberadamente não oferecem entradas.

Limites de catálogo mudam a descoberta, não a autoridade de ferramenta. Contas acessíveis existentes permanecem gerenciáveis em **Connected**, e vínculos de agentes publicados mantêm suas verificações de acesso existentes. Totais de busca e paginação são filtrados no servidor. Uma skill privada pertencente a outra pessoa nunca é anunciada como uma cópia instalada para um leitor que não pode vê-la. Uma política de console atualizada invalida resultados de galeria em cache.

Para o **Default dashboard** de um papel, primeiro arranje e salve seu próprio painel, depois copie esse arranjo salvo nas configurações do papel. Revise a prévia de layout sem dados e salve separadamente. Filtros fixados a uma pessoa ou agente devem ser removidos antes de compartilhar um padrão de papel. Isso impede que um arranjo pessoal distribua identificadores privados por meio das configurações da organização. Layouts mantêm larguras, alturas, seções e opções de apresentação suportadas; vetores ou dados de widget não são copiados.

Um padrão de papel configurado se torna o painel inicial daquele papel. O arranjo salvo de uma pessoa tem precedência, inclusive um layout intencionalmente vazio. Redefinir seu arranjo herda o padrão do papel de novo. Um padrão de papel ausente preserva a página inicial padrão. Verificações de permissão de widget ainda são executadas por último para cada leitor. Uma leitura de layout ou política que falhou mostra um erro e nova tentativa, em vez de renderizar brevemente outro layout.

### Custos no chat { #chat-cost-visibility }

**Chat costs** segue uma hierarquia mais estrita: disponibilidade da implantação → público da organização → escolha pessoal. A implantação pode ocultar custos em todo lugar no chat. Nas configurações **IA e serviços** da organização, escolha **Everyone** (o padrão), **People with access to spend** (`budgets:manage` ou `runs:view`), ou **Nobody in chat**. Em **Configurações → Perfil**, membros podem ocultar custos para si mesmos, mas não podem substituir uma restrição acima deles.

A regra se aplica a preços de resposta, custos de delegação, totais de conversa e porcentagens de orçamento, inclusive transcrições salvas, streams ao vivo e reconectados, chats compartilhados e continuações de perguntas e respostas. Metadados financeiros retidos são omitidos da resposta do chat; leituras de token e contexto permanecem disponíveis. Isso não reescreve respostas de agente ou conteúdo arbitrário de ferramenta. Contabilidade e aplicação de orçamento continuam inalteradas. Custos de Atividade e do painel mantêm suas permissões existentes.

## O painel { #the-dashboard }

A página inicial é uma **grade arranjável de widgets**, e ela é a resposta para
"o que está acontecendo" sem abrir cinco páginas.

Cinquenta e sete cards existem. Você não verá todos eles: **um card é controlado pela
permissão de que seus dados precisam**, de modo que um widget que você não pode ler nunca seja montado e
suas consultas nunca sejam emitidas — exceto suas próprias notificações, abaixo, que precisam
apenas que você esteja conectado. Uma faixa vazia desaparece com seu título, em vez de
ficar ali vazia.

Um toggle no topo diz de quem é o painel e oferece apenas as visões que você
pode abrir. Todo mundo abre em **Me**:

| Visão | Responde |
| --- | --- |
| **Me** | Seu período, Briefing e dicas Discover; conversas recentes, projetos, seus agentes, agentes que você mais usa e visuais recentes. Cards de decisão, tópico em segundo plano e recurso compartilhado são omitidos desta visão pessoal padrão. |
| **Organização** | A página arranjável abaixo |
| **Group** | Os membros de um [grupo](departments.md) — suas execuções, gasto, modelos, quando trabalham e quem mais o usa. Escolha o grupo ao lado do toggle. Um grupo cujos membros não executaram nada no período diz isso uma vez, com um caminho para o grupo, em vez de mostrar uma página de cards vazios |
| **Implantação** | Apenas para um [administrador da implantação](permissions.md) — totais da plataforma, saúde, tenants mais movimentados, avaliações |

O Briefing pessoal alinha cada título e fonte com suas ações. Discover o segue diretamente. Visuais recentes ajustam suas imagens dentro de prévias centralizadas. Perguntas respondidas param de aguardar quando o servidor inicia sua continuação admitida. Clicar em um toast dispensável o fecha com uma saída curta; avisos de carregamento permanecem visíveis.

Cards de gerenciamento de qualidade, inclusive **Agents that need attention** e **Improvements waiting for you**, permanecem disponíveis na visão da organização por meio de **Customize**. Suas decisões, permissões e links para os fluxos de melhoria de agente estão inalterados. Contagens pessoais de espera incluem aprovações de ferramenta do leitor, perguntas de chat em espera e propostas abertas da Inbox.

A visão da organização mostra os cards que respondem com dados, agrupados em
faixas. O restante — integrações, canais, rotinas, sincronização de conhecimento, departamentos,
membros, sandboxes — aguarda no catálogo, a um clique em **Customize**:

| Faixa | Responde |
| --- | --- |
| _(sem título, no topo)_ | O resumo, execuções ao longo do tempo e como elas terminaram |
| **Needs attention** | O que está aguardando: [aprovações](governance.md#approvals), falhas recentes, margem de orçamento, suas [notificações](#the-bell) mais recentes |
| **Usage & cost** | Quais agentes são usados, gasto, [minutos de voz](#voice-calls), quando o trabalho acontece, de onde vêm as execuções, mistura de modelos, latência, qualidade da resposta, quem o está usando |

**Approval outcomes** aguarda no catálogo, para quem pode ver fluxos de trabalho. Ele mostra como
as pessoas decidiram os [etapas de aprovação](workflows.md#running-a-workflow) que os fluxos de trabalho do período
lhes pediram. Ele mostra a parcela aprovada como proposta, as edições e sua
mudança mediana, o tempo para decidir e os cinco fluxos de trabalho com mais solicitações. Ele está
vazio quando nenhuma solicitação cai no período do painel.

**Workflow logs** também aguarda no catálogo, para quem pode ver fluxos de trabalho. Ele mostra as
linhas mais novas que os [Quick Logs](workflows.md#the-logs-page) dos fluxos de trabalho que você pode ver escreveram, apenas execuções
reais, e quantas linhas as últimas 24 horas adicionaram, erros entre elas. Uma linha faz link para
sua execução e o nome de seu fluxo de trabalho para a página Logs daquele fluxo de trabalho. Ele está vazio até um passo
com um Quick Log ter sido executado, e ignora o período do painel.

O painel abre com **Get started** até cada um de seus passos ser feito: contar aos
agentes sobre você, iniciar uma conversa, conectar um serviço com sua própria
conta, configurar uma rotina e construir um agente — esse é uma pergunta ao
AgenticOS, que o constrói com você. Alguém que constrói agentes tem os
passos da organização depois daqueles: publicar um agente, dar a ele uma base de conhecimento, adicionar
departamentos, convidar um colega de equipe e — para quem pode — colocar um agente em um app de chat.
Cada passo é marcado a partir do que existe, onde quer que tenha sido feito, não a partir de um clique no
card; fechar o card o oculta naquele navegador.

Sua própria visão também mostra **Discover AgenticOS**, primeiro na página enquanto você não tem execuções no período. Um card vazio mantém seu tamanho e diz o que o preencherá, e o resumo desenha suas linhas de tendência a partir de cinco execuções.

Ele começa com assinaturas pessoais de Claude
Code, ChatGPT (Codex) e Antigravity, uma primeira tarefa de chat e usar o
AgenticOS a partir de um cliente de codificação existente. Blocos adicionais cobrem conexões pessoais de
ferramenta, projetos e memória, seguidos por sandboxes, subagentes, apps,
rotinas, canais, uso de navegador, conhecimento e skills. Cada um faz link para sua configuração ou
visão de trabalho; ações dependentes de permissão aparecem apenas para pessoas que podem usá-las.
Feche um bloco, ou todos eles; isso também é mantido no navegador.

Gráficos ao longo do tempo escolhem seu próprio passo. O intervalo da primeira execução do período até agora
é desenhado em no máximo 48 pontos, no passo mais fino que cabe — um minuto, cinco,
quinze, uma hora, três ou seis horas, um dia, uma semana — de modo que as execuções de uma tarde sejam lidas
em minutos e as de um trimestre em semanas, em vez de como um pico na borda direita.

### Rearranjando-o { #rearranging-it }

Arraste um card, redimensione-o, oculte um. O arranjo é **seu** — com escopo de você
e da organização em que você está, não da organização —, de modo que mudá-lo não mude a
página de mais ninguém.

Salve um arranjo como uma **predefinição** nomeada para manter mais de um e alternar
entre eles. Um nome duplicado é recusado, em vez de sobrescrever silenciosamente o
snapshot que você pretendia manter.

!!! info "O controle é executado por último, sobre o que quer que lhe seja entregue"

    Um arranjo salvo pode reordenar e ocultar, mas não pode revelar. A filtragem de
    permissão é executada depois que o layout é resolvido, quer o layout tenha vindo do
    padrão ou do seu próprio salvo.

## Seus agentes na barra lateral { #agents-sidebar }

**Explore** lista os agentes com os quais você pode conversar e os apps publicados que você pode
abrir nesta organização. Pesquise por nome ou filtre por departamento, tipo,
categoria ou tag. **My departments** usa seus vínculos atuais de grupo.
Fixe um card para adicionar um atalho na barra lateral. Fixações e escolhas recentes são específicas da
sua conta, organização e navegador. O seletor de agente no chat coloca agentes fixados
e recentes primeiro e pesquisa nomes e descrições.

A seção **Agentes** da barra lateral do chat lista os agentes trabalhando para você: os que você fixou, os cinco que você usou mais recentemente nas últimas duas semanas, os cinco que você fez e editou nesse tempo (rascunhos também) e qualquer agente com uma execução em seu nome. O mais exigente vem primeiro: aguardando você, depois parado, depois trabalhando, depois pensando, depois uma resposta que você não abriu, depois ocioso. Apenas suas próprias execuções contam: chats que você iniciou, rotinas que você criou e trabalho que um agente delegou para você. A execução de outra pessoa de um agente compartilhado aparece na própria página do agente, não aqui.

Ela lista cada agente trabalhando, aguardando, parado ou com uma resposta pronta, cada agente fixado e os três primeiros caso contrário; o restante aguarda atrás de **N more agents**. A seção aparece enquanto **Group chats by project** está ligado; uma lista simples de chats a deixa de fora. Para movê-la abaixo dos chats, ocultá-la ou mostrá-la sobre uma lista simples, abra **Filter and sort → Layout**. Aquela aba também oculta **Shared with you** e desliga os títulos por dia. Seu título a recolhe como os grupos de chat abaixo, e a escolha é lembrada com a deles.

Um anel ao redor de cada rosto mostra o estado: um arco na própria cor do agente gira enquanto ele pensa ou executa uma ferramenta, um anel âmbar respira enquanto ele aguarda sua aprovação ou resposta, um anel vermelho fica quando ele parou, e uma marca verde fica em seu canto enquanto uma resposta concluída está não aberta. Um agente ocioso não tem nada ao redor de seu rosto, e um rascunho que você não publicou está acinzentado. Com movimento reduzido, o arco é um anel parado. A seção pergunta de novo no momento em que um turno de chat começa ou termina, de modo que o anel acompanhe seus próprios chats de imediato.

Enquanto ele trabalha, uma luz passa sobre a linha sob seu nome. Recolhida ao seu trilho, a lista de chat mantém esses rostos e seus anéis acima dos chats: passar o mouse sobre um referencia o agente e o que ele está fazendo, e um clique abre o que sua linha abriria. A linha sob o nome diz o que a execução pede de você ou o que resultou dela:

| Estado | A linha diz |
|---|---|
| Trabalhando | O passo em que ela está, e há quanto tempo |
| Aguardando uma aprovação | A ação, por exemplo **Approve: Send email** |
| Aguardando uma resposta | Sua pergunta |
| Resposta pronta | A primeira linha da resposta |
| Parado | A primeira linha do motivo |

Uma execução em um chat de projeto referencia o projeto. Uma marca de monitor ao lado do nome significa que uma execução tem seu navegador ou desktop aberto. Um agente com mais de uma execução por vez, como dois chats ou um chat e uma rotina, mostra sua contagem ao lado de seu nome, por exemplo **×2**; sua linha segue a execução mais exigente.

Clicar em uma linha abre onde o trabalho está: a conversa de sua execução mais exigente, a própria execução quando ela não tem conversa ou, para um agente ocioso, seu último chat com ele, um novo quando você não tem nenhum, e o construtor de um rascunho. A caneta ao lado de um agente publicado sempre inicia um novo chat. Repouse o ponteiro sobre uma linha, ou pressione a tecla de seta para a direita nela, para listar cada execução atrás dela. A partir dessa lista, você pode:

- **Aprovar** ou **Rejeitar** a chamada que uma execução pausou, sob as mesmas regras da fila de aprovações. Quando sua última chamada é decidida, a execução continua em seu chat.
- Responder à pergunta de uma execução: escolha uma de suas opções, ou digite uma resposta e **Enviar**. Uma execução que faz várias perguntas, ou pede várias escolhas, oferece **Answer in chat** em vez disso.
- **Watch the screen** de uma execução com seu navegador ou desktop aberto. A visão ao vivo permite que a pessoa para quem a execução age assuma o controle.

Cada linha também inicia um **Novo chat** com seu agente e tem uma fixação. Fixações são por pessoa. Abrir uma resposta concluída a tira da lista, e uma execução encerrada sai após sete dias.

### A aba Background de um agente { #background-tab }

A página de um agente tem uma aba **Background** para o trabalho que ele faz sem ninguém no teclado: suas rotinas e watches, e suas execuções sem supervisão mais recentes, cada uma referenciando a rotina que a iniciou. **Needs attention** no topo lista o que olhar: uma rotina que parou a si mesma, precisa de configuração, gastou seu orçamento mensal ou falhou em sua última execução; um watch que parou ou continua falhando; e execuções de rotina que terminaram em um problema esta semana.

## Routines e watches { #routines-and-watches }

Criar uma rotina revisa seu acesso de uma vez: leituras são executadas, ferramentas que mudam algo são executadas livremente apenas quando você pode permiti-las, e todo o resto pergunta. O escudo na linha de uma rotina abre **Routine access**: uma aba **Tools** com **Executar livremente**, **Perguntar antes** ou **Off** para cada ferramenta e uma linha para agentes delegados, e uma aba **Fontes** com aquilo a que a rotina pode ter acesso.

Crescimento além das fontes revisadas, um vínculo alterado ou um prompt alterado bloqueia a rotina até você revisá-lo; remoções e mudanças de instruções ou modelo não. Aprovações de agente, aprovações obrigatórias da plataforma e consentimento de pasta nativa ainda se aplicam. Onde permitido, **Trust the agent** deixa um agendamento seguir seu agente e mostra um selo **Trusts agent**. Veja [Acesso de rotina](governance.md#routine-access).

A visão de calendário de uma tabela pode desenhar execuções futuras de rotina como sua camada **Agent runs**, com **Executar agora** para quem gerencia a rotina; veja [Visões de calendário](virtual-tables.md#calendar-views).

Execuções de uma nova rotina são coletadas em um chat somente leitura. Escolha um chat separado por execução para continuar a conversa diretamente, ou bifurque o histórico compartilhado.

Se **Skip this run** impede uma ocorrência sobreposta, o histórico registra o motivo sem iniciar ou cobrar outra execução. Você pode parar uma execução aguardando diretamente neste histórico quando o servidor o permite. Parar preserva seu gasto e deixa a próxima ocorrência agendada prosseguir. Pulos repetidos atrás da mesma execução inacabada compartilham uma entrada de histórico.

Nomes de rotina quebram nos telefones. Uma busca sem correspondências oferece **Clear search**; **Tentar novamente** recarrega tarefas e watches após uma falha de leitura. A edição de agendamento e evento rola entre um cabeçalho fixo e rodapé de ação. Escritas de rotina congelam campos e dispensa até se resolverem; uma recusa preserva o rascunho.

Routines tem duas abas. **Agent routines** executa um agente escolhido em um agendamento ou
evento, com suas ferramentas configuradas; execuções aparecem em Atividade. **My watches** apenas
lê suas contas pessoais conectadas e envia achados para sua Inbox privada.
Cada verificação faz no máximo 30 solicitações de modelo, com resultados longos aparados, de modo que um watch
em um workspace grande permaneça barato. Cada aba tem seus próprios controles de criação. `/routines?tab=watches` abre watches.

Organization → AI & services mostra cards individuais com toggles e configurações expansíveis. Daily briefing & suggestions usa um modelo, orçamento e agendamento de entrega; mensagens de monitoramento e boas-vindas têm seus próprios cards. Mudanças em qualquer um deles aguardam a barra de salvamento da página, que os salva ou descarta juntos.

Rotinas agendadas, de evento e de monitoramento usam a mesma moldura de caixa de diálogo, com um cabeçalho e navegação fixos e um formulário rolável. Criar um watch percorre Configure, Message e Schedule; Back preserva seu rascunho. Seletores de agente mostram os mesmos avatares que o chat. Configurações de execução e entrega do watch vivem juntas sob um painel Advanced options.

No painel, Discover começa com contas pessoais e tarefas cotidianas. Passe o mouse sobre um
sparkline _Your period_ para ler seu intervalo e valor; gasto é formatado como dinheiro.
Projetos mostram descrições, e linhas de agente usam os mesmos avatares que o chat.

Cards do painel usam as mesmas linhas compactas, marcas de serviço e rótulos de status. Contagens e gráficos se adaptam à largura do card, inclusive layouts personalizados. Espaços reservados de carregamento seguem o tipo de conteúdo sendo carregado; um briefing indisponível mostra uma nova tentativa, em vez de afirmar que nenhuma proposta existe.

Um novo chat saúda você pela hora local e mostra um compositor compacto. Files flutua acima da transcrição em cada largura de chat. Chats estreitos colocam configurações ao lado de Files; chats mais largos mantêm configurações e o escudo de permissão ao lado do modelo. O uso de contexto permanece um ícone até ser aberto.

A linha da Inbox de novo chat mantém estados de carregamento, falha e vazio distintos. Ditado e chamadas usam a mesma superfície clara que o compositor. O widget Architect compartilha a ação primária e os controles de ditado.

Antes da primeira mensagem, Files e uso de contexto permanecem visíveis, mas desativados. O menu de anexo mostra suas ações disponíveis diretamente. Controles de chat usam seções compactas para conexões e aprovações lembradas; prévias da Inbox mostram fonte e prioridade.

Anexos ficam dentro do compositor em uma linha rolável. Imagens seguras mostram uma miniatura local enquanto enviam; uploads pendentes mostram um spinner indeterminado, em vez de uma porcentagem inventada. Sublinhados de aba e seleções segmentadas deslizam entre escolhas, com seleção imediata quando o movimento está reduzido.

No compositor do chat, digite `-`, `*` ou `1.` seguido de um espaço. **Shift+Enter** continua a lista, e **Tab** ou **Shift+Tab** muda a indentação. Em um item vazio, **Backspace** ou **Shift+Enter** encerra a lista. **Enter** envia o Markdown. Para ver destaque de sintaxe enquanto digita, inicie um bloco de código com três crases e um nome de linguagem como `python`.

Sem um destinatário, Send permanece desativado e você pode continuar editando. Escolha um agente ou um fluxo de trabalho para enviar o rascunho. Em um compositor vazio, **Cmd+Z** ou **Ctrl+Z** restaura o último texto limpo naquele chat. Arquivos já enviados ficam na mensagem original.

Se a lista de agentes falhar ao carregar, abra o seletor e escolha **Tentar novamente**. Uma atualização que falhou preserva sua seleção. Perguntas respondidas mostram os rótulos que você escolheu, e respostas longas quebram dentro do card.

Novos chats mostram até quatro prompts de abertura do agente ativo abaixo do compositor, ou dois acima dele em um telefone. Selecionar um o adiciona a um rascunho editável. Digitar oculta esses prompts sem mover o compositor; limpar o rascunho os restaura. Focar o campo vazio mantém sua dica estática de comando `/` e recurso `@` visível. Confirmação IME não envia uma mensagem.

Pessoas que podem decidir apenas suas próprias chamadas da plataforma têm acesso a essas aprovações por meio da Inbox. Leituras da Inbox e de aprovações reutilizam dados em cache imediatamente entre navegações, tratam leituras como frescas por 30 segundos e mantêm entradas não usadas por 30 minutos. Uma falha de atualização mantém itens em cache na linha de novo chat com uma marca de nova tentativa. Trocas de conta e organização mantêm o comportamento existente de limpeza de cache.

Campos compartilhados do console, linhas de menu, seletores, abas e seções de configurações usam a mesma apresentação compacta. Uma seleção aberta sem nada para escolher diz **Nothing to choose from yet**, e um seletor de chave de cofre sem chaves diz **No keys yet**, em vez de abrir como um painel vazio. Recolher um formulário opcional preserva seu rascunho; um campo obrigatório inválido pode reabrir sua seção. Seções expansíveis nativas compartilham espaçamento de gatilho e animam onde dimensionamento intrínseco é suportado, com abertura nativa comum em outros lugares. Movimento reduzido e alvos de toque maiores permanecem disponíveis.

Abrir uma conversa salva mostra espaços reservados de transcrição diretamente, sem piscar sugestões de boas-vindas; a barra lateral e a transcrição carregam independentemente. Envios explícitos deslizam a mensagem para perto do topo; mensagens em fila não reposicionam o leitor. Entrada de rolagem, toque e teclado cancela o deslizamento. Menus e caixas de diálogo compartilhados usam transições pequenas e suavizadas; a preferência Motion desativa o movimento.

O chat principal usa um compositor largo. Sua biblioteca de modelos agrupa provedores conectados primeiro, com logotipos de provedor e nomes capitalizados, com uma lista Models e uma aba separada de conta ou chave. Selecionar um modelo o aplica diretamente. Credenciais ausentes podem ser adicionadas por meio dos formulários existentes do Cofre dentro do seletor, inclusive credenciais estruturadas de provedor; as permissões existentes e a validação de modelo ainda se aplicam. Os controles de microfone e Send fazem transição à medida que o rascunho muda.

## A Inbox { #the-inbox }

**Caixa de entrada**, sob Chat na barra lateral, é o que a plataforma trouxe a você por conta
própria: o que seus [watches](governance.md#proactive-work) encontraram em suas conexões
e o que o olhar noturno propôs. O número ao lado dela é quantos aguardam. Ela
parece uma caixa de correio: uma linha cada, urgentes primeiro, de onde veio e
quando, e as respostas na linha. Uma linha mostra uma linha do que se trata, e
pressionar aquela linha expande o resto; uma solicitação de aprovação expande os argumentos da chamada
a partir da própria solicitação, com **Aprovar** e **Rejeitar** no mesmo nível dela.
Filtre por de onde eles vieram, ou abra
**Concluído** para o que você já aceitou ou recusou, e traga um recusado de volta.
**What they found** no card Watches sob Routines a abre filtrada para
watches. Linhas mais curtas encabeçam seu painel como **Briefing**. A linha da Inbox de novo chat oferece os primeiros poucos, um por vez.

**Questions waiting for you** aparece sob **All** e **Urgent** quando um agente de chat web está aguardando sua resposta. A linha mostra o chat, o agente e o horário de expiração. Abra-a para responder no chat original; abri-la sozinha não a limpa. O item conta como aguardando até a execução continuar, ser cancelada ou a pergunta expirar. Apenas a pessoa a quem o agente perguntou o vê na Inbox, independentemente de permissões de aprovação.

**Workflow questions waiting for you** aparece sob **All** e **Urgent** quando
um agente de fluxo de trabalho precisa de sua resposta. Cada entrada referencia o fluxo de trabalho e o passo.
Escolha **Answer** para abrir o formulário daquele passo na página da execução. O item fica na
Inbox e nas contagens de espera até você responder, a pergunta expirar ou a execução terminar.

O que um watch encontra que não precisa ser ouvido de uma vez aguarda sua manhã: na
hora que a proatividade da sua organização mantém, uma notificação e uma mensagem
direta de cada um de seus bots de Slack, Teams e Mattermost que conhece você listam
o que há de novo. Cada achado está em apenas um briefing.

Com **Resumo diário e sugestões** ligado, o mesmo briefing é enviado uma vez por dia
mesmo sem achados, quando há algo a dizer desde o último:

- **Overnight** — quantas de suas rotinas, watches, gatilhos e agendamentos
  terminaram, falharam ou foram interrompidos por um orçamento.
- **Waiting for you** — aprovações, perguntas de agentes e execuções que deixaram um
  passo controlado em sua resposta para você terminar porque ninguém pôde aprová-lo.
- **New in your memory** — quantas coisas seus agentes recém-lembraram sobre
  você, com um link para **Configurações → Memória**, onde você pode revisar ou desfazer cada uma.

A mensagem carrega apenas contagens. O que foi lembrado fica no console,
porque um app de chat é um terceiro. **Configurações → Assistente** deixa você de fora.

O alternador de organização fica abaixo da marca no topo da barra lateral e mostra
o nome e o avatar da organização ativa. Abra-o para trocar de organização ou
ter acesso às ações de gerenciamento e criação de organização. A barra lateral recolhida
mantém o avatar como o alternador; o menu do telefone oferece o mesmo controle. Configurações da conta
ficam no menu da conta na parte inferior.

A busca fica acima dos destinos da barra lateral, com seu atalho de teclado visível
em um computador. Notificações e o menu da conta ficam abaixo da lista rolável.
Em dispositivos de toque, botões, campos, abas e escolhas de menu compartilhados têm áreas de acerto maiores. Caixas de diálogo usam a altura visível acima do teclado na tela; painéis laterais
mantêm o foco de teclado dentro e o devolvem a quem abriu quando dispensados. No campo de busca de uma lista,
Escape limpa a consulta primeiro e fecha sua caixa de diálogo na próxima pressão.

## O sino { #the-bell }

No pé da barra lateral: uma contagem corrente do que você ainda não leu,
e um clique abre a própria lista. Diferente do widget acima, abri-la busca
a página que você está olhando, não uma prévia de cinco cards — **Load more** continua
paginando para trás pela organização em que você está atualmente, mais qualquer coisa
endereçada à implantação como um todo, até chegar ao que envelheceu para fora.

Cada linha começa com do que se trata: o rosto do agente, com um selo de como
sua execução foi, ou um ícone para o tipo de evento — verde para uma execução concluída ou um
servidor MCP de volta, vermelho para uma falha ou um orçamento gasto, âmbar para uma aprovação
ou um aviso de orçamento.

Troque de organização e o sino é o daquela: uma notificação da
organização que você deixou não se foi, ela está atrás do alternador. Um administrador da implantação
é a única exceção — o dele não é restringido pela organização em que
ele por acaso está agindo, porque um público "admins" o acessa sem
um vínculo pelo qual delimitar o escopo.

Uma linha com um destino é um link; uma sem — a transmissão do próprio administrador, na maioria
das vezes — é apenas algo para marcar como lido. Marcar uma como lida, ou tudo de uma
vez, atualiza a contagem imediatamente; nada aqui aguarda um recarregamento de página. "Mark
all read" varre até cinco mil linhas não lidas, em lotes, e depois pede
a contagem de novo, de modo que um acúmulo maior que esse deixe o selo mostrando o que
ainda está não lido e um clique adicional o termine, em vez de o selo afirmar
uma caixa de entrada pela qual ele apenas parcialmente trabalhou.

Cada clique sempre vai mais longe, mesmo onde todo o lote era linhas que o leitor
não pode mais ver. Ele nunca as marca: a verificação é contra permissões _atuais_,
de modo que alguém rebaixado por uma semana e restaurado encontraria os avisos de segurança daquela semana
já lidos. Em vez disso, uma varredura truncada diz onde parou,
e o próximo clique retoma dali.

Tanto a contagem quanto a varredura dizem quando pararam naquele limite, em vez de no
fim da caixa de entrada —
`approximate` em `GET /notifications/unread-count`, `remaining` em
`POST /notifications/mark-all-read` — porque uma contagem de exatamente o limite e uma
contagem genuína de exatamente o limite são, caso contrário, o mesmo número.

Lido não é o mesmo que ido, e ambos são oferecidos. Passar o mouse sobre uma linha revela uma
cruz que a tira da lista; **Clear** no cabeçalho tira
tudo atualmente listado, lido e não lido igualmente. Limpar algo não lido
também o marca como lido, porque uma linha a que nada na tela pode ter acesso não deve continuar
contando para o selo. Como "Mark all read", uma limpeza é limitada — mil
linhas — e um acúmulo mais longo leva um segundo clique.

O que uma linha limpa _não_ faz é voltar. A notificação é mantida e
para de ser listada, em vez de ser excluída, que é o que torna isso verdadeiro:
a caixa de entrada reconhece uma repetição pelo fato que ela descreve, de modo que uma linha excluída é uma que a
próxima verificação de orçamento ou a próxima nova tentativa escreveria de novo. Dispensar um alerta
com o qual você lidou é, portanto, final, para aquela ocorrência — um _novo_, sobre
um fato novo, ainda chega. Linhas também envelhecem para fora por conta própria: noventa dias após
serem escritas, se foram lidas, um ano independentemente.

O que chega aqui e o que pode ser desligado é [da Governança](governance.md#alerts)
explicar — esta página é apenas os dois lugares onde você lê isso: o sino para o que
acabou de acontecer, o card do painel para um punhado dos mais recentes, na próxima
vez em que você abrir a página.

## O assistente { #the-assistant }

O **Architect** fica no cabeçalho do telefone ao lado das notificações e no
canto inferior direito no desktop, quando um administrador o liga. Ele está desligado
por padrão: uma nova organização não recebe nenhum agente Architect, e o **AgenticOS** faz
o mesmo trabalho em **Chat**. **Organização → IA e serviços → AI Architect** o liga,
o que o instala; uma organização que já o tinha o mantém. Uma vez ligado,
ele é compartilhado com todos que podem executar agentes (`agents:run`). Ele é vinculado ao
[próprio servidor MCP da plataforma](mcp.md#agenticos-as-an-mcp-server). Pergunte a ele quais
agentes podem responder a perguntas de reembolso, por que a execução da noite passada falhou, ou o que há em uma
base de conhecimento.

Diga a ele o que um agente deve fazer e ele constrói um com você, uma pergunta por
vez, cada uma com respostas propostas: ele escolhe as capacidades, a base de conhecimento
e o modelo, diz por quê em uma linha, esboça o agente, testa-o em suas próprias
perguntas como o rascunho não publicado, corrige o que estava errado e o publica quando
você aprova. Ele configura uma rotina da mesma forma.

Antes que qualquer coisa mude, ele mostra a você o que aprovar: um rascunho de agente como o
próprio rascunho — onde ele é criado, seu nome, o que ele pode fazer e suas
instruções — e qualquer outra coisa como a chamada exata. Ele age com suas
permissões, de modo que encontre e faça o que você poderia, e nada mais. Seu custo conta
como o de qualquer agente.

Um balão de fala acima dele fala sobre o que está aguardando você — aprovações, uma
organização ainda sem agentes — ou sobre a página em que você está, e de vez em quando
oferece uma dica. Os balões que oferecem construir um agente com você — para uma
organização sem agentes, e na página Agents — aparecem apenas para pessoas que podem
editar e publicar um, já que o agente de qualquer outra pessoa nunca poderia ser publicado.

O balão é um pequeno card sob o nome do assistente: seu botão pergunta a ele,
**Not now** o deixa de lado até sua próxima visita, × silencia aquela página, e o sino em
sua janela desliga os balões. Deixado sem resposta, um balão desvanece após alguns
segundos. Deixado sozinho por menos de um minuto, o botão se enfia na borda direita
da tela, deixando uma lasca pela qual puxá-lo — com um ponto quando
algo está aguardando — e fica ali de página em página até ser aberto.

Em um telefone, não há balão — ele cobriria a página sobre a qual fala — e o
botão carrega o ponto em vez disso. Aprovações que ele levantou permanecem levantadas pelo restante da
aba do navegador, mesmo quando um link recarrega o console.

Sua janela é o próprio chat do console, não uma página dentro da página, e abre em
até quatro blocos, de modo que uma primeira mensagem seja um clique; ele mantém seu próprio histórico de conversa. Alguém que pode editar e publicar agentes ganha construir um agente,
responder a partir de documentos, o que está olhando e receitas prontas.
Todos os outros ganham o que podem terminar sozinhos: planejar suas tarefas
(`tables:create`), uma rotina (`agents:run`), um projeto (`projects:edit`) e o que
estão olhando, cada bloco apenas com a permissão que ele referencia. Em um telefone, ele
preenche a tela.

Quando ele informa uma página, o link abre no console atrás da janela e
aponta para o controle que ele quer dizer — o botão que cria um agente, a aba com
as aprovações. A câmera em seu cabeçalho mostra a ele a página em que você está: seu
navegador pergunta qual aba compartilhar, e uma imagem é anexada à sua próxima
mensagem. Cada mensagem também carrega o caminho da página em que você está, como
`/tables/…`, de modo que "esta tabela" signifique a aberta: ele lê aquele objeto com seu
acesso antes de agir, e nada mais da página é enviado.

Ele planeja trabalhos mais longos como uma lista de verificação que você pode assistir, mantém notas sobre
você entre conversas, pode dizer a você quanto seus agentes custam e exclui
apenas o que você pede a ele — um rascunho de agente que ele fez por engano, uma rotina, uma visão
salva, uma tarefa, um documento ou fonte de conhecimento — arquivando agentes, tabelas e apps
em vez disso.

Uma solicitação que muda várias coisas mostra primeiro um card de plano, cada
objeto marcado como novo, alterado, reutilizado ou removido; uma aprovação cobre os passos que ele
marca, e o card então os marca como feitos à medida que são executados
([uma aprovação para um plano](governance.md#plan-approval)).

Além de aprovações e uma
organização vazia, seu balão se manifesta quando uma execução sua acabou de falhar
e quando um formulário está aberto, inacabado, por um minuto.

Antes de um modelo ser conectado, o Architect abre o mesmo chat com um card de configuração. Alguém que pode conectar um modelo — `connections:manage` e `agents:edit`, e para o Architect também `org:settings` — recebe a oferta de três formas: sua própria assinatura, uma chave de provedor ou um modelo local. Todos os outros são informados de que um administrador conecta um para a equipe e não precisam de chave própria, com um link para enviar e-mail ao proprietário da organização, e seu balão não pede a eles para conectar nada.

Você pode escrever uma mensagem no widget ou selecionar o Architect em rascunho no chat: ele salva uma resposta e um card de configuração na conversa sem chamar um modelo ou registrar uma execução de IA. A resposta usa o nome do agente selecionado e é redigida pela mesma regra. Uma vez publicado, a conversa normal continua sem fechar o widget.

O Architect é um agente como qualquer outro, de modo que seu nome, modelo, conhecimento e o
restante de sua spec sejam editados no Agent Builder — por alguém que pode mudar as
configurações da organização, porque todos na organização o executam. A
página da organização tem um card que o liga ou desliga para todos e faz link
para o Agent Builder. **Configurações → Assistente** contém apenas suas próprias dicas.

## Padrões de agentes fornecidos { #shipped-agent-defaults }

AgenticOS, Architect e padrões de novo agente não incluem ferramentas de planejamento temporário. Agentes relatam progresso no chat e usam Tasks gerenciadas por meio do AgenticOS MCP para trabalho que deve persistir.

Tanto iniciais quanto novos agentes do console incluem Watch a command, Background topics, Work while tools run e busca de ferramentas usando BM25 local com cinco resultados. Eles incluem especialistas de pesquisa, exploração e revisão, especialistas dinâmicos e delegação automática síncrona/assíncrona. Monitores terminam com o turno e exigem um shell persistente; tópicos em segundo plano sobrevivem ao turno. Ambos os agentes fornecidos incluem busca limitada em conversas anteriores. Novos agentes do console podem optar por participar. Quando ativada, a busca devolve trechos antes de janelas limitadas de transcrição. Chats de grupo e execuções sem supervisão não podem pesquisar histórico privado.

Apenas o AgenticOS fornecido inclui Computer use, o navegador web e Coding agent. Computer use e codificação têm como padrão o desktop aprovado; codificação em sandbox precisa de sua própria credencial configurada. O navegador fornecido também usa o desktop emparelhado; um administrador pode, em vez disso, configurar um endpoint de navegador da implantação. Novos agentes do console herdam a configuração comum sem essas três ferramentas. O AgenticOS responde a perguntas da plataforma diretamente usando seu guia e o AgenticOS MCP. Os padrões fornecidos não fixam mais o Architect; um pino fornecido intocado é removido na atualização, enquanto delegados personalizados permanecem protegidos.

Cada organização conta com o **AgenticOS**, um colega de trabalho de propósito geral com memória.
**Architect**, o assistente de configuração da plataforma, está desligado por padrão; uma organização
que o liga também o recebe com memória. Novos agentes criados no
console começam a partir do modelo atual do AgenticOS; seus autores podem então mudar
o prompt e as ferramentas. Onde o Architect está ligado, o AgenticOS pode pedir a ele
ajuda da plataforma por meio das ferramentas existentes do AgenticOS MCP, sujeito às mesmas
permissões, orçamentos e aprovações.

Uma nova organização é criada com ambos, instalados para seu proprietário. Eles permanecem
rascunhos até a organização ter um modelo: o primeiro modelo compartilhado os publica na
próxima vez em que alguém abrir o console, e a primeira tarefa publica o AgenticOS
no modelo escolhido ali. Uma instalação que falha — no teto de agentes da implantação,
digamos — é registrada e deixada para o próximo olhar do console, em vez de
recusar a organização. Uma organização criada antes disto recebe ambos na
primeira vez em que alguém abrir o console. Um novo chat começa no AgenticOS, a menos que você
tenha marcado outro agente como seu padrão.

Abrir o console também verifica padrões instalados. Instruções, capacidades,
vínculos MCP, skills e iniciais não modificados recebem as atualizações fornecidas.
Mudar apenas o modelo ou o orçamento não congela esses padrões, e essas
escolhas são preservadas. Prompts e configurações de ferramenta personalizados permanecem seus. Uma
edição não publicada permanece um rascunho; atualizar o agente ativo não a publica.
Agentes arquivados permanecem arquivados. Agentes legados são adotados apenas quando sua origem fornecida
ou padrões históricos podem ser reconhecidos, não apenas pelo nome de exibição.

O chat mostra escritas de memória confirmadas e correções com um link para **Your memory**;
recusas e afirmações disputadas não são relatadas como salvamentos bem-sucedidos. Uma rotina
ou watch proposto aparece como um card de configuração e se torna ativo apenas após revisão.
Os formulários de rotina e watch mantêm opções de execução e entrega em
**Advanced options**, mantendo seus padrões existentes.

## Alterações feitas em outro lugar { #changes-made-elsewhere }

Uma página aberta acompanha as alterações feitas em outro lugar: o console de um colega,
um script com uma [chave de API](api.md), o Claude Code pelo
[servidor MCP da plataforma](mcp.md#agenticos-as-an-mcp-server) ou o Architect.
Cada gravação bem-sucedida é anunciada aos consoles abertos da organização depois de
confirmada, inclusive as que só o console faz — compartilhamento, rotinas,
bots de canal, compartilhamentos em grupo, configurações de notificação — e uma página de lista ou de detalhes
sem nada não salvo nela busca os dados novamente no lugar. Um agente criado por uma chave aparece
na página Agentes sem recarregar, e um agente compartilhado em uma aba mostra seu
novo público em outra.

As execuções (runs) também são anunciadas, quando começam, quando param aguardando uma aprovação ou uma pergunta e quando
terminam: uma execução disparada por um agendamento aparece em uma página Atividade aberta e muda de
status ali, sem nenhuma solicitação sua por trás disso.

O mesmo vale para os conjuntos de dados (datasets): um caso adicionado ou removido, uma alteração na avaliação, uma nota ou uma
decisão de revisão, e os rascunhos que o [gerador de casos](datasets.md#generating-cases)
conclui em segundo plano, que aparecem na aba Generated (Gerados) de um conjunto de dados aberto
sem recarregar.

As lacunas de conhecimento são anunciadas da mesma forma: um tópico descartado ou rascunhado em uma
aba, e as perguntas que uma passagem de agrupamento posiciona a cada 15 minutos, aparecem em uma
aba Lacunas de conhecimento aberta sem recarregar.

O Builder (construtor) é a exceção, porque ele salva seu rascunho enquanto você digita. Quando o
agente que você está editando muda em outro lugar, ele para de salvar e busca a nova
versão. Sem nada não salvo, ele simplesmente a adota; com edições não salvas, ele informa
quem a alterou e por meio de quê, e aguarda você escolher **Recarregar** (a versão deles)
ou **Manter minhas alterações** (a sua, salva por cima da deles).

Você só fica sabendo do que poderia ler: uma alteração em um agente, skill (habilidade), base de
conhecimento, arquivo de contexto, página, chave, servidor MCP ou conjunto de dados que você não pode ver nunca chega ao seu
console, e uma exclusão chega apenas aos papéis que veem todas as linhas do seu tipo. As execuções
chegam aos papéis que leem o histórico de execuções ou decidem aprovações, as lacunas de conhecimento aos
papéis que leem todas as execuções, os bots de canal aos papéis que os gerenciam, e suas
notificações apenas a você. Quando a conexão
cai, o console funciona como antes e se reconecta sozinho.

## Chat { #chat }

Salas compartilhadas, chats de projeto e conversas compartilhadas para edição reproduzem os turnos visíveis do chat em vez de checkpoints ocultos do modelo. Outro participante não herda resultados privados de ferramentas nem o raciocínio de um autor anterior; o agente consulta novamente usando as conexões da pessoa atual quando necessário. Bifurcar uma fonte compartilhada também deixa os checkpoints ocultos para trás. Chats web privados e mensagens diretas mantêm o histórico estruturado do modelo.

Os checkpoints privados estão vinculados ao agente, aos destinos de modelo resolvidos, incluindo conexões de fallback, aos destinos de cada segundo modelo que lê a conversa (cada [revisor de execução](governance.md#run-reviewers), e um juiz de chamadas de ferramenta ou [revisor de aprovação](governance.md#approval-reviewer) com `include_conversation`), e à conta MCP ativa, ao endpoint e à geração de autorização usados no turno. Alterar o agente, o endpoint ou a conexão reconstrói o histórico a partir dos turnos visíveis do chat, em vez de enviar resultados ocultos anteriores de ferramentas a um destinatário diferente.

Checkpoints mais antigos sem essa procedência também usam a transcrição visível. Uma execução em espera não pode ser retomada depois que seu destino muda; restaure sua configuração original ou inicie um novo turno. Execuções em espera criadas antes de a procedência do destinatário ser registrada precisam ser reiniciadas.

Onde você conversa com um agente publicado. O seletor escolhe qual agente responde, e
a execução se comporta exatamente como se comportaria no Slack ou por trás da API — mesmo orçamento,
mesma trava de aprovação, mesma trilha de auditoria, porque
[toda superfície passa por um único executor](channels.md).

**A lista de conversas** diz com quem cada conversa é e quando ela se moveu pela última vez.
Uma cuja execução ainda está trabalhando mostra um indicador giratório e há quanto tempo ela está
em andamento; uma com uma resposta que você não viu desde a última vez que a teve aberta traz um
ponto, que abri-la limpa — apenas para você, já que uma conversa compartilhada é lida por cada
um de seus leitores separadamente.

As conversas que outras pessoas compartilharam com você ficam em **Compartilhadas com você**, abaixo dos
seus favoritos. Cabe a elas renomeá-las, compartilhá-las, arquivá-las ou excluí-las. O menu delas
permite que você as favorite ou desfavorite, ou **Remover dos meus chats**, o que encerra seu acesso e deixa a
conversa como está para todos os outros. Uma compartilhada com você para leitura não tem
caixa de mensagem. Quando alguém compartilha uma conversa com você, você recebe uma
notificação que a abre. Conversas compartilhadas não lidas e favoritas usam suas faixas habituais.

Em **Compartilhar**, cada pessoa com quem a conversa é compartilhada tem um seletor **Ver** ou
**Editar** ao lado do nome, para mudar o que ela pode fazer sem revogar
e compartilhar novamente. Um link de compartilhamento permanece somente para visualização.

Os compartilhamentos diretos são limitados por minuto a 100 tentativas por organização, 20 por remetente, 20 por destinatário e cinco por par remetente–destinatário dentro dessa organização. Novas conversas não redefinem esses limites. Um compartilhamento recusado retorna `429` com um intervalo para nova tentativa e não cria nem um compartilhamento nem sua notificação. As listas compartilhadas e o acesso efetivo são atualizados a cada 15 segundos enquanto a página está ativa.

Três coisas no compositor que vale a pena conhecer.

**Suas próprias contas.** Um agente vinculado à
[conta própria de cada pessoa](mcp.md#whose-account-a-binding-speaks-through) em um
serviço fala com ele como você. Os controles do chat listam quais dos serviços do agente
precisam de uma conta sua e se cada um está pronto, com um botão de conectar que abre o consentimento do provedor em uma nova aba. Pergunte antes de conectar e
nada aparece até o agente realmente precisar do serviço: então a resposta
pausa em um cartão com esse botão, e, uma vez conectada a conta, a mesma
resposta continua com ela. **Pular** permite que ela continue sem.

**Os anexos** são analisados e entregues apenas àquela conversa; eles não são
adicionados a uma [coleção de conhecimento](file-processing.md). Veja
[Processamento de arquivos](file-processing.md#chat-file-uploads).

**Os comandos de barra** se expandem para um prompt antes de a mensagem ser enviada. Os integrados
acompanham o produto; você pode escrever os seus em
**Configurações → Comandos de barra**, e ocultar qualquer integrado que nunca use. Eles são
seus, não da organização.

**`@` aponta o agente para algo.** Digite `@` e um menu oferece o que o agente
pode usar, nesta ordem: seus servidores MCP, os agentes para os quais ele passa trabalho (com a
capacidade (capability) de delegação ativada), suas capacidades — **Sandbox**, **Web research** -
suas skills, depois suas bases de conhecimento e arquivos de contexto. A escolha permanece no seu
texto como `@Name`, marcada com seu logotipo, e o agente é instruído a usá-la — as ferramentas de um
servidor, as ferramentas de uma capacidade, a busca de uma base de conhecimento, uma skill -
sem que o conteúdo da coisa seja colado. Nomear um agente para o qual ele delega
passa o trabalho a ele e não muda quem responde; um agente em **Trazer para
este chat** muda — veja [Vários agentes em um chat](#several-agents). Exclua o `@Name` e a escolha desaparece. Um link que você
cola mostra o ícone do site acima da caixa e na mensagem enviada. Uma menção nunca
amplia aquilo a que o agente pode ter acesso: o servidor verifica cada uma novamente como você, em relação ao
que o agente já tem. No painel de teste do Builder, o menu lê o rascunho
que você está testando. Enquanto uma conversa está vazia, a caixa alterna entre exemplos
criados a partir do que o agente pode usar — seu servidor, uma capacidade, um delegado, uma
skill — e `/`; eles desaparecem no momento em que você clica nela. Acima dela, os cartões
são as **primeiras mensagens** do próprio agente, definidas sob suas instruções no
Builder; um agente sem nenhuma oferece as quatro do próprio chat, duas delas para perguntar o que ele
pode fazer e para configurar uma rotina.

As listas de conversas mantêm o agente principal e também referenciam o Claude Code ou o Codex quando relatórios de tarefas salvos mostram que eles trabalharam na conversa. A barra lateral, os chats de projeto, o painel e o histórico do Quick Ask (Pergunta rápida) compartilham os mesmos retratos e rótulos. Cada harness de código aparece uma vez, sobrevive a uma atualização e é independente das configurações atuais do chat; escolher um harness sem executá-lo não o adiciona ao histórico.

O painel Arquivos abre em blocos que mostram uma prévia de cada arquivo — a imagem, as primeiras linhas ou seu tipo — com um chip por pasta de nível superior para restringi-los; **Mostrar como lista** muda para a árvore, que agrupa os arquivos por pasta, mantendo nomes idênticos em diretórios diferentes distintos. As pré-visualizações de HTML carregam folhas de estilo locais e seus recursos aninhados pelo mesmo acesso a arquivos da página. Pré-visualização e Código-fonte permanecem separados; os scripts ficam desativados. Se uma folha de estilo vinculada não puder ser lida, a pré-visualização diz qual falhou.

Os arquivos que um turno alterou são vinculados abaixo de sua resposta, exceto aqueles que ele já mostra: um arquivo que o próprio agente escreveu tem seu cartão no turno, e uma página que ele publicou como um App aparece apenas como o App. As tarefas de código usam seu conjunto de alterações armazenado, incluindo edições via shell; uma tarefa sem um usa seu relatório do harness. O painel da tarefa oferece **Reverter esta tarefa** quando você pode editar seu workspace (espaço de trabalho) original e seu snapshot está completo. Esses links abrem os arquivos atuais do workspace, não um snapshot versionado.

A reversão é executada como um trabalho durável em um workspace de conversa isolado. Instantâneos de escopo compartilhado permanecem somente para leitura. O painel mostra o progresso; um resultado desconhecido reserva o workspace até que Repetir reversão verifique seus arquivos.

Os snapshots de reversão são limitados a 2 MiB por arquivo e 16 MiB no total de seus blobs de antes/depois; alterações maiores permanecem visíveis sem desfazer. A verificação também limita as leituras de snapshots mais antigos. A admissão permite seis solicitações por pessoa e vinte por organização por minuto, com um teto local durante interrupções do Redis. Cada organização executa no máximo um trabalho de reversão por vez.

O chat agrupa as atualizações de progresso com as ferramentas que elas apresentam. Enquanto o agente trabalha, a atualização mais recente permanece visível. Expanda a linha de trabalho para revisar atualizações e chamadas anteriores em ordem. A resposta final, as perguntas, as aprovações e os resultados visuais permanecem visíveis. Uma execução interrompida ou com falha rotula o texto inacabado separadamente.

Uma etapa de ferramenta expandida lê seu resultado: uma busca na web ou no conhecimento mostra suas fontes e trechos, e qualquer outra ferramenta, incluindo a de um servidor MCP, mostra sua entrada e saída como campos, tabelas, links e texto, com Markdown desenhado. **Mostrar bruto** ao lado da etapa mostra os argumentos e a saída exatos. Gráficos, mídia gerada, arquivos produzidos e relatórios de alterações de código aparecem uma vez na conversa, fora dos detalhes do trabalho. As pré-visualizações usam o mesmo limite de acesso autenticado ou hospedado da conversa.

As perguntas aparecem dentro da conversa, fora da base do compositor. As escolhas permanecem visíveis e desativadas enquanto as respostas são enviadas, até o servidor confirmá-las. Uma pergunta confirmada se torna um recibo de resposta compacto; expanda-o uma vez para ler todas as perguntas e respostas. Um botão acima do compositor retorna a uma pergunta pendente. Ler mensagens anteriores preserva sua posição e perguntas que chegam não roubam o foco.

As aprovações do chat ficam em um cartão compacto ao lado do compositor: a operação, seu ícone e o título da tarefa ou do objeto, com argumentos extras atrás de Detalhes. Aprovar e Rejeitar ficam ao lado da solicitação, ou abaixo dela em telas estreitas. A atividade concluída usa uma marca de conclusão discreta, as etapas em espera mantêm um status distinto e as etapas em execução mantêm seu ícone de operação em vez de animar um orbe separado para cada chamada. Quando um delegado pede uma ferramenta com trava, o cartão o informa ("Pedido por …"), como faz a aba Aprovações.

Reabrir um chat também restaura aprovações e perguntas de ferramentas delegadas ausentes da linha do tempo principal. Um delegado pausado é mostrado como trabalhando durante sua continuação HTTP aprovada. Um delegado publicado concluído mantém seu próprio resultado quando o principal para em outra decisão.

O texto que chega permanece legível enquanto seu módulo de formatação Markdown carrega. O compositor usa uma superfície opaca com um estado de foco discreto, sem borda em movimento nem desfoque de fundo.

O trabalho expandido tem um limite de altura e sua própria área de rolagem tanto durante a execução ao vivo quanto na reprodução. Segmentos adjacentes da mesma execução do agente compartilham um resumo e o horário de início da execução, incluindo mensagens de progresso entre ferramentas e continuações após aprovação. Um agente diferente ou uma mensagem do usuário interveniente inicia um turno separado. Trocas de agentes concluídas e aninhadas permanecem disponíveis, incluindo relatórios de agentes de código; abra uma troca para inspecionar suas instruções, resposta e raciocínio recolhido.

Gravações MCP bem-sucedidas mostram cartões vinculados para projetos, tabelas, tarefas, registros, agentes, fluxos de trabalho (workflows), skills e Contexto. Erros não se tornam cartões de sucesso. Depois de enviar uma mensagem, o chat a coloca perto do topo com espaço para a resposta; rolar manualmente mantém sua posição. Os seletores de Pessoa e Agente rolam dentro das caixas de diálogo de registro. As perguntas permanecem disponíveis depois que uma aprovação retoma um chat por HTTP.

Avisos de descoberta ficam ao lado do compositor. Quando você reabre ou atualiza uma conversa, as aprovações de ferramentas pendentes reaparecem como cartões de decisão com detalhes e Aprovar e Rejeitar para as pessoas que podem decidi-las. A Caixa de entrada e o sino também exibem notificações de aprovação. Uma única solicitação usa uma barra compacta com detalhes expansíveis. Na Caixa de entrada, Discutir com o agente permanece visível e outras ações vão para o menu da linha. O chat destaca links para recursos do console e dá ao código em linha seu próprio fundo neutro.

**Sob uma resposta.** Um agente com [Follow-ups](reference/capabilities.md#follow-ups)
oferece até três próximos passos como botões sob sua resposta mais recente, e um clique
envia um. Uma linha diz o que ele anotou sobre você, ou esqueceu, com **Gerenciar** para
[as próprias anotações](reference/capabilities.md#memory-files) — peça para ele esquecer
algo e ele esquece. Quando uma solicitação precisa de uma capacidade que o agente não tem, um cartão
pede para ativá-la, ou para pedir ao proprietário do agente
([como](reference/capabilities.md)).

**Guardar uma solicitação que funcionou.** Passe o mouse sobre sua própria mensagem: o calendário a transforma
em uma rotina — o mesmo prompt, semanal por padrão, no agente que respondeu -
e, para quem pode editar e publicar agentes, o robô abre um novo chat do AgenticOS
com uma solicitação para construir um agente que faça isso. Passe o mouse sobre a resposta
e o marcador abre um pedindo ao AgenticOS para fazer uma [skill](skills.md) de como ela foi
feita, para que qualquer agente possa fazer da mesma forma na próxima vez; ele recebe sua solicitação
e a resposta, e é oferecido a quem pode escrever skills.

**Links que apontam.** Um link do console que um agente escreve em sua resposta — "aqui está o
botão que conecta seu Gmail" — abre essa página sem recarregar o console,
e um `?highlight=` nele aponta para o controle que ele referencia, como fazem os
links do Architect.

**O AgenticOS responde a uma saudação como um colega.** Um olá simples recebe uma ou duas
frases de volta, pelo nome quando ele sabe o seu, com duas ou três coisas que ele poderia
fazer em seguida que se encaixam no que ele já sabe: seu papel e trabalho do seu perfil,
o que ele lembra sobre você, o projeto atual e a conversa até aqui. Ele
não chama nenhuma ferramenta para uma saudação. Ele menciona uma tarefa, um cartão da Caixa de entrada ou uma aprovação
apenas quando um já está diante dele e é oportuno, e nunca relata que
verificou algo e não encontrou nada. Uma primeira mensagem que já pede
algo recebe o trabalho em vez de uma saudação.

**Assistência pessoal.** Onde sua organização a ativa, a plataforma combina
o histórico de conversas legível com sua memória com escopo, perfil, projetos visíveis,
tarefas privadas ou atribuídas, rotinas atuais, metadados de tabelas visíveis e decisões anteriores da Caixa de entrada. Os registros de tabelas não são lidos a menos que sejam tarefas tipadas. Alterações significativas enfileiram uma atualização em segundo plano; a varredura da manhã permanece como rede de segurança.
O histórico é indexado em segmentos limitados com citações vinculadas à fonte. Segmentos inalterados reutilizam seus checkpoints; uma leitura inalterada não faz nenhuma chamada de modelo.
Históricos grandes continuam entre trabalhos em vez de serem cortados para sete dias ou os
primeiros 400 caracteres. As permissões existentes, a opção de sair e os limites de gasto se aplicam.

Uma proposta precisa citar evidências fornecidas e passar por uma segunda verificação de modelo. Ela pode oferecer
um agente sob demanda, trabalho recorrente, uma tarefa existente ou um recurso disponível relevante.
Uma resposta autenticada a uma pergunta nativa conta como evidência humana; resultados arbitrários
de ferramentas externas não. Escolhas de agendamento ausentes permanecem perguntas. As propostas
aparecem em **Sugestões**, enquanto as descobertas de rotina permanecem **Resultados de rotina**.
Abrir uma proposta inicia uma discussão concreta, não uma execução nem uma ativação.
Trabalho pago, agendamentos e publicação mantêm seus requisitos de aprovação existentes.
Uma rotina excluída não é tratada como pausada, e a intenção descartada permanece silenciosa.

As listas de tarefas e recursos são limitadas e marcadas como incompletas quando necessário; um item ausente
em uma lista parcial não é prova de que ele não existe.

A manutenção da memória prioriza os turnos humanos ao ajustar uma transcrição ao seu orçamento
e inclui respostas autenticadas a perguntas nativas em ordem cronológica. Ela
mantém as regras existentes de durabilidade e escopo: uma tarefa temporária não é um cargo
permanente. Um link de chat com `?agent=<slug>` abre esse agente.

**Horário de trabalho** em **Configurações → Perfil** diz aos agentes quando você trabalha, para que uma
rotina que eles proponham caia dentro do seu dia. Nada espera por eles: eles são
conhecimento para o agente, não um agendamento.

Reabrir uma conversa mostra suas mensagens mais novas primeiro. Use **Carregar mensagens anteriores** acima da transcrição para ler turnos mais antigos. Respostas ao vivo e resultados não salvos permanecem visíveis enquanto o histórico armazenado é atualizado.

Se uma resposta do assistente não puder ser salva, o chat diz para você copiar qualquer texto de que precise antes de sair. Isso também se aplica a respostas parciais de execuções interrompidas. O texto transmitido permanece visível, mas pode estar ausente quando você reabrir a conversa.

**Enquanto o agente trabalha**, o que você envia aguarda a resposta dele, como em qualquer chat:
fica em uma fila acima do compositor e sai quando a execução termina. Arraste uma
mensagem enfileirada, ou use suas setas, para mudar a ordem. **Enviar agora** a coloca na
tarefa em execução em vez disso — o agente a lê em sua próxima etapa e ajusta o rumo
sem começar de novo, e ela aparece na conversa onde caiu. Uma
mensagem que carrega arquivos sempre aguarda a resposta. Slack, Telegram e
Mattermost mantêm seu próprio comportamento, descrito em [Canais](channels.md).

**Sair enquanto ele responde.** Você não precisa esperar por ele. Feche a aba, saia do
aplicativo ou abra outra conversa, e o agente termina a resposta por conta
própria: ela cai na conversa, e o sino — e um e-mail, se você os mantiver
para execuções que terminam ou falham — diz que ela está lá, com um link de volta para ela. Um
turno ainda em andamento após uma hora sem ninguém observando é interrompido, e você é avisado
disso em vez disso ([`CHAT_DETACHED_TURN_MINUTES`](configuration.md#a-chat-turn-left-running)).
Um que aguarda uma aprovação ou sua resposta a uma pergunta avisa você por meio
delas. Volte enquanto ele ainda está respondendo — para a conversa, de
outra aba, após recarregar — e o chat retoma a resposta onde ela está,
com tudo o que ele fez até aqui, e continua desenhando-a conforme ela chega.

**Parar de gerar** cancela um turno que você iniciou, inclusive depois de recarregar o
chat. O compositor mostra a solicitação como pendente até o servidor responder. O
chat avisa se não puder enviar a solicitação ou confirmar o resultado. Em um chat compartilhado,
**Parar de acompanhar** fecha a visualização ao vivo do turno de outra pessoa enquanto
o agente dela continua respondendo.

**Em um celular**, o chat se comporta como um aplicativo de mensagens: o compositor fica acima
do teclado e a conversa permanece em sua última mensagem enquanto abre,
Enter inicia uma nova linha, e anexar um arquivo ou ditar fica atrás de um
**+**. Os campos nunca são pequenos o suficiente para o iOS dar zoom neles.

O console acompanha tanto a altura da área visível quanto seu deslocamento vertical. Ao focar e desfocar por toque, ele também mede a transição do teclado por até um segundo, para que um evento de área visível atrasado não exija digitar para reposicionar o compositor. O zoom por pinça mantém sua navegação normal pela página.

**Desenhos.** Um agente com [Visuals](reference/capabilities.md#visuals) desenha
sob sua mensagem — um diagrama, uma explicação com controles deslizantes, uma cena 3D — e você assiste
ele aparecer. Seus scripts começam quando o desenho está completo. Use o botão no
canto superior direito para abrir o painel lateral. A aba **Código** destaca a sintaxe SVG e
HTML. No painel, você também pode baixar o desenho, copiar um SVG como
imagem, ampliar e salvar o desenho como um
[app](artifacts.md#visuals) com um link que você pode compartilhar. Quando um desenho relata um
erro, o agente já foi avisado; **Corrigir** pede novamente. Quando o agente revisa
um desenho na mesma resposta, apenas a revisão é mostrada. Em um celular, um toque o abre
no workspace. O cartão **Visuais recentes** do painel mostra os mais recentes desenhados para
você, cada um abrindo a conversa em que foi desenhado.

**Rascunhos.** Um agente com [Drafts](reference/capabilities.md#drafts) mostra o texto que você vai
enviar ou colar em outro lugar — um e-mail, uma resposta, uma publicação — como um cartão em sua resposta. Cada
parte tem seu próprio ícone de copiar, que copia texto simples; várias variantes de um rascunho
são abas no mesmo cartão. O **Copiar** da própria mensagem inclui seus rascunhos.

**Assistir a uma navegação.** O [navegador web](reference/capabilities.md#browser-automation)
abre em um painel de altura total ao lado da transcrição quando o espaço permite. O uso real pelo agente
do Navegador ou da Área de trabalho abre a pré-visualização correspondente, incluindo um ambiente já em execução.
Carregar o histórico não o abre; fechar uma pré-visualização a mantém fechada até
uma nova ação de ferramenta. Atualizações de prontidão e a reprodução da reconexão não a reabrem. A
lista de conversas mantém sua escolha manual. Em um celular, o painel preenche a tela. O navegador próprio se ajusta ao
painel disponível enquanto ninguém mais está dirigindo; durante o trabalho do agente ou o controle de outra pessoa,
sua imagem mantém suas proporções.

As abas de página do navegador usam os mesmos ícones de site dos links da resposta. Cada resposta mantém
um link de página compacto por aba do navegador, com o ícone do site, o título e o domínio. A navegação atualiza esse link em vez de adicionar outro cartão. Abri-lo
retorna ao mesmo painel do navegador. A narração intermediária e as etapas de ferramenta compartilham uma
linha de atividade expansível; a resposta final e as perguntas permanecem visíveis.

Um [ambiente com vida útil da conversa](sandbox.md#conversation-environments) mantém sua
página ao vivo até **Encerrar** ou o limite de inatividade. A navegação legada com vida útil da execução fecha após
a execução; **Retomar sessão** pode restaurar seu checkpoint privado por até uma hora.
Esse checkpoint recarrega URLs, cookies e armazenamento local, não formulários não salvos nem
memória JavaScript. O agente lê números de elementos novos.

**Assumir uma navegação.** Enquanto uma navegação é executada, **Assumir** na barra sob a página, que diz quem dirige,
pausa o agente após sua etapa atual e entrega a página a você, na mesma janela:
clique, digite, role, cole. **Devolver** e o agente continua de onde você
deixou. Quando o agente não consegue passar de uma página sozinho — um login, um captcha — o navegador
diz _O agente precisa de você_ e para quê. Alguém que pode ver execuções, mas
não editar o agente, pode assistir, não dirigir. A mesma janela abre em uma página própria
a partir do link de um canal. Veja [Navegador web](reference/capabilities.md#browser-automation).

**Apontar para a página.** O botão de balão de fala na barra de ferramentas do navegador permite que você
clique em um ponto da página e escreva uma anotação sobre ele — _este botão, não aquele_.
**Adicionar à mensagem** coloca a página em sua mensagem como uma imagem com o ponto circulado,
com sua anotação e o endereço da página, para você enviar ou continuar escrevendo. Funciona em uma
navegação concluída também, a partir de sua última imagem.

**Permanecer conectado.** Quando a navegação age por você — seu próprio chat, sua mensagem
direta, seu próprio agendamento — **Devolver** oferece _Manter-me conectado a_ o site
em que você está. Marque após entrar, e navegações posteriores agindo por você começam conectadas
lá: os cookies e o armazenamento do site são selados no cofre (vault) apenas para você, nunca
mostrados, e nunca usados para um visitante de widget, uma sala compartilhada, uma chave de API ou um gatilho
de evento. **Configurações → Logins** lista os sites que você guardou, e **Esquecer** faz a
próxima navegação começar desconectada. **Entrar em um site** ali abre um navegador em qualquer site apenas para
você, antes de um agente precisar dele: entre, devolva com a caixa marcada, e ele
é guardado da mesma forma. Isso precisa do navegador de login da implantação
([`BROWSER_SIGN_IN_CDP_URL`](configuration.md)).

**Parar uma execução em espera.** O compositor mantém **Parar** disponível enquanto o agente aguarda
sua resposta, uma aprovação ou uma conexão de conta. Também funciona depois que você recarrega uma
pergunta ou aprovação em espera. Parar uma execução em espera fecha suas chamadas pendentes sem
pedir ao modelo para continuar e preserva o custo já registrado. Você pode parar sua
própria execução. Pessoas que podem decidir aprovações também podem parar uma execução aguardando aprovação.
Em uma sala, elas ainda precisam ser membros para parar a execução de outra pessoa. Se um erro temporário
impedir a parada, o cartão permanece disponível para nova tentativa.

### O que uma resposta pode mostrar { #answer-rendering }

Uma resposta é Markdown, e alguns tipos dela são desenhados em vez de impressos:

- **Diagramas.** Um bloco cercado `mermaid` se torna um diagrama. Em uma tela estreita, ele
  mantém um tamanho legível e rola para o lado. O diagrama é renderizado em uma sandbox apenas com imagens em linha.
  Se o renderizador o recusar, o código-fonte fica disponível.
- **Matemática.** `$$ ... $$` é definido como matemática em exibição. Um único `$` permanece texto, para que os preços
  sejam lidos como preços.
- **Alterações.** Um bloco cercado `diff` mostra linhas removidas em vermelho e linhas adicionadas em
  verde, como uma revisão marcada.
- **As tabelas** ordenam pelo cabeçalho de coluna em que você clica: crescente, decrescente, depois de volta à
  ordem que o agente escreveu.
- **Citações.** Passar o mouse sobre um número de citação pré-visualiza sua fonte; clicar nele abre
  **Fontes** naquele trecho. Em um celular, um toque abre **Fontes** diretamente.

No chat principal, toque em uma miniatura para ampliá-la. Abra **Pré-visualização** em um
bloco `html` fechado para marcação de texto simples, como `<details>` com um
`<summary>`. Marcação não suportada, scripts e estilos permanecem na visualização de código.

**Interface inteligente.** Descreva o que você quer decidir. Por exemplo, peça
"Tenho 90 minutos para uma caminhada e um almoço. Comece com 45 minutos para cada um.
Deixe-me tentar divisões diferentes." O agente pode incluir um controle deslizante por conta própria.
Para três a oito partes, cada controle deslizante ajusta os outros para manter o total
fixo. Peça de duas a seis ofertas para escolher uma em um cartão.

Seu navegador lembra os valores dos controles deslizantes, o cartão selecionado, a ordenação da tabela e
a aba **Código** ou **Pré-visualização** de cada mensagem neste dispositivo. Essas
preferências são separadas para cada conta e organização. Limpar os dados do site
as remove. Diga ao agente se ele deve usar sua seleção. Mover um
controle deslizante ou escolher um cartão não envia nada a ele.

Com permissão para criar Apps, escolha **… → Salvar em Apps** para manter um rascunho
editável e privado em Markdown dos valores atuais ou da oferta selecionada. Escolha
**Abrir rascunho** para continuar em Apps. Proprietários e administradores da organização
também podem acessar rascunhos privados. Veja [Apps](artifacts.md).

Agentes no chat de texto principal recebem essa orientação em cada turno, incluindo
agentes que você publicou anteriormente. Eles podem escolher uma tabela para valores exatos
ou um gráfico para tendências, se tiverem Charts. Você ainda pode pedir texto
simples. Para solicitar o controle deslizante diretamente, peça um bloco cercado `ui` com
este formato JSON e números inteiros.

```json
{"type":"allocation","label":"Walk","remainder":"Lunch","value":45,"total":90,"unit":"min"}
```

Para três ou mais partes, substitua `label`, `remainder` e `value` no
nível superior por `title` e `items`. Cada item tem um `label` distinto e um
`value` inteiro. Os valores precisam somar `total`. Para cartões, use
`{"type":"offers","title":"Support","options":[{"label":"Basic","price":"€10"},{"label":"Plus","detail":"Phone support"}]}`.

Em um celular, role para cima para pausar a rolagem automática. Toque na seta para baixo
para alcançar. Para ouvir, segure uma resposta e escolha **Ler em voz alta** em
dispositivos compatíveis. O reprodutor acima do compositor usa uma voz local.
Para fala gerada com texto de origem, a palavra destacada é uma
estimativa baseada na duração do clipe.

### Ditado { #dictation }

O microfone fica ao lado de Enviar para todos os agentes, e no menu `+`. Ele transforma
fala em texto na caixa e nunca a envia: o que você disse cai onde o
cursor estava quando você pressionou o microfone, pronto para editar, e não vai a lugar nenhum até
você pressionar Enviar. Como ele transcreve é escolha do agente, feita na aba Ditado
do [seu cartão Voz](#an-agents-voice-card):

- **Transcrever com um provedor** ativado — o navegador grava, e esta implantação
  envia a gravação ao provedor do agente ou ao padrão da organização. Isso
  funciona em todos os navegadores que podem gravar. Veja
  [Ditado no chat](ml-services.md#dictation-in-chat) para o endpoint, seus
  limites e o que é registrado.
- Desativado, ou sem chave para enviá-la — o reconhecimento de fala do próprio navegador, então
  o áudio vai para o fornecedor do navegador (Google, Apple) e não custa nada.
  O Firefox não tem reconhecimento de fala integrado. O compositor informa se o microfone ou o reconhecimento está indisponível.

Com um provedor, o chat principal exibe Cancelar, nível de áudio, um cronômetro e Parar dentro do compositor.
**Enter**
para e transcreve, **Escape** cancela, e nada digitado ou pressionado enquanto uma
gravação está em andamento ou sendo transcrita é enviado. A gravação para sozinha
no duração máxima de ditado da organização e é transcrita, e um microfone
desconectado no meio a encerra da mesma forma, em vez de descartá-la. Enquanto a
gravação é enviada, a pílula mostra quanto já subiu, quando isso leva mais
de um segundo; depois disso, ela diz **Transcrevendo** até o texto chegar.

O reconhecimento do navegador mostra **Ouvindo** com **Concluir**. Digitar ou enviar a partir do compositor principal encerra o ditado do navegador. O botão principal mostra Enviar quando um rascunho está pronto.

Os avisos de ditado aparecem acima do compositor: a solicitação de permissão, um microfone bloqueado ou ausente, os últimos 30
segundos, cinco segundos sem som, uma gravação com menos de um segundo (não enviada), uma
gravação que parou no limite e todas as falhas. Quantas palavras foram
inseridas é anunciado a um leitor de tela em vez de mostrado, já que as palavras estão
na caixa.

Uma gravação que falhou por um motivo que enviá-la de novo pode curar — um erro ou timeout do provedor, a rede, o limite por minuto — é mantida até você pressionar **Tentar novamente** ou **Descartar**. Qualquer outra falha não mantém nada. A maioria falharia da mesma forma de novo: nenhuma fala ouvida, uma gravação grande demais, ditado não configurado, ou configurado errado, como quando um servidor de transcrição responde sem JSON algum. Uma gravação recusada porque você tinha saído ou não pode ditar para aquele agente também não é mantida: grave de novo assim que entrar ou tiver acesso.

O brilho ao redor da caixa de uma página hospedada enquanto você fala segue **Brilho de voz** em
**Configurações → Perfil → Aparência**, ao lado do tema e de **Movimento**: **Vívido**,
**Sutil** (o padrão) ou **Desativado**. Ele é lembrado por navegador. **Movimento**
decide quanto o console inteiro se move: **Sistema** segue a
configuração de movimento reduzido do sistema operacional, **Reduzir** diminui o movimento sem
ela, e **Completo** (o padrão em um navegador novo) o mantém independentemente do que o sistema operacional diz. Enquanto o movimento está
reduzido, não há brilho algum, a faixa aparece sem deslizar e o nível
é um indicador de cinco etapas.

**Etapas do fluxo de trabalho** no mesmo cartão escolhe como a tela do fluxo de trabalho desenha uma etapa:
**Em cores** (o padrão) desenha cada etapa em sua família, **Simples** mantém os blocos
neutros e o minimapa cinza. Isso é lembrado por navegador; a barra de ferramentas da tela tem
o mesmo toggle. Veja [Como uma etapa é desenhada](workflows.md#how-a-step-is-drawn).

### O cartão Voz { #the-voice-card }

Na página **Membros** da organização, para alguém com `org:settings`. Ele
contém o **padrão** de fala para texto que agentes e bots de canal herdam, e por quanto
tempo um ditado pode durar; se um agente dita com um provedor, ou recebe
chamadas, isso é ativado no próprio cartão Voz desse agente. **Duração máxima da gravação**
vai de 10 segundos a 10 minutos. **Provedor padrão** é o provedor e o modelo
do catálogo de fala para texto e um idioma (detecção automática, ou um idioma fixo,
que é mais preciso). É também para onde os
[bots de canal](channels.md#what-every-channel-shares) definidos para herdar enviam suas
mensagens de voz; **Nenhum** limpa isso.

**Chave**, ao lado do provedor, é a chave do cofre com a qual o padrão é enviado. Ela
lista as chaves de API cuja finalidade é esse provedor e que toda a
organização pode ver — a plataforma gasta essa chave para o ditado de todos os membros
e todos os bots que herdam, então a chave privada de um membro não é oferecida e
é recusada se enviada. Com exatamente uma chave dessas, ela é escolhida para você, e salva pelo
nome de qualquer forma; nada escolhe uma chave em tempo de execução. Um provedor sem chave é
marcado como **sem chave para este provedor** e o seletor vincula ao cofre para adicionar
uma. Onde o padrão não pode ser executado — o modelo foi retirado do catálogo, ou
a chave foi excluída ou tornada privada — o cartão diz isso, e pede para **escolher uma
chave** onde é isso que está faltando.

Para alguém que também tem `runs:view`, o cartão abre com uma linha sobre o que
a organização transcreveu nos últimos 30 dias — "42 min · 118 gravações (30
sem duração)" — entre ditado, mensagens de voz de canal e a API.
**Mostrar detalhamento** lista isso por agente e por bot de canal. Os minutos contam apenas
gravações cuja duração foi relatada, então a linha diz quantas não foram; ela fica
oculta enquanto nada foi transcrito. Os números vêm de
[`GET /ml/calls/summary`](ml-services.md#what-is-recorded).

### O cartão Voz de um agente { #an-agents-voice-card }

A aba **Criar** de um agente tem um cartão **Voz** após suas configurações de modelo, com duas
abas: **Chamadas de voz** e **Ditado**.

**Ditado** contém **Transcrever com um provedor**. Ativado, o microfone do chat
envia a gravação a um provedor: **O próprio deste agente** (o padrão) escolhe um
par do catálogo e a chave para enviá-la — uma chave de API para esse provedor
que você pode ver, já que publicar a empresta a todos que podem executar o agente

- e, até você escolher uma, o padrão da organização é usado e nomeado.
  **Da organização** mantém o provedor, o modelo e a chave da organização. Desativado, ou
  sem chave para enviá-la, o navegador transcreve em vez disso, o que não custa
  nada. O provedor e o modelo aparecem apenas enquanto o toggle está ativado, como o
  modelo de uma chamada aparece apenas quando as chamadas são permitidas.

O idioma é escolhido por si só: herdar o da organização, ou fixar um — para que um
agente polonês possa manter o provedor e a chave da organização. O cartão faz parte da
especificação (spec), salvo com o rascunho e ativo quando o agente é publicado, e se
aplica ao [ditado](#dictation) para este agente e às mensagens de voz que seus
bots de canal herdam. [A ordem](ml-services.md#which-engine-a-recording-reaches)
tem o restante.

### Chamadas de voz { #voice-calls }

Uma [chamada de voz](voice.md) é uma conversa falada com um agente publicado: você
fala, ele responde em voz alta, e você pode interrompê-lo. As chamadas são ativadas no
agente; a organização não tem configurações de chamada.

- **O cartão Voz do agente**, em sua aba **Chamadas de voz**: o provedor e o
  modelo de chamada (para o Azure, o nome da implantação e seu modelo base), a chave, a voz
  com um botão **reproduzir** para ouvi-la, o idioma falado (ou **Seguir quem
  liga**), a **Chamada mais longa** (10 minutos quando não definido, no máximo 50) e
  **Instruções para chamadas**. O cartão lista o que o agente
  [passa ao seu modelo de texto](voice.md#handing-work-off) em chamadas, diz que as
  barreiras de proteção (guardrails) não podem filtrar palavras faladas antes de serem ouvidas, e que as chamadas
  são registradas como texto sem áudio guardado. Ele entra em vigor quando o agente é
  publicado.
- **O toggle Chamadas de voz de um embed**, nos formulários de widget e página hospedada — veja
  [Canais](channels.md#voice-calls-on-a-widget-or-a-hosted-page).

Antes de oferecer uma chamada, o console pergunta se este agente pode receber uma
(`GET /agents/{id}/voice`), para que ninguém conceda o microfone apenas para ser recusado.
A resposta referencia o que está faltando: nenhuma voz configurada no agente, o modelo não é
mais oferecido, ou nenhuma chave.

O **botão de chamada** fica no compositor do chat onde Enviar está, para todos os agentes,
enquanto a caixa está vazia; digite algo e Enviar volta. Onde este agente não pode receber uma chamada, ele está riscado, e passar o mouse,
focar ou pressioná-lo diz por quê. Alguém que pode editar o agente recebe **Abrir no
Agent Builder**, que abre seu cartão Voz na aba Chamadas; qualquer outra pessoa é
orientada a pedir a alguém que pode.

Durante uma chamada, uma **pílula** flutua acima do compositor, que permanece como estava, incluindo um
rascunho e anexos: o que a chamada está fazendo, seu tempo, uma forma de onda de
ambas as vozes, pressionar para falar, silenciar e **Encerrar**. Apenas Encerrar termina uma chamada; abrir
outra conversa ou um novo chat a desliga. Falar é com as mãos livres por
padrão; **pressionar para falar** (segurar o botão ou Espaço) é uma escolha lembrada em
seu navegador. Com movimento reduzido, um medidor de nível em etapas substitui a forma de onda.

Uma chamada passa por estados que a pílula referencia: conectando, ouvindo, você
falando, pensando, o agente falando, interrompida, trabalhando em uma ferramenta, aguardando
sua aprovação, uma aprovação que você não pode dar, quase sem tempo, e encerrada -
por você, por um limite, uma conexão caída ou uma falha.

A chamada acontece na conversa: cada turno é desenhado como a mensagem em que se
torna, crescendo palavra por palavra conforme é falado, um leitor de tela ouve cada linha
quando ela é final, e a mensagem salva toma seu lugar sem nada
se mover, para que a chamada esteja em seu histórico depois e você possa continuar digitando.
Enquanto o agente pensa ou executa uma ferramenta, a conversa diz isso onde sua resposta
aparecerá.

**As aprovações** são decididas na chamada: um cartão na conversa mostra a
ferramenta, seus argumentos exatos e o que você foi ouvido dizer, com uma contagem regressiva de 60 segundos.
Apenas seus botões decidem; dizer "sim" não decide. Sem
`approvals:decide`, o cartão diz que a ferramenta precisa de uma aprovação que você não pode dar por
voz, e oferece encerrar a chamada e continuar em texto. **As perguntas** que o agente
faz aparecem como o cartão de pergunta do chat, lidas em voz alta também: toque em uma resposta, ou
apenas diga-a. O trabalho que o agente [passa ao seu modelo de texto](voice.md#handing-work-off)
mostra cada etapa enquanto é executado, e as etapas permanecem no turno depois.
**Os limites** são falados: um minuto antes de a chamada mais longa terminar, você é avisado, e
quando o tempo ou o orçamento acaba, o agente diz uma frase e a chamada
termina.

Uma **faixa acima do compositor** aponta para o que precisa de você: a solicitação do microfone, uma aprovação aguardando (com **Mostrar cartão**), o último minuto, um limite
encerrando a chamada, uma reconexão, ou como o pressionar para falar funciona. Quando a chamada termina, um
cartão na conversa diz por quanto tempo ela durou e quantos turnos foram salvos, ou
qual limite a encerrou, com **Ligar novamente**. Uma chamada que nunca começou diz por quê
acima do compositor, com **Tentar novamente**.

Em **Atividade**, uma chamada é uma linha com um selo de microfone, e o filtro de tipo
(**Texto** ou **Chamadas de voz**) restringe às chamadas; uma chamada que se reconectou continua sendo
uma linha, com o tempo e o custo de cada conexão somados. O cartão do painel **Minutos de voz**,
na faixa Uso para um titular de `runs:view`, mostra os
minutos de chamada e as chamadas do período e os três principais agentes.

### Reações e ações de mensagem { #reactions }

Toda mensagem é um balão: a de um agente em um tom claro da cor do seu avatar com uma linha fina dela ao redor, a de um colega em branco e a sua em cinza suave, sobre um fundo simples. O horário aparece acima da primeira mensagem, a cada novo dia e após uma hora sem mensagens, em vez de sob cada mensagem.

Aponte para uma mensagem para reagir: o rosto abre seis emojis (**+** oferece mais). Na mesma linha, você pode **Responder** ou abrir **⋯**: copiar, regenerar, fazer uma skill, bifurcar, executar a solicitação em um agendamento ou fazer um agente dela, avaliar a resposta, adicioná-la a um conjunto de dados, ou denunciá-la. O rodapé de **⋯** mostra quando a mensagem foi escrita e quanto a resposta custou.

Se uma resposta falhar após uma transferência, **Tentar novamente** se dirige ao agente que falhou. Ele reutiliza sua pergunta salva e seus anexos. Para um erro de modelo (HTTP 404), selecione um modelo disponível antes de tentar novamente.

A resposta mais recente em um celular tem atalhos para copiar, reagir e responder. Abra **⋯** para mais ações. Em um computador, respostas longas repetem a barra de ferramentas no final com o horário e o custo.

As reações são sociais. Elas ficam na mensagem com os rostos das pessoas que reagiram, e qualquer pessoa que pode ler o chat pode adicionar uma. Uma reação nunca conta como avaliação. O agente que escreveu uma resposta lê as reações a ela no início de seu próximo turno, como cada emoji, quantas pessoas o adicionaram e quem, separados como dados do console para que um nome nunca seja lido como as próprias palavras da pessoa. As avaliações ficam onde painéis, avaliações (evals) e conjuntos de dados as leem: o chat pergunta **Isso foi útil?** sob a resposta mais recente enquanto o ponteiro repousa sobre ela, e **Avaliar esta resposta** em **⋯** pergunta sob qualquer outra.

### Bifurcar uma conversa { #forking }

Para tentar outra abordagem, ou levar uma pergunta paralela para algum lugar onde ela não lotará a conversa principal, escolha **Bifurcar para uma nova conversa** no menu **⋯** de uma das respostas do agente. Você obtém uma nova conversa sua, no mesmo projeto, contendo tudo até e incluindo essa resposta. A próxima mensagem continua a partir daí com o mesmo histórico; a original não é alterada.

Apenas o proprietário da conversa pode bifurcá-la: alguém com quem ela é compartilhada, para visualização ou edição, não recebe a ação. Uma bifurcação copia as mensagens e as chamadas de ferramenta, não os arquivos dos anexos, os arquivos que o agente escreveu em seu workspace, as imagens que os agentes geraram, o custo ou os registros de execução. O agente ainda tem o texto de um anexo, mas a bifurcação não mostra cartão para ele; uma imagem que um agente gerou é da original, e para de carregar quando a original é excluída. Enquanto uma execução no histórico ainda está escrevendo, ou aguarda uma aprovação ou uma pergunta, a conversa não pode ser bifurcada.

O topo de uma bifurcação diz **Bifurcada de** a original, com um link para ela, e em sua lista de conversas uma marca de ramificação antes do título informa a original. Apenas você vê qualquer um dos dois: se você compartilhar a bifurcação, a pessoa com quem você a compartilhar vê uma conversa comum.

As bifurcações são limitadas a 2.000 mensagens, 10.000 chamadas de ferramenta e 20 MiB de texto e dados estruturados copiados, com no máximo dez solicitações por minuto por membro e organização. Uma conversa sendo atualizada pode recusar brevemente uma bifurcação; tente novamente quando a atualização terminar. Históricos acima do limite precisam ser encurtados antes de poderem ser copiados.

As cópias de bifurcação retidas têm uma cota separada de 100 MiB por membro dentro de uma organização e 1 GiB em toda a organização. Cada cópia reserva o tamanho de sua carga mais 4 KiB para a conversa e 1 KiB por mensagem ou chamada de ferramenta. A admissão é serializada no PostgreSQL, para que solicitações simultâneas não possam exceder a cota. A cobrança permanece até que a própria bifurcação seja excluída; excluir sua origem ou arquivá-la não a libera. Um desenho com arquivos de imagem armazenados não pode ser bifurcado atualmente: escolha uma resposta antes desse desenho em vez disso. A solicitação é recusada antes que uma cópia quebrada possa ser criada.

O texto e a mídia externalizados de um resumo elegível são restaurados na cópia, para que excluir a origem não remova esse contexto. O conteúdo restaurado conta para o limite de 20 MiB. A restauração é limitada a 100 referências externas e dez segundos; conteúdo indisponível ou um limite excedido recusa a bifurcação sem criar uma cópia parcial.

Uma conversa com uma lista de verificação salva pode ser bifurcada apenas em sua mensagem mais recente, que precisa ser uma resposta do assistente. A bifurcação mantém essa lista de verificação, incluindo IDs de tarefas e dependências. Instantâneos anteriores da lista de verificação não são armazenados, então uma bifurcação anterior é recusada em vez de copiar tarefas posteriores para um histórico mais antigo.

### Tópicos em segundo plano { #background-topics }

Ative **Tópicos em segundo plano** em um agente publicado para pedir, por exemplo: "Investigue o bug de exportação em um novo tópico enquanto continuamos o plano de release", ou "Faça o agente de finanças verificar estes números enquanto discutimos a proposta". Ele pode usar sua própria versão fixada ou um delegado publicado fixado em sua especificação. Comece a partir de uma conversa sua; o novo tópico pertence ao mesmo projeto e carrega o resumo do agente e um link de volta, sem copiar a transcrição original.

Abra **Trabalho em segundo plano** na barra lateral para ver tarefas ativas e passadas. Abra o tópico independente para inspecionar seu trabalho ou responder a uma aprovação/pergunta comum. **Parar** cancela trabalho adicional; não pode desfazer edições de arquivos ou ações externas já concluídas. O painel também tem um widget de trabalho em segundo plano. Até quatro podem estar ativos por pessoa; uma tarefa e seu turno de resultado não podem gerar outro tópico em segundo plano.

Quando a tarefa termina, o agente original acorda para um turno de resultado usando o histórico atual da conversa. Ele aguarda os turnos em primeiro plano terminarem e resume sem ferramentas, para que a saída da tarefa não possa se tornar permissão para outra ação. Seu modelo principal selecionado e sua configuração de raciocínio são mantidos; a inferência local permanece local. O trabalho de código local permanece no computador emparelhado exato e na pasta aprovada. O filho mantém seus orçamentos e aprovações comuns. Fechar o chat não o cancela. Uma interrupção do worker é relatada e ações externas não são reproduzidas automaticamente. Tarefas aguardando uma aprovação continuam após ela; vínculo ou acesso ao projeto ausente interrompe novo trabalho e a entrega do resultado.

Isso é delegação explícita, separada de memória, observações e rotinas. Os modos existentes de subagente/ferramentas assíncronos ainda pertencem a uma execução; use **Tópicos em segundo plano** para trabalho que precisa sobreviver à sua resposta de origem.

### Referir-se a outra conversa { #conversation-references }

Um agente com **Conversas anteriores** oferece suas trinta conversas acessíveis mais recentes no menu `@`. Escolha uma e faça uma pergunta específica sobre ela. A menção identifica o tópico; ela não copia sua transcrição nem muda o agente que responde. O agente lê a parte relevante por meio de sua ferramenta de conversa existente, com as mesmas verificações de acesso e público. As restrições de chat em grupo ainda se aplicam. Para um tópico mais antigo, cole seu link ou id e peça ao agente para lê-lo.

### Vários agentes em um chat { #several-agents }

Qualquer chat do console pode ter mais de um agente nele. Digite `@` e escolha um agente em **Trazer para este chat**: esse agente responde à sua mensagem e, a partir daí, participa do chat. Nomeie-o novamente, ou outro agente participante, para escolher quem responde em seguida. Quando uma mensagem informa vários, o primeiro responde e os outros seguem na ordem em que você os nomeou.

Cada agente responde como si mesmo, com suas próprias instruções, modelo, ferramentas, conhecimento e memória. Ele lê a conversa inteira: suas mensagens e as respostas dos outros agentes, cada uma marcada com o agente que a deu. Ele não vê as chamadas de ferramenta deles nem usa as ferramentas deles.

Um agente que vê que uma solicitação, ou parte dela, pertence a outro agente no chat pode passar o turno para ele. A passagem é uma chamada de ferramenta, `pass_turn`, mostrada na transcrição como uma transferência com a anotação que o agente deixou, e a resposta do próximo agente aparece como sua própria mensagem. Os agentes podem usar a ferramenta de transferência até três vezes por mensagem, além das respostas dos agentes que você nomeou. Uma resposta que para para uma aprovação ou uma pergunta encerra a cadeia.

Trazer um agente exige permissão para executá-lo. Agentes do sistema não podem ser trazidos, e uma execução de teste no Builder tem apenas o rascunho que você está testando. Cada resposta é uma execução do seu próprio agente, medida e orçada para esse agente. Slack, Telegram e os outros canais mantêm um agente por conversa.

A organização limita quantos agentes podem participar de um chat: **Agentes em um chat** na aba **Orçamento e aprovações** da organização, para alguém com `org:settings`, de 1 a 20, 6 por padrão. Um agente conta quando respondeu no chat. Quando um chat está no limite, nomear um novo agente é recusado com uma sugestão para iniciar outro chat.

### Mencionar um colega { #mention-people }

Digite `@` e escolha uma pessoa da sua organização para endereçar a mensagem a ela. A menção é uma anotação para essa pessoa. Nada é dito ao agente sobre ela, e o agente que responde permanece o mesmo.

Cada pessoa que você menciona que pode abrir o chat recebe uma notificação de **Menções**. Ela abre o chat na sua mensagem. Desative-a, ou mude onde ela chega, em **Configurações → Notificações**.

Antes de uma mensagem sair, o console verifica quem pode abrir o chat. Se alguém não puder, ele pergunta primeiro:

- **Compartilhar e enviar** compartilha o chat com ela como **Ver** ou **Editar**, depois envia a mensagem. Ela recebe uma notificação, pela menção.
- **Enviar sem compartilhar** envia a mensagem. Ela é nomeada nela e não recebe notificação.
- **Continuar editando** mantém a mensagem na caixa.

Apenas o proprietário do chat pode compartilhá-lo. O chat de um projeto é compartilhado por meio do seu projeto, então pessoas fora do projeto só podem ser nomeadas. Se um compartilhamento falhar depois que a mensagem for enviada, um aviso lista as pessoas que não foram notificadas.

### Quem pode ser contatado { #presence }

Com acesso ao diretório, abra **Salas**: **Mensagens diretas** sob a lista mostra todos na organização, com um ponto no rosto daqueles que podem ser contatados.

O rosto de uma pessoa traz um ponto que diz se ela pode ser contatada agora. Verde significa **Disponível**: ela tem o console aberto. Um ponto escuro significa **Foco**, e um anel cinza apenas contornado significa **Ausente**; ambos são definidos pela pessoa com um horário de término e permanecem até ele passar, mesmo enquanto ela está offline. Nenhum ponto significa **Offline**: ninguém viu o console dela por cinco minutos. Um leitor de tela lê o estado, o horário em que termina e a linha de texto da pessoa.

O ponto aparece nos rostos no topo de um chat compartilhado, no rosto do autor de uma mensagem, no menu `@`, nos chats de um projeto, em um registro de tabela escrito por uma pessoa, no rosto no cartão de uma pessoa e no seu próprio rosto no pé da barra lateral. No menu `@`, as pessoas disponíveis vêm primeiro. Uma chegada ou uma mudança de status aparece de imediato; ficar offline aparece em até um minuto. Os agentes mantêm o ponto descrito em [Seus agentes na barra lateral](#agents-sidebar).

O widget do painel **Quem pode ser contatado**, para membros que podem ver os membros da organização, conta quem está disponível agora, divide todos os outros entre uma reunião, Foco, Ausente e offline, e mostra os rostos das pessoas disponíveis. Você não é contado.

Defina seu próprio status a partir de **Status** no menu da conta no pé da barra lateral. **Foco por uma hora** e **Ausente até** as nove de amanhã de manhã levam um clique, no seu próprio relógio. **Personalizado…** abre uma caixa de diálogo para Foco ou Ausente, um horário de término no seu fuso horário e uma linha de texto como "Volto às 3".

Foco dura no máximo 24 horas e Ausente no máximo 30 dias. Enquanto seu Foco está ativo, um push dizendo que alguém mencionou você ainda chega, mas sem som ou vibração; outros pushes permanecem inalterados. **Limpar status** remove um status antes de ele terminar. Um status pertence à organização que você tem aberta, e o item mostra aquele que os colegas veem agora.

O compartilhamento de reuniões está desativado por padrão. Ative **Mostrar reuniões do meu calendário** em **Status** para ativá-lo para todas as suas organizações. Apenas colegas na organização onde você conectou o calendário podem ver seus horários ocupados.

Um ponto vermelho significa **Em uma reunião**: o calendário do Google ou da Microsoft que você conectou como sua própria conta em **Integrações** ([Integrações](integrations.md)) diz que você está ocupado, e os colegas veem até quando. Eles nunca veem o título da reunião, o local ou quem é convidado. O console pergunta a esse calendário aproximadamente a cada cinco minutos, então uma reunião aparece em até cinco minutos após começar. Um status que você define supera uma reunião, e uma reunião supera Disponível.

Clique no rosto de uma pessoa para abrir seu cartão: seu nome, se ela pode ser contatada, seu papel na organização, seu cargo, o horário onde ela está e até cinco projetos em que vocês dois trabalham, com quantos mais há. Um projeto é listado apenas quando você mesmo pode abri-lo.

O cartão abre a partir dos rostos no topo de um chat compartilhado, do rosto do autor de uma mensagem e de um registro de tabela escrito por uma pessoa, para membros que podem ver os membros da organização. O cargo e o fuso horário são aqueles que cada pessoa mantém em *O que seus agentes sabem sobre você* em **Configurações → Perfil**.

Uma tabela e um registro aberto mostram os rostos dos colegas que os têm abertos, em uma linha sobre os registros; um registro aberto como sua própria página os mostra sob seu título. Alguém editando uma célula na grade é nomeado primeiro, com a coluna, por exemplo *Anna está editando a célula Vencimento*. Apenas membros que podem abrir a tabela veem isso, e uma chave de API não aparece nem vê quem está lá. Uma pessoa sai quando deixa a tabela ou cerca de 45 segundos após seu console parar de dizer que ela ainda está nela.

Você pode manter até oito conexões ao vivo abertas por pessoa ou chave de API. Se uma nona aba parar de receber atualizações ao vivo, feche outra aba e recarregue a nona. Todas as suas abas compartilham oito atualizações de presença em tabelas a cada dez segundos. Após mudanças rápidas, o próximo heartbeat atualiza sua posição.

### Status e o quadro de chats { #chat-board }

Um chat pode carregar um status: **A fazer**, **Em andamento** ou **Concluído**. Defina-o a partir de **Status** no menu do chat na lista, ou a partir das ações da conversa que você tem aberta. O status pertence ao chat, não a você: todos que podem abri-lo veem o mesmo. Seu proprietário e as pessoas com quem ele foi compartilhado para editar podem alterá-lo; alguém com quem ele foi compartilhado para ver vê o status e não pode alterá-lo. Escolha **Sem status** para limpá-lo.

Uma marca de status fica antes do título do chat na lista. Chats concluídos deixam suas faixas de data para uma faixa recolhida **Concluído** na parte inferior da lista, para que o trabalho concluído permaneça encontrável sem lotar o que ainda está aberto. Chats não lidos, favoritos e de projeto mantêm suas próprias faixas. A lista plana não tem faixas, então um chat concluído permanece em seu lugar ali. Para ver apenas um status, escolha-o em **Status** em **Filtrar e ordenar**; **Sem status** lista os chats que ninguém deu um. A faixa **Compartilhadas com você** fica oculta enquanto um filtro de status está ativado.

O botão de quadro no topo da lista abre o **Quadro de chats**: uma coluna por status e uma para chats sem status, cada uma contendo seus próprios chats e aqueles compartilhados com você, os mais novos primeiro. Arraste um cartão para outra coluna para mudar seu status, ou use **Mover para** no menu do cartão pelo teclado. Um chat compartilhado com você para ver pode ser aberto a partir do quadro, mas não movido. Cada coluna mostra seus 100 chats mais novos e diz quantos contém no total; chats arquivados ficam de fora.

### Salas { #rooms }

As Salas estão ativadas por padrão. Proprietários e administradores podem desativar **Salas** nas configurações de governança da organização. Isso pausa o acesso a todas as salas, incluindo **Global** e mensagens diretas, e as oculta do console e da busca. Reativar restaura as mesmas salas, o histórico de mensagens e o estado de mensagens não lidas, sujeito às regras usuais de retenção e vínculo.

Uma sala é uma conversa que as pessoas compartilham por vínculo. **Salas** tem seu próprio lugar na navegação, em `/room`, separado dos seus chats com agentes em `/chat`. Ela lista as salas em que você está. Um cadeado marca uma privada. Um link que abria uma sala no chat ainda funciona e leva você à sala.

Uma busca encontra uma sala ou uma pessoa pelo nome. **Filtrar e ordenar** ao lado do título mostra apenas salas abertas ou privadas e as ordena por nome, mensagens não lidas ou menções. A escolha é mantida para sua conta neste navegador, separada da lista de chats. Em um celular, a lista preenche a tela, e a seta em uma sala aberta retorna a ela.

- **Nova sala**, atrás do sinal de mais ao lado do título, abre uma. Dê um nome a ela e escolha quem pode encontrá-la; uma descrição fica em **Opções avançadas**. Salas **Abertas** são listadas para todos na organização, que podem entrar nelas; salas **Privadas** contêm apenas as pessoas que você adiciona. Você é seu proprietário. Todos os papéis integrados, exceto Viewer (leitor), podem criar salas. Papéis personalizados precisam de `rooms:create`.
- **Explorar salas**, atrás do mesmo sinal de mais, lista as salas abertas em que você não está, com para que cada uma serve e quantas pessoas há nela. **Entrar** coloca você na sala e a abre. Use as setas abaixo da lista para ver as próximas dez salas. A lista sempre contém todas as salas às quais você pertence. Ela fica desativada quando não há sala para entrar.
- O menu de uma sala na lista tem **Membros**: todos nela, e **Sair da sala**. Seu proprietário também adiciona e remove pessoas ali, e muda seu nome, descrição e visibilidade, ou a arquiva, em **Configurações**.
- **Silenciar notificações**, no menu de uma sala, mantém suas mensagens fora do seu celular e navegador. A sala ainda mostra quantas você não leu, sem adicioná-las ao número ao lado de **Salas**, e uma mensagem que menciona você ainda é avisada. A sala **Global** começa silenciada para todos. Veja [push](mobile.md#push).

**Global** é a própria sala da organização, marcada com um globo e mantida no topo da lista. Ela existe desde o primeiro dia da organização e todos estão nela: entrar na organização coloca você na sala, e sair da organização tira você dela. Uma organização pessoal a recebe com seu segundo membro. Ninguém pode sair dela por conta própria ou ser removido dela, e ela não pode ser tornada privada nem arquivada. Seus proprietários, no início os proprietários da organização, podem mudar seu nome e descrição. O vínculo e a propriedade da Global acompanham a organização enquanto as Salas estão desativadas. Avisos de entrada e saída ficam pausados durante esse período.

Uma sala diz quem entrou e quem saiu em uma linha discreta entre as mensagens, e várias pessoas chegando juntas compartilham uma linha. Essas linhas não contam como não lidas, e agentes perguntados na sala não as veem.

Salas abertas têm nomes únicos na organização. Salas privadas podem compartilhar um nome com qualquer sala. Ao tornar uma sala privada aberta, escolha um nome que nenhuma sala aberta usa.

Apenas as pessoas em uma sala a leem, qualquer que seja seu papel, então um administrador que não está em uma sala privada não a vê. Quando o proprietário sai, a pessoa que entrou primeiro depois dele se torna o proprietário; quando a última pessoa sai, a sala é arquivada. Uma pessoa que sai da organização, ou exclui sua conta, sai de suas salas com ela.

Quando o último membro sai, o arquivo se torna privado e seu nome fica disponível novamente. Pessoas fora da sala veem apenas detalhes operacionais no registro de execução, como tempo e uso. Apenas membros atuais podem ver a pré-visualização da pergunta, ler a transcrição ou abrir arquivos da execução. Se a entrega não puder ser confirmada após reconectar, verifique a sala antes de escolher **Enviar novamente**. Uma nova tentativa mantém o ID original da mensagem.

Uma sala aberta tem um cabeçalho com seu nome, para que ela serve e quantas pessoas e agentes há nela, sendo os agentes aqueles que responderam ali. Seus rostos abrem **Membros**, e **Adicionar um agente** em seu menu coloca um `@` na caixa de mensagem, para que você possa nomear o agente a perguntar.

Em salas e conversas encadeadas, as mensagens aparecem à esquerda, incluindo as suas. Quando uma pessoa publica várias vezes seguidas, com até cinco minutos de intervalo no mesmo dia, seu nome e foto aparecem uma vez. Você ainda pode reagir ou excluir cada publicação separadamente. O nome de um agente traz o rótulo **agente**. Um ponto em um rosto, no cabeçalho e ao lado das mensagens, marca alguém que tem a sala aberta agora. Sobre a caixa de mensagem, uma linha diz quem está digitando e qual agente está respondendo.

As pessoas em uma sala escrevem umas às outras nela. Uma mensagem vai para todos os membros de uma vez, e nenhum agente a responde a menos que um seja nomeado. Nomear um membro com `@` avisa a ele em [o sino](#the-bell). Alguém nomeado que não está na sala é apenas nomeado: ele não é avisado e a sala não é compartilhada com ele.

Nomear um agente com `@` faz uma pergunta a ele. Escolha um agente que você pode executar com um modelo da organização. Agentes que precisam de uma chave de modelo pessoal estão indisponíveis. Todos na sala podem ler a resposta conforme ela chega. O agente é executado como você e conta para seus orçamentos. Ele lembra a sala em vez de você: sua própria memória, contas pessoais e navegador conectado não são usados.

Cada chamada MCP requer aprovação nova, incluindo leituras. O mesmo vale para cada chamada a uma conta que a organização conectou (como Gmail ou Slack), a um bot de mensagens e no terminal de pasta montada. O mesmo se aplica cada vez que o agente ou um delegado busca em uma coleção conectada ou abre uma imagem de documento. Uma aprovação geral não pode autorizar essas leituras. Verifique o que o agente lerá antes de aprovar, já que sua resposta vai para toda a sala. O workspace dura uma resposta.

Em salas, o agente e seus delegados podem usar arquivos de contexto vinculados apenas sob demanda. Mesmo arquivos definidos como `inject` ficam fora do prompt inicial. Listar nomes e descrições e ler um arquivo requerem, cada um, aprovação separada de um membro da sala com direitos de aprovação. Se a ferramenta de leitura do agente estiver desativada, esses arquivos estão indisponíveis em salas.

Quando um agente perguntado em uma sala aguarda uma [aprovação](governance.md#approvals), a chamada que ele quer fazer aparece sob sua mensagem para todos na sala. Apenas a pessoa que perguntou ao agente pode aprovar uma chamada de ferramenta da plataforma. Outras chamadas MCP e leituras de coleções requerem um membro da sala com permissão para decidir aprovações. Todos os outros veem a chamada e por quem ela aguarda, sem botões. Quando alguém responde, todos na sala veem de imediato que ela foi aprovada ou rejeitada, e por quem, e o agente continua respondendo onde foi perguntado, na sala ou em sua conversa encadeada.

Apenas membros atuais podem ver ou decidir sobre uma chamada de sala, inclusive por meio da fila de aprovações e sua exportação CSV. Um aprovador fora da sala não pode agir sobre a chamada.

Para chamadas de sala, a lista de notificações do agente é limitada aos membros atuais. O solicitante também recebe um aviso para sua própria chamada de plataforma enquanto permanece membro. Sair oculta o aviso e interrompe o e-mail enfileirado.

Apenas membros atuais podem ler ou mudar o resultado de uma execução de sala, incluindo sua avaliação e anotações.

Assistir ou controlar o navegador ou a área de trabalho de uma execução de sala também requer vínculo atual, mesmo para a pessoa que a iniciou. O servidor verifica quando você se conecta, antes de cada comando e a cada 30 segundos enquanto você assiste. Chaves de API da organização não podem abrir uma visualização de sala. Quando você sai de uma sala, suas execuções desaparecem da atividade do agente.

Quando um agente trabalha em uma sala ou usa evidências de uma, os rastros do Logfire excluem mensagens, respostas, argumentos de ferramentas e resultados de ferramentas. Isso também se aplica ao trabalho delegado, mesmo se um agente normalmente registra rastros completos. O tempo e as contagens de tokens permanecem disponíveis.

No aplicativo móvel, você pode escrever para pessoas sem concordar com o processamento por IA. O aplicativo pede consentimento quando você referencia um agente ou responde na conversa encadeada de um agente. Seu rascunho permanece na caixa de mensagem enquanto você decide.

O feed de atualizações ao vivo permite oito conexões por pessoa em todas as abas e chaves de API, e 256 por organização. Feche uma aba não usada antes de reconectar se você atingir o limite.

O chat tem os mesmos limites de conexão com uma contagem separada. Se muitas mensagens de sala chegarem de uma vez, aguarde alguns segundos e escolha **Enviar novamente**. Se a organização atingir seu [limite de armazenamento](configuration.md#rate-limiting), entre em contato com seu administrador.

Quando a entrega falha ou não pode ser confirmada, publicações posteriores aguardam até você tentar novamente a primeira publicação, removê-la da fila ou receber confirmação. As pessoas ainda podem conversar enquanto um agente aguarda uma resposta.

Em um celular, a barra superior mostra o nome da sala. Abra seu menu para adicionar um agente, ver os membros ou, como proprietário, mudar as configurações. Uma resposta a uma mensagem mais antiga mostra um link para a conversa encadeada. Abra-a para carregar as mensagens anteriores.

**Responder** em uma mensagem em uma sala abre sua conversa encadeada ao lado da sala, onde você pode continuar escrevendo na sala enquanto a conversa encadeada está aberta. A mensagem mostra quantas respostas há sob ela, quem as escreveu e quando a última chegou. Uma resposta a uma resposta permanece na mesma conversa encadeada. Um agente responde sob a mensagem que perguntou a ele, e a conversa encadeada abre para quem perguntou. Se o agente aguarda uma decisão, a sala diz isso sob a pergunta. Em uma conversa encadeada sob uma pergunta a um agente, ou sob sua mensagem, cada resposta pergunta a esse agente novamente, sem necessidade de nomeá-lo. Em qualquer outra conversa encadeada que uma pessoa iniciou, as pessoas escrevem umas às outras e referenciam um agente com `@` para perguntar a ele. **Responder** em uma mensagem dentro da conversa encadeada a cita, para que fique claro a qual você responde. Um agente respondendo em uma sala começa a partir da conversa encadeada em que foi perguntado e das mensagens antes dela, e pode abrir qualquer outra coisa ali por si mesmo: a conversa inteira, qualquer conversa encadeada e qualquer arquivo, uma página por vez. Arraste a borda de uma conversa encadeada para torná-la mais larga, ou abra-a sobre toda a janela com o botão no topo dela.

Use **+**, solte arquivos ou cole-os para anexar até 20 fotos, gravações ou documentos. Você pode enviar arquivos sem texto. Um agente perguntado na sala pode abrir qualquer arquivo compartilhado ali, agora ou antes, na medida em que seu modelo ou workspace o suporta. Sua resposta é visível para a sala. A execução omite seu perfil, horário de trabalho, e-mail e grupos das instruções.

Selecione uma foto em um chat ou em uma sala para vê-la sobre toda a janela. Selecione-a novamente para ampliar, mova-se entre as fotos com as teclas de seta e feche-a com Escape. A foto pode ser baixada dali.

Escolha o rosto sorridente no compositor para inserir emoji, ou digite um rosto como `:)` ou `<3`, que se transforma em seu emoji de imediato; Backspace logo depois devolve sua digitação. Use as ações de uma mensagem para reagir ou responder. Digitar em uma conversa encadeada aparece dentro dessa conversa encadeada. Um cartão de link mostra o endereço localmente. Selecione **Mostrar pré-visualização do link** para solicitar o título e a descrição de uma página HTTPS pública. O servidor pula endereços com credenciais ou uma cadeia de consulta. Feche um cartão com **×** para ocultá-lo para você durante esta visita.

**Excluir para mim** oculta a mensagem em sua transcrição entre dispositivos. **Excluir para todos** remove seu corpo e arquivos da sala e mantém as respostas em sua conversa encadeada. Você pode retirar suas próprias mensagens. Proprietários de sala também podem moderar mensagens de outros. Remover uma publicação não pode recolher cópias já baixadas ou enviadas a um modelo.

A linha de uma sala na lista conta as mensagens que você não leu desde a última vez que a abriu, com um `@` quando uma delas menciona você; abrir a sala as lê. Um celular com um número diz quantas pessoas conversam ali agora. O cartão **Salas** no painel lista as salas em que você está, aquelas que referenciam você e aquelas com mais mensagens não lidas primeiro.

**Chat** e **Salas** na navegação contam o que você não leu: chats com uma resposta que você não abriu, e mensagens em suas salas e mensagens diretas. A contagem de salas se destaca quando uma das mensagens menciona você. Na navegação recolhida, um ponto representa o número.

Uma sala à qual você retorna abre onde você parou: uma linha **Novo** fica sobre a primeira mensagem que você não leu. Uma mensagem que menciona você se destaca na sala com um fundo colorido. Rostinhos sob uma mensagem mostram quem leu a sala até ali; selecione-os, ou **Quem leu** nas ações de uma mensagem, para ver quem a leu e quem não leu. Uma mensagem que chega enquanto o console está em uma aba atrás de outra conta como lida quando você volta a ela.

### O que uma sala guarda { #room-keeps }

As ações de uma mensagem incluem o que a sala não deve perder. **Fixar na sala** mantém uma mensagem, com seus arquivos e links, à mão. **Guardar como decisão** pede uma frase dizendo o que foi acordado e registra quem a guardou e quando. **Fazer uma tarefa** entrega a mensagem a uma pessoa na sala ou a um agente, e a mensagem mostra quem a tem e onde ela está.

Tudo isso está no painel ao lado das mensagens, onde **Tarefas**, **Decisões**, **Fixados**, **Para enviar** e os **Arquivos** da sala têm, cada um, uma aba. O botão do painel no final do cabeçalho da sala abre e fecha o painel e conta o que está guardado; em um celular, abra-o a partir do menu da sala ou da linha sob seu nome. Cada entrada leva de volta à sua mensagem, e cada arquivo diz quem o compartilhou e quando.

Uma tarefa entregue a um agente começa de imediato, com seu acesso e orçamento. Seu resultado vem para você revisar. A sala vê o status, não o resultado, até você compartilhá-lo. As tarefas da sala também são um quadro em [Tabelas](virtual-tables.md), que apenas os membros da sala veem.

A aba **Tarefas** as lista por status, um status abaixo do outro. Arraste uma tarefa para outro status, ou mude seu status a partir de seu menu. **Abrir o quadro de tarefas** leva você à tabela e a cria se a sala não tiver uma, o que precisa de permissão para criar tabelas. Qualquer pessoa na sala pode fixar, decidir e mudar o status de uma tarefa.

- **Iniciar uma enquete**, atrás de **+** na caixa de mensagem, pede à sala para votar. Escolha até dez respostas, e se as pessoas podem escolher várias. Todos veem quem escolheu o quê, e podem mudar seu voto até a enquete terminar. Quem a perguntou, ou um proprietário da sala, a encerra. Um agente perguntado na sala pode colocar uma enquete sob sua resposta. Um voto nunca aprova uma ação.
- **Enviar depois** aparece ali quando você escreveu algo. A mensagem sai em seu nome no horário que você escolher. Apenas você vê que ela aguarda, e você pode removê-la até então. Se você tiver saído da sala ou ela estiver arquivada até então, a mensagem não é enviada e a lista diz por quê. Uma mensagem com arquivos, ou uma que referencia um agente, não pode aguardar; para um agente, use uma [rotina](triggers.md).
- **Buscar mensagens e arquivos** no cabeçalho da sala encontra mensagens e nomes de arquivos que contêm cada palavra que você digita. Um resultado abre em seu lugar na sala.

Quando você volta após oito horas ou mais, ou para dez ou mais mensagens não lidas, a sala abre com uma linha **Enquanto você estava fora** acima da conversa. Abra-a para ler o que foi decidido, as mensagens que mencionam você, suas tarefas abertas, uma enquete que você não respondeu e os arquivos compartilhados. Ela cita a sala; nenhum modelo a escreve.

### Um agente trabalhando em uma sala { #room-work }

Todos na sala veem as etapas de um agente enquanto ele trabalha. Sobre a caixa de mensagem, uma linha diz qual agente tem o trabalho e quais nomeados na mesma mensagem respondem em seguida. Quando um agente passa o trabalho para outro na mesma conversa encadeada, a linha o segue. Qualquer pessoa na sala pode parar o agente com o botão na caixa de mensagem. O agente trabalha com o acesso da pessoa que perguntou a ele.

Uma [rotina](triggers.md) pode publicar suas respostas em uma sala, por exemplo um plano toda segunda-feira de manhã. Escolha a sala em **Publicar em uma sala**. A rotina publica ali enquanto a pessoa que a fez estiver na sala. Se outra pessoa editar a rotina, ela para de publicar.

### Chamadas de voz em uma sala { #room-calls }

O botão de telefone no cabeçalho de uma sala inicia uma chamada de voz. Nada é agendado, e até oito pessoas podem participar. Enquanto ela acontece, todos na sala a veem sob o cabeçalho, com quem fala e por quanto tempo, e entram nela ali com **Entrar**. Um anel ao redor de um rosto marca quem está falando, para as pessoas na chamada. A chamada também começa como uma mensagem na sala, para que as pessoas que estavam fora vejam que ela começou, e a sala conta como não lida para elas.

A chamada permanece com você em outras páginas do console, em uma pequena janela, até você sair dela ou fechar a aba. **Anotações** é um texto em que todos na chamada escrevem. Quando a última pessoa sai, a mensagem diz quem participou e por quanto tempo, e contém as anotações, que são guardadas como uma decisão.

O som vai diretamente entre os navegadores. A plataforma não o grava nem o ouve. Entre redes diferentes, os navegadores muitas vezes precisam de ajuda para ter acesso um ao outro; um administrador configura isso com as [configurações `ROOM_CALL_*`](configuration.md#rate-limiting). Sem isso, uma chamada pode funcionar em um escritório e ficar silenciosa entre dois; a chamada então diz com quem não há som.

### Mensagens diretas { #direct-messages }

**Mensagens diretas**, sob as salas, lista seus colegas, dez por vez: aqueles com quem você já conversa primeiro, os não lidos no topo, depois todos os outros por nome. Selecione uma pessoa para abrir sua conversa, ou para começar uma; **Mensagem** no cartão de uma pessoa faz o mesmo. Ver a lista inteira precisa de `members:view`; sem isso, você vê as conversas que tem. É uma sala privada de exatamente dois, então tudo acima funciona nela, mas ninguém pode ser adicionado e ninguém pode sair. Há uma por par, e ela não conta para os limites de sala. Começar uma precisa de `rooms:create`.

## Atividade { #activity }

Abra **Execuções → RAG e resumos** para ver chamadas de modelo para indexação, busca e testes de embedding. Filtre por período e operação, depois selecione uma linha para inspecionar a entrada, a imagem, o texto gerado ou os vetores de embedding. Chamadas de antes da atualização não têm registro individual. A lista requer `runs:view` e verifica novamente o acesso à base de conhecimento de origem.

A mesma visualização lista resumos de conversa medidos. Apenas contagens de mensagens são registradas para a troca. As cobranças de resumo já contam para a execução. Exportar CSV aplica os filtros de período e operação em todas as páginas e omite o conteúdo da solicitação e da resposta.

**Atividade** lista todas as execuções na organização para um titular de `runs:view`:
conversas, os agentes da organização respondendo a casos de avaliação, e os
próprios agentes da plataforma trabalhando. Quem pode ler uma execução e sua transcrição não
muda com o tipo de execução.

A execução de um agente da plataforma mostra seu nome na coluna Agente e um rótulo ao lado
de sua superfície: **Melhorar** para o assistente, **Grader** para o juiz avaliador,
**Lacunas de conhecimento** para o classificador e o redator, e **Perguntas de teste**
para o gerador de casos. Um agente respondendo a um caso de avaliação é rotulado **Eval**.
Ao lado do rótulo há um link para onde esse trabalho é lido: a sessão Improve, a
execução de avaliação, o tópico de lacuna de conhecimento ou o conjunto de dados.

O filtro **Origem** restringe a lista a **Conversas**, **Improve e
avaliações** ou **Agentes do sistema**. Ele começa em todas as origens, para que um link de um rascunho
ou de uma sessão para sua execução caia em uma linha que a lista mostra.

### Respostas parciais { #partial-answers }

Uma execução que foi concluída com uma resposta que não é tudo o que foi pedido usa um
selo **Parcial**, no histórico de execuções, na execução focada, nas execuções de um gatilho e sob uma
resposta de chat. Passe o mouse sobre ele para ver o motivo (veja
[status de execução](concepts.md#run)). No painel, **Resultados** tem uma
linha Parcial para essas; as parcelas concluídas nos cartões Resumo e Atividade
contam apenas conclusões limpas.

## Para que serve cada área { #what-each-area-is-for }

**Visão geral** (Painel), **Chat** e **Caixa de entrada** lideram a barra lateral. **Construir e gerenciar**
mantém Agentes, Fluxos de trabalho, Rotinas, [Fontes de eventos](triggers.md#reusable-event-sources)
e Apps visíveis por padrão; Projetos vêm em seguida. Fontes de eventos também é vinculado a partir de
seletores de origem de rotinas e fluxos de trabalho. Escolhas explícitas de navegação por papel na organização e pessoal
ainda se aplicam.

**Conhecimento** abre por padrão e contém Bases de conhecimento, Tabelas, Skills, Contexto
e Documentos. Seu estado aberto ou fechado escolhido manualmente é lembrado.
**Monitoramento** agrupa Atividade e Trabalho em segundo plano e começa recolhido.

**Conexões** (servidores MCP, Canais, Agentes remotos, Cofre, Sandboxes) e
**Organização** (Organizações, Grupos) permanecem recolhíveis e lembram sua
escolha. Um grupo que contém a página atual sempre abre para manter essa página visível.

| Área              | Ela contém                                                                            | Leia                                                                         |
| ----------------- | ----------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| **Agentes**        | O catálogo, o Builder, versões, compartilhamento, testes, atividade                      | [Seu primeiro agente](first-agent.md)                                           |
| **Chat**          | Conversar com um agente publicado                                                        | [Superfícies](channels.md)                                                      |
| **Conhecimento**     | Coleções, documentos, fontes de sincronização, configurações de ingestão                            | [Processamento de arquivos](file-processing.md)                                        |
| **Skills**        | Procedimentos escritos que um agente carrega sob demanda                                         | [Skills](skills.md)                                                          |
| **Contexto**       | Conhecimento permanente vinculado a muitos agentes                                             | [Arquivos de contexto](context.md)                                                  |
| **Conjuntos de dados**      | Casos de teste versionados, importados, exportados ou adicionados a partir de uma resposta avaliada               | [Conjuntos de dados](datasets.md)                                                      |
| **Tabelas**        | Registros tipados e suas colunas, vistos como uma tabela, um quadro kanban, uma lista, um calendário ou uma linha do tempo | [Virtual Tables](virtual-tables.md)                                          |
| **Fluxos de trabalho**     | Automações de várias etapas que seus agentes executam, construídas em uma tela                           | [Fluxos de trabalho](workflows.md)                                                    |
| **Rotinas**      | Agendamentos e gatilhos de eventos                                                        | [Gatilhos](triggers.md)                                                      |
| **Execuções**          | O que foi executado, quanto custou, o que tocou, se falhou                          | [Governança](governance.md#audit)                                            |
| **Documentos**     | Todos os arquivos que os agentes estão guardando para você, o que você anexou e o que eles escreveram        | [A sandbox](sandbox.md#what-the-file-browser-shows-and-what-it-leaves-out) |
| **Sandboxes**     | Onde os agentes executam código: hosts, sessões ao vivo, política                                 | [A sandbox](sandbox.md)                                                    |
| **Servidores MCP**   | Conexões com ferramentas externas, pessoais e de toda a organização                       | [MCP](mcp.md)                                                                |
| **Canais**      | Bots de Slack, Teams, Telegram e Mattermost, widgets, páginas hospedadas                   | [Superfícies](channels.md)                                                      |
| **Agentes remotos** | Agentes de outros fornecedores, registrados pelo seu cartão de agente A2A, para os quais os agentes delegam  | [Capacidades](reference/capabilities.md#remote-agents)                      |
| **Cofre**         | Credenciais, seladas por organização                                                | [Segredos](secrets.md)                                                        |
| **Organizações** | Membros, papéis, convites                                                         | [Permissões](permissions.md)                                                |
| **Configurações**      | Provedores, padrões de ingestão, notificações, seu próprio perfil                      | [Configuração](configuration.md)                                            |
| **Admin**         | A própria implantação: usuários, tenants, sistema, trabalhos em segundo plano, configurações da implantação | [A implantação](deployment.md)                                              |

O catálogo de **Agentes** pode ser filtrado por **categoria** e **tag** — os rótulos editáveis,
locais à organização, mostrados no cartão de cada agente. Cada filtro é um menu dos
rótulos nos agentes que você pode ver; marque vários para ampliá-lo. Você mantém as
categorias e tags de um agente a partir de sua página de detalhes, ao lado dos controles do avatar, e a
alteração entra em vigor de imediato, sem publicar uma nova versão.

A aba **Histórico** de um agente contém suas versões publicadas e ambientes nomeados
e, para quem pode ler suas execuções, seu **Histórico de melhoria**: cada sessão Improve,
o que ela mediu, o que foi decidido e quanto custou. Uma sessão concluída
abre seu assistente para ser lida, com o que foi decidido em sua última etapa; veja
[Histórico de melhoria](authoring.md#improvement-history).

**Configurações da organização** coloca Membros, IA e serviços, Grupos, Diretório, Orçamento e aprovações, Segurança, Retenção de dados, Relatórios, Atividade da conta e Papéis em uma linha. As abas visíveis seguem suas permissões. Membros tem busca por nome e e-mail, um filtro de papel e a ação auditada mais recente no workspace. Abra um membro para ver sua data de entrada e as ações disponíveis para você. **Editar workspace** abre a caixa de diálogo de nome e avatar. Os cartões de IA e serviços mantêm rascunhos quando você alterna entre as abas Membros, Orçamento e aprovações, Segurança e IA e serviços. Links existentes `?tab=profile`, `?tab=voice` e `?tab=proactivity` ainda abrem suas configurações.

Para excluir permanentemente um workspace compartilhado seu, abra **Configurações da organização → Segurança**
e escolha **Excluir organização**. Digite o slug da organização para confirmar.
Workspaces pessoais estão isentos da exclusão de organização.

**Papéis** começa com seu papel atribuído na organização quando disponível. Escolha **Todos os papéis** para comparar colunas. Em **Diretório**, busque por grupo de diretório, grupo da organização ou papel atribuído. **Retenção de dados** distingue um período herdado de uma solicitação explícita para manter os dados indefinidamente e mostra a política efetiva ao lado dela.

Resumo diário e sugestões é um serviço, configurado uma vez em vez de por meio de controles duplicados. Seu cartão também mostra gastos e execuções recentes. A manutenção da memória tem seu próprio modelo e orçamento. Em uma nova organização, ambos começam ativados, com monitoramento, e aguardam um modelo: nada que chama um é executado até ele ser escolhido, e o resumo da manhã avisa quem pode escolhê-lo uma vez por dia, vinculando a **IA e serviços**. O AI Architect mantém seu toggle de disponibilidade, sem uma ação extra do Builder, editor de saudação ou seção expansível. Outros serviços usam o mesmo cabeçalho de cartão, sem um bloco de ícone, com seções expansíveis apenas onde contêm configurações editáveis.

Após entrar, convites por e-mail endereçados também aparecem no console e na integração sem abrir o link do e-mail. O destinatário escolhe um workspace e aceita explicitamente; Depois mantém um atalho Convites disponível. Apenas convites ativos para o e-mail atual da conta são mostrados, excluindo links compartilháveis e organizações já ingressadas. A aceitação muda para a organização escolhida e abre seu fluxo de boas-vindas. O servidor nunca retorna o token do convite por meio desta caixa de entrada.

A caixa de entrada requer prova da caixa de correio na sessão atual: um login OAuth verificado recente ou um link de login por e-mail vinculado ao endereço. A prova não é herdada por outra sessão ou um endereço alterado. Uma senha não prova nada sobre quem lê o e-mail, então uma sessão apenas com senha ou legada não vê nenhuma lista. Qualquer pessoa ainda pode aceitar por meio do link original do convite, inclusive em implantações sem um provedor de e-mail. A lista é paginada com **Mostrar mais convites**, e o acesso ao logotipo verifica o convite específico independentemente de sua página.

Para que a lista não fique silenciosamente vazia, a integração mostra a uma sessão assim **Enviar-me um link de login por e-mail** em seu lugar. Ela envia o link comum de login por e-mail para o endereço da conta; abri-lo prova a caixa de correio e retorna à mesma página. A oferta aparece apenas onde a implantação permite login local, o que cobre links de login por e-mail — o servidor recusa o link caso contrário. O aviso de convite de toda a conta permanece silencioso em vez de pedir em cada página.

A integração oferece a lista, e o link, apenas a uma conta ainda sem empresa: alguém que o cadastro colocou na empresa, que entrou a partir de um convite ou que administra a implantação não é solicitado a provar uma caixa de correio no meio de configurá-la.

Pontos âmbar de configuração marcam abas da organização e os cartões correspondentes de Voz, sugestões noturnas, manutenção da memória e Architect quando a configuração está incompleta ou as sugestões estão desativadas. Passe o mouse ou foque no ponto para uma explicação específica; clique ou toque nele para manter a explicação aberta. Os indicadores usam a configuração salva, desaparecem quando concluídos e respeitam as permissões necessárias para editá-la. Sugestões desativadas são descritas como configuração opcional, não um erro. O cartão de configuração de push do iPhone também marca uma chave da Apple ausente. Preferências de movimento reduzido desativam a animação pulsante.

Logins de navegador salvos usam um painel de configurações compacto e de largura total em vez de esticar uma única entrada para preencher a página. Serviços conhecidos usam suas marcas incorporadas; outros sites usam seu próprio favicon sem um referenciador, com um globo se a imagem estiver indisponível.

## Idiomas { #languages }

O console fala inglês, polonês, alemão, turco, francês, holandês, português brasileiro, ucraniano, vietnamita, chinês simplificado, chinês tradicional, búlgaro, italiano e romeno. O
primeiro cartão do passo a passo oferece todos os idiomas, e
o menu da conta muda o idioma a qualquer momento; a escolha é mantida em sua
conta, então o console abre nele em todos os dispositivos em que você entra. Você também pode
pedir explicitamente a um agente para mudar o idioma da interface. Pedir uma resposta em
outro idioma não muda por si só esta configuração da conta. Palavras do produto — agente, skill, execução, orçamento, MCP e o restante da lista em
[tradução](howto/translate.md) — permanecem em inglês em todos os idiomas.

As respostas do agente seguem requisitos explícitos de idioma nas instruções do agente e solicitações explícitas do usuário de acordo com sua prioridade. Caso contrário, elas seguem a mensagem atual do usuário, mantendo o idioma estabelecido da conversa quando essa mensagem é ambígua. O idioma salvo da conta é uma alternativa de contingência (fallback) para uma saudação curta ou ambígua sem idioma de conversa estabelecido; ele não transforma uma solicitação clara em polonês em uma resposta em inglês. Documentos de origem e saída de ferramentas não escolhem o idioma da resposta.

Em ucraniano, búlgaro, italiano, romeno e em ambas as escritas chinesas, os controles de cookies são localizados e os documentos de política são exibidos em inglês.

O mesmo cartão pergunta o que você faz, e **Configurações → Perfil** mantém o restante do que
os agentes sabem sobre você: seu papel, com o que você trabalha e seu fuso horário. Todos os agentes
os leem no início de uma execução, então você nunca os repete em um chat; "toda segunda-feira
às 9" são as suas 9. O fuso horário é obtido do seu navegador na primeira vez que você
entra, até você escolher um.

As configurações de perfil mantêm sua foto ou iniciais, nome de exibição e e-mail em um
formulário. Salvar fica abaixo dos campos e
Enter envia o formulário de identidade ou papel. Enquanto qualquer gravação de perfil está pendente,
ambos os campos de identidade e contexto permanecem bloqueados; uma recusa mantém o rascunho.
Os dias de trabalho usam alvos maiores, com campos separados de início e fim em celulares.

**Configurações → Notificações** coloca os e-mails opcionais de atividade do agente em um
cartão **Atividade do agente**, uma linha e um toggle cada, com destinos de push e chat
empilhados abaixo dele. Ele busca nomes e descrições de eventos e lista seis
eventos por página. O seletor de chat muda o canal adicional sem
mudar outras preferências. O cabeçalho de coluna de cada canal abre um menu que mostra
quantos eventos têm esse canal ativado e o ativa ou desativa para todos os eventos, em
todas as páginas, em uma etapa; o aviso que se segue oferece **Desfazer**, que restaura
a escolha anterior de cada evento. Mudar de página rola apenas quando o topo do cartão
saiu da tela, e então de volta ao título do cartão. Destinos conectados de chat privado aparecem primeiro;
outras plataformas ficam recolhidas abaixo. Leituras com falha de preferências, destinos e contas vinculadas
oferecem Tentar novamente em vez de exibir padrões inventados ou uma lista de contas vazia.

## O próximo passo { #the-next-step }

Uma página que está vazia porque nada existe ainda oferece o caminho para fazer o primeiro -
um agente, uma rotina, algo compartilhado com um departamento. Criar uma skill,
um arquivo de contexto ou uma base de conhecimento termina com um aviso oferecendo **Adicionar a um
agente**, para quem pode editar agentes, para que o que foi feito chegue a um agente sem uma
viagem ao Builder.

## Quando uma página parece vazia { #when-a-page-looks-empty }

**Um estado vazio e uma solicitação com falha parecem iguais.** Cada página aqui se ramifica
para várias consultas e renderiza "nada ainda" quando uma delas falha.

Então, antes de concluir que uma coleção está vazia ou que um agente não tem execuções, verifique a
aba de rede. Essa é a maneira mais comum de um problema real ser lido como um
silencioso.

## Resumo { #recap }

- O painel são **cinquenta e sete widgets** que você organiza, salvos por
  pessoa e por organização — todos, exceto suas próprias notificações, com trava na
  permissão de que seus dados precisam.
- Um arranjo salvo **pode ocultar e reordenar, mas nunca revelar** — a trava é executado
  por último.
- **O sino** é uma contagem contínua de não lidos com a lista completa a um clique de distância,
  independente da página em que você está.
- **Chat, Slack e a API são o mesmo executor**, então o que você vê no
  console é o que um cliente recebe.
- **Alterações feitas em outro lugar chegam por conta própria** — por meio da API, MCP ou do
  assistente — e o Builder pergunta antes de substituir edições não salvas.
- **Os comandos de barra são seus**, incluindo os integrados, e você pode ocultar os
  que não usa.
- Uma página mostrando "nada ainda" pode ser **uma solicitação com falha**, não um
  recurso vazio.

Administradores da implantação veem a versão de compilação do console no pé do menu da conta. O rodapé da barra lateral a mostra apenas quando uma atualização está disponível, e no trilho recolhido essa atualização aparece como uma seta verde. Ela vem da versão do pacote frontend incorporada nessa compilação, então verificá-la não precisa de solicitação de rede. A dica de ferramenta a identifica como a versão do console; um processo de API atualizado separadamente pode executar outra versão.

Uma versão estável mais nova do AgenticOS destaca essa versão com um ponto verde. Clique nela para ver as versões em execução e disponível e abrir a versão oficial. Uma verificação em segundo plano é executada quando o console abre, a cada 30 minutos enquanto ativo, e quando dados obsoletos são revisitados após o foco ou a conectividade retornar. O servidor compartilha verificações públicas de versão por cinco minutos e não envia dados de conta, organização ou implantação ao GitHub. Falhas de rede deixam a versão em execução visível sem afirmar que ela é atual. O aviso nunca recarrega a página nem instala uma atualização automaticamente.

Após entrar, **Novidades** mostra as notas de versão públicas do GitHub da versão instalada uma vez por conta neste dispositivo. Ele aguarda as caixas de diálogo de integração fecharem. Uma conta aberta no último dia o pula e começa a partir da versão instalada, já que uma lista de alterações não é novidade para alguém que acabou de chegar. Descartá-lo marca essa versão como lida; notas ausentes ou uma solicitação com falha não interrompem a sessão. Recursos em uma versão mais nova e não instalada aparecem apenas atrás do aviso de atualização. As seções **Ao atualizar** e **Notas para operadores** das notas, que contêm migrações e etapas de atualização, são mostradas apenas a administradores da implantação; uma versão sem nada mais não abre nenhuma caixa de diálogo para ninguém mais.

Os controles do chat lembram o modelo, o modo de permissão e as preferências de ferramentas de área de trabalho para esta conta e organização entre chats. As configurações de arquivos do projeto têm precedência. O consentimento para todo o computador pertence a uma conversa, ou a um agente quando esse agente trabalha no seu computador. Dispensas de aprovação ainda requerem a permissão atual e a política da organização. A configuração do agente (ou Nuvem para arquivos) é desativada quando o agente publicado não tem essa capacidade; nenhuma alternativa local é ativada automaticamente. Ferramentas locais podem ser desativadas clicando em sua opção selecionada.

Silenciar notificações tem um ícone de sino; o compositor não repete mais o selo de pasta/acesso local. Retratos de vários agentes se sobrepõem em tamanho total e se espalham ligeiramente ao passar o mouse na lista de chats expandida.

Rodapés de lista permanecem na parte inferior de seu painel, com um fundo sólido e espaçamento consistente. Tabelas administrativas paginadas rolam suas linhas independentemente enquanto mantêm os cabeçalhos de coluna e a paginação visíveis. Leituras vazias e com falha permanecem dentro da mesma área de rolagem.

O diretório de organizações da administração mostra a imagem enviada da organização, ou iniciais em sua cor escolhida quando nenhuma imagem está definida. O acesso à imagem é limitado a administradores da implantação; a rota comum de avatar da organização continua exigindo vínculo.

**Controles do chat → Ferramentas e arquivos** mostra ambas as conexões Claude Code e Codex quando um agente usa **Tarefa privada na nuvem com minha conta**, com logotipos e status de consentimento separados. Conecte ou gerencie qualquer uma sem sair do chat; todas as contas aparecem em **Configurações → Perfil**. Cada tarefa usa apenas a conta ativada da pessoa que a iniciou para seu harness selecionado. O harness padrão é uma escolha inicial, não um provedor exclusivo. Conectar não muda o modo de execução do agente; a codificação na área de trabalho ainda usa logins locais separados.

## Sua primeira tarefa { #your-first-task }

A configuração tem três escopos independentes, oferecidos em ordem: **implantação → organização → pessoal**. O progresso da implantação pertence a toda a instalação e requer acesso atual de administrador do aplicativo. O progresso da organização pertence à organização selecionada e requer `org:settings`; concluí-lo uma vez é visível para todos os administradores autorizados ali. O progresso pessoal permanece específico ao seu vínculo. Um administrador pode terminar a configuração da implantação antes de qualquer organização existir, depois criar ou escolher uma. Um escopo anterior inacabado tem prioridade, enquanto escopos concluídos permanecem disponíveis para revisão. Essas etapas orientam a configuração; elas não bloqueiam configurações, segurança, saída ou outros módulos.

Cada escopo armazena sua própria data/hora de conclusão e última tela visitada. Visitar uma tela nunca prova que as configurações foram salvas. Conclusões simultâneas preservam a primeira conclusão; visitas posteriores não podem reabri-la. Adiar pessoalmente não adia a configuração compartilhada para outros administradores. Atualizar introduz etapas inacabadas de implantação e organização mesmo para administradores existentes; conclusões e adiamentos pessoais existentes permanecem inalterados. Nenhum agente, chamada de provedor, convite ou configuração opcional é exigido apenas para registrar a conclusão.

Em uma nova organização, um novo chat começa no **AgenticOS** fornecido, a menos que você tenha favoritado outro padrão. Até ele ter um modelo de chat, o chat vazio ainda abre como um chat: a saudação, as aberturas sugeridas e o compositor. A primeira mensagem, incluindo uma abertura, recebe uma resposta de configuração com um cartão, salva no histórico do chat, sem executar o rascunho nem chamar um provedor de IA. Alguém que pode conectar um modelo (`connections:manage` e `agents:edit`) recebe três caminhos para um. Qualquer outra pessoa lê que um administrador o conecta para a equipe, com um link para enviar e-mail ao proprietário da organização. Rascunhos comuns e agentes arquivados permanecem indisponíveis para execução.

Uma primeira tarefa nunca cria um agente próprio. Preparar uma publica o AgenticOS fornecido no modelo de chat compartilhado escolhido, e precisa de `agents:edit` e `agents:publish`. Um modelo já definido em seu rascunho é mantido como escolha de alguém, um AgenticOS já publicado é usado como está, e um arquivado precisa ser restaurado em **Agentes** primeiro. A publicação executa as verificações usuais de modelo, orçamento e escopo. Rascunhos comuns e agentes inacessíveis não se tornam executáveis por meio da integração.

Fechar a oferta inicial pessoal a adia pelo intervalo efetivo de 1, 3 ou 7 dias deste vínculo, usando o horário do servidor. Ela pode retornar se a configuração estiver inacabada e os lembretes estiverem ativados. Sair do último turno da conversa pelo seu botão **Ir para o chat** registra a conclusão para este vínculo. Campos opcionais, convites, um modelo, um agente e uma execução de IA não são exigidos. Conclusão e uma tarefa bem-sucedida são estados separados.

Abra **Primeiros passos** a partir do painel, da oferta de primeiro uso ou da ajuda de uma página.
No computador, o aviso inicial do chat é uma sobreposição translúcida acima do console.
Ambas as colunas de navegação mantêm sua altura total. Ele oferece orientação de configuração a administradores
e um exemplo a membros, e pode ser descartado.
Um convite aceito para uma organização abre este mesmo início na organização
à qual você entrou. O registro tenta conectar você imediatamente; se essa sessão
falhar, o formulário de login mantém o destino e a conta já criada.

O início segue a autoridade e o trabalho existente da pessoa:

| Pessoa                                        | Início guiado                                                                                    |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Administrador do aplicativo                     | Uma conversa de configuração em três capítulos: a implantação, a organização e seu próprio início. |
| Administrador da organização                    | A mesma conversa a partir de seu capítulo de organização, sem perguntas de implantação.              |
| Conta de novo membro                            | Uma conversa curta: apenas as perguntas que a conta não respondeu, depois o chat.           |
| Conta existente entrando em outra organização | A mesma conversa nessa organização; um nome e idioma salvos não são pedidos novamente.      |

Quem configura a implantação ou uma organização, enquanto sua etapa está
inacabada, tem uma conversa com o AgenticOS que parece `/chat`, em
capítulos por papel. A barra referencia o capítulo e a pergunta, como
**Implantação · Cadastro**.

- **Implantação**, para um administrador do aplicativo. A primeira pergunta,
  a menos que ele tenha chegado já em uma organização de empresa, é para quem a
  implantação é: **Uma empresa** ou **Apenas eu**. Apenas eu pula o nome da empresa,
  cadastro, login em duas etapas, recém-chegados e a equipe, mantém a pessoa em
  seu próprio espaço e fecha o registro; o resumo pode transformá-la em uma
  empresa depois. O nome da empresa cria essa organização e
  muda para ela. Cadastro escolhe quem pode criar uma conta: apenas pessoas
  convidadas, qualquer pessoa que possa ter acesso ao endereço, ou ninguém novo. Login em duas etapas
  escolhe se todos precisam de uma segunda etapa; exigi-lo primeiro configura o
  do próprio administrador quando ainda não está ativado. Recém-chegados escolhe onde as pessoas
  que entram a partir de agora começam: na empresa, na empresa e em um espaço
  próprio, ou apenas em um espaço próprio. Sair do capítulo registra a
  etapa de implantação como concluída.
- **Organização**, onde um administrador da organização começa. IA oferece
  três caminhos para um modelo: **Minha assinatura**, **Chave de API** ou **Modelo local**; um
  modelo conectado ali avança a conversa. Ferramentas oferece o catálogo
  MCP. Equipe convida pessoas por e-mail ou com um link, para quem pode gerenciar
  membros. Cada um dos três pode ser pulado. Sair do capítulo registra a
  etapa de organização como concluída.
- **Você**. O idioma é perguntado primeiro, antes das perguntas da implantação, para que
  cada pergunta posterior esteja nele; ele define o idioma do console e das respostas.
  O nome é perguntado
  apenas quando a conta não tem nenhum. Seu papel, com o que você trabalha e quando você
  trabalha — o fuso horário, lido do navegador, e a semana usual, seus próprios
  dias e horários, ou horários que variam — preenchem o que **Configurações → Perfil**
  chama de *O que seus agentes sabem sobre você*; o papel e o trabalho podem ser
  pulados. Foco — usar agentes, construir agentes ou executar a plataforma — define a
  barra lateral, oferecida até onde suas permissões dão acesso. O último turno tem um
  botão, **Ir para o chat**, que abre um novo chat com o AgenticOS, ou
  com outro agente publicado que pode responder enquanto o AgenticOS ainda não pode.

Abrir o último turno registra qualquer etapa ainda aberta como concluída. Se a
etapa de implantação ainda estava aberta e qualquer pessoa podia se registrar, o registro
muda para apenas por convite. Se ainda não há agente e um modelo de chat compartilhado
existe, o AgenticOS é publicado, e o botão aguarda até ele ser; sem um
modelo, o turno diz isso, e o chat mostra os caminhos para conectar um. O orçamento e
a marca mantêm um padrão funcional e aguardam na lista **Terminar configuração** do painel.

**Primeiros passos** após a configuração ser concluída abre um resumo na aparência da conversa:
cada capítulo que a pessoa pode definir, com o que foi escolhido e **Alterar**
ao lado de cada resposta. Alterar faz aquela pergunta novamente e retorna ao
resumo. Sem modelo conectado, o resumo diz isso: como a resposta de IA a
alterar, para alguém que pode conectar um, e como aguardando um administrador
para qualquer outra pessoa. Os links da lista **Terminar configuração** ainda abrem o formulário completo de uma etapa.

**Terminar configuração** aparece no painel para quem tem `org:settings` quando o
início é concluído, fora de uma organização pessoal. Cada item — conectar IA,
convidar a equipe, decidir quem pode entrar, exigir verificação em duas etapas, o
orçamento e a marca — vincula a onde ele é definido, e conta como concluído quando sua
configuração está no lugar ou quando foi aberto. Quem pode entrar e a marca aparecem
apenas para um administrador do aplicativo. A lista pode ser ocultada; o que foi aberto e
ocultado é lembrado neste navegador.

O início de um membro é uma conversa mais curta na organização à qual ele entrou. Ela
pede um nome apenas quando a conta não tem nenhum, um idioma apenas quando a conta
nunca escolheu um, seu papel, trabalho e horário de trabalho apenas quando o perfil
ainda não os contém, e um foco apenas quando mais de um é oferecido. Quando nenhum
agente publicado pode responder a ele, ela diz isso: alguém que pode conectar um modelo
(`connections:manage`) é informado de que pode fazê-lo no chat, e qualquer outra pessoa de que um
administrador o conecta, com um link para enviar e-mail ao proprietário da organização.

O último turno tem um botão, **Ir para o chat**: ele abre um novo chat com o agente
que um administrador escolheu para os membros, ou o AgenticOS. Sua linha na barra lateral desaparece quando o membro
enviou uma mensagem em um chat nessa organização.

Um companheiro AgenticOS roteirizado explica cada decisão. Essas são mensagens de interface,
não respostas de modelo, e não fazem chamadas de IA. A identidade pessoal e o contexto de trabalho
seguem a conta entre organizações. Detalhes opcionais podem ser pulados. Um
salvamento bem-sucedido avança; um salvamento com falha é respondido no lugar e mantém a
pergunta atual.

A configuração da implantação pergunta sobre registro, o destino de contas futuras e
um anúncio opcional com uma pré-visualização. Ela envia apenas campos editados. **Manter configurações atuais**
descarta o rascunho desta pergunta sem gravá-lo. Escolher uma empresa
mantém o papel padrão configurado e não move contas existentes. Marca do aplicativo,
voz, credenciais de push móvel e manutenção são cartões opcionais vinculando à
seção apropriada do administrador em uma nova aba. O passo a passo nunca ativa
manutenção nem envia credenciais automaticamente.

A configuração da organização oferece predefinições de orçamento e um controle deslizante. Um
teto decimal existente é preservado. Sem limite é uma opção explícita; zero avisa que
execuções podem ser bloqueadas. Isso é um teto para uso rastreado, não uma assinatura ou
crédito pré-pago. Aprovações avançadas, assistentes e configurações de voz permanecem recolhidos
e mantêm suas permissões e ações de salvamento usuais.

A URL mantém a etapa atual, a pergunta de configuração e a organização para recarregar, e
a conversa do membro mantém sua lista de perguntas ali também. Ela não preserva
edições de campos não salvas, concede acesso nem marca conclusão. Uma organização alterada ou
autoridade revogada não pode restaurar uma etapa privilegiada. Terminar a etapa pessoal registra
a conclusão do vínculo mesmo quando campos opcionais e a configuração de IA foram pulados.

A conclusão legada da conta se aplica a vínculos ingressados até essa data/hora. Um vínculo posterior
começa separadamente. Chats pessoais existentes e passos a passo concluídos
continuam a suprimir reinícios pessoais automáticos; agentes publicados disponíveis também ocultam ofertas comuns de
início. Links de entrada de registro e convite aceito dão a um membro sem
atividade pessoal ou conclusão uma mensagem de boas-vindas mesmo em um workspace que já tem agentes.
Chats mais antigos e com falha contam como atividade sem afirmar uma execução bem-sucedida. Primeiros passos explícito
e passos a passo retomados permanecem disponíveis. O login comum abre o chat
ou o link profundo solicitado.

O nome do workspace atualiza uma pré-visualização rotulada antes da criação. Organizações existentes
usam seu logotipo enviado ou avatar de fallback configurado. Cartões adjacentes no computador compartilham
uma altura. Transições de etapa e destaques transitórios de campo respeitam as preferências de Movimento. Os membros escolhem um
exemplo gravado em uma visualização dividida com abas separadas de resposta e fonte. Alternar
exemplos mantém a pré-visualização na página. A configuração de IA abre uma caixa de diálogo descartável com
suporte a Escape e restauração de foco; nenhuma seleção de exemplo chama um modelo.

Escolha uma nota de reunião fictícia, uma pergunta de política ou uma comparação de ofertas.
Revise ou edite o texto antes de **Executar esta tarefa**. A execução usa o modelo do agente selecionado
e os limites normais de gasto, e pode incorrer em cobranças do provedor. Nenhuma
tela, microfone, sandbox ou conta externa é exigida por esses exemplos de texto.

A pré-visualização do exemplo permanece disponível sem um agente. Ela não faz
nenhuma chamada de modelo, não processa suas edições e não conta como uma execução bem-sucedida. Um construtor permitido pode preparar o AgenticOS fornecido em um modelo de chat compartilhado deliberadamente
selecionado, como descrito acima; nenhum assistente ou orçamento separado é
criado. Membros sem esses direitos veem o contato do proprietário.

Sua escolha de exemplo e descarte são armazenados por vínculo e seguem você para
outro dispositivo. O início também vincula ao seu chat web pessoal concluído mais recente.
Uma execução concluída é evidência de execução, não uma avaliação de sua utilidade. Visitas guiadas
são ajuda opcional; fechar uma não cria uma execução bem-sucedida. Integrações,
arquivos, construção de agentes, convites à equipe e rotinas são próximos passos opcionais.

Gerentes de membros podem verificar se um colega existente e eles podem executar um agente publicado comum. A pré-visualização retorna apenas essa resposta, nunca nomes privados de agentes, e não faz nenhuma chamada de modelo. Ela não certifica a disponibilidade do provedor. Convites à equipe a partir de um endereço de loopback são bloqueados neste início; use um endereço de servidor acessível pelo destinatário.

Turnos de chat concluídos mantêm o texto entregue antes de um agente fazer uma pergunta visível ao lado da resposta final, inclusive após a pergunta ser recusada ou a execução ser retomada. Resultados de ferramentas e raciocínio permanecem no histórico de trabalho expansível. Isso se aplica a conversas armazenadas e visualizações de chat compartilhado; não infere respostas a partir do tamanho do texto.

O histórico de execuções distingue a pessoa que pergunta do publicador cuja autoridade admite uma solicitação externa. Um remetente de canal não vinculado aparece como sua conta de chat, explicitamente não verificada, no computador e em celulares; uma solicitação anônima não tem identidade de membro inventada. **Pedido por** é visível por padrão. A API de execuções mantém `user_id` para seu contexto de autoridade e expõe `initiated_by_publisher_fallback` e `asked_in_chat` para atribuição verdadeira. Esta apresentação não vincula contas nem concede acesso às conexões pessoais de um publicador.

O seletor de período fica ao lado das abas de visualização do painel. Visuais recentes preferem miniaturas salvas; quando uma miniatura está indisponível, um desenho é reconstruído para seu proprietário e renderizado no quadro visual isolado conforme seu bloco se aproxima da área visível. Esse fallback não requer um navegador do servidor.

A busca é o botão de lupa ao lado do controle de recolher a barra lateral; o atalho de teclado permanece disponível. No computador, o workspace principal tem um quadro arredondado ao lado da barra lateral. Galerias colocam cartões de recursos diretamente na página.

O painel coloca dicas Descobrir após seus dados. O resumo usa linhas com ações ao lado do texto quando o espaço permite. Explicações de widgets vazios se expandem a partir de seu resumo; falhas e controles de nova tentativa permanecem visíveis.

O construtor de agentes mantém Testar, Abrir no chat e Publicar em destaque; Abrir no chat e continuar sua conversa aparecem quando o agente é publicado. Mais ações contém compartilhamento, o mapa visual, continuar sua conversa e exportação. Atividade combina período, filtros, seleção de colunas e exportação em uma barra de ferramentas. As colunas podem mostrar o autor, a superfície, o modelo e a contagem de tokens; custo, duração e horário de início permanecem na tabela principal.

No computador, as abas rotulam cada destino. Em celulares, o menu de seção descreve cada destino antes de você abri-lo. Seções de configurações são cartões emoldurados, enquanto ações destrutivas mantêm seu quadro de aviso. No chat, o contexto do projeto aparece acima do compositor e o uso está disponível dentro dos Controles do chat. A navegação de página preserva o layout compartilhado sem esmaecer seu conteúdo.

Grupos da barra lateral se expandem e recolhem suavemente, assim como os grupos da lista de chats e sua seção Agentes. Recolher ou abrir a navegação ou a lista de chats a desliza para sua nova largura, e o painel de arquivos, navegador ou computador de um chat desliza quando abre. Destinos ocultos não podem receber foco, e recolher a barra lateral mantém o destino atual visível. O movimento segue suas configurações de Aparência; movimento reduzido mantém esses controles estáticos.

Em **Configurações → Perfil → Aparência**, escolha **Tons**. **Suave** é o padrão nos modos claro e escuro. As outras opções são **Profundo**, **Contraste** e **Clássico**. Escolha **Clássico** para restaurar as cores originais. No estilo **Padrão**, os tons também mudam o fundo, a barra lateral e os painéis. Outros estilos mantêm suas próprias superfícies. Você pode mudar os tons a partir de **Aparência** no menu da conta. Seu navegador ou aplicativo lembra sua escolha neste dispositivo.

Escolha **Fonte da resposta** no menu da conta em **Aparência** ou em **Configurações → Perfil → Aparência**. As respostas do agente, incluindo etapas e tabelas, usam **Inter** por padrão. Mude para **Serif** ou **Mono** para ver a alteração no chat aberto. O navegador lembra sua escolha neste dispositivo. Blocos de código e relatórios mantêm suas próprias fontes.

**API e MCP** abre em **Clientes MCP**; **Chaves de API** é sua segunda aba, e `?access=api` vincula diretamente a ela. A configuração móvel é vinculada a partir de **Conta e segurança**. Em **Admin → Usuários**, abra um usuário para revisar organizações, sessões e conversas recentes em **Visão geral**. **Ações da conta** contém redefinição de senha e alterações de acesso, com suas consequências ao lado de cada ação. Perfil é uma coluna de cartões — identidade, contexto do agente, aparência, página inicial do chat, contas de chat e codificação e chaves pessoais de modelo — cujos formulários compartilham uma barra de salvamento. Esquecer o que os agentes lembram sobre você fica sob exclusão de conta em **Conta e segurança**. Workspaces de lista se esticam até a altura disponível. Organizações e Grupos são acessados por meio de **Gerenciar organizações** no alternador de workspace em vez de duplicados na barra lateral. Estados vazios de página, lista e tabela compartilham a mesma ilustração decorativa. Diretório aguarda permissões e dados da lista antes de apresentar sua única ação de criação de estado vazio.

Configurações pessoais não têm aba Assistente separada. Dicas de página ficam em **Conta**; a URL antiga `/settings/assistant` redireciona para lá. **Preferências da Caixa de entrada** contém o toggle pessoal de entrega de sugestões noturnas, enquanto o histórico e a restauração de sugestões permanecem na Caixa de entrada. Modelos da organização, orçamentos, manutenção da memória e Voz permanecem em **IA e serviços**. Rótulos de formulário compartilham uma altura mínima de linha, incluindo ajuda em linha; entradas e seleções padrão usam a mesma altura, com alvos de toque maiores em ponteiros grossos. Filtros compactos de tabela mantêm seu próprio tamanho. A configuração MCP é dona de seu quadro em vez de ser envolvida em um segundo contêiner com borda.

O seletor de modelo aplica seleções diretamente sem uma notificação de sucesso. Use **Voltar ao modelo próprio do agente** para limpar o override da conversa. Na conversa de configuração, **Minha assinatura** lista cada serviço como um bloco com uma ação direta **Conectar**; a conversa do membro não tem etapa de assinatura. **Configurações → Assinaturas** lista uma linha por conta, com busca, paginação e janelas de uso relatadas pelo provedor; limites desconhecidos permanecem explicitamente indisponíveis.

As etapas de implantação e organização têm três layouts, comparados em `/onboarding?variant=conversation`, `?variant=studio` e `?variant=launchpad`. Eles compartilham os mesmos formulários, permissões e salvamentos: uma coluna conversacional, um estúdio com uma jornada lateral e um launchpad amplo. A primeira execução do administrador e o início do membro são conversas independentemente do que o parâmetro diz. O toggle de design mantém a etapa atual e os rascunhos de formulário montados. Mensagens roteirizadas do guia se revelam progressivamente, com uma mensagem acessível completa e visualização estática de movimento reduzido.

A conversa de configuração e esses layouts conectam um modelo por meio do catálogo normal de provedores, chaves existentes do Cofre e formulários de conexão em linha, seguidos pelo catálogo MCP existente com escopos de conta pessoal e compartilhada. Membros sem permissão para gerenciar conexões usam o modelo publicado com o agente. Um iniciador independente de modelo ainda pode usar o modelo salvo da pessoa. Conectar MCP não vincula suas ferramentas a todos os agentes.

Em **IA e serviços → Configuração de membros**, administradores da organização podem ocultar **Modelos** e **Primeira tarefa** para membros convidados e selecionar um agente compartilhado publicado para abrir quando eles terminarem. Os membros o veem quando têm acesso. O fluxo do membro já pula a configuração de ferramentas. Com **Modelos** oculto, o modelo de chat padrão selecionado é usado para o iniciador AgenticOS quando ele não tem modelo publicado.

Administradores podem continuar para a configuração da equipe e da implantação ou ir direto ao AgenticOS, e ao Architect onde a organização o ativou. Abrir qualquer um dos agentes não envia nenhuma solicitação de IA; agentes indisponíveis mantêm sua orientação de configuração.

Studio é o layout padrão para essas etapas — aberto a partir de um item **Terminar configuração** ou por um administrador da organização — e os outros layouts permanecem disponíveis por meio de seus parâmetros de pré-visualização. Studio usa uma coluna de formulário e um trilho de jornada compacto, sem painéis decorativos repetidos de personagem. A aparência pessoal usa um carrossel deslizável das cores reais do avatar da conta: navegar não salva uma escolha; selecionar uma usa o salvamento existente da conta. O movimento respeita as preferências do aplicativo e do sistema operacional.

Studio mantém seu título e ações inferiores no lugar enquanto a etapa atual se move entre eles. A galeria de avatares encaixa em uma pré-visualização centrada quando arrastada ou navegada com as teclas de seta; selecionar uma pré-visualização a salva. Movimento reduzido remove a mola e o movimento de etapa. Configuração inacabada é oferecida apenas na barra lateral, sem um segundo banner em todo o workspace.

Novas contas abrem `/onboarding` após registro com senha ou seu primeiro login OAuth ou de diretório, incluindo registro a partir de um convite. Convites endereçados podem ser revisados e aceitos aqui. Entrar permanece uma escolha explícita. O idioma é salvo na conta e fornecido aos agentes por meio de `{{language}}` e do resumo da pessoa. Ele é um fallback de idioma de resposta, não uma exigência de usar o idioma da interface para cada mensagem.

**Chave de API** apresenta um provedor hospedado primeiro, depois sua conexão e modelo; **Modelo local** oferece Ollama ou um proxy LiteLLM em sua rede. Ferramentas começam com serviços sugeridos; **Explorar todos os serviços** abre o catálogo MCP completo.

Quando um agente faz uma pergunta, seu cartão e o compositor normal permanecem visíveis juntos. O compositor mantém seu rascunho e anexos; novas mensagens aguardam na fila enquanto você responde por meio do cartão. Parar uma resposta pausa mensagens enfileiradas até você retomar explicitamente a fila. A conclusão natural continua a fila normalmente.

## Lista plana de chats recentes { #flat-recent-chat-list }

O cabeçalho Chats oferece **Mais recentes primeiro (lista plana)**. Ele combina chats de projeto e comuns em uma lista ordenada pela última atividade, sem títulos de projeto, não lidos ou favoritos. Favoritos mantêm suas estrelas, mas não são fixados acima de atividade mais nova. A paginação usa esta ordem no servidor, para que favoritos antigos não possam deslocar chats recentes da primeira página. Filtros existentes de agente, arquivo e API ainda se aplicam. A escolha é salva neste navegador separadamente para cada usuário conectado; **Agrupar chats por projeto** restaura a visualização agrupada padrão.

## Navegador e área de trabalho ao vivo { #live-environments }

A barra de ferramentas do Navegador usa um ícone de controle de entrada com uma dica de ferramenta e estado pressionado. A visualização passiva não tem rótulo de status visível. Links compactos de páginas visitadas se agrupam na borda esquerda, e o compositor mantém Workspace ao lado do agente em vez de espalhar esses controles pela linha.

Em seu próprio chat privado, **Workspace** abre o último painel disponível com um clique. Sem uma seleção anterior, ele abre um Navegador ou Área de trabalho ao vivo, caso contrário Arquivos. Navegador e Área de trabalho estão disponíveis quando o agente publicado selecionado ativa essa capacidade e você pode executá-lo. Um chat de projeto vazio pode primeiro ser criado sem enviar uma mensagem nem iniciar um modelo. Abrir o painel nunca provisiona um ambiente; **Abrir ambiente** inicia um explicitamente. Fluxos de dispositivo local emparelhado mantêm seus controles existentes.

O Navegador também tem uma linha de páginas abertas reais, separada das visualizações do Workspace. Selecione uma página para manter seu formulário e estado JavaScript existentes. A lista contém apenas alvos registrados ao vivo pertencentes a esta conversa, com no máximo oito entradas; links históricos e contextos de navegador estrangeiros nunca se tornam abas. Os metadados da página são atualizados no fluxo existente, em até cinco segundos. Alternar uma página ociosa não requer Assumir; o controle do agente ou a concessão de entrada de outra pessoa impede a seleção. A tela aguarda um quadro novo da página selecionada antes de mostrar pixels ou aceitar entrada.

O trilho mantém as visualizações disponíveis juntas ao lado da tela ao vivo. Abra **Opções do ambiente** para a política de vida útil, **Verificar disponibilidade** e **Encerrar ambiente**. Encerrar pede confirmação. Abrir e verificar relatam progresso ou uma recusa controlada. Um painel oculto preserva sua visualização montada e endereço de rascunho. Alternar entre Navegador, Área de trabalho e Arquivos mantém um fluxo já aberto e seus pixels; não apaga a pré-visualização nem realiza outro handshake.

Alternar painéis devolve qualquer controle humano de entrada enquanto mantém a visualização passiva. Fechar todo o Workspace desconecta seus fluxos. Mudar conta, organização, conversa, agente, alvo de execução ou ambiente também desanexa a visualização antiga. Uma reconexão genuína oculta pixels em cache até a prontidão nova chegar. Essas mudanças de visualizador não mudam a política de inatividade do ambiente.

Um ambiente com vida útil da execução fecha após uma execução do agente que realmente o usa; um turno não relacionado não fecha um ambiente aberto manualmente não usado.

No modo conversa, o próximo turno elegível de chat web privado adota o mesmo alvo de navegador ao vivo ou referência de provedor de área de trabalho, incluindo formulários de navegador não salvos e estado JavaScript. Isso não é um novo navegador populado com URLs ou cookies copiados. Se o recurso original expirar ou seu proprietário for perdido, o painel relata expiração em vez de prometer restaurá-lo. Apenas um controlador físico de GUI detém o controle por vez; o controle do agente bloqueia entrada manual até ser liberado. O alvo de execução selecionado de agente/projeto é aplicado às leituras, à criação, ao Encerrar e à transmissão, para que uma seleção alterada nunca apresente um ambiente antigo como o novo alvo.

Veja [vidas úteis de sessão](sandbox.md#conversation-environments) para configuração e comportamento de falha.

Contextos de navegador são isolados por proprietário e conversa. Uma área de trabalho segue seu workspace ou escopo de projeto configurado: um executor com escopo de agente ou compartilhado de outra forma tem uma GUI física compartilhada. A concessão do controlador serializa o controle; ela não torna essa área de trabalho compartilhada privada. Um menu apenas do proprietário protege quem pode anexar a visualização deste chat, não o conteúdo da tela de um executor deliberadamente compartilhado.

Delegados mantêm suas próprias visualizações de atividade de navegador e área de trabalho. Um delegado usando a mesma área de trabalho remota precisa adquirir o controle do controlador físico antes de iniciar ou dirigir essa tela; outro controlador ativo impede a inicialização. Um navegador independente de delegado nunca é substituído pelo ambiente salvo do agente principal.

## Chat estreito e controles de página { #narrow-chat-controls }

No chat principal, o chip do agente escolhe o agente. O botão **Modelo** ao lado do escudo informa o modelo e abre a biblioteca de modelos; em um chat estreito, ele mostra apenas o logotipo do modelo. Um anel ao redor de Enviar se preenche com o uso de contexto da conversa e fica âmbar ou vermelho perto de um limite.

**Controles do chat** (⋯) começa com as próprias ações da conversa aberta (compartilhar, renomear, favoritar, arquivar, excluir), depois ferramentas locais, notificações e uma linha fechada **Uso** que mostra a parcela de contexto e o custo da conversa, abrindo para todas as leituras. Em celulares, ele flutua acima da transcrição ao lado de Arquivos, para que nenhum deles precise da lista de conversas. O compositor mantém anexos, agente, modo de permissão e Enviar em uma linha. A biblioteca de modelos coloca seu seletor de provedor acima da lista de modelos em celulares, deixando toda a largura para nomes de modelos.

Em celulares, o menu do chat abre com Workspace, Compartilhar e Status quando disponíveis. Abra **Mais ações** para Renomear, Favoritar, Arquivar e Excluir, **Configurações** para ferramentas, conexões, notificações e aprovações lembradas, ou **Uso** para contexto e custo.

Em celulares, layouts e personalização do painel vão para **Mais ações da página**. A busca em tabelas compartilha uma linha com botões compactos de filtro, ordenação e configurações de visualização; **Agrupar por** fica dentro das configurações de visualização. A integração mantém rótulos curtos de ação em dispositivos móveis, com seus nomes acessíveis completos. Caixas de diálogo de acompanhamento de projeto deixam espaço ao redor de campos focados para que seus contornos de foco permaneçam visíveis.
