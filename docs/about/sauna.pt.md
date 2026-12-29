---
source_sha: "5a291dd8092f"
title: "AgenticOS vs Sauna"
seo_title: "AgenticOS vs Sauna: uma alternativa auto-hospedada de colega de equipe de IA"
description: "O Sauna é um colega de equipe de IA proativo por pessoa, em sua nuvem. Compare-o com o AgenticOS: muitos agentes governados, qualquer modelo e orçamentos por agente nos seus servidores."
---

# AgenticOS vs Sauna { #agenticos-vs-sauna }

O Sauna, da HeyDaily Inc., é um colega de equipe de IA proativo para cada pessoa. Ele lê a caixa de entrada, o calendário, os documentos e as ferramentas que você conecta, lembra o que aprende e sugere ou faz trabalho em seu nome, em seus aplicativos web e iOS, iMessage, Slack e e-mail. O AgenticOS dá a uma empresa quantos agentes ela precisar, cada um com suas próprias instruções, modelo, ferramentas, conhecimento, orçamento e regras de acesso, em infraestrutura que a empresa controla.

Se você quer um assistente pessoal que começa a trabalhar na sua caixa de entrada em dez minutos, o Sauna é rápido de testar. Se você quer decidir o que cada agente pode fazer, quanto custa e onde os dados vivem, o AgenticOS lhe dá esse controle.

Mantido pela equipe do AgenticOS. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo do Sauna: suas páginas públicas de preços, segurança e privacidade (a política de privacidade atualizada em 6 de outubro de 2026), não uma conta testada nem um contrato negociado.

As afirmações de recursos do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação das fontes do fornecedor acima permanece inalterada; isto não é uma nova auditoria de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Sauna | AgenticOS |
| --- | --- | --- |
| O que você obtém | Um assistente proativo por pessoa, com memória e seu próprio computador em nuvem | Qualquer número de agentes, cada um uma especificação (spec) versionada |
| Onde executa | Nuvem do Sauna; infraestrutura nos EUA para clientes dos EUA, e os dados podem ser processados nos EUA | Sua infraestrutura, com Docker Compose |
| Código-fonte | Proprietário | Apache-2.0 |
| Modelos | O modelo Sauna Lite no Lite; todos os modelos a partir do Basic; modelos personalizados a partir do Pro | 28 provedores, incluindo Ollama e LiteLLM no seu próprio hardware |
| Conhecimento | Arquivos que você solta, memória que ele aprende e as ferramentas que você conecta | Coleções de documentos no seu Postgres, com análise e divisão em trechos (chunking) que você escolhe, e cinco conectores de sincronização |
| Superfícies | Aplicativo web, aplicativo iOS, iMessage, Slack, Gmail, Superhuman, e-mail | Chat web, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Compartilhamento | Privado por padrão; compartilhe com pessoas escolhidas, e um cérebro compartilhado de toda a empresa no Team | Seis papéis, 33 permissões e concessões (grants) por recurso, por organização |
| Autonomia | Configurável, de sugerir ações a agir por conta própria | Aprovações por capacidade (capability), por ferramenta e por conexão MCP, decididas por uma pessoa com `approvals:decide` |
| Preços | Gratuito com 10 créditos por dia, ou 20 com um cartão verificado; Lite $29, Basic $99, Pro $299 e Team $999 por mês, apenas mensal | Sem taxa de licença; você paga provedores de modelo e infraestrutura |
| Evidência de conformidade | SOC 2 Type II, CASA | Seus controles na sua infraestrutura; veja [segurança](../security.md) |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Agentes para a empresa, não um assistente por pessoa { #agents-for-the-company-not-one-assistant-per-person }

Cada pessoa tem seu próprio Sauna, e um cérebro compartilhado da empresa vem com o plano Team. No AgenticOS, cada agente é construído para sua própria tarefa, como um agente de políticas de RH, um assistente de vendas ou um agente de triagem de suporte. Cada um tem suas próprias instruções, [capacidades](../reference/capabilities.md), coleções de conhecimento e orçamento, e o mesmo agente atende a todos com quem é compartilhado.

A spec de um agente é [versionada na publicação](../concepts.md#version) e [exporta como YAML](../features.md#exportable-into-your-own-repository) para o seu repositório git. Um [projeto](../projects.md) dá a uma equipe e seus agentes arquivos, instruções e chats compartilhados.

### Dados que permanecem onde você os coloca { #data-that-stays-where-you-put-it }

O Sauna é um serviço dos EUA: sua política diz que dados pessoais podem ser processados nos EUA e nos países onde seus subprocessadores operam, sob as Cláusulas Contratuais Padrão da UE. Quando você se cadastra, ele pesquisa você na web pública e mantém o resultado no seu workspace (espaço de trabalho). Seu site e aplicativo carregam pixels de publicidade da Meta, LinkedIn, Google e Reddit, desligados por padrão em algumas regiões. As análises de produto são mantidas por até sete anos.

O AgenticOS armazena conversas, documentos e vetores no [seu próprio Postgres](../data-protection.md#where-personal-data-lives), e uma instalação nova [não envia prompts nem documentos para lugar nenhum](../data-protection.md#nothing-leaves-by-default); [diagnósticos de implantação](../configuration.md#diagnostics) estão ligados por padrão e podem ser desligados. Você define a [retenção por classe](../governance.md#retention). Com um modelo local, seu conteúdo não precisa sair da sua rede.

### Um modelo que você escolhe e um orçamento por agente { #a-model-you-choose-and-a-budget-per-agent }

O plano mais barato do Sauna executa em seu próprio modelo Lite, e o seletor de modelos abre a partir do Basic. A maioria dos modelos executa sob retenção zero de dados; o Claude Fable 5.1 mantém prompts e saídas por 30 dias na Anthropic. O AgenticOS tem acesso a [28 provedores](../models.md#providers) em cada agente. Cada agente tem um [orçamento mensal](../governance.md#budgets) verificado [antes de cada requisição ao modelo](../governance.md#enforcement-is-before-the-request), precificado na moeda do seu provedor em vez de em créditos.

### Aprovação por alguém que não seja o solicitante { #approval-by-someone-other-than-the-requester }

O Sauna permite definir quanto ele pode fazer sem você. No AgenticOS, uma ferramenta que o autor do agente colocou sob aprovação [deixa a execução (run) em espera](../governance.md#approvals) até uma pessoa que detém `approvals:decide` decidi-la, e cada decisão vai para um [registro de auditoria à prova de adulteração](../governance.md#audit). Uma conexão MCP carrega sua própria [política de aprovação](../mcp.md#which-calls-wait-for-a-person).

### Conhecimento que você pode inspecionar { #knowledge-you-can-inspect }

O Sauna mantém os arquivos que você solta e busca neles quando trabalha. O AgenticOS acrescenta coleções de documentos gerenciadas: você escolhe o [analisador (parser)](../file-processing.md#parser-selection-rag) e a [divisão em trechos](../file-processing.md#chunking-configuration) por coleção. Você pode sincronizar do Google Drive, S3, SharePoint ou OneDrive, um site ou um repositório git.

## Quando o Sauna é suficiente { #when-sauna-is-enough }

- Você quer um assistente pessoal que faz a triagem da sua própria caixa de entrada e calendário, sem nada para executar.
- iMessage, um aplicativo iOS ou o Superhuman é onde você quer falar com ele. O AgenticOS não tem nenhum deles.
- Seu catálogo de mais de 3.000 ferramentas, mais seus próprios servidores MCP, cobre seu trabalho.
- O processamento nos EUA e seus termos de retenção atendem aos seus requisitos.

## Use-os juntos { #use-them-together }

Mantenha o Sauna para a própria caixa de entrada de uma pessoa. Use o AgenticOS para os agentes dos quais uma equipe ou seus clientes dependem. Um agente do AgenticOS pode vigiar uma caixa de correio por meio de um [gatilho do Gmail](../triggers.md#gmail-1-minute-and-no-secret-anywhere), executar em um cronograma como uma rotina, lembrar o que aprende com [memória](../reference/capabilities.md#memory-files) e publicar [aplicativos](../reference/capabilities.md#artifacts), sob os orçamentos e aprovações acima.

## Teste uma pergunta do manual { #try-one-handbook-question }

Use a [cenário de teste de documentos compartilhado](../howto/first-document-agent.md). Faça as perguntas suportada e de política ausente em ambos. Depois, dê a resposta a um colega. Com o Sauna, eles precisam de sua própria conta, ou você compartilha seu Sauna com eles; com o AgenticOS, eles abrem o agente que você compartilhou ou uma [página hospedada](../channels.md#a-hosted-page). Registre o resultado com o [método de comparação](comparison.md#a-shared-trial).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa ao Sauna? { #is-agenticos-an-alternative-to-sauna }

Sim, se você quer agentes para uma equipe em vez de um assistente por pessoa. O AgenticOS executa muitos agentes, cada um com suas próprias instruções, acesso, conhecimento e orçamento, na sua própria infraestrutura. O Sauna é mais rápido de começar para a caixa de entrada de uma pessoa e executa em sua própria nuvem.

### Onde o Sauna armazena dados? { #where-does-sauna-store-data }

Sua página de segurança diz que, para clientes dos EUA, a infraestrutura e o armazenamento de dados ficam nos Estados Unidos, e sua política de privacidade diz que os dados podem ser processados nos EUA e onde quer que seus subprocessadores operem. O AgenticOS mantém seus dados na sua própria implantação, onde quer que você o execute: conversas, documentos e vetores no seu Postgres, arquivos enviados e workspaces de sandbox em seus volumes, e estado de curta duração no Redis.

### Como os preços se comparam? { #how-does-pricing-compare }

O Sauna tem um plano gratuito com 10 créditos por dia, ou 20 com um cartão verificado, e planos pagos de $29 a $999 por mês, cobrados mensalmente. O AgenticOS não tem taxa de licença: você paga os provedores de modelo diretamente, e cada agente tem seu próprio orçamento mensal.

### O AgenticOS pode ler meu e-mail como o Sauna? { #can-agenticos-read-my-email-like-sauna }

Um agente pode, se você o conectar. Um gatilho do Gmail executa um agente em e-mail novo, e um servidor MCP para sua caixa de correio permite que ele leia e rascunhe. Cada escrita pode esperar por aprovação.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Viktor](viktor.md) · [AgenticOS vs ChatGPT](chatgpt.md) · [AgenticOS vs Claude](claude-apps.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Preços do Sauna](https://www.sauna.ai/pricing): planos, créditos, modelos por plano, superfícies, compartilhamento, autonomia e cobrança apenas mensal.
- [Segurança](https://www.sauna.ai/security): SOC 2 Type II, CASA, criptografia, infraestrutura hospedada nos EUA para clientes dos EUA, conexões MCP e API.
- [Política de privacidade](https://www.sauna.ai/privacy): pesquisa na web na entrada, retenção zero de dados e suas exceções, pixels de publicidade, transferências internacionais e períodos de retenção.
