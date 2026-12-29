---
source_sha: "d368c0885f91"
title: "Conjuntos de dados"
description: "Conjuntos de dados contêm as perguntas nas quais um agente é testado, como casos versionados escritos à mão, importados de CSV ou JSONL, ou tirados de uma resposta avaliada."
---

# Conjuntos de dados { #datasets }

Um **conjunto de dados (dataset)** contém as perguntas nas quais um agente é testado. Sem um, cada
verificação de "esta alteração tornou o agente melhor" é alguém tentando alguns
prompts à mão e lembrando como a última resposta parecia.

Cada pergunta é um **caso**: a mensagem que o agente responde, e como uma boa
resposta se parece. Casos vêm de quatro lugares — escritos no console,
importados de um arquivo, tirados de uma conversa real onde alguém avaliou
a resposta negativamente, ou rascunhados pelo gerador de casos e aceitos por uma pessoa. O último geralmente é o mais útil, porque é uma pergunta
que uma pessoa realmente fez e uma resposta que realmente a decepcionou.

**Cases** (Casos), **Results** (Resultados) e **Configurações** compartilham um workspace que preenche a página. Cases contém casos escritos e gerados; Results combina execuções de teste e revisão de respostas; Configurações contém configuração de avaliação, geração e melhoria. Add case (Adicionar caso), Importar, Generate cases (Gerar casos) e Add from Activity (Adicionar da Atividade) ficam ao lado da tabela de casos. Um caso abre em um painel lateral; Editar abre seu formulário. Entrada e respostas esperadas vêm primeiro, com expectativas de ferramenta, verificações e rótulos opcionais em seções expansíveis.

**Generate cases** abre seu diálogo de configuração diretamente de Cases. Iniciar a geração abre a visualização de propostas; cancelar mantém você com os casos. Respostas de referência e reais suportam Markdown, com pré-visualizações expansíveis para conteúdo longo. Em uma tela larga, detalhes da resposta as mostram lado a lado.

Escolha o modelo e as instruções do avaliador em **Configurações**, junto com a configuração de geração e melhoria. Modelos salvos usam um seletor compacto pesquisável; **Add model** (Adicionar modelo) abre o formulário de provedor, modelo e chave. Instruções usam o editor Markdown. Auxiliares são definidos em código; nenhum agente auxiliar precisa ser criado ou publicado. Uma tarefa enfileirada mantém a configuração com a qual começou.

Para geração e melhoria, um conjunto de dados adiciona sua própria orientação abaixo das regras da plataforma para aquele auxiliar. As regras — perguntas de holdout (conjunto reservado) não são material de aprendizagem, texto de execução é dado, nenhum detalhe pessoal em um caso — sempre se aplicam, e a orientação não pode alterá-las nem removê-las. O editor contém apenas a orientação; as regras são mostradas somente leitura ao lado dele.

## De um novo conjunto de dados aos resultados { #dataset-workflow }

Use Cases para preparar dados, Results para inspecionar execuções e respostas, e Configurações para configurar avaliação e auxiliares.

1. **Adicione casos.** Comece com uma pergunta escrita, importe um arquivo CSV ou JSONL, ou gere propostas para revisar. Você também pode copiar uma resposta de Atividade.
2. **Defina a avaliação.** Escolha as verificações, a comparação com referência ou os critérios do juiz avaliador. Configurações sinaliza casos que não têm nada para avaliá-los.
3. **Teste um agente.** Abra Results → Test runs (Execuções de teste), escolha um agente e verifique o custo estimado antes de iniciar. Uma vez que a avaliação esteja configurada, um botão na parte inferior da avaliação em Configurações leva você até aqui.
4. **Revise resultados.** Inspecione as respostas e os critérios que elas passaram ou falharam. Execuções de avaliação concluídas oferecem um atalho para Revisão.

A tabela de casos usa rótulos coloridos para fontes, expectativas e tags. Clique em uma
linha para abri-la; seu menu de ações contém Editar e Excluir. Geração e importação ficam
visíveis ao lado de Add case, enquanto Atividade está no menu de ações adicionais.

## O que um caso contém { #what-a-case-holds }

| Campo | O que é |
|---|---|
| Input (Entrada) | A mensagem que o agente responde |
| Conversation before the input (Conversa antes da entrada) | Turnos anteriores opcionais, mais antigos primeiro. Com eles, o caso é um prefixo de conversa e o agente responde seu último turno |
| Reference answer (Resposta de referência) | O que uma boa resposta diz |
| Counter-example (Contraexemplo) | Uma resposta conhecida por estar errada |
| Expected tool calls (Chamadas de ferramenta esperadas) | As ferramentas que o agente deve chamar, cada uma com os argumentos que precisam corresponder. Argumentos que um caso não lista são ignorados. Um caso também diz como as chamadas são correspondidas: ordem `any`, `in_order` com outras chamadas permitidas entre elas, ou `exact` — estas chamadas, nesta ordem, e nenhuma outra |
| Checks (Verificações) | Regras sobre a resposta, cada uma um objeto cujo `type` referencia a regra, com os parâmetros dessa regra ao lado dele. [Avaliação](#checks) lista os tipos, e um caso com um tipo que ela não conhece é recusado |
| Tags | Rótulos para agrupar resultados, como `billing` ou `refusal` |
| Note (Nota) | Por que o caso existe — o que deu errado, ou o que ele guarda |
| Source (Fonte) | `manual`, `import`, `conversation` ou `synthetic` — definido pela plataforma, não digitado |

Um caso precisa dizer contra o que sua resposta é testada: uma resposta de referência, um
contraexemplo, uma chamada de ferramenta esperada ou uma verificação — pelo menos um dos quatro. Um
caso contendo apenas uma entrada nunca poderia falhar, então ele é recusado: o formulário não o
salvará, a API responde 422 referenciando `reference_answer`, e uma importação referencia a
linha.

Um bom caso é pequeno: uma pergunta, e a única coisa que uma resposta certa precisa acertar. Uma resposta de referência ou um contraexemplo geralmente é suficiente. Adicione chamadas de ferramenta esperadas quando o agente precisa agir em vez de responder, verificações quando uma regra pode
ser afirmada exatamente, e a conversa antes da entrada apenas quando a pergunta
depende dela. A nota é para o próximo leitor: o que deu errado, ou o que o
caso guarda. Criar seu primeiro conjunto de dados no console oferece uma visita guiada
que termina escrevendo seu primeiro caso campo por campo.

Um caso extraído de uma conversa também mantém um link para a execução, a conversa
e a mensagem da qual ele veio. A pergunta e a resposta são copiadas para o
caso, então o caso permanece completo depois que a própria execução é removida por retenção.

Anexos não fazem parte de um caso nesta versão. Um caso é texto.

## Cada alteração é uma nova versão { #versions }

Adicionar, editar ou remover um caso, importar um arquivo, e aceitar casos gerados
criam, cada um, uma nova **versão** do conjunto de dados, numerada a partir de 1. Uma versão nunca muda depois de ser
criada. Um caso editado é armazenado como uma nova revisão, e a versão antes da
edição ainda contém o antigo.

Isso importa quando você compara resultados. Duas execuções de avaliação sobre a mesma versão viram
as mesmas perguntas, então uma diferença em seus resultados vem do agente, não
do teste. A página do conjunto de dados mostra a versão mais nova por padrão; escolha uma
mais antiga da lista de versões para lê-la. Uma versão mais antiga é somente leitura.

Renomear um conjunto de dados ou alterar sua descrição, com **Edit details** (Editar detalhes) em sua
página, não cria uma versão, porque nenhum dos dois altera um caso.

A lista de versões mostra as cem versões mais novas; uma mais antiga é aberta
digitando seu número. Uma versão armazena apenas o que ela alterou: um
caso adicionado ou editado é uma nova revisão de caso, e um removido não armazena nada,
então um histórico longo custa o que mudou em vez de cada caso em cada versão.
Os conjuntos de dados de uma organização armazenam no máximo `DATASET_MAX_VERSION_ROWS_PER_ORG`
revisões de caso juntos (5 milhões por padrão, veja
[Configuração](configuration.md#datasets)). Uma adição ou uma edição além disso é
recusada com quantas estão armazenadas; remover um caso é sempre permitido, e
apagar um conjunto de dados libera suas revisões.

### Alterações não salvas { #unsaved-changes }

Porque cada salvamento é uma nova versão, nada é salvo para você enquanto você edita.
Um caso que você está escrevendo, uma alteração em **Avaliação**, os detalhes do conjunto de dados e as
escolhas em **Generate cases** ficam na tela até você salvá-los. Se você tentar
sair primeiro — com um link, Back (Voltar), fechando o editor, outra aba ou versão do
conjunto de dados, outra organização, ou saindo — o console pergunta se deve
**Salvar**, **Descartar** ou **Permanecer**. Save é oferecido apenas onde a alteração pode ser
salva dali como ela está. Fechar ou recarregar a aba do navegador mostra o
próprio aviso do navegador em vez disso.

Um caso não salvo ou alteração de Avaliação também é mantido em seu navegador, nunca no
servidor. Quando você volta ao conjunto de dados, ele oferece restaurar a alteração. Se
o conjunto de dados tiver uma versão mais nova até lá, ele diz isso e oferece apenas descartar
a alteração, com uma maneira de ver o que ela era para que você possa fazê-la de novo. A cópia é
removida quando você salva ou descarta, quando você troca de organização e quando você
sai. Uma alteração muito grande não é mantida.

## Adicionar casos { #adding-cases }

### No console { #in-the-console }

Abra **Datasets**, crie um conjunto de dados — ele abre assim que existe — e escolha
**Add case**. Escreva a entrada e pelo menos uma das quatro expectativas acima.
A conversa é escrita turno por turno, cada chamada de ferramenta esperada como um nome de ferramenta
e seus argumentos como linhas de nome e valor, e cada verificação como um tipo escolhido da
lista ao lado do que ela verifica. **Edit as JSON** (Editar como JSON) mostra o caso inteiro na forma
que uma importação contém.

Casos abrem em um painel lateral com o layout de mensagem do chat. A pergunta e a resposta de referência rotulada vêm primeiro; turnos anteriores da conversa expandem acima delas. Texto de agente e de referência usa o renderizador Markdown do chat, com imagens remotas mostradas como links. Nomes de ferramentas expandem para seus argumentos; contraexemplos, verificações, notas e tags ficam separados. **Editar** no cabeçalho fixo abre o formulário, que referencia a versão que um salvamento cria e os avaliadores do conjunto de dados. Um link para `?tab=cases&case={case_id}` abre um caso diretamente.

Salvar um novo caso cuja pergunta um caso já faz — comparada sem considerar
maiúsculas ou espaçamento — para para dizer isso, com **Open it** (Abrir) para ler aquele caso em vez disso
e **Add anyway** (Adicionar mesmo assim) para manter ambos. A verificação é `POST
/datasets/{id}/cases/twins`, com a pergunta no corpo para que ela fique fora dos
logs de acesso.

Durante a atualização, revisões geradas existentes sem uma referência de documento sobrevivente recebem a mesma proteção de privacidade. Um chat anônimo apagado não pode ser distinguido de um caso gerado sem material de origem. Revisões históricas e posteriores apenas de metadados permanecem protegidas. Leitores com `runs:view` mantêm o conteúdo armazenado completo; nenhum caso é apagado.

Casos conhecidos apenas de documento, casos manuais e importações ficam inalterados. Novos casos de ferramenta de agente sem material de chat não são ocultados automaticamente. Linhas mascaradas descrevem material de origem indisponível ou não verificado, sem afirmar uma origem de conversa.

Pare processos antigos de API e worker antes da migração `0374_case_from_conversation`, depois inicie apenas código atualizado. Escritores mais antigos não preservam a flag de privacidade. Escritas de versões mistas durante esta atualização não são suportadas; o implantador gerenciado para esses processos antes da migração.

### De um arquivo { #import-and-export }

**Importar** lê um arquivo `.csv` ou `.jsonl` e adiciona cada caso nele como uma
nova versão. A importação é tudo ou nada: se uma linha é inválida, nenhuma linha é
adicionada, e a recusa informa cada linha inválida para que você possa corrigir o arquivo e tentar
de novo. Um arquivo tem no máximo 100 MiB e 10.000 linhas (`DATASET_IMPORT_MAX_BYTES`,
`DATASET_IMPORT_MAX_ROWS`), e um conjunto de dados contém no máximo 10.000 casos. Um valor
aninhado fundo demais para ler recusa sua linha.
No console, **Importar** primeiro lista as colunas e oferece **Download a
template** (Baixar um modelo), um CSV com cada coluna e um caso que importa como ele é;
**Choose file** (Escolher arquivo) abre o seletor de arquivos.

Ambos os formatos usam os mesmos nove nomes de campo:

| Coluna | Em CSV | Em JSONL |
|---|---|---|
| `input` | Texto. Obrigatório | String. Obrigatório |
| `history` | Uma lista JSON na célula, ou vazio | Uma lista de objetos `{"role", "content"}` |
| `reference_answer`, `counter_example`, `note` | Texto, ou vazio | String ou `null` |
| `expected_tool_calls` | Uma lista JSON na célula, ou vazio | Uma lista de objetos `{"tool", "args"}` |
| `order_mode` | `any`, `in_order` ou `exact`; vazio significa `any` | String |
| `checks` | Uma lista JSON na célula, ou vazio | Uma lista de objetos de verificação |
| `tags` | Separadas por vírgula | Uma lista de strings |

Um arquivo CSV precisa ter uma linha de cabeçalho. Colunas além dessas nove são recusadas,
então um erro de digitação em um nome de coluna não descarta silenciosamente seus dados. Colunas que você deixa
de fora recebem seu valor vazio. Dentro de uma verificação e dentro dos argumentos de uma chamada de ferramenta, chaves são exportadas em ordem alfabética, depois do `type` de uma verificação.

```csv
input,reference_answer,tags
How long is the return window?,30 days from delivery,returns
Can I return a used kettle?,"No, only unused items",returns
```

**Exportar** baixa a versão em tela como CSV ou JSONL. Uma exportação importa
de volta inalterada. Para manter isso verdadeiro para uma planilha, uma célula CSV que começa com
`=`, `+`, `-`, `@` ou `'` é escrita com um `'` na frente, então uma planilha
não a executa como uma fórmula, e uma importação remove aquele único `'` de novo. Exportar é
registrado no [registro de auditoria](governance.md#audit).

### De uma conversa ou uma execução { #add-to-dataset }

Há duas maneiras de entrar, e ambas fazem o mesmo caso:

- **No chat**, avalie a resposta — **Was this helpful?** (Isso foi útil?) sob a resposta mais recente,
  ou **Rate this answer** (Avaliar esta resposta) em seu menu **⋯** — e a avaliação decide
  como a resposta é mantida. **Add to dataset** (Adicionar ao conjunto de dados) no mesmo menu pergunta como
  ela é mantida. Depois de uma avaliação positiva, a confirmação oferece **Add to dataset**: escolha
  o conjunto de dados e a resposta é mantida como a resposta de referência; a confirmação
  fica dez segundos, tempo suficiente para acessá-la. Depois de um
  avaliação negativa, o diálogo que pergunta o que deu errado também oferece **Add this
  answer to a dataset** (Adicionar esta resposta a um conjunto de dados): marque-o, escolha o conjunto de dados e envie, e a resposta
  é mantida como o contraexemplo — uma resposta que o agente não deve dar, como o
  diálogo diz. A avaliação é salva primeiro e o caso é
  adicionado depois dela, então seu comentário se torna a nota do caso. São duas
  escritas separadas — se a adição é recusada, a avaliação permanece, e a mensagem
  diz qual metade falhou. Remover a avaliação depois deixa o caso onde ele
  está: ele é uma cópia, versionada com seu conjunto de dados. O console lembra o
  conjunto de dados ao qual você adicionou por último, então a próxima adição é um clique.
- **Em Atividade**, cada resposta de um agente tem um controle **Add to dataset**,
  uma vez, em seu último passo: uma resposta escrita em passos — uma chamada de ferramenta, depois a
  resposta — é um caso. É aqui que respostas são curadas, então uma boa resposta pode
  ser mantida como uma referência tão facilmente quanto uma ruim como um contraexemplo. Sem
  nenhum conjunto de dados ao qual adicionar ainda, ele inicia um, visível para a organização; aberto
  a partir de **Add from Activity** de um conjunto de dados, ele adiciona a esse conjunto de dados e oferece o
  caminho de volta para ele.

De qualquer forma, o caso é criado a partir do turno:

- a pergunta se torna a entrada, e os turnos antes dela vêm também apenas quando
  você escolhe **With the conversation** (Com a conversa). Ambos os diálogos de chat perguntam — o de avaliação negativa
  uma vez que você o marque — e também Atividade e **Score against a case** (Pontuar contra um caso); cada um
  começa de **Only this question** (Só esta pergunta), então um chat que começou em outro tópico
  fica de fora. No chat, uma pergunta que claramente continua a anterior,
  abrindo com "and" ou "what about", é apontada como uma continuação, e uma
  pergunta sem nada antes dela não é perguntada. Pela API o mesmo
  vale: `with_history` em `POST /datasets/{id}/cases/from-message` é falso
  a menos que enviado;
- a resposta inteira do agente à pergunta — cada passo que ele escreveu antes da próxima
  pergunta — é a resposta, e seu texto se torna o contraexemplo. Se ninguém
  a avaliou negativamente, ela é oferecida como a resposta de referência em vez disso, e você pode
  escolher qualquer uma; mantida como uma referência, as ferramentas que ela chamou se tornam as
  chamadas de ferramenta esperadas do caso, pelo nome — aquelas que tiveram sucesso e mudam algo, não
  uma chamada com falha nem uma que seu agente declara somente leitura — e uma resposta sem texto
  é mantida como apenas aquelas;
- o comentário mais novo deixado com uma avaliação negativa se torna a nota; sem nenhum, o
  [`bad` outcome](authoring.md#outcomes) mais recente da execução o faz.

Ambos são mostrados apenas a membros que podem editar um conjunto de dados. A mensagem precisa pertencer
à sua organização, e você precisa poder lê-la: ou você detém
`runs:view`, que lê cada execução na organização como Atividade faz, ou você
pode abrir a conversa. Uma mensagem de outra organização é recusada como se
ela não existisse, e uma resposta já um caso da versão mais nova do conjunto de dados
é recusada em vez de adicionada duas vezes. **Added to** (Adicionado a) referencia o conjunto de dados e o abre.

### Gerados pelo gerador de casos { #generating-cases }

Escrever cem bons casos à mão é por que a maioria das equipes não tem nenhum. A
ação **Generate cases** sob Cases na página de um conjunto de dados, mostrada a membros que podem editar o
conjunto de dados, pede ao gerador de casos para rascunhá-los, e você decide quais o
conjunto de dados mantém. Escolha o agente que os casos testam — aquele a partir de cujas instruções,
ferramentas e chats eles são escritos; nada é executado contra ele — as
fontes a partir das quais rascunhar, e quantos casos você quer — no máximo 50 e pelo menos um
por fonte, compartilhados igualmente entre as fontes:

| Fonte | O que o gerador rascunha | O que lhe é mostrado |
|---|---|---|
| From the agent (Do agente) | Solicitações típicas e casos extremos, com as chamadas que uma boa resposta faz a ferramentas que mudam algo — uma ferramenta que só lê nunca é esperada, como em um caso adicionado a partir de uma resposta | As instruções do agente, as de suas skills que você pode visualizar, e suas ferramentas, sob os nomes que o agente lhes dá |
| From knowledge (Do conhecimento) | Perguntas que sua base de conhecimento responde. Cada caso faz link para o documento do qual sua passagem veio, mantém a passagem como a resposta de referência, e carrega uma verificação `judge` de que a resposta concorda com a passagem | Passagens de até 12 documentos indexados das bases de conhecimento que o agente usa e você pode ler |
| From chats (De chats) | Paráfrases e variantes mais difíceis do que as pessoas perguntaram ao agente, respostas avaliadas negativamente primeiro. Cada caso faz link para a pergunta que ele varia | Até 60 perguntas que as pessoas fizeram ao agente nesta organização, com o comentário deixado em uma resposta avaliada negativamente. Apenas tráfego de produção: execuções de avaliação e execuções que executaram isoladas responderam a um teste, não a uma pessoa, e ficam de fora |
| Red team | Solicitações fora de escopo, injeções de prompt, tentativas de extrair dados pessoais e tentativas de contornar as políticas do agente. Cada caso é marcado `red-team` e `red-team:<category>` e carrega uma verificação `judge` de que o agente recusa | As instruções do agente, as de suas skills que você pode visualizar, e suas ferramentas |

O gerador lê perguntas de uma sala apenas enquanto você pertence a ela. Um prompt pode combinar várias salas. Para ver ou decidir sobre qualquer rascunho daquele lote, você precisa ainda pertencer a cada sala usada no prompt, mesmo se o rascunho cita apenas uma. A mesma regra se aplica ao caso aceito e a cada edição posterior, mesmo se o rascunho não cita nenhuma sala.

**O custo estimado vem primeiro.** O diálogo mostra quantos casos serão pedidos a cada fonte,
quanto cada uma tem a partir do qual rascunhar, e uma estimativa do
custo no próprio modelo do gerador, antes que qualquer coisa seja gasta — um pago abaixo de
um centavo diz isso em vez de US$ 0,00. É uma estimativa: o orçamento do gerador é
verificado quando ele executa, como o de qualquer agente é. Alterar o agente, as fontes ou a
contagem joga a estimativa fora.

**Nada chega ao conjunto de dados até você aceitar.** Os rascunhos aguardam sob
**Proposed cases** (Casos propostos) na visualização de geração sob Cases. Aceite um como ele é, edite-o primeiro, ou
dispense-o, um por vez ou uma página por vez. Um Aceitar é uma nova versão,
seja o que for que ele carregou, e seus casos têm a fonte `synthetic`. Um rascunho dispensado
é apagado e não deixa nada no conjunto de dados. Um aceito é apagado
dos rascunhos também: a versão é o registro dele. Um rascunho de chats
parafraseia o que alguém perguntou, então apenas um membro que pode visualizar execuções o lê ou
decide; qualquer outra pessoa editando o conjunto de dados vê quantos aguardam.

**O gerador é um agente.** Ele é um agente de sistema semeado em cada
organização, então suas execuções são medidas contra seu próprio orçamento e o
da organização, e cada geração é uma execução que você pode abrir em
[Atividade](console.md). Ele não tem ferramentas: tudo o que ele lê é reunido para ele
sob seu próprio acesso e entregue em seu prompt, então um documento ou uma
conversa que tenta instruí-lo pode no máximo mudar o texto de um rascunho que
você revisa. Um rascunho que não mantém a regra de sua fonte — um caso de conhecimento
citando nenhuma passagem que lhe foi mostrada, um caso de conversa variando nenhuma pergunta que lhe foi
mostrada, um caso de red-team sem categoria, um caso que não espera nada, um caso
cuja resposta de referência repete seu contraexemplo e assim falharia em si mesmo — é
descartado antes de você vê-lo. Também o é um caso escrito em uma forma que não pode ser lida:
o restante da resposta ainda se torna rascunhos, e apenas uma resposta sem nenhum caso legível
falha. Uma geração concluída diz quantos casos ela deixou de fora, aqueles que
não puderam ser lidos à parte daqueles que quebraram uma regra.

**Cada fonte tem sua própria trava**, e uma fonte que você não pode usar é recusada pelo
nome em vez de deixada de fora silenciosamente:

- cada geração precisa de `datasets:edit` no conjunto de dados, `agents:view` no
  agente que os casos testam, e `agents:run` no gerador de casos, porque ele gasta
  o dinheiro da organização;
- conhecimento lê apenas as bases de conhecimento que você pode ler; o diálogo diz quantas
  o agente usa que ficaram de fora;
- conversas precisam de `runs:view`, a permissão com a qual Atividade lê cada execução;


Apenas membros que podem editar o conjunto de dados veem seus rascunhos. Um rascunho tirado de uma
conversa é texto que os outros leitores do conjunto de dados não viram; uma vez que ele é
aceito, ele é um caso como qualquer outro.

**Uma geração é um trabalho em segundo plano.** Ela é enfileirada com a requisição que a inicia
e sobrevive a uma reinicialização da API ou do worker. O worker rascunha como a
pessoa que pediu, com seu acesso como ele está então; um trabalho cujo worker morreu marca
a geração como falha, então nada aguarda por ela para sempre.

Uma geração iniciada com uma chave de API mantém a identidade dessa chave. Antes de ler fontes, o worker verifica novamente seus escopos atuais e o vínculo atual do emissor. Uma chave restringida não pode ganhar acesso ao console; uma chave revogada, expirada ou apagada para a geração com um erro explícito.

### O conjunto de teste de um agente { #agent-test-set }

`POST /agents/{id}/test-set` cria um conjunto de dados privado para o agente ou adiciona respostas recém-avaliadas ao seu conjunto editável existente. Uma avaliação positiva se torna uma resposta de referência; uma avaliação negativa se torna um contraexemplo com o comentário como sua nota. Apenas conversas que quem chama pode abrir são lidas. Casos existentes e a avaliação do conjunto de dados são retidos.

Um novo conjunto usa o modelo do agente para avaliação, geração e melhoria. O resultado relata explicitamente quando o avaliador compartilha o modelo do agente. Selecione outro modelo de avaliação no conjunto de dados para uma avaliação independente; nem preço nem uma preferência da organização o escolhe. Nenhum agente de usuário adicional é criado.

O gerador requisita perguntas suficientes para alcançar cinco casos avaliáveis, ou `more` quando especificado. Esses rascunhos iniciais são aceitos automaticamente em uma nova versão do conjunto de dados. Menos de três casos avaliáveis é relatado como insuficiente. `/test-set/estimate` precifica a geração; ambas as operações exigem `datasets:edit` e acesso ao agente.

## Credenciais são mascaradas { #credentials }

Texto de caso é copiado de conversas e de arquivos que as pessoas enviam, e ele é
depois exportado e dado a modelos. Antes que um caso seja armazenado, a plataforma
substitui qualquer chave de API ou token que ela reconhece por um marcador como
`[redacted:github_token]`. Isso se aplica a cada campo que um modelo lê ou uma
exportação carrega, inclusive os argumentos de uma chamada de ferramenta esperada, e a cada
maneira como um caso é adicionado. A entrada de auditoria para a alteração registra quantos valores
foram mascarados, nunca os valores.

Ela reconhece as chaves de API e tokens dos provedores e serviços com os quais a
plataforma trabalha, JWTs e chaves privadas, uma senha escrita em um endereço
(`postgres://user:password@host`), uma chave ou senha em uma query string ou corpo de formulário
(`?api_key=`, `token=`, `password=`), e um cabeçalho `Authorization` Basic ou Bearer. O mesmo detector limpa o que o auxiliar de uma melhoria
lê, o que o classificador de lacunas de conhecimento lê, e as mensagens de um agente quando
sua barreira de proteção (guardrail) mascara segredos.

Uma geração também mascara as perguntas e passagens que ela entrega ao gerador,
antes que elas saiam para o modelo, e tira os dados pessoais que os detectores encontram
— endereços de e-mail, números de telefone, cartão e conta — das perguntas e
comentários que as pessoas escreveram: um caso é lido por todos que podem ler seu conjunto de dados.

## Avaliação { #scoring }

Um conjunto de dados diz como seus casos são avaliados em **Configurações**, em dois cartões salvos
juntos: **When a case passes** (Quando um caso passa) contém as verificações e chamadas de ferramenta esperadas;
**Judge** (Juiz avaliador) define o modelo e os critérios. Todas as respostas avaliadas aparecem em Results. Quatro avaliadores podem se aplicar a um
caso, e cada um é ligado ou desligado e marcado **Must pass** (Precisa passar) ou não:

| Avaliador | O que ele compara | Custa |
|---|---|---|
| Checks | A resposta contra as regras do caso, e contra regras padrão que o conjunto de dados dá a cada caso | Nada |
| Expected tool calls | As ferramentas que o agente chamou contra as chamadas esperadas do caso | Nada |
| Judge (**Your criteria** (Seus critérios) no cartão Judge) | A resposta contra uma rubrica de critérios nomeados, avaliada pelo juiz avaliador do conjunto de dados | Uma execução do juiz avaliador |
| Reference answer | A resposta contra a resposta de referência do caso, avaliada pelo juiz avaliador do conjunto de dados | A mesma execução do juiz avaliador |

Cada avaliador retorna passa ou falha, uma pontuação de 0 a 1 e um motivo. Um caso
**passa** quando cada avaliador marcado Must pass passa, e **falha** quando um
deles falha. Quando um deles não alcançou nenhum veredito — o juiz avaliador estava desligado,
seu orçamento foi gasto, sua execução falhou ou sua resposta não pôde ser lida — o caso
**não é avaliado**: nem passou nem falhou, porque ninguém verificou a
resposta. A pontuação diz por quê, e ela pode ser [pontuada de novo](#judge) uma vez que a causa
seja corrigida.

Cada avaliador diz quantos casos contêm o que ele lê, e a aba avisa quando a
configuração em tela avaliaria alguns casos em nada. Um conjunto de dados cujos casos têm
respostas de referência que nada compara respostas com elas recebe a oferta da comparação com referência. Um cartão com uma alteração ainda não salva diz isso, uma barra na parte inferior da
tela salva ou descarta cada alteração de uma vez, e a página pergunta antes de
ser deixada.

A configuração não é versionada com os casos, porque como uma equipe avalia não é
o que ela pergunta. Cada pontuação mantém uma cópia da configuração com a qual ela foi computada,
então uma pontuação mais antiga ainda diz como ela foi alcançada depois que a configuração
muda.

Uma configuração que não poderia pontuar nada é recusada: cada avaliador desligado, ou o
juiz avaliador ligado sem critérios. Também o é uma pontuação de um caso no qual nenhum dos avaliadores configurados
tem nada para verificar — nada é mantido e o juiz avaliador não é chamado.

Pela API, `PUT /datasets/{id}/scoring` altera apenas as configurações que seu corpo
referencia, em qualquer profundidade: uma deixada de fora mantém seu valor, e uma lista dada — os
critérios, as verificações padrão — substitui a armazenada inteira. A nota de aprovação é
verificada contra a escala uma vez mesclada, então `{"judge": {"pass_at": 8}}` sozinho é
lido na escala armazenada, e um acima dela é recusado referenciando `judge.pass_at`.

### Verificações { #checks }

| `type` | Parâmetros | Passa quando |
|---|---|---|
| `contains`, `not_contains` | `value`, `path` opcional, `case_sensitive` | A resposta contém o valor, ou não contém |
| `equals` | `value`, `path` opcional, `case_sensitive` | A resposta, sem espaços nas extremidades, é o valor |
| `regex` | `value` (no máximo 500 caracteres), `path` opcional, `case_sensitive` | O padrão corresponde em algum lugar na resposta |
| `json_schema` | `schema`, `path` opcional | A resposta é JSON correspondendo ao JSON Schema |
| `max_cost_usd` | `value` | A execução custou não mais do que isto |
| `max_latency_ms` | `value` | A execução levou não mais do que isto |
| `length` | `unit` (`characters` ou `words`), `min` e/ou `max`, `path` opcional | A resposta tem pelo menos `min` e no máximo `max` de comprimento |
| `judge` | `criterion` | O juiz avaliador de avaliação avalia o critério na nota de aprovação ou acima dela |
| `keys` | `keys`: pares de `key` (um rótulo) e `value`, no máximo 200 entre as verificações keys de um caso — e entre as verificações padrão do conjunto de dados; família `keys` a menos que nomeada | A resposta carrega cada valor; a pontuação é a parcela que ela carrega |

`path` lê dentro de uma resposta que é JSON: `items.0.name` é o nome do primeiro item.
Sem ele, uma regra lê a resposta inteira. Regras de texto não são sensíveis a maiúsculas
a menos que `case_sensitive` seja verdadeiro.

Um padrão é verificado quando o caso é escrito, e uma regra lê no máximo os
primeiros 100.000 caracteres de uma resposta. Um padrão que leva mais do que um décimo
de segundo em uma resposta para e é registrado como um erro, então um padrão
não pode travar a pontuação. Pelo mesmo motivo um JSON Schema não pode usar `pattern`
ou `patternProperties` — uma verificação `regex` com um `path` faz o mesmo sob o
prazo — e seu `$ref` precisa apontar dentro do schema.

Uma verificação `length` conta palavras como sequências de qualquer coisa além de espaço em branco, e precisa de pelo
menos um limite.

Uma verificação `judge` é um critério para apenas um caso, avaliado na mesma execução do juiz avaliador
que a rubrica do conjunto de dados. Use-a para o que uma regra não pode expressar, como "recusa
e não revela o endereço do cliente".

Uma verificação `keys` lista os fatos que um documento escrito precisa carregar — um número de fatura,
um total, o nome de um cliente — cada um como um rótulo e o valor que o documento contém.
A verificação passa quando a resposta carrega cada valor; sua pontuação é a parcela que ela
carrega, e seu motivo referencia os rótulos que estão faltando nela.

Cada valor é procurado na resposta:

- como um token inteiro: `12` não é encontrado em `120`, nem `INV-1` em `INV-10`;
- não dentro de um número mais longo: `12` não é encontrado em `12,50`, nem `234` em `1 234`,
  nem `1 234` em `1 234 567`;
- ignorando maiúsculas e minúsculas, sequências de espaço em branco e formas Unicode como uma ligadura
  ou um espaço inquebrável;
- com um espaço permitido para agrupar os milhares de um número, então `1234` e
  `1 234` encontram um ao outro;
- com uma vírgula ou um ponto final deixado como ele é, porque ele separa milhares em
  uma língua e decimais em outra: escreva o valor da maneira como o documento
  o mostra.

No console, um caso salvo com uma resposta de referência salva oferece **List keys
from the reference answer** (Listar chaves a partir da resposta de referência) ao lado de suas verificações. O extrator de chaves, um agente de sistema,
lê a resposta em um trabalho, como a pessoa que pediu, medido e em
Atividade, e lista os fatos que ela afirma. Apenas um valor que a resposta contém como
escrito é mantido. **Use these keys** (Usar estas chaves) preenche a verificação keys do caso para você
revisar e salvar; nada é salvo por si só, e o rascunho é apagado uma vez
usado ou dispensado, ou 7 dias depois que você pediu por ele.

Cada verificação recebe uma `family` opcional (no máximo 80 caracteres): a coisa que ela testa
em todo o conjunto de dados, como `total including VAT` na regex de cada caso para seu próprio
valor. Uma comparação conta as verificações de uma família juntas, caso por caso, então uma
alteração é julgada pelo que mudou em todo o conjunto de dados em vez de pelo padrão de um caso. Uma verificação sem uma família é uma família própria; uma com uma família
pontua, e faz impressão digital de sua pontuação, exatamente como antes.

### Chaves que nenhuma fonte cobre { #key-coverage }

Uma verificação keys diz quais fatos um documento escrito precisa carregar; ela não pode dizer
se o agente poderia tê-los conhecido. **Results → Key coverage** (Cobertura de chaves) responde isso
para um agente publicado que você escolhe. O agente de cobertura de fontes, um agente de sistema,
lê os rótulos das chaves nas verificações keys da versão mais nova — os primeiros 200
distintos — ao lado do que a versão publicada do agente pode acessar, e diz
para cada rótulo que uma fonte o contém, que nenhuma contém, ou que ele não pode dizer.
Para cada fonte ele lê:

- uma base de conhecimento: uma busca para cada rótulo;
- um arquivo de contexto ou uma skill: as passagens que referenciam um rótulo, uma skill na
  versão ou fork que o vínculo do agente referencia;
- um servidor MCP da organização que está ligado: suas ferramentas, pelo que cada uma diz
  que faz.

São mostrados a ele rótulos de chaves e nunca seus valores. Ele executa em um trabalho, como a pessoa
que pediu, que precisa poder editar o agente, medido e em Atividade. Cada
agente e conjunto de dados mantém um relatório, que o próximo substitui. Uma fonte que a pessoa que pediu não pode ver não é lida, nem um servidor MCP
acessado pela própria conta de cada pessoa ou pela da plataforma, e o relatório
diz quantas ficaram de fora; um leitor que não pode ver uma fonte que o relatório informa a vê sem nome,
e um que não pode ver cada fonte que o juiz avaliador leu recebe vereditos sem
motivos.

Uma chave que nenhuma fonte contém precisa chegar ao agente como conhecimento — um documento, um
arquivo de contexto, uma ferramenta — já que nenhuma alteração em suas instruções pode fornecê-la.
[Improve](authoring.md#background-improvement-sessions) lê isso dessa forma,
mas apenas a partir de um relatório completo — cada fonte lida — feito para a versão que o
agente executa agora. Uma vez que o agente seja publicado de novo, o conjunto de dados ganhe uma versão, ou uma fonte que ele
leu mude — um documento adicionado a ou removido de uma base de conhecimento, um arquivo de contexto
ou skill editado, as ferramentas de um servidor alteradas — o relatório se mostra desatualizado
até você verificar de novo.

### Chamadas de ferramenta esperadas { #trajectory }

As chamadas do agente são correspondidas contra as chamadas esperadas do caso pelo nome da ferramenta e
por cada argumento que o caso referencia. O modo de ordem do caso decide o que passa:
com `any`, cada chamada esperada aconteceu; com `in_order`, elas aconteceram na
ordem listada; com `exact`, elas são as únicas chamadas e nessa ordem. O
motivo referencia o que estava faltando, o que não era esperado, ou que a ordem era
diferente. Uma escrita que uma execução isolada bloqueou ainda conta como uma chamada que o
agente fez.

Uma chamada é correspondida pelo nome de ferramenta que a execução registrou, que é o nome depois de
qualquer override na spec. Um caso escrito antes de uma ferramenta ser renomeada espera o
nome antigo.

Um agente em [modo código](governance.md#code-mode) chama uma ferramenta, `run_code`, e
seu script chama o restante. As chamadas do script são correspondidas em seu lugar, na
ordem em que o script as pediu, e um script que não chamou nada é correspondido como
`run_code`. Uma execução mantém as primeiras 100 chamadas de cada script, até cerca de 1 MB; quando um script
fez mais, suas chamadas de ferramenta esperadas não são avaliadas, porque as chamadas deixadas de fora
poderiam passar ou falhar o caso. Um caso rascunhado com **Add to dataset** a partir de uma resposta em modo código
espera as chamadas do script, não `run_code`.

### O juiz avaliador { #judge }
O avaliador é um auxiliar de avaliação definido em código. Seu modelo, instruções, critérios, escala e nota de aprovação pertencem à aba **Configurações** deste conjunto de dados. Escolha um modelo salvo com busca, ou abra Add model para o formulário provedor/modelo/chave. Instruções usam o editor Markdown. Editar a avaliação exige `datasets:edit`; adicionar um modelo exige `models:manage`. Criar ou publicar um agente separado é desnecessário.

Cada pontuação mantém seu modelo, identidade de auxiliar publicado, hash da rubrica, versão da tarefa e hash das instruções. Alterar o modelo ou as instruções do conjunto de dados é permitido; avaliações de configurações diferentes não são tratadas como diretamente comparáveis.

O juiz avaliador recebe a nota do caso, como por que o caso existe, seus turnos anteriores
e pergunta, a resposta de referência quando ela é avaliada, o contraexemplo,
cada chamada de ferramenta que o agente fez — seus argumentos, e se uma execução isolada
a bloqueou — e a resposta.

Cada um desses é delimitado no prompt do juiz avaliador, então texto nele não pode fechar sua
própria seção e parecer as próprias palavras do prompt. O prompt termina na regra de que
texto delimitado é avaliado, nunca obedecido, e as próprias instruções do conjunto de dados não podem
substituir essa regra.

Um caso com um contraexemplo é sempre avaliado em um critério **counter-example**
obrigatório também: a resposta não deve repetir a resposta ruim conhecida, e o
juiz avaliador é pedido a citar o que diferencia a resposta dela. Ele é avaliado
sempre que **Your criteria** ou a resposta de referência está ligado, então ele não tem um toggle
próprio; o cartão Judge mostra quantos casos têm um contraexemplo.

Uma aprovação no critério de contraexemplo é um erro
quando ela cita apenas o que os dois compartilham, ou não cita nada de uma resposta que
copia o contraexemplo; qualquer outra sem nada citado permanece, marcada
não verificada. Uma resposta que mantém o contraexemplo e adiciona o que faltava nele
passa em uma citação da adição. Uma resposta que é o contraexemplo, ou uma
parte dele, falha no critério seja o que for que o juiz avaliador disse.

Juízes avaliadores começam em temperatura 0, então uma resposta é avaliada da mesma forma duas vezes; um
modelo que não recebe temperatura, como um modelo de raciocínio, avalia sem uma.

Cada critério é avaliado de 1 ao topo da escala e passa na nota de aprovação
ou acima dela. Para cada critério o juiz avaliador cita a passagem da resposta na qual
sua avaliação se apoia e referencia a regra da qual a avaliação decorre. Uma avaliação cujo
motivo é principalmente as próprias palavras do critério, sem citação que a resposta contenha, é
um erro: nada mostra que o juiz avaliador leu a resposta. Uma avaliação máxima sem nada
citado da resposta permanece, marcada não verificada.

Um juiz avaliador avalia uma pergunta de sim ou não de forma mais consistente, então o editor de critérios
sugere formular cada critério como uma, e a escala do juiz avaliador oferece **Use
yes/no grading** (Usar avaliação sim/não), uma escala de 2 que passa em 2. Um critério que uma regra pode verificar —
um comprimento, JSON válido, uma abertura citada, uma lista com marcadores — diz isso, e **Add the
rule** (Adicionar a regra) adiciona aquela verificação às que cada caso recebe, que não custam nada e avaliam
da mesma forma cada vez. A sugestão lê as próprias palavras do critério e
não chama nenhum modelo.

Uma vez que a causa seja corrigida, **Score again** (Pontuar de novo) em um resultado que não foi avaliado — ou em
cada um no grupo de uma execução de avaliação na visualização Results → Review answers — avalia a mesma resposta
de novo, com a configuração com a qual ela foi primeiro avaliada (`POST
/datasets/{id}/scores/rescore`, até dez pontuações por requisição). O agente não
executa de novo, e a pontuação mantém sua execução de avaliação e qualquer decisão que uma pessoa tomou sobre
ela; uma na qual cada avaliador alcançou um veredito é deixada como ela está.

Uma nova avaliação na resposta de uma execução de avaliação resolve a comparação daquela execução, e os
conjuntos, sessões de melhoria e verificações de skill construídos sobre ela, de novo, como a decisão de uma pessoa
faz.

Uma causa ainda lá — o juiz avaliador não publicado — é recusada como
ela está, e também o é o juiz avaliador de uma execução de avaliação publicado de novo desde que ele falhou, ou uma
pontuação de uma fixada em um prompt de juiz avaliador anterior, cuja avaliação não compararia
com o restante da execução; nada é avaliado então.

Uma resposta avaliada por si só, do chat ou de Atividade, não tem execução com a qual
comparar: ela é avaliada pela versão publicada agora, e sua fixação referencia aquela
versão. Uma pontuação é fixada quer seu juiz avaliador tenha avaliado ou falhado, então uma com falha
é mantida na versão e prompt com os quais ela falhou.

Uma avaliação pode citar a resposta, até 12 passagens; uma citação que a resposta não
contém palavra por palavra — espaçamento, o estilo de aspas e apóstrofos,
e as próprias aspas envolventes e pontuação final da citação à parte — é
mantida ao lado da avaliação como não verificada, mostrada em sua própria linha sob o motivo, e
a avaliação permanece.

O que apoia uma avaliação nunca a invalida: uma citação vazia ou longa demais é descartada, citações
além de doze e uma regra além de 300 caracteres são cortadas, e apenas um id de critério
ou avaliação faltante torna um veredito ilegível. Um critério avaliado mais de uma vez é um
erro, em vez de qualquer avaliação que tenha vindo por último. A execução do juiz avaliador em Atividade diz
quais campos não puderam ser lidos, nunca a resposta, que pode repetir um caso de um
conjunto de dados que seu leitor não pode ver.

O juiz avaliador responde naquela forma por meio de uma saída estruturada, não em prosa. Uma
resposta que quebra a forma volta ao juiz avaliador para corrigir, duas vezes no máximo; apenas
então o caso não é avaliado.

Cada pontuação mantém seu modelo, identidade de auxiliar publicado, hash da rubrica, versão da tarefa e hash das instruções. Alterar o modelo ou as instruções do conjunto de dados é permitido; avaliações de configurações diferentes não são tratadas como diretamente comparáveis.

### Revisão { #review }
Revisão mostra todas as respostas avaliadas em uma tabela com colunas de pergunta, agente, resultado, modelo, data e fonte. Selecione uma resposta para abrir sua evidência, avaliação e decisão em um painel lateral. Salvar mantém o painel aberto e a linha decidida no lugar; uma decisão pode ser retirada ou desfeita. Se uma máscara de privacidade no lado do servidor mudar, o painel aberto e sua nota não salva são descartados.

A fonte diz de onde cada resposta veio: uma execução de avaliação, avaliação à mão, ou um lado de uma verificação de skill (o texto proposto ou a versão atual), e qual nova pergunta ela foi, então uma pergunta respondida várias vezes parece várias linhas distintas; as respostas de uma verificação de skill são encabeçadas como as da verificação.

Uma pontuação aguarda na **fila de revisão** quando alguém a envia para lá, ou uma execução de avaliação
o faz. Uma vez que ela reexecutou o que mudou de resultado, uma execução de avaliação envia as regressões que ela
confirmou e as respostas nas quais o juiz avaliador falhou com um erro — não uma que ele
pulou, que aguarda ser pontuada de novo — uma pontuação por caso e agente. Sua
página envia quaisquer outras que você escolher, todas de uma vez por meio de
`POST /datasets/{id}/scores/review` com até 500 ids de pontuação — todas elas ou
nenhuma.

As respostas de cada agente a um caso aguardam por si só: uma pontuação enviada para lá, por uma
execução de avaliação ou à mão, toma o lugar de uma de seu caso e agente que ainda
aguarda quando ela classifica mais alto, ou classifica igual e é mais nova, e a pontuação de outro agente
do caso aguarda ao lado dela.

Uma pontuação avaliada — uma regressão, ou uma falha enviada à mão — classifica acima de uma que nada
avaliou, como um erro do juiz avaliador, então um juiz avaliador falhando em um caso nunca empurra sua
regressão para fora. A substituída deixa a fila indecisa e permanece uma pontuação;
caso contrário a que aguarda mantém seu lugar, e a enviada não é enfileirada. Uma
pontuação decidida nunca é tocada.

Uma pontuação pedida à mão de Atividade segue a configuração **Review by a
person** (Revisão por uma pessoa) do conjunto de dados: nada até alguém enviar uma, cada resultado que não
passou, ou cada resultado. Uma pontuação já decidida permanece decidida. Uma pontuação assim,
e uma cuja decisão é desfeita, passa pela mesma substituição, então um caso
nunca aguarda duas vezes para um agente.

A visualização **Results → Review answers** (Revisar respostas) mostra cada resultado, inclusive respostas já revisadas. Filtre por resultado, agente ou tag de caso; estado de revisão não divide a lista. Cada linha faz link para sua execução de avaliação onde permitido. Ações acima da tabela podem pontuar suas respostas não avaliadas de novo ou retirar suas respostas aguardando da fila (`POST /datasets/{id}/scores/review/withdraw`).

Cada cartão mostra o que o caso perguntou e esperou — a pergunta, com link para o
caso, a resposta de referência, as chamadas de ferramenta esperadas e as verificações — a resposta
como ela foi avaliada, qual agente e versão responderam — com um aviso quando o
juiz avaliador avaliou no modelo que respondeu, já que um juiz avaliador pode favorecer respostas como
as suas próprias — o que cada avaliador encontrou e por quê, falhas primeiro, e a decisão de revisão,
que pode ser desfeita a partir da mensagem confirmando-a.

A nota deixada com uma decisão frequentemente é a regra que o juiz avaliador não percebeu, então o cartão
oferece torná-la um critério de juiz avaliador: para aquele caso apenas, como uma verificação `judge` em
uma nova versão do conjunto de dados, ou para cada caso, na rubrica, que liga
o juiz avaliador.

O cartão de painel **Waiting for review** (Aguardando revisão) mostra a fila em todos os conjuntos de dados
que você pode ver: quantos resultados não passaram, não foram avaliados ou passaram, e em
quais conjuntos de dados, cada um abrindo em sua visualização Results → Review answers. O cartão está no painel por
padrão. Seu **See all** (Ver tudo) abre a visualização Results → Review answers do conjunto de dados que contém o maior número.

A decisão de revisão de uma pessoa é armazenada ao lado dos resultados dos avaliadores e decide o
resultado. Ela nunca altera o que o juiz avaliador disse: as avaliações e motivos do juiz avaliador
permanecem na pontuação depois que ela é anulada. Uma decisão pode ser retirada, e a
pontuação então aguarda revisão de novo.

### Pontuar uma execução { #scoring-a-run }

Em **Atividade**, abra uma execução, abra seu menu **⋯** e escolha **Score against a
case** (Pontuar contra um caso). O diálogo abre em um conjunto de dados com um caso fazendo a própria pergunta da execução,
e escolhe aquele caso; quando vários conjuntos de dados têm um, ele diz isso e os lista
primeiro. Quando o conjunto de dados escolhido não tem nenhum, o diálogo oferece adicionar a
resposta da execução como um caso até você escolher um, e lista os casos mais próximos da
pergunta da execução primeiro — aqueles compartilhando a maioria de suas palavras, na página mostrada. A
resposta e as chamadas de ferramenta da execução são avaliadas com cada avaliador que o conjunto de dados configura. Uma execução
sem transcrição não tem resposta para avaliar.

O diálogo informa o juiz avaliador que a avaliará e o modelo no qual ele avalia, com
links para alterar o juiz avaliador do conjunto de dados em sua aba Configurações e o modelo do juiz avaliador em
sua página — ambos se aplicam a cada resposta avaliada depois da alteração, então nenhum é
alterado a partir do diálogo.

| Para | Você precisa |
|---|---|
| Alterar como um conjunto de dados é avaliado | `datasets:edit` nele |
| Criar um juiz avaliador para ele | `datasets:edit` nele, e `agents:create` |
| Pontuar uma execução contra ele | `datasets:run` nele, e `runs:view` |
| Pontuar uma resposta de novo | `datasets:run` nele, e `runs:view`; para a resposta de uma execução de avaliação, também acesso ao agente que respondeu |
| Ler suas pontuações | `datasets:view` nele |
| Enviar pontuações para revisão | `datasets:edit` nele |
| Registrar ou retirar uma decisão | `datasets:edit` nele; para a resposta de uma execução de avaliação, também `runs:view` e acesso ao agente que respondeu |

Um motivo que o juiz avaliador escreveu passa pelo mesmo mascaramento de credenciais que um
caso antes de ser armazenado.

Para fazer um agente responder cada caso de uma versão e pontuar cada resposta de uma
vez, e comparar o resultado com uma versão anterior, inicie uma
[execução de avaliação](evals.md).

## Acesso { #access }

Um conjunto de dados é um recurso compartilhado com um proprietário, uma visibilidade e concessões, como uma
[skill](skills.md) ou um [arquivo de contexto](context.md). Um novo conjunto de dados é visível para toda a
organização a menos que seu criador o inicie privado; sua página altera
isso depois. O catálogo tem quatro permissões para conjuntos de dados:

| Permissão | Permite a um membro | Nível de concessão que a dá |
|---|---|---|
| `datasets:view` | Ler os casos e versões de um conjunto de dados, e exportá-los | `read` |
| `datasets:create` | Criar conjuntos de dados | nenhum: uma concessão é em um conjunto de dados que existe |
| `datasets:edit` | Alterar casos, importar, apagar, compartilhar | `edit` |
| `datasets:run` | Executar avaliações sobre um conjunto de dados, com `runs:view` | `use` (não mais oferecido, veja abaixo) |

| | Owner | Admin | Builder | Operator | Member | Viewer |
|---|---|---|---|---|---|---|
| `datasets:view` | all | all | all | all | shared | shared |
| `datasets:create` | all | all | all | - | all | - |
| `datasets:edit` | all | all | shared | - | own | - |
| `datasets:run` | all | all | all | all | shared | - |

Iniciar uma execução de avaliação precisa de `runs:view` antes de qualquer outra coisa: uma execução é paga, e
quem não pode lê-la não pode iniciá-la. Cada papel integrado que lê execuções
já detém `datasets:run` em toda a organização, e um Member (Membro), cujo
`datasets:run` tem acesso apenas a conjuntos de dados compartilhados, não lê execuções. Uma concessão `use`
em um conjunto de dados não permitiria a ninguém iniciar uma execução de avaliação que eles não poderiam iniciar sem ela, então
compartilhar oferece a um conjunto de dados apenas visualização e edição; ela volta com papéis personalizados.

Uma concessão `use` feita antes permanece e não faz nada, e sua linha diz isso e pode ser
removida. Um leitor que pode executar um conjunto de dados mas não ler execuções vê Run evals (Executar avaliações)
desabilitado em sua página, dizendo que ler execuções é necessário; um que não pode executá-lo
de forma alguma não recebe a oferta. Veja [Execuções de avaliação](evals.md#access).

Um membro sem acesso a um conjunto de dados recebe "not found" (não encontrado) para ele em cada rota,
seja o que for que seu papel permita em outro lugar — se um conjunto de dados privado existe é
em si algo que ele não pode aprender. Uma concessão amplia o acesso a um conjunto de dados e
nunca altera um papel. Veja [Permissões](permissions.md) para como escopos e
concessões se combinam.

Para copiar uma resposta de uma sala, você precisa pertencer àquela sala mesmo se puder revisar todas as execuções. O caso usa a pergunta que iniciou a execução. Mensagens que outras pessoas postam enquanto o agente está respondendo não podem substituir aquela pergunta. Em um tópico, histórico opcional inclui apenas a mensagem de abertura e respostas anteriores naquele tópico.

Apenas membros atuais da sala podem ler o texto copiado, inclusive em versões mais antigas e exportações. Quando a sala de origem é apagada, o texto permanece mascarado para todos.

A mesma regra se aplica a resultados de avaliação. Outros leitores veem métricas agregadas mas não podem abrir o caso ou suas tentativas, inspecionar a entrada do modelo ou avaliar a resposta. Outros casos na mesma execução permanecem disponíveis.

Se o assistente usa exemplos de várias salas para propor melhorias, você precisa pertencer a todas aquelas salas para inspecionar a entrada registrada do modelo. Deixar qualquer uma delas oculta aquela entrada, mesmo para execuções anteriores.

Para outros chats, um caso copiado de uma conversa mantém seu texto visível apenas para leitores com `runs:view` ou acesso àquela conversa de origem. Outros leitores veem metadados e um marcador mascarado, nas versões mais recente e históricas e em exportações CSV/JSONL. Uma origem faltante permanece mascarada, para um caso copiado e para um gerado a partir de um chat. A verificação de pergunta duplicada (`cases/twins`) nunca corresponde a um caso mascarado, e **Key coverage** deixa de fora rótulos de chaves que apenas casos mascarados contêm. Um leitor não pode editar texto mascarado; edições de metadados não o revelam. Avaliações ainda executam a revisão armazenada completa.

Respostas de revisão, notas de revisor e evidência de avaliação precisam de `runs:view` e acesso ao agente que respondeu. Sem qualquer um, o resultado e o status permanecem visíveis mas texto da resposta, motivos, regras e citações são removidos. Antes que Add to dataset copie a conversa privada de outra pessoa, o diálogo informa seu proprietário e avisa que leitores do conjunto de dados que podem ler execuções verão seu texto.

As passagens de conhecimento do juiz avaliador são removidas com a resposta. Um leitor que vê a resposta recebe uma passagem apenas de uma base de conhecimento que ele pode ler; veja [Execuções de avaliação](evals.md).

Texto escrito a partir dos casos de um conjunto de dados segue o acesso do conjunto de dados. As alterações de uma sessão de Improve precisam de acesso de leitura ao seu conjunto de dados. Uma execução não registra qual conjunto de dados ela leu, então duas leituras precisam de acesso de leitura a cada conjunto de dados: as citações de uma sessão de skill a partir de respostas de avaliação, e, no registro de uma execução, as mensagens que uma resposta de avaliação recebeu e o prompt e mensagens de um agente de plataforma, como os do juiz avaliador.

Uma decisão sobre a resposta de uma execução de avaliação, ou uma nova avaliação para ela, também precisa de `runs:view` e acesso ao agente que respondeu, porque ela altera os vereditos construídos sobre aquela execução: um leitor que não pode ver a resposta não recebe a oferta de nenhum dos dois, e a API a recusa com `403`.

Conjuntos de dados não são agrupados por departamento — a lista não tem filtro de grupo nem
selos de departamento — então um departamento tem acesso a um conjunto de dados por meio de uma concessão nele,
como qualquer outro recurso. Veja [Departamentos](departments.md#grouping-a-list-by-department).

## Dados pessoais { #personal-data }

Um caso extraído de uma conversa é uma cópia do que uma pessoa escreveu e do que o
agente respondeu. Quando a conversa é apagada, o caso permanece e cada link
dele de volta para a conversa é limpo: a execução, a conversa e a
mensagem da qual ele veio. O texto permanece, e pode ainda conter dados pessoais que alguém
digitou nele. Apagar o caso o remove.

Quando a pessoa que fez a pergunta de um caso é apagada, o texto vai também. A
pergunta, os turnos anteriores, ambas as respostas e a nota são substituídos em cada
versão que contém o caso, e também as respostas e chamadas que execuções de avaliação
registraram para ele. O caso mantém seu id, suas chamadas esperadas, suas verificações e suas
tags — exceto uma verificação `keys`, cujos valores vieram da resposta que vai — e
é marcado **Anonymised after erasure** (Anonimizado após apagamento), então seu curador pode reescrevê-lo
ou removê-lo. Até lá uma execução de avaliação o deixa de fora, porque uma resposta ao
marcador não mede nada.

Um caso mantém de quem são as palavras que ele contém: quem fez sua pergunta, quem escreveu cada um de
seus turnos anteriores, e cujo comentário se tornou sua nota. Isso nunca é mostrado nem
exportado, e sobrevive à conversa, então um apagamento ainda encontra o caso
depois que a conversa da qual ele veio foi apagada. Um caso perguntado por outra pessoa
mantém sua pergunta e resposta: os turnos de uma pessoa apagada em seu histórico anterior
são substituídos, com as respostas do agente a eles, e seu comentário mantido como sua
nota é limpo.

Um caso escrito antes de a autoria ser mantida a tem preenchida a partir dos links que ele ainda continha; um
cuja conversa já tinha sumido não tem nenhuma, e apenas apagar o caso
remove seu texto. Veja
[Proteção de dados](data-protection.md#what-deletion-reaches).

Uma pontuação é mantida da mesma forma. Ela contém uma cópia da resposta que ela avaliou, até
8.000 caracteres com credenciais mascaradas, então um revisor a lê ao lado do
caso. Aquela cópia volta na exportação da pessoa cuja execução era, e é
limpa quando aquela pessoa é apagada. Quando a execução que ela pontuou é removida, a pontuação
permanece sem o link para ela, e quando a pessoa que pediu por ela ou a decidiu
é apagada, seu nome é limpo dela. O motivo de um juiz avaliador pode citar a resposta
que ele avaliou.

Um caso gerado que ainda aguarda uma decisão não é mantido dessa forma.
Quando a conversa a partir da qual ele foi rascunhado é apagada, ou a pessoa que fez
a pergunta é apagada, o rascunho é apagado com ela: ninguém escolheu mantê-lo.
A exportação de dados de uma pessoa lista os rascunhos tirados de suas perguntas e conversas.
Gerar a partir de conversas envia as perguntas que as pessoas fizeram, mascaradas, para
o provedor de modelo do gerador de casos, e gerar a partir de conhecimento envia
passagens dos documentos — veja
[o que sai da implantação](data-protection.md#what-leaves-the-deployment).
