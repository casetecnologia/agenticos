---
source_sha: "041b493e450a"
title: "AgenticOS vs Open WebUI e LibreChat"
seo_title: "AgenticOS vs Open WebUI e LibreChat: interface de chat ou agentes"
description: "Compare Open WebUI, LibreChat e AgenticOS: um chat da empresa auto-hospedado contra uma plataforma para agentes governados, licenças, orçamentos, aprovações e canais."
---

# AgenticOS vs Open WebUI e LibreChat { #agenticos-vs-open-webui-and-librechat }

Open WebUI e LibreChat são as interfaces de chat auto-hospedadas que as equipes de TI geralmente implantam primeiro, para que os funcionários parem de colar dados da empresa em contas pessoais de IA. Ambas são maduras, conectam-se a muitos modelos e acrescentam ferramentas, conhecimento e agentes. O AgenticOS responde a uma pergunta diferente: não "qual janela de chat damos às pessoas", mas "quais agentes a empresa possui, quem é responsável por eles e quanto eles podem gastar".

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo: os repositórios públicos, arquivos de licença e documentação do Open WebUI e do LibreChat, não implantações testadas.

## Em resumo { #at-a-glance }

| Área | Open WebUI | LibreChat | AgenticOS |
| --- | --- | --- | --- |
| O que é | Uma interface de IA auto-hospedada com RBAC, grupos, ferramentas e RAG | Um "clone aprimorado do ChatGPT" com agentes, MCP e skills (habilidades) | Uma plataforma para agentes da empresa versionados, fluxos de trabalho (workflows), aplicativos e tabelas |
| Licença | BSD-3 com uma cláusula de marca: alterar a marca é permitido até 50 usuários em 30 dias, depois exige uma licença enterprise | MIT; seu painel administrativo (papéis personalizados, grupos) é AGPL-3.0 | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Proprietário | Open WebUI Inc. | ClickHouse, desde novembro de 2025 | Vstorm |
| Entrada | OIDC, LDAP e SCIM incluídos | OIDC, SAML e LDAP | OIDC SSO, LDAP e Kerberos; ainda sem SAML ou SCIM |
| Controle de gasto | Não descrito | Um saldo de tokens por usuário | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovações | Não descritas | Confirmadas pelo usuário | Aprovação por capacidade (capability), ferramenta e conexão MCP, decidida pelas pessoas que você escolher |
| Ciclo de vida do agente | Modelos e predefinições | Agentes com listas de controle de acesso | Versões publicadas, ambientes, execuções (runs) de avaliação e exportação YAML |
| Canais | Apenas web; sem bots em ferramentas de mensagens externas | Web; Slack em beta | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Tenancy | Uma organização | Isolamento de tenant (organização) por meio de uma configuração de proxy | Muitas organizações em uma implantação |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Uma janela de chat não é um agente que a empresa possui { #a-chat-window-is-not-an-agent-the-company-owns }

Ambas as interfaces de chat permitem que uma pessoa escolha um modelo ou uma predefinição e converse com ele. No AgenticOS, um agente tem um proprietário, uma [versão publicada](../concepts.md#version), [ambientes](../environments.md#what-an-environment-is), [execuções de avaliação](../evals.md) contra um conjunto de dados (dataset) versionado e uma especificação (spec) que [exporta como YAML](../features.md#exportable-into-your-own-repository). Quando o agente muda, você pode dizer quem o mudou, testá-lo antes de publicar e reverter.

### Gasto e aprovações por agente { #spend-and-approvals-per-agent }

Um [orçamento](../governance.md#budgets) do AgenticOS para a próxima requisição ao modelo de um agente quando seu teto ou o da organização é atingido; o LibreChat conta um saldo por usuário, e o Open WebUI não descreve um teto de gasto. Uma chamada de ferramenta pode esperar por uma [aprovação](../governance.md#approvals) de alguém que não seja a pessoa no chat, e cada decisão fica no [registro de auditoria à prova de adulteração](../governance.md#audit).

### O mesmo agente onde as pessoas já trabalham { #the-same-agent-where-people-already-work }

Um agente publicado do AgenticOS responde no [Slack](../channels.md#slack), [Microsoft Teams](../channels.md#microsoft-teams), [e-mail](../channels.md#email), um [widget de site](../channels.md#the-website-widget) e pela [API HTTP](../channels.md#the-public-api), não apenas em sua própria interface web. Os aplicativos [desktop](../desktop.md) e de [celular](../mobile.md) acrescentam pergunta rápida e aprovações de onde você estiver.

### Termos de licença sem condições de marca { #licence-terms-without-branding-conditions }

A licença do Open WebUI proíbe alterar sua marca acima de 50 usuários em um período de 30 dias sem uma licença enterprise. O núcleo do LibreChat é MIT, mas o painel administrativo que contém papéis personalizados e grupos é AGPL-3.0. O AgenticOS é Apache-2.0. Veja [termos de licença comparados](licence-terms.md).

## Quando o Open WebUI ou o LibreChat é a melhor opção { #when-open-webui-or-librechat-is-the-better-fit }

- Você precisa de um chat da empresa com escolha de modelo para cada funcionário, e agentes com proprietários e orçamentos ainda não são o objetivo.
- Você precisa de SAML ou SCIM hoje. O Open WebUI inclui SCIM e o LibreChat inclui SAML; o AgenticOS ainda não tem nenhum dos dois.
- Seus usuários executam modelos locais por meio do Ollama e valorizam a grande comunidade em torno dessas interfaces.

Os dois também podem coexistir: mantenha uma interface de chat para o uso diário e execute agentes da empresa no AgenticOS, acessíveis por sua [API HTTP](../channels.md#the-public-api) e como um [servidor MCP](../mcp.md#agenticos-as-an-mcp-server).

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Escolha uma tarefa que muda algo, como registrar um chamado. Configure-a nos dois produtos, entregue-a a duas equipes, exija a aprovação de uma segunda pessoa e limite seu gasto. Depois, mude as instruções e verifique quem pode ver o que mudou e quando. Registre os resultados com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é um ChatGPT auto-hospedado como o Open WebUI? { #is-agenticos-a-self-hosted-chatgpt-like-open-webui }

Ele inclui chat web, mas é construído em torno de agentes da empresa: cada um com um proprietário, versões, um orçamento, aprovações e canais. Open WebUI e LibreChat são construídos em torno da própria interface de chat.

### Posso manter o Open WebUI e acrescentar o AgenticOS? { #can-i-keep-open-webui-and-add-agenticos }

Sim. Muitas equipes mantêm uma interface de chat e executam agentes governados ao lado dela. Os agentes do AgenticOS respondem pela API HTTP, Slack, Teams e as outras superfícies, e o AgenticOS também é um servidor MCP.

### Qual licença é mais permissiva? { #which-licence-is-more-permissive }

O próprio código do AgenticOS é Apache-2.0, sem diretório enterprise nem cláusula de marca; os componentes incluídos mantêm suas próprias licenças, e o analisador de PDF padrão é AGPL-3.0 ([detalhes](../licenses.md#the-agpl-component)). O núcleo do LibreChat é MIT com um painel administrativo AGPL-3.0. A licença BSD-3 do Open WebUI acrescenta uma cláusula de marca acima de 50 usuários.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs uma stack própria (DIY)](diy-stack.md) · [AgenticOS vs Onyx](onyx.md) · [AgenticOS vs LobeHub](lobehub.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Repositório do Open WebUI](https://github.com/open-webui/open-webui) e [licença](https://docs.openwebui.com/license): recursos, opções de entrada e a cláusula de marca.
- [Repositório do LibreChat](https://github.com/LibreChat-AI/LibreChat): agentes, MCP, opções de entrada e o painel administrativo AGPL-3.0.
- [Configurações de saldo do LibreChat](https://www.librechat.ai/docs/configuration/librechat_yaml/object_structure/balance): saldo de tokens por usuário.
- [ClickHouse adquire o LibreChat](https://clickhouse.com/blog/clickhouse-acquires-librechat): propriedade desde novembro de 2025.
