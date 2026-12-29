---
source_sha: "3c3674769a3e"
title: "AgenticOS vs Copilot Studio"
seo_title: "AgenticOS vs Copilot Studio: uma alternativa auto-hospedada"
description: "Compare o Microsoft Copilot Studio com o AgenticOS: sem Copilot Credits, qualquer provedor de modelo, sua própria infraestrutura, orçamentos por agente e auditoria aberta."
---

# AgenticOS vs Copilot Studio { #agenticos-vs-copilot-studio }

O Microsoft Copilot Studio constrói agentes dentro da Power Platform. Ele tem conectores da Power Platform, publicação no Teams e Microsoft 365, e governança Purview e Entra, tudo na nuvem da Microsoft e cobrado em Copilot Credits. O AgenticOS constrói agentes em sua própria infraestrutura, com qualquer provedor de modelo, e não cobra taxa própria: você paga o provedor pelo modelo.

Se sua empresa vive no Microsoft 365, o Copilot Studio é um candidato natural. O AgenticOS é o candidato quando você quer possuir a plataforma, manter os dados onde escolhe e evitar um medidor por recurso.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do Copilot Studio: página de preços da Microsoft, a API de preços de varejo do Azure e Microsoft Learn, não um tenant testado.

As descrições das funcionalidades do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação de fontes do fornecedor acima está inalterada; isto não é uma auditoria nova de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Copilot Studio | AgenticOS |
| --- | --- | --- |
| Onde executa | Nuvem da Microsoft, em ambientes Power Platform | Sua infraestrutura |
| Fonte | Proprietária | Apache-2.0 |
| Modelos | Modelos GPT por padrão, modelos Claude geralmente disponíveis, modelos Azure Foundry cobrados separadamente | 28 provedores, incluindo locais |
| Cobrança | $0,01 por Copilot Credit conforme o uso, ou Copilot Credit Commit Units pré-pagas com até 20% de desconto | Nenhuma taxa de licença; uso de modelo às taxas do seu provedor |
| Como o uso é contado | Créditos por recurso: uma resposta generativa é 2, uma ação de agente 5, fundamentação em grafo do tenant 10 | Tokens de modelo, precificados por provedor |
| Aplicação de gasto | Limites mensais por agente; agentes são desativados a 125% da capacidade pré-paga | Um orçamento por agente e por organização, verificado antes de cada requisição ao modelo |
| Superfícies | Teams, Microsoft 365, SharePoint, web, WhatsApp, voz, e Slack ou Telegram através do Azure Bot Service | Chat web com chamadas de voz, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Identidade | Microsoft Entra ID | OIDC SSO incluindo Entra, LDAP e Kerberos |
| Governança | Políticas de dados da Power Platform, auditoria Purview, Entra Agent ID | Catálogo de permissões, concessões, aprovações e um registro de auditoria à prova de adulteração |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Uma fatura que você pode prever a partir do preço do modelo { #a-bill-you-can-predict-from-the-model-price }

O Copilot Studio mede cada recurso em créditos, acrescenta uma taxa premium para modelos de raciocínio, e cobra seu harness (ambiente de execução) mais novo do GitHub Copilot a partir do momento em que você começa a construir. O AgenticOS registra o próprio custo do modelo em [cada execução](../governance.md#what-run-history-shows) a partir de um snapshot de preços incluído. Um modelo novo demais para o snapshot é registrado como [parcialmente precificado](../models.md#what-a-run-costs), e um provedor auto-hospedado sem chave de API não registra gasto. O [orçamento](../governance.md#budgets) de um agente é verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request), em vez de desativar o agente uma vez que a capacidade acaba.

### Qualquer nuvem, ou nenhuma { #any-cloud-or-none }

O Copilot Studio executa na nuvem da Microsoft. A Microsoft observa que modelos Anthropic estão fora do EU Data Boundary e desligados por padrão na UE, EFTA e Reino Unido. O AgenticOS executa onde quer que você o implante. Você pode escolher um provedor na região de que precisa, ou [executar o modelo você mesmo](../models.md#self-hosted) para que prompts nunca saiam de sua rede.

### Cada provedor de modelo, de primeira classe { #every-model-provider-first-class }

O harness padrão do Copilot Studio oferece modelos GPT e Claude, com Azure Foundry para trazer seu próprio modelo, cobrado separadamente. O AgenticOS trata [28 provedores](../models.md#providers) da mesma forma. Eles compartilham um formato de [perfil de modelo](../models.md#a-model-profile), as mesmas [alternativas de contingência](../models.md#fallbacks) e o mesmo registro de custos.

### Aberto onde importa para um auditor { #open-where-it-matters-to-an-auditor }

A governança do Copilot Studio é forte dentro da pilha da Microsoft. O AgenticOS permite que você leia os próprios controles: o [catálogo de permissões](../permissions.md), o [cofre (vault)](../secrets.md#envelope-encryption), a [cadeia de hashes de auditoria](../governance.md#audit) e os [testes de recusa](../security.md#the-refusals-as-a-set) em CI. A especificação [exporta como YAML](../features.md#exportable-into-your-own-repository), então sair significa manter seus agentes, não reconstruí-los.

### Identidade Microsoft sem hospedagem Microsoft { #microsoft-identity-without-microsoft-hosting }

O AgenticOS conecta pessoas com Entra ID via [OIDC](../configuration.md#single-sign-on-generic-oidc), mapeia [grupos de diretório](../directory.md#the-groups-claim-over-oidc) para papéis, e lê arquivos do [SharePoint e OneDrive](../howto/configure-sync-sources.md#sharepoint-and-onedrive-setup). Agentes também podem trabalhar no Microsoft 365 através do [catálogo MCP](../mcp.md#communication-support-knowledge): um servidor Microsoft 365 auto-hospedado para e-mail e calendário do Outlook, e o servidor Work IQ hospedado da Microsoft. Você mantém a Microsoft como fonte de identidade e documentos, e executa os agentes você mesmo.

## Quando o Copilot Studio é a melhor opção { #when-copilot-studio-is-the-better-fit }

- Seus agentes pertencem ao Teams e Microsoft 365 Copilot, e seus usuários já têm licenças Microsoft 365 Copilot.
- Você precisa de conectores da Power Platform, fluxos de agente ou WhatsApp, ou governança Teams e Microsoft 365 sob Entra e Purview. O AgenticOS responde no [Microsoft Teams](../channels.md#microsoft-teams) e atende [chamadas telefônicas](../voice.md#telephone-calls) através do Twilio, mas não tem canal WhatsApp e governa agentes em seu próprio console.
- Purview, Sentinel e políticas de dados da Power Platform são como sua organização governa todo o resto.

## Experimente em uma tarefa { #try-it-on-one-task }

Construa o [agente de documento compartilhado](../howto/first-document-agent.md) em ambos, em modelos comparáveis. Execute cem perguntas e compare a fatura: créditos de um lado, custo de modelo do outro. Escolha um modelo que o snapshot de preços cobre, para que o valor do AgenticOS esteja completo. Depois confira o que acontece quando o limite é alcançado. Registre o resultado com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa ao Microsoft Copilot Studio? { #is-agenticos-an-alternative-to-microsoft-copilot-studio }

Sim, se você quiser possuir a plataforma. O AgenticOS executa em sua infraestrutura com qualquer provedor de modelo e nenhum medidor de créditos. O Copilot Studio é a melhor opção quando agentes vivem no Teams e Microsoft 365.

### O AgenticOS funciona com Microsoft Entra ID e SharePoint? { #does-agenticos-work-with-microsoft-entra-id-and-sharepoint }

Sim. Pessoas entram com Entra ID via OIDC, grupos de diretório mapeiam para papéis, e coleções sincronizam arquivos do SharePoint e OneDrive.

### Quanto custa o Copilot Studio comparado com o AgenticOS? { #how-much-does-copilot-studio-cost-compared-with-agenticos }

O Copilot Studio cobra $0,01 por Copilot Credit conforme o uso, ou vende Copilot Credit Commit Units pré-pagas com até 20% de desconto. O AgenticOS não tem taxa própria; você paga seu provedor de modelo pelos tokens que um agente usa.

### O AgenticOS pode publicar agentes no Microsoft Teams? { #can-agenticos-publish-agents-to-microsoft-teams }

Sim. Um agente publicado responde no [Microsoft Teams](../channels.md#microsoft-teams) como um bot, ao lado de chat web, um widget, uma página hospedada, a API HTTP, um WebSocket, Slack, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage e chamadas telefônicas. É um bot do Teams, não uma extensão do Microsoft 365 Copilot.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Gemini Enterprise](gemini-enterprise.md) · [AgenticOS vs ChatGPT](chatgpt.md) · [AgenticOS vs n8n](n8n.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Preços do Copilot Studio](https://www.microsoft.com/en-us/microsoft-365-copilot/pricing/copilot-studio): o plano de pré-compra e conforme o uso.
- [Preços de varejo do Azure](https://prices.azure.com/api/retail/prices?$filter=contains(productName,'Copilot%20Studio')): $0,01 por crédito.
- [Taxas de cobrança e gerenciamento](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management): créditos por recurso, limites por agente e aplicação a 125%.
- [Harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) e [cobrança de harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview): cobrança a partir do tempo de compilação.
- [Selecionar um modelo](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-select-agent-model): modelos disponíveis.
- [Anthropic como subprocessador](https://learn.microsoft.com/en-us/microsoft-365/copilot/connect-to-ai-subprocessor): a exclusão do EU Data Boundary.
- [Publicar canais](https://learn.microsoft.com/en-us/microsoft-copilot-studio/publication-fundamentals-publish-channels): superfícies e autenticação.
