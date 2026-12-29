---
source_sha: "a2e95d7f0d80"
title: "AgenticOS vs Wonderful"
seo_title: "AgenticOS vs Wonderful: uma plataforma de IA corporativa que você possui"
description: "Compare o sistema operacional de IA corporativo entregue da Wonderful com o AgenticOS, uma plataforma de agentes de código aberto que você possui e executa, com ajuda de implementação da Vstorm."
---

# AgenticOS vs Wonderful { #agenticos-vs-wonderful }

A Wonderful vende uma plataforma de IA corporativa fechada junto com equipes destacadas para o cliente, que constroem os agentes dentro da sua organização e entregam a propriedade em fases. O AgenticOS é uma plataforma aberta que sua organização possui desde o primeiro dia. Seu código-fonte é Apache-2.0, ele executa na sua infraestrutura e a ajuda de implementação da Vstorm é delimitada separadamente.

A pergunta não é tanto qual software é melhor, mas o que você quer que seja seu quando o projeto terminar: um contrato com um fornecedor de plataforma ou a própria plataforma.

Mantido pela equipe do AgenticOS na Vstorm. Fontes verificadas em 21 de outubro de 2026. Linha de base do AgenticOS: v1.10.0. Escopo da Wonderful: suas páginas públicas de sistema operacional de IA, implantação, agentes, gateway e segurança e anúncio de financiamento, não um contrato negociado nem uma conta testada.

As afirmações de recursos do AgenticOS foram atualizadas em 27 de novembro de 2026 em relação à v1.95.0. A data de verificação das fontes do fornecedor acima permanece inalterada; isto não é uma nova auditoria de preços do fornecedor.

## Em resumo { #at-a-glance }

| Área | Wonderful | AgenticOS |
| --- | --- | --- |
| O que você compra | Uma plataforma com equipes de implantação e estrategistas | Software que você executa; ajuda de implementação acordada separadamente |
| Código-fonte | Proprietário; exportação de agentes e configuração por sua interface ou API | Apache-2.0; a plataforma inteira é legível e pode receber fork |
| Onde executa | SaaS multiorganização (multi-tenant), tenant (organização) único, sua nuvem, ou local (on-premises) isolado da rede (air-gapped) | Sua infraestrutura, com Docker Compose |
| Preços | Não publicados; conduzidos por vendas | Sem taxa de licença; modelos, infraestrutura e quaisquer serviços acordados |
| Canais | Voz, chat, e-mail, documentos e outros canais | Chat web com chamadas de voz, widget, página hospedada, API HTTP, WebSocket, Slack, Microsoft Teams, Telegram, Mattermost, Discord, Matrix, SMS, e-mail, iMessage, chamadas telefônicas |
| Modelos | Direcionados por tarefa pela plataforma | Sua escolha entre 28 provedores, definida por perfil de modelo |
| Governança | AI Gateway com tetos de orçamento por equipe e registros de auditoria | Orçamentos por agente e por organização, aprovações e um registro de auditoria à prova de adulteração |
| Afirmações de conformidade | SOC 2 Type II, ISO 27001:2022, PCI DSS, GDPR, alinhado à Lei de IA da UE | Seus controles na sua infraestrutura; veja [segurança](../security.md) |

## Onde o AgenticOS vai além { #where-agenticos-goes-further }

### Você possui a plataforma, não uma licença para ela { #you-own-the-platform-not-a-licence-to-it }

A Wonderful descreve exportações de agentes, skills (habilidades), ferramentas e configuração de governança, e uma API sem interface (headless). Esse é um compromisso real. O ambiente de execução permanece fechado, de modo que um agente exportado ainda precisa de um lugar para executar.

Com o AgenticOS, o ambiente de execução é a parte que você possui. O código-fonte é Apache-2.0, as especificações (specs) [exportam como YAML](../features.md#exportable-into-your-own-repository) para o seu repositório, e os dados ficam em armazenamentos que você executa: Postgres, mais os volumes de mídia e workspace (espaço de trabalho) que [um backup cobre](../deploy.md#backups). Se você se separar da Vstorm, a implantação continua executando e outra equipe pode operá-la.

### Um modelo de custo que você pode ver antes de assinar { #a-cost-model-you-can-see-before-you-sign }

A Wonderful não publica preços. O AgenticOS não tem taxa de licença nem por assento. Você paga seus provedores de modelo às suas tarifas, a [tela de custos](../governance.md#what-the-cost-screen-shows) mostra o que cada agente gastou, e [orçamentos](../governance.md#budgets) param um agente antes da próxima requisição ao modelo assim que ele atinge seu teto. O escopo de implementação com a Vstorm é acordado por projeto.

### Sua equipe mantém o conhecimento prático { #your-team-keeps-the-know-how }

O modelo de entrega da Wonderful passa do trabalho conduzido pela Wonderful para a propriedade do cliente em fases. O AgenticOS é construído para que suas próprias pessoas possam mudar agentes desde o início. Um proprietário de negócio edita instruções e publica uma [versão](../concepts.md#version). Um engenheiro acrescenta uma [capacidade (capability)](../howto/add-capability.md) em Python tipado, e ela aparece para todos usarem.

### Controles que você pode inspecionar { #controls-you-can-inspect }

As certificações da Wonderful cobrem seu próprio serviço. Com o AgenticOS, você inspeciona os próprios controles: o [catálogo de permissões](../permissions.md), o [cofre (vault)](../secrets.md#envelope-encryption), o [registro de auditoria](../governance.md#audit) e sua cadeia de hashes, e os [testes de recusa](../security.md#the-refusals-as-a-set) que executam em CI. O [perfil HIPAA](../security.md#the-hipaa-profile-and-what-it-does-not-claim) e o comando `data-protection-report` fornecem evidência para uma implantação. Sua certificação cobre sua implantação.

## Quando a Wonderful é a melhor opção { #when-wonderful-is-the-better-fit }

- Você quer um fornecedor para possuir a entrega de ponta a ponta, em muitos mercados e idiomas.
- Agentes de voz voltados ao cliente no telefone, entregues e ajustados pelo fornecedor, são o caso de uso principal. O AgenticOS recebe [chamadas telefônicas](../voice.md#telephone-calls) por meio do seu próprio número Twilio e tem um canal de SMS, mas nenhum canal de WhatsApp e nenhuma equipe de implantação própria.
- Você precisa das próprias certificações de um fornecedor, como SOC 2 Type II e PCI DSS, em vez dos seus próprios controles.

## Perguntas para o acordo de entrega { #questions-for-the-delivery-agreement }

Faça as mesmas perguntas a ambos os fornecedores.

| Área | Defina antes do piloto |
| --- | --- |
| Infraestrutura | Onde cada componente executa, e quem o atualiza e restaura? |
| Dados e acesso | Quais serviços recebem dados, e quem mantém identidades e credenciais? |
| Processo | Quem define a tarefa, trata exceções e aceita seus resultados? |
| Suporte | Quem trata incidentes, com qual cobertura acordada? |
| Saída | Que código, configuração e dados o cliente pode manter, e pode continuar executando sem o fornecedor? |

Com o AgenticOS, a Vstorm pode discutir instalação em infraestrutura do cliente, documentação, projeto de processo e desenvolvimento personalizado. Suporte, manutenção, integrações e compromissos de resposta são acordados para o projeto; eles não vêm automaticamente com o repositório.

Defina uma tarefa verificável usando o [exemplo de documento](../howto/first-document-agent.md) e o [guia de operação](../rollout.md). Para ajuda de implementação, contate a [Vstorm](https://vstorm.co/) ou Kacper. Compare o escopo de entrega acordado ao lado dos [critérios de software](comparison.md).

## Perguntas frequentes { #frequently-asked-questions }

### O AgenticOS é uma alternativa à Wonderful? { #is-agenticos-an-alternative-to-wonderful }

Para organizações que querem possuir a plataforma, sim. O AgenticOS é de código aberto e executa na sua infraestrutura, e a Vstorm pode ajudar a implementá-lo. A Wonderful entrega uma plataforma fechada com suas próprias equipes de implantação.

### O AgenticOS pode ser implantado localmente? { #can-agenticos-be-deployed-on-premises }

Sim. Ele executa com Docker Compose no seu próprio host. Com um modelo local, o caminho inteiro pode permanecer na sua rede.

### O AgenticOS suporta agentes de voz ou WhatsApp? { #does-agenticos-support-voice-or-whatsapp-agents }

Voz, em parte: desde a 1.10.0, um membro ou um visitante pode [ligar para um agente](../voice.md) a partir do chat web, do widget ou de uma página hospedada, e notas de voz enviadas a um bot de canal são transcritas. Um número Twilio também pode receber [chamadas telefônicas](../voice.md#telephone-calls) para um embed de voz publicado e textos pelo canal de [SMS](../channels.md#sms). Ainda não há canal de WhatsApp.

### O que acontece se pararmos de trabalhar com a Vstorm? { #what-happens-if-we-stop-working-with-vstorm }

A implantação continua executando. O código-fonte é Apache-2.0, as specs exportam como YAML e os dados estão em armazenamentos que você executa: Postgres mais volumes de mídia e workspace. Outra equipe pode operá-la.

## Comparações relacionadas { #related-comparisons }

[AgenticOS vs Copilot Studio](copilot-studio.md) · [AgenticOS vs Viktor](viktor.md) · [AgenticOS vs Dify](dify.md) · [Todas as comparações](comparison.md)

## Fontes { #sources }

- [Wonderful AI OS](https://www.wonderful.ai/ai-os): componentes, opcionalidade de modelo, opções de implantação e afirmações de conformidade.
- [Implantação](https://www.wonderful.ai/deployment): os quatro modelos de implantação e as equipes destacadas para o cliente.
- [Agentes](https://www.wonderful.ai/agents): canais, workspaces, versionamento e permissões.
- [AI Gateway](https://www.wonderful.ai/ai-gateway): tetos de orçamento, acesso a modelos por papel e registros de auditoria.
- [Aberto por padrão](https://www.wonderful.ai/blog-articles/open-by-default-competitive-by-design): exportações e a API sem interface.
- [Anúncio da Série C](https://www.wonderful.ai/blog-articles/wonderful-raises-550m-series-c): mercados, tamanho da empresa e implantação local.
