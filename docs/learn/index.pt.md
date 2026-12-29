---
source_sha: "f7d97e79857b"
---

# Aprenda { #learn }

As seções abaixo são a maneira recomendada de aprender o AgenticOS, em ordem. Leia-as como um curso: cada uma assume as anteriores, e nenhuma assume que você leu o código-fonte.

## Primeiros passos { #get-started }

Você precisa de uma pilha em execução e um agente que responda a você. Cerca de vinte minutos.

<div class="grid cards" markdown>

- :material-download:{ .lg .middle } **[Instalar](../install.md)**

    Docker Compose, ou os serviços à mão. Cinco minutos até uma pilha que você pode abrir em um navegador.

- :material-rocket-launch:{ .lg .middle } **[Seu primeiro agente](../first-agent.md)**

    Uma chave de provedor, um agente, uma versão publicada, uma execução (run) que custou algo.

- :material-lightbulb:{ .lg .middle } **[Conceitos](../concepts.md)**

    Especificação (spec), versão, exposição, gatilho, execução. Cinco substantivos. Todo o resto é construído a partir deles, portanto esta é a página para reler quando algo surpreender você.

</div>

!!! tip

    Leia **Conceitos** mesmo se estiver com pressa. A maior parte da confusão sobre esta plataforma é um desses cinco substantivos sendo tomado por outro — uma *spec* por uma *versão*, uma *exposição* por um *gatilho*.

!!! tip "Perdido no console?"

    [O console](../console.md) é o mapa de cada área — para que cada uma serve e qual página a explica.

## Construa o agente { #build-the-agent }

Agora torne-o bom. Cada página aqui é uma coisa que você dá ao agente, e elas são independentes — pegue as de que seu agente precisa.

<div class="grid cards" markdown>

- :material-compass-outline:{ .lg .middle } **[Escolhendo um modelo](../choosing-models.md)**

    Qual modelo este agente deve usar — pesos abertos ou fechados, o que impulsiona a conta e como mudar de ideia depois.

- :material-brain:{ .lg .middle } **[Modelos e provedores](../models.md)**

    28 provedores, perfis de modelo, alternativas de contingência (fallbacks) e quanto um token realmente custa.

- :material-school:{ .lg .middle } **[Skills (habilidades)](../skills.md)**

    Conhecimento prático escrito que o agente carrega apenas quando decide que é relevante.

- :material-text-box-outline:{ .lg .middle } **[Arquivos de contexto](../context.md)**

    Conhecimento permanente escrito uma vez e vinculado a muitos agentes — um glossário, um guia de tom, uma matriz de escalonamento.

- :material-file-document-multiple:{ .lg .middle } **[Conhecimento](../file-processing.md)**

    Enviar, analisar, dividir em trechos, gerar embedding. Coleções e sincronizar uma pasta do Drive ou um bucket para uma.

- :material-connection:{ .lg .middle } **[Conexões MCP](../mcp.md)**

    Qualquer servidor MCP por URL, e 59 no seletor com OAuth já ligado.

- :material-console:{ .lg .middle } **[A sandbox](../sandbox.md)**

    Arquivos e um shell, isolados, com um tempo de vida.

- :material-clock-outline:{ .lg .middle } **[Gatilhos](../triggers.md)**

    Uma execução que acontece em um cronograma ou em um evento, sem ninguém digitando.

</div>

## Coloque diante das pessoas { #put-it-in-front-of-people }

Um agente a que ninguém pode ter acesso é um rascunho. É assim que ele sai do console.

<div class="grid cards" markdown>

- :material-source-branch:{ .lg .middle } **[Ambientes](../environments.md)**

    `staging` e `production` como nomes fixados a versões, de modo que publicar e lançar são duas decisões.

- :material-forum:{ .lg .middle } **[Superfícies](../channels.md)**

    Chat web, uma página hospedada, um widget incorporável, a API HTTP, Slack, Telegram e Mattermost — um executor atrás de todos eles.

- :material-server:{ .lg .middle } **[A própria implantação](../deployment.md)**

    Sua identidade, sua política de cadastro, seus avisos. As coisas que são sobre a instalação, e não sobre um agente.

- :material-cloud-upload:{ .lg .middle } **[Implantar](../deploy.md)**

    Colocar a plataforma em um host.

- :material-account-group:{ .lg .middle } **[Colocando em uso](../rollout.md)**

    Quem faz o quê, primeiros noventa dias realistas, quanto custa e as perguntas que sua revisão de segurança fará.

</div>

## Mantenha sob controle { #keep-it-under-control }

A parte que a maioria dos frameworks de agentes deixa para você. Leia-a antes de dar a um agente uma ferramenta que gasta dinheiro ou escreve em algo.

<div class="grid cards" markdown>

- :material-account-key:{ .lg .middle } **[Permissões](../permissions.md)**

    Três camadas: o que um papel permite, o que uma concessão (grant) amplia, aquilo a que um escopo permite que uma ferramenta tenha acesso.

- :material-shield-check:{ .lg .middle } **[Governança](../governance.md)**

    Orçamentos verificados antes da requisição, aprovações decididas uma vez, alertas e uma trilha de auditoria que mantém o valor, e não a linha.

- :material-lock:{ .lg .middle } **[Segredos e o cofre (vault)](../secrets.md)**

    Um mecanismo para cada credencial em repouso, e deliberadamente nenhum segundo.

</div>

## Guias práticos — receitas { #how-to-recipes }

Respostas curtas a perguntas específicas, assim que você souber se orientar.

- [Escreva as instruções de um agente](../howto/customize-agent-prompt.md)
- [Configure fontes de sincronização](../howto/configure-sync-sources.md)
- [Use avaliações de mensagens](../howto/use-ratings.md)

Procurando como *estender* a plataforma em Python — uma nova capacidade (capability), um novo conector, um novo endpoint? Isso fica em [Recursos](../resources/index.md#extending-the-platform).

## Para onde ir depois { #where-to-go-next }

Quando você souber como a plataforma se comporta e quiser saber exatamente o que uma configuração, um comando ou um campo de spec faz, isso é [Referência](../configuration.md).
