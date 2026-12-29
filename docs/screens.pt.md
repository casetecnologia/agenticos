---
source_sha: "e11d6e8c4bbd"
---

# Todas as telas do console { #every-screen-in-the-console }

Capturas de tela atuais da demonstração Northwind Labs, feitas em 2 de novembro de 2026 com o AgenticOS 1.35.3. Os dados da empresa, os números de vendas, as entregas e os equipamentos são fictícios. Os Visuals preparados estão identificados; nenhuma conexão ao vivo com CRM, ERP ou máquina está implícita. As telas preservam toda a área visível da aplicação.

## Onde você chega { #where-you-land }

### Dashboard { #dashboard }

A sua própria visão, a visão organizável da organização, a de um grupo e — para um administrador da implantação — a de toda a implantação, escolhida no topo. Execuções (runs), gasto, saúde dos serviços e qualidade das respostas; cada cartão é condicionado à permissão de que os seus próprios dados precisam, de modo que um cartão cuja leitura principal você não pode fazer é um cartão que não lhe é oferecido.

![Dashboard](assets/screens/light/dashboard.webp?v=20261102-industrial#only-light)
![Dashboard](assets/screens/dark/dashboard.webp?v=20261102-industrial#only-dark)

### Chat { #chat }

Uma revisão de vendas preparada com o Revenue Pulse renderizado pelos Visuals. Receita, metas e contribuição da equipe mudam com os filtros de região e período. A conversa e o conjunto de dados (dataset) são exemplos semeados, não evidência de um modelo gerando o dashboard.

![Chat](assets/screens/light/chat.webp?v=20261102-industrial#only-light)
![Chat](assets/screens/dark/chat.webp?v=20261102-industrial#only-dark)

## Construindo um agente { #building-an-agent }

### Agentes { #agents }

O catálogo. Todo agente carrega a versão que está no ar, quem pode acessá-lo e se um rascunho está aguardando. Um agente é configuração, não código — e é por isso que esta lista é editável por quem conhece a resposta.

![Agentes](assets/screens/light/agents.webp?v=20261102-industrial#only-light)
![Agentes](assets/screens/dark/agents.webp?v=20261102-industrial#only-dark)

### Modelos de agente { #agent-templates }

Modelos por setor, sobre o catálogo. Instalar um cria um rascunho que você conclui e publica; nada é executado até você fazer isso.

![Modelos de agente](assets/screens/light/agent-templates.webp?v=20261102-industrial#only-light)
![Modelos de agente](assets/screens/dark/agent-templates.webp?v=20261102-industrial#only-dark)

### Skills (habilidades) { #skills }

Know-how escrito uma vez e compartilhado por todo agente vinculado a ele — como os reembolsos são tratados, qual é o estilo da casa. Edite aqui e cada agente vinculado a ele estará atualizado na sua próxima execução.

![Skills](assets/screens/light/skills.webp?v=20261102-industrial#only-light)
![Skills](assets/screens/dark/skills.webp?v=20261102-industrial#only-dark)

### Galeria de skills { #skill-gallery }

Skills por setor. Instalar copia uma para a sua organização, onde você pode editá-la — uma cópia, para que a origem não possa mudar o que os seus agentes dizem.

![Galeria de skills](assets/screens/light/skill-gallery.webp?v=20261102-industrial#only-light)
![Galeria de skills](assets/screens/dark/skill-gallery.webp?v=20261102-industrial#only-dark)

### Uma skill { #one-skill }

Aberta para edição, com a sua categoria. O nome ao qual o modelo se refere é fixado na criação e não pode mudar; todo o resto aqui pode.

![Uma skill](assets/screens/light/skill-detail.webp?v=20261102-industrial#only-light)
![Uma skill](assets/screens/dark/skill-detail.webp?v=20261102-industrial#only-dark)

### Contexto { #context }

Contexto permanente do qual todo agente pode se valer — um glossário, uma política, uma voz de marca. Injetado no prompt ou lido sob demanda, e atualizado no momento em que você o edita.

![Contexto](assets/screens/light/context.webp?v=20261102-industrial#only-light)
![Contexto](assets/screens/dark/context.webp?v=20261102-industrial#only-dark)

## Dentro de um agente { #inside-one-agent }

O Builder (construtor), aba por aba.

### Build { #build }

Instruções, modelo e endpoint. O comportamento vive aqui, e não em código, em Markdown que o modelo lê em busca de estrutura — e o cabeçalho carrega `published` ao lado de `Draft differs from agent v40`, que é exatamente o ponto: editar não publica.

![Build](assets/screens/light/agent-builder.webp?v=20261102-industrial#only-light)
![Build](assets/screens/dark/agent-builder.webp?v=20261102-industrial#only-dark)

### Caixa de ferramentas { #toolbox }

Cada capacidade (capability) como um toggle — busca de conhecimento, um navegador, Python em uma sandbox, gráficos, delegação — e a trava de aprovação por ferramenta ao lado de cada uma. A configuração só tem acesso ao que o código registrou.

![Caixa de ferramentas](assets/screens/light/agent-toolbox.webp?v=20261102-industrial#only-light)
![Caixa de ferramentas](assets/screens/dark/agent-toolbox.webp?v=20261102-industrial#only-dark)

### Servidores MCP { #mcp-servers }

A quais conexões este agente pode ter acesso, e quais das ferramentas delas. A lista da organização continua a limitá-lo; um agente pode estreitar dentro disso e não pode ir além.

![Servidores MCP](assets/screens/light/agent-mcp.webp?v=20261102-industrial#only-light)
![Servidores MCP](assets/screens/dark/agent-mcp.webp?v=20261102-industrial#only-dark)

### Limites { #limits }

Um teto mensal e um limite de passos. O teto é verificado antes de cada requisição ao modelo, e o limite de passos captura o outro descontrole — um laço de ferramentas barato por chamada e que nunca termina.

![Limites](assets/screens/light/agent-limits.webp?v=20261102-industrial#only-light)
![Limites](assets/screens/dark/agent-limits.webp?v=20261102-industrial#only-dark)

### Disponibilidade { #availability }

Onde este agente responde: o dashboard e a API sempre, mais qualquer bot de chat vinculado aqui. Um agente só pode ser mencionado por `@handle` nos bots aos quais está vinculado.

![Disponibilidade](assets/screens/light/agent-availability.webp?v=20261102-industrial#only-light)
![Disponibilidade](assets/screens/dark/agent-availability.webp?v=20261102-industrial#only-dark)

### Routines (rotinas), no agente { #routines-on-the-agent }

O que ele faz sem ninguém digitando, nesta mesma aba — um agendamento que pode ser pausado, ou um gatilho de evento.

![Routines, no agente](assets/screens/light/agent-routines.webp?v=20261102-industrial#only-light)
![Routines, no agente](assets/screens/dark/agent-routines.webp?v=20261102-industrial#only-dark)

### Histórico { #history }

Todas as versões que este agente já teve. A que estava no ar em março continua legível, e é isso que faz de um rollback uma escolha, e não um projeto de arqueologia.

![Histórico](assets/screens/light/agent-history.webp?v=20261102-industrial#only-light)
![Histórico](assets/screens/dark/agent-history.webp?v=20261102-industrial#only-dark)

### Mapa visual { #visual-map }

O mesmo agente como um grafo: o que chega até ele e aquilo que ele procura alcançar. Uma caixa tracejada é algo ao qual nada está ligado — um orçamento sem teto próprio aparece como uma lacuna, e não como um padrão.

![Mapa visual](assets/screens/light/agent-map.webp?v=20261102-industrial#only-light)
![Mapa visual](assets/screens/dark/agent-map.webp?v=20261102-industrial#only-dark)

## Fluxos de trabalho (workflows) e tabelas { #workflows-and-tables }

### Fluxos de trabalho { #workflows }

O catálogo de automações, um cartão para cada uma: o seu status, quem pode acessá-la, se uma versão está no ar e quando foi editada pela última vez, com as suas execuções, o editor e uma cópia a um clique de distância.

![Fluxos de trabalho](assets/screens/light/workflows.webp?v=20261102-industrial#only-light)
![Fluxos de trabalho](assets/screens/dark/workflows.webp?v=20261102-industrial#only-dark)

### O editor de fluxo de trabalho { #the-workflow-editor }

A tela tem toda a largura: o grafo como cartões que dizem o que cada passo está configurado para fazer ou a qual grupo pertence, as configurações de um passo em uma caixa de diálogo sobre ela, e cada passo a adicionar a um clique — ou um clique com o botão direito — de distância. Um laço mostra quantos passos o seu corpo contém.

![Editor de fluxo de trabalho](assets/screens/light/workflow-editor.webp?v=20261102-industrial#only-light)
![Editor de fluxo de trabalho](assets/screens/dark/workflow-editor.webp?v=20261102-industrial#only-dark)

### O corpo de um laço { #a-loops-body }

Dentro de um laço: a empresa atual, o mapeamento que molda o seu registro e o passo que coleta o resultado. Este exemplo local processa três nomes de empresas fictícios sem credenciais externas.

![Corpo do laço do fluxo de trabalho](assets/screens/light/workflow-loop-body.webp?v=20261102-industrial#only-light)
![Corpo do laço do fluxo de trabalho](assets/screens/dark/workflow-loop-body.webp?v=20261102-industrial#only-dark)

### Execuções { #runs }

Todas as execuções de um fluxo de trabalho, da mais nova para a mais antiga: se executou o rascunho ou a versão publicada, o que a iniciou, quando, por quanto tempo e a que custo. **Iniciar uma execução** testa o rascunho com uma entrada sua.

![Execuções do fluxo de trabalho](assets/screens/light/workflow-runs.webp?v=20261102-industrial#only-light)
![Execuções do fluxo de trabalho](assets/screens/dark/workflow-runs.webp?v=20261102-industrial#only-dark)

### Uma execução { #a-run }

Uma execução, como aconteceu: o grafo que ela executou com cada etapa marcada pelo que fez, a saída com que respondeu e cada passo que deu, iteração por iteração.

![Execução do fluxo de trabalho](assets/screens/light/workflow-run.webp?v=20261102-industrial#only-light)
![Execução do fluxo de trabalho](assets/screens/dark/workflow-run.webp?v=20261102-industrial#only-dark)

### Tabelas { #tables }

O pipeline de receita fictício em Kanban: uma oportunidade por cartão, agrupada por estágio. Agentes e fluxos de trabalho podem trabalhar nos mesmos registros tipados; o quadro é a captura de tela principal aqui.

![Tabelas](assets/screens/light/table-kanban.webp?v=20261102-industrial#only-light)
![Tabelas](assets/screens/dark/table-kanban.webp?v=20261102-industrial#only-dark)

## Conhecimento { #knowledge }

### Bases de conhecimento { #knowledge-bases }

Coleções. Agrupe documentos relacionados em uma, depois escolha no chat quais coleções um agente pode pesquisar.

![Bases de conhecimento](assets/screens/light/knowledge-bases.webp?v=20261102-industrial#only-light)
![Bases de conhecimento](assets/screens/dark/knowledge-bases.webp?v=20261102-industrial#only-dark)

### Uma coleção { #a-collection }

Os seus documentos, as suas contagens de trechos e qualquer coisa que tenha falhado na ingestão, com o motivo. Os limites dos trechos são aquilo contra o que uma busca corresponde, de modo que um documento reenviado após uma mudança de configurações é dividido em trechos novamente.

![Uma coleção](assets/screens/light/knowledge-collection.webp?v=20261102-industrial#only-light)
![Uma coleção](assets/screens/dark/knowledge-collection.webp?v=20261102-industrial#only-dark)

### Análise sintática, por envio { #parsing-per-upload }

A escolha que ninguém mais expõe: **PyMuPDF**, **LiteParse** ou **LlamaParse**, a estratégia de divisão em trechos, o tamanho do trecho e a sobreposição, o OCR e o seu idioma. Definida na coleção e substituível no próximo arquivo que você adicionar — porque uma tabela de preços digitalizada e um runbook em Markdown não querem o mesmo analisador, e o errado é a diferença entre uma resposta e uma recusa.

![Análise sintática, por envio](assets/screens/light/kb-parse-options.webp?v=20261102-industrial#only-light)
![Análise sintática, por envio](assets/screens/dark/kb-parse-options.webp?v=20261102-industrial#only-dark)

## Testando e melhorando um agente { #testing-and-improving-an-agent }

Estas telas vêm de uma segunda organização de demonstração, Demo, e do seu agente Refund desk: perguntas de reembolso e entrega de uma loja Acme, avaliadas por verificações e um juiz avaliador. As perguntas são inventadas; as respostas, as notas e as sessões do Improve são execuções reais.

### Conjuntos de dados { #datasets }

As perguntas de teste contra as quais os seus agentes são verificados. Cada mudança nos casos de um conjunto de dados cria uma nova versão, de modo que duas execuções de avaliação são comparadas nas mesmas perguntas ou não são comparadas de forma alguma.

![Conjuntos de dados](assets/screens/light/datasets.webp#only-light)
![Conjuntos de dados](assets/screens/dark/datasets.webp#only-dark)

### Os casos de um conjunto de dados { #a-datasets-cases }

Cada pergunta com a sua origem, quantas verificações carrega e se o Improve a usa para escrever mudanças ou a mantém no holdout (conjunto reservado) para verificar o resultado.

![Os casos de um conjunto de dados](assets/screens/light/dataset-cases.webp#only-light)
![Os casos de um conjunto de dados](assets/screens/dark/dataset-cases.webp#only-dark)

### Avaliação { #grading }

O que faz uma resposta passar: as verificações que todo caso recebe, qual juiz avaliador a avalia, segundo quais critérios e a partir de qual nota. As verificações não custam nada; cada nota do juiz avaliador é uma execução em um modelo.

![Avaliação](assets/screens/light/dataset-grading.webp#only-light)
![Avaliação](assets/screens/dark/dataset-grading.webp#only-dark)

### As avaliações de um conjunto de dados { #a-datasets-evals }

Todas as execuções contra este conjunto de dados como uma linha de taxa de aprovação por agente, cada ponto colorido conforme tenha corrigido ou quebrado casos, e as execuções listadas abaixo dela.

![As avaliações de um conjunto de dados](assets/screens/light/dataset-evals.webp#only-light)
![As avaliações de um conjunto de dados](assets/screens/dark/dataset-evals.webp#only-dark)

### Uma execução de avaliação { #one-eval-run }

O veredito primeiro, em uma frase, depois a taxa de aprovação antes e depois, quanto custou em relação à sua estimativa e os casos que mudaram. Uma resposta que saiu diferente quando perguntada de novo não é contada como uma mudança.

![Uma execução de avaliação](assets/screens/light/eval-run.webp#only-light)
![Uma execução de avaliação](assets/screens/dark/eval-run.webp#only-dark)

### As avaliações de um agente { #an-agents-evals }

A mesma tendência pelo lado do agente: cada conjunto de dados contra o qual ele foi executado, uma linha para cada um, com Executar avaliações ao lado.

![As avaliações de um agente](assets/screens/light/agent-evals.webp#only-light)
![As avaliações de um agente](assets/screens/dark/agent-evals.webp#only-dark)

### Improve { #improve }

Onde uma melhoria começa: as respostas que as pessoas avaliaram negativamente, as respostas de teste que falham, como as perguntas de teste se dividem entre escrever mudanças e verificá-las, e quanto custa o primeiro passo. Cada passo posterior tem o preço antes de você pressioná-lo.

![Improve](assets/screens/light/improve-start.webp#only-light)
![Improve](assets/screens/dark/improve-start.webp#only-dark)

### Improve · Entender { #improve-understand }

O que deu errado, separado entre o que o agente pode corrigir e o que falta na base de conhecimento, um cartão por pergunta com as notas em palavras. A sessão para aqui para você olhar.

![Improve · Entender](assets/screens/light/improve-understand.webp#only-light)
![Improve · Entender](assets/screens/dark/improve-understand.webp#only-dark)

### Improve · Mudanças { #improve-changes }

As mudanças que o auxiliar escreveu, como um diff do próprio texto do agente, com o porquê e no que cada uma se baseia. Você pode reformular uma antes de ela ser verificada; a verificação mede a sua redação.

![Improve · Mudanças](assets/screens/light/improve-changes.webp#only-light)
![Improve · Mudanças](assets/screens/dark/improve-changes.webp#only-dark)

### Improve · Resultado { #improve-result }

No que a sessão resultou: cada tentativa com quantas perguntas corrigiu e quebrou entre as de holdout, quanto custou e qual tentativa manter. Nada vai ao ar até uma pessoa aceitar.

![Improve · Resultado](assets/screens/light/improve-result.webp#only-light)
![Improve · Resultado](assets/screens/dark/improve-result.webp#only-dark)

### Lacunas de conhecimento { #knowledge-gaps }

Perguntas para as quais um agente pesquisou nas suas bases de conhecimento e não encontrou nada relevante, agrupadas por tópico. Nada é adicionado a uma base de conhecimento por si só; uma pessoa redige o documento e o adiciona.

![Lacunas de conhecimento](assets/screens/light/knowledge-gaps.webp#only-light)
![Lacunas de conhecimento](assets/screens/dark/knowledge-gaps.webp#only-dark)


## O que aconteceu, e o que está aguardando { #what-happened-and-what-is-waiting }

### Execuções { #runs }

Todas as execuções que esta organização fez, com o seu status, superfície, modelo, pessoa e custo. Uma execução é o processo: ela começa, pode ser interrompida e deixa um registro.

![Execuções](assets/screens/light/activity.webp?v=20261102-industrial#only-light)
![Execuções](assets/screens/dark/activity.webp?v=20261102-industrial#only-dark)

### Uma execução, aberta { #one-run-opened }

Tokens de entrada e saída, custo com quatro casas decimais, quanto tempo levou e a linha do tempo de cada turno e chamada de ferramenta. O chat em que ela aconteceu está a um clique de distância.

![Uma execução, aberta](assets/screens/light/run-detail.webp?v=20261102-industrial#only-light)
![Uma execução, aberta](assets/screens/dark/run-detail.webp?v=20261102-industrial#only-dark)

### Aprovações { #approvals }

Tudo o que aguarda uma pessoa, com o que o agente pretende fazer. Uma aprovação é decidida exatamente uma vez — uma segunda decisão sobre uma já resolvida é recusada — e é esse detalhe que faz a barreira valer a pena.

![Aprovações](assets/screens/light/approvals.webp?v=20261102-industrial#only-light)
![Aprovações](assets/screens/dark/approvals.webp?v=20261102-industrial#only-dark)

### Gasto { #spend }

O que foi realmente gasto, por período. Um orçamento é verificado *antes* da requisição ao modelo, e não contabilizado depois, de modo que uma execução que viola um para no meio da resposta e ainda assim registra o seu custo.

![Gasto](assets/screens/light/spend.webp?v=20261102-industrial#only-light)
![Gasto](assets/screens/dark/spend.webp?v=20261102-industrial#only-dark)

### Routines { #routines }

O que os agentes fazem sem ninguém digitando — em um agendamento, ou quando um evento chega. Essas execuções têm orçamento, aprovação e auditoria como qualquer outra.

![Routines](assets/screens/light/routines.webp?v=20261102-industrial#only-light)
![Routines](assets/screens/dark/routines.webp?v=20261102-industrial#only-dark)

### Um novo gatilho de evento { #a-new-event-trigger }

Indicar o evento que inicia uma execução, sobre a lista de rotinas.

![Um novo gatilho de evento](assets/screens/light/routine-event-trigger.webp?v=20261102-industrial#only-light)
![Um novo gatilho de evento](assets/screens/dark/routine-event-trigger.webp?v=20261102-industrial#only-dark)

### Apps { #apps }

Páginas que os agentes publicaram — relatórios, pequenos dashboards, resumos. Cada uma mantém o seu link quando o agente a publica novamente, e as suas versões anteriores continuam legíveis.

![Apps](assets/screens/light/apps.webp?v=20261102-industrial#only-light)
![Apps](assets/screens/dark/apps.webp?v=20261102-industrial#only-dark)

### Um app { #one-app }

O Northline combina um mapa europeu de suprimentos, exceções de entrega e janelas de montagem. Simule um atraso, filtre embarques de entrada e inspecione uma dependência. É um App de planejamento local preparado, sem conexões com ERP ou transportadora.

![Northline](assets/screens/light/app-manufacturing.webp?v=20261102-industrial#only-light)
![Northline](assets/screens/dark/app-manufacturing.webp?v=20261102-industrial#only-dark)

### Motor Atlas { #motor }

Um conjunto de motor explodido conceitual com componentes selecionáveis, controle de separação, uma lista de materiais fictícia e telemetria de exemplo. É uma explicação interativa, não um desenho CAD, diagnóstico ou instrução de manutenção.

![Motor Atlas](assets/screens/light/app-motor.webp?v=20261102-industrial#only-light)
![Motor Atlas](assets/screens/dark/app-motor.webp?v=20261102-industrial#only-dark)

### Revenue Pulse { #revenue }

Uma revisão de vendas interativa com receita em relação à meta, pipeline, contribuição da equipe e próximas oportunidades. Todos os totais são calculados a partir de linhas fictícias de demonstração; os controles de região e período funcionam localmente.

![Revenue Pulse](assets/screens/light/app-revenue.webp?v=20261102-industrial#only-light)
![Revenue Pulse](assets/screens/dark/app-revenue.webp?v=20261102-industrial#only-dark)

### Visuals { #visuals-in-the-conversation }

O visual Revenue Pulse preparado no renderizador de chat real. Ele pode ser salvo como um App; a captura de tela não representa uma nova execução de modelo nem acesso ao vivo a CRM.

![Visuals](assets/screens/light/chat-hero.webp?v=20261102-industrial#only-light)
![Visuals](assets/screens/dark/chat-hero.webp?v=20261102-industrial#only-dark)

## A organização { #the-organization }

### Organizações { #organizations }

Alterne entre elas, gerencie membros e crie novas. A autoridade dentro de uma organização é uma linha de vínculo mais o catálogo de permissões — não há coluna de papel em um usuário.

![Organizações](assets/screens/light/organizations.webp?v=20261102-industrial#only-light)
![Organizações](assets/screens/dark/organizations.webp?v=20261102-industrial#only-dark)

### Membros { #members }

As pessoas de uma organização e os seus papéis, com o teto mensal que todo agente nela compartilha e se uma conversa pode dispensar as suas aprovações.

![Membros](assets/screens/light/members.webp?v=20261102-industrial#only-light)
![Membros](assets/screens/dark/members.webp?v=20261102-industrial#only-dark)

### Papéis { #roles }

O que cada papel pode fazer, como a matriz que o código define. Compartilhar um único recurso pode ampliar o acesso além do papel; nunca o estreita.

![Papéis](assets/screens/light/roles.webp?v=20261102-industrial#only-light)
![Papéis](assets/screens/dark/roles.webp?v=20261102-industrial#only-dark)

### Grupos { #groups }

Departamentos e equipes. Compartilhe um agente, uma base de conhecimento, uma skill ou um arquivo de contexto com um grupo e todos nele podem usá-lo — pessoas fora dele não podem.

![Grupos](assets/screens/light/groups.webp?v=20261102-industrial#only-light)
![Grupos](assets/screens/dark/groups.webp?v=20261102-industrial#only-dark)

### Cofre (vault) { #vault }

Cada chave que esta organização armazenou, selada por tenant (organização). Substituível, nunca legível novamente; e rotacionar uma é invisível para um agente publicado, que referencia o segredo, e não o seu valor.

![Cofre](assets/screens/light/vault.webp?v=20261102-industrial#only-light)
![Cofre](assets/screens/dark/vault.webp?v=20261102-industrial#only-dark)

### Servidores MCP { #mcp-servers }

Conecte qualquer servidor MCP por URL e as suas ferramentas se tornam toggles no Builder. Conecte-o para a organização e todo agente pode usá-lo; conecte-o para você e ele fica no seu próprio chat.

![Servidores MCP](assets/screens/light/mcp-servers.webp?v=20261102-industrial#only-light)
![Servidores MCP](assets/screens/dark/mcp-servers.webp?v=20261102-industrial#only-dark)

### Canais { #channels }

As plataformas de chat nas quais esta organização responde — Slack, Teams, Telegram, Mattermost. Um bot responde como um agente, vinculado a partir da linha do bot aqui ou na aba Disponibilidade daquele agente.

![Canais](assets/screens/light/channels.webp?v=20261102-industrial#only-light)
![Canais](assets/screens/dark/channels.webp?v=20261102-industrial#only-dark)

### Sandboxes { #sandboxes }

Onde os agentes desta organização executam comandos de shell e mantêm arquivos. Um agente referencia uma conexão por id, de modo que mudar para outro host é uma edição aqui, e não uma republicação de cada agente.

![Sandboxes](assets/screens/light/sandboxes.webp?v=20261102-industrial#only-light)
![Sandboxes](assets/screens/dark/sandboxes.webp?v=20261102-industrial#only-dark)

### Documentos { #documents }

Os arquivos que os agentes estão mantendo para você. Um workspace (espaço de trabalho) é um espaço temporário — ele é excluído com a conversa à qual pertence e não é um lugar para armazenar nada durável.

![Documentos](assets/screens/light/documents.webp?v=20261102-industrial#only-light)
![Documentos](assets/screens/dark/documents.webp?v=20261102-industrial#only-dark)

### As suas configurações { #your-settings }

O seu perfil e conta, comandos de barra, memória, os logins que o agente de navegador mantém para você, notificações, chaves de API, clientes MCP e o Architect — uma aba para cada um.

![As suas configurações](assets/screens/light/settings.webp?v=20261102-industrial#only-light)
![As suas configurações](assets/screens/dark/settings.webp?v=20261102-industrial#only-dark)

## Administração da implantação { #deployment-administration }

### Usuários { #users }

Todos que podem entrar nesta implantação, e a flag de administrador do aplicativo, que é separada de qualquer papel de organização.

![Usuários](assets/screens/light/admin-users.webp?v=20261102-industrial#only-light)
![Usuários](assets/screens/dark/admin-users.webp?v=20261102-industrial#only-dark)

### Todas as organizações { #all-organizations }

Cada tenant nesta implantação, com o seu proprietário, membros e agentes.

![Todas as organizações](assets/screens/light/admin-organizations.webp?v=20261102-industrial#only-light)
![Todas as organizações](assets/screens/dark/admin-organizations.webp?v=20261102-industrial#only-dark)

### Sistema { #system }

Banco de dados, Redis, o armazenamento vetorial, acesso a modelos e tarefas agendadas — as mesmas verificações que `agenticos cmd doctor` executa, em uma página.

![Sistema](assets/screens/light/admin-system.webp?v=20261102-industrial#only-light)
![Sistema](assets/screens/dark/admin-system.webp?v=20261102-industrial#only-dark)

### Implantação { #deployment }

A própria identidade e política desta implantação: cadastro, convites, avisos e o que um visitante pela primeira vez encontra.

![Implantação](assets/screens/light/admin-deployment.webp?v=20261102-industrial#only-light)
![Implantação](assets/screens/dark/admin-deployment.webp?v=20261102-industrial#only-dark)

## O que ainda não está aqui { #what-is-not-here-yet }

O login, a integração inicial da primeira execução e o tutorial dentro do produto ainda não foram capturados.

## Recapitulação { #recap }

Cada tela é mostrada em ambos os temas, a partir de uma organização de demonstração. `docs/assets/screens/capture.mjs` faz todas novamente contra qualquer implantação em execução, de modo que uma tela alterada é uma reexecução, e não uma imagem feita à mão.
