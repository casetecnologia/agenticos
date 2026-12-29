---
source_sha: "b9b5fcbeb158"
title: "AgenticOS vs Langdock"
seo_title: "AgenticOS vs Langdock: assentos SaaS na UE ou agentes auto-hospedados"
description: "Compare o Langdock e o AgenticOS: uma plataforma de IA alemã por assento contra agentes Apache-2.0 nos seus servidores. Limites de agente, SSO, aprovações, hospedagem e custo."
---

# AgenticOS vs Langdock { #agenticos-vs-langdock }

O Langdock é uma plataforma de IA corporativa alemã com chat, agentes, fluxos de trabalho (workflows) e aplicativos, hospedada no Azure na UE. É a oferta de governança mais completa entre os produtos SaaS europeus: SAML e SCIM em cada plano, até cinco papéis personalizados, limites mensais por agente que bloqueiam ou mudam para um modelo de contingência (fallback), aprovações em fluxos de trabalho, avaliações de agente e um servidor MCP. O AgenticOS cobre grande parte da mesma governança como código aberto nos seus próprios servidores, sem taxa por assento, e ainda não tem SAML, SCIM e papéis personalizados.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do Langdock: sua página de preços e documentação de administrador, não um workspace (espaço de trabalho) testado.

## Em resumo { #at-a-glance }

| Área | Langdock | AgenticOS |
| --- | --- | --- |
| O que é | Um workspace de IA por assento com chat, agentes, fluxos de trabalho e aplicativos | Uma plataforma para agentes da empresa, fluxos de trabalho, aplicativos e tabelas que você executa |
| Licença | Proprietária | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | SaaS no Azure na UE; tenant (organização) único e local (on-premises) para contratos grandes | Sua infraestrutura, qualquer nuvem ou local |
| Modelos | Multimodelo, hospedados na UE, ou suas próprias chaves | 28 provedores, incluindo locais |
| Controle de gasto | Limites mensais por workspace, pessoa, grupo, agente e fluxo de trabalho, bloqueando ou mudando para um modelo de contingência | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovações | Em fluxos de trabalho, direcionadas a destinatários nomeados | Aprovação por capacidade (capability), ferramenta e conexão MCP, direcionada às pessoas que você escolher |
| Entrada e papéis | SAML e SCIM em cada plano; até cinco papéis personalizados | OIDC SSO, LDAP e Kerberos; seis papéis embutidos e concessões (grants) por recurso; ainda sem SAML, SCIM ou papéis personalizados |
| Avaliações | Avaliações de agente | [Execuções (runs) de avaliação](../evals.md) e suítes contra conjuntos de dados (datasets) versionados |
| Auditoria | API de auditoria, 90 dias | Registro de auditoria à prova de adulteração com retenção que você define |
| Canais | Web, Slack, Microsoft Teams, Office, aplicativos desktop e de celular | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas; aplicativos desktop e de celular |
| Preços | Core €23,20, Work €31,20, Max €99 por usuário por mês com cobrança anual; fluxos de trabalho €449 por workspace por mês | Sem taxa de licença nem por assento; uso do modelo às tarifas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Sem taxa por assento { #no-seat-fee }

O Langdock cobra por usuário. Para 200 pessoas, seus planos publicados chegam a aproximadamente €56.000 a €238.000 por ano antes dos complementos de fluxo de trabalho. O AgenticOS não tem taxa de licença nem por assento: você paga os provedores de modelo às suas tarifas e executa a infraestrutura, você mesmo ou com a Vstorm. Compare os dois no seu próprio uso, já que os planos por assento incluem uso de modelo dentro de limites e o AgenticOS não.

### Seus servidores, desde o primeiro usuário { #your-servers-from-the-first-user }

As opções dedicadas e locais do Langdock são oferecidas apenas para contratos grandes. O AgenticOS executa na [sua infraestrutura](../deploy.md) desde o início, com modelos locais, embeddings locais e análise local se você precisar deles. Veja [o que sai por padrão](../data-protection.md#nothing-leaves-by-default).

### Código aberto que você pode mudar { #open-code-you-can-change }

O AgenticOS é Apache-2.0. Você pode ler cada controle sobre o qual uma revisão pergunta, mudar o console e colocar sua marca nele, e executá-lo para várias empresas a partir de uma implantação com [organizações](../concepts.md#organizations) como tenants.

### Mais canais { #more-channels }

O mesmo agente publicado também responde no Telegram, Mattermost, Discord, Matrix, [SMS](../channels.md#sms), [e-mail](../channels.md#email), iMessage e [chamadas telefônicas](../voice.md#telephone-calls), e em um [widget de site](../channels.md#the-website-widget) público ou [página hospedada](../channels.md#a-hosted-page).

## Quando o Langdock é a melhor opção { #when-langdock-is-the-better-fit }

- Você precisa de SAML, SCIM ou papéis personalizados hoje. O AgenticOS ainda não tem nenhum deles; o SAML funciona apenas por meio de um intermediário como o Keycloak.
- Você quer um serviço gerenciado na UE com relatórios ISO 27001 e SOC 2 Type II, e nenhum servidor para executar.
- Suas equipes querem um assistente de chat para cada funcionário tanto quanto agentes da empresa.

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Execute o mesmo agente nos dois produtos com um limite mensal de poucos centavos e verifique o que acontece no limite. Direcione uma chamada de ferramenta a uma segunda pessoa para aprovação. Depois, precifique um ano para seu número de pessoas: assentos do Langdock contra infraestrutura e uso de modelo do AgenticOS. Registre os resultados com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa europeia ao Langdock? { #is-agenticos-a-european-alternative-to-langdock }

Ele é uma alternativa de código aberto que você hospeda onde escolher, inclusive na UE ou localmente. A Vstorm, que o mantém, é uma empresa polonesa. O Langdock é um produto SaaS alemão.

### O Langdock tem orçamentos por agente? { #does-langdock-have-budgets-per-agent }

Sim. O Langdock define limites mensais por workspace, pessoa, grupo, agente e fluxo de trabalho, e pode bloquear ou mudar para um modelo de contingência no limite. O AgenticOS define um orçamento por agente e por organização, verificado antes de cada requisição ao modelo, no produto de código aberto.

### O que falta ao AgenticOS em comparação com o Langdock? { #what-does-agenticos-lack-compared-with-langdock }

SAML e SCIM, papéis personalizados e certificações de segurança para um serviço gerenciado. Você certifica sua própria implantação do AgenticOS; a [página de segurança](../security.md) mapeia seus controles para uma revisão.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Dust](dust.md) · [AgenticOS vs deepset](deepset.md) · [AgenticOS vs Mistral](mistral.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Preços do Langdock](https://langdock.com/pricing): planos, preços e complemento de fluxos de trabalho.
- [Limites de agente](https://docs.langdock.com/en/admin/manage-agents/agent-limits): limites por agente e o que acontece no limite.
- [Documentação do Langdock](https://docs.langdock.com): SSO, SCIM, papéis, aprovações, avaliações, MCP e integrações.
