---
source_sha: "bf622c9110d0"
title: "AgenticOS vs Kortix"
seo_title: "AgenticOS vs Kortix CompanyOS: licença e auto-hospedagem"
description: "Compare o Kortix CompanyOS e o AgenticOS: Elastic License 2.0 contra Apache-2.0, onde as sessões de agente executam, orçamentos, aprovações, entrada e canais."
---

# AgenticOS vs Kortix { #agenticos-vs-kortix }

O Kortix CompanyOS e o AgenticOS se descrevem quase com as mesmas palavras: um sistema operacional para uma empresa que trabalha com agentes de IA. A diferença aparece em dois lugares que uma revisão jurídica ou de TI verifica primeiro. O Kortix migrou da Apache-2.0 para a Elastic License 2.0 em fevereiro de 2026, e sua edição auto-hospedada ainda executa as sessões de agente nas sandboxes em nuvem do Kortix. O AgenticOS é Apache-2.0 e executa inteiramente na sua infraestrutura.

Mantido pela equipe do AgenticOS. Fontes verificadas em 26 de novembro de 2026. Linha de base do AgenticOS: v1.95.0. Escopo do Kortix: seu site, documentação, página de preços e o histórico do arquivo `LICENSE` em `kortix-ai/CompanyOS`, não um workspace (espaço de trabalho) testado nem uma implantação auto-hospedada.

## Em resumo { #at-a-glance }

| Área | Kortix CompanyOS | AgenticOS |
| --- | --- | --- |
| O que é | Uma empresa como um repositório git: agentes, skills (habilidades), memória e conectores são arquivos | Um console onde uma equipe de negócio constrói agentes versionados, fluxos de trabalho (workflows), aplicativos e tabelas |
| Licença | Elastic License 2.0 desde 18 de fevereiro de 2026; Apache-2.0 antes de dezembro de 2025 | Apache-2.0; veja as [licenças dos componentes incluídos](../licenses.md) |
| Onde executa | Nuvem do Kortix, ou web, API e banco de dados auto-hospedados; as sessões de agente ainda executam nas sandboxes em nuvem do Kortix | Sua infraestrutura, incluindo a sandbox; configurações isoladas da rede (air-gapped) são possíveis |
| Modelos | Qualquer um, com suas próprias chaves | 28 provedores, incluindo locais |
| Controle de gasto | Um orçamento diário, semanal ou mensal por workspace, com bloqueio ou aviso | Um orçamento mensal por agente e por organização, verificado antes de cada requisição ao modelo |
| Aprovações | Allow, Ask ou Deny por ferramenta; um gerente do workspace ou quem iniciou a sessão decide | Aprovação por capacidade (capability), ferramenta e conexão MCP; a execução (run) fica em espera para as pessoas que você escolher |
| Entrada e papéis | SAML SSO, SCIM, grupos e papéis personalizados atrás de uma chave de licença Enterprise | OIDC SSO, LDAP e Kerberos, seis papéis e concessões (grants) por recurso em toda implantação |
| Auditoria | Arquivo bloqueado; lê-lo exige Enterprise | Registro de auditoria à prova de adulteração, com exportação em CSV e JSONL |
| Canais | Slack, Microsoft Teams, Telegram, Discord, e-mail; voz experimental | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Preços | Plano gratuito com 500 créditos; créditos a partir de $50 por mês; chave de licença Enterprise | Sem taxa de licença; uso do modelo às tarifas do seu provedor |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Uma licença que permite hospedá-lo para outros { #a-licence-that-lets-you-host-it-for-others }

A Elastic License 2.0 é uma licença de código-fonte disponível (source-available), não de código aberto. Ela proíbe fornecer o software a terceiros como serviço hospedado ou gerenciado e proíbe mover, alterar ou contornar sua funcionalidade de chave de licença. No Kortix, a chave de licença desbloqueia SAML, SCIM, grupos, papéis personalizados, a leitura do arquivo de auditoria e a marca própria.

A licença mudou três vezes em menos de um ano: Apache-2.0 em abril de 2025, a Kortix Non-Commercial License em 3 de dezembro de 2025, a Kortix Public Source License um dia depois e a Elastic License 2.0 em 18 de fevereiro de 2026. O AgenticOS é Apache-2.0: você pode executá-lo para cada departamento, subsidiária ou cliente, alterá-lo e colocá-lo com a sua marca.

### Auto-hospedagem que mantém o trabalho nos seus servidores { #self-hosting-that-keeps-the-work-on-your-servers }

O Kortix documenta que uma instalação auto-hospedada executa o aplicativo web, a API e o banco de dados, enquanto as sessões de agente continuam executando nas sandboxes em nuvem do Kortix, e que o servidor precisa ser acessível pela internet. Portanto, operação isolada da rede e residência de dados completa não estão disponíveis.

No AgenticOS, a [sandbox](../sandbox.md) faz parte da sua implantação, e uma instalação nova não envia prompts nem documentos para lugar nenhum. Veja [o que sai por padrão](../data-protection.md#nothing-leaves-by-default).

### Um orçamento por agente, não por workspace { #a-budget-per-agent-not-per-workspace }

O orçamento do Kortix se aplica a um workspace inteiro. O AgenticOS verifica o [orçamento mensal](../governance.md#budgets) de cada agente e o teto da organização [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request), e o [trabalho delegado](../governance.md#delegation-spends-the-parents-budget) gasta o orçamento do agente pai. Você sabe qual agente gastou o quê, e um agente descontrolado não pode esgotar a cota de todos.

### Os controles que uma revisão pede, sem chave de licença { #the-controls-a-review-asks-for-without-a-licence-key }

[Entrada única OIDC, LDAP e Kerberos](../directory.md#signing-in-with-a-directory-account), [seis papéis e concessões por recurso](../permissions.md#layer-3-visibility-and-grants) e o [registro de auditoria à prova de adulteração](../governance.md#audit) estão em toda implantação do AgenticOS. SAML e SCIM ainda não estão disponíveis; o SAML funciona por meio de um intermediário como o Keycloak.

### Muitas organizações em uma implantação { #many-organizations-in-one-deployment }

As [organizações](../concepts.md#organizations) do AgenticOS são tenants (organizações) isolados no esquema. O Kortix suporta vários workspaces por conta e não descreve isolamento de tenants nos próprios servidores.

## Quando o Kortix é a melhor opção { #when-kortix-is-the-better-fit }

- Você quer uma empresa descrita inteiramente como arquivos em um repositório git e editada com um agente de código.
- Você prefere um produto em nuvem gerenciado que começa em minutos, e a Elastic License 2.0 se encaixa no modo como você o usará.
- Você precisa de SAML ou SCIM hoje e está pronto para comprar a chave de licença Enterprise. O AgenticOS ainda não tem nenhum dos dois.

## Compare uma mudança, não apenas uma resposta { #compare-a-change-not-only-an-answer }

Execute o cenário de teste do [primeiro agente de documentos](../howto/first-document-agent.md) nos dois produtos. Depois, verifique onde uma sessão realmente executa observando as conexões de saída do servidor auto-hospedado enquanto um agente trabalha. Dê a um agente um orçamento de poucos centavos e execute-o além do teto. Registre o que cada produto permite, recusa e registra, com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O Kortix CompanyOS é de código aberto? { #is-kortix-companyos-open-source }

Não sob uma licença OSI. Seu repositório migrou para a Elastic License 2.0 em 18 de fevereiro de 2026, que proíbe oferecê-lo a outros como serviço hospedado e contornar sua chave de licença. O AgenticOS é Apache-2.0.

### O Kortix pode executar inteiramente nos meus servidores? { #can-kortix-run-fully-on-my-own-servers }

Segundo sua documentação, uma instalação auto-hospedada executa o aplicativo web, a API e o banco de dados, mas as sessões de agente ainda executam nas sandboxes em nuvem do Kortix. O AgenticOS executa cada parte, incluindo a sandbox, na sua infraestrutura.

### O Kortix tem orçamentos e aprovações? { #does-kortix-have-budgets-and-approvals }

Sim: um orçamento por workspace que bloqueia ou avisa, e Allow, Ask ou Deny por ferramenta. O AgenticOS define um orçamento por agente e por organização, verificado antes de cada requisição ao modelo, e direciona as aprovações às pessoas que você escolher.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs LobeHub](lobehub.md) · [AgenticOS vs Agno AgentOS](agno.md) · [Termos de licença comparados](licence-terms.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Kortix](https://kortix.com): descrição do produto e faixas de preço.
- [Documentação do Kortix](https://kortix.com/docs/guide): auto-hospedagem, sandboxes, orçamentos e aprovações.
- [Licença do `kortix-ai/CompanyOS`](https://github.com/kortix-ai/CompanyOS/blob/main/LICENSE) e seu histórico de arquivo: os termos da Elastic License 2.0 citados acima e as licenças anteriores.
- [Elastic License 2.0](https://www.elastic.co/licensing/elastic-license): o texto da licença.
