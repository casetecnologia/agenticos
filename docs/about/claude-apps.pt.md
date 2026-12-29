---
source_sha: "83f682984d07"
title: "AgenticOS vs Claude"
seo_title: "AgenticOS vs Claude Team e Enterprise: agentes que você possui"
description: "Compare Claude Team e Enterprise com o AgenticOS: agentes auto-hospedados no Claude ou em qualquer modelo, orçamentos por agente, aprovações, registros de auditoria e nenhuma taxa por assento."
---

# AgenticOS vs Claude { #agenticos-vs-claude }

Claude Team e Claude Enterprise dão a cada funcionário o assistente da Anthropic: chat, Projects, Research, Cowork, conectores, skills e suplementos do Office, em modelos Claude, na nuvem da Anthropic. O AgenticOS constrói agentes para sua organização, não assentos para seus funcionários. Cada agente tem seu próprio trabalho, modelo, conhecimento, orçamento e regras de acesso, e responde em seu site, em suas ferramentas de chat e através de sua API.

Eles não são uma escolha excludente. O AgenticOS pode executar modelos Claude através da API Anthropic ou do Amazon Bedrock, então uma assinatura Claude e uma implantação AgenticOS frequentemente ficam lado a lado.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do Claude: páginas de preços, produto e Help Center da Anthropic para os planos Team e Enterprise, não uma conta testada.

As descrições das funcionalidades do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação de fontes do fornecedor acima está inalterada; isto não é uma auditoria nova de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Claude Team / Enterprise | AgenticOS |
| --- | --- | --- |
| Unidade de compra | Um assento por funcionário | Uma implantação; nenhuma taxa por assento |
| Onde executa | Nuvem da Anthropic | Sua infraestrutura |
| Fonte | Proprietária | Apache-2.0 |
| Modelos | Apenas Claude | 28 provedores, Claude incluído, e modelos locais |
| O que você constrói | Projects, skills e plugins para pessoas que conversam | Agentes publicados, cada um uma especificação versionada |
| Quem o usa | Funcionários com um assento | Funcionários, clientes e sistemas, em mais de uma dúzia de superfícies |
| Superfícies | Web, desktop, móvel, Chrome, Microsoft 365, Slack através do Claude Tag em beta | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Controle de gasto | Tetos de gasto de organização e usuário | Um orçamento por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovações | O usuário atuante, ou um modo automático que a organização pode permitir | Uma execução fica em espera até uma pessoa com `approvals:decide` decidir |
| Registro de auditoria | Enterprise; 180 dias de eventos como CSV | Cada plano; à prova de adulteração, exportado como CSV ou JSONL |
| Preços | Team, 2 a 150 assentos: um assento Standard a $20 por mês anualmente ($25 mensalmente), um assento Premium a $100 ($125); Enterprise $20 por assento por mês mais uso às taxas de API, a partir de 20 assentos | Uso de modelo às taxas do seu provedor, mais infraestrutura |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Agentes para um trabalho, não assistentes para uma pessoa { #agents-for-a-job-not-assistants-for-a-person }

Claude Projects contêm instruções e conhecimento para as pessoas que conversam neles. Um agente do AgenticOS é um objeto publicado com seu próprio [histórico de versões](../concepts.md#version), [ambientes](../environments.md#what-an-environment-is) para testes e uma [exportação YAML](../features.md#exportable-into-your-own-repository) para seu repositório. O mesmo agente responde em [cada superfície](../channels.md), incluindo um [widget incorporável](../channels.md#the-website-widget) para visitantes anônimos e uma [página hospedada](../channels.md#a-hosted-page). Os apps da Anthropic não têm widget nem endpoint por assistente para o público.

### Qualquer modelo, e a opção de mantê-lo local { #any-model-and-the-option-to-keep-it-local }

Planos Claude usam apenas modelos Claude. O AgenticOS tem acesso a [28 provedores](../models.md#providers), incluindo Anthropic e Bedrock para Claude, além de OpenAI, Google, Mistral, e Ollama ou LiteLLM em seu próprio hardware. Um [perfil de modelo](../models.md#a-model-profile) com [alternativas de contingência](../models.md#fallbacks) permite que um agente se mova para outro modelo ou provedor sem republicação.

### Aprovação por alguém que não o solicitante { #approval-by-someone-other-than-the-requester }

No Cowork, a pessoa executando a tarefa aprova ações de escrita, ou liga a aprovação automática onde a organização permite. As páginas da Anthropic não descrevem uma aprovação roteada para outra pessoa. No AgenticOS uma ferramenta com trava de aprovação definida pelo autor do agente [deixa a execução em espera](../governance.md#approvals). O [alerta](../governance.md#alerts) vai para os membros que você escolhe, e apenas alguém com `approvals:decide` pode decidi-la, uma vez.

### Custo por agente, não por assento { #cost-per-agent-not-per-seat }

O Claude limita o gasto por organização e por usuário. Não há orçamento por agente, porque os apps não têm objeto agente. O AgenticOS dá a cada agente um [orçamento mensal](../governance.md#budgets) verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request). Você vê [quanto cada agente gastou](../governance.md#what-the-cost-screen-shows) e paga o provedor diretamente, sem taxa por assento.

### Controles empresariais sem um nível Enterprise { #enterprise-controls-without-an-enterprise-tier }

No Claude, registros de auditoria, acesso baseado em papel, SCIM, retenção personalizada e a Compliance API são apenas Enterprise, com um mínimo de 20 assentos. O AgenticOS fornece a maioria destes em cada implantação: um [registro de auditoria à prova de adulteração](../governance.md#audit), seis [papéis embutidos com concessões por recurso](../permissions.md#layer-3-visibility-and-grants), [mapeamentos de grupos de diretório](../directory.md#directory-group-mappings) e [retenção por classe de dados](../governance.md#retention). Papéis personalizados e SCIM ainda não estão disponíveis; veja [as lacunas](comparison.md#what-agenticos-does-not-do-yet).

### Conhecimento que você pode ajustar { #knowledge-you-can-tune }

Claude Projects mudam para recuperação automaticamente conforme o conhecimento do projeto cresce, e não expõem configurações. No AgenticOS você escolhe o [analisador](../file-processing.md#parser-selection-rag), a [divisão em trechos](../file-processing.md#chunking-configuration), OCR e descrição de imagem por coleção. Documentos e vetores ficam em [seu Postgres](../file-processing.md#vector-storage), e [conectores de sincronização](../howto/configure-sync-sources.md#what-a-sync-removes) mantêm coleções atualizadas.

## Quando apenas o Claude basta { #when-claude-alone-is-enough }

- Você quer um assistente forte para cada funcionário sem nada para operar.
- Cowork, Claude Code, Microsoft 365 e Chrome sob um assento cobrem suas necessidades.
- Você precisa das certificações da Anthropic, chaves gerenciadas pelo cliente ou suas integrações de parceiros da Compliance API.
- Você precisa de SAML ou SCIM hoje. O AgenticOS oferece OIDC, LDAP e Kerberos, mas ainda não SAML ou SCIM.

## Use-os juntos { #use-them-together }

Mantenha o Claude para o trabalho cotidiano dos funcionários. Use o AgenticOS para os agentes que precisam de um proprietário, um orçamento, uma etapa de aprovação ou uma superfície pública. Adicione um perfil de modelo Anthropic e publique o agente: um widget de suporte, um bot do Telegram, um agente interno de políticas. Cada um destes executa em modelos Claude sob sua própria governança. O [agente de codificação](../reference/capabilities.md#coding-agent) entrega trabalho de software ao Claude Code em uma sandbox, e como [o AgenticOS é um servidor MCP](../mcp.md#agenticos-as-an-mcp-server), Claude Code e Claude Desktop podem listar e executar seus agentes.

## Experimente uma pergunta do manual { #try-one-handbook-question }

Coloque o [cenário de teste de documento compartilhado](../howto/first-document-agent.md) em um Claude Project e em uma coleção do AgenticOS, ambos no mesmo modelo Claude. Faça as perguntas suportada e de política ausente, depois dê a mesma resposta a alguém fora da organização. Com o Claude isso precisa de um assento; com o AgenticOS é um link de [página hospedada](../channels.md#a-hosted-page). Registre o que cada um permite com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS pode usar modelos Claude? { #can-agenticos-use-claude-models }

Sim. Adicione um perfil de modelo para a API Anthropic ou Amazon Bedrock, e qualquer agente pode executar no Claude. Você paga a Anthropic ou a AWS às suas taxas de API.

### O AgenticOS é uma alternativa auto-hospedada ao Claude Enterprise? { #is-agenticos-a-self-hosted-alternative-to-claude-enterprise }

Para agentes que sua organização publica, sim. Ele executa em sua infraestrutura com orçamentos por agente, aprovações, papéis e um registro de auditoria à prova de adulteração. Ele não substitui o Claude como assistente pessoal para cada funcionário.

### O AgenticOS cobra por assento? { #does-agenticos-charge-per-seat }

Não. Não há taxa por assento nem de licença. O Claude Team começa em $20 por assento por mês cobrado anualmente, e o Claude Enterprise acrescenta uso às taxas de API à sua taxa por assento.

### Pessoas fora da empresa podem usar um agente do AgenticOS? { #can-people-outside-the-company-use-an-agenticos-agent }

Sim. Um agente responde através de um widget de site, um link de página hospedada, a API HTTP, Slack, Telegram ou Mattermost, sem assento necessário.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs ChatGPT](chatgpt.md) · [AgenticOS vs Claude Code](claude-code.md) · [AgenticOS vs Gemini Enterprise](gemini-enterprise.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Preços do Claude](https://claude.com/pricing): preços de assento Team e Enterprise e a lista de recursos Enterprise.
- [O que é o plano Enterprise](https://support.claude.com/en/articles/9797531-what-is-the-enterprise-plan): uso cobrado às taxas de API, assentos mínimos.
- [O que é o plano Team](https://support.claude.com/en/articles/9266767-what-is-the-team-plan): assentos Standard e Premium, 2 a 150 membros, SSO e tetos de gasto.
- [Registros de auditoria](https://support.claude.com/en/articles/9970975-access-audit-logs): apenas Enterprise, exportação de 180 dias.
- [Acesso a modelos](https://support.claude.com/en/articles/15694740-manage-model-access-for-your-organization): apenas modelos Claude.
- [Cowork em Team e Enterprise](https://support.claude.com/en/articles/13455879-use-claude-cowork-on-team-and-enterprise-plans): aprovações e controles de administrador.
- [RAG para Projects](https://support.claude.com/en/articles/11473015-retrieval-augmented-generation-rag-for-projects): recuperação automática de projeto.
- [Apresentando o Claude Tag](https://www.anthropic.com/news/introducing-claude-tag): beta no Slack para Team e Enterprise.
