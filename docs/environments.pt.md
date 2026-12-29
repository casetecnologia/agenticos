---
source_sha: "d06c836bb610"
---

# Ambientes { #environments }

Publicar um agente gera uma [versão](concepts.md#version). Um **ambiente** é
um nome que aponta para uma delas — `production`, `staging`, `dev` — para que você possa
experimentar uma nova versão em algum lugar antes que todo mundo a encontre.

Sem ambientes, publicar e lançar são o mesmo ato. Com eles, são
duas decisões: gerar a versão e colocá-la em algum lugar.

## O que é um ambiente { #what-an-environment-is }

Um nome, uma versão à qual ele está fixado e, opcionalmente, seu próprio destino de tracing.
Todo agente tem um ambiente **padrão**, e é isso que uma superfície simples obtém
quando ninguém disse o contrário.

| | |
|---|---|
| **Nome** | Em letras minúsculas, com hífens, até 64 caracteres — ele aparece em URLs e se torna a etiqueta de tracing, portanto `Production (EU)` e `production-eu` não devem ser duas coisas |
| **Versão** | Qual versão publicada responde aqui. Não há estado sem versão fixada |
| **Acompanha a mais recente** | Se publicar reaponta este ambiente por conta própria. Desligado por padrão |
| **Tracing** | Um token de escrita do Logfire vindo do cofre (vault), para que as execuções (runs) deste ambiente caiam em seu próprio projeto |
| **Conexões de teste** | Servidores MCP e chaves do cofre aos quais este ambiente responde com os de teste — um CRM de sandbox, uma caixa de correio de teste. Somente ambientes nomeados |

!!! info "Não há ambiente sem uma versão"

    Um ambiente sem versão fixada seria um nome que responde com nada, e a
    primeira mensagem roteada para ele falharia bem longe do formulário que o criou.
    Crie um sem indicar uma versão e ele começa naquilo que o
    padrão serve.

## O fluxo de trabalho (workflow) para o qual ele serve { #the-workflow-it-is-for }

```mermaid
flowchart LR
    D[Draft in the Builder] -->|publish| V[Version 7]
    V -->|pin| S[staging]
    S -->|somebody tries it| OK{Good?}
    OK -->|yes| P[promote to production]
    OK -->|no| D
```

1. Edite o rascunho, publique. Isso gera uma versão e não muda nada que alguém esteja
   usando.
2. Aponte `staging` para ela e vincule seu bot de teste do Slack ou um link privado a
   `staging`.
3. Experimente-a com perguntas reais.
4. Promova `production` para a mesma versão — uma edição, sem republicar.

Reverter é o mesmo movimento para trás: reaponte `production` para a versão
que funcionou. A versão antiga ainda está lá, ainda legível, ainda executável.

Um [conjunto de avaliações](evals.md#suites) configurado para ser executado na promoção verifica cada versão
promovida para seu ambiente contra aquela que ela substituiu, e avisa seu proprietário
quando o resultado falha. Por si só, ele relata; um ambiente que o referencia como
[proteção](#guarding-a-promotion-with-evals) espera que ele passe.

## Protegendo uma promoção com avaliações { #guarding-a-promotion-with-evals }

Um ambiente pode indicar os [conjuntos de avaliações](evals.md#suites) que o **protegem**.
Ele então só aceita uma versão depois que cada proteção tiver passado naquela versão exata,
sobre a versão do conjunto de dados (dataset), a pontuação e a publicação do juiz avaliador às quais a proteção está
fixada, e sob o
limiar que ela mantém agora — uma aprovação de antes de a fixação mudar, ou de antes de o limiar ser
elevado, não conta. Uma promoção que não atenda a isso é recusada (`409`,
`PROMOTION_BLOCKED`), e a recusa informa cada proteção e onde ela está:
falhou, inconclusiva, não foi executada e por quê, ainda verificando, desatualizada, não
verificada ou pausada.

Uma aprovação conta para o ambiente ao lado do qual foi executada: medida contra a
versão que aquele ambiente serve agora e avaliada sob a pontuação de sua fixação -
uma ao lado da versão de staging não diz nada sobre substituir a de production. Uma
proteção pausada mantém a versão, seja o que for que tenha encontrado antes da pausa.

Um conjunto que protege um ambiente está **fixado** à versão do conjunto de dados, à
pontuação e à versão publicada do juiz avaliador que tinha quando se tornou uma proteção. Editar o conjunto de dados — seus casos, sua
avaliação, seu juiz avaliador — permanece aberto a qualquer pessoa que possa editá-lo, e não muda
o que a proteção verifica.

O painel do conjunto diz quando o conjunto de dados ou seu juiz avaliador avançou, e
**Mover a fixação** (`POST /api/v1/agents/{id}/eval-suites/{suite}/pin`) move a
proteção para a versão, pontuação e publicação do juiz avaliador mais recentes; isso precisa de `promotions:override` e é
registrado como uma mudança nas proteções. Um conjunto que para de proteger lê a mais recente
novamente, e um cujo conjunto de dados ainda não tem casos não pode se tornar uma proteção. Uma proteção configurada
antes de as proteções serem fixadas, em um conjunto de dados que não tinha casos então, não está
fixada: ela mantém toda versão até que alguém que possa substituir promoções
a fixe.

O juiz avaliador — o próprio do conjunto de dados, ou o juiz avaliador de avaliação — permanece na publicação que
tinha quando a proteção foi fixada. Um juiz avaliador republicado não avalia a proteção
até que a fixação mude, e uma aprovação avaliada por outra publicação não conta.
Uma proteção fixada enquanto seu juiz avaliador não tinha publicação deixa os critérios do juiz avaliador
sem avaliação até que a fixação mude.

A caixa de diálogo de promoção mostra o mesmo e executa as proteções que não passaram
na versão, cada uma ao lado da versão que o ambiente serve agora
(`POST /api/v1/agents/{id}/environments/{env}/gate/run`;
`GET …/gate?version_id=` lê a trava). Uma proteção que precisa do juiz avaliador enquanto
[a assistência de IA](governance.md#ai-assistance) está desligada diz isso, em vez de
bloquear sem um motivo.

Um **override** promove passando pelas proteções de qualquer forma. Ele precisa de
`promotions:override` — proprietários e administradores a detêm — e de um motivo de pelo menos
dez caracteres, dado por uma pessoa conectada com a própria conta, não por meio de uma chave de
API. O override, quem
o fez e o resultado de cada proteção vão para o registro de auditoria e para a versão no
histórico, e o proprietário de cada proteção que falhou é avisado.

Mudar quais conjuntos protegem um ambiente precisa da mesma permissão, já que
tirar uma proteção deixa passar o que ela teria impedido, e o mesmo vale para
enfraquecer o que um conjunto protetor verifica: um limiar rebaixado ou removido,
outro conjunto de dados, outro ambiente ou as conexões de teste daquele ambiente. Um
limiar mais rigoroso não precisa de override; ele é registrado da mesma forma, e uma aprovação
sob o limiar antigo não conta mais. Um conjunto que protege, ou um conjunto de dados que um
verifica, não pode ser excluído até ser retirado.

Um ambiente protegido com **acompanha a mais recente** ligado não segue uma publicação de
imediato: a publicação executa suas proteções na nova versão, e o ambiente avança para ela
quando todas elas passam, registrado como promovido pela trava. Um cujas proteções falham
fica onde está, e sua linha diz que está esperando.

## `tracks_latest`, e por que está desligado { #tracks_latest-and-why-it-is-off }

Um ambiente com **acompanha a mais recente** ligado é reapontado por toda publicação. Essa é
a configuração certa para `dev` e quase nunca a certa para `production`.

Desligado é o padrão deliberadamente: publicar gera uma versão, e decidir onde
essa versão é executada é um ato separado. Acoplá-los significa que uma edição inacabada
chega a um cliente porque alguém clicou em Publicar para salvar seu trabalho.

A única exceção é o `production` que uma primeira publicação cria. Enquanto ele é o
único ambiente do agente, não há de onde promover, portanto ele acompanha as
publicações; fixe-o assim que um `dev` ou um `staging` estiver ao lado dele.

## Vinculando uma superfície a um { #binding-a-surface-to-one }

Uma [exposição](concepts.md#exposure) — um bot do Slack, um widget, uma página hospedada, um
público de API — pode indicar o ambiente que ela serve. Omitido, ela obtém o padrão.

É isso que torna a divisão útil: um bot de dev vinculado a `dev` serve o que quer que
`dev` fixe, enquanto o widget em seu site fica em `production` até você
movê-lo. Um agente, dois públicos, duas versões, um único registro de gastos.

Uma página que o agente publica segue a mesma divisão. Uma execução em um ambiente nomeado
publica um [aplicativo](artifacts.md#one-name-one-link) próprio, de modo que experimentar
`dev` no relatório semanal nunca republica a página que os leitores de production abrem.
Um ambiente com uma execução ainda trabalhando, ou esperando por uma aprovação, não pode ser
removido até que a execução termine: excluí-lo entregaria aquela execução ao padrão, e
suas páginas às de production. O mesmo vale enquanto uma execução de avaliação nele está na fila ou
em execução, o que, de outra forma, seguiria contra as conexões de production.

## Conexões de teste { #test-connections }

Uma versão é a mesma especificação (spec) onde quer que seja executada, portanto `staging` acessaria, de outra forma,
o mesmo CRM e a mesma caixa de correio que `production`. Um ambiente nomeado pode
responder a um vínculo com uma **conexão de teste** em vez disso: um
[servidor MCP](mcp.md) da organização com um de sandbox, ou a chave do cofre de uma capacidade (capability) com uma chave de
teste. A spec não muda, de modo que promover uma versão não carrega nenhuma credencial de teste
consigo.

| Vínculo | Substituído por | O que o modelo vê |
|---|---|---|
| Uma conexão MCP da organização | Outra conexão MCP da organização | Os nomes de ferramentas da conexão de produção, para que staging e production sejam comparáveis |
| A chave do cofre de uma capacidade | Outra chave do mesmo tipo e finalidade | Nada: a capacidade nunca fica sabendo qual chave lhe foi entregue |

Toda execução no ambiente as usa: um bot do Slack vinculado a `staging`, uma chamada de
API referenciando-o, um agendamento e todo delegado que essas execuções chamam. As ferramentas que uma
conexão de teste oferece são restringidas pela lista de permissões da conexão de produção,
pela própria da conexão de teste e pela do vínculo.

!!! warning "Desligado, nunca produção"

    Um vínculo pode ser desligado em um ambiente em vez de substituído. O mesmo vale para
    um cujo lado de teste foi excluído, desativado ou perdeu suas credenciais: o
    vínculo fica apagado ali até que alguém escolha outra conexão de teste. O
    lado de produção nunca é a alternativa de contingência (fallback). Uma capacidade cuja chave de teste foi
    excluída recusa a execução em vez de ser executada sem sua chave.

O ambiente padrão não carrega conexões de teste — ele é o que uma superfície
que não referencia nenhum ambiente executa, o que é produção. Ambos os lados de um override devem
ser da própria organização, e uma chave de teste deve ser uma que a pessoa que a configura possa
ver. Somente ids são armazenados; uma chave de teste fica em [o cofre](secrets.md), e a
entrada de auditoria registra quantos overrides há, não o que elas contêm.

### Em uma avaliação { #in-an-eval }

Uma avaliação executa o agente de verdade, portanto suas ferramentas agiriam de verdade: um agente que
envia e-mail enviaria um por caso. Uma execução iniciada **isolada** — que é como
uma avaliação é executada, e como o Improve responde com texto que ninguém aceitou ainda —
executa uma ferramenta somente quando isso é seguro:

| A ferramenta | O que acontece |
|---|---|
| Tem acesso a uma conexão MCP de teste do ambiente | É executada, contra o sistema de teste |
| Lê os próprios dados desta implantação: busca de conhecimento, arquivos de contexto, skills (habilidades), memória, o plano e o workspace da execução, delegação aos agentes desta implantação | É executada na conexão normal |
| Lê de fora da implantação: uma página da web, uma busca na web, o agente de outro sistema, uma plataforma de chat, um servidor MCP que não declara um mundo fechado | **Não executada.** Registrada com seus argumentos; ao modelo é dito que ela não está disponível em uma execução isolada |
| Escreve, em uma chave de cofre de teste | É executada somente se sua capacidade declarar que a chave sozinha escolhe o alvo; caso contrário **não executada** e registrada |
| Escreve, sem conexão de teste | **Não executada.** Registrada como uma chamada pretendida, com seus argumentos |

Uma leitura de fora é retida embora não mude nada, porque uma URL, uma consulta de
busca ou uma tarefa para o agente de outro sistema carrega o que quer que o modelo coloque
nela. Uma execução isolada executa texto que ninguém revisou ainda — as variantes que uma
busca do Improve escreve, uma mudança de skill em verificação — de modo que tal leitura é uma forma de
enviar para fora o que o agente pode ler.

**Portanto, uma avaliação de um agente que usa a web não busca páginas nem faz buscas ao vivo**, e suas respostas podem diferir das de production
por esse motivo. Um caso respondido [a partir de sua gravação](#in-an-eval) ainda obtém as
páginas e os resultados que a execução original leu: reproduzi-los não envia nada. Um
vínculo `web_fetch` ou `web_research` configurado para a própria busca ou pesquisa do provedor do modelo
é construído com a desta implantação em uma execução isolada, de modo que suas chamadas são retidas
como quaisquer outras. Um agente em [modo de código](governance.md#code-mode) mantém sua
ferramenta de script: cada chamada que o script faz é decidida aqui, uma chamada de cada vez.

Uma chave de teste substitui uma credencial, mas uma URL ou host na configuração da
capacidade ainda pode apontar as escritas para produção. Portanto, uma chave trocada só permite que uma
capacidade escreva em uma avaliação quando a capacidade declara
`test_key_isolates`, e o [catálogo](reference/capabilities.md#what-an-eval-runs)
lista quais o fazem.

Uma ferramenta MCP é executada em uma conexão de produção somente quando seu servidor a marca como
`readOnlyHint: true` e `openWorldHint: false` — ela só lê, e não acessa
nada além daquele servidor — e a conexão está configurada para confiar nessas marcas. Por
padrão ela não está, porque as marcas são a própria alegação do servidor; confiar nelas
é decisão do operador ([MCP](mcp.md#in-a-test-environment-and-in-an-eval)).
Um servidor que nada declara a esse respeito é tratado como de mundo aberto. A
ferramenta de uma capacidade só é executada quando está na lista que o
[catálogo](reference/capabilities.md#what-an-eval-runs) fornece. **Uma ferramenta que
nada declara escreve.** Ao modelo é dito que a chamada não foi enviada, e a
chamada pretendida é mantida com a execução para pontuação.

Uma execução isolada também pode ser respondida a partir da gravação da execução da qual um caso foi
tirado — as chamadas que sua transcrição manteve. Uma chamada é correspondida por sua ferramenta, seus
argumentos e sua ordem entre chamadas idênticas, e obtém o resultado original; uma
chamada que a gravação não contém não é executada e é registrada como divergente. Uma
execução cuja transcrição perdeu uma chamada não é reproduzida de forma alguma. Uma execução isolada não tem
ninguém a quem pedir uma aprovação, portanto uma chamada que o agente protege também não é executada,
e é registrada como uma que precisava de uma aprovação.

Um script em modo de código é registrado como as chamadas que ele fez: a reprodução executa o script
novamente, e cada chamada é respondida a partir da gravação. Um script gravado antes que
suas chamadas fossem mantidas, ou um que fez mais do que sua execução manteve, é respondido por inteiro.

## Experimentando a partir do Builder { #trying-it-from-the-builder }

**Testar**, no cabeçalho do Builder (construtor), abre um chat ao lado do Builder em vez de sobre
ele — o mesmo chat que `/chat`, com streaming, etapas de ferramentas, cartões de aprovação e
perguntas. Ele responde como o **rascunho**, com suas mudanças não publicadas, ou como a versão de qualquer
ambiente, e diz qual. Nada é publicado para testar o rascunho: ele
deve passar nas verificações que uma publicação faz, e somente alguém que possa editar o agente pode
executá-lo. Uma execução aguardando uma aprovação continua no rascunho como ele estava quando a execução
começou.

Cada turno ali é uma **execução de teste**: orçada e registrada como qualquer outra, marcada
`test` em Atividade, e filtrável ali (**Com execuções de teste**, **Sem execuções de
teste**, **Somente execuções de teste**; `?test=true` ou `false` em `GET /api/v1/runs`). O
painel inicia uma nova conversa, envia a última mensagem novamente após uma edição e
mantém alguns prompts fixados para reexecutar em um clique. Sua largura, o que responde e os
fixados são lembrados por agente em seu navegador. O quadro de chat envia `draft: true`,
ou `test: true` com um `environment_id`, em cada turno.

**Comparar** coloca dois chats lado a lado — o rascunho e production, ou dois
ambientes — e a caixa acima deles pergunta a ambos a mesma coisa ao mesmo tempo, de modo que as
respostas diferem apenas pelo que responde. **O que o rascunho muda** mostra o rascunho
contra a versão publicada, como o mesmo diff que o histórico de versões exibe.
Pressionar <kbd>T</kbd> em qualquer lugar no Builder, fora de um campo de texto, abre ou fecha
o painel.

## Tracing por ambiente { #tracing-per-environment }

Um ambiente pode carregar seu próprio token de escrita do Logfire, selado em
[o cofre](secrets.md), além de um nome de serviço. Suas execuções fazem tracing nesse projeto,
etiquetadas com o nome do ambiente.

É isso que mantém um experimento de staging fora do painel que alguém observa
em busca de incidentes de production — e é por ambiente em vez de por implantação
porque os dois são projetos genuinamente diferentes.

Para onde os traces vão é do ambiente; *quanto eles carregam* é do agente.
O bloco [observabilidade](reference/spec.md#observability) de um agente tem um modo `content`:
`full` registra a mensagem, a saída do modelo e cada argumento de ferramenta;
`none` registra somente tempo, tokens, custo e nomes de ferramentas. Para um projeto sobre
dados de saúde, jurídicos ou de RH, `none` é o que impede que uma cópia do conteúdo protegido
saia da máquina. O token do ambiente redireciona a execução, mas não
substitui essa escolha.

Os spans de um agente delegado carregam `pydantic_ai.root_conversation_id`, o id da
conversa cuja execução delegou a ele, de modo que uma consulta encontra cada chamada de modelo e de
ferramenta feita para aquela conversa. O atributo é um id e não carrega conteúdo.
Ele é definido somente pela execução que iniciou a delegação; um valor enviado com uma requisição
nunca chega a um span. Ele não muda nem quanto uma execução custa nem por quanto tempo seus traces
são mantidos: o custo é registrado por execução na plataforma, e a retenção é do projeto do
Logfire.

## O que o ambiente padrão não é { #what-the-default-environment-is-not }

O padrão é **gerenciado pela publicação**, não por esta API. Você não pode excluí-lo,
renomear outro ambiente para ele, ou alternar manualmente qual é o padrão.

Colocar "o que uma superfície simples obtém" em duas mãos significa que elas eventualmente
discordam, e a discordância aparece como um cliente encontrando uma versão que ninguém
lançou.

## Resumo { #recap }

- Um ambiente é um **nome fixado a uma versão**; todo agente tem um padrão.
- Publicar gera uma versão. **Colocá-la em algum lugar é uma decisão separada** —
  é por isso que `tracks_latest` está desligado para um ambiente que você adiciona; o `production`
  que uma primeira publicação cria acompanha até você fixá-lo.
- Uma **superfície pode indicar seu ambiente**, de modo que um bot de dev e um widget público podem
  servir versões diferentes de um agente.
- **Reverter é reapontar**, porque versões antigas permanecem legíveis e
  executáveis.
- Um ambiente pode ser **protegido por conjuntos de avaliações**: uma versão só vai para ele
  depois que eles passam naquela versão, ou passando por eles com um motivo e
  `promotions:override`.
- Um ambiente nomeado pode responder a vínculos com **conexões de teste**; um vínculo
  sem uma está desligado ali, nunca em produção. Em uma avaliação, uma ferramenta que escreve
  sem conexão de teste é **registrada, não executada**.
- O ambiente padrão é gerenciado pela publicação, e deliberadamente não editável
  aqui.
