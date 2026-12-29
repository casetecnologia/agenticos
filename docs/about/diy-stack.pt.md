---
source_sha: "6d195c1d32af"
title: "AgenticOS vs uma stack própria (DIY)"
seo_title: "AgenticOS vs uma stack própria (DIY): Open WebUI, LiteLLM, Langfuse, n8n"
description: "Compare montar Open WebUI, LiteLLM, Langfuse, n8n e Keycloak com executar o AgenticOS: licenças, orçamentos por agente, aprovações, auditoria e manutenção."
---

# AgenticOS vs uma stack própria (DIY) { #agenticos-vs-a-diy-stack }

Muitas equipes de TI constroem a IA da empresa a partir de partes de código aberto bem conhecidas: uma interface de chat como Open WebUI ou LibreChat, LiteLLM como gateway com chaves e orçamentos, Langfuse para rastros e avaliações, n8n para fluxos de trabalho (workflows), Keycloak para entrada única e pgvector ou Qdrant para recuperação (busca). Cada parte é madura, e o resultado não custa nada para licenciar no início. Esta página compara essa montagem com o AgenticOS, que integra os mesmos trabalhos em um aplicativo Apache-2.0.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo: as licenças e a documentação das partes nomeadas, não uma montagem testada. Sua própria pilha pode ser diferente.

## O que cada parte faz { #what-each-part-does }

| Trabalho | Em uma stack própria (DIY) | No AgenticOS |
| --- | --- | --- |
| Chat para funcionários | Open WebUI ou LibreChat | Chat web, aplicativos [desktop](../desktop.md) e de [celular](../mobile.md) |
| Acesso a modelos e chaves | LiteLLM: chaves virtuais, equipes, orçamentos por chave, equipe e etiqueta | [Perfis de modelo](../models.md#a-model-profile) sobre 28 provedores com [alternativas de contingência (fallbacks)](../models.md#fallbacks); um proxy LiteLLM pode ser um deles |
| Limites de gasto | Orçamentos do LiteLLM por chave ou equipe | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Rastros e avaliações | Langfuse | Histórico de execuções (runs), custo e estado; [execuções de avaliação](../evals.md); rastros exportados para o [Logfire](../configuration.md#observability-logfire); sem painel de rastros próprio |
| Fluxos de trabalho e canais | Nós do n8n | Uma tela visual de [fluxo de trabalho](../workflows.md) e [toda superfície](../channels.md), do Slack ao telefone |
| Entrada única | Keycloak na frente de cada parte | OIDC SSO, LDAP e Kerberos embutidos; Keycloak ainda necessário para SAML |
| Recuperação | pgvector ou Qdrant mais sua própria ingestão | [Bases de conhecimento](../file-processing.md) com análise e conectores de sincronização |
| Aprovações | Construídas por fluxo de trabalho | Aprovação por capacidade (capability), ferramenta e conexão MCP, com uma fila |
| Auditoria | Registros separados por parte | Um registro de auditoria à prova de adulteração |
| Tenancy | Instâncias separadas ou separação manual | Muitas organizações em uma implantação |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Um agente que a pilha inteira conhece { #an-agent-the-whole-stack-knows-about }

Em uma stack própria (DIY), nenhuma parte sozinha sabe o que é "o agente de faturas". Seu prompt fica na interface de chat, sua chave no LiteLLM, seus rastros no Langfuse e seu fluxo de trabalho no n8n. No AgenticOS, um agente é uma [especificação (spec) versionada](../concepts.md#version) com um proprietário, [ambientes](../environments.md#what-an-environment-is), um orçamento, aprovações e uma [exportação para YAML](../features.md#exportable-into-your-own-repository).

### Um orçamento que sabe qual agente o gastou { #a-budget-that-knows-which-agent-spent-it }

O LiteLLM recusa requisições assim que o orçamento de uma chave ou equipe é gasto, mas não sabe qual agente, conversa ou ferramenta causou o custo. Um orçamento por agente significa uma chave por agente e ligação manual. O AgenticOS verifica o [orçamento](../governance.md#enforcement-is-before-the-request) de cada agente antes de cada requisição ao modelo e cobra o [trabalho delegado](../governance.md#delegation-spends-the-parents-budget) do agente que o delegou.

### Um modelo de permissão e um registro de auditoria { #one-permission-model-and-one-audit-log }

Cada parte de uma stack própria (DIY) tem seus próprios usuários, papéis e registros, unidos, na melhor hipótese, pela entrada única. O AgenticOS tem [seis papéis e concessões (grants) por recurso](../permissions.md#layer-3-visibility-and-grants) e um [registro de auditoria à prova de adulteração](../governance.md#audit) para cada agente, canal e aprovação.

### Termos de licença que você pode verificar uma vez { #licence-terms-you-can-check-once }

As partes carregam termos diferentes. O n8n usa a Sustainable Use License. O Open WebUI proíbe alterar sua marca acima de 50 usuários em 30 dias sem uma licença enterprise. Entrada única e auditoria no LiteLLM e no Langfuse estão em seus diretórios enterprise. O AgenticOS é Apache-2.0. Veja [termos de licença comparados](licence-terms.md).

### Uma atualização em vez de seis { #one-upgrade-instead-of-six }

Cinco ou seis sistemas significam cinco ou seis ciclos de atualização, avisos de segurança e verificações de compatibilidade. O AgenticOS é uma versão com um [changelog (registro de mudanças)](../release-notes.md).

## Quando uma stack própria (DIY) é a melhor opção { #when-a-diy-stack-is-the-better-fit }

- Você já executa a maioria das partes e precisa apenas de uma interface de chat por cima.
- Você quer os melhores rastros no Langfuse e a maior biblioteca de nós de fluxo de trabalho no n8n, e tem as pessoas para integrá-los.
- Seu requisito é acesso a modelos com orçamentos por chave, não agentes com proprietários e aprovações.

## Mantenha as partes que você já executa { #keep-parts-you-already-run }

O AgenticOS pode ficar ao lado de uma pilha existente. Um proxy LiteLLM funciona como um [provedor de modelo](../models.md#your-own-endpoint), o n8n pode chamar agentes do AgenticOS pela [API HTTP](../channels.md#the-public-api), e outras ferramentas os acessam por [MCP](../mcp.md#agenticos-as-an-mcp-server). Verifique cada integração em um piloto antes de confiar nela.

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é mais barato que uma stack própria (DIY)? { #is-agenticos-cheaper-than-a-diy-stack }

Ambos são gratuitos para licenciar no início. A diferença é a manutenção: um aplicativo para atualizar e proteger em vez de cinco ou seis, e nenhum nível enterprise necessário para entrada única ou auditoria.

### O AgenticOS pode usar nosso gateway LiteLLM? { #can-agenticos-use-our-litellm-gateway }

Sim. Um perfil de modelo pode apontar para um proxy LiteLLM, de modo que as chaves e o roteamento do seu gateway permanecem no lugar enquanto o AgenticOS acrescenta orçamentos por agente, aprovações e auditoria.

### O AgenticOS substitui o Langfuse? { #does-agenticos-replace-langfuse }

Não totalmente. O AgenticOS registra histórico e custo das execuções, executa avaliações e exporta rastros para o Logfire, mas não tem um painel de rastros próprio.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Open WebUI e LibreChat](open-webui-librechat.md) · [AgenticOS vs n8n](n8n.md) · [Termos de licença comparados](licence-terms.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Recursos enterprise do LiteLLM](https://docs.litellm.ai/docs/enterprise): quais recursos exigem uma licença enterprise.
- [Licença do Langfuse](https://github.com/langfuse/langfuse/blob/main/LICENSE): o núcleo MIT e os diretórios `ee`.
- [Licença do Open WebUI](https://docs.openwebui.com/license): a cláusula de marca.
- [Sustainable Use License do n8n](https://github.com/n8n-io/n8n/blob/master/LICENSE.md): os termos da licença.
