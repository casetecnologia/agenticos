---
source_sha: "be4cedd13c05"
title: "AgenticOS vs Dust"
seo_title: "AgenticOS vs Dust: agentes hospedados ou agentes nos seus servidores"
description: "Compare o Dust e o AgenticOS: um SaaS francês para agentes da empresa contra uma plataforma Apache-2.0 que você hospeda. Hospedagem, limites de gasto, auditoria, canais e preços."
---

# AgenticOS vs Dust { #agenticos-vs-dust }

O Dust se chama de um sistema operacional multiplayer para IA corporativa: agentes que trabalham sobre dados da empresa, com MCP como cliente e servidor e agentes no Slack, Microsoft Teams, e-mail e Zendesk. É um serviço hospedado em uma região dos EUA ou da UE, com hospedagem de tenant (organização) único no Enterprise. O AgenticOS oferece agentes para o mesmo comprador em infraestrutura que você executa, sob Apache-2.0, sem taxa por assento.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do Dust: seu site, página de preços, documentação de administrador e cobertura da imprensa de seu financiamento de maio de 2026, não um workspace (espaço de trabalho) testado.

## Em resumo { #at-a-glance }

| Área | Dust | AgenticOS |
| --- | --- | --- |
| O que é | Um workspace hospedado para agentes da empresa sobre dados da empresa | Uma plataforma para agentes da empresa, fluxos de trabalho (workflows), aplicativos e tabelas que você executa |
| Licença | Proprietária | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Nuvem do Dust, região dos EUA ou da UE; tenant único no Enterprise; sem auto-hospedagem | Sua infraestrutura, qualquer nuvem ou local (on-premises) |
| Modelos | Vários provedores | 28 provedores, incluindo locais |
| Controle de gasto | Limites de crédito por pessoa, grupo e chave de API, verificados antes de cada mensagem | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Auditoria | Auditoria à prova de adulteração no Enterprise | Registro de auditoria à prova de adulteração em toda implantação |
| MCP | Cliente e servidor | Cliente e [servidor](../mcp.md#agenticos-as-an-mcp-server) |
| Canais | Web, Slack, Microsoft Teams, e-mail, Zendesk | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Preços | Pro €24, Max €120 por usuário por mês com cobrança anual; Enterprise personalizado | Sem taxa de licença nem por assento; uso do modelo às tarifas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Hospedagem que você escolhe { #hosting-you-choose }

O Dust executa apenas em sua própria nuvem. O AgenticOS executa [onde você o implanta](../deploy.md), inclusive localmente e isolado da rede (air-gapped), com modelos locais se seus dados não puderem sair. Veja [o que sai por padrão](../data-protection.md#nothing-leaves-by-default).

### Limites no agente, não apenas na pessoa { #limits-on-the-agent-not-only-on-the-person }

O Dust limita créditos por pessoa, grupo e chave de API. O AgenticOS também limita cada agente: um [orçamento mensal](../governance.md#budgets) verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request), de modo que um agente que entra em laço ou é muito usado para no seu próprio teto sem bloquear ninguém mais.

### Governança no produto de código aberto { #governance-in-the-open-source-product }

O [registro de auditoria à prova de adulteração](../governance.md#audit), [aprovações](../governance.md#approvals), [entrada pelo diretório](../directory.md#signing-in-with-a-directory-account) e [muitas organizações](../concepts.md#organizations) estão em toda implantação do AgenticOS, não reservados para um contrato enterprise.

### Sem taxa por assento { #no-seat-fee }

O Dust cobra por usuário. O AgenticOS não cobra nada por usuário; você paga os provedores de modelo e executa a infraestrutura, você mesmo ou com a Vstorm.

## Quando o Dust é a melhor opção { #when-dust-is-the-better-fit }

- Você quer um serviço gerenciado que começa em minutos e não tem equipe para executar servidores.
- Seus conectores e sua integração com o Zendesk cobrem seus sistemas.
- SAML e SCIM são um requisito; o AgenticOS ainda não tem nenhum dos dois.

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Construa o mesmo agente sobre os mesmos documentos nos dois produtos. Limite o gasto do agente a poucos centavos e verifique o que acontece no teto. Depois, pergunte à sua equipe de segurança qual dos dois pode manter todos os prompts e documentos dentro da sua rede. Registre os resultados com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O Dust pode ser auto-hospedado? { #can-dust-be-self-hosted }

Não segundo suas páginas públicas: ele executa na nuvem do Dust, em uma região dos EUA ou da UE, com hospedagem de tenant único no Enterprise. O AgenticOS é auto-hospedado por projeto.

### O Dust tem limites de gasto? { #does-dust-have-spend-limits }

Sim, limites de crédito por pessoa, grupo e chave de API, verificados antes de cada mensagem. O AgenticOS acrescenta um orçamento por agente e por organização, verificado antes de cada requisição ao modelo.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Langdock](langdock.md) · [AgenticOS vs deepset](deepset.md) · [Agentes no Slack](slack-agents.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Dust](https://dust.tt) e [preços](https://dust.tt/pricing): descrição do produto, regiões de hospedagem e planos.
- [Gestão de créditos](https://docs.dust.tt/docs/user-documentation/admins/usage-seats-and-credits/credit-management): limites de crédito por pessoa, grupo e chave de API.
- [Dust levanta $40M em Série B](https://tech.eu/2026/05/18/dust-raises-40m-series-b-to-build-the-multiplayer-operating-system-for-enterprise-ai/): a descrição de "sistema operacional multiplayer".
