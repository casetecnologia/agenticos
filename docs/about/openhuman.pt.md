---
source_sha: "bc81d3a12c59"
title: "AgenticOS vs OpenHuman"
seo_title: "AgenticOS vs OpenHuman: harness pessoal ou plataforma da empresa"
description: "Compare o OpenHuman e o AgenticOS: um harness de agente pessoal GPL-3.0 rápido contra uma plataforma Apache-2.0 para agentes da empresa com orçamentos, papéis e auditoria."
---

# AgenticOS vs OpenHuman { #agenticos-vs-openhuman }

O OpenHuman, da Tiny Humans, se apresenta como o harness (ambiente de execução) de agente de código aberto mais rápido e barato: um aplicativo desktop e biblioteca em Rust e Tauri com memória, voz, controle do navegador e do desktop, grafos de fluxo de trabalho (workflow) duráveis com aprovações, 14 canais e 26 provedores além de modelos locais. Ele publica números de benchmark para sustentar a afirmação. O AgenticOS é construído para uma organização, e não para uma pessoa: muitos agentes com proprietários, papéis, orçamentos e um registro de auditoria.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do OpenHuman: o repositório `tinyhumansai/openhuman`, seu README e o repositório de benchmark publicado, não uma instalação testada. O OpenHuman se descreve como beta inicial.

## Em resumo { #at-a-glance }

| Área | OpenHuman | AgenticOS |
| --- | --- | --- |
| O que é | Um harness de agente pessoal e para desenvolvedores, aplicativo desktop e biblioteca Rust | Uma plataforma onde uma equipe de negócio constrói, publica e governa agentes da empresa |
| Licença | GPL-3.0 | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Desktop, terminal ou um servidor sem interface gráfica (headless) | Sua infraestrutura; aplicativos [desktop](../desktop.md) e de [celular](../mobile.md) se conectam a ele |
| Modelos | 26 provedores com suas próprias chaves, além de Ollama, LM Studio e MLX, com roteamento | 28 provedores, incluindo locais, com [alternativas de contingência (fallbacks)](../models.md#fallbacks) |
| Controle de gasto | Custo de cada chamada acompanhado | Um orçamento mensal por agente e por organização, aplicado antes de cada requisição ao modelo |
| Aprovações | Confirmadas pelo usuário, dentro de grafos de fluxo de trabalho | Aprovação por capacidade (capability), ferramenta e conexão MCP, decidida pelas pessoas que você escolher |
| Organização | Uma pessoa; sem tenants (organizações), papéis ou SSO descritos | Muitas organizações, seis papéis, concessões (grants) por recurso, OIDC SSO, LDAP e Kerberos |
| Auditoria | Registros de execução (run) reproduzíveis | Registro de auditoria à prova de adulteração com exportação em CSV e JSONL |
| Construção de agentes | Configuração e código | Um [Builder (construtor)](../features.md) no navegador para equipes de negócio, versões e ambientes |
| Fluxos de trabalho | Grafos duráveis com aprovações | Uma tela visual de [fluxo de trabalho](../workflows.md) com etapas tipadas, ramificações, laços e aprovações |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Construído para uma organização, não para uma pessoa { #built-for-an-organization-not-one-person }

O OpenHuman executa como o harness de uma pessoa. O AgenticOS faz as pessoas entrarem pelo [diretório da empresa](../directory.md#signing-in-with-a-directory-account), dá a elas [papéis e concessões por recurso](../permissions.md#layer-3-visibility-and-grants) e isola [organizações](../concepts.md#organizations) em uma implantação. Um agente pertence à empresa, não a quem o instalou.

### Muitos agentes estreitos em vez de um que faz tudo { #many-narrow-agents-instead-of-one-that-does-everything }

No AgenticOS, cada agente tem um propósito, suas próprias instruções, capacidades e [orçamento](../governance.md#budgets), e uma [versão](../concepts.md#version) publicada. Você pode ver qual agente executou, quanto custou e o que mudou, e substituir um sem tocar nos outros.

### Um orçamento que para, não apenas um contador { #a-budget-that-stops-not-only-a-counter }

O OpenHuman relata o custo de cada chamada. O AgenticOS recusa a próxima requisição ao modelo quando o orçamento de um agente ou o teto da organização é atingido, e o [trabalho delegado](../governance.md#delegation-spends-the-parents-budget) gasta o orçamento do agente pai.

### Uma licença sobre a qual você pode construir um produto { #a-licence-you-can-build-a-product-on }

A GPL-3.0 exige que obras derivadas distribuídas sejam lançadas sob a mesma licença. A Apache-2.0 não tem essa condição, de modo que o AgenticOS pode ser incorporado a um produto fechado ou oferecido como serviço.

## Quando o OpenHuman é a melhor opção { #when-openhuman-is-the-better-fit }

- Uma pessoa ou um desenvolvedor quer o harness local mais rápido, com controle do desktop e muitas integrações por meio do Composio.
- A eficiência bruta em um servidor pequeno importa mais do que papéis, orçamentos e auditoria.
- A GPL-3.0 se encaixa no modo como você distribuirá suas mudanças.

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Benchmarks medem um harness em tarefas de código. Para uso na empresa, meça outra coisa: acrescente uma segunda pessoa com um papel diferente, dê a um agente um orçamento de poucos centavos e execute-o além do teto, e exija a aprovação de outra pessoa para uma chamada de ferramenta. Registre o que cada produto permite, recusa e registra, com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O OpenHuman é uma alternativa ao AgenticOS? { #is-openhuman-an-alternative-to-agenticos }

Para os agentes de uma pessoa, pode ser. Para uma empresa, o AgenticOS acrescenta o que o OpenHuman não descreve: tenants, papéis, entrada pelo diretório, um orçamento aplicado antes de cada requisição ao modelo, aprovações por outra pessoa e um registro de auditoria de toda a organização.

### O AgenticOS também pode executar modelos locais? { #can-agenticos-run-local-models-too }

Sim. O AgenticOS funciona com modelos de chat locais, embeddings locais e análise local, e o aplicativo desktop pode usar modelos locais e servidores MCP no seu computador.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs OpenAgents](openagents.md) · [AgenticOS vs OpenClaw](openclaw.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [`tinyhumansai/openhuman`](https://github.com/tinyhumansai/openhuman): recursos, canais, provedores, licença e estado da versão.
- [Benchmarks do OpenHuman](https://github.com/tinyhumansai/openhuman-benchmarks): a comparação de harness publicada.
