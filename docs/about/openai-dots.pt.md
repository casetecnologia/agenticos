---
source_sha: "f68a7dcff72d"
title: "AgenticOS vs OpenAI dots"
seo_title: "AgenticOS vs OpenAI dots: uma alternativa auto-hospedada"
description: "Os OpenAI dots são agentes sempre ativos dentro do ChatGPT, cada um com um computador em nuvem. Compare-os com o AgenticOS: seus servidores, qualquer modelo, regras aplicadas em código."
---

# AgenticOS vs OpenAI dots { #agenticos-vs-openai-dots }

Os OpenAI dots são agentes sempre ativos dentro do ChatGPT. Cada dot tem seu próprio computador e navegador em nuvem, trabalha por milhares de aplicativos conectados e responde no ChatGPT, Slack e Microsoft Teams. O AgenticOS lhe dá o mesmo tipo de colega de equipe — um agente com ferramentas, um navegador, uma sandbox e um cronograma — executando em infraestrutura que você controla, com qualquer modelo e com limites que a plataforma aplica em vez de pedir.

Se sua empresa já vive no ChatGPT e seu plano e região incluem dots, eles são a maneira mais rápida de testar um colega de equipe de IA. Se você precisa que os agentes, os dados e as regras continuem seus, o AgenticOS é construído para isso.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo dos dots: o anúncio da OpenAI de 29 de setembro de 2026, suas perguntas frequentes do centro de ajuda e cobertura da imprensa, não uma conta testada.

As afirmações de recursos do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação das fontes do fornecedor acima permanece inalterada; isto não é uma nova auditoria de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | OpenAI dots | AgenticOS |
| --- | --- | --- |
| O que você obtém | Agentes sempre ativos dentro do ChatGPT, cada um com um computador em nuvem | Qualquer número de agentes, cada um uma especificação (spec) versionada |
| Onde executa | Nuvem da OpenAI | Sua infraestrutura, com Docker Compose |
| Código-fonte | Proprietário | Apache-2.0 |
| Modelos | Apenas OpenAI | 28 provedores, incluindo modelos locais |
| Ferramentas | Mais de 4.000 aplicativos conectados, um navegador e um computador por dot | Mais de 4.700 servidores MCP na galeria, um navegador, uma sandbox de código, suas próprias capacidades (capabilities) |
| Superfícies | ChatGPT, Slack, Microsoft Teams; SMS anunciado | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Regras | Regras personalizadas para permitir, bloquear ou exigir aprovação; um modelo revisa ações arriscadas | Aprovações verificadas pela plataforma antes de uma ferramenta executar; listas de permissão por ferramenta |
| Controle de gasto | Incluído no plano | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Disponibilidade | Planos Pro e Business Premium; Pro não oferecido no EEE, Suíça ou Reino Unido no lançamento | Onde quer que você o implante |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Regras que a plataforma aplica { #rules-the-platform-enforces }

A OpenAI descreve regras personalizadas como orientação que um dot segue, com um modelo revisando ações arriscadas. No AgenticOS, uma [aprovação](../governance.md#approvals) é verificada pela plataforma antes de a ferramenta executar, seja o que for que o modelo decida, e um vínculo MCP pode [permitir apenas as ferramentas que você escolher](../mcp.md#which-tools-and-who-decides). Um [orçamento](../governance.md#enforcement-is-before-the-request) para uma execução (run) antes da requisição ao modelo que o ultrapassaria.

### Seus servidores, sua região { #your-servers-your-region }

Os dots executam na nuvem da OpenAI e, no lançamento, o plano Pro não era oferecido no EEE, Suíça ou Reino Unido. O AgenticOS executa [onde você o implanta](../deploy.md), armazena conversas e documentos no [seu próprio Postgres](../data-protection.md#where-personal-data-lives) e pode executar com um [modelo local](../models.md#providers) para que seus prompts e documentos não saiam da sua rede.

### Qualquer modelo, não o de um fornecedor { #any-model-not-one-vendors }

Um dot pensa com os modelos da OpenAI. Um agente do AgenticOS usa um [perfil de modelo](../models.md#a-model-profile) sobre 28 provedores, com alternativas de contingência (fallbacks), de modo que um agente pode executar no Claude, outro em um modelo local, e uma troca de provedor é uma configuração.

### Um registro que você pode auditar { #a-record-you-can-audit }

Cada execução no AgenticOS fica em [Atividade](../governance.md#audit) com suas etapas, custo e resultado, e o registro de auditoria é à prova de adulteração. A entrada é pelo seu diretório [OIDC, LDAP ou Kerberos](../directory.md#signing-in-with-a-directory-account).

## Quando os dots são suficientes { #when-dots-are-enough }

- Sua empresa já trabalha no ChatGPT, e seu plano e região incluem dots.
- Os modelos da OpenAI, sua nuvem e seus aplicativos conectados atendem aos seus requisitos.
- Você quer um assistente que vigia seus aplicativos e sugere trabalho sem infraestrutura para executar. O AgenticOS cobre trabalho agendado e orientado a eventos com [rotinas](../features.md#triggers-so-an-agent-runs-without-you), que alguém configura.

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa aos OpenAI dots? { #is-agenticos-an-alternative-to-openai-dots }

Sim, se você quer agentes sempre ativos que você mesmo hospeda. Os agentes do AgenticOS têm ferramentas, um navegador, uma sandbox de código e rotinas, executam na sua infraestrutura com qualquer modelo e respondem em chat web, Slack, Microsoft Teams, Telegram, Mattermost, SMS, e-mail e a API.

### O AgenticOS pode trabalhar enquanto ninguém está no chat? { #can-agenticos-work-while-nobody-is-chatting }

Sim. Uma rotina inicia um agente em um cronograma ou em um evento como uma questão do GitHub, um e-mail ou um webhook assinado, e suas execuções são orçadas e registradas como qualquer outra.

### Onde os dots executam e onde o AgenticOS executa? { #where-do-dots-run-and-where-does-agenticos-run }

Os dots executam na nuvem da OpenAI. O AgenticOS executa nos seus próprios servidores ou conta em nuvem e armazena seus dados no seu próprio Postgres.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs ChatGPT](chatgpt.md) · [AgenticOS vs Grok Bot](grok-bot.md) · [AgenticOS vs Viktor](viktor.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [The Next Web: OpenAI lança dots](https://thenextweb.com/news/openai-dots-always-on-ai-agents-cloud-computers-devday): agentes sempre ativos, um computador em nuvem por dot, aplicativos, Slack e Teams, planos.
- [Ajuda da OpenAI: perguntas frequentes sobre privacidade, segurança e proteção dos dots](https://help.openai.com/mr-in/articles/20001529-dots-privacy-security-and-safety-faqs): regras personalizadas, revisão de ações arriscadas, o que permanece com o usuário.
