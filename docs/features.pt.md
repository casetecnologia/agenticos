---
source_sha: "7f549b47ade7"
---

# Funcionalidades { #features }

O AgenticOS oferece o seguinte.

## O código define, a configuração compõe { #code-defines-configuration-composes }

Essa única frase é todo o projeto, e ela descreve duas metades que,
propositalmente, não são o mesmo trabalho.

**Uma equipe de negócio monta agentes em um navegador.** Instruções, um modelo, um conjunto
de capacidades (capabilities), um orçamento — sem Python, sem pull request, sem release. A especificação (spec) é
um documento, então ela é versionada ao publicar e exportada como YAML para seu próprio repositório git.

Um navegador é tudo de que o console precisa. O [aplicativo para desktop](desktop.md) envolve o mesmo
console para quem quer tê-lo no dock — com um mascote e um atalho de captura de tela -
e é um complemento, não uma segunda maneira de executar a plataforma.

**Engenheiros estendem o que há para compor.** Uma capacidade é Python tipado e testado
neste repositório: uma ferramenta que o modelo pode chamar, uma barreira de proteção (guardrail), uma estratégia de
compactação, um conector. Você adiciona uma, e a partir desse momento ela é um toggle no
Builder (construtor) de todo mundo.

A regra entre as duas metades é a parte que sustenta tudo:

!!! quote "A configuração só tem acesso ao que o código registrou"

    É exatamente isso que torna um Builder sem código seguro para entregar a alguém que
    não é engenheiro. Essa pessoa não pode inventar uma ferramenta, ampliar um escopo nem acessar um
    sistema que ninguém conectou — o pior que pode fazer é montar coisas que já
    estavam aprovadas.

Então o teto não é um arquivo de configuração. É o que seus engenheiros colocarem no
registro, e a plataforma é Apache-2.0, então isso inclui qualquer coisa que você escreva
para seu próprio caso de uso.

| Você quer | Você faz |
|---|---|
| Uma resposta diferente de um agente | Edita as instruções e publica. Segundos, sem engenheiro |
| Uma ferramenta para um produto SaaS | Aponta para [um servidor MCP](mcp.md). Normalmente sem código algum |
| Uma ferramenta que ninguém escreveu | [Adiciona uma capacidade](howto/add-capability.md) — Python tipado, e ela aparece no Builder |
| Uma ingestão, um canal ou um conector diferente | [Estende a plataforma](resources/index.md#extending-the-platform); o mesmo padrão a cada vez |
| Tudo moldado para um único processo | Faz um fork. É a sua implantação e o seu código-fonte |

!!! tip "A divisão é o ponto"

    A pessoa que sabe o que o agente deve dizer raramente é a pessoa com
    acesso de commit — e a pessoa que sabe escrever uma ferramenta não deveria passar
    a semana com alterações de redação. Essa é a linha que permite que ambas trabalhem
    sem esperar pela outra.

!!! info "Por que isso é chamado de sistema operacional"

    Porque a palavra é uma especificação, e não um rótulo: processos,
    limites de recursos, controle de acesso, drivers, um sistema de arquivos, um shell para muitas
    interfaces e um registro de auditoria. Cada um tem um mecanismo nesta página.
    [Os sete, e como testar qualquer outro produto contra eles →](about/index.md#what-makes-something-an-operating-system-for-agents)

## Construído em uma interface, versionado ao publicar { #built-in-a-ui-versioned-on-publish }

Você constrói o agente no navegador. Quando o publica, a spec é congelada como uma
versão e é essa versão que é executada — um rascunho que você ainda está editando nunca
alcança ninguém.

Cada versão publicada continua legível, então *como era este agente em
março* é uma pergunta com uma resposta.

## Exportável para seu próprio repositório { #exportable-into-your-own-repository }

A spec é exportada como YAML. Faça commit dela, revise-a em um pull request, compare duas
versões, restaure uma. É o seu arquivo, no seu histórico do git, em um formato que
não precisa do AgenticOS para ser lido.

A importação vai na direção contrária, então uma spec escrita à mão é um agente de primeira classe.

## O que um agente realmente pode fazer { #what-an-agent-can-actually-do }

Você decide ativando cada capacidade, uma de cada vez, no Builder. Nada disso é
um plugin que alguém instala, um arquivo Python que alguém implanta ou um prompt que alguém
espera que o modelo obedeça — um agente não pode ter acesso a uma capacidade que está desativada,
independentemente do que suas instruções digam.

| O agente pode… | Ative |
|---|---|
| **Responder a partir do que sua empresa sabe** — seus documentos, seus procedimentos escritos, o que tiver sido anexado a esta conversa e os serviços que você monta como pastas, como um Drive ou um repositório | Pesquisa de conhecimento · Skills · Contexto · Terminal virtual |
| **Lembrar, e consultar** — manter notas entre conversas, recordar um fato pelo significado ou encontrar o que foi realmente dito em uma conversa passada e lê-lo de volta | Memória · Conversas passadas |
| **Ir e descobrir** — pesquisar na web, ler uma página adequadamente ou conduzir um navegador de verdade por um site que exige cliques | Pesquisa na web · Ler páginas da web · Navegador web |
| **Fazer o trabalho, não descrevê-lo** — executar Python sobre um arquivo, manter um workspace (espaço de trabalho) com um shell, desenhar um gráfico, gerar uma imagem, ler um texto em voz alta ou fazer um clipe curto | Cálculos · Sandbox · Gráficos · Geração de imagens · Texto para fala · Geração de vídeo |
| **Lidar com trabalho grande demais para uma única resposta** — delegar a especialistas, manter uma lista de tarefas, pensar por mais tempo antes de responder, sustentar uma conversa longa sem perder o início dela | Delegação · Planejamento · Pensamento · Conversas longas |
| **Ficar dentro dos limites** — mascarar ou bloquear o que não deve passar, limitar o que uma ferramenta pode retornar, saber qual é a data de hoje | Barreiras de proteção · Limites de saída de ferramenta · Data e hora |

Cada uma carrega suas próprias configurações, seu próprio escopo de permissão e — onde atua
no mundo externo — sua própria configuração de aprovação. Ativar uma é uma decisão
que alguém toma sobre *este* agente, não uma alteração na plataforma.

[Cada capacidade, suas ferramentas e sua configuração →](reference/capabilities.md)

## Qualquer modelo, de 28 provedores { #any-model-from-28-providers }

OpenAI, Anthropic, Google, Groq, Mistral, Bedrock, Vertex, um Ollama no seu próprio
hardware, um proxy LiteLLM na frente de tudo isso.

Um **perfil de modelo** referencia o modelo, seus parâmetros e seus fallbacks; os agentes
apontam para o perfil. Altere o perfil e cada agente que o usa é atualizado —
sem que uma única spec seja republicada.

As chaves são por organização, seladas no cofre (vault) e nunca retornadas por nenhum
endpoint.

[Modelos e provedores →](models.md)

## Qualquer servidor MCP, por URL { #any-mcp-server-by-url }

Conecte um servidor e suas ferramentas aparecem na Toolbox, com namespaces para que dois servidores
que oferecem `search` não colidam.

**Mais de 4.700 servidores estão na galeria** — a contagem que a página de servidores MCP mostra.
Os comuns — GitHub, Linear, Notion, Slack, Stripe, Postgres — chegam com
seus fluxos OAuth já conectados, porque alguém aqui conectou cada um deles
e verificou. Os demais são espelhados do registro público de MCP e
pesquisáveis por nome: ninguém aqui revisou esses, a lista diz de que tipo é cada linha,
e uma listagem que uma verificação encontrou morta, quebrada ou duplicada é deixada de fora.

!!! info

    É por isso que o catálogo de capacidades é curto e continua curto. Uma integração
    com um produto SaaS é uma conexão MCP, não um módulo Python que alguém
    neste repositório precise manter atualizado acompanhando a API desse produto.

[Conexões MCP →](mcp.md)

## Conhecimento que fica no seu hardware { #knowledge-that-stays-on-your-hardware }

Envie documentos, ou sincronize uma pasta do Google Drive ou um bucket S3. O AgenticOS os analisa,
os divide em trechos, os incorpora (embeddings) no pgvector e os mantém no *seu* Postgres.

**Como ele os lê é você quem decide**, por coleção e substituível por
upload — o que é incomum, e é aí que a qualidade da busca realmente melhora:

| | |
|---|---|
| **Analisador de PDF** | `pymupdf` — local, rápido e o único que extrai imagens incorporadas para descrição · `liteparse` — local e ciente do layout, mantendo tabelas como grades ASCII em vez de achatá-las · `llamaparse` — um serviço em nuvem cobrado por página que retorna markdown · `docling` — um Docling Serve que você mesmo hospeda, mantendo layout, tabelas e páginas |
| **Divisão em trechos** | `recursive`, `markdown`, `fixed` ou `structured` (pela estrutura do documento: tabelas, listas e código mantidos inteiros), com seu próprio tamanho e sobreposição |
| **OCR** | Sob demanda ou automático, com um idioma |
| **Imagens em documentos** | Descritas por um perfil de modelo que você escolhe, com seu próprio prompt |

Os embeddings são indexados por organização. Um vetor escrito para um tenant (organização) não pode ser
lido por outro, e isso é imposto pelo esquema, e não por uma cláusula `WHERE`
que alguém precise lembrar.

O modelo de embedding é fixado quando uma coleção é criada, porque dois modelos de
largura igual escrevem em espaços diferentes que a pesquisa continuaria comparando.

[Processamento de arquivos →](file-processing.md) · [Skills →](skills.md)

## Um agente, cada superfície { #one-agent-every-surface }

Publique uma vez. O mesmo executor responde em todas estas:

- **Chat web** no console
- **Uma página hospedada** para a qual você pode enviar um link a alguém
- **Um widget incorporável** para seu próprio site
- **A API HTTP**, e um WebSocket bruto para streaming
- **Slack**, **Telegram**, **Mattermost**, **Discord** e **Matrix**, onde uma `@mention` é executada como a
  pessoa que a enviou — não como o bot
- **WhatsApp**, em conversas diretas, respondido em texto, com um membro vinculado por um código
  enviado a partir do chat
- **Feishu** e **Lark**, por WebSocket ou webhooks criptografados, em conversas diretas
  e em tópicos de grupo, respondidos com cartões que aprovações e perguntas usam como
  botões
- **Zalo**, em conversas diretas, com aprovações e perguntas respondidas por número

A transcrição de fala em texto também usa o provedor da própria organização
nestas superfícies: ditado no chat web, em uma página hospedada e no widget, e notas de voz
transcritas no Slack, Telegram, Mattermost, Discord e Matrix.

**Chamadas de voz** permitem que uma pessoa fale com um agente publicado e o interrompa, no chat
web, em uma página hospedada ou no widget. O agente mantém suas ferramentas, conhecimento,
aprovações e orçamentos, cada turno é salvo como texto na conversa e nenhum
áudio é armazenado. As chamadas ficam desativadas até uma organização ativá-las, e carregam
seus próprios limites de tempo e de minutos mensais. Os modelos em tempo real da OpenAI são testados
ao vivo; Azure OpenAI, Gemini Live e xAI ainda não foram verificados ao vivo.

[Superfícies →](channels.md) · [Conversas de voz →](voice.md)

## Orçamentos que realmente param uma execução { #budgets-that-actually-stop-a-run }

Verificados **antes** de cada requisição ao modelo, não somados depois.

Uma execução que falha ainda registra o que gastou, porque um orçamento que só conta
sucessos não é um orçamento. Alertas disparam nos limites que você definir, por agente.

## Aprovação onde você quer uma pessoa { #approval-where-you-want-a-person }

Escolha quais ferramentas aguardam uma pessoa antes de serem executadas: por capacidade, substituído
por ferramenta e por servidor MCP. Nada aguarda até você pedir, então uma execução em um canal
ou em um agendamento nunca fica em espera em uma barreira que ninguém escolheu.

Uma aprovação é decidida uma vez. Uma segunda decisão sobre uma aprovação já decidida é recusada —
o que parece óbvio até você ver a condição de corrida que torna isso necessário.

[Governança →](governance.md)

## Permissões no código, papéis compostos a partir delas { #permissions-in-code-roles-composed-from-them }

Os pontos de chamada verificam permissões, nunca nomes de papéis. Um papel é um conjunto de permissões
de um catálogo, e uma **concessão (grant)** amplia o que uma pessoa pode fazer com um único registro.

Uma concessão nunca restringe. Um Viewer (leitor) com uma concessão explícita de `edit` em um agente pode
editar esse agente — e nada mais.

[Permissões →](permissions.md)

## Segredos selados por organização { #secrets-sealed-per-organization }

Chaves de provedor, tokens de bot, credenciais MCP — um mecanismo, `app/core/vault.py`,
e deliberadamente nenhum segundo.

Um texto cifrado copiado da linha do banco de dados de um tenant não pode ser descriptografado por
outro. Nenhuma resposta, linha de log ou entrada de auditoria jamais carrega uma chave em texto simples.

[Segredos e o cofre →](secrets.md)

## Multiorganização (multi-tenant), no esquema { #multi-tenant-in-the-schema }

O isolamento de organização são restrições e chaves, não convenção. Os testes interessantes
neste repositório são os que verificam uma *recusa*: uma leitura entre tenants,
um escopo não concedido, uma violação de orçamento, uma segunda decisão sobre uma aprovação
já decidida.

## Fluxos de trabalho (workflows), quando um trabalho tem mais de uma etapa { #workflows-when-a-job-is-more-than-one-step }

Alguns trabalhos são uma sequência, não uma única resposta: ler um registro, chamar um agente,
ramificar com base no que ele diz, percorrer uma lista. Você constrói isso em uma tela — arrasta as
etapas, conecta a saída de uma etapa à próxima e publica como uma versão
imutável, o mesmo formato rascunho-depois-publicação que um agente tem.

As entradas de cada etapa são um valor que você digita ou um valor lido de uma etapa anterior, e
o editor só oferece uma fonte que é realmente acessível e carrega o tipo
certo. O rascunho é salvo automaticamente conforme você edita, e publicar verifica novamente todo o
grafo antes de congelar uma versão.

[Fluxos de trabalho →](workflows.md) · [Virtual Tables →](virtual-tables.md)

## Gatilhos, para um agente ser executado sem você { #triggers-so-an-agent-runs-without-you }

Agende uma execução, ou dispare uma em um evento. A mesma spec, o mesmo orçamento, a mesma
trilha de auditoria — só que ninguém digitando.

[Gatilhos →](triggers.md)

## Auto-hospedado, e claro sobre o que sai { #self-hosted-and-quiet }

Docker Compose, seu Postgres, seu Redis, seu hardware.

Seus prompts, conversas e documentos ficam na sua própria implantação, em seu
banco de dados e armazenamento. Eles não vão a lugar nenhum a menos que você adicione algo que indique um
destino: um perfil de modelo, um provedor de embedding ou de análise para uma coleção,
um servidor MCP ou um canal. Os preços dos modelos vêm de um snapshot embutido na
release.

Um relatório vem ativado por padrão: [diagnósticos da implantação](configuration.md#diagnostics).
Uma vez por hora, o worker envia a versão, a saúde do banco de dados e do worker, contagens aproximadas
de uso e contagens de execuções, tarefas e ingestões com falha por categoria fechada.
Navegadores com sessão iniciada e os aplicativos para desktop e celular enviam um sinal de atividade pseudônimo
diretamente ao coletor. Nenhum prompt, conversa, nome de arquivo, nome de conta,
endereço de e-mail, chave de provedor ou mensagem de exceção é enviado. Defina
`DIAGNOSTICS_ENABLED=false` para desativá-lo, ou aponte `DIAGNOSTICS_COLLECTOR_URL`
para um coletor que você execute.

## Código aberto { #open-source }

Apache 2.0, auditável e aberto a fork. O formato da spec é versionado, então um documento
que você exporta hoje ainda carrega amanhã.

[Instale →](install.md) · [Construa seu primeiro agente →](first-agent.md)
