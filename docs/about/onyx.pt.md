---
source_sha: "e335c0e76f47"
title: "AgenticOS vs Onyx"
seo_title: "AgenticOS vs Onyx: busca na empresa ou agentes da empresa"
description: "Compare o Onyx e o AgenticOS: busca corporativa e chat contra agentes da empresa governados, a licença ee, limites de gasto, aprovações, canais e preços."
---

# AgenticOS vs Onyx { #agenticos-vs-onyx }

O Onyx é uma plataforma de IA de código aberto construída em torno da busca na empresa: chat com qualquer modelo sobre mais de 40 conectores, com agentes, MCP e bots no Slack e no Discord. O AgenticOS parte do agente: cada um tem um proprietário, versões, um orçamento e aprovações, e responde em muitos canais. Se a recuperação (busca) em muitas fontes SaaS é todo o trabalho, o Onyx é forte. Se os agentes agem em nome da empresa, a governança é diferente.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do Onyx: seu repositório, arquivos de licença, documentação e página de preços, não uma implantação testada.

## Em resumo { #at-a-glance }

| Área | Onyx | AgenticOS |
| --- | --- | --- |
| O que é | Chat e busca corporativa sobre fontes da empresa, com agentes | Agentes da empresa versionados, fluxos de trabalho (workflows), aplicativos e tabelas, construídos em um navegador |
| Licença | MIT, com diretórios `ee` sob a Onyx Enterprise License | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Auto-hospedado, inclusive isolado da rede (air-gapped), ou nuvem do Onyx | Sua infraestrutura |
| Conhecimento | Mais de 40 conectores, recuperação forte | [Bases de conhecimento](../file-processing.md) com controle do analisador (parser) e conectores de sincronização; ainda sem reranker (reordenador) |
| Controle de gasto | Limites de gasto por workspace (espaço de trabalho) no Business, por usuário e grupo no Enterprise | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovações | Confirmadas pelo usuário, em seu recurso Craft | Aprovação por capacidade (capability), ferramenta e conexão MCP, decidida pelas pessoas que você escolher |
| Papéis e entrada | Papéis personalizados e SCIM no Enterprise | Seis papéis e concessões (grants) por recurso; OIDC SSO, LDAP e Kerberos |
| Tenancy | Uma organização por instalação auto-hospedada | Muitas organizações em uma implantação |
| Canais | Web, bots no Slack e no Discord, widget, aplicativo desktop, extensão do Chrome | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas; aplicativos desktop e de celular |
| Preços | Community gratuito; Business $20 por usuário por mês; Enterprise personalizado | Sem taxa de licença; uso do modelo às tarifas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Um agente é um objeto com um proprietário { #an-agent-is-an-object-with-an-owner }

No AgenticOS, um agente é uma [especificação (spec) versionada](../concepts.md#version): instruções, modelo, capacidades e orçamento, publicada como uma versão que os [ambientes](../environments.md#what-an-environment-is) promovem e que exporta como YAML. Um proprietário de negócio o altera no [Builder (construtor)](../features.md#exportable-into-your-own-repository) e cada mudança pode ser lida depois.

### Governança no produto de código aberto { #governance-in-the-open-source-product }

O uso em produção dos diretórios `ee` do Onyx exige uma licença para o número de assentos, e limites de gasto por usuário e grupo, SCIM e papéis personalizados são recursos Enterprise. O AgenticOS entrega [orçamentos](../governance.md#enforcement-is-before-the-request), [aprovações](../governance.md#approvals), o [registro de auditoria à prova de adulteração](../governance.md#audit) e [entrada pelo diretório](../directory.md#signing-in-with-a-directory-account) em toda implantação, sem taxa por assento.

### Aprovação por alguém que não seja o usuário { #approval-by-someone-other-than-the-user }

Uma chamada de ferramenta do AgenticOS pode esperar por uma pessoa que você escolher, [alertada](../governance.md#alerts) pelo console, por um canal ou pelo [aplicativo de celular](../mobile.md). O Onyx descreve a confirmação pelo usuário em seu recurso Craft.

### Canais além do chat { #channels-beyond-chat }

O mesmo agente publicado responde no [Microsoft Teams](../channels.md#microsoft-teams), [e-mail](../channels.md#email), [SMS](../channels.md#sms), [chamadas telefônicas](../voice.md#telephone-calls) e uma [página hospedada](../channels.md#a-hosted-page), e outros agentes o acessam por [A2A](../channels.md#a2a).

## Quando o Onyx é a melhor opção { #when-onyx-is-the-better-fit }

- A busca em muitas fontes SaaS é o trabalho principal, e seus conectores cobrem seus sistemas.
- A qualidade da recuperação nessas fontes importa mais para você do que governar o que os agentes fazem.
- Uma organização por instalação é suficiente e o preço por assento se encaixa para você.

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Conecte a mesma fonte nos dois produtos e faça as perguntas do [primeiro agente de documentos](../howto/first-document-agent.md). Depois, dê a um agente uma ferramenta que muda algo inofensivo, exija uma aprovação de uma segunda pessoa e limite seu orçamento a poucos centavos. Registre o que cada produto permite, recusa e registra, com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O Onyx é de código aberto? { #is-onyx-open-source }

A maior parte dele é MIT. O código em seus diretórios `ee` está sob a Onyx Enterprise License, que exige uma licença por assento para uso em produção. O AgenticOS não tem diretório enterprise: seu próprio código é Apache-2.0, e os componentes incluídos mantêm suas próprias licenças, como o analisador de PDF padrão AGPL-3.0 ([detalhes](../licenses.md#the-agpl-component)).

### O AgenticOS substitui a busca corporativa? { #does-agenticos-replace-enterprise-search }

Ele responde a partir de bases de conhecimento com conectores sincronizados e controle do analisador, mas seu foco são agentes que agem. Se buscar em dezenas de ferramentas SaaS é a necessidade principal, compare primeiro a cobertura de conectores.

### Ambos podem executar isolados da rede? { #can-both-run-air-gapped }

Sim. O Onyx documenta implantação isolada da rede, e o AgenticOS executa com modelos locais, embeddings locais e análise local no seu próprio hardware.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Open WebUI e LibreChat](open-webui-librechat.md) · [AgenticOS vs uma stack própria (DIY)](diy-stack.md) · [AgenticOS vs Dify](dify.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Repositório do Onyx](https://github.com/onyx-dot-app/onyx): recursos, conectores, opções de implantação e a divisão de licença citada acima.
- [Preços do Onyx](https://onyx.app/pricing): planos Community, Business e Enterprise.
- [Limites de gasto](https://docs.onyx.app/admins/advanced_configs/spending_limits): limites por workspace, usuário e grupo.
