---
source_sha: "27048ef8f806"
title: "AgenticOS vs OpenAgents"
seo_title: "AgenticOS vs OpenAgents: construir e governar, ou colaborar"
description: "Compare o OpenAgents e o AgenticOS, ambos Apache-2.0: um workspace onde pessoas e agentes externos colaboram contra uma plataforma que constrói e governa agentes."
---

# AgenticOS vs OpenAgents { #agenticos-vs-openagents }

O OpenAgents se chama de "o sistema operacional de colaboração para pessoas e agentes de IA". Seus workspaces (espaços de trabalho) funcionam como um chat de equipe onde pessoas e agentes compartilham tópicos, um navegador, questões e rotinas, e seu iniciador conecta cerca de 27 ambientes de execução de agentes, como Claude Code, Codex, Gemini CLI e Cursor. Ambos os produtos são Apache-2.0, auto-hospedados e têm aplicativos desktop e de celular. A diferença: o OpenAgents coordena agentes construídos em outro lugar, enquanto o AgenticOS constrói, executa e governa os próprios agentes da empresa.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do OpenAgents: openagents.org e o repositório `openagents-org/openagents`, não um workspace testado. A OpenAgents Inc. em openagents.com é uma empresa diferente.

## Em resumo { #at-a-glance }

| Área | OpenAgents | AgenticOS |
| --- | --- | --- |
| O que é | Um workspace compartilhado para pessoas e agentes de muitos ambientes de execução | Uma plataforma onde uma equipe de negócio constrói, publica e governa agentes da empresa |
| Licença | Apache-2.0; iniciador MIT | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Hospedado gratuitamente, ou auto-hospedado | Sua infraestrutura |
| Agentes | Conecta cerca de 27 CLIs de agentes de código e gerais com suas próprias chaves | Constrói agentes sobre 28 provedores de modelo; executa Claude Code e Codex localmente no [aplicativo desktop](../desktop.md#coding-agents-on-this-computer) e por meio do [agente de código](../reference/capabilities.md#coding-agent) |
| Colaboração | Tópicos com menções @agent, um navegador compartilhado, questões, rotinas | [Projetos](../projects.md) com arquivos, instruções e chats compartilhados; rotinas e tarefas |
| Aprovações | Escolha quem aprova a ação de um agente | Aprovação por capacidade (capability), ferramenta e conexão MCP, com uma [fila de aprovações](../governance.md#approvals) |
| Controle de gasto | Não descrito | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Entrada e auditoria | Papéis no auto-hospedado; SSO e auditoria não descritos | OIDC SSO, LDAP, Kerberos, seis papéis e um registro de auditoria à prova de adulteração |
| Conhecimento | Não descrito | [Bases de conhecimento](../file-processing.md) com análise e conectores de sincronização |
| Canais | Seus próprios aplicativos web, desktop e de celular | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas; aplicativos desktop e de celular |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Agentes separados, cada um com um proprietário { #separate-agents-each-with-an-owner }

O OpenAgents traz agentes existentes para uma sala compartilhada. O AgenticOS é de onde esses agentes vêm: cada um tem instruções, um perfil de modelo, capacidades, um [orçamento](../governance.md#budgets) e um proprietário, e é publicado em [versões](../concepts.md#version). Em vez de um assistente do qual se espera que faça tudo, uma empresa constrói vários agentes estreitos e pode ver qual fez o quê.

### A governança que uma revisão da empresa pede { #governance-a-company-review-asks-for }

O AgenticOS verifica o gasto [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request), escreve cada ação em um [registro de auditoria à prova de adulteração](../governance.md#audit), faz as pessoas entrarem pelo [diretório da empresa](../directory.md#signing-in-with-a-directory-account) e atende a [muitas organizações](../concepts.md#organizations) a partir de uma implantação. O OpenAgents não descreve orçamentos, auditoria nem SSO.

### Conhecimento, modelos e canais em um só lugar { #knowledge-models-and-channels-in-one-place }

Os agentes do AgenticOS respondem a partir de bases de conhecimento e alcançam pessoas no Slack, Microsoft Teams, e-mail, SMS, telefone e um widget de site. Os agentes do OpenAgents trazem suas próprias chaves e vivem nos aplicativos do OpenAgents.

## Quando o OpenAgents é a melhor opção { #when-openagents-is-the-better-fit }

- Suas pessoas já usam muitos agentes de código e querem uma sala compartilhada para eles, com um navegador compartilhado.
- Você quer coordenar agentes em vez de construí-los e governá-los.
- Você precisa de ambientes de execução além dos que o AgenticOS suporta localmente.

## Melhor juntos { #better-together }

O AgenticOS é um [servidor MCP](../mcp.md#agenticos-as-an-mcp-server) e fala [A2A](../channels.md#a2a), de modo que um agente governado do AgenticOS pode ser acessado a partir de ferramentas em outro workspace enquanto seu orçamento, aprovações e auditoria permanecem no AgenticOS. Verifique o que sua configuração do OpenAgents pode chamar antes de confiar nisso.

## Perguntas frequentes { #frequently-asked-questions }

### O OpenAgents é uma alternativa ao AgenticOS? { #is-openagents-an-alternative-to-agenticos }

Em parte. Ambos são Apache-2.0 e auto-hospedados, com aplicativos desktop e de celular. O OpenAgents é uma camada de colaboração para agentes construídos em outro lugar; o AgenticOS constrói e governa os agentes, com orçamentos, aprovações, auditoria e entrada pelo diretório.

### O AgenticOS pode executar o Claude Code ou o Codex? { #can-agenticos-run-claude-code-or-codex }

Sim. O aplicativo desktop executa Claude Code, Codex e vários outros ambientes de execução no seu computador em uma pasta aprovada, e a capacidade de agente de código entrega trabalho de software ao Claude Code ou ao Codex em uma sandbox.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs OpenHuman](openhuman.md) · [AgenticOS vs Claude Code](claude-code.md) · [AgenticOS vs Codex](codex.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [OpenAgents](https://openagents.org): workspaces, tópicos, o navegador compartilhado, rotinas, aprovações e aplicativos.
- [`openagents-org/openagents`](https://github.com/openagents-org/openagents): licença, o iniciador e ambientes de execução suportados.
