---
source_sha: "e824ac136e76"
title: "AgenticOS vs Dify"
seo_title: "AgenticOS vs Dify: uma alternativa Apache-2.0, multiorganização"
description: "Compare Dify e AgenticOS, duas plataformas auto-hospedadas de agentes de IA: condições de licença, multiorganização, SSO, orçamentos, aprovações, registros de auditoria e preços."
---

# AgenticOS vs Dify { #agenticos-vs-dify }

Ambos os produtos são auto-hospedados e ambos fazem recuperação de documentos, então a diferença está em outro lugar. O Dify é uma tela visual para apps LLM e fluxos de trabalho, com locação multi-workspace, SSO e registros de auditoria em sua edição Enterprise. O AgenticOS é Apache-2.0 e multiorganização (multi-tenant) no produto de código aberto, com orçamentos, aprovações, entrada por diretório e um registro de auditoria à prova de adulteração incluídos.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do Dify: o repositório público em 1.17.1, sua licença, documentação e página de preços, não um plano em nuvem testado nem uma implantação fixada.

As descrições das funcionalidades do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação de fontes do fornecedor acima está inalterada; isto não é uma auditoria nova de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Dify Community Edition | AgenticOS |
| --- | --- | --- |
| Como você constrói | Uma tela visual de nós de fluxo de trabalho, chatflow e agente | Agentes versionados e uma tela visual de fluxo de trabalho com etapas tipadas, ramificações e laços |
| Licença | Dify Open Source License: Apache 2.0 com condições acrescentadas | Apache-2.0; veja [licenças de componentes incluídos](../licenses.md) |
| Locação | Um workspace; vários workspaces são Enterprise | Muitas organizações em uma implantação |
| Papéis | Quatro papéis embutidos; papéis personalizados são Enterprise | Seis papéis, 33 permissões e concessões por recurso para pessoas e grupos |
| Entrada | E-mail; SSO é Enterprise | E-mail, Google, OIDC SSO, LDAP e Kerberos, com mapeamentos de grupos de diretório |
| Auditoria | Enterprise | Registro de auditoria à prova de adulteração com exportação CSV e JSONL |
| Controle de gasto | Faturamento do provedor, ou créditos de mensagem Cloud | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovação humana | Um nó Human Input em um fluxo de trabalho | Aprovação por capacidade e por ferramenta, e uma política de aprovação por conexão MCP (none, writes ou all); a execução fica em espera até alguém decidir |
| Superfícies | App web, embed, API, servidor MCP; Slack através de um plugin | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Kubernetes | Gráficos Helm da comunidade; alta disponibilidade oficial é Enterprise | [Gráfico Helm mantido](../kubernetes.md) para API, worker e console com serviços de dados externos; OpenShift não validado |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Multiorganização sem uma licença comercial { #multi-tenant-without-a-commercial-licence }

A licença do Dify permite uso comercial, e acrescenta duas condições. Você não pode operar um ambiente multiorganização sem permissão escrita, onde um tenant é um workspace. Você não pode remover nem alterar o logotipo ou informações de direitos autorais em seu frontend. Contribuidores também concordam que o produtor pode alterar os termos da licença.

O AgenticOS é Apache-2.0. [Organizações](../concepts.md#organizations) são tenants, isoladas no esquema, e uma implantação pode atender cada departamento, subsidiária ou cliente. Você pode alterar o console e marcá-lo como seu. As configurações de [identidade da implantação](../deployment.md) cobrem o nome e avisos.

### Os controles que uma empresa pede, no produto de código aberto { #the-controls-an-enterprise-asks-for-in-the-open-source-product }

A página de preços do Dify lista SSO como apenas Enterprise, e sua documentação coloca papéis personalizados e múltiplos workspaces no Enterprise. O AgenticOS fornece single sign-on e muitas organizações no produto Apache-2.0, junto com:

- [OIDC single sign-on](../configuration.md#single-sign-on-generic-oidc) com Entra, Okta, Keycloak e outros, [LDAP e Kerberos](../directory.md#signing-in-with-a-directory-account), e [mapeamentos de grupos de diretório](../directory.md#directory-group-mappings) para papéis.
- [Seis papéis e concessões por recurso](../permissions.md#layer-3-visibility-and-grants) que ampliam o acesso a um agente ou coleção.
- Um [registro de auditoria à prova de adulteração](../governance.md#audit), escrito na mesma transação que a ação que ele registra.
- [Períodos de retenção](../governance.md#retention) por classe de dados, e [segredos cifrados por envelope](../secrets.md#envelope-encryption) selados por organização.

Os seis papéis são fixos. Papéis personalizados, como SCIM, ainda não estão disponíveis.

### Um orçamento que para a próxima chamada ao modelo { #a-budget-that-stops-the-next-model-call }

A documentação do Dify não documenta um teto de gasto aplicado antes de chamadas ao modelo na Community Edition. Em suas próprias chaves, o faturamento vai para a conta de cada provedor.

O AgenticOS verifica o [orçamento mensal](../governance.md#budgets) de cada agente e o teto da organização [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request), e registra também o custo de uma execução falhada. [Trabalho delegado](../governance.md#delegation-spends-the-parents-budget) gasta o orçamento do agente pai, então um subagente não pode gastar contornando-o.

### Aprovação na ferramenta, não apenas no fluxo { #approval-on-the-tool-not-only-in-the-flow }

O nó Human Input do Dify pausa um fluxo de trabalho e envia um formulário, e a solicitação fecha depois da primeira resposta. No AgenticOS uma [aprovação](../governance.md#approvals) é definida por capacidade e pode ser substituída por ferramenta. Uma conexão MCP tem sua própria [política](../mcp.md#which-calls-wait-for-a-person): none, writes ou all. A execução fica em espera, as pessoas que você escolhe são [alertadas](../governance.md#alerts), e uma segunda decisão em uma aprovação decidida é recusada.

### Uma alteração que uma equipe de negócios pode fazer { #a-change-a-business-team-can-make }

No Dify você altera um processo editando a tela. No AgenticOS um proprietário de negócios edita instruções ou liga uma capacidade, ou edita um fluxo de trabalho visual, depois publica. Cada [versão](../concepts.md#version) permanece legível, [ambientes](../environments.md#the-workflow-it-is-for) promovem uma versão testada, e a especificação [exporta como YAML](../features.md#exportable-into-your-own-repository) para revisão em um pull request. A configuração só pode usar o que os engenheiros registraram.

## Quando o Dify é a melhor opção { #when-dify-is-the-better-fit }

- Você prefere a biblioteca de nós, integrações e experiência de edição de fluxo de trabalho particulares deste produto. O AgenticOS também tem um construtor visual de fluxo de trabalho; nós disponíveis e semântica de execução diferem.
- Você precisa de seus plugins de marketplace, sua busca híbrida com reordenação, ou suas muitas integrações de observabilidade. O AgenticOS ainda não tem reranker (reordenador) nem painel de rastreamentos.
- Um workspace basta, ou os termos da edição Enterprise lhe convêm.

## Compare uma alteração, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Use o mesmo [manual sintético](../howto/first-document-agent.md), perguntas e verificações de referência. Registre a versão, modelo, configurações de processamento de fonte e identidade de cada lado. Depois altere o proprietário da solicitação na fonte e repita após o processamento.

Acrescente duas verificações que mostram as diferenças acima. Crie um segundo tenant para uma segunda equipe, e dê a um agente um orçamento de alguns centavos, depois execute-o além do teto. Registre o que cada produto permite, recusa e registra, com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa de código aberto ao Dify? { #is-agenticos-an-open-source-alternative-to-dify }

Sim. Ambos são auto-hospedados e ambos tratam recuperação de documentos. O AgenticOS é Apache-2.0 sem condições de multiorganização ou logotipo, e inclui SSO, papéis, orçamentos, aprovações e um registro de auditoria à prova de adulteração sem uma edição empresarial.

### O Dify pode executar como um serviço multiorganização? { #can-dify-run-as-a-multi-tenant-service }

A licença do Dify exige permissão escrita para operar um ambiente multiorganização, onde um tenant é um workspace. O AgenticOS atende muitas organizações a partir de uma implantação sob Apache-2.0.

### O AgenticOS tem um construtor visual de fluxo de trabalho como o Dify? { #does-agenticos-have-a-visual-workflow-builder-like-dify }

Sim. O AgenticOS inclui um construtor visual de fluxo de trabalho com etapas tipadas, ramificações, laços e versões publicadas. O Dify permanece um produto distinto com sua própria biblioteca de nós e ecossistema; compare os nós que sua tarefa realmente exige.

### Qual custa menos para executar? { #which-one-costs-less-to-run }

Dify Community Edition e AgenticOS são ambos gratuitos para auto-hospedar; você paga por modelos e infraestrutura. Os recursos Enterprise do Dify são precificados por sua equipe de vendas. No AgenticOS esses controles já estão no produto de código aberto.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs n8n](n8n.md) · [AgenticOS vs Copilot Studio](copilot-studio.md) · [AgenticOS vs Gemini Enterprise](gemini-enterprise.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Repositório do Dify](https://github.com/langgenius/dify): edições, recursos e versão 1.17.1.
- [Licença do Dify](https://github.com/langgenius/dify/blob/main/LICENSE): as condições de multiorganização e logotipo, citadas acima.
- [Preços](https://dify.ai/pricing): planos Cloud e os recursos apenas Enterprise.
- [Enterprise](https://dify.ai/enterprise): SSO, SCIM, papéis personalizados, registros de auditoria e opções de implantação.
- [Membros de equipe](https://docs.dify.ai/en/self-host/use-dify/workspace/team-members-management) e [workspaces](https://docs.dify.ai/en/self-host/use-dify/workspace/readme): papéis e instalações de workspace único.
- [Nó Human Input](https://docs.dify.ai/en/self-host/use-dify/nodes/human-input): comportamento de aprovação em fluxos de trabalho.
