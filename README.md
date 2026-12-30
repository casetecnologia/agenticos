> **Tradução pt-BR não oficial**, mantida pela CASE Tecnologia. Projeto oficial: [vstorm-co/agenticos](https://github.com/vstorm-co/agenticos). Documentação traduzida: https://casetecnologia.github.io/agenticos/

<div align="center">

<img src="docs/assets/readme-banner.webp" alt="AgenticOS | Agentes de IA para toda a sua empresa. O mascote em forma de A gira no centro de quatro agentes em órbitas que se cruzam." width="100%">

<p>
  <b>O AgenticOS é uma plataforma de agentes de IA de código aberto para toda a sua empresa.</b><br>
  Execute agentes nos seus próprios servidores. Você decide quais ferramentas e arquivos cada agente pode usar e quais ações precisam de aprovação.<br>
  <sub>Apache-2.0 &middot; construído sobre o Pydantic AI</sub>
</p>

<p>
  <b>AgenticOS Cloud</b><br>
  Sem servidor? Nós executamos um privado para a sua empresa, por US$ 29 por pessoa ao mês.<br>
  <a href="https://buy.stripe.com/4gMcN4awwgkZcwPelm73G00?locale=en"><img src="https://img.shields.io/badge/Get%20my%20workspace-5B3FD6?style=for-the-badge" alt="Quero meu workspace"></a>
</p>

<p>
  🏆 <b>Construído pela Vstorm — contemplada com o 2026 Open Agentic AI Innovation Award.</b><br>Reconhecida pela Agentic AI Foundation por adotar o AGENTS.md e integrar o MCP no seu framework de código aberto.<br><a href="https://aaif.io/blog/winners-of-the-first-aaif-annual-technical-excellence-awards">Leia o anúncio da AAIF</a> &middot; <a href="https://vstorm.co/agentic-ai/open-agentic-ai-standards-aaif-award/">O trabalho por trás do prêmio</a>
</p>

<p>
  <a href="#-veja-em-ação">Veja</a> &middot;
  <a href="#-destaques">Destaques</a> &middot;
  <a href="#-o-que-é-o-agenticos">O que é?</a> &middot;
  <a href="#-primeiros-passos">Primeiros passos</a> &middot;
  <a href="#execute-no-seu-servidor-abra-em-qualquer-lugar">Servidor, desktop e celular</a> &middot;
  <a href="#-conecte-os-aplicativos-que-sua-equipe-já-usa">Integrações</a> &middot;
  <a href="#-construa-compartilhe-e-opere">Tour pelo produto</a> &middot;
  <a href="#-encontre-seu-caminho">Encontre seu caminho</a> &middot;
  <a href="#-o-que-já-vem-pronto-hoje">O que já vem pronto</a> &middot;
  <a href="#-perguntas-frequentes">Perguntas frequentes</a> &middot;
  <a href="https://vstorm-co.github.io/vstormos-landing/">Site</a> &middot;
  <a href="https://vstorm-co.github.io/agenticos/presentation/">Apresentação de introdução</a> &middot;
  <a href="https://vstorm-co.github.io/agenticos/">Documentação</a>
</p>

<p>
  <b>Baixe o aplicativo</b><br>
  <a href="https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_aarch64.dmg"><img src="https://img.shields.io/badge/macOS-Apple%20silicon-111111?style=for-the-badge&logo=apple&logoColor=white" alt="Baixar para macOS, Apple silicon"></a>
  <a href="https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_x64.dmg"><img src="https://img.shields.io/badge/macOS-Intel-111111?style=for-the-badge&logo=apple&logoColor=white" alt="Baixar para macOS, Intel"></a>
  <a href="https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_x64-setup.exe"><img src="https://img.shields.io/badge/Windows-x64-0078D4?style=for-the-badge" alt="Baixar para Windows"></a>
  <a href="#instale-o-aplicativo-desktop"><img src="https://img.shields.io/badge/Linux-DEB%20%C2%B7%20RPM%20%C2%B7%20AppImage-333333?style=for-the-badge&logo=linux&logoColor=white" alt="Pacotes Linux"></a>
  <a href="https://apps.apple.com/app/agenticos-by-vstorm/id6841941462"><img src="https://img.shields.io/badge/App%20Store-iPhone-0D96F6?style=for-the-badge&logo=appstore&logoColor=white" alt="Baixar na App Store"></a><br>
  <sub>Instale, abra e informe o endereço do workspace da sua equipe. <a href="#instale-o-aplicativo-desktop">De qual arquivo eu preciso?</a></sub>
</p>

<p>
  <a href="https://github.com/vstorm-co/agenticos/actions/workflows/ci.yml"><img src="https://github.com/vstorm-co/agenticos/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/vstorm-co/agenticos/releases"><img src="https://img.shields.io/github/v/release/vstorm-co/agenticos?label=release&color=blue" alt="Versão"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-Apache--2.0-blue" alt="Apache-2.0"></a>
  <a href="https://ai.pydantic.dev"><img src="https://img.shields.io/badge/Powered%20by-Pydantic%20AI-E92063?logo=pydantic&logoColor=white" alt="Construído com Pydantic AI"></a>
</p>

<p>
  <a href="https://trendshift.io/repositories/220030?utm_source=repository-badge&amp;utm_medium=badge&amp;utm_campaign=badge-repository-220030" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/repositories/220030" alt="vstorm-co/agenticos | Trendshift" width="250" height="55"></a>
  <a href="https://trendshift.io/repositories/220030?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-220030" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/220030/daily?language=Python" alt="vstorm-co%2Fagenticos | Trendshift" width="250" height="55"/></a>
</p>

<p>
  <b>Português (Brasil)</b> &middot;
  <a href="https://github.com/vstorm-co/agenticos/blob/main/README.md">English</a> &middot;
  <a href="README.pl.md">Polski</a> &middot;
  <a href="README.de.md">Deutsch</a> &middot;
  <a href="README.es.md">Español</a> &middot;
  <a href="README.tr.md">Türkçe</a> &middot;
  <a href="README.it.md">Italiano</a> &middot;
  <a href="README.ro.md">Română</a>
</p>

</div>

<a href="docs/assets/readme/highlight-hero.webp"><img src="docs/assets/readme/highlight-hero.webp" alt="Um chat de projeto no tema escuro: a cotação da Sales Desk para a Aster Retail, a resposta de Jon Lee pedindo o preço com 10% de desconto, a verificação de margem do Finance Analyst e o aplicativo Client quote do App Builder." width="100%"></a>

Com o AgenticOS auto-hospedado, sua equipe pode construir e compartilhar agentes no navegador, pesquisar documentos da empresa com RAG e conectar ferramentas de negócio por MCP. Escolha um modelo para cada agente, defina orçamentos e revise o registro de auditoria. Os agentes também podem delegar tarefas de programação ao Claude Code ou ao Codex usando uma assinatura existente.

**Chegou agora?** Percorra a [apresentação de introdução, com 17 slides](https://vstorm-co.github.io/agenticos/presentation/): o problema, a ideia, o produto em telas reais, seus controles e limites, e como começar. Para ver cada tela em detalhe, abra o [tour pelo produto, com 47 slides](https://vstorm-co.github.io/agenticos/presentation/tour/). As setas do teclado avançam em qualquer uma das apresentações; `O` lista todos os slides.

## Novidades nas versões mais recentes

- **Seu Claude Code ou Codex local, dentro do chat desktop.** Escolha um agente de programação por conversa, trabalhe em uma pasta local aprovada, retome a sessão dele e aplique correções enquanto ele trabalha. Entre pelo fluxo de terminal do próprio agente de programação.
- **Suas skills e instruções de projeto.** Inclua uma conversa desktop nas skills locais e no `AGENTS.md` / `CLAUDE.md`, lidos do seu computador. Cada chat novo começa com esse compartilhamento desligado.
- **O Discord se junta a Slack, Teams, Telegram e Mattermost.** Responda a menções, mensagens diretas e `/ask`; revise aprovações e perguntas no canal. [Configure um canal](https://vstorm-co.github.io/agenticos/channels/).
- **Visuals e Apps mais úteis.** Desenhe mapas de países, marcadores e rotas com o `AOWorldMap` incluído, ou use as skills de apresentação para construir uma apresentação como um App. Um monitor de comandos pode acompanhar a saída de testes ou de logs enquanto um agente trabalha.

[Notas de versão](https://github.com/vstorm-co/agenticos/releases) · [Guia desktop](https://vstorm-co.github.io/agenticos/desktop/)

## ⚡ Destaques

### Sua equipe e seus agentes, em uma sala ao vivo

Um projeto dá a todos os mesmos arquivos, instruções e um computador para os agentes. Convide colegas e trabalhe do jeito que uma equipe trabalha: veja quem está aqui, acompanhe o agente de um colega respondendo enquanto escreve e traga qualquer agente, ferramenta ou documento com um `@`.

<a href="docs/assets/readme/highlight-projects.webp"><img src="docs/assets/readme/highlight-projects.webp" alt="O chat do projeto de renovação da Aster: a Sales Desk escreveu o e-mail com o preço aprovado por Jon e aguarda uma pessoa aprovar o envio pelo Gmail." width="100%"></a>

### Responda a qualquer pessoa, e o agente sabe quem disse o quê

Responda a uma pessoa ou à resposta de um agente, e o agente aplica a mudança e diz de quem ela foi. Cada mensagem carrega um nome, então uma decisão tem dono.

<a href="docs/assets/readme/highlight-reply.webp"><img src="docs/assets/readme/highlight-reply.webp" alt="Jon Lee responde à cotação da Sales Desk e pede o preço com 10% de desconto; o Finance Analyst responde com a margem, Jon aprova um prazo de 12 meses e o App Builder publica o aplicativo Client quote." width="100%"></a>

### Claude Code e Codex, na sua equipe

Qualquer agente pode passar trabalho de software para o Claude Code ou o Codex. Eles constroem no computador do próprio agente, na sua assinatura do ChatGPT ou do Claude, e relatam o que mudaram, o que verificaram e do que precisam de você.

<a href="docs/assets/readme/highlight-coding.webp"><img src="docs/assets/readme/highlight-coding.webp" alt="O agente Engineering passa o bug de exportação CSV de Peter Collins para o Codex: a tarefa, os dois arquivos alterados, o diff e a branch aguardando revisão. Acima, as assinaturas com as quais uma equipe pode entrar: Claude, ChatGPT, Google Antigravity, Grok, Kimi Code, Devin e Meta AI." width="100%"></a>

### Pergunte como funciona, receba um desenho que você pode usar

Um agente desenha enquanto escreve: um diagrama a partir dos seus documentos, uma calculadora com controles deslizantes, um gráfico ou uma cena 3D, ao vivo abaixo da mensagem dele. Um clique salva aquilo como um aplicativo que sua equipe abre por link.

<a href="docs/assets/readme/highlight-visuals.webp"><img src="docs/assets/readme/highlight-visuals.webp" alt="Um diagrama de fluxo que o agente Operations desenhou no chat: para onde foram as 840 toneladas desta semana, dos três pátios da Northwind para cada cliente, com a rota mais movimentada e o pátio atrasado." width="100%"></a>

### Escreva para um agente e saia

Feche a aba enquanto um agente trabalha. Ele continua em segundo plano e avisa você quando o resultado estiver pronto no chat.

<a href="docs/assets/readme/highlight-research.webp"><img src="docs/assets/readme/highlight-research.webp" alt="A comparação do agente Logistics entre quatro transportadoras para as cargas a granel da Riverside: preço por tonelada, carga mínima, início mais cedo e um link de fonte para cada linha." width="100%"></a>

### Seu dia, em uma tela

Abra seu painel para ver o que seus agentes de IA terminaram durante a noite, quanto gastaram e quais decisões estão esperando por você. Retome qualquer conversa de onde parou.

<a href="docs/assets/readme/highlight-dashboard.webp"><img src="docs/assets/readme/highlight-dashboard.webp" alt="O painel Me de Anna: suas execuções e gastos neste período, um briefing com o pedido de desconto da Aster e o guindaste da Riverside, e um carrossel de capacidades do AgenticOS." width="100%"></a>

### Agentes que trabalham em equipe

Um agente divide um pedido entre subagentes especialistas e traz as conclusões deles de volta ao mesmo chat. Você pode ver o que cada um contribuiu.

<a href="docs/assets/readme/highlight-subagents.webp"><img src="docs/assets/readme/highlight-subagents.webp" alt="O resumo de segunda-feira do Chief of Staff sobre a renovação da Aster, escrito a partir do que Sales Desk, Finance Analyst e Logistics responderam: em que pé está o negócio, uma fatura duplicada, a próxima coleta e o que levantar na reunião." width="100%"></a>

### Um navegador de verdade, direto no chat

Acompanhe o agente navegando na web, assuma o controle para entrar ou apontar para uma parte da página e deixe um comentário.

<a href="docs/assets/readme/highlight-browser.webp"><img src="docs/assets/readme/highlight-browser.webp" alt="Os passos gravados do navegador do agente Logistics: uma pesquisa na web, páginas de três transportadoras abertas e lidas, e uma consulta a tabela, antes da resposta com fontes." width="100%"></a>

### Construa, equipe e teste em uma janela

Teste um agente antes de compartilhá-lo com sua equipe. Revise a resposta dele e as ferramentas que ele usou.

<a href="docs/assets/readme/highlight-builder-test.webp"><img src="docs/assets/readme/highlight-builder-test.webp" alt="Finance Analyst verificando a fatura INV-0091 no painel de teste de rascunho do construtor: 48 rolamentos a US$ 125, US$ 180 de entrega, 8% de imposto sobre vendas e um total de US$ 6.674,40." width="100%"></a>

### Aplicativos, não só respostas

Um agente publica um painel ou um relatório como uma página com link estável e versões.

<a href="docs/assets/readme/highlight-app.webp"><img src="docs/assets/readme/highlight-app.webp" alt="Aplicativo Yard operations: tonelagem por mês, trabalhos atrasados, os três pátios, as coletas de hoje e o que aconteceu durante a noite." width="100%"></a>

*Um agente publica um relatório matinal como um aplicativo interativo. Este exemplo usa embarques fictícios.*

<details>
<summary>Outro App preparado: receita</summary>

Uma demonstração local funcional com dados fictícios: o Revenue Pulse mostra a receita recorrente, o pipeline por etapa e os negócios para acompanhar. Nenhum CRM está conectado.

<a href="docs/assets/readme/highlight-revenue.webp"><img src="docs/assets/readme/highlight-revenue.webp" alt="Aplicativo Revenue Pulse: receita recorrente mensal, pipeline aberto, taxa de conversão, um gráfico de receita de 12 meses, pipeline por etapa e os negócios para acompanhar." width="100%"></a>

</details>

### Um widget de site, no seu próprio site

O widget real do AgenticOS executa um agente publicado e somente leitura no site fictício do hotel Haven. Ele responde a partir da base de conhecimento do hotel. Reservas e pagamentos não estão conectados.

<a href="docs/assets/readme/highlight-widget.webp"><img src="docs/assets/readme/highlight-widget.webp" alt="O site fictício do hotel Haven com o widget real do AgenticOS respondendo a uma pergunta sobre check-out tardio a partir da base de conhecimento do hotel." width="100%"></a>

[Construa e publique um widget de site](https://vstorm-co.github.io/agenticos/howto/support-widget/)

### Mais de 4.700 servidores MCP

Conecte Notion, GitHub, Jira ou o seu próprio servidor, e escolha quais ferramentas cada agente pode chamar.

<a href="docs/assets/readme/highlight-mcp-servers.webp"><img src="docs/assets/readme/highlight-mcp-servers.webp" alt="A galeria de integrações: contas integradas do Google, da Microsoft, do Slack e IMAP ao lado de servidores MCP como GitHub, Linear, Notion e Sentry, cada um com seu botão Conectar." width="100%"></a>

### Trabalhe no AgenticOS a partir do Claude Code, do Codex ou do Cursor

O AgenticOS é um servidor MCP. Adicione-o com um comando e entre pelo navegador: seu assistente de programação pode listar e executar agentes, ler execuções e quanto custaram, e pesquisar e preencher bases de conhecimento, dentro do que você permitiu.

<a href="docs/assets/readme/highlight-mcp-server.webp"><img src="docs/assets/readme/highlight-mcp-server.webp" alt="As configurações de clientes MCP: a URL do servidor AgenticOS, entrada pelo navegador ou com uma chave de API, e o comando de uma linha que o adiciona ao Claude Code, com abas para Codex, Claude Desktop, Cursor e VS Code" width="100%"></a>

## 📸 Veja em ação

Navegue pela [galeria atual do produto](https://vstorm-co.github.io/agenticos/screens/). O aplicativo de exemplo abaixo usa dados fictícios.

<a href="docs/assets/readme/highlight-quote.webp"><img src="docs/assets/readme/highlight-quote.webp" alt="Aplicativo Client quote: 160 licenças em um controle deslizante, US$ 7.200 por mês e um botão Pedir 10% de desconto." width="100%"></a>

## 🧩 Construa trabalho útil ao redor dos seus agentes

Use [Workflows](https://vstorm-co.github.io/agenticos/workflows/) para conectar etapas tipadas, chamadas de agentes e ferramentas MCP em uma tela visual. Armazene resultados estruturados em [Virtual Tables](https://vstorm-co.github.io/agenticos/virtual-tables/), inicie trabalhos com [Rotinas](https://vstorm-co.github.io/agenticos/triggers/) e revise execuções e aprovações. [Chamadas de voz](https://vstorm-co.github.io/agenticos/voice/) e o [aplicativo desktop](https://vstorm-co.github.io/agenticos/desktop/) oferecem outras maneiras de trabalhar com os mesmos agentes publicados.

**Fluxos de trabalho visuais, de um registro novo a uma decisão revisada por uma pessoa.**

<a href="docs/assets/readme/highlight-workflows.webp"><img src="docs/assets/readme/highlight-workflows.webp" alt="O fluxo de trabalho Invoice checks: uma fatura nova na tabela Invoices, seus pagamentos listados, o Finance Analyst conciliando-os, e uma pessoa aprovando antes de o registro ser marcado como duplicado ou conciliado." width="100%"></a>

**Trabalho estruturado que seus agentes e sua equipe podem ler juntos.**

<a href="docs/assets/readme/highlight-tables.webp"><img src="docs/assets/readme/highlight-tables.webp" alt="A tabela Sales pipeline da Northwind como um quadro Kanban: negócios por etapa, com licenças, valor mensal, responsável e o agente trabalhando em cada um." width="100%"></a>

Alterne entre uma tabela e um quadro Kanban para acompanhar responsáveis e próximos passos. As empresas mostradas são fictícias.

Comece com uma tarefa reconhecível: uma [wiki de LLM em um Projeto](https://vstorm-co.github.io/agenticos/projects/), um [widget de agente para site](https://vstorm-co.github.io/agenticos/channels/) ou uma equipe trabalhando a partir de arquivos e instruções de projeto compartilhados. Um widget fornece a superfície de conversa; recomendações e ações de carrinho ainda precisam do seu catálogo, da integração de ferramentas e das verificações de permissão.

## 💡 O que é o AgenticOS?

**O AgenticOS é uma camada auto-hospedada e de código aberto (Apache-2.0) para construir, compartilhar e governar agentes de IA em uma empresa.** As equipes configuram um agente no navegador escrevendo suas instruções, escolhendo um modelo e ligando ferramentas. Conectam-no a documentos e aplicativos da empresa e publicam-no no chat web, Slack, Teams, Discord, Mattermost, Telegram, WhatsApp, um widget de site ou uma API. Os administradores controlam quem pode usar cada agente, quanto ele pode gastar e quais ações precisam da aprovação de uma pessoa. Cada execução é registrada.

A maioria dos frameworks de agentes entrega uma biblioteca, então cada mudança no comportamento de um agente é um pull request, uma revisão e uma versão. Esse é o formato errado para os agentes pequenos que uma empresa realmente quer, porque a pessoa que sabe o que o agente deveria dizer não é a pessoa com acesso de commit. **O código define, a configuração compõe:** os engenheiros ampliam o que há para montar, e a configuração só consegue alcançar o que o código registrou.

Ele roda na sua própria infraestrutura com Docker Compose e funciona com 28 provedores de modelos, incluindo sua assinatura do ChatGPT e modelos locais pelo Ollama e pelo vLLM. Os agentes rodam sobre o [Pydantic AI](https://ai.pydantic.dev) e o [pydantic-ai-harness](https://pydantic.dev/docs/ai/harness/); a camada ao redor deles usa FastAPI, PostgreSQL com pgvector e Next.js. É mantido pela [Vstorm](https://vstorm.co).

**Para quem é:**

- Empresas que querem **uma camada interna de agentes de IA** que seja delas, em vez de assistentes por licença na nuvem de um fornecedor.
- Equipes com **trabalho repetido sobre documentos e ferramentas**, como relatórios, respostas de suporte, verificações de contratos e análise de dados.
- Equipes de TI e segurança que precisam de **soberania de dados, login da empresa, orçamentos, aprovações e uma trilha de auditoria** para agentes de IA.
- Engenheiros que querem **pontos de extensão tipados em Python** e um console que seus colegas não técnicos consigam usar.

<a href="docs/assets/readme/company-architecture-diagram.webp"><img src="docs/assets/readme/company-architecture-diagram.webp" alt="O AgenticOS conecta chat, projetos e aplicativos a agentes nos seus servidores. Regras de acesso, orçamentos, aprovações e registros de auditoria valem para todas as equipes." width="100%"></a>

<p align="center"><sub><b>Como ele se encaixa na sua empresa.</b> Você controla quais ferramentas, documentos e modelos cada agente pode usar.</sub></p>

**Como o AgenticOS se encaixa em uma empresa:** departamentos como financeiro, operações ou a diretoria usam agentes compartilhados no chat web, no Slack ou em um workspace privado. Seus sistemas chamam agentes pela API, e eventos ou agendamentos os iniciam automaticamente. Cada solicitação passa pelos mesmos controles: papéis, orçamentos, aprovações, barreiras de proteção e uma execução registrada. Seus dados, vetores, sandboxes de código, o cofre de credenciais e os modelos locais opcionais ficam na sua infraestrutura. Modelos hospedados, ferramentas SaaS e fontes de documentos externas só são usados quando você os configura.

28 provedores de modelos · mais de 4.700 itens na galeria MCP · chat compartilhado e Projetos · fluxos de trabalho visuais e tabelas virtuais · canais web, desktop, API e mensagens. Configure a disponibilidade e as ferramentas de cada agente publicado.

## ✨ O que você pode fazer

| Para sua equipe | O que o AgenticOS oferece |
|---|---|
| [Trabalhar com arquivos e código](#-trabalhar-com-arquivos-e-código) | Analisar CSVs, produzir gráficos e documentos, trabalhar em repositórios |
| [Construir agentes reutilizáveis](#-construa-agentes-que-sua-equipe-pode-reutilizar) | Escolher modelos e ferramentas, publicar versões, compartilhar agentes com colegas |
| [Conectar o conhecimento da empresa](#-ensine-aos-agentes-como-sua-equipe-trabalha) | Reutilizar skills, contexto e documentos pesquisáveis entre agentes |
| [Compartilhar os resultados](#-publique-resultados-como-páginas-interativas) | Publicar páginas interativas com links estáveis e histórico de versões |
| [Executar e monitorar](#-acompanhe-execuções-custos-e-aprovações) | Personalizar painéis, inspecionar execuções, agendar tarefas e definir orçamentos |
| [Organizar o acesso da empresa](#-organize-equipes-com-papéis-e-grupos) | Combinar papéis, grupos de departamentos e login da empresa |

## 🚀 Primeiros passos

### Escolha como quer começar

**Um workspace da empresa, muitas maneiras de conectar.** O servidor executa o AgenticOS; o aplicativo desktop se conecta a ele. Entrar em um workspace existente não precisa de Docker nem de ferramentas de desenvolvedor.

| Sua situação | Próximo passo |
|---|---|
| Sua empresa já tem o AgenticOS | Peça a URL do workspace e entre pelo navegador, ou [instale o aplicativo desktop](#instale-o-aplicativo-desktop). |
| Você quer um workspace para a sua empresa | Peça à sua equipe de TI para [implantar um servidor](#implante-um-servidor-da-empresa), ou [peça ajuda à Vstorm](https://vstorm.co/contact-us/). |
| Você quer um workspace sem executar um servidor | [Contrate o AgenticOS Cloud](https://vstorm-co.github.io/vstormos-landing/cloud/): um servidor privado que a Vstorm configura e executa, por US$ 29 por pessoa ao mês. Você conecta seus próprios modelos de IA. |
| Você quer testar no seu computador sem comandos de terminal | [Instale o aplicativo desktop](#instale-o-aplicativo-desktop), escolha **Neste computador** e siga a configuração. Revise os [requisitos](https://vstorm-co.github.io/agenticos/desktop/#running-it) antes; a IA exige um modelo configurado, enquanto os exemplos gravados não exigem nenhum. |
| Você é desenvolvedor explorando localmente | [Execute o início rápido com Docker](#teste-localmente). |

### Teste localmente

<details id="local-quickstart">
<summary>Para desenvolvedores: teste o AgenticOS localmente com Docker</summary>

Comece com o Docker Compose e acesso a um provedor de modelos. No macOS ou no Linux, execute:

```bash
curl -fsSL https://raw.githubusercontent.com/vstorm-co/agenticos/main/scripts/quickstart.sh | bash
```

No Windows, execute o mesmo comando dentro do WSL2, com a integração WSL2 do Docker Desktop ligada. O instalador pede um provedor de modelos e uma chave, seu login e um nome de organização, baixa as imagens publicadas e inicia uma implantação com um agente funcionando nela. Um host com 4 vCPU e 8 GB de RAM a executa. Depois abra **http://localhost:3000** e entre com o login que você escolheu durante a instalação.

**Seu primeiro agente:** siga o [passo a passo do assistente de documentos](https://vstorm-co.github.io/agenticos/howto/first-document-agent/) para enviar um manual, fazer perguntas e verificar as respostas contra as fontes citadas. Depois escolha uma próxima tarefa entre [30 tutoriais](https://vstorm-co.github.io/agenticos/use-cases/), cada um com uma entrada de exemplo e uma verificação que você pode executar.

<details>
<summary>Inspecione o instalador ou implante de outra maneira</summary>

Leia o [instalador](scripts/quickstart.sh) antes de executá-lo. Para verificar os pré-requisitos sem instalar:

```bash
curl -fsSL https://raw.githubusercontent.com/vstorm-co/agenticos/main/scripts/quickstart.sh | bash -s -- --check
```

Para a configuração manual do Docker Compose, versões fixadas e solução de problemas, siga o [guia de instalação](https://vstorm-co.github.io/agenticos/install/). Para desenvolver a partir do código-fonte, veja [Contribuindo](https://vstorm-co.github.io/agenticos/help/).

</details>

</details>

## ☁️ Implantação com um clique

<a href="https://repocloud.io/details/Agenticos/"><img src="https://d16t0pc4846x52.cloudfront.net/deploylobe.svg" alt="Implantar no RepoCloud" height="42"></a>
<a href="https://railway.com/deploy/agenticos"><img src="https://railway.com/button.svg" alt="Implantar no Railway" height="42"></a>

Revise as instruções do provedor, as versões das imagens e os serviços incluídos antes de implantar. Esses modelos de hospedagem são mantidos separadamente deste repositório. O modelo do Railway atualmente fixa uma versão mais antiga do AgenticOS e não inclui a sandbox de código local.

## Execute no seu servidor. Abra em qualquer lugar.

O servidor guarda o workspace. O navegador, o aplicativo desktop e o celular se conectam a essa implantação com suas contas, agentes e controles de acesso.

<a id="server-setup"></a>

### Implante um servidor da empresa

Sua equipe de TI configura o workspace uma vez, depois compartilha um endereço HTTPS e cria sua conta. Você pode usar esse endereço em um navegador ou no aplicativo desktop. Para uma implantação assistida, [fale com a Vstorm](https://vstorm.co/contact-us/).

<details>
<summary>Configuração do servidor para TI e desenvolvedores</summary>

Use um host Linux com **4 vCPU e 8 GB de RAM**, Docker Engine 24+, Compose 2.24+ e `make`. Aponte dois nomes DNS para ele — por exemplo, `app.example.com` e `api.example.com` — e permita HTTPS por meio de um proxy reverso. A implantação com suporte é o Docker Compose em um host.

```bash
# On the server. Start from a released version so code and images stay aligned.
git clone --branch v1.38.2 --depth 1 https://github.com/vstorm-co/agenticos.git
cd agenticos
bash scripts/server-init.sh
```

A configuração pede os nomes de host do site/API e o e-mail do certificado, depois gera `backend/.env`. Defina `AGENTICOS_VERSION=1.38.2` ali para fixar esta versão. Para um host novo usando o proxy Traefik incluído:

```bash
docker network create traefik_webgateway
docker compose --env-file backend/.env -f docker-compose-traefik.yml up -d
make prod PROXY=traefik
make prod-frontend PROXY=traefik
```

Depois [faça o bootstrap da primeira organização, do proprietário e do agente](https://vstorm-co.github.io/agenticos/deploy/#start-it-and-create-the-first-account), abra o endereço HTTPS do seu site e adicione as credenciais de modelo da sua organização. O guia também cobre um proxy existente, Nginx, atualizações e backups. Mantenha um backup do banco de dados **e da chave do cofre em `backend/.env`**.

```bash
docker compose --env-file backend/.env -f docker-compose-prod.yml \
  exec -T app agenticos cmd bootstrap \
  --email you@example.com --password '<your-password>' \
  --org 'Your Company' --provider anthropic --api-key '<your-api-key>'
```

[Guia completo de implantação do servidor](https://vstorm-co.github.io/agenticos/deploy/) · [Lista de verificação de configuração](https://vstorm-co.github.io/agenticos/configuration/#production-checklist)

</details>

<a id="desktop-install"></a>

### Instale o aplicativo desktop

Baixe um instalador da [versão mais recente](https://github.com/vstorm-co/agenticos/releases/latest). Os links abaixo sempre apontam para a versão mais nova:

| Sistema | Download | O que fazer |
|---|---|---|
| <img src="docs/assets/readme/platforms/apple.svg" width="18" height="18" alt="" /> **macOS** | [Apple silicon · DMG](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_aarch64.dmg) · [Intel · DMG](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_x64.dmg) | Abra o DMG e arraste o AgenticOS para Aplicativos. |
| <img src="docs/assets/readme/platforms/windows.svg" width="18" height="18" alt="" /> **Windows x64** | [EXE](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_x64-setup.exe) · [MSI](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_x64_en-US.msi) | Abra o EXE e siga o instalador. O MSI é para implantação gerenciada pela TI. |
| <img src="docs/assets/readme/platforms/linux.svg" width="18" height="18" alt="" /> **Linux x64** | [DEB](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_amd64.deb) · [RPM](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS.x86_64.rpm) · [AppImage](https://github.com/vstorm-co/agenticos/releases/latest/download/AgenticOS_amd64.AppImage) | Abra o DEB/RPM no seu instalador de programas. Para o AppImage, permita a execução nas propriedades do arquivo. |

Em um Mac, escolha **menu Apple → Sobre Este Mac**: "Chip" identifica o Apple silicon; "Processador: Intel" identifica um Mac Intel.

**Prefere o Homebrew no macOS?**

O [tap do Homebrew](https://github.com/vstorm-co/homebrew-agenticos) do projeto escolhe o instalador Mac correto:

```bash
brew install --cask vstorm-co/agenticos/agenticos
```

**Depois de instalar:** abra o AgenticOS, informe o endereço HTTPS do workspace que sua equipe lhe deu e entre. Conectar-se a um servidor existente não precisa de Docker local. Para criar um workspace local, escolha a opção de instância local no assistente; isso precisa de Docker.

As compilações para Mac são assinadas com o Developer ID da Vstorm e autenticadas pela Apple, então um DMG baixado pelo navegador abre sem aviso do Gatekeeper. Veja o [guia de instalação](https://vstorm-co.github.io/agenticos/desktop/#installing-the-app).

Além do console, o desktop adiciona o Quick Ask, arquivos locais e acesso ao computador com seu consentimento, e Claude Code / Codex locais. Em **Configurações → Aplicativo desktop**, verifique os agentes de programação instalados e entre pelo terminal deles. Escolha um em **Controles do chat**, conceda acesso total a uma pasta de trabalho e confirme a tarefa na caixa de diálogo nativa. **Minhas skills e instruções** é uma escolha separada e opcional para cada chat.

[Configuração desktop e agentes locais](https://vstorm-co.github.io/agenticos/desktop/)

### Use o AgenticOS no seu celular

**Disponível agora sem compilação:** abra o endereço HTTPS da sua implantação em um navegador móvel e entre. Use o aviso de instalação em um navegador com suporte; no iPhone, escolha **Compartilhar → Adicionar à Tela de Início**. O console se adapta a um celular, incluindo chat, arquivos e aprovações.

**iPhone:** obtenha o [AgenticOS na App Store](https://apps.apple.com/app/agenticos-by-vstorm/id6841941462), depois pareie-o em **Configurações → Aplicativo móvel** ou informe o endereço da sua implantação. Ele se conecta apenas a um servidor que você ou sua organização executa.

**Android, ou compilando você mesmo:** o código-fonte está incluído em `mobile/`, com bloqueio biométrico, compartilhamento, widgets e integrações nativas de notificação. O Android é uma **compilação de desenvolvimento**, sem listagem no Google Play nem download de versão com suporte. Para compilar o aplicativo nativo, instale Rust mais Xcode no macOS (iOS), ou o SDK/NDK do Android e o JDK (Android), depois:

```bash
cd mobile
bun install --frozen-lockfile
bun run ios        # iOS development on macOS
# or: bun run android
```

Instale com sua própria assinatura/provisionamento de plataforma quando necessário. Informe um endereço de servidor acessível a partir do celular, ou pareie em **Configurações → Aplicativo móvel** usando o código QR de uso único e confirme a conta. `localhost` em um celular se refere ao próprio celular. As notificações push nativas precisam da configuração específica da plataforma da implantação; o [guia móvel](https://vstorm-co.github.io/agenticos/mobile/) cobre pré-requisitos de compilação, pareamento e notificações.

## 🔌 Conecte os aplicativos que sua equipe já usa

O AgenticOS conecta agentes aos modelos, ferramentas de chat, aplicativos de negócio e armazenamentos de documentos que uma empresa já usa, para que um agente possa ler um briefing no Notion, pesquisar documentos no SharePoint ou responder no Slack sob as mesmas regras de acesso e o mesmo orçamento.

<a href="docs/assets/readme/integrations-hub.webp"><img src="docs/assets/readme/integrations-hub.webp" alt="Os agentes se conectam aos seus modelos, ferramentas, canais e fontes de documentos. Você controla o acesso a cada conexão." width="100%"></a>

| Conectar | Como | Leia |
|---|---|---|
| **Ferramentas de chat** | Publique um agente no Slack, Mattermost, Telegram ou WhatsApp, um widget de site, uma página hospedada, a API ou um WebSocket | [Canais](https://vstorm-co.github.io/agenticos/channels/) |
| **Ferramentas de negócio** | **Mais de 4.700 servidores MCP** na galeria (Notion, GitHub, Jira, HubSpot, Stripe…) e seus próprios servidores; escolha quais ferramentas cada agente pode chamar | [MCP](https://vstorm-co.github.io/agenticos/mcp/) |
| **Documentos** | Sincronize Google Drive, S3/MinIO, repositórios Git, sites, SharePoint, OneDrive e Dropbox em bases de conhecimento | [Fontes de sincronização](https://vstorm-co.github.io/agenticos/howto/configure-sync-sources/) |
| **Eventos** | Inicie agentes em um agendamento, uma issue nova do GitHub, uma mensagem do Gmail ou um webhook assinado | [Rotinas](https://vstorm-co.github.io/agenticos/triggers/) |
| **Modelos** | 28 provedores, sua assinatura do ChatGPT, seu contrato de nuvem (Azure, Bedrock, Vertex) ou modelos locais (Ollama, vLLM) | [Modelos](https://vstorm-co.github.io/agenticos/models/) |

<sub>As listagens do registro são metadados fornecidos pelos publicadores; cada conexão precisa da sua própria configuração e revisão de acesso. O e-mail e o calendário do Outlook se conectam por um serviço MCP de terceiros. Os logotipos identificam opções de conexão e não implicam parceria.</sub>

## 🧩 Construa, compartilhe e opere

### 🤖 Construa agentes que sua equipe pode reutilizar

Escolha o modelo, as instruções e as ferramentas de um agente no navegador. Publique uma versão para os colegas usarem; inspecione versões anteriores e reverta quando necessário. Mantenha agentes especializados em pesquisa, relatórios, programação ou operações em um catálogo.

<img src="docs/assets/readme/builder-annotated.webp" alt="O construtor de agentes com quatro áreas numeradas: nome e status, abas, instruções e modelo." width="100%">

O construtor de agentes tem quatro áreas: **(1)** o nome e o status de publicação, onde um rascunho fica privado até você publicar uma versão; **(2)** abas para a caixa de ferramentas, servidores MCP, limites, disponibilidade e histórico de versões; **(3)** as instruções, escritas em linguagem simples como um briefing para um colega novo; e **(4)** o modelo, escolhido por agente entre seus provedores configurados.

Os colegas podem usar um agente publicado no **chat web, Slack, Mattermost, Telegram ou WhatsApp** quando esses canais estiverem configurados, em um **widget de site** ou uma **página hospedada**, ou pela **API** e pelo **WebSocket**. [Construa um agente](https://vstorm-co.github.io/agenticos/first-agent/) · [Conecte um canal](https://vstorm-co.github.io/agenticos/channels/)

### 📂 Trabalhar com arquivos e código

Peça a um agente para analisar uma planilha, produzir um gráfico, preparar um documento ou trabalhar em um repositório. Com uma sandbox baseada em contêiner configurada e a execução de comandos ativada, ele pode **ler e editar arquivos, executar comandos de shell e executar Python ou JavaScript**. A bancada incluída traz ferramentas de dados, gráficos e documentos, incluindo o LibreOffice.

Se você usa o [Claude Code](https://code.claude.com/docs/en/overview) ou o [Codex](https://developers.openai.com/codex/cli/), o fluxo de trabalho com arquivos e comandos vai parecer familiar. O AgenticOS traz esse tipo de trabalho para uma camada compartilhada e auto-hospedada, com conhecimento da empresa, agentes reutilizáveis e controles de acesso da organização. O que um agente consegue realizar depende do modelo dele, das ferramentas ativadas e das instruções. [Configuração da sandbox](https://vstorm-co.github.io/agenticos/sandbox/)

### 🧠 Ensine aos agentes como sua equipe trabalha

- **Skills** guardam procedimentos reutilizáveis: como revisar código, escrever um relatório ou pesquisar um mercado. Mantenha-as uma vez e reutilize-as entre agentes.
- **Contexto** guarda conhecimento permanente, como um glossário, uma política ou a voz da marca. Inclua-o no prompt ou deixe o agente lê-lo sob demanda.
- **Bases de conhecimento (RAG)** tornam os documentos enviados pesquisáveis. Escolha opções de análise, inspecione o status de processamento e os trechos, ou sincronize-as a partir de uma fonte listada abaixo.

<img src="docs/assets/readme/rag-pipeline.webp" alt="De um arquivo a uma resposta citada: fontes, leitura, divisão, embedding, resposta." width="100%">

**Como a geração aumentada por recuperação (RAG) funciona no AgenticOS:** os documentos são enviados ou sincronizados do Google Drive, S3/MinIO, Git, sites, SharePoint, OneDrive ou Dropbox. Eles são lidos por um analisador: PyMuPDF e LiteParse rodam localmente, com OCR para digitalizações, enquanto o LlamaParse é um serviço em nuvem. Os documentos são então divididos em trechos, incorporados com um modelo da OpenAI, do OpenRouter ou local do Ollama, e armazenados no PostgreSQL com pgvector. No momento da pergunta, o agente pesquisa os vetores com filtros e responde com citações.

[Skills](https://vstorm-co.github.io/agenticos/skills/) · [Contexto](https://vstorm-co.github.io/agenticos/context/) · [Processamento de documentos](https://vstorm-co.github.io/agenticos/file-processing/) · [Fontes de sincronização](https://vstorm-co.github.io/agenticos/howto/configure-sync-sources/)

### 🎨 Publique resultados como páginas interativas

Os agentes podem publicar relatórios, comparações interativas e painéis pequenos como **aplicativos**. Escolha quem pode abri-los; as atualizações mantêm o mesmo link e as versões anteriores continuam legíveis. Links públicos podem expirar, exigir uma senha ou restringir quais sites podem incorporá-los. [Compartilhe um aplicativo](https://vstorm-co.github.io/agenticos/artifacts/)

### 📊 Acompanhe execuções, custos e aprovações

<img src="docs/assets/readme/dashboard-annotated.webp" alt="O painel com seis seções numeradas: período, visão geral, execuções ao longo do tempo, resultados, decisões aguardando e falhas recentes." width="100%">

O painel responde a seis perguntas para um período escolhido: quantas execuções houve, quantas terminaram, quanto custaram e quantas pessoas usaram agentes; como as execuções mudaram ao longo do tempo; o que falhou, aguardou aprovação ou foi interrompido por um orçamento; de onde vieram as execuções; e quais agentes as pessoas realmente usam.

Personalize o **painel** ao redor do seu trabalho. A **Atividade** permite inspecionar execuções e chamadas de ferramentas, comparar versões de agentes e exportar registros. Os **Orçamentos** por agente e organização são verificados antes de cada solicitação ao modelo. As **políticas de aprovação** fazem ferramentas sensíveis aguardarem uma pessoa, e as **rotinas** repetem trabalhos em agendamentos ou eventos, como uma issue nova do GitHub, uma mensagem do Gmail ou um webhook assinado. [Histórico de execuções, orçamentos e aprovações](https://vstorm-co.github.io/agenticos/governance/) · [Rotinas](https://vstorm-co.github.io/agenticos/triggers/)

### 👥 Organize equipes com papéis e grupos

**Os papéis definem o que as pessoas podem fazer. Os grupos definem com quem você compartilha.** Use papéis como Builder, Operator, Member e Viewer, depois crie departamentos ou grupos de trabalho como Operações, Engenharia, Financeiro e Pesquisa. Compartilhe um agente, skill, coleção, arquivo de contexto ou aplicativo com um grupo em uma etapa, ou limite-o a departamentos escolhidos quando criá-lo. [Departamentos e grupos](https://vstorm-co.github.io/agenticos/departments/)

Traga contas existentes da empresa por **login único OIDC** (Entra ID, Okta, Keycloak e outros), **login de diretório LDAP** ou **login integrado do Windows com Kerberos**. Os **mapeamentos de diretório** conectam grupos do diretório a um papel e a um grupo na entrada. [Papéis e permissões](https://vstorm-co.github.io/agenticos/permissions/) · [Login de diretório](https://vstorm-co.github.io/agenticos/directory/)

## 🧭 Encontre seu caminho

Vai construir sobre ele? Vá para [Para desenvolvedores e operadores](#para-desenvolvedores-e-operadores).

<details>
<summary><b>Decidindo se deve adotá-lo</b>: o problema que ele resolve, o que exige, como começar</summary>

<br>

| A pergunta que suas equipes não conseguem responder hoje | Como o AgenticOS responde |
|---|---|
| Quem pode usar quais dados? | Papéis, grupos de departamentos e compartilhamento por recurso, com login da empresa |
| Quanto custa? | Orçamentos mensais por agente e organização, verificados antes de cada solicitação ao modelo |
| Quem aprovou aquela ação? | Ferramentas sensíveis aguardam uma pessoa; cada decisão é registrada |
| Para onde vão nossos dados? | Você executa o AgenticOS e escolhe cada modelo, analisador e ferramenta que ele pode alcançar |

**O que exige:** um host (4 vCPU, 8 GB de RAM), alguém para operar a implantação e especialistas que mantenham instruções e documentos. Os custos são uso de modelos, infraestrutura, serviços externos e tempo das pessoas; o software é Apache-2.0, uso comercial incluído.

**Como começar:** escolha uma tarefa repetida e a pessoa que julgará as respostas, configure-a com o modelo e as regras de acesso que você escolher, e verifique-a contra medidas combinadas antes. [Planeje uma implantação](https://vstorm-co.github.io/agenticos/rollout/) · [Compare abordagens](https://vstorm-co.github.io/agenticos/about/comparison/)

</details>

<details>
<summary><b>Revisando a segurança</b>: fluxos de dados, identidade, controles, o que fica com a sua TI</summary>

<br>

<img src="docs/assets/readme/security-layers.webp" alt="Seis camadas de segurança: cofre, sandboxes, aplicativos, registro de auditoria, sessões e tráfego, higiene de dados." width="100%">

A segurança é em camadas. As credenciais ficam em um cofre com criptografia de envelope. O código roda em sandboxes isoladas. As páginas publicadas ficam em sandbox. Cada organização tem um registro de auditoria encadeado por hash. As sessões têm vida curta e são revogáveis, e limites de taxa se aplicam. Os logs são mascarados e os dados são varridos em um agendamento de retenção.

| Destino de saída | Usado quando | Alternativa local |
|---|---|---|
| Provedor de modelos | Cada execução de agente | Ollama, vLLM ou LM Studio no seu hardware |
| Provedor de embeddings | Indexação e pesquisa de documentos | Modelos locais de embedding do Ollama |
| LlamaParse | Coleções definidas com esse analisador | PyMuPDF ou LiteParse, ambos locais |
| Pesquisa na web | Agentes com pesquisa na web ativada | Desligue a capacidade |
| Servidores MCP, canais de chat | Apenas os que você conectar | Servidores auto-hospedados, chat web |
| Rastreamento Logfire | Apenas quando um token está configurado | Histórico de execuções integrado |

- **Cofre:** uma chave de dados por segredo, envelopada por organização e versão de chave; as chaves mestras rotacionam; os valores nunca são mostrados de novo.
- **Sandboxes:** a API não guarda nenhum socket do Docker; os contêineres não recebem rede a menos que precisem, com limites de CPU, processos e tempo; gVisor opcional.
- **Registro de auditoria:** encadeado por hash por organização, verificável e exportável.
- **Perfil HIPAA:** [`deploy/profiles/hipaa/`](deploy/profiles/hipaa/) e `agenticos cmd doctor --profile hipaa` verificam uma implantação em execução contra as salvaguardas técnicas do §164.312. É uma verificação de configuração, não uma certificação. [O que ele não afirma](https://vstorm-co.github.io/agenticos/security/#the-hipaa-profile-and-what-it-does-not-claim)
- **Fica com a sua TI:** criptografia de disco em repouso, firewall de saída, MFA pelo seu provedor de identidade (sem MFA nativo, SAML ou SCIM) e backups que incluem a chave do cofre.

[Segurança e fluxos de dados](https://vstorm-co.github.io/agenticos/security/) · [Proteção de dados](https://vstorm-co.github.io/agenticos/data-protection/) · [Segredos](https://vstorm-co.github.io/agenticos/secrets/) · [SECURITY.md](SECURITY.md)

</details>

<details>
<summary><b>Procurando uma primeira tarefa</b>: 30 tutoriais, cada um com uma verificação que você pode executar</summary>

<br>

<img src="docs/assets/readme/first-tasks.webp" alt="30 tutoriais do AgenticOS cobrem documentos, perguntas e respostas, pesquisa, automação, escrita e mascaramento." width="100%">

[Todos os tutoriais](https://vstorm-co.github.io/agenticos/use-cases/). 24 têm uma execução de referência dos mantenedores; são pontos de partida, não resultados de clientes.

</details>

## 📦 O que já vem pronto hoje

<img src="docs/assets/readme/capabilities.webp" alt="Capacidades integradas selecionadas em seis grupos: conhecimento e memória, web, arquivos código e saída, como funciona, segurança e limites, canais de chat." width="100%">

<details>
<summary>Todas as 37 capacidades integradas, em texto</summary>

- **Conhecimento e memória:** pesquisa de conhecimento com citações, skills, contexto, memória, conversas anteriores.
- **Web:** pesquisa na web (DuckDuckGo por padrão; Tavily, Brave ou Exa com uma chave), leitura de páginas web, um navegador web que o agente conduz e você pode assumir, e uso do computador com sua permissão.
- **Arquivos, código e saída:** cálculos em Python, uma sandbox com arquivos e um shell, um agente de programação que passa trabalho para o Claude Code ou o Codex, gráficos, desenhos (diagramas, calculadoras, cenas 3D), geração de imagens (OpenAI ou Google), fala (OpenAI, ElevenLabs ou Google), clipes de vídeo (Google, BytePlus, xAI ou Alibaba), monitores de comandos, Tabelas, Workflows e aplicativos.
- **Como funciona:** subagentes, planejamento, raciocínio, trabalho enquanto as ferramentas rodam, pesquisa de ferramentas, data e hora, lembretes de instruções, perguntar ao usuário, rascunhos e sugestões de acompanhamento.
- **Segurança e limites:** barreiras de proteção que mascaram segredos e dados pessoais, conversas longas, descarregamento de mídia, limites de saída de ferramentas.
- **Canais de chat:** consulta de canais de chat para bots do Slack, Telegram e Mattermost.

Mais qualquer ferramenta de um servidor MCP conectado, e capacidades que seus engenheiros adicionam em Python tipado. [Referência de capacidades](https://vstorm-co.github.io/agenticos/reference/capabilities/)

</details>

<details>
<summary>Onde os agentes respondem, e quais modelos usam</summary>

<img src="docs/assets/readme/eight-surfaces.webp" alt="Use o mesmo agente no chat web, em um aplicativo de mensagens ou em uma ferramenta interna conectada pela API." width="100%">
<img src="docs/assets/readme/model-providers.webp" alt="As opções de modelos incluem provedores hospedados, assinaturas, contratos de nuvem e modelos no seu hardware." width="100%">

**Onde os agentes respondem:** chat web, um widget de site, uma página hospedada, a API HTTP, um WebSocket de streaming, Slack, Teams, Discord, Mattermost, Telegram e WhatsApp.

**Provedores de modelos:**
- **Hospedados (22):** OpenAI, Anthropic, Google Gemini, OpenRouter, Mistral, DeepSeek, xAI, Cohere, Groq, Cerebras, Together, Fireworks, Hugging Face, GitHub Models, Alibaba, Moonshot, Z.AI, Nebius, OVHcloud, SambaNova, Heroku e Vercel AI Gateway.
- **Sua assinatura:** ChatGPT, pelo Codex, depois de uma entrada.
- **Pelo seu contrato de nuvem:** Azure OpenAI, AWS Bedrock e Google Vertex AI.
- **Auto-hospedados:** Ollama e LiteLLM, mais vLLM e LM Studio por um endpoint compatível com OpenAI.

</details>

## 🆚 Como ele se compara

| | Onde roda | Código-fonte | Modelos |
|---|---|---|---|
| **AgenticOS** | **Sua infraestrutura** | **Apache-2.0** | **28 provedores, incluindo locais e seu plano ChatGPT** |
| OpenAI dots | Nuvem da OpenAI | Proprietário | Apenas OpenAI |
| Grok Bot | Nuvem da xAI | Proprietário | Apenas Grok |
| Viktor | Nuvem do Viktor | Proprietário | OpenAI, Anthropic, Google, Kimi |
| n8n | Auto-hospedado ou n8n Cloud | Sustainable Use License | Muitos, incluindo Ollama |

Colegas de IA estão chegando na nuvem de todos os fornecedores. O AgenticOS é o que você mesmo executa, em qualquer modelo, com o código-fonte aberto. [Cada comparação, em detalhe](https://vstorm-co.github.io/agenticos/about/comparison/).

## 🎯 O AgenticOS é a escolha certa?

Escolha-o quando uma equipe tem trabalho repetido com documentos ou ferramentas, especialistas que conseguem manter as instruções e alguém responsável por operar uma implantação auto-hospedada. Saiba onde ele para hoje:

As permissões do sistema de origem não são espelhadas automaticamente; um agente pode emprestar seu conhecimento vinculado aos seus usuários. A auto-hospedagem também exige um operador, e a qualidade do modelo, a configuração das ferramentas e a carga de trabalho determinam os resultados. Leia os [limites e compensações](https://vstorm-co.github.io/agenticos/about/comparison/#what-agenticos-does-not-do-yet) atuais.

## 🔐 Seja dono da sua implantação, dos modelos e do acesso

**Soberano significa controle sobre implantação, provedores de modelos, fluxos de dados e acesso dos agentes.** O AgenticOS é um software Apache-2.0 que você pode inspecionar, modificar e operar.

<img src="docs/assets/readme/sovereignty.webp" alt="Duas opções de implantação: AgenticOS auto-hospedado com modelos hospedados sob seu próprio contrato, ou totalmente local com modelos abertos pelo Ollama ou vLLM." width="100%">

Há duas configurações comuns. **Auto-hospedado, com modelos hospedados:** o AgenticOS, documentos, vetores e logs rodam nos seus servidores, e os modelos vêm de um provedor sob seu próprio contrato e suas chaves. **Totalmente local:** a mesma camada com modelos abertos pelo Ollama ou vLLM no seu hardware, mais analisadores e ferramentas locais. Auto-hospedar o console não torna cada modelo, analisador ou ferramenta local, então revise cada destino que você configurar. [Configure modelos](https://vstorm-co.github.io/agenticos/models/) · [Segurança e fluxos de dados](https://vstorm-co.github.io/agenticos/security/)

## Para desenvolvedores e operadores

O AgenticOS é construído com FastAPI, Pydantic AI, PostgreSQL com pgvector, Redis e Next.js. Os engenheiros adicionam capacidades, conectores de sincronização e itens do catálogo MCP em Python tipado; as equipes compõem agentes a partir das capacidades registradas no console.

| Camada | O que roda ali |
|---|---|
| Console | Next.js |
| API | FastAPI |
| Runtime do agente | [Pydantic AI](https://ai.pydantic.dev) e [pydantic-ai-harness](https://pydantic.dev/docs/ai/harness/), um executor atrás de cada superfície |
| Trabalho em segundo plano | Uma fila de trabalhos no PostgreSQL, servida por `python -m app.worker` |
| Dados | PostgreSQL com pgvector |
| Execução de código | Contêineres iniciados pelo `sandboxd` |

Chame um agente publicado com `POST /api/v1/agents/{id}/run` como membro autenticado, ou transmita tokens pelo WebSocket.

[Arquitetura](https://vstorm-co.github.io/agenticos/architecture/) · [API](https://vstorm-co.github.io/agenticos/api/) · [Adicione uma capacidade](https://vstorm-co.github.io/agenticos/howto/add-capability/) · [Referência de capacidades](https://vstorm-co.github.io/agenticos/reference/capabilities/) · [Contribuindo](https://vstorm-co.github.io/agenticos/help/)

A [analogia com sistema operacional](https://vstorm-co.github.io/agenticos/about/) explica a arquitetura. O [aplicativo desktop](https://vstorm-co.github.io/agenticos/desktop/) opcional adiciona Quick Ask, arquivos locais aprovados e acesso ao computador, e Claude Code ou Codex locais. O [guia móvel](https://vstorm-co.github.io/agenticos/mobile/) cobre o console na tela de início, o aplicativo iPhone e as compilações de desenvolvimento Android.

## ❓ Perguntas frequentes

<details>
<summary><b>O AgenticOS é gratuito para uso comercial?</b></summary>

Sim. O AgenticOS é licenciado sob a Apache-2.0, que permite uso comercial, modificação e implantação privada. Você paga pela infraestrutura em que o executa e pelos provedores de modelos e serviços externos que escolher. O nome e o logotipo do AgenticOS não são cobertos pela licença.

</details>

<details>
<summary><b>O AgenticOS pode rodar apenas com modelos locais?</b></summary>

Sim. Configure Ollama, LiteLLM ou um servidor compatível com OpenAI, como vLLM ou LM Studio, como provedor de modelos, use modelos locais de embedding pelo Ollama e analise documentos com PyMuPDF ou LiteParse. Auto-hospedar apenas o console não torna cada modelo, analisador ou ferramenta local: verifique cada destino que você configurar. [Modelos](https://vstorm-co.github.io/agenticos/models/) · [Fluxos de dados](https://vstorm-co.github.io/agenticos/security/)

</details>

<details>
<summary><b>Quais métodos de entrada e papéis ele suporta?</b></summary>

E-mail e senha com links mágicos, Google, login único OIDC genérico (Entra ID, Okta, Keycloak, Auth0, Authentik, Google Workspace), LDAP e Kerberos. Seis papéis integrados (Owner, Admin, Builder, Operator, Member, Viewer) se combinam com grupos de departamentos e compartilhamento por recurso. A autenticação multifator vem do seu provedor de identidade; ainda não há MFA nativo, SAML ou SCIM. [Permissões](https://vstorm-co.github.io/agenticos/permissions/)

</details>

<details>
<summary><b>Como o AgenticOS mantém os agentes sob controle?</b></summary>

Orçamentos mensais por agente e por organização são verificados antes de cada solicitação ao modelo. Ferramentas sensíveis aguardam a aprovação de uma pessoa. Barreiras de proteção opcionais mascaram segredos e dados pessoais, e cada execução é registrada com sua versão do agente, ferramentas, tokens e custo. [Governança](https://vstorm-co.github.io/agenticos/governance/)

</details>

<details>
<summary><b>Como ele difere do ChatGPT Enterprise, do Copilot Studio ou do n8n?</b></summary>

O AgenticOS roda na sua infraestrutura com qualquer um dos 28 provedores de modelos e não tem taxa por licença ou crédito quando você o hospeda. Ele constrói agentes para a organização, publicados no chat, em sites e APIs, em vez de licenças de assistente para funcionários individuais. Comparado ao n8n, ele parte do agente, e não de uma tela de fluxo de trabalho, e muitas equipes usam os dois. Os guias também cobrem o construtor auto-hospedado [Dify](https://vstorm-co.github.io/agenticos/about/dify/) e agentes de programação como o Claude Code. [Comparações](https://vstorm-co.github.io/agenticos/about/comparison/)

</details>

<details>
<summary><b>O que é preciso para executá-lo?</b></summary>

Docker Compose em um host. Uma máquina com 4 vCPU e 8 GB de RAM o executa, e dois workers de API servem para uma equipe de dez. Alguém precisa ser responsável por atualizações, backups (incluindo a chave do cofre), acesso e os serviços externos que você conectar. [Implante](https://vstorm-co.github.io/agenticos/deploy/) · [Implantação](https://vstorm-co.github.io/agenticos/rollout/)

</details>

## 💬 Comunidade

- **Perguntas e ideias:** [GitHub Discussions](https://github.com/vstorm-co/agenticos/discussions).
- **Bugs e solicitações:** [issues](https://github.com/vstorm-co/agenticos/issues); o trabalho planejado é agrupado em [milestones](https://github.com/vstorm-co/agenticos/milestones).
- **Contribuindo:** leia o [guia de contribuição](CONTRIBUTING.md) e o [código de conduta](CODE_OF_CONDUCT.md). Relate vulnerabilidades de forma privada, como descreve o [SECURITY.md](SECURITY.md).
- **Versões:** leia as [notas de versão](https://vstorm-co.github.io/agenticos/release-notes/), ou escolha **Watch → Custom → Releases** no GitHub para ser avisado.

## 📄 Licença

[Apache License 2.0](LICENSE). Veja [NOTICE](NOTICE) e [avisos de terceiros](THIRD_PARTY_NOTICES.md) para atribuição e componentes incluídos.

## 🤝 Precisa de ajuda para colocar agentes em produção?

A Vstorm implanta o AgenticOS na infraestrutura de clientes, escreve a documentação, define os processos e constrói capacidades personalizadas. Manutenção e suporte são combinados por contrato.

Construído com cuidado pela [**Vstorm**](https://vstorm.co) · [Vstorm no GitHub](https://github.com/vstorm-co)

## 👥 Contribuidores

Todos que ajudaram a construir o AgenticOS:

<a href="https://github.com/vstorm-co/agenticos/graphs/contributors"><img src="https://contrib.rocks/image?repo=vstorm-co/agenticos" alt="Avatares de todos que contribuíram para o AgenticOS"></a>

## Histórico de estrelas

<a href="https://www.star-history.com/?repos=vstorm-co%2Fagenticos&type=date&legend=bottom-right">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=vstorm-co/agenticos&type=date&theme=dark&legend=bottom-right" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=vstorm-co/agenticos&type=date&legend=bottom-right" />
   <img alt="Gráfico do histórico de estrelas" src="https://api.star-history.com/chart?repos=vstorm-co/agenticos&type=date&legend=bottom-right" />
 </picture>
</a>
