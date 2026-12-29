---
source_sha: "9a4f545a35b8"
title: "Compare o AgenticOS"
seo_title: "Comparações do AgenticOS: camada soberana de IA agêntica"
description: "Compare o AgenticOS com Claude, ChatGPT, Copilot Studio, Dify, n8n, Kortix, LobeHub, Onyx, Open WebUI, Langdock, Dust, deepset e agentes no Slack."
---

# Compare o AgenticOS { #compare-agenticos }

A maioria dos produtos neste espaço é uma de cinco coisas: um app assistente, um construtor de agentes, um serviço de colega de IA, uma plataforma empresarial com entrega assistida ou um agente de codificação. O AgenticOS é uma camada soberana para os agentes de uma empresa que você mesmo executa. O ponto de partida usual é o mesmo em todo lugar: as pessoas usam suas próprias contas de IA, então know-how, memória e gasto ficam fora da empresa, e a TI quer um lugar governado em vez disso. Estes guias mostram onde cada opção se encaixa e o que o AgenticOS acrescenta.

Mantido pela equipe do AgenticOS. Fontes dos fornecedores verificadas em 21 de outubro de 2026 para os guias originais (as do OpenAI Frontier em 14 de outubro), 2 de novembro para Muse, Claude Duet, Grok Bot e OpenBot, e 26 de novembro de 2026 para os guias acrescentados então: plataformas de código aberto, fornecedores europeus, agentes no Slack, a pilha DIY e termos de licença. Revisão até 27 de fevereiro de 2027, ou antes quando um fornecedor alterar a oferta que um guia descreve. Cada guia referencia suas fontes. Nenhuma conta de concorrente foi testada para estes guias.

As descrições das funcionalidades do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0 em cada guia. Datas mais antigas de verificação de fontes de fornecedores estão inalteradas; essa atualização não é uma auditoria nova de preços de fornecedores.

## Escolha o guia para sua decisão { #pick-the-guide-for-your-decision }

| Você está ponderando | Produtos | Guia |
| --- | --- | --- |
| Um assistente de chat da empresa, ou agentes que sua organização possui | Claude Team and Enterprise, ChatGPT Business and Enterprise | [Claude](claude-apps.md) · [ChatGPT](chatgpt.md) |
| Um construtor dentro da suíte em nuvem de um fornecedor | Microsoft Copilot Studio, Google Gemini Enterprise | [Copilot Studio](copilot-studio.md) · [Gemini Enterprise](gemini-enterprise.md) |
| Um construtor auto-hospedado ou ferramenta de automação | Dify, n8n | [Dify](dify.md) · [n8n](n8n.md) |
| Uma plataforma de código aberto para agentes da empresa | Kortix CompanyOS, LobeHub, Agno AgentOS, OpenAgents, OpenHuman | [Kortix](kortix.md) · [LobeHub](lobehub.md) · [Agno](agno.md) · [OpenAgents](openagents.md) · [OpenHuman](openhuman.md) |
| Um chat ou busca da empresa auto-hospedado | Open WebUI, LibreChat, Onyx | [Open WebUI e LibreChat](open-webui-librechat.md) · [Onyx](onyx.md) |
| Montá-lo a partir de peças de código aberto | Open WebUI, LiteLLM, Langfuse, n8n, Keycloak | [Stack própria (DIY)](diy-stack.md) · [Termos de licença](licence-terms.md) |
| Uma plataforma de IA europeia | Langdock, Dust, Mistral, deepset | [Langdock](langdock.md) · [Dust](dust.md) · [Mistral](mistral.md) · [deepset](deepset.md) |
| Um agente dentro do Slack | Claude Tag, Slackbot | [Agentes no Slack](slack-agents.md) |
| Um colega de equipe de IA sempre ligado, com seu próprio computador | OpenAI dots, Grok Bot, Viktor, Sauna | [dots](openai-dots.md) · [Grok Bot](grok-bot.md) · [Viktor](viktor.md) · [Sauna](sauna.md) |
| A plataforma ou plano de controle de um fornecedor para agentes da empresa | OpenAI Frontier, Microsoft Agent 365 | [Frontier](openai-frontier.md) · [Agent 365](microsoft-agent-365.md) |
| Um runtime de agente hospedado para desenvolvedores | Claude Managed Agents | [Managed Agents](claude-managed-agents.md) |
| Um agente pessoal de código aberto | OpenClaw, NVIDIA NemoClaw | [OpenClaw](openclaw.md) |
| Uma plataforma empresarial com entrega assistida | Wonderful | [Wonderful](wonderful.md) |
| Um agente de codificação, ou uma camada para todos os outros | Claude Code, OpenAI Codex, OpenCode | [Claude Code](claude-code.md) · [Codex](codex.md) · [OpenCode](opencode.md) |

## O cenário em resumo { #the-field-at-a-glance }

| Produto | O que é | Onde executa | Fonte | Modelos |
| --- | --- | --- | --- | --- |
| **AgenticOS** | Uma camada soberana para agentes da empresa, construída em um navegador | Sua infraestrutura | Apache-2.0 | 28 provedores, incluindo locais |
| Claude Team / Enterprise | O workspace assistente da Anthropic | Nuvem da Anthropic | Proprietária | Apenas Claude |
| ChatGPT Business / Enterprise | O workspace assistente da OpenAI, com agentes de workspace | Nuvem da OpenAI | Proprietária | Apenas OpenAI |
| Copilot Studio | Um construtor de agentes low-code na Power Platform | Nuvem da Microsoft | Proprietária | Modelos OpenAI e Anthropic, além de Azure Foundry |
| Gemini Enterprise | A plataforma de agentes e busca para funcionários do Google | Google Cloud | Proprietária | Gemini no app |
| Dify | Um construtor visual de apps LLM e fluxos de trabalho | Auto-hospedado ou Dify Cloud | Apache 2.0 modificada com condições | Muitos, incluindo Ollama |
| n8n | Automação de fluxo de trabalho com nós de agente de IA | Auto-hospedado ou n8n Cloud | Sustainable Use License | Muitos, incluindo Ollama |
| Kortix CompanyOS | Uma empresa como um repositório git de agentes, skills e conectores | Nuvem Kortix, ou auto-hospedado com sessões na nuvem da Kortix | Elastic License 2.0 | Qualquer |
| LobeHub | Um workspace de IA cujos agentes participam de chats de equipe | Nuvem LobeHub ou auto-hospedado | LobeHub Community License | 90+ provedores |
| Agno AgentOS | Um framework Python e runtime com um plano de controle hospedado | Runtime auto-hospedado; plano de controle como SaaS | Runtime Apache-2.0; plano de controle fechado | Qualquer |
| OpenAgents | Um workspace compartilhado para pessoas e agentes de muitos runtimes | Hospedado ou auto-hospedado | Apache-2.0 | Os próprios dos agentes conectados |
| OpenHuman | Um harness (ambiente de execução) de agente pessoal e app desktop | Desktop, terminal ou servidor | GPL-3.0 | 26 provedores e modelos locais |
| Open WebUI | Uma interface de chat de IA auto-hospedada | Auto-hospedado | BSD-3 com uma cláusula de marca | Compatível com OpenAI e Ollama |
| LibreChat | Um chat auto-hospedado com agentes e MCP | Auto-hospedado | MIT; painel de administração AGPL-3.0 | Todos os principais provedores |
| Onyx | Busca e chat da empresa com agentes | Auto-hospedado ou nuvem Onyx | MIT com diretórios `ee` | Qualquer |
| Langdock | Um workspace de IA por assento com agentes e fluxos de trabalho | SaaS no Azure na UE | Proprietária | Multimodelo, hospedado na UE |
| Dust | Um workspace hospedado para agentes da empresa | Nuvem da Dust, região EUA ou UE | Proprietária | Vários provedores |
| Mistral AI Studio | Modelos, assistente e plataforma de agentes de um fornecedor | Nuvem, serverless ou auto-hospedado | Plataforma proprietária | Principalmente Mistral |
| deepset Haystack Enterprise Platform | Uma plataforma soberana para agentes e pipelines Haystack | Nuvem, auto-hospedado, isolado de rede, STACKIT | Proprietária; Haystack Apache-2.0 | Qualquer |
| Claude Tag / Slackbot | Agentes de fornecedor dentro do Slack | Nuvem da Anthropic ou da Salesforce | Proprietária | Apenas Claude / escolha da Salesforce |
| Viktor | Um colega de equipe de IA por workspace Slack ou Teams | Nuvem do Viktor | Proprietária | OpenAI, Anthropic, Google, xAI |
| Sauna | Um assistente de IA proativo por pessoa, com memória | Nuvem da Sauna | Proprietária | Seu próprio modelo Lite, ou todos os modelos a partir do plano Basic |
| OpenAI dots | Agentes sempre ligados no ChatGPT, cada um com um computador em nuvem | Nuvem da OpenAI | Proprietária | Apenas OpenAI |
| Grok Bot | Colegas de equipe nomeados em um computador em nuvem compartilhado | Nuvem da xAI | Proprietária | Apenas Grok |
| OpenAI Frontier | Uma plataforma para gerenciar colegas de trabalho de IA empresariais | Localmente, sua nuvem ou a da OpenAI | Proprietária | OpenAI |
| Microsoft Agent 365 | Um plano de controle sobre agentes em todo o Microsoft 365 | Nuvem da Microsoft | Proprietária | Através dos agentes que ele governa |
| Claude Managed Agents | Um runtime de agente hospedado para desenvolvedores | Nuvem da Anthropic | Proprietária | Apenas Claude |
| OpenClaw / NemoClaw | Um agente pessoal de código aberto; distribuição empresarial da NVIDIA | Sua máquina ou servidor | Código aberto | Muitos |
| Wonderful | Uma plataforma de IA empresarial com equipes de implantação | SaaS, tenant único, sua nuvem ou local | Proprietária | Agnóstico de modelo, roteado por tarefa |
| Claude Code | Um agente de codificação para desenvolvedores | Máquinas de desenvolvedores, nuvem Anthropic | Proprietária | Apenas Claude |
| OpenAI Codex | Um agente de codificação para desenvolvedores | Máquinas de desenvolvedores, nuvem OpenAI | CLI Apache-2.0, nuvem proprietária | OpenAI; a CLI também aceita outros |
| OpenCode | Um agente de codificação de código aberto | Máquinas de desenvolvedores | MIT | 75+ provedores |

Cada célula é tirada das próprias páginas do fornecedor; os guias as vinculam. "Proprietária" descreve a licença, não a qualidade.

## Quanto permanece seu { #how-much-stays-yours }

Soberania aqui significa quatro coisas que você decide: onde o produto executa, quais modelos ele pode usar, o que a licença permite que você faça com ele, e se os controles que uma revisão de TI e segurança pede vêm sem um nível pago. Cada célula é tirada dos guias acima ou das páginas de fornecedores que eles vinculam.

| Produto | Onde executa | Modelos que você pode usar | O que a licença permite que você faça | Controles de entrada, auditoria e gasto |
| --- | --- | --- | --- | --- |
| **AgenticOS** | Sua infraestrutura; uma instalação nova não envia prompts nem documentos para lugar algum, e diagnósticos estão ligados por padrão e podem ser desligados | Qualquer um de 28 provedores, ou apenas modelos locais | Apache-2.0: leia-o, altere-o, marque-o como seu e execute-o para outros; o analisador de PDF padrão é AGPL-3.0, então uma imagem modificada que você ofereça a outros dá a eles direito ao código-fonte dela ([detalhes](../licenses.md#the-agpl-component)) | Entrada: OIDC SSO, LDAP e Kerberos · Auditoria: registro à prova de adulteração · Gasto: orçamentos por agente e por organização · tudo em cada implantação |
| Claude Team / Enterprise | Nuvem da Anthropic | Apenas Claude | Proprietária | Entrada: SSO em Team e Enterprise · Auditoria: Enterprise, 180 dias de eventos · Gasto: tetos de organização e usuário |
| ChatGPT Business / Enterprise | Nuvem da OpenAI; residência de armazenamento em dez regiões no Enterprise | Apenas OpenAI | Proprietária | Entrada: SAML SSO no Business; SCIM e controles de acesso baseados em papel no Enterprise · Auditoria: Compliance API no Enterprise e Edu · Gasto: fundos de créditos e limites de excedente |
| Copilot Studio | Nuvem da Microsoft, em ambientes Power Platform | Modelos GPT por padrão, modelos Claude, modelos Azure Foundry cobrados separadamente | Proprietária | Entrada: Entra ID · Auditoria: Purview · Gasto: limites mensais por agente |
| Gemini Enterprise | Google Cloud, em regiões globais, EUA, UE e algumas nacionais | Gemini; outros modelos apenas em agentes personalizados na Agent Platform | Proprietária | Entrada: Google Cloud IAM · Auditoria: registros de auditoria do Google Cloud · Gasto: limites mensais na conta de faturamento |
| Dify | Auto-hospedado ou Dify Cloud | Muitos, incluindo Ollama | Apache 2.0 com condições: um serviço multiorganização (multi-tenant) precisa de permissão escrita, e o logotipo não pode ser alterado | Entrada: e-mail; SSO no Enterprise · Auditoria: Enterprise · Gasto: faturamento do provedor ou créditos de mensagem Cloud |
| Kortix CompanyOS | Nuvem Kortix, ou auto-hospedado com sessões de agente nas sandboxes em nuvem da Kortix | Qualquer, com suas próprias chaves | Elastic License 2.0: nenhum serviço hospedado para outros, nenhuma circunvenção da chave de licença | Entrada: SAML e SCIM com uma chave Enterprise · Auditoria: lê-la precisa de Enterprise · Gasto: orçamento por workspace |
| LobeHub | Nuvem LobeHub ou auto-hospedado | 90+ provedores | LobeHub Community License: uso comercial sem modificar o código; derivados precisam de uma licença comercial | Entrada: SAML no Enterprise · Auditoria: plano Business · Gasto: fundo de créditos |
| Onyx | Auto-hospedado, incluindo isolado de rede, ou nuvem Onyx | Qualquer | Núcleo MIT; diretórios `ee` precisam de uma licença por assento em produção | Entrada: SCIM no Enterprise · Auditoria: fluxo OCSF · Gasto: por workspace no Business, por usuário e grupo no Enterprise |
| Open WebUI | Auto-hospedado, incluindo isolado de rede | Compatível com OpenAI e Ollama | BSD-3 com uma cláusula de marca acima de 50 usuários em 30 dias | Entrada: OIDC, LDAP e SCIM · Auditoria: não declarado · Gasto: não declarado |
| LibreChat | Auto-hospedado | Todos os principais provedores | MIT; painel de administração com papéis personalizados AGPL-3.0 | Entrada: OIDC, SAML, LDAP · Auditoria: alterações de permissão · Gasto: saldo de tokens por usuário |
| Langdock | SaaS no Azure na UE; tenant único e local para grandes contratos | Multimodelo, hospedado na UE, suas próprias chaves | Proprietária | Entrada: SAML e SCIM em cada plano · Auditoria: API, 90 dias · Gasto: limites por workspace, pessoa, grupo, agente e fluxo de trabalho |
| Dust | Nuvem da Dust, região EUA ou UE; nenhuma auto-hospedagem | Vários provedores | Proprietária | Entrada: não verificado para este guia · Auditoria: à prova de adulteração no Enterprise · Gasto: créditos por pessoa, grupo e chave de API |
| deepset Haystack Enterprise Platform | Nuvem, auto-hospedado, isolado de rede ou STACKIT | Qualquer | Plataforma proprietária; framework Haystack Apache-2.0 | Controle de acesso e observabilidade; detalhes via vendas |
| n8n | Auto-hospedado ou n8n Cloud em Frankfurt | Muitos, incluindo Ollama | Sustainable Use License: uso empresarial interno, não comercial ou pessoal; recursos pagos precisam de uma chave de licença que contata o servidor de licenças do n8n diariamente | Entrada: SSO em planos pagos · Auditoria: transmissão de registros no Enterprise · Gasto: cotas de execução por plano |
| Viktor | Nuvem do Viktor, hospedada nos EUA por padrão | Modelos OpenAI, Anthropic, Google e xAI, ou sua própria chave OpenRouter | Proprietária | Entrada: SAML SSO · Auditoria: registros de auditoria no Enterprise · Gasto: fundo de créditos com um teto mensal de recarga, tetos por usuário no Enterprise |
| Sauna | Nuvem da Sauna; infraestrutura nos EUA para clientes dos EUA | Seu próprio modelo Lite, ou todos os modelos a partir do plano Basic | Proprietária | Entrada: e-mail ou Google · Auditoria: não declarado · Gasto: créditos por plano |
| OpenAI dots | Nuvem da OpenAI; o plano Pro não era oferecido no EEE, Suíça ou Reino Unido no lançamento | Apenas OpenAI | Proprietária | Entrada: contas ChatGPT · Auditoria: não declarado para dots · Gasto: incluído no plano |
| Grok Bot | Nuvem xAI | Serviço Grok Bot | Proprietária | Enterprise: registros de auditoria, exportação OpenTelemetry, lista de permissões MCP, SCIM; veja [escopo atual](grok-bot.md) |
| OpenAI Frontier | Localmente, sua nuvem ou a da OpenAI | OpenAI | Proprietária | Entrada, auditoria e gasto: não declarado publicamente; permissões por agente e painéis anunciados |
| Microsoft Agent 365 | Nuvem da Microsoft | Através dos agentes que ele governa | Proprietária | Entrada: Entra ID · Auditoria: Purview · Gasto: licenciamento Microsoft 365 |
| Claude Managed Agents | Nuvem da Anthropic | Apenas Claude | Proprietária | Entrada: chaves de API Anthropic · Auditoria: não declarado · Gasto: tokens mais uma taxa por hora de sessão, limites de organização |
| OpenClaw / NemoClaw | Sua máquina ou servidor | Muitos | Código aberto; NemoClaw é a distribuição da NVIDIA | Entrada, auditoria e controle de acesso: mínimos no OpenClaw; acrescentados pelo NemoClaw |
| Wonderful | SaaS multiorganização, tenant único, sua nuvem, ou local isolado de rede | Roteado por tarefa pela plataforma | Proprietária; agentes e configuração exportam via sua UI ou API | Entrada: não declarado em suas páginas · Auditoria: registros de auditoria em seu AI Gateway · Gasto: tetos de orçamento por equipe |

Dify, n8n, Onyx, Open WebUI, LibreChat e deepset também executam em seus próprios servidores, e a Wonderful oferece implantação local isolada de rede. O LibreChat também mantém todas as quatro respostas com você; o AgenticOS acrescenta um orçamento por agente verificado antes de cada requisição ao modelo, aprovações decididas por outras pessoas e muitas organizações em uma implantação.

Executar o AgenticOS você mesmo não torna cada modelo, analisador ou ferramenta local. Cada serviço externo é um que você acrescenta; veja [o que sai por padrão](../data-protection.md#nothing-leaves-by-default).

## Limites de gasto são comuns; onde eles se aplicam, não { #spend-limits-are-common-where-they-apply-is-not }

Limites de gasto sozinhos não distinguem mais um produto. O Claude Tag limita o gasto por organização e canal do Slack, o Notion por membro, o Hermes Business por membro de equipe, o Amazon Quick por usuário, o LiteLLM por chave, equipe e etiqueta, o Kortix por workspace, o Onyx por workspace ou usuário, o Dust por pessoa e grupo, e o Langdock até por agente, em seu SaaS pago.

O que o AgenticOS combina é um [orçamento por agente](../governance.md#budgets), verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request) qualquer que seja o provedor e canal de onde a requisição vem, com [trabalho delegado](../governance.md#delegation-spends-the-parents-budget) cobrado do agente delegante, no produto gratuito de código aberto em seus próprios servidores, e registrado no mesmo registro de auditoria que [aprovações](../governance.md#approvals).

## Código aberto, com condições { #open-source-with-conditions }

A maioria dos rivais de código aberto anexa condições: Apache modificada (Dify, FastGPT), a Sustainable Use License (n8n), a Elastic License 2.0 (Kortix desde fevereiro de 2026), licenças personalizadas (LobeHub, Open WebUI) ou diretórios empresariais (Onyx, LiteLLM, Langfuse). O AgenticOS é Apache-2.0, sem nada reservado. [Termos de licença comparados](licence-terms.md) cita as cláusulas.

## O que o AgenticOS traz para cada comparação { #what-agenticos-brings-to-every-comparison }

Estes percorrem cada guia, então são declarados uma vez aqui.

- **A implantação é sua.** Ela executa em seu hardware com seu próprio Postgres e armazenamento, e uma instalação nova não envia prompts nem documentos para lugar algum; diagnósticos de implantação estão ligados por padrão e podem ser desligados. Uma configuração totalmente local é possível, com modelos de chat locais, embeddings locais e análise local. Veja [o que sai por padrão](../data-protection.md#nothing-leaves-by-default).
- **Qualquer modelo, trocado em um lugar.** [28 provedores](../models.md#providers) ficam atrás de um [perfil de modelo](../models.md#a-model-profile) com [alternativas de contingência (fallback)](../models.md#fallbacks). Altere o perfil e cada agente que o usa é atualizado, sem republicação.
- **Um agente é um documento versionado.** Publicar congela uma [versão](../concepts.md#version), [ambientes](../environments.md#what-an-environment-is) apontam para versões, e a especificação (spec) [exporta como YAML](../features.md#exportable-into-your-own-repository) para seu próprio repositório git.
- **Governança está no produto de código aberto.** [Orçamentos](../governance.md#enforcement-is-before-the-request) são verificados antes de cada requisição ao modelo. [Aprovações](../governance.md#approvals) deixam uma execução em espera até alguém decidir. O [registro de auditoria](../governance.md#audit) é à prova de adulteração. Nada disso espera por um nível empresarial.
- **Muitas equipes, uma implantação.** Organizações são tenants, isoladas no esquema. O [modelo de permissões](../permissions.md#the-built-in-roles) tem seis papéis e concessões por recurso. [OIDC single sign-on, LDAP e Kerberos](../directory.md#signing-in-with-a-directory-account) mapeiam grupos de diretório para papéis.
- **Um agente, cada superfície.** O mesmo agente publicado responde em chat web, um widget, uma página hospedada, a API HTTP, um WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail e iMessage, atende [chamadas telefônicas](../voice.md#telephone-calls), e outros agentes têm acesso a ele via [A2A](../channels.md#a2a). Veja [superfícies](../channels.md).
- **Apps desktop e de telefone.** O [app desktop](../desktop.md) acrescenta pergunta rápida, trabalho em uma pasta aprovada em seu computador e agentes de codificação locais como Claude Code e Codex. O [app de telefone](../mobile.md) mostra aprovações pendentes em um widget e recebe compartilhamentos de outros apps.
- **Testado antes de ser lançado.** [Execuções de avaliação](../evals.md) pontuam uma versão em relação a um conjunto de dados (dataset) versionado e uma linha de base, [suítes](../evals.md#suites) podem bloquear a promoção, e o [assistente de autoria](../authoring.md) propõe alterações a partir de evidências.
- **Pessoas e agentes em um lugar.** Um [projeto](../projects.md) dá a uma equipe e seus agentes arquivos, instruções e chats compartilhados, e o [agente de codificação](../reference/capabilities.md#coding-agent) entrega trabalho de software ao Claude Code ou Codex em uma sandbox. [O AgenticOS é um servidor MCP](../mcp.md#agenticos-as-an-mcp-server) também, então essas ferramentas podem listar e executar os agentes da empresa.
- **Extensível em código.** Uma [capacidade](../howto/add-capability.md) é Python tipado, e [qualquer servidor MCP](../mcp.md) conecta por URL. A configuração só pode ter acesso ao que o código registrou.
- **Nenhuma taxa por assento.** Você paga seus provedores de modelo diretamente e executa a infraestrutura. A Vstorm oferece ajuda de implementação como um acordo separado; veja [operação e implementação](../rollout.md).

## O que o AgenticOS ainda não faz { #what-agenticos-does-not-do-yet }

Uma comparação que esconde suas próprias lacunas é um anúncio. Confira estas em relação aos seus requisitos antes de um piloto.

- Papéis são os seis embutidos; papéis personalizados ainda não estão disponíveis.
- A entrada ainda não tem SAML nem SCIM; SAML funciona através de um intermediário de identidade como Keycloak. Veja [o que a entrada por diretório ainda não faz](../directory.md#what-this-does-not-do-yet).
- Não há painel de rastreamentos nem reranker (reordenador). Histórico de execuções, custo e resultados de avaliação existem, e rastreamentos exportam para o Logfire. Veja [onde ele não está concluído](index.md#where-this-one-is-not-finished).
- Não há canal WhatsApp. Chamadas telefônicas precisam de seu próprio número Twilio.
- Não há marketplace de plugins ou nós da comunidade, e menos conectores prontos do que as maiores suítes.
- Não há certificações de segurança para um serviço gerenciado: você certifica sua própria implantação, e a [página de segurança](../security.md) mapeia seus controles.
- O AgenticOS agora inclui uma tela visual de fluxo de trabalho com etapas tipadas, ramificações e laços. Compare os tipos de nó e integrações necessários, em vez de presumir que qualquer tela cobre os mesmos trabalhos.
- Um vínculo MCP definido como `writes` confia nas próprias marcas de somente leitura do servidor, então uma ferramenta que ele rotula erroneamente como somente leitura executa sem perguntar; `all` segura cada chamada. Veja [o que o MCP não lhe dá](../mcp.md#what-mcp-does-not-get-you).
- OpenShift não é validado. Um [gráfico Helm do Kubernetes](../kubernetes.md) mantido implanta a API, o worker e o console com serviços de dados externos; Docker Compose permanece o caminho de host único.
- Você o opera, ou concorda a operação com a Vstorm ou outro parceiro.

## Um teste compartilhado { #a-shared-trial }

Use o cenário de teste do [primeiro agente de documentos](../howto/first-document-agent.md) em ambos os produtos. Faça a pergunta suportada e a pergunta de política ausente. Altere o proprietário da solicitação, reprocesse a fonte e repita. Guarde as respostas e configuração reais, incluindo falhas.

Registre a versão do produto ou plano de serviço, modelo, processamento de fonte, identidade, acesso a ferramentas, configuração de aprovação, canal, custo e proprietário da operação. Comece apenas com recuperação. Se uma ação de ferramenta importar, concorde uma ação de teste inofensiva e sua aprovação esperada antes de acrescentá-la.

## O que a evidência significa { #what-the-evidence-means }

Uma descrição de fornecedor estabelece uma opção documentada, não sua qualidade em sua carga de trabalho. Nenhuma conta de concorrente foi testada para estes guias. Comportamento não testado permanece desconhecido em vez de virar uma marca de recurso ausente. Preços e conteúdos de planos mudam frequentemente, então confirme-os na página vinculada antes de citá-los.

Para um teste publicado, relate as entradas exatas, saídas reais, tentativas falhadas e configuração. Separe uso de modelo de infraestrutura, implementação e operação contínua. Confira [licenças](../licenses.md), termos do provedor e a edição que você implantaria.

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é código aberto? { #is-agenticos-open-source }

Sim. O AgenticOS é licenciado sob Apache-2.0 e executa em sua própria infraestrutura com Docker Compose. Alguns componentes incluídos carregam suas próprias licenças, listadas na página de [licenças](../licenses.md).

### O AgenticOS é uma alternativa auto-hospedada ao ChatGPT Enterprise ou Claude Enterprise? { #is-agenticos-a-self-hosted-alternative-to-chatgpt-enterprise-or-claude-enterprise }

Para agentes que sua organização possui, sim. Ele executa agentes em qualquer um de 28 provedores de modelo, OpenAI e Anthropic incluídos, com orçamentos, aprovações e registros de auditoria em cada implantação. Ele não é um assistente pessoal para cada funcionário; veja os guias [ChatGPT](chatgpt.md) e [Claude](claude-apps.md).

### Quanto custa o AgenticOS? { #how-much-does-agenticos-cost }

Não há licença nem taxa por assento. Você paga seus provedores de modelo às suas próprias taxas e executa a infraestrutura: [4 vCPU e 8 GB de RAM](../deploy.md) o executa. Ajuda de implementação da Vstorm é acordada separadamente.

### Qual comparação devo ler primeiro? { #which-comparison-should-i-read-first }

Comece a partir do tipo de produto que você está ponderando: um app assistente, um construtor em uma suíte em nuvem, um construtor auto-hospedado, um serviço de colega de IA, uma plataforma com entrega assistida ou um agente de codificação. A [tabela no topo](#pick-the-guide-for-your-decision) aponta para cada guia.

### O AgenticOS é o mesmo que Agno AgentOS ou outros produtos "agent OS"? { #is-agenticos-the-same-as-agno-agentos-or-other-agent-os-products }

Não. Em 2026 "agent OS" e "agentic OS" são usados por muitos fornecedores, incluindo Agno, Kortix, aiXplain e outros. O AgenticOS é a plataforma Apache-2.0 mantida pela Vstorm em github.com/vstorm-co/agenticos. Veja [AgenticOS vs Agno AgentOS](agno.md).

### Quais plataformas de código aberto estão mais próximas do AgenticOS? { #which-open-source-platforms-are-closest-to-agenticos }

Kortix CompanyOS e LobeHub descrevem a mesma ideia de agentes trabalhando nos canais de uma empresa, Onyx, Open WebUI e LibreChat são os chats auto-hospedados que a TI frequentemente implanta primeiro, e OpenAgents coordena agentes de muitos runtimes. A [tabela no topo](#pick-the-guide-for-your-decision) vincula um guia para cada um.

## Outros pontos de partida { #other-starting-points }

Uma biblioteca como [Pydantic AI](https://ai.pydantic.dev/) se encaixa em um agente embutido em sua própria aplicação; o AgenticOS executa sobre ela e acrescenta a aplicação para configurar e operar agentes. [OpenClaw](https://github.com/openclaw/openclaw) documenta implantações pessoais e de equipe compartilhada. [Lindy](https://www.lindy.ai/) oferece um serviço de colega de IA. Estes são candidatos adicionais, não produtos descartados aqui.

Comece com a [tarefa de documento](../howto/first-document-agent.md), depois revise [operação e implementação](../rollout.md). Os mantenedores do AgenticOS são donos destes guias.

[Muse](muse.md) · [Claude Duet](claude-duet.md) — Fontes verificadas em 2 de novembro de 2026; linha de base do AgenticOS v1.35.0.

[AgenticOS vs OpenBot](openbot.md)
