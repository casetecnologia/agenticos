---
source_sha: "57e1e8a06c52"
---

# Conceitos { #concepts }

Cinco substantivos. Tudo no produto é construído a partir deles, e a maior parte da confusão
sobre ele vem de tomar um pelo outro.

```mermaid
graph LR
    S[Spec] -->|publish freezes| V[Version]
    V -->|an exposure admits a caller| E[Exposure]
    V -->|a trigger fires on a schedule or an event| T[Trigger]
    E -->|one execution| R[Run]
    T -->|one execution| R
    R -->|records| C[cost, tokens, version]
```

Se você não ler mais nada nesta página, leia os dois primeiros.

## Spec { #spec }

**O agente, como dados.**

Instruções, um perfil de modelo, vínculos de capacidades, referências a coleções e skills,
um orçamento e quem avisar quando algo acontece. Ela é definida em
[`app/agents/spec.py`](reference/spec.md) e validada pelo Pydantic.

Um agente tem exatamente uma spec de *rascunho*, que o Builder edita e salva
continuamente.

Cada salvamento verifica o rascunho do qual partiu. Se outra aba ou uma ação
no servidor o alterou, o salvamento pausa e suas edições locais permanecem na tela. Copie
qualquer coisa que você queira manter antes de escolher **Recarregar o rascunho mais recente**. Depois,
reaplique essas edições à versão mais recente; um salvamento desatualizado não pode sobrescrevê-la.

Para um agente publicado com alterações no rascunho, escolha **Mais → Descartar rascunho** para
redefinir o rascunho para a versão publicada mais recente. Isso descarta edições não publicadas
sem criar uma versão nem mover nenhum ambiente. Se outra edição ou
publicação chegar antes da confirmação, o descarte é recusado. Um agente que nunca
foi publicado não tem versão para a qual redefinir.

A spec mantém duas regras, e são elas que a tornam útil.

!!! abstract "Referências, nunca valores"

    Uma spec referencia um perfil de modelo, uma coleção, um id de ferramenta. Ela nunca incorpora uma
    string de modelo, uma string de conexão ou um segredo.

    É isso que torna seguro incluí-la no seu próprio repositório, e o que permite a uma
    organização trocar uma chave sem tocar em um único agente.

!!! abstract "Evolução aditiva"

    Novos campos ganham padrões, de modo que um agente publicado hoje ainda carrega depois de uma
    atualização. Remover ou renomear um campo é uma migração, não uma edição.

!!! info "Uma resposta pode ser dados"

    Por padrão, um agente responde em prosa. Defina **Formato da resposta** como dados
    estruturados, ou `output_schema` na spec, e ele responde com um objeto de campos
    nomeados: pede-se ao modelo esse formato, e uma resposta que o quebra
    é enviada de volta para ser corrigida antes que a execução termine. A API devolve o objeto
    como `structured`, o chat e os canais o mostram como um bloco JSON, e uma
    etapa `agent.run` o repassa adiante.

!!! info "Um modelo de agente é uma spec que alguém já escreveu"

    Os [modelos de agente](first-agent.md#3-build-the-agent) que acompanham a
    plataforma são specs com tudo o que uma pasta em uma imagem pode saber: as
    instruções, as capacidades e as skills a instalar. Eles não referenciam nenhum
    modelo e nenhuma coleção, porque esses são UUIDs que ninguém fora da sua
    implantação tem — e é por isso que um modelo de agente instalado é um rascunho.

!!! note "Categorias e tags ficam ao lado da spec, não dentro dela"

    Uma linha de agente também carrega **categorias** e **tags** editáveis —
    rótulos locais à organização para encontrar e filtrar agentes. Como um avatar,
    eles não mudam nem o que o agente executa nem o que seu YAML exportado significa, então
    trocar tags não precisa de publicação nem de nova versão; eles são metadados do registro, não
    um campo da spec.

    Eles ficam fora do artefato portátil, e esse é todo o objetivo de
    mantê-los fora da spec: exportar uma spec não emite categorias nem tags,
    importar uma deixa inalteradas as categorias e tags existentes do destino
    (o arquivo não carrega nenhuma, então ele não as limpa nem sobrescreve), e apenas um
    clone começa sem tags.

## Exportar e importar { #export-and-import }

No menu de ações do agente, **Exportar agente** permite escolher definições
e conteúdo vinculados. YAML e JSON carregam configurações pequenas; ZIP move o texto de Context
e os arquivos de Skill para ativos de arquivo verificados. **Importar agente** no catálogo
revisa as dependências antes de criar um novo rascunho. Escolha **Criar uma cópia**,
**Usar um recurso existente** ou **Pular** para cada dependência. Recursos existentes
nunca são sobrescritos. Pular uma dependência remove seus vínculos do rascunho.

As cópias atualmente incluem Context, snapshots exatos de Skill e forks, perfis de modelo
e configurações MCP privadas desativadas. Bases de conhecimento, conexões de sandbox e
segredos do Cofre permanecem referências que exigem uma escolha de destino. Não há transferência de valores de segredo,
concessões OAuth, compartilhamento de recurso nem publicação ativa. URLs com
parâmetros opacos e cabeçalhos de transporte personalizados também exigem configuração no destino.
Revise as instruções e o conteúdo dos arquivos antes de compartilhar uma exportação.

Arquivos de configuração em texto são limitados a 4 MiB. Uploads ZIP são limitados a 512 MiB,
2 GiB expandidos, com um manifesto de 4 MiB e um limite de 16 MiB por ativo de texto. A
preparação do ZIP e a aplicação revisada são executadas como trabalhos duráveis de worker. Uploads, arquivos
privados e diários de transferência expiram após 24 horas; um worker os remove.

O console restaura a mesma transferência após um recarregamento para seu proprietário conectado
e sua organização. Selecione o ZIP original novamente para reiniciar um upload interrompido;
o tamanho de upload declarado é mantido separado do progresso. Descartar uma transferência ociosa
libera imediatamente sua vaga de transferência aberta e agenda seus arquivos para
limpeza por expiração. Trabalho em fila ou em execução precisa terminar antes de poder ser descartado;
recursos já importados permanecem disponíveis.
Importações nunca publicam, executam um agente ou iniciam indexação de conhecimento paga.

## Versão { #version }

**Uma spec congelada.**

Publicar copia o rascunho para uma versão. Os ambientes decidem qual versão
atende a cada superfície, e as execuções registram qual versão foi executada.

É por isso que *o que este agente fez na terça-feira passada* continua podendo ser respondido depois de uma dúzia
de edições. Também é por isso que um rollback publica uma **nova** versão copiada da antiga,
em vez de excluir o histórico — a linha do tempo mostra que um rollback aconteceu,
em vez de fingir que a versão ruim nunca existiu.

Salvamentos de rascunho, publicações, rollbacks e mudanças de ambiente são serializados para
um agente. Um salvamento que aguarda atrás de uma publicação permanece o rascunho depois;
ele não é sobrescrito pela publicação. Publicações concorrentes recebem números de versão
distintos, e promover o ambiente padrão mantém a versão de atendimento do agente
alinhada a ele. Novas execuções ainda podem começar enquanto uma publicação valida.

### Ambientes { #environments }

**Ambientes** são ponteiros nomeados para versões, e cada um diz se uma publicação
pode movê-lo.

!!! important "Publicar gera uma versão. Colocá-la em algum lugar é uma decisão separada"

    Publicar costumava redirecionar o ambiente padrão, fosse ele qual fosse, então corrigir um
    prompt mudava aquilo com que o bot ativo respondia, no mesmo clique, sem
    nada na tela dizendo isso.

Então um ambiente ou:

- **aguarda ser promovido** — que é o que `production` deve fazer quando houver
  um `dev` ou um `staging` ao lado dele; ou
- **segue cada publicação** — que é o que um `dev` em que alguém está iterando
  geralmente quer, e o que `production` faz enquanto é o único ambiente.

Duas consequências que vale a pena declarar:

1. A **primeira** publicação cria `production` na versão que acabou de gerar,
   porque um agente sem ambiente não tem onde ser executado, e ele segue as
   publicações até alguém fixá-lo. Um ambiente adicionado depois aguarda ser
   promovido, a menos que lhe digam o contrário.
2. Um **rollback chega da mesma forma** que uma publicação — ele *é* uma publicação de uma spec
   mais antiga. Então colocar uma versão antiga de volta diante das pessoas é um clique em sua
   linha de histórico (promover), não um efeito colateral de restaurar o rascunho.

Um bot de canal vinculado a um ambiente atende com a versão dele.
`Agent.current_version_id` é o ponteiro do ambiente padrão, que é aquilo por meio do que uma
superfície que não referencia ambiente resolve — então ele é atualizado quando esse ambiente é atualizado.

!!! tip "As versões não precisam entrar no ar todas de uma vez"

    Um [ambiente](environments.md) é um nome fixado a uma versão, então
    `staging` pode atender com a versão 7 enquanto `production` permanece na 6. Publicar
    gera a versão; colocá-la em algum lugar é uma decisão separada.

## Exposição { #exposure }

**Onde um agente é acessível, e por quem.**

Chat web, uma chave de API HTTP, um link público, um bot do Slack ou do Telegram, um widget
incorporado.

!!! success "Cada superfície passa por um único executor"

    Orçamentos, aprovações, a trilha de auditoria e as verificações de permissão são idênticos
    quer uma execução tenha vindo da janela de chat ou de uma menção no Slack, porque há
    exatamente um caminho de código que executa um agente.

Os canais têm duas regras que vale a pena declarar por si sós:

- **Um bot responde como um agente.** Ele é uma única identidade no chat, então vincular
  um segundo agente a um bot é recusado, e `@slug` é um alias para o agente
  por trás dele, em vez de uma forma de escolher entre vários.
- **A execução usa a identidade do remetente**, nunca a do bot. Uma identidade de chat não vinculada
  é recusada em vez de gerar uma execução sem papel, porque uma execução pela qual ninguém pode ser responsabilizado é
  pior do que uma execução que não aconteceu.

## Gatilho { #trigger }

**Quando um agente é executado sem ninguém no teclado.**

Como uma exposição, um gatilho é estado operacional ao lado do agente, e não parte
da spec. Você adiciona, pausa e remove um sem gerar uma versão, e ele
não é exportado no seu YAML — ele carrega coisas que uma spec não pode, como um sujeito e
quando disparou pela última vez.

### Ele é executado como uma pessoa { #it-runs-as-a-person }

Uma execução disparada usa a identidade **do membro que criou o gatilho**, reresolvida a
cada disparo, nunca como um usuário de serviço inventado. É a regra da menção em canal
de novo, pela mesma razão.

Quando esse membro não pode mais executar o agente — ele saiu da organização, ou
sua concessão sobre ele foi revogada —, o gatilho **se desativa e registra o porquê**,
em vez de tentar de novo uma recusa para sempre.

### Não é a conversa dessa pessoa { #it-is-not-that-persons-conversation }

O criador empresta a um disparo sua **autoridade**: seu papel e suas concessões. Ele
não empresta sua **identidade**. Ninguém está ouvindo uma execução sem supervisão, então
ela não responde a nenhuma pessoa identificada, o mesmo que um visitante de widget incorporado. Estes
armazenamentos por pessoa estão fechados para ela:

- [Memória](reference/capabilities.md#memory-files): cada ferramenta responde que a
  conversa não tem memória.
- [Conversas anteriores](reference/capabilities.md#conversation-search): ambas as
  ferramentas recusam.
- Um [vínculo MCP pessoal](mcp.md#whose-account-a-binding-speaks-through): o Notion ou a caixa de correio do próprio criador está ausente, e o agente é informado do porquê.
- [Artefatos](reference/capabilities.md#artifacts): `publish_artifact` ainda publica, e a página é
  privada para o criador, mas `read_artifact` recusa, então um disparo republica uma
  página inteira em vez de editar uma.

Isso é deliberado. Um armazenamento mantido para uma pessoa é lido de volta para essa pessoa, e um
disparo que ninguém iniciou não deve escrever nele em nome dela. Uma
[sandbox](sandbox.md) com `session_scope: user` mantém a mesma regra: um disparo não tem
workspace próprio ali.

### A menos que seu criador o deixe ser executado como ele { #unless-its-creator-lets-it-run-as-them }

**Executar como eu**, uma configuração no gatilho, é a única exceção, e apenas o
criador pode ligá-la, para si mesmo. Um disparo então tem acesso a sua memória e
suas próprias conexões MCP como seu próprio chat faz — o matinal *me diga o que
importa na minha caixa de entrada* que o padrão não pode fazer — nestes termos:

- **Um agendamento lê e escreve memória; um evento apenas a lê.** O
  prompt de um evento carrega um e-mail ou um corpo de webhook que ninguém avaliou, e uma nota escrita a partir
  dele seria lida por cada chat posterior como se fosse do próprio criador.
- **Conversas anteriores permanecem fechadas** de qualquer forma.
- **A edição de outra pessoa o desliga.** Alterar a mensagem, o ambiente,
  o filtro ou o canal do Teams de um gatilho que você não criou o
  desliga, de modo que ninguém reescreva o que é executado como você nem envie sua resposta para outro lugar. Um administrador agindo como você por meio de personificação, ou um
  script que detém sua chave de API, não pode ligá-lo.
- **O mesmo faz uma nova versão que você não publicou.** Uma publicação, uma
  promoção ou um rollback de qualquer outra pessoa o desliga — e o mesmo faz um feito
  por meio da sua chave de API ou por um administrador personificando você.
- **Retomá-lo e sua data de término são seus.** Enquanto ele age como você, ninguém mais pode
  retomá-lo, alterar ou limpar sua data de término, nem elevar ou remover seus limites de falha e
  de gasto: eles são recusados até desligarem Executar como eu. Qualquer pessoa que possa
  editá-lo ainda pode pausá-lo ou tornar esses limites mais restritivos.
- **O registro diz isso.** A execução referencia o gatilho que a disparou, e cada entrada de auditoria
  que o disparo registra carrega `via_trigger` com o membro como quem ele agiu.
- **Ele pode trabalhar no computador do próprio criador.** Com Executar como eu ligado, o criador
  pode apontar o gatilho para uma pasta no seu computador, em **Trabalhar em**; cada
  disparo então trabalha ali por meio do [aplicativo de desktop](desktop.md#work-on-this-computer).
  Desligar Executar como eu limpa isso, e a um disparo que não age como seu criador é
  recusado o computador.

A regra decide como você projeta um agente que é executado em um gatilho:

| Uma execução sem supervisão precisa de | Use |
|---|---|
| Fatos ou preferências permanentes | O próprio prompt do gatilho, um [arquivo de contexto](context.md) vinculado ao agente, ou a memória do criador com **Executar como eu** |
| Estado mantido de um disparo para o próximo | Uma [sandbox](sandbox.md) com `session_scope: conversation`: cada disparo de um gatilho acrescenta à mesma conversa de registro de execuções |
| Uma caixa de correio ou outro serviço externo | Uma conexão vinculada com a conta da organização, ou a do próprio criador com **Executar como eu** |

[Monitoramento de concorrentes](howto/competitor-monitoring.md) e
[um assistente pessoal](howto/personal-assistant.md) ambos encontram esta regra e mostram
a solução alternativa.

### Todo o resto é uma execução comum { #everything-else-is-an-ordinary-run }

Porque ela passa pelo mesmo executor: o orçamento é aplicado da mesma forma, uma aprovação a coloca em espera da mesma forma, a trilha de auditoria a registra da mesma forma.

Ela é carimbada com a superfície `schedule`, de modo que *como este agente é usado* possa distinguir uma
execução sem supervisão da de uma pessoa. Cada disparo é sua própria execução em Atividade, e suas
respostas se acumulam em uma conversa de registro de execuções que o gatilho abre uma vez — ansiosamente,
no momento em que o gatilho é criado, de modo que ela seja um item clicável antes de ele já ter
disparado. Um gatilho também pode fazer o bot do Teams do seu agente postar cada resposta em um canal
de equipe, ou em um chat de grupo do qual seu criador participa
([Microsoft Teams](channels.md#microsoft-teams)).

### Duas formas de disparar { #two-ways-to-fire }

=== "Um agendamento"

    Dispara pelo relógio, em um de dois formatos:

    - Um **intervalo** — "a cada N segundos", um minuto no mais fino, já que um
      heartbeat reivindica os vencidos uma vez por minuto.
    - Uma expressão **cron** avaliada em UTC — `0 9 * * *` para 09:00 de cada dia, ou
      qualquer crontab de cinco campos. Um formato de seis campos com uma coluna de segundos é recusado:
      segundos são uma cadência que o heartbeat de uma vez por minuto não pode honrar.

    O serviço calcula o próximo disparo de cada um da mesma forma, e uma execução que
    dura mais do que o seu próprio intervalo termina antes do próximo disparo, em vez de se
    acumular sobre si mesma.

=== "Um evento"

    Dispara diante de uma chegada: uma issue do GitHub, um e-mail recebido ou a fonte de API
    genérica — qualquer coisa que possa fazer POST de JSON assinado, de modo que um passo de código do Zapier ou do Make, ou
    um pequeno script, cubra qualquer outra coisa sobre a qual você queira disparar.

    Ele chega como um webhook assinado que a plataforma verifica contra um segredo por gatilho
    [selado no cofre](secrets.md), comparado a um filtro opcional
    por fonte, e então o agente é executado com o payload anexado ao seu
    prompt.

    Um evento **não tem próximo disparo** — nada vence até uma entrega chegar —, então o
    heartbeat nunca o vê.

    Adicionar uma fonte é um valor em um enum e um ramo em um módulo. Isso não muda
    nada na linha.

### Executar agora { #run-now }

Qualquer gatilho também pode ser **executado agora**: um disparo extra sob demanda que deixa sua
cadência intocada.

O disparo é *aceito*, não aguardado até o fim. A requisição retorna assim que o disparo é
colocado na fila como um trabalho para o worker — a mesma porta durável pela qual passa um disparo agendado ou
entregue — e a execução aparece na conversa de registro de execuções do gatilho à medida que acontece.

Assim, um agente que leva minutos não mantém a requisição do navegador aberta até um
proxy desistir dela, e um disparo aceito sobrevive ao processo de API que o aceitou.

Cada agendamento e evento em uma organização é listado junto, entre seus agentes,
cada um filtrado para aqueles que você pode executar — o mesmo `agents:run` por recurso que
controla criar um.

!!! tip "Eles se chamam Routines no produto"

    As duas famílias juntas são **Rotinas**: um nome guarda-chuva que a navegação, a
    barra lateral do chat, a integração inicial e o texto em polonês (*Rutyny*) todos usam, de modo que uma
    pessoa encontre uma única palavra onde quer que o recurso apareça.

    A lista de toda a organização é `/routines`, e o painel carrega um **widget de
    Routines** — um card adicionável que mostra a cadência de cada rotina, o próximo disparo e o
    resultado, o custo e a avaliação da última execução. A metade sem supervisão de uma organização é
    visível de relance, junto com a metade supervisionada.

[Gatilhos e agendamentos](triggers.md) é a história inteira.

## Execução { #run }

**Uma execução.** Ela tem um sujeito, uma versão, uma superfície, um status, contagens de tokens
e um custo.

**Uma execução que falha ainda registra o que gastou.**

Como ela *terminou* é um status próprio, em vez de `failed`, porque um operador
filtrando por problemas não deveria ter de atravessar a plataforma funcionando
corretamente:

| Status | A execução |
|---|---|
| `failed` | quebrou |
| `budget_exceeded` | atingiu um teto — um limite de gasto fazendo seu trabalho |
| `guardrail_blocked` | foi recusada por uma [barreira de proteção (guardrail)](reference/capabilities.md#guardrails) |
| `loop_stopped` | continuou repetindo as mesmas chamadas de ferramenta depois de ser avisada e foi [interrompida](governance.md#step-limits) |
| `cancelled` | foi interrompida: o botão de parar do compositor, um socket que desapareceu, uma delegação cancelada de cima. Em cada superfície, não apenas na de streaming |
| `awaiting_approval` | em espera em uma aprovação e é **retomável** — seu histórico de mensagens é guardado, de modo que a decisão se aplique à conversa à qual ela pertence |

Uma execução com status `completed` ainda pode carregar um **motivo parcial**: sua resposta
não é tudo o que foi pedido. Os motivos, em ordem de precedência:

| Motivo parcial | A execução foi concluída, mas |
|---|---|
| `request_limit` | ela atingiu seu limite de passos e respondeu com o que tinha |
| `tool_calls_limit` | ela atingiu seu orçamento de chamadas de ferramenta e respondeu com o que tinha |
| `goal_unmet` | a [verificação de conclusão](reference/capabilities.md#completion-check) nunca aceitou a resposta |
| `unverified` | a resposta não foi verificada: as edições não foram testadas, ou o juiz avaliador não pôde ser executado |

O console a mostra como um selo **Parcial**. É uma marca em uma execução concluída, não
um status próprio.

Uma execução que fica em espera *dentro de uma delegação* mantém um nível por agente, cada um com sua
própria conversa, de modo que aprovar continue o delegado que parou, em vez de
começar seu trabalho de novo.

!!! note "Uma execução pode conter outra execução"

    Uma delegação ganha uma linha `agent_runs` própria, carregando `parent_run_id`, de modo que
    *quanto o pesquisador custou neste mês* tenha uma resposta — enquanto ambas compartilham um
    registro de gasto.

    Deliberadamente, não há status `delegated`. `parent_run_id` responde "como esta
    execução começou"; o status responde "como ela terminou". Duas perguntas.

### Uma execução e sua transcrição { #a-run-and-its-transcript }

Uma execução diz quanto custou. `messages.run_id` diz o que ela *fez*.

Cada turno que uma execução produziu carrega o id da execução, de modo que "os passos desta execução" sejam uma
consulta, e não um palpite — que é o que um detalhamento a partir do histórico de execuções lê por meio de
`GET /runs/{id}/transcript`.

Essa leitura é **autorizada, não possuída**. Um colega que detém `runs:view` lê uma
execução que outra pessoa iniciou, porque uma execução pertence à organização, e não
a quem a iniciou. A execução de outro tenant é lida como ausente — o mesmo 404 com que um id desconhecido
responde — e uma execução sem conversa diz isso com um
`conversation_id` nulo, em vez de uma lista vazia.

É uma rota própria, e não um filtro no endpoint de conversa, de modo que o
próprio endpoint de conversa permaneça com escopo do proprietário. Veja
[Governança](governance.md#what-run-history-shows).

`?scope=conversation` amplia a mesma leitura para todo o fio em que a execução está,
para uma visão de detalhe que mostra a execução em contexto e rola até ela. Isso é uma
conveniência, e não um alcance: cada turno que uma execução escreve carrega seu `run_id` —
a pergunta do usuário incluída —, de modo que um detentor de `runs:view` já poderia montar
o fio iterando pelas transcrições de suas execuções. A leitura de detalhe também carrega
`prev_run_id` / `next_run_id`, as execuções de cada lado *na mesma conversa*, de modo que
percorrer um fio sejam duas setas, em vez de viagens de volta à lista.

!!! warning "O vínculo é uma coluna, não uma janela de tempo — e isso é deliberado"

    Duas execuções iniciadas em uma conversa se intercalam. Janelar mensagens entre
    `started_at` e `ended_at` devolve os turnos da primeira execução *e* os da segunda,
    e uma execução sem `ended_at` — cancelada ou ainda em andamento — não devolve nada.

    Ambas estão erradas de uma forma que o leitor não pode ver.

O prompt é escrito *antes* de a linha da execução existir, porque uma construção que recusa —
um segredo excluído, um perfil de modelo removido em uma implantação — não deve perder o que
alguém digitou. Ele é vinculado assim que há uma execução à qual vinculá-lo.

Excluir uma execução anula a coluna em vez de excluir os turnos: as palavras
ainda foram ditas, e a conversa é onde alguém as lê.

Vincular um turno não é o mesmo que escrever um, e o que cada superfície realmente
escreve é uma pergunta separada que esta coluna não pode responder, já que ela vincula linhas que
já existem. As superfícies sem streaming são escritas pelo executor, e não por
elas mesmas, que é o que as tornou uniformes; as exceções estão em
[Superfícies](channels.md#what-each-surface-records).

O histórico de execuções filtra exatamente nisto. `GET /runs` recebe uma lista de
status separada por vírgulas (`?status=failed,budget_exceeded`), porque a pergunta do operador é um
*conjunto* de resultados, e não um status por vez. Um status desconhecido é recusado
em vez de silenciosamente não corresponder a nada — uma página vazia deve significar "nenhuma execução assim".

### Uma execução e o que ela entregou ao modelo { #a-run-and-what-it-handed-the-model }

A transcrição diz o que foi perguntado e o que voltou. Ela não diz o que foi
**dado** ao modelo — qual prompt, quais ferramentas, descritas como, sob quais
configurações — e nada disso é derivável depois.

O que foi dito ao modelo são as instruções da spec mais as da plataforma, mais
o que um vínculo de canal anexou, mais as skills vinculadas, mais qualquer
[lembrete de sistema](reference/capabilities.md) que disparou naquela requisição. O que ele podia
chamar é o registro de capacidades mais os servidores MCP da organização, menos
o que a [busca de ferramentas](mcp.md) ocultou.

Reconstruir isso a partir da spec guardada seria uma segunda implementação do
construtor, e uma segunda implementação é uma coisa que discorda da primeira.

Então isso é **registrado, em vez de reconstruído.** O modelo sobre o qual o agente é executado é
envolvido, e cada requisição é anotada à medida que passa:

- as instruções e as partes de sistema;
- cada definição de ferramenta exatamente como foi entregue ao provedor;
- as configurações que foram enviadas;
- uma entrada por requisição, com sua duração, tokens e o que ela pediu para chamar em seguida;
- a lista inteira de mensagens da última requisição.

O que é guardado é, portanto, o que foi enviado.

`GET /runs/{id}/manifest` lê isso de volta, autorizado da forma como a transcrição é —
existência resolvida contra a sua organização primeiro, depois `runs:view`.

!!! danger "Duas coisas que ele deliberadamente não faz"

    Ele nunca registra a passagem direta ao provedor (`extra_headers`, `extra_body`), porque
    é aí que uma credencial de provedor viaja e [o cofre](secrets.md) é o
    único lugar onde um segredo é guardado.

    E uma execução que nunca acessou um modelo — interrompida por um orçamento, bloqueada por uma
    barreira de proteção no caminho de entrada — não registra nada e responde 404, porque um documento
    vazio afirmaria que ao agente não foi dado nenhum prompt e nenhuma ferramenta.

Um registro grande demais para guardar é **cortado, em vez de recusado**, e diz isso. Em
estágios, cada um medido: as mensagens vão primeiro, depois os esquemas de argumentos das ferramentas,
depois as descrições das ferramentas e, por último, o próprio prompt. Esses dois são cortados para um
comprimento reconhecível, em vez de descartados, porque as próprias instruções de um agente e a
descrição de uma ferramenta MCP remota são ilimitadas e são o que torna um registro grande demais
quando as mensagens e os esquemas já foram removidos.

O que sobrevive, aconteça o que acontecer, são as configurações e a cascata de requisições.

Uma requisição que **falhou** é uma entrada nessa cascata como qualquer outra, com streaming ou
não. Ela carrega a classe da exceção e nunca sua mensagem, já que um SDK de provedor
coloca a URL que falhou — e, portanto, uma chave em sua string de consulta — nessa string.

Uma resposta cujo stream **terminou antes do evento final do provedor** é marcada
como `incomplete`. A execução age sobre ela como se estivesse inteira, e seu status diz
concluída, então esta marca é onde uma resposta cortada aparece. Cada entrada também referencia
o passo de requisição ao qual respondeu e qual tentativa foi. Quando uma alternativa de contingência (fallback) ou uma nova tentativa
tentou o passo primeiro, a entrada lista essas tentativas — o modelo, se ele levantou
ou sua resposta foi recusada, e a classe da exceção — e uma resposta que uma tentativa posterior
substituiu é marcada como `replaced`.

---

## Mais três, porque são fáceis de confundir { #three-more-because-they-are-easy-to-confuse }

### Capacidade vs ferramenta { #capability-vs-tool }

Uma **capacidade** é uma unidade que alguém concede: `knowledge`, `web_research`,
`code_execution`. Ela pode contribuir com várias **ferramentas** e carrega a
configuração e a política de aprovação.

A aprovação se resolve do mais específico para o menos:

1. o override da própria ferramenta, depois
2. o modo da capacidade, depois
3. nenhuma aprovação, quando nenhuma das duas diz nada.

O Builder declara o *resultado* em palavras, em vez de descrever a regra, porque
uma regra que o leitor precisa executar na cabeça é uma configuração em que ninguém ousa tocar.

Veja o [catálogo de capacidades](reference/capabilities.md) para o que acompanha o produto, e
[Adicionar uma capacidade](howto/add-capability.md) para uma nova.

!!! note "Ferramentas MCP são a exceção a tudo o que foi dito acima"

    Ferramentas que chegam de um [servidor MCP](mcp.md) são descobertas em tempo de execução, então
    nada as declarou e nada as controla.

### Coleção vs skill { #collection-vs-skill }

Uma **coleção** é documentos, divididos em trechos e incorporados por embedding, e ela é *pesquisada*. O
modelo escolhe o que procurar; ele nunca pode ampliar onde procura.

Uma **skill** é uma pasta de Markdown — um `SKILL.md` e quaisquer arquivos que vão com ele —
e ela é *lida*. Sua descrição é a única parte que o modelo vê antes de decidir
se a abre, e é por isso que a descrição de uma skill deve dizer **quando ela
se aplica**, em vez do que há dentro dela.

A diferença prática: a recuperação (busca) custa uma chamada de embedding por pesquisa e devolve
fragmentos. Uma skill não custa nada até ser aberta e, então, devolve o documento
inteiro.

Veja [Skills](skills.md) para o formato e a comparação na íntegra.

### Delegado vs especialista embutido { #delegate-vs-inline-specialist }

Um agente pode entregar parte de um trabalho a outro agente. Há duas formas de dizer quem
esse outro agente é, elas se parecem no próprio vocabulário do Builder e quase
tudo o que importa sobre delegação decorre de qual você escolheu.

Um **delegado** é outro agente publicado na organização, referenciado por
`agent_id` *e* `agent_version_id` — fixado. Ele é chamado pelo seu slug, o mesmo
identificador que uma menção em canal resolve.

Um **especialista embutido** é definido dentro da própria spec do pai: um nome, uma
descrição que o modelo do pai lê antes de delegar, instruções e — porque
um resumidor que não pode ler a coleção é inútil — seu próprio modelo, suas próprias
capacidades, suas próprias coleções e skills e seu próprio limite de passos.

O que torna um especialista um agente em todos os sentidos, exceto um. Quatro coisas fazem
algo ser um agente aqui:

| | Um delegado publicado | Um especialista embutido |
|---|---|---|
| **Versionado** | sim — fixado, e um pino só muda quando alguém o atualiza | **não** |
| **Permissão verificada na publicação** | sim — `agents:run` naquela linha | sim — as mesmas verificações de escopo, segredo, coleção e skill que os próprios vínculos do pai recebem |
| **Suas próprias capacidades** | sim — as da sua spec publicada | sim — as suas próprias, mais o que o pai compartilha |
| **Medido e limitado** | sim | sim — pelos tetos da execução, que é [o que vincula dentro de qualquer delegação](governance.md#delegation-spends-the-parents-budget) |

**O que falta é a versão**, e tudo o que um especialista não pode fazer decorre
disso: nada mais pode referenciá-lo, editar o pai o altera, ele não ganha uma
linha de execução própria e não pode delegar mais adiante.

Um delegado publicado é revisável e exportável. Um especialista é um parágrafo na
spec de outra pessoa.

Então use um especialista para trabalho que não deveria exigir publicar um agente —
"resuma isto em três tópicos" — e um delegado para uma capacidade que a
organização possui e reutiliza.

Um terceiro tipo fica ao lado deles: um **agente remoto**, o agente de outro fornecedor acessado
via A2A e registrado na organização pelo seu cartão de agente. Ele é chamado da
mesma forma e cobrado contra o mesmo orçamento, mas não é versionado aqui — seu
proprietário o altera do lado dele —, então uma referência cita o registro, e não
uma versão. Veja [Agentes remotos via A2A](reference/capabilities.md#remote-agents).

#### Especialistas dinâmicos, e a saída { #dynamic-specialists-and-the-way-out }

Um terceiro tipo fica abaixo do embutido: um **especialista dinâmico**, inventado pelo
modelo em tempo de execução sob
[`allow_dynamic`](reference/capabilities.md#delegation).

O briefing que o modelo escreve para ele chega ao especialista como a solicitação do usuário,
abaixo das próprias instruções da plataforma, nunca como seu prompt de sistema
([autoridade das instruções](security.md#instruction-authority)).

É um especialista que nem sequer está escrito na spec de um pai, e ele não é
persistido em lugar nenhum — manter um significaria publicar um agente, e publicar é uma
ação de uma pessoa.

Essa regra é um projeto, e não uma limitação, e a coisa que a torna um é
a saída: uma pessoa pode **promover** um especialista a um agente em rascunho.

A promoção funciona em um especialista embutido no Builder e em um dinâmico a partir do
painel de delegação do chat, enquanto a execução que o criou ainda está na tela — a
única janela em que a definição de um especialista dinâmico é legível, já que ela viaja no
quadro de abertura da delegação e nada a guarda depois do turno.

Ela cria um rascunho comum a partir das instruções, do modelo, das
capacidades, das coleções e das skills do especialista, de propriedade de quem o promoveu e sujeito à
verificação usual de `agents:edit`. E para aí: ela não publica, não
fixa o novo agente como delegado do seu pai e não remove o especialista
do qual ele veio. Cada uma dessas é a próxima decisão, com a validação normal diante
dela.

Sem esta saída, a única forma de manter um bom especialista era copiar suas
instruções de um registro de chat — o que produz um agente cuja proveniência ninguém
pode ver, exatamente o resultado de agente não rastreado que a regra de persistência existe para
impedir.

!!! important "Uma noção de 'agente', usada recursivamente"

    O risco que este formato existe para conter é uma *segunda* noção paralela de agente
    — uma que a validação de publicação não percorre e que o modelo de permissão não pode
    ver. Um especialista teria sido o lugar óbvio para ela: ele não se parece
    com um agente, e é exatamente por isso que é o lugar tentador para ter acesso a uma
    coleção que ninguém compartilhou ou uma capacidade que ninguém concedeu.

    Ele é contido pela recusa de escrever um segundo formato. Um especialista é um *subconjunto*
    tipado da spec, usando os mesmos vínculos de capacidades, verificado pela mesma
    passagem recursiva de publicação e montado pelo mesmo construtor. Um tipo de spec, um
    validador, um construtor, um componente Builder — cada um usado recursivamente. Se qualquer
    um deles ganhar uma segunda cópia para especialistas, a cópia é o bug.

**Um pino falha ruidosamente, em vez de derivar.** Um delegado cuja versão fixada não
existe mais faz a execução falhar e identifica o delegado pelo nome. Deliberadamente, não há
retorno à sua versão atual: a razão de fixar é que nada muda
sem uma decisão, e uma atualização silenciosa é pior do que uma recusa porque ninguém
descobre.

O custo disso é pago no Builder, que compara cada pino com o que o
delegado publica agora e se oferece para movê-lo.

A caixa de diálogo de publicação lista os agentes que fixam aquele que você está publicando.
Selecione os chamadores que você quer mover. Eles são republicados na mesma
transação com a nova versão fixada, e seus rascunhos recebem a mesma alteração.
Chamadores que você não pode republicar mantêm seu pino. A caixa de diálogo conta os chamadores que você
não pode ver, sem nomeá-los.

Pela API, `GET /api/v1/agents/{agent_id}/callers` os lista, e
`update_callers` em `POST /api/v1/agents/{agent_id}/publish` referencia os que devem ser
movidos. Se um chamador recusar, nada é publicado. Um chamador cujo ambiente padrão
está fixado ganha uma nova versão, mas esse ambiente permanece onde
está, o mesmo que para qualquer outra publicação.

Veja a [capacidade `subagents`](reference/capabilities.md#delegation) para os
tetos e as ferramentas, e
[Permissões](permissions.md#delegation-is-not-a-privilege-boundary) para quem pode
delegar para o quê.

---

## Auxiliares de avaliação { #system-agents }

A avaliação usa auxiliares definidos em código para classificar, gerar casos e propor melhorias. Eles são configurados com o conjunto de dados e não aparecem como agentes a criar ou editar no catálogo de agentes. Os assistentes Architect e AgenticOS permanecem agentes comuns do produto.

A aba **Classificação** de um conjunto de dados escolhe o modelo de classificação, as instruções, os critérios e a nota de aprovação. **Configurações** escolhe o modelo e as instruções para geração de casos e melhoria do agente, usando o mesmo seletor de modelo e editor Markdown do Agent Builder. As instruções vêm inicialmente dos padrões definidos em código. Alterações exigem `datasets:edit`; adicionar um modelo também exige `models:manage`.

Gerações em fila, solicitações de autoria e sessões de melhoria mantêm seu modelo e suas instruções admitidos. Editar as configurações afeta trabalho posterior. Identidades históricas de auxiliares e versões publicadas permanecem no armazenamento para atribuição de execuções, orçamentos e pinos antigos; eles não consomem a cota de agentes de usuário da implantação.

### Isolamento { #system-agent-spec }

Os auxiliares são executados por meio do executor de agentes existente na superfície `eval`. Acesso do chamador, credenciais de modelo e orçamentos são verificados antes de chamadas pagas; custos e falhas permanecem visíveis em Atividade. O isolamento bloqueia escritas em conexões de produção e mantém leituras de conhecimento com escopo da pessoa solicitante. Um auxiliar não pode ser exposto por chat, canal, agendamento ou delegação.

### Trabalho existente { #retiring-a-system-agent }

A migração preserva o modelo e as instruções dos classificadores existentes e do trabalho em fila. Execuções históricas e pinos de suíte mantêm suas identidades originais. Não há toggle de assistência de IA para toda a organização nem configuração de modelo de classificação; configure o conjunto de dados e use as permissões e os orçamentos existentes.

## Perfis de modelo { #model-profiles }

Um **perfil de modelo** é um modelo nomeado baseado em uma chave guardada: `openai default`,
`OpenRouter prod`. Agentes apontam para perfis, nunca para strings de modelo.

Essa indireção é o objetivo. Trocar uma chave, ou mover cada agente de um modelo
para outro, é uma edição em um perfil, e não em quarenta specs.

Um perfil sem credencial por trás dele é marcado como `no key` em todo lugar onde aparece,
porque esse é o único fato que decide se o agente pode ser executado. Seletores não
o oferecem e a publicação o recusa até ele ter uma chave de novo. Um perfil que agentes
usam não pode ser excluído; veja
[Alterar a chave ou o endpoint de um perfil](models.md#changing-a-profiles-key-or-endpoint).

Os preços vêm de [`genai-prices`](https://github.com/pydantic/genai-prices), que o
Pydantic mantém, em vez de uma tabela neste repositório — uma tabela mantida à mão
não pode expressar preços em faixas e fica desatualizada silenciosamente. Um modelo que o pacote não
conhece é registrado em zero, com um aviso, e o total da execução é sinalizado como um piso (valor mínimo),
em vez de ser estimado.

Veja [Modelos e provedores](models.md) para os vinte e sete provedores, a
credencial que cada um quer e como as alternativas de contingência se comportam.

## Organizações { #organizations }

Cada recurso é arquivado sob uma organização.

O isolamento é aplicado pelo **esquema** — colunas `NOT NULL`, restrições de verificação,
restrições únicas com escopo por tenant — em vez de apenas pela camada de serviço, de modo que uma
cláusula `WHERE` esquecida seja uma violação de restrição, em vez de um vazamento de dados.

O cofre vai além: o texto cifrado de um segredo é vinculado à organização que o
guardou, de modo que uma linha copiada entre tenants não possa ser decifrada.

## Recapitulação { #recap }

- Uma **spec** é o agente como dados, contendo referências e nunca valores.
- **Publicar** a congela em uma **versão**, e um *ambiente* é uma decisão separada
  sobre qual versão as pessoas encontram.
- Uma **exposição** é onde ele é acessível; um **gatilho** é quando ele é executado com
  ninguém olhando. Ambos são estado operacional ao lado da spec, não dentro dela.
- Uma **execução** é uma execução, e ela registra quanto custou mesmo quando falhou.
- Cada superfície, gatilho e delegação passa por **um executor**, e é por isso que
  a governança não é algo que um chamador possa contornar.

## Próximos passos { #next }

<div class="grid cards" markdown>

- :material-account-key:{ .lg .middle } **[Permissões](permissions.md)**

    Papéis, escopos e concessões.

- :material-shield-check:{ .lg .middle } **[Governança](governance.md)**

    Orçamentos, aprovações, alertas, auditoria.

- :material-toolbox:{ .lg .middle } **[Capacidades](reference/capabilities.md)**

    O que pode ser dado a um agente.

- :material-connection:{ .lg .middle } **[MCP](mcp.md)**

    As ferramentas que ninguém aqui precisa escrever.

</div>

Também: [Modelos](models.md) para provedores e custo, [Segredos](secrets.md) para por que um
texto cifrado não pode mudar de tenant, e [Arquitetura](architecture.md) para como o
código é organizado.
