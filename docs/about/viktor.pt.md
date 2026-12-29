---
source_sha: "e7a398718c54"
title: "AgenticOS vs Viktor"
seo_title: "AgenticOS vs Viktor: uma alternativa auto-hospedada de colega de equipe de IA"
description: "O Viktor é um colega de equipe de IA por workspace do Slack ou Teams. Compare-o com o AgenticOS: muitos agentes governados, qualquer modelo e orçamentos por agente nos seus servidores."
---

# AgenticOS vs Viktor { #agenticos-vs-viktor }

O Viktor vende um colega de equipe de IA por workspace (espaço de trabalho) do Slack ou do Microsoft Teams, executado em sua nuvem e cobrado em créditos. O AgenticOS lhe dá quantos agentes você precisar, cada um com suas próprias instruções, modelo, ferramentas, conhecimento, orçamento e regras de acesso, em infraestrutura que você controla.

Se você quer um colega prestativo no chat até esta tarde, o Viktor é rápido de testar. Se você quer decidir o que cada agente pode fazer, quanto custa e onde os dados vivem, o AgenticOS lhe dá esse controle.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do Viktor: suas páginas públicas de produto, preços, segurança e enterprise e changelog (registro de mudanças), não uma conta testada nem um contrato negociado.

As afirmações de recursos do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação das fontes do fornecedor acima permanece inalterada; isto não é uma nova auditoria de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Viktor | AgenticOS |
| --- | --- | --- |
| O que você obtém | Um "funcionário de IA" compartilhado por workspace | Qualquer número de agentes, cada um uma especificação (spec) versionada |
| Onde executa | Nuvem do Viktor, hospedada nos EUA por padrão | Sua infraestrutura, com Docker Compose |
| Código-fonte | Proprietário | Apache-2.0 |
| Modelos | Modelos da OpenAI, Anthropic, Google e xAI em um seletor; sua própria chave OpenRouter | 28 provedores, incluindo Ollama e LiteLLM no seu próprio hardware |
| Conhecimento | Memória do workspace e ferramentas conectadas | Coleções de documentos no seu Postgres, com cinco conectores de sincronização |
| Superfícies | Slack, Teams, Discord, sua própria caixa de entrada de e-mail, web, aplicativos desktop e móveis, API | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Acesso | Nível do workspace; suas páginas diferem sobre acesso baseado em papéis | Seis papéis, 33 permissões e concessões (grants) por recurso, por organização |
| Controle de gasto | O fundo de créditos com um teto mensal de recargas automáticas; tetos por usuário no Enterprise | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Preços | Gratuito com até $100 de créditos; Team $100 por mês por 40.000 créditos compartilhados; Enterprise personalizado | Sem taxa de licença; você paga provedores de modelo e infraestrutura |
| Evidência de conformidade | SOC 2 Type 1; Type II e ISO 27001 em andamento | Seus controles na sua infraestrutura; veja [segurança](../security.md) |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Muitos agentes, cada um com um trabalho { #many-agents-each-with-a-job }

O Viktor é um colega de equipe que o workspace inteiro compartilha. No AgenticOS, cada agente é construído para sua própria tarefa, como um agente de políticas de RH, um assistente de vendas ou um agente de triagem de suporte. Cada um tem suas próprias instruções, [capacidades (capabilities)](../reference/capabilities.md), coleções de conhecimento e orçamento.

A spec de um agente é [versionada na publicação](../concepts.md#version) e [exporta como YAML](../features.md#exportable-into-your-own-repository) para o seu repositório git. [Ambientes](../environments.md#what-an-environment-is) nomeados permitem testar uma versão em homologação (staging) antes de a produção responder com ela.

### Acesso decidido por agente e por pessoa { #access-decided-per-agent-and-per-person }

As perguntas frequentes da página inicial do Viktor, verificadas em 21 de outubro de 2026, dizem que todos os membros da equipe em um plano compartilham uma instância e um contexto do Viktor, e que uma ferramenta conectada pode ser compartilhada com a equipe inteira ou, em workspaces do Slack, mantida privada. Sua página enterprise lista acesso baseado em papéis. Pergunte qual se aplica ao seu contrato.

No AgenticOS, o acesso vem do [catálogo de permissões](../permissions.md#the-built-in-roles), e [concessões](../permissions.md#layer-3-visibility-and-grants) compartilham um agente, skill (habilidade) ou coleção com uma pessoa ou um grupo. Um vínculo MCP pode usar [a própria conta de cada pessoa](../mcp.md#whose-account-a-binding-speaks-through) em vez de um login compartilhado. Um usuário vinculado do Slack executa [em nome próprio](../channels.md#slack).

### Um orçamento por agente, não apenas um fundo de créditos { #a-budget-per-agent-not-only-a-credit-pool }

O Viktor cobra um fundo de créditos do workspace e afirma que os créditos correspondem ao que os provedores de modelo cobram. O AgenticOS não tem créditos. Cada agente tem um [orçamento mensal](../governance.md#budgets) verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request). Uma execução (run) que falhou ainda registra seu gasto, e um [alerta](../governance.md#alerts) avisa as pessoas que você escolher quando um agente atinge seu teto.

### Seus dados permanecem onde você os coloca { #your-data-stays-where-you-put-it }

O Viktor é hospedado nos EUA. Suas páginas diferem sobre residência na UE e retenção configurável, portanto confirme ambas por escrito. O AgenticOS armazena conversas, documentos e vetores no [seu próprio Postgres](../data-protection.md#where-personal-data-lives). Você define a [retenção por classe](../governance.md#retention). Com um modelo local, nada precisa sair da sua rede.

### Conhecimento que você pode inspecionar { #knowledge-you-can-inspect }

O Viktor aprende com conversas e ferramentas conectadas. O AgenticOS acrescenta coleções de documentos gerenciadas: você escolhe o [analisador (parser)](../file-processing.md#parser-selection-rag) e a [divisão em trechos (chunking)](../file-processing.md#chunking-configuration) por coleção. Você pode sincronizar do Google Drive, S3, SharePoint ou OneDrive, um site ou um repositório git. Uma sincronização [remove documentos](../howto/configure-sync-sources.md#what-a-sync-removes) que a fonte não lista mais.

## Quando o Viktor é suficiente { #when-viktor-is-enough }

- Você quer um assistente no Slack ou no Teams sem infraestrutura para executar.
- Seu catálogo de mais de 9.800 ferramentas e sua sandbox de código cobrem suas tarefas.
- Cobrança por créditos e hospedagem nos EUA atendem aos seus requisitos.
- Você quer um colega de equipe que começa a trabalhar em minutos sem ninguém executar um servidor, com milhares de integrações prontas. O AgenticOS também cobre [Microsoft Teams](../channels.md#microsoft-teams), [e-mail](../channels.md#email) e [chamadas telefônicas](../voice.md#telephone-calls), mas você o implanta e opera.

## Teste uma pergunta do manual { #try-one-handbook-question }

Use a [cenário de teste de documentos compartilhado](../howto/first-document-agent.md). Compare acesso à fonte, a resposta real, uma pergunta sobre política ausente e uma atualização da fonte. Verifique qual identidade pode recuperar a fonte e como o acesso é removido quando alguém sai.

Depois, execute um segundo agente para uma equipe diferente em cada produto. Verifique se ele pode ver as integrações e a memória da primeira equipe. Esse segundo agente é onde um colega de equipe de workspace e uma plataforma de agentes mais diferem. Registre o resultado com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa ao Viktor? { #is-agenticos-an-alternative-to-viktor }

Sim, se você quer mais do que um assistente compartilhado. O AgenticOS executa muitos agentes, cada um com suas próprias instruções, acesso, conhecimento e orçamento, na sua própria infraestrutura. O Viktor é mais rápido de começar no Slack ou no Teams e executa em sua própria nuvem.

### O AgenticOS pode responder no Slack como o Viktor? { #can-agenticos-answer-in-slack-like-viktor }

Sim. Um agente publicado responde no Slack, e um usuário vinculado executa em nome próprio. O AgenticOS também responde no Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, um widget de site, uma página hospedada e a API HTTP, e recebe chamadas telefônicas.

### Como os preços se comparam? { #how-does-pricing-compare }

O Viktor vende créditos de workspace: Team é $100 por mês por 40.000, compartilhados em todo o workspace. O AgenticOS não tem taxa de licença: você paga os provedores de modelo diretamente, e cada agente tem seu próprio orçamento mensal.

### Onde os dados são armazenados? { #where-is-the-data-stored }

O Viktor diz que é hospedado nos EUA por padrão, com residência na UE oferecida em contratos Enterprise em uma página e em seu roteiro em outra. O AgenticOS armazena conversas, documentos e vetores no seu próprio Postgres, onde quer que você o implante.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Claude](claude-apps.md) · [AgenticOS vs ChatGPT](chatgpt.md) · [AgenticOS vs Wonderful](wonderful.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Página de produto e perguntas frequentes do Viktor](https://viktor.com/): posicionamento, instância de workspace compartilhada, integrações compartilhadas com a equipe ou mantidas privadas, acesso no nível do workspace.
- [Preços](https://viktor.com/pricing): planos de créditos Free, Team e Enterprise, tetos de gasto, sem taxa por assento.
- [Segurança](https://viktor.com/security): hospedagem nos EUA por padrão, SOC 2 Type 1, ISO 27001 em andamento, SAML SSO.
- [Enterprise](https://www.viktor.com/enterprise): identidade herdada do Slack ou do Teams, residência na UE e retenção no roteiro.
- [Changelog](https://www.viktor.com/changelog): chaves OpenRouter, modelos no seletor, Discord e e-mail.
