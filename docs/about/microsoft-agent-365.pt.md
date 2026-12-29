---
source_sha: "e9f224ddf26a"
title: "AgenticOS vs Microsoft Agent 365"
seo_title: "AgenticOS vs Microsoft Agent 365: governar agentes você mesmo"
description: "O Agent 365 é o plano de controle da Microsoft para agentes em todo o Microsoft 365. Compare-o com o AgenticOS: construa, execute e governe agentes nos seus próprios servidores."
---

# AgenticOS vs Microsoft Agent 365 { #agenticos-vs-microsoft-agent-365 }

O Microsoft Agent 365 é um plano de controle para os agentes de uma empresa — os da própria Microsoft, os construídos no Copilot Studio e alguns de outros fornecedores — com políticas, segurança e gestão de ciclo de vida no Entra e no Purview. O AgenticOS é onde os agentes são construídos e governados: uma camada auto-hospedada com o construtor, o ambiente de execução, as permissões, os orçamentos e o registro de auditoria juntos.

Se sua empresa executa sobre o Microsoft 365 e quer inventariar e policiar agentes que já tem, o Agent 365 se encaixa nesse parque. Se você quer os próprios agentes, e as regras sobre eles, em infraestrutura que você controla e com qualquer modelo, o AgenticOS faz ambos em um só lugar.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do Agent 365: a disponibilidade geral da Microsoft por volta de 1º de maio de 2026 conforme relatada pela imprensa, não um tenant (organização) testado. Para construir agentes na pilha da Microsoft, veja [AgenticOS vs Copilot Studio](copilot-studio.md).

As afirmações de recursos do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação das fontes do fornecedor acima permanece inalterada; isto não é uma nova auditoria de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Microsoft Agent 365 | AgenticOS |
| --- | --- | --- |
| O que você obtém | Um plano de controle sobre agentes construídos em outro lugar | O construtor, o ambiente de execução e a governança em uma camada |
| Onde executa | Nuvem da Microsoft | Sua infraestrutura, com Docker Compose |
| Código-fonte | Proprietário | Apache-2.0 |
| Identidade | Microsoft Entra ID | Entrada única OIDC, LDAP e Kerberos, incluindo Entra ID |
| Política e auditoria | Purview, prevenção de perda de dados, ciclo de vida | Papéis e concessões (grants) por recurso, aprovações, orçamentos antes de cada requisição ao modelo, um registro de auditoria à prova de adulteração |
| Modelos | Por meio dos agentes que ele governa | 28 provedores, incluindo modelos locais |
| Preços | Licenciamento do Microsoft 365 | Sem taxa de licença; você paga provedores de modelo e infraestrutura |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Governança onde o agente executa { #governance-where-the-agent-runs }

Um plano de controle vigia agentes que executam em outro lugar. O AgenticOS [verifica o orçamento](../governance.md#enforcement-is-before-the-request) e [a aprovação](../governance.md#approvals) no mesmo processo que chama o modelo e a ferramenta, de modo que uma regra é aplicada no momento em que importa, não relatada depois.

### Fora da nuvem de um fornecedor { #outside-one-vendors-cloud }

O Agent 365 vive na nuvem da Microsoft e em seu licenciamento. O AgenticOS executa [onde você o implanta](../deploy.md), entra pelo seu [diretório](../directory.md#signing-in-with-a-directory-account) — Entra ID incluído — e funciona com [qualquer um dos 28 provedores de modelo](../models.md#providers).

### Aberto para ler e estender { #open-to-read-and-extend }

O AgenticOS é Apache-2.0. Um auditor pode ler como uma regra é aplicada, e um engenheiro pode [acrescentar uma capacidade (capability)](../howto/add-capability.md) em Python tipado.

## Quando o Agent 365 é suficiente { #when-agent-365-is-enough }

- Sua empresa padroniza no Microsoft 365, e seus agentes são construídos no Copilot Studio ou nos produtos da Microsoft.
- Você precisa de um inventário de agentes em todas as ferramentas da Microsoft com as políticas do Purview.
- Seus agentes precisam ser governados dentro do Microsoft 365 com Entra e Purview. O AgenticOS responde no [Microsoft Teams](../channels.md#microsoft-teams), mas governa seus agentes em seu próprio console e registro de auditoria.

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa ao Microsoft Agent 365? { #is-agenticos-an-alternative-to-microsoft-agent-365 }

Para uma empresa que quer seus agentes construídos, executados e governados em um lugar que ela controla, sim. O Agent 365 governa agentes em todo o parque da Microsoft; o AgenticOS é a camada que os constrói e executa, com as regras no mesmo lugar.

### O AgenticOS pode entrar com o Microsoft Entra ID? { #can-agenticos-sign-in-with-microsoft-entra-id }

Sim. O AgenticOS entra por OIDC, e o Entra ID é um provedor OIDC; grupos do diretório mapeiam para papéis.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Copilot Studio](copilot-studio.md) · [AgenticOS vs OpenAI Frontier](openai-frontier.md) · [AgenticOS vs Gemini Enterprise](gemini-enterprise.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Help Net Security: atualizações de segurança e governança do Copilot Studio](https://www.helpnetsecurity.com/2026/05/14/copilot-studio-security-governance-updates/): Agent 365 como o plano de controle, políticas, segurança e ciclo de vida.
