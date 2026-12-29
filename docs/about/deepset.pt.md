---
source_sha: "d53a219041fc"
title: "AgenticOS vs deepset"
seo_title: "AgenticOS vs deepset Haystack Enterprise Platform"
description: "Compare a Haystack Enterprise Platform da deepset com o AgenticOS: pipelines de IA soberana com referências do setor público contra uma plataforma aberta para agentes da empresa."
---

# AgenticOS vs deepset { #agenticos-vs-deepset }

A Haystack Enterprise Platform da deepset, anteriormente deepset AI Platform, se chama de "a plataforma para IA soberana". Ela constrói, executa e governa agentes e pipelines sobre o framework de código aberto Haystack, na nuvem, auto-hospedada ou isolada da rede (air-gapped), e desde outubro de 2026 na STACKIT. Ela alimenta a AI@EC, a plataforma de IA da Comissão Europeia. O AgenticOS é a alternativa de código aberto na qual o aplicativo inteiro, não apenas o framework, é Apache-2.0, e na qual os agentes alcançam os funcionários em seus próprios canais.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo da deepset: sua página de produto, o estudo de caso da Comissão Europeia e anúncios de parceiros, não uma implantação testada. Os preços não são publicados.

## Em resumo { #at-a-glance }

| Área | deepset Haystack Enterprise Platform | AgenticOS |
| --- | --- | --- |
| O que é | Uma plataforma para construir, executar e governar agentes e pipelines Haystack | Uma plataforma para agentes da empresa, fluxos de trabalho (workflows), aplicativos e tabelas |
| Licença | Plataforma proprietária; framework Haystack Apache-2.0 | Apache-2.0 para o aplicativo inteiro; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Nuvem, auto-hospedada ou isolada da rede; na STACKIT desde 15 de outubro de 2026 | Sua infraestrutura, inclusive isolada da rede |
| Modelos | Qualquer um | 28 provedores, incluindo locais |
| Construção | Construtor visual de pipelines para desenvolvedores e equipes de IA | Um Builder (construtor) para equipes de negócio; uma tela visual de [fluxo de trabalho](../workflows.md); capacidades (capabilities) em Python |
| Avaliações | Sim | [Execuções (runs) de avaliação](../evals.md) e suítes contra conjuntos de dados (datasets) versionados |
| Governança | Controle de acesso e observabilidade | Orçamentos por agente verificados antes de cada requisição ao modelo, aprovações, auditoria à prova de adulteração, seis papéis e concessões (grants) |
| Tenancy | Não descrita | Muitas organizações em uma implantação |
| Canais | Aplicativos e APIs construídos sobre a plataforma | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas; aplicativos desktop e de celular |
| Referências | Comissão Europeia (AI@EC); parceiros Celonis, HPE, NTT DATA, Materna | Estágio anterior: ainda sem referência comparável do setor público |
| Preços | Por meio de vendas | Sem taxa de licença; uso do modelo às tarifas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Código aberto até o topo { #open-source-all-the-way-up }

O Haystack é aberto, mas a plataforma construída sobre ele é proprietária. O AgenticOS publica o aplicativo inteiro sob Apache-2.0: o console, a governança, os canais e os workers. Um órgão público ou integrador pode auditar cada controle e continuar executando o código se a relação com o fornecedor terminar.

### Agentes nos canais que os funcionários usam { #agents-in-the-channels-employees-use }

A deepset entrega pipelines e aplicativos. Um agente publicado do AgenticOS responde no [Slack](../channels.md#slack), [Microsoft Teams](../channels.md#microsoft-teams), [e-mail](../channels.md#email), [SMS](../channels.md#sms), [chamadas telefônicas](../voice.md#telephone-calls) e um [widget de site](../channels.md#the-website-widget), com aplicativos [desktop](../desktop.md) e de [celular](../mobile.md) para aprovações.

### Orçamentos e aprovações em cada agente { #budgets-and-approvals-on-every-agent }

O AgenticOS para a próxima requisição ao modelo de um agente no seu [orçamento](../governance.md#enforcement-is-before-the-request), deixa uma chamada de ferramenta em espera até a pessoa certa [aprová-la](../governance.md#approvals) e registra ambos no [registro de auditoria](../governance.md#audit).

### Nenhum processo de vendas para começar { #no-sales-process-to-start }

Você pode instalar o AgenticOS hoje a partir de seu repositório e executar um piloto no seu próprio hardware. A deepset é vendida por meio de sua equipe de vendas e parceiros.

## Quando a deepset é a melhor opção { #when-deepset-is-the-better-fit }

- Você precisa de um fornecedor com referências do setor público como a Comissão Europeia, ou uma presença pronta na STACKIT.
- Sua equipe constrói pipelines de recuperação (busca) no Haystack e quer uma plataforma gerenciada em torno deles.
- Você precisa de uma rede de parceiros para projetos de defesa ou isolados da rede hoje.

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma plataforma de IA soberana como a deepset? { #is-agenticos-a-sovereign-ai-platform-like-deepset }

Ambos executam na sua infraestrutura, inclusive isolados da rede, com qualquer modelo. No AgenticOS, o aplicativo inteiro é Apache-2.0, à parte componentes incluídos com suas próprias licenças, como o analisador de PDF AGPL-3.0; na deepset, o framework Haystack é aberto e a plataforma é proprietária.

### O AgenticOS pode executar na STACKIT ou em outra nuvem europeia? { #can-agenticos-run-on-stackit-or-another-european-cloud }

O AgenticOS executa com Docker Compose ou seu [chart Helm](../kubernetes.md) em qualquer infraestrutura que forneça os recursos no [guia de implantação](../deploy.md). Valide o provedor específico antes de confiar nele; nenhuma implantação na STACKIT foi documentada pela equipe do AgenticOS ainda.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Mistral](mistral.md) · [AgenticOS vs Langdock](langdock.md) · [AgenticOS vs Dust](dust.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Haystack Enterprise Platform](https://deepset.ai/products-and-services/deepset-ai-platform): descrição do produto e opções de implantação.
- [Comissão Europeia e deepset](https://deepset.ai/case-studies/european-commission-x-deepset-building-europes-sovereign-ai-platform): o estudo de caso da AI@EC.
- [Celonis e deepset](https://www.celonis.com/news/press/made-in-germany-celonis-and-deepset-build-sovereign-ai-platform-for-mission-critical-operations): a parceria da plataforma soberana.
- [Notícias da deepset](https://deepset.ai/news): disponibilidade na STACKIT a partir de 15 de outubro de 2026 e as parcerias com HPE, NTT DATA e Materna.
- [Apresentando a Haystack Enterprise Platform](https://www.deepset.ai/blog/introducing-haystack-enterprise-platform): a renomeação a partir de deepset AI Platform.
- [Haystack](https://github.com/deepset-ai/haystack): o framework Apache-2.0.
