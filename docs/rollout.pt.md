---
source_sha: "6ff659040810"
title: "Implantar e operar o AgenticOS"
description: "Atribua responsabilidades, entenda custos operacionais e delimite ajuda de implementação."
---

# Implantar e operar o AgenticOS { #deploy-and-operate-agenticos }

O AgenticOS é um aplicativo que sua organização opera. Comece com [uma tarefa verificável](howto/first-document-agent.md) e depois decida quem mantém a implantação e quem é responsável pelo trabalho do agente.

## Quem mantém o quê { #who-maintains-what }

| Área | Responsabilidade operacional |
| --- | --- |
| Hospedagem e atualizações | Implantar serviços, monitorar capacidade, revisar versões e planejar atualizações |
| Backup e recuperação | Fazer backup de bancos de dados e dados de workspace necessários, proteger chaves e testar restauração |
| Fontes e comportamento | Manter documentos, instruções, skills e versões publicadas atualizados |
| Acesso e segredos | Manter identidades, concessões de recursos, credenciais de provedor e rotação |
| Falhas e aprovações | Inspecionar execuções, rotear incidentes e atribuir tomadores de decisão autorizados |
| Serviços externos | Revisar destinos de modelo, analisador, embedding, ferramenta, sandbox, canal e rastreamento |

Use [instalação](install.md), [implantação](deployment.md), [segredos](secrets.md), [permissões](permissions.md) e [segurança](security.md) para detalhes de implementação. Mantenha evidências de restauração e contatos operacionais com sua implantação. Um agente publicado não substitui esse trabalho.

## Custos e opções de entrega { #costs-and-delivery-options }

Conte uso de modelo, infraestrutura, serviços externos, implementação e tempo operacional contínuo. O gasto registrado de execuções é apenas parte desse total. Verifique as [licenças do projeto e dos componentes](licenses.md) para sua implantação.

Você pode operar o AgenticOS você mesmo. A Vstorm pode ajudar separadamente com implantação na infraestrutura do cliente, documentação, criação de processos e desenvolvimento personalizado. Um serviço contínuo de manutenção exige escopo e responsabilidades acordados. Nenhum preço padrão, suporte incluído ou SLA decorre de instalar o projeto de código aberto.

Para ajuda de implementação, contate a [Vstorm](https://vstorm.co/) ou Kacper com a tarefa, tipos de fonte, restrições de infraestrutura e responsável operacional. Documentos privados não são necessários para a primeira conversa.

<span id="what-your-security-review-will-ask"></span>

## Limites a verificar { #boundaries-to-verify }

Auto-hospedagem não significa operação offline. Um modelo de chat local muda um caminho de dados; análise, embeddings, ferramentas, sandboxes hospedadas, canais e rastreamento ainda podem usar serviços externos. Revise a [declaração de fluxo de dados](security.md).

A cobertura de aprovação depende da capacidade e configuração selecionadas. Verificações de orçamento usam gasto registrado antes de uma chamada de modelo e não garantem excesso zero. Concessões de coleção não estabelecem herança das ACLs de documentos de todo sistema de origem. Teste as identidades e a tarefa reais, usando [governança](governance.md) e [acesso a coleções](file-processing.md).

## Avaliar o piloto { #evaluate-the-pilot }

Registre a maneira atual de fazer a tarefa, perguntas de aceitação, versão da fonte, modelo, ferramentas e resultados reais. Inclua informações ausentes, execuções que falharam, esforço de revisão e uso. Mude um fato da fonte e repita antes de expandir o escopo.

Use [comparações](about/comparison.md) ao selecionar uma plataforma e [ajuda](help.md) para problemas reproduzíveis. Um piloto pode justificar estender, corrigir ou parar um caso de uso; não é um resultado de negócio prometido.
