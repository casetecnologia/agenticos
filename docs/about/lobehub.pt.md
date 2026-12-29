---
source_sha: "277af3a6a45c"
title: "AgenticOS vs LobeHub"
seo_title: "AgenticOS vs LobeHub: agentes na sua equipe, auto-hospedados"
description: "Compare o LobeHub e o AgenticOS: a LobeHub Community License contra a Apache-2.0, canais de equipe, orçamentos, aprovações, auditoria, papéis e multiorganização."
---

# AgenticOS vs LobeHub { #agenticos-vs-lobehub }

O LobeHub chama seu produto de "super-agentes na sua equipe": agentes adicionados às ferramentas de chat que uma equipe já usa, com um workspace (espaço de trabalho), mais de 90 provedores de modelo, MCP, memória e um mercado de skills (habilidades). O AgenticOS faz a mesma promessa de agentes nos canais da equipe. As diferenças são a licença, a governança em torno de cada agente e quantas organizações uma implantação pode atender.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do LobeHub: seu site, página de preços, documentação e o arquivo `LICENSE` em `lobehub/lobehub`, não um workspace testado nem uma implantação auto-hospedada.

## Em resumo { #at-a-glance }

| Área | LobeHub | AgenticOS |
| --- | --- | --- |
| O que é | Um workspace de IA com agentes que entram nos chats da equipe | Um console onde uma equipe de negócio constrói agentes versionados, fluxos de trabalho (workflows), aplicativos e tabelas |
| Licença | LobeHub Community License: Apache 2.0 com condições comerciais acrescentadas | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Nuvem do LobeHub, ou auto-hospedado com Docker | Sua infraestrutura |
| Modelos | Mais de 90 provedores | 28 provedores, incluindo locais |
| Canais | Discord, Slack, Telegram, LINE, WeChat, Feishu, DingTalk e outros; WhatsApp e iMessage anunciados; sem Microsoft Teams | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Controle de gasto | Um fundo de créditos com acompanhamento de uso | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovações | Confirmadas pela pessoa que usa o agente | Aprovação por capacidade (capability), ferramenta e conexão MCP, decidida pelas pessoas que você escolher |
| Papéis e auditoria | Papéis e auditoria no plano de workspace Business; SAML no Enterprise | Seis papéis, concessões (grants) por recurso, OIDC SSO, LDAP, Kerberos e um registro de auditoria à prova de adulteração em toda implantação |
| AgenticOS como servidor MCP | Cliente MCP; seu próprio servidor MCP anunciado | Cliente MCP e [servidor MCP](../mcp.md#agenticos-as-an-mcp-server) |
| Preços | Planos pessoais de $20, $100 e $200 por mês; planos de workspace a partir de $19,90 por mês | Sem taxa de licença; uso do modelo às tarifas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Uma licença sem condições comerciais { #a-licence-without-commercial-conditions }

A LobeHub Community License é baseada na Apache 2.0 com condições acrescentadas. O LobeHub pode ser usado comercialmente como serviço de frontend e backend **sem modificar o código-fonte**. Desenvolver e distribuir uma obra derivada exige uma licença comercial do produtor, e os contribuidores concordam que o produtor pode tornar os termos mais rigorosos. Os recursos Business não fazem parte da versão de código aberto.

O AgenticOS é Apache-2.0. Você pode alterá-lo, colocá-lo com a sua marca e executá-lo para outros. Veja [termos de licença comparados](licence-terms.md).

### Governança em cada agente { #governance-on-every-agent }

Um agente do AgenticOS tem um proprietário, [versões](../concepts.md#version) publicadas, um [orçamento](../governance.md#budgets) verificado antes de cada requisição ao modelo e [aprovações](../governance.md#approvals) direcionadas a alguém que não seja a pessoa no chat. Uma segunda decisão sobre uma aprovação já decidida é recusada, e cada ação vai para o [registro de auditoria](../governance.md#audit). No LobeHub, o gasto é acompanhado em relação a um fundo de créditos e uma chamada de ferramenta é confirmada pelo seu usuário.

### Microsoft Teams, telefone e e-mail { #microsoft-teams-phone-and-email }

Um agente publicado do AgenticOS responde no [Microsoft Teams](../channels.md#microsoft-teams), por [e-mail](../channels.md#email), [SMS](../channels.md#sms) e [chamadas telefônicas](../voice.md#telephone-calls), e nos mesmos canais de Slack, Telegram e Discord que o LobeHub cobre. O LobeHub não lista nenhum canal de Teams.

### Muitas organizações em uma implantação { #many-organizations-in-one-deployment }

As [organizações](../concepts.md#organizations) do AgenticOS são tenants (organizações) isolados no esquema, de modo que uma implantação atende a várias empresas ou departamentos. O LobeHub não descreve isolamento multiorganização (multi-tenant) para uma instalação auto-hospedada.

## Quando o LobeHub é a melhor opção { #when-lobehub-is-the-better-fit }

- Você quer uma experiência de chat refinada, de nível de consumidor, e um grande mercado de skills para uma equipe pequena.
- Suas equipes trabalham no LINE, WeChat, Feishu ou DingTalk, que o AgenticOS não cobre.
- Você o usará sem modificações, ou a licença comercial se encaixa para você.

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Adicione um agente ao mesmo canal do Slack nos dois produtos. Peça a ele que execute uma ferramenta que precisa de aprovação e, depois, decida a aprovação como alguém que não seja a pessoa que pediu. Dê ao agente um orçamento de poucos centavos e execute-o além do teto. Registre o que cada produto permite, recusa e registra, com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O LobeHub é de código aberto? { #is-lobehub-open-source }

Seu código é público sob a LobeHub Community License, que acrescenta condições à Apache 2.0: o uso comercial é permitido sem modificar o código, e distribuir uma obra derivada exige uma licença comercial. O AgenticOS é simplesmente Apache-2.0.

### Os agentes do AgenticOS podem entrar em chats de equipe como os agentes do LobeHub? { #can-agenticos-agents-join-team-chats-like-lobehub-agents }

Sim. Um agente publicado responde no Slack, Microsoft Teams, Telegram, Mattermost, Discord e Matrix, e também pode acompanhar um canal passivamente. As requisições de um usuário vinculado executam como essa pessoa.

### Qual deles controla melhor o custo? { #which-one-controls-cost-better }

O LobeHub acompanha o uso em relação a um fundo de créditos. O AgenticOS para a próxima requisição ao modelo de um agente quando seu orçamento ou o teto da organização é atingido, e registra também o custo de uma execução (run) que falhou.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Kortix](kortix.md) · [AgenticOS vs Open WebUI e LibreChat](open-webui-librechat.md) · [Agentes no Slack](slack-agents.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [LobeHub](https://lobehub.com): descrição do produto, canais e preços.
- [Licença do `lobehub/lobehub`](https://github.com/lobehub/lobehub/blob/main/LICENSE): as condições da LobeHub Community License citadas acima.
- [Repositório do LobeHub](https://github.com/lobehub/lobehub): provedores, suporte a MCP e a versão auto-hospedada.
