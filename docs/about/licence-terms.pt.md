---
source_sha: "733a5072cfd8"
title: "Termos de licença comparados"
seo_title: "Termos de licença comparados: plataformas de agentes de IA de código aberto"
description: "Quais plataformas de agentes de IA são de código aberto sem condições? Compare a Apache-2.0 com Apache modificada, Elastic License 2.0, Sustainable Use e diretórios ee."
---

# Termos de licença comparados { #licence-terms-compared }

"Código aberto" em uma página de produto muitas vezes significa código público com condições anexadas. Para uma empresa que quer modificar o software, ou um integrador que quer hospedar uma instância para vários clientes, essas condições decidem o que é permitido. Esta página ordena as plataformas nestas comparações pelo que sua licença permite que você faça, com a cláusula que importa citada ou resumida a partir do arquivo de licença.

Mantido pela equipe do AgenticOS. Arquivos de licença verificados em 26 de novembro de 2026 no repositório principal de cada projeto. Isto é um resumo para orientação, não aconselhamento jurídico; leia a própria licença antes de confiar nela.

## As classes em resumo { #the-classes-at-a-glance }

| Classe | O que ela permite que você faça | Projetos |
| --- | --- | --- |
| Licença OSI permissiva, sem nada reservado | Usar, modificar, colocar sua marca e hospedar para outros | **AgenticOS** (Apache-2.0), framework Agno, Sim, OpenAgents, RAGFlow, LangBot (Apache-2.0); núcleo do LibreChat, AnythingLLM, Langflow, Hermes Agent, OpenClaw (MIT) |
| Copyleft | Usar e modificar; mudanças distribuídas e, para a AGPL, o uso em rede devem ser compartilhados sob a mesma licença | OpenHuman, MaxKB (GPL-3.0); Khoj, Cherry Studio, Nextcloud (AGPL-3.0); painel administrativo do LibreChat (AGPL-3.0) |
| Núcleo aberto com um diretório enterprise | O núcleo é permissivo; recursos em diretórios `ee` ou `enterprise` exigem uma licença comercial | Onyx, LiteLLM, Langfuse, Activepieces, Chatwoot, Mastra, Windmill |
| Apache 2.0 modificada | Apache 2.0 mais condições sobre uso multiorganização (multi-tenant) ou marca | Dify, FastGPT |
| Código-fonte disponível (source-available) | Código público sob termos que proíbem uso concorrente ou hospedado | Kortix CompanyOS (Elastic License 2.0), n8n (Sustainable Use License), AutoGPT Platform (Polyform Shield), Arize Phoenix (Elastic License 2.0) |
| Licença personalizada com condições | Código público com condições comerciais ou de marca acrescentadas | LobeHub (LobeHub Community License), Open WebUI (BSD-3 com uma cláusula de marca), NocoBase (seu próprio acordo de licença) |

Entre as plataformas de código aberto para agentes da empresa e os construtores auto-hospedados, uma licença sem condições e sem diretório enterprise é a minoria.

## As cláusulas que importam { #the-clauses-that-matter }

### Kortix CompanyOS: Elastic License 2.0 { #kortix-companyos-elastic-license-20 }

Você não pode fornecer o software a terceiros como serviço hospedado ou gerenciado, e não pode mover, alterar, desativar ou contornar sua funcionalidade de chave de licença. O repositório foi Apache-2.0 até dezembro de 2025 e migrou para a Elastic License 2.0 em 18 de fevereiro de 2026. Veja [AgenticOS vs Kortix](kortix.md).

### Dify: Apache 2.0 com condições { #dify-apache-20-with-conditions }

Operar um ambiente multiorganização, onde um tenant (organização) é um workspace (espaço de trabalho), exige permissão por escrito, e o logotipo e as informações de direitos autorais no frontend não podem ser removidos nem alterados. Veja [AgenticOS vs Dify](dify.md).

### n8n: Sustainable Use License { #n8n-sustainable-use-license }

O uso é limitado a fins comerciais internos, uso não comercial ou pessoal. Recursos pagos ficam em arquivos `.ee.` e exigem uma chave de licença. Veja [AgenticOS vs n8n](n8n.md).

### LobeHub: LobeHub Community License { #lobehub-lobehub-community-license }

O uso comercial é permitido como serviço de frontend e backend sem modificar o código-fonte. Desenvolver e distribuir uma obra derivada exige uma licença comercial, e os contribuidores concordam que o produtor pode tornar os termos mais rigorosos. Veja [AgenticOS vs LobeHub](lobehub.md).

### Open WebUI: BSD-3 com uma cláusula de marca { #open-webui-bsd-3-with-a-branding-clause }

Alterar ou remover sua marca é permitido apenas para implantações com até 50 usuários em um período de 30 dias; além disso, uma licença enterprise é necessária. Veja [AgenticOS vs Open WebUI e LibreChat](open-webui-librechat.md).

### Onyx, LiteLLM, Langfuse: diretórios enterprise { #onyx-litellm-langfuse-enterprise-directories }

O núcleo é MIT. O código nos diretórios `ee` ou `enterprise` está sob uma licença comercial; para o Onyx, seu uso em produção exige uma licença para o número de assentos. É geralmente aí que ficam entrada única, SCIM, papéis personalizados e recursos de auditoria. Veja [AgenticOS vs Onyx](onyx.md) e [AgenticOS vs uma stack própria (DIY)](diy-stack.md).

### AutoGPT Platform: Polyform Shield { #autogpt-platform-polyform-shield }

O diretório `autogpt_platform` está sob a licença Polyform Shield, que proíbe usá-lo para concorrer com o licenciador; o restante do repositório é MIT.

## AgenticOS { #agenticos }

O AgenticOS é Apache-2.0, sem diretório enterprise e sem recurso reservado para uma edição paga. Você pode modificá-lo, colocá-lo com a sua marca e executá-lo para outras organizações a partir de uma implantação. Alguns componentes incluídos carregam suas próprias licenças: o analisador de PDF padrão é AGPL-3.0, de modo que uma imagem modificada que você ofereça a outros dá a eles direito ao código-fonte dela. A [página de licenças](../licenses.md) lista cada componente e [o componente AGPL](../licenses.md#the-agpl-component) explica a exceção.

## Perguntas frequentes { #frequently-asked-questions }

### Quais plataformas de agentes de IA são totalmente de código aberto? { #which-ai-agent-platforms-are-fully-open-source }

Entre as comparadas aqui, AgenticOS, o framework do Agno, Sim, OpenAgents, o núcleo do LibreChat, AnythingLLM e Langflow usam licenças OSI sem um diretório enterprise. Dify, n8n, Kortix, LobeHub e Open WebUI acrescentam condições.

### Um integrador pode hospedar o AgenticOS para vários clientes? { #can-an-integrator-host-agenticos-for-several-clients }

Sim. A Apache-2.0 o permite, e as organizações em uma implantação são tenants isolados. As licenças do Dify e do FastGPT exigem permissão para uso multiorganização, e a Elastic License 2.0 proíbe oferecer o Kortix como serviço hospedado.

### Esta página substitui uma revisão jurídica? { #does-this-page-replace-a-legal-review }

Não. Licenças mudam, como a do Kortix mudou três vezes em um ano. Leia o arquivo de licença da versão que você implanta.

## Comparações relacionadas { #related-comparisons }

[Todas as comparações](comparison.md) · [Licenças dos componentes do AgenticOS](../licenses.md)

## Fontes { #sources }

- [Licença do Kortix](https://github.com/kortix-ai/CompanyOS/blob/main/LICENSE) · [Licença do Dify](https://github.com/langgenius/dify/blob/main/LICENSE) · [Licença do n8n](https://github.com/n8n-io/n8n/blob/master/LICENSE.md)
- [Licença do LobeHub](https://github.com/lobehub/lobehub/blob/main/LICENSE) · [Licença do Open WebUI](https://docs.openwebui.com/license) · [Licença do Onyx](https://github.com/onyx-dot-app/onyx/blob/main/LICENSE)
- [Licença do Langfuse](https://github.com/langfuse/langfuse/blob/main/LICENSE) · [LiteLLM enterprise](https://docs.litellm.ai/docs/enterprise) · [Licença do AutoGPT](https://github.com/Significant-Gravitas/AutoGPT/blob/master/LICENSE)
