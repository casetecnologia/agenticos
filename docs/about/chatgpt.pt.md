---
source_sha: "be478eed6376"
title: "AgenticOS vs ChatGPT"
seo_title: "AgenticOS vs ChatGPT Enterprise: uma alternativa auto-hospedada"
description: "Compare ChatGPT Business, Enterprise e agentes de workspace com o AgenticOS: auto-hospedado, qualquer modelo, mais de uma dúzia de superfícies, orçamentos por agente e registros de auditoria."
---

# AgenticOS vs ChatGPT { #agenticos-vs-chatgpt }

ChatGPT Business e Enterprise dão aos funcionários o assistente da OpenAI, e em 2026 acrescentaram agentes de workspace: agentes compartilhados construídos no ChatGPT e executados no ChatGPT, Slack, em um agendamento ou a partir de um gatilho de API. Eles são a correspondência mais próxima da OpenAI ao AgenticOS. As diferenças são onde eles executam, quais modelos usam e quem pode acessá-los.

O AgenticOS executa em sua infraestrutura, usa o modelo que você escolhe e publica um agente em mais de uma dúzia de superfícies. Isso inclui um widget de site e uma API que retorna a resposta.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do ChatGPT: páginas de preços, dados empresariais, Help Center e desenvolvedor da OpenAI, não um workspace testado. Agentes de workspace são uma prévia de pesquisa, então confira o estado atual antes de decidir.

As descrições das funcionalidades do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação de fontes do fornecedor acima está inalterada; isto não é uma auditoria nova de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | ChatGPT Business / Enterprise | AgenticOS |
| --- | --- | --- |
| Onde executa | Nuvem da OpenAI; residência de armazenamento em dez regiões no Enterprise | Sua infraestrutura |
| Fonte | Proprietária | Apache-2.0 |
| Modelos | Apenas OpenAI | 28 provedores, OpenAI incluída, e modelos locais |
| Construir agentes | Agentes de workspace, em prévia de pesquisa, com versões e compartilhamento | Agentes publicados com versões, ambientes e exportação YAML |
| Superfícies para um agente | ChatGPT, Slack, agendamentos, um gatilho de API | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas, agendamentos e gatilhos de evento |
| API | O gatilho retorna `202 Accepted` e um link de conversa; sondagem de status de execução está em beta, e a resposta não pode ser recuperada | `POST /agents/{id}/run` retorna a execução e sua resposta |
| Controle de gasto | Fundos de créditos e limites de excedente por workspace ou grupo | Um orçamento por agente e por organização, verificado antes de cada requisição ao modelo |
| Identidade | SAML SSO no Business; SCIM, controles de acesso baseados em papel e gerenciamento de chaves no Enterprise | OIDC SSO, LDAP e Kerberos com mapeamentos de grupos, e concessões por recurso, em cada implantação |
| Auditoria | Compliance API no Enterprise e Edu, janela de registro de 30 dias | Registro de auditoria à prova de adulteração, exportado como CSV ou JSONL, retenção que você define |
| Preços | Business: um assento Standard a $20 por mês anualmente ($25 mensalmente), um assento Premium a $100 ($125); Enterprise personalizado; trabalho de agente pago em créditos | Nenhuma taxa de licença; uso de modelo às taxas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Um agente acessível a qualquer pessoa, com uma resposta que volta { #an-agent-anyone-can-reach-with-an-answer-that-comes-back }

A página de desenvolvedor da OpenAI diz que o gatilho de API de agente de workspace "retorna 202 Accepted com um link para a conversa do ChatGPT" ("returns 202 Accepted with a link to the ChatGPT conversation"), e que "a resposta do agente não pode ser recuperada pela API no momento" ("the agent's response cannot currently be retrieved through the API"). Sondar o status de uma execução está em beta. Suas páginas não listam widget, Telegram ou superfície Mattermost para um agente.

Um agente do AgenticOS responde através da [API HTTP](../channels.md#the-public-api) com o resultado, transmite via um [WebSocket](../channels.md#the-raw-websocket), e incorpora em seu site como um [widget](../channels.md#the-website-widget). Uma [página hospedada](../channels.md#a-hosted-page) é um link para qualquer um. Bots do [Slack](../channels.md#slack), [Microsoft Teams](../channels.md#microsoft-teams), Telegram, Mattermost, [Discord](../channels.md#discord) e [Matrix](../channels.md#matrix) executam como a pessoa vinculada que perguntou, e o mesmo agente atende [SMS](../channels.md#sms), [e-mail](../channels.md#email) e [chamadas telefônicas](../voice.md#telephone-calls).

### O modelo é sua decisão { #the-model-is-your-decision }

O ChatGPT executa modelos OpenAI. O AgenticOS tem acesso a [28 provedores](../models.md#providers), OpenAI e Azure OpenAI entre eles, além de Anthropic, Google, Mistral, Bedrock e modelos auto-hospedados. Quando um modelo melhor ou mais barato é lançado em qualquer lugar, você altera um [perfil de modelo](../models.md#a-model-profile). Nada é republicado.

### Um orçamento por agente { #a-budget-per-agent }

Os limites da OpenAI se aplicam a workspaces, grupos e usuários, e a OpenAI observa que um limite de excedente de zero "não garante" ("does not guarantee") o saldo de crédito em tempo real. No AgenticOS cada agente tem seu próprio [orçamento mensal](../governance.md#budgets), verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request) e precificado na moeda do seu provedor, não em créditos. A [tela de custos](../governance.md#what-the-cost-screen-shows) mostra o gasto de cada agente.

### Controles empresariais em cada implantação { #enterprise-controls-in-every-deployment }

No ChatGPT, SCIM, controles de acesso baseados em papel, a Compliance API e residência de dados são apenas Enterprise. O AgenticOS fornece [mapeamentos de grupos de diretório](../directory.md#directory-group-mappings), seis [papéis embutidos com concessões por recurso](../permissions.md#layer-3-visibility-and-grants), um [registro de auditoria à prova de adulteração](../governance.md#audit) e [retenção por classe de dados](../governance.md#retention) no produto Apache-2.0. Papéis personalizados e SCIM ainda não estão disponíveis. Seus dados ficam onde quer que você os implante.

### Uma plataforma que só muda quando você a atualiza { #a-platform-that-does-not-move-under-you }

Em junho de 2026 a OpenAI anunciou que o Agent Builder, parte do AgentKit, será encerrado em 30 de novembro de 2026. A plataforma Evals e objetos de prompt salvos terminam na mesma data. Uma plataforma auto-hospedada muda quando você a atualiza. A [especificação de agente](../reference/spec.md) é versionada e só avança, então uma especificação exportada hoje ainda carrega depois de uma atualização.

## Quando o ChatGPT basta { #when-chatgpt-is-enough }

- Você quer o assistente, pesquisa profunda, modo agente e Codex em um assento, sem nada para executar.
- Seu diretório de plugins cobre os sistemas de que você precisa.
- Você precisa das certificações da OpenAI, gerenciamento de chaves ou parceiros da Compliance API.
- Você precisa de SAML ou SCIM hoje, que o AgenticOS ainda não tem.

## Use-os juntos { #use-them-together }

Mantenha o ChatGPT para o próprio trabalho dos funcionários. Use o AgenticOS para agentes que atendem clientes, executam atrás de sua API ou precisam de um orçamento e um aprovador. Adicione um perfil de modelo OpenAI e esses agentes executam nos mesmos modelos sob seus próprios controles. Para seus próprios agentes, um perfil também pode [executar em sua assinatura ChatGPT](../models.md#running-on-a-chatgpt-subscription) em vez de uma chave de API, e o [agente de codificação](../reference/capabilities.md#coding-agent) entrega trabalho de software ao Codex em uma sandbox.

## Experimente uma pergunta do manual { #try-one-handbook-question }

Construa o [agente de documento compartilhado](../howto/first-document-agent.md) como um agente de workspace e como um agente do AgenticOS no mesmo modelo OpenAI. Chame cada um a partir de um script e confira o que a chamada retorna. Depois coloque-o diante de um visitante sem conta ChatGPT. Registre o resultado com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa auto-hospedada ao ChatGPT Enterprise? { #is-agenticos-a-self-hosted-alternative-to-chatgpt-enterprise }

Para agentes que sua organização possui, sim. Ele executa em sua infraestrutura, usa OpenAI ou qualquer outro provedor, e publica cada agente em mais de uma dúzia de superfícies com seu próprio orçamento e histórico de execuções. Ele não substitui o ChatGPT como assistente para cada funcionário.

### O AgenticOS pode usar modelos OpenAI? { #can-agenticos-use-openai-models }

Sim. Adicione um perfil de modelo para OpenAI ou Azure OpenAI. Você pode mover um agente para outro provedor depois sem republicá-lo.

### Como agentes de workspace do ChatGPT diferem de agentes do AgenticOS? { #how-are-chatgpt-workspace-agents-different-from-agenticos-agents }

Agentes de workspace executam na nuvem da OpenAI em modelos OpenAI, no ChatGPT, Slack, agendamentos e um gatilho de API cuja resposta não pode ser recuperada através da API. Agentes do AgenticOS executam em sua infraestrutura, em qualquer modelo, e respondem através de uma API que retorna o resultado, um widget, uma página hospedada e bots de chat.

### O que substitui o Agent Builder da OpenAI depois que ele encerrar? { #what-replaces-openais-agent-builder-after-it-shuts-down }

A OpenAI aponta usuários para o Agents SDK ou agentes de workspace do ChatGPT. O AgenticOS é uma alternativa se você quiser um construtor que hospeda você mesmo, com um formato de especificação que continua carregando entre atualizações.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Claude](claude-apps.md) · [AgenticOS vs OpenAI Codex](codex.md) · [AgenticOS vs Copilot Studio](copilot-studio.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Preços do ChatGPT Business](https://openai.com/business/pricing/): preços de assento e a tabela de recursos Business versus Enterprise.
- [Agentes de workspace](https://help.openai.com/en/articles/20001143-chatgpt-workspace-agents-for-enterprise-and-business): construtor, superfícies, aprovações e versões.
- [Acionar execuções de agentes de workspace](https://developers.openai.com/workspace-agents/trigger-runs): a resposta `202 Accepted`, sondagem de status de execução em beta, e nenhuma resposta através da API.
- [Apresentando agentes de workspace](https://openai.com/index/introducing-workspace-agents-in-chatgpt/): prévia de pesquisa e preços em créditos.
- [Preços flexíveis](https://help.openai.com/en/articles/11487671-flexible-pricing-for-the-enterprise-edu-and-business-plans): fundos de créditos e limites de excedente.
- [Residência de dados](https://help.openai.com/en/articles/9903489-data-residency-and-inference-residency-for-chatgpt): regiões e exclusões.
- [Plataforma de conformidade](https://help.openai.com/en/articles/9261474-openai-compliance-platform-for-enterprise-and-edu-customers): escopo Enterprise e Edu e retenção de 30 dias.
- [Agent Builder](https://developers.openai.com/api/docs/guides/agent-builder) e [descontinuações](https://developers.openai.com/api/docs/deprecations): o encerramento em 30 de novembro de 2026.
