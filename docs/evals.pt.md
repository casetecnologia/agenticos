---
source_sha: "1379d88b4376"
title: "Execuções de avaliação"
description: "Uma execução de avaliação faz um agente responder a todos os casos de um conjunto de dados com uma versão do agente ou seu rascunho, pontua cada resposta e compara o resultado com uma linha de base."
---

# Execuções de avaliação { #eval-runs }

Uma **execução de avaliação (eval run)** faz um agente responder a todos os casos de uma versão de um [conjunto de dados (dataset)](datasets.md), pontua cada resposta do modo que a [pontuação](datasets.md#scoring) do conjunto de dados determina e guarda o que aconteceu. Ela responde à pergunta que uma pessoa editando um agente realmente tem: esta alteração tornou o agente melhor, pior ou nem uma coisa nem outra — e quanto custou.

Uma execução (run) é feita de quatro escolhas: o **agente** e o que dele é executado (uma versão publicada ou o rascunho como está), a **versão do conjunto de dados**, o **ambiente** cujas conexões de teste os casos usam e, opcionalmente, **vários modelos** lado a lado. Ela também pode executar uma **linha de base** — uma versão anterior — na mesma execução, para que as duas encontrem o mesmo provedor no mesmo dia.

## No console { #in-the-console }

A aba **Evals** de um agente mostra um gráfico compacto da taxa de aprovação acima do seu histórico de execuções quando há resultados medidos disponíveis. O gráfico permanece visível. Cada linha informa as versões comparadas, o status, o veredito, o modelo, a taxa de aprovação e a contagem de casos aprovados/total. O gráfico mostra a taxa de aprovação execução por execução, a mais antiga à esquerda, uma linha por conjunto de dados, cada uma com seu próprio tracejado. Um ponto é vermelho onde a execução quebrou casos, verde onde os corrigiu, âmbar onde fez as duas coisas e apenas contornado, sem preenchimento, para um rascunho; passar o mouse sobre ele diz o que foi executado, contra o quê e quando, e clicar nele abre a execução.

Menos de três execuções medidas ainda não são uma tendência: o lugar do gráfico as lista, cada uma com sua taxa de aprovação e um link para ela, e diz quantas execuções há até agora.

O eixo usa horários quando o histórico cabe em um dia, inclusive um dia passado. Ao longo dos dias, mostra datas para execuções mais antigas e horários para hoje, imprimindo cada rótulo repetido uma vez. A dica de ferramenta mantém a data e o horário completos de início. Passadas 10 execuções, um toggle acima do gráfico mostra as últimas 10, as últimas 30 ou todas as execuções; ele abre nas últimas 10, e a escolha permanece no endereço da página, de modo que Voltar e um link a mantêm.

A tabela lista as execuções da mais nova para a mais antiga, cada uma referenciando o que foi testado contra o quê, seu veredito (Breaks 2, Worse overall · 4 broke, First result, Pending) e a taxa de aprovação de cada modelo, com a taxa das primeiras respostas ao passar o mouse.

**Run evals** abre a caixa de diálogo de início na resposta óbvia: o rascunho contra a versão em uso quando o rascunho difere dela, a versão em uso sozinha quando não difere, e o rascunho sozinho para um agente que ninguém publicou. O conjunto de dados no qual o agente foi medido por último — ou o único que existe — já está escolhido; o ambiente, as gravações e as reexecuções ficam em **Advanced**. O custo é recalculado à medida que os campos são definidos e diz o que avalia as respostas e o que os orçamentos do agente e da organização mantêm depois dele; a execução só começa a partir do botão que referencia o valor. **Draft differs from agent vN** na página do agente — vN é a versão publicada mais recente, e quando as proteções de produção o mantêm em uma mais antiga um segundo selo diz qual, como "production on v1 (waiting for evals)" — traz um botão **Testar rascunho** que abre a mesma caixa de diálogo. A caixa de diálogo de publicação diz o que a última execução do rascunho encontrou — uma [verificação das sugestões do assistente](authoring.md#check-with-evals) conta depois que elas são aceitas — ou que ele não foi testado desde a última alteração, ou que o teste que teve está desatualizado, sem segurar a publicação.

A página de uma execução abre no seu veredito em algumas frases — os casos que o candidato quebra ou corrige em todas as tentativas, um citado com quantas tentativas o repetiram, se ele é melhor ou pior no geral quando as alterações confirmadas podem dizer, e a taxa de aprovação antes e depois — com o que fazer a seguir: ver o que mudou entre as duas versões (Histórico abre nessa comparação, contra a especificação (spec) que a execução testou, e não o rascunho como está agora), mostrar os casos que quebraram, voltar para Build ou publicar o rascunho.

Publicar é a ação principal somente quando nenhuma regressão foi confirmada e nenhum dos casos do candidato ficou sem resposta ou sem avaliação, e uma execução de um rascunho que mudou desde então oferece **Test again** em vez disso. Enquanto a execução responde, ela diz quantas primeiras respostas já entraram e a comparação espera pelos dois lados. Respostas que o juiz avaliador não conseguiu avaliar dizem por quê e contam nem como aprovadas nem como reprovadas, e **Grade again** no cabeçalho as avalia de novo sem perguntar ao agente, para quem pode executar o conjunto de dados e ler as respostas da execução.

Abaixo do veredito estão os lados um ao lado do outro, como os dois se comparam e os casos — cada linha com um ponto de aprovação ou reprovação por lado, filtrados por resultado ou etiqueta, cada um abrindo para o que o caso espera e as respostas, chamadas e razões do pontuador de cada lado. Escolher uma etiqueta lê os lados, as alterações e os casos sob ela; o veredito permanece sobre todos os casos.

Uma vez que suas reexecuções entram, uma execução envia à [fila de revisão](datasets.md#review) do conjunto de dados o que ela pode sustentar — cada regressão que confirmou e cada resposta que seu juiz avaliador não conseguiu avaliar, uma por caso e agente — e diz quantas (`routed_to_review`). Uma [verificação da proposta do assistente](authoring.md#check-with-evals) não envia nada por si só, já que nada foi aceito.

Um juiz avaliador que foi pulado não envia nada: suas respostas esperam na página da execução por **Grade again**. Quando o envio é recusado, a execução ainda se completa e sua página diz por quê (`routing_error`). **Send failed to review** envia o restante das respostas reprovadas de um lado, para quem pode editar o conjunto de dados, e um caso cuja nota uma pessoa anulou é marcado como corrigido.

De qualquer modo, uma resposta toma o lugar de uma mais antiga do seu caso e agente ainda esperando, que deixa a fila sem decisão — uma execução diz quantas como `routed_replacing` — e uma resposta mais antiga do que a que espera não é enviada. A resposta de outro agente ao caso espera ao lado dela.

A visualização **Results → Test runs** de um conjunto de dados lista todos os agentes medidos nele com uma tendência e uma tabela de execuções compartilhadas. **Run evals** abre a caixa de diálogo de início no conjunto de dados, perguntando qual agente testar. Execuções cujas respostas todas falharam com o mesmo erro de configuração mostram **Could not run** em vez de uma taxa de aprovação e são excluídas da tendência de qualidade.

O cartão **Eval runs** do painel lista as execuções mais recentes da organização com seu agente e veredito. Os casos de uma avaliação e a avaliação do juiz avaliador ficam fora de todos os outros números do painel. [Atividade](console.md#activity) os lista com todas as outras execuções, rotulados **Eval** e **Grader**, e seu filtro **Source** restringe a eles. A lista de Atividade mostra o que foi perguntado a cada execução — seu primeiro turno de usuário, ou a pergunta do caso de avaliação, e para a execução do juiz avaliador o que ele avaliou — de modo que uma execução pode ser encontrada de novo para se tornar um caso. Um caso de avaliação ali abre sua execução de avaliação naquele caso, e **See what the model saw** de um caso abre o que seu modelo recebeu.

O **See all** do cartão abre **Eval runs**, em `/evals`: todas as execuções de avaliação que você pode ver, entre agentes, da mais nova para a mais antiga, uma página por vez. Sem nenhuma ainda, ele diz o que é uma avaliação e onde iniciar uma.

## Iniciando uma execução { #starting-a-run }

Iniciar são duas chamadas, para que nada seja gasto antes que alguém tenha visto quanto custará.

```text
POST /api/v1/agents/{agent_id}/eval-runs/estimate   the estimate, nothing written
POST /api/v1/agents/{agent_id}/eval-runs            the same body; starts the run
```

O corpo referencia o conjunto de dados (`dataset_id`, `dataset_version`), o candidato (`candidate: "version"` com uma `version` opcional, ou `candidate: "draft"`), o `environment_id`, os `model_profile_ids` a comparar e `paired_baseline`. A estimativa é o custo médio do agente por execução em cada modelo, ao longo de suas execuções concluídas recentes, vezes o número de casos, mais uma chamada ao juiz avaliador por caso quando um juiz avaliador pontua o conjunto de dados.

A estimativa inclui a avaliação baseada em modelo sempre que o conjunto de dados a exige, precificada no modelo selecionado em Avaliação. Nenhum toggle da organização desativa esse pontuador.

Um agente sem histórico em um modelo é estimado como requisições típicas — `EVAL_FALLBACK_INPUT_TOKENS` de entrada, `EVAL_FALLBACK_OUTPUT_TOKENS` de saída cada — ao preço do próprio modelo, ou a `EVAL_FALLBACK_CASE_COST_USD` para um modelo que nada precifica, e a estimativa diz que é um chute aproximado (`basis: "fallback"`). Uma resposta é uma requisição, ou `1 + EVAL_FALLBACK_TOOL_ROUNDS` quando o agente tem uma ferramenta: cada chamada de ferramenta é respondida em outra requisição.

Um juiz avaliador sem histórico é precificado como uma requisição que também lê a resposta que ele avalia, no modelo que sua spec publicada referencia; a estimativa avisa quando esse é o modelo sendo testado, e a página de uma execução quando foi. O custo da linha de base faz parte do total, a menos que uma linha de base correspondente recente seja reutilizada, caso em que suas primeiras respostas custam nada e a estimativa informa a execução de onde elas vêm.

### O orçamento que ela deixa { #the-budget-it-leaves }

Uma avaliação gasta dos orçamentos mensais existentes do agente e da organização. `total_usd` são as primeiras respostas e sua avaliação, e `expected_usd` o que a execução mais provavelmente custa: isso, e metade de `rerun_ceiling_usd` para uma execução comparada com uma linha de base, porque uma execução comparada geralmente pergunta de novo cerca de metade dos casos que pode perguntar. Uma execução de estabilidade pergunta todos os casos de novo, e uma execução sem nada com que comparar não pergunta nenhum. A caixa de diálogo de início mostra `expected_usd`, com o máximo que a execução pode custar abaixo dele, e a página de uma execução o que ela gastou contra ambos.

A estimativa relata os valores restantes dos orçamentos após a exposição total como `agent_after_usd` e `org_after_usd`. Iniciar recusa com `402` quando a primeira passagem mais `rerun_ceiling_usd` excede qualquer um dos orçamentos. O teto inclui todos os casos virando, todas as tentativas de confirmação, o juiz avaliador e as reexecuções da linha de base, inclusive uma linha de base reutilizada. O gasto real pode diferir desta estimativa. Cada requisição ao modelo ainda observa os orçamentos mensais; esgotar um encerra a avaliação como `budget_exceeded`.

Um início pode trazer o `at_most_usd` da estimativa — suas primeiras respostas, o juiz avaliador e todas as reexecuções — de volta como `quoted_usd`, e o `dataset_version` da estimativa com ele. Iniciar então recusa com `409` uma vez que a execução poderia custar mais do que aquela cotação. A caixa de diálogo de início do console e o Architect sempre passam ambos, e o cartão de aprovação do Architect mostra aquele preço. Isso compara estimativas, não um teto rígido sobre a fatura eventual do provedor. Verificações de atualização de skill (habilidade), rascunhos de conhecimento e as proteções de uma trava de promoção tomam um `quoted_usd` do mesmo modo, e `GET .../gate/estimate` precifica as proteções que uma execução de trava iniciaria.

A execução mantém aquele preço e congela um preço de resposta por lado, inclusive as possíveis reexecuções de uma linha de base reutilizada, mais a estimativa de avaliação. Em uma verificação de conhecimento que busca em um rascunho, o preço de resposta do candidato inclui sua parcela daquelas buscas. Sob a trava de reivindicação da organização, cada admissão soma o gasto concluído, as reservas para respostas já em andamento e a próxima resposta com avaliação. Uma resposta em andamento reserva o preço do seu lado ou seu gasto real registrado, o que for maior, mais a avaliação.

O juiz avaliador é ligado à sua tentativa antes da sua primeira chamada ao modelo. Seu custo registrado eleva a reserva de avaliação acima da estimativa quando necessário, e permanece parte do custo da execução mesmo quando a pontuação falha antes que uma nota seja salva. Se a retenção de execuções excluir o registro de custo do juiz avaliador, o total restante é marcado como parcial.

Isso permite tentativas concorrentes somente enquanto suas reservas combinadas cabem. Antes da avaliação paga, a mesma trava e reservas cobrem juntos critérios de rubrica, de referência e de juiz avaliador no nível do caso. Reexecuções de confirmação precisam caber como um todo. Uma suíte usa seu teto do mesmo modo, e um estágio de verificação de skill usa o que o estágio anterior deixou do máximo aceito do agente.

Execuções cotadas mais antigas com preços por lado desconhecidos falham antes de mais trabalho pago e pedem uma nova avaliação com uma estimativa fresca. Sua estimativa agregada nunca é usada para inventar preços exatos por lado. Execuções mais antigas sem cotação mantêm seu comportamento.

Uma execução parada no seu preço termina `budget_exceeded`, mantém suas respostas e notas, e referencia o preço aceito no seu erro e notificação. Respostas e avaliações já admitidas podem custar mais do que o estimado e terminar acima da cotação. Isso limita a admissão de tentativas, não cada requisição ao provedor: um agente pode fazer várias requisições de modelo/ferramenta dentro de uma resposta. Um teto rígido por requisição ao provedor não está implementado aqui.

Um rascunho de conhecimento enfileirado mantém sua cotação. Seu worker verifica a estimativa de novo antes do trabalho de recuperação (busca) ou de modelo, e recusa um preço maior ou desconhecido. Clientes e trabalhos existentes sem cotação mantêm seu comportamento anterior.

O teto de gasto estimado de uma suíte também inclui reexecuções de confirmação e ambos os lados quando emparelhados. Sua primeira estimativa de publicação inclui a versão existente como linha de base da próxima publicação mesmo quando só existe uma versão. A execução mantém o teto como seu preço e é mantida nele enquanto executa, como uma execução cotada é. Um teto percentual de custo por aprovação ou de latência é excedido por qualquer aumento positivo a partir de uma linha de base zero.

### O que é recusado { #what-is-refused }

Uma execução que não poderia dizer nada a ninguém é recusada antes de ser estimada:

- uma versão de conjunto de dados sem casos;
- pontuação sem nenhum pontuador obrigatório aplicável a qualquer caso: adicione uma verificação, uma chamada de ferramenta esperada ou critérios de avaliação;
- um agente que nunca foi publicado, pedido por uma versão — execute seu rascunho em vez disso;
- uma linha de base para uma primeira versão, que não tem nada antes dela.

Uma versão onde só alguns casos não têm nada para avaliá-los ainda é executada, e a estimativa os conta primeiro (`ungraded_cases`): a caixa de diálogo de início, uma verificação de sugestões e a caixa de diálogo de uma suíte dizem "1 case has nothing to grade it. The result will be inconclusive."

Um ambiente desconhecido retorna 404. Criações ou renomeações concorrentes de suíte com o mesmo nome retornam 409 em vez de um erro de servidor. Um conjunto de dados que você pode ver, mas não pode editar nem executar, retorna 403 referenciando a permissão que falta; um conjunto de dados inacessível permanece 404 sem detalhes de permissão. Testes de rascunho inválidos explicam que o rascunho não pode ser avaliado e mantêm os problemas de campo ao lado daquela mensagem.

### Verificando sugestões { #checking-suggestions }

**Ela aprende somente com casos de treinamento.** Ao lado de execuções de chat avaliadas, o assistente lê respostas de treinamento reprovadas, regressões confirmadas, raciocínio do juiz avaliador e notas de Revisão de [conjuntos de dados](datasets.md) acessíveis. Ele recebe taxas de aprovação de treinamento por etiqueta e critério do juiz avaliador, mais contagens de corrigidos e quebrados. Perguntas, respostas e notas de holdout (conjunto reservado) nunca entram no seu prompt. Execuções do juiz avaliador e as próprias execuções do assistente permanecem excluídas.

Cada caso tem uma atribuição fixa de treinamento ou holdout, preservada entre versões do conjunto de dados. As configurações do conjunto de dados escolhem a parcela de holdout somente para casos futuros (50% por padrão); as próprias perguntas de teste de uma skill são todas de holdout, e sua parcela não pode ser reduzida. Verificações de sugestões medem somente casos de holdout; uma sessão de melhoria divide as perguntas de novo para cada uma de suas tentativas, pela parcela que o conjunto de dados tinha quando a sessão começou, e mede cada tentativa na sua própria parte de holdout. Ambas exigem pelo menos cinco perguntas de holdout avaliáveis.

Cópias de perguntas de treinamento ou de evidência de origem são excluídas usando entrada normalizada e identidade da execução de origem, inclusive casos inseridos à mão e gerados. Abaixo do mínimo, uma sessão para com `no_data`, ou recusa o passo que testaria poucas demais, e diz quantas perguntas adicionar. A execução rotula ambas as partes e as cópias excluídas. Suítes comuns e travas de promoção ainda contam todos os casos.

Uma sessão de melhoria fixa sua versão do conjunto de dados, sua parcela de holdout e identidades de evidência de chat. Uma tentativa posterior aprende com os resultados de treinamento da sua própria divisão, de modo que uma pergunta que uma tentativa manteve no holdout pode ajudar a escrever a próxima; novos chats, novos casos de conjunto de dados e uma parcela de holdout alterada não podem mudar o que a sessão mede. Tentativas medidas em perguntas diferentes são comparadas pelo que cada uma mudou contra sua própria linha de base, não pelas suas taxas de aprovação.

Uma tentativa posterior aprende com as respostas que o próprio agente deu — as do seu rascunho, da linha de base da última verificação — nunca de uma versão proposta de uma tentativa anterior, que o rascunho não contém. De cada tentativa anterior ela lê o veredito e somente quantas perguntas de holdout ela corrigiu e quebrou, nunca o que a tentativa mudou: cada tentativa mantém suas próprias perguntas no holdout, sorteadas de novo, de modo que uma alteração anterior pode ter sido escrita a partir de perguntas nas quais esta tentativa é medida.

Os critérios que uma tentativa anterior moveu são contados somente nas perguntas de treinamento desta tentativa; onde sua verificação não avaliou nenhuma delas, o auxiliar é informado disso em vez de ver zeros. No máximo seis tentativas medidas recentes são lidas.

Uma decisão humana e **Undo** invalidam comparações de execuções dependentes e recalculam os resultados armazenados da suíte na mesma transação. A execução, a suíte, a proteção do ambiente e a caixa de diálogo de promoção mostram o veredito corrigido e quem o revisou. Entradas de auditoria registram status e contagens anteriores e novos; um veredito de suíte alterado envia uma nova notificação. Nomes de revisores são resolvidos a partir do vínculo atual com a organização, e não copiados para resultados retidos.

Uma aprovação obtida por revisão permite uma promoção explícita. Ela nunca promove nem move um ambiente seguinte automaticamente, inclusive durante a reconciliação periódica. A linha do ambiente mostra o resultado real da proteção reprovado ou corrigido e liga para sua verificação. Um resultado anterior em perguntas, avaliação, limiares ou uma linha de base de serviço diferentes permanece visível como **Out of date**, com seu link de execução, em vez de se tornar **Not checked**.

## Com qual identidade cada caso é executado { #what-each-case-runs-as }

Cada caso é uma execução comum de agente com a superfície `eval`. Ele é verificado contra os orçamentos antes de cada requisição ao modelo e seu custo é registrado. Ele fica fora dos números de uso do painel, que contam somente produção e relatam o custo do tráfego de avaliação ao lado dele (`cost.eval_usd`), e o histórico de execuções o deixa fora quando solicitado (`?exclude_surface=eval`). Sua leitura de execução única referencia a execução de avaliação e o caso que ele respondeu (`eval_case`), para um leitor que pode ver o conjunto de dados. Ele é executado como a pessoa que iniciou a avaliação, com seu papel atual, e não lê nem escreve sua memória pessoal.

Aquele papel é lido de novo antes de cada caso. Quando quem iniciou saiu da organização, perdeu acesso ao agente ou ao conjunto de dados, ou teve sua chave revogada, a execução falha antes de responder a outro caso.

Um agente com uma [verificação de conclusão](reference/capabilities.md#completion-check) é verificado também nas suas avaliações, de modo que a execução de um caso carrega as mesmas rodadas de revisão e pode ser registrada como parcial.

Cada caso é executado **isolado**, como [Ambientes](environments.md#in-an-eval) descreve: uma ferramenta com uma conexão de teste no ambiente da execução é executada contra ela, uma leitura dos próprios dados desta implantação é executada na conexão normal, e qualquer coisa que escreve, ou lê de fora da implantação, não é executada — a chamada e seus argumentos são mantidos como uma chamada pretendida, que o pontuador de trajetória ainda julga.

Isso inclui a web. **Uma avaliação de um agente que busca páginas, pesquisa na web ou delega ao agente de outro sistema não faz nada disso ao vivo**: ao modelo é dito que a ferramenta não está disponível em uma execução isolada e ele responde sem ela. Um caso respondido a partir da sua gravação, abaixo, ainda recebe o que a execução original buscou. O juiz avaliador não é afetado: ele lê somente as bases de conhecimento, arquivos de contexto e skills que a plataforma lhe entrega, todos os quais permanecem dentro.

Cada tentativa isolada usa um workspace (espaço de trabalho) descartável com escopo para sua própria execução, mesmo quando o agente normalmente compartilha arquivos por conversa, usuário ou agente. Ele não precisa de conversa de chat e não pode reutilizar aqueles arquivos persistentes. O workspace é liberado quando a execução termina.

Um caso extraído de uma conversa pode ser respondido **a partir da gravação** da execução de onde ele veio (`from_recordings`): uma chamada que corresponde à gravação recebe o resultado gravado, e uma que não corresponde é retida e marcada como divergente. Um caso sem uma gravação utilizável é executado isolado sem uma. O script de um agente em modo de código é executado de novo, e cada chamada que ele faz é respondida a partir da gravação; o caso lista aquelas chamadas sob o script.

### Um rascunho nunca é contado como uma versão { #a-draft-is-never-counted-as-a-version }

Um rascunho é executado pelo mesmo caminho, com duas diferenças. Ele é validado primeiro contra o próprio acesso de quem inicia — tudo que uma publicação verificaria — porque um rascunho nunca foi validado quando foi salvo. E suas execuções são atribuídas a nenhuma versão: elas não aparecem no uso de uma versão, e os números de uma versão nunca incluem respostas que seu rascunho deu.

O rascunho é copiado quando a execução começa, de modo que cada caso responde ao mesmo conteúdo mesmo se alguém continuar editando.

## Executando e cancelando { #running-and-cancelling }

Uma execução é executada em segundo plano, como um trabalho próprio no worker, de modo que ela sobrevive à reinicialização da API. Os casos são executados alguns por vez: no máximo `EVAL_RUN_CONCURRENCY` por execução, e no máximo `EVAL_ORG_CONCURRENCY` entre todas as execuções de avaliação de uma organização, de modo que um conjunto de dados de 500 casos não pode tomar todas as requisições que um provedor permite à organização.

Cancelar (`POST /api/v1/eval-runs/{id}/cancel`, por quem a iniciou ou qualquer pessoa que pode editar o agente) para o que não começou: casos já em execução terminam e são mantidos, e nenhum outro caso começa. Cancelar o trabalho de uma execução em **Admin** → **Sistema** → **Tarefas em segundo plano** antes que um worker o pegue cancela a execução do mesmo modo, em segundos.

Uma execução que seu worker não consegue terminar — o banco de dados perdido no meio da execução, digamos — termina `failed` de uma vez, como uma execução de agente faz: seus casos em execução falham, o restante é pulado, e sua página diz que ela parou em um erro e deve ser executada de novo. Ela não é retomada. Uma execução cujo trabalho ficou sem tempo, ou cujo worker desligou sob ela, termina `failed` de uma vez do mesmo modo.

Um worker também pode morrer sem uma palavra. O worker de uma execução em andamento diz que está vivo a cada `EVAL_HEARTBEAT_SECONDS`; um que não disse, e cujos casos não avançaram, por `EVAL_ABANDONED_AFTER_MINUTES` é falhado por uma varredura que o worker executa a cada minuto, que também libera seus lugares. Um worker cujos heartbeats falham por tanto tempo — em um host carregado demais para ter acesso a seu banco de dados — é falhado do mesmo modo enquanto ainda trabalha, e sua execução precisa ser iniciada de novo.

Uma execução enfileirada ainda não tem worker para dizer que está viva. Ela pode esperar por um worker livre, ou atrás de um tipo de trabalho pausado, enquanto seu trabalho estiver enfileirado; a varredura a falha uma vez que nenhum trabalho resta para executá-la. Um caso que um worker morto deixou em execução sob uma execução que já terminou é falhado após os mesmos `EVAL_ABANDONED_AFTER_MINUTES`. Um caso em execução conta contra `EVAL_ORG_CONCURRENCY` até terminar, também depois que sua execução foi cancelada.

Enquanto uma execução está enfileirada ou em andamento, o ambiente que ela referencia e o perfil de modelo no qual qualquer um dos seus lados é executado não podem ser removidos: seus casos restantes responderiam contra as conexões de produção, ou em outro modelo do que os casos antes deles.

## Resultados { #results }

O resultado começa pelo desfecho e pelas respostas a revisar. Uma comparação mostra o número de respostas aprovadas antes e depois. Abra uma pergunta para ler sua resposta e avaliação. **How this was tested** mantém resultados por família de critérios, custo e mecânica da execução sob demanda; abrir aqueles detalhes mantém as respostas visíveis. O filtro de desfecho e a pergunta selecionada permanecem na URL.

Cada tentativa mantém a resposta, as chamadas que fez — cada uma marcada executada, bloqueada, repetida ou divergente — o veredito e a razão de cada pontuador, seu custo, seus tokens e sua latência. A resposta e as chamadas são copiadas para o resultado, porque a execução de um caso não tem conversa na qual manter uma transcrição.

Cada braço da execução é resumido em dois eixos, e por etiqueta:

| Eixo | Mede |
|---|---|
| Qualidade | Taxa de aprovação sobre os casos decididos, cada um como a maioria de suas tentativas saiu; a taxa das primeiras respostas ao lado dela; quantos ficaram indecisos, e por quê; **Criteria passed** (`partial_credit`), a parcela média dos critérios de cada caso que sua primeira resposta aprovou — seis de sete conta 6/7 onde a taxa de aprovação conta o caso reprovado — com `criteria_passed` e `criteria_graded` |
| Eficiência | Custo por caso aprovado, tokens por caso e latência em p50 e p95 |

Cada tentativa sai de uma de quatro maneiras (`state` na tentativa):

- **passed** ou **failed** na sua nota;
- **failed** também quando a execução do agente falhou — uma ferramenta que levantou exceção, seu limite de passos, um laço, uma barreira de proteção (guardrail), uma requisição que o provedor recusou — o que reprova uma suíte de imediato, mesmo quando as reexecuções do caso aprovam;
- **incomplete** quando o provedor falhou após suas tentativas (um erro 5xx, 408 ou 429, ou nenhuma resposta), um pontuador levantou exceção, a execução foi cancelada, ficou sem orçamento ou alcançou o preço pelo qual foi iniciada, ou suas tentativas empataram;
- **ungraded** quando nenhum pontuador obrigatório se aplica à resposta.

Nenhuma das duas últimas é jamais uma aprovação; o resumo as conta à parte (`incomplete`, `ungraded`).

O cabeçalho de uma execução diz "Pass rate 67% · 1 of 3 cases undecided" e chama o resultado de inconclusivo até que cada caso seja decidido. Um provedor que rejeita as credenciais é nomeado como tal, e um lado cujas respostas todas falharam com um erro diz isso em vez de um veredito. Um caso no qual o agente travou onde a linha de base aprovou é uma regressão como qualquer outra, mostrada com seu erro.

Uma resposta na qual o juiz avaliador falhou ou que ele pulou é **não avaliada**: a execução lista aquelas notas como `ungraded_score_ids`, e avaliá-las de novo (`POST /api/v1/datasets/{id}/scores/rescore`) lê a resposta mantida na tentativa em vez de perguntar ao agente. O veredito de uma pessoa na [fila de revisão](datasets.md#review) substitui o desfecho dos pontuadores para aquele caso, e os números da execução o seguem, como seguem uma nova nota.

Um juiz avaliador que busca — [Knowledge search](concepts.md#system-agent-spec) na sua aba Toolbox — verifica os fatos de uma resposta contra as bases de conhecimento do agente que a deu, e cada uma de suas notas lista o que ele encontrou ali, o documento e o início da passagem, sob sua razão. Até que suas execuções lhe deem um histórico, a estimativa precifica cada avaliação pelos passos do juiz avaliador. Um juiz avaliador começa em temperatura 0, de modo que a mesma resposta é avaliada do mesmo modo duas vezes, e sua página avisa quando isso é elevado.

Uma passagem que ele encontrou é mostrada somente a um leitor que pode ver a resposta e ler a base de conhecimento de onde ela veio, e credenciais nela são ocultadas antes de ela ser mantida. Uma passagem que não referencia sua base de conhecimento é mostrada a ninguém, já que pode ter vindo da base de conhecimento pessoal de alguém.

Uma execução terminada mantém o veredito, as contagens e as taxas de aprovação do seu primeiro candidato como `outcome`, de modo que uma listagem os lê sem comparar cada execução de novo. Ela é comparada de novo quando uma pessoa decidiu uma das notas sobre as quais ela se apoia desde então, ou uma foi avaliada de novo.

```text
GET /api/v1/agents/{agent_id}/eval-runs      an agent's runs, newest first; ?draft=current
GET /api/v1/datasets/{dataset_id}/eval-runs  a dataset's runs over the agents the reader may see
GET /api/v1/eval-runs/{id}                   one run, with each arm's summary and its outcome
GET /api/v1/eval-runs/{id}/cases             cases, what each expects, and every attempt;
                                             ?outcome=, ?tag=, ?arm_id=, ?case_id=
GET /api/v1/eval-runs/{id}/comparison        a candidate arm against its baseline
GET /api/v1/eval-runs/{id}/arms/{arm}/spec   the spec one side ran; needs agents:edit
```

`?draft=current` mantém as execuções que testaram o rascunho como ele está agora — a mesma spec, qualquer que seja a ordem em que suas chaves foram armazenadas, uma verificação de sugestões desde então aceitas entre elas — que é o que a caixa de diálogo de publicação lê. `?draft=earlier` mantém as execuções que testaram outro rascunho desde que a versão mais recente foi publicada — uma verificação somente depois que uma de suas sugestões foi aceita: o teste do qual o rascunho se afastou. Uma verificação medida contra o próprio rascunho não conta em nenhuma.

Um critério de juiz avaliador pode se aplicar a todos os casos ou somente a casos que carregam qualquer uma de suas etiquetas selecionadas. Em **Avaliação**, escolha as etiquetas e verifique a contagem de cobertura; um caso com várias etiquetas correspondentes é contado uma vez. Critérios sem correspondência são omitidos por completo, de modo que não podem reprovar nem deixar aquele caso indeciso. Notas de Revisão podem se tornar critérios para uma etiqueta de caso selecionada. Alterar um escopo altera a impressão digital da pontuação; suítes protegidas a adotam somente após um movimento autorizado do pino.

## Comparando com uma linha de base { #comparing-with-a-baseline }

`criterion_change` é o número líquido de correções de critérios confirmadas, dividido por cada nota de critério emparelhada. Ele é calculado antes de limitar o detalhe da resposta. Quando perguntas inteiras não mudam e várias tentativas melhoram somente critérios, Improve prefere a maior alteração de critério normalizada; empates exatos mantêm a tentativa anterior. Comparações inválidas não agregam nem retornam movimento de critério. Linhas de base incomparáveis não disparam reexecuções de confirmação pagas.

Nomes de critérios, notas por critério e atribuições de skill exigem `runs:view`, acesso ao conjunto de dados fixado da sessão e acesso a cada skill nomeada. Detalhes de verificação de skill exigem todos os conjuntos de dados contribuintes. Fontes ocultas ou ausentes ocultam esses detalhes sem alterar resultados armazenados. Notificações de resultado verificam o acesso atual do destinatário antes de incluir detalhes de critério. Notificações armazenadas que carregam critério verificam novamente aquelas fontes sempre que a caixa de entrada é lida e antes da entrega atrasada; proveniência ausente ou acesso revogado oculta a notificação.

Fontes de skill armazenadas usam IDs estáveis: renomear uma skill preserva sua identidade, enquanto excluí-la e reutilizar seu nome nunca restaura o acesso a evidências antigas. Detalhes de critério de sessão com uma skill nomeada, mas sem ID de skill original, também são ocultados. O nome de skill exibido opcional nunca concede acesso: o ID original ainda é verificado quando seu rótulo está ausente.

Leituras interativas de comparação permitem até 30 requisições por pessoa e 60 por organização por minuto, com uma comparação executando por organização por vez. Requisições do console e da API compartilham esses limites. Requisições excedentes ou sobrepostas retornam HTTP 429 com `Retry-After`; clientes devem esperar antes de tentar de novo. Um Redis compartilhado coordena workers, com um piso local por worker durante uma indisponibilidade. Atualizações manuais de veredito para notas apoiadas em avaliação usam o mesmo orçamento e reivindicação, após autorização do conjunto de dados e antes de alterar a nota ou resultados em cache.

Ler uma execução a compara de novo somente quando uma pessoa decidiu uma de suas notas desde que seu veredito foi mantido, e aquela comparação toma a mesma reivindicação e orçamento. Enquanto a reivindicação está tomada, uma lista de execuções e a nota do Builder sobre se uma alteração de modelo pode ser aceita mostram o veredito de cada execução como ele foi mantido, e ler a execução por si só retorna 429. Aceitar a alteração ainda compara. Uma verificação em uma suíte de avaliação mantém o veredito da suíte com o da própria execução, de modo que lê-la de novo não compara nada.

Leitores precisam de `runs:view` antes de reivindicar concorrência ou gastar cota. Comparações ativas renovam suas reivindicações; a expiração de 120 segundos recupera detentores que travaram. Uma renovação do Redis que falha registra a falha e mantém o piso por worker.

Recusas por ocupação não consomem as cotas de leitura por minuto. O console pausa a consulta até que `Retry-After` expire.

Uma comparação corresponde os dois lados caso a caso pelo id estável do caso, e relata cada caso como uma **regressão** (aprovava, agora reprova), **corrigido** (reprovava, agora aprova), inalterado ou incompleto. Casos que somente um lado respondeu são contados como não comparados. Também o é um caso cuja entrada, histórico, resposta de referência, contraexemplo, chamadas esperadas ou verificações mudaram entre os dois lados (`changed`): tornar uma verificação mais restritiva é uma alteração do caso, não do agente, e a página da execução diz quantos mudaram desde a linha de base. Uma alteração de suas etiquetas ou nota não conta.

A linha de base é escolhida **quando a execução começa**, mantida na execução como um lado próprio, e nunca escolhida de novo: abrir a execução após a próxima publicação mostra a mesma comparação.

**A linha de base padrão é barata**: a última execução concluída do mesmo conjunto de dados na versão antes do candidato — a versão publicada, para um rascunho. Somente uma execução daquela versão como publicada conta: no seu próprio modelo, sem nenhum corpo de skill ou contexto proposto, todos os casos respondidos, avaliada com a mesma pontuação e executada no mesmo ambiente com os mesmos `from_recordings` e `live_reads`. Quando não há nenhuma, a execução não tem linha de base; a estimativa diz isso (`missing_baseline_version`), e a caixa de diálogo de início oferece executar aquela versão ao lado dela em vez disso. Ambos os lados são rotulados com sua data, modelo e versão do conjunto de dados, porque os dois podem diferir em qualquer um dos dois últimos.

Uma execução pode, em vez disso, indicar uma **execução anterior** do mesmo agente e conjunto de dados como sua linha de base (`baseline_run_id`), uma que se concluiu — que é como uma [suíte de avaliação](#suites) verificando a mesma versão todos os dias a vê derivar.

### Uma linha de base na mesma execução { #a-baseline-in-the-same-run }

Quando uma decisão se apoia no resultado — uma trava de promoção, uma alteração proposta verificada com avaliações, uma comparação de modelos — a linha de base é executada **na mesma execução** (`paired_baseline`, e sempre para `purpose: "gate"`). Provedores derivam entre dias, e uma regressão medida contra as respostas da semana passada pode ser do provedor, não do agente.

Um braço de linha de base concluído substitui executar um somente quando sua versão, versão do conjunto de dados, modelo, pontuação e juiz avaliador todos correspondem, ele foi executado no mesmo ambiente com os mesmos `from_recordings` e `live_reads`, e terminou dentro de `EVAL_BASELINE_CACHE_HOURS`. Nenhum arquivo de contexto que o agente vincula pode ter mudado desde aquela execução: um arquivo de contexto é lido ao vivo a cada resposta. A execução diz qual execução ela reutilizou. Somente suas primeiras respostas são reutilizadas: um caso que muda de resultado é perguntado a ela de novo nesta execução.

Uma linha de base que é o rascunho do agente — contra o que uma sessão de Improve mede cada tentativa — é correspondida pela impressão digital exata do rascunho, e somente quando a execução anterior deixou de fora exatamente os mesmos casos. Aquela execução pode ser a verificação anterior da sessão, ou uma execução de uma versão publicada cuja spec o rascunho ainda é, de modo que uma sessão iniciada a partir de um rascunho não editado reutiliza a própria avaliação daquela versão.

Uma sessão deixa de fora sua própria evidência em cada verificação, de modo que, enquanto o rascunho estiver inalterado, a linha de base responde no máximo uma vez por sessão. Uma execução que perguntou mais casos nunca é cortada, porque as respostas de um braço reutilizado são lidas por inteiro. Uma linha de base reutilizada custa nada na estimativa. Uma linha de base publicada com casos deixados de fora nunca é reutilizada.

### Uma mudança de resultado é confirmada antes de contar { #a-flip-is-confirmed-before-it-counts }

Um caso que mudou de resultado é reexecutado `EVAL_RERUNS` vezes (2 por padrão) quando as primeiras respostas entram. Uma regressão é **confirmada** quando cada reexecução do candidato reprova de novo e, para uma linha de base na mesma execução, cada reexecução da linha de base aprova de novo; caso contrário, ela é relatada como **não confirmada**. Uma correção é confirmada do mesmo modo.

Cada linha de base é reexecutada ao lado do candidato — uma que respondeu aqui, ou uma cujas primeiras respostas vieram de uma execução anterior — de modo que ambos os lados confirmam uma mudança de resultado no mesmo dia, e um acerto acidental da linha de base não confirma nada. A única exceção é uma linha de base que é o próprio candidato em um momento anterior — a mesma spec no mesmo modelo, executada do mesmo modo, como uma suíte verificando uma versão todos os dias compara com: suas reexecuções seriam somente as do candidato de novo, de modo que ela não é reexecutada, e as reexecuções do candidato sozinhas confirmam a deriva.

Um caso aprova somente quando cada critério no qual ele é avaliado aprova — cada verificação, critério de juiz avaliador, chamada de ferramenta esperada e nota de referência — de modo que uma alteração que corrige um dos vários critérios reprovados de um caso não muda o resultado de nenhum caso. Os `criteria` da comparação listam, por critério, quantos casos ambos os lados avaliaram nele, quantos cada lado aprovou na sua primeira resposta, e as correções e quebras que cada reexecução em ambos os lados repetiu. Ela lista no máximo 200: passado isso, cada critério que mudou vem primeiro, depois os que reprovam com mais frequência.

Critérios também são contados por **família**: as verificações e critérios de juiz avaliador que testam uma coisa em todo o conjunto de dados, nomeados pela [`family`](datasets.md#checks) de uma verificação. Um critério cuja verificação não referencia nenhuma é uma família própria. Uma família aprova em um caso quando cada critério dela aprova ali, e as `families` da comparação listam, por família, os casos que ambos os lados avaliaram, quantos cada lado aprovou e os casos nos quais ela mudou de resultado. Ela lista no máximo 200 famílias: passado isso, cada família pior ou melhor vem primeiro, depois qualquer outra que mudou, depois as que reprovam com mais frequência.

Uma família é **definida** quando seus próprios casos que mudaram de resultado são suficientes para um teste exato de McNemar dizer para qual lado ela mudou; então cada mudança de resultado conta. Uma família que mudou em dois casos ou mais sem estar definida tem aqueles casos reexecutados, e somente as mudanças de resultado que cada reexecução repetiu contam. Uma família que mudou em um caso não decide nada e não envia nada para ser perguntado de novo. Ao lado dos casos cujo desfecho mudou, esses são os únicos casos reexecutados.

Uma execução que mantém perguntas no holdout para uma sessão de Improve é julgada somente nelas, de modo que somente seus casos de holdout são reexecutados, e suas famílias são definidas naqueles casos. Seus casos de treinamento nunca são perguntados de novo: a próxima tentativa lê suas primeiras respostas, e nada lê uma reexecução deles. Seu teto de reexecução conta somente os casos de holdout.

O veredito abaixo permanece sobre casos inteiros; uma [sessão de Improve](authoring.md#the-improve-wizard) e uma [verificação de skill](skills.md#the-rule) leem as famílias quando nenhum caso mudou de resultado.

Uma execução comparada com uma linha de base precisa de pelo menos uma reexecução; uma execução sem nenhuma pode pulá-las. Uma execução comparada com uma execução anterior que ela nunca perguntou de novo — uma escrita antes que linhas de base fossem mantidas em execuções, ou uma comparada à mão com outra execução — diz isso, e nenhuma de suas mudanças de resultado é confirmada.

Reexecuções elevam a barra em vez de baixá-la: uma mudança de resultado só é confirmada quando se mantém em cada reexecução, de modo que mais reexecuções confirmam menos mudanças de resultado. Um modelo pequeno ou barato que responde a um caso de modo diferente de uma tentativa para a próxima deixa suas mudanças de resultado não confirmadas, e o veredito lê `no_difference` mesmo quando a taxa de aprovação mudou — isso significa que o modelo é instável naqueles casos, não que nada mudou. O que ajuda são mais casos no conjunto de dados, um modelo mais estável ou uma `temperature` mais baixa nas suas [configurações de modelo](models.md#model-settings), e ler os casos não confirmados na tabela.

A página de uma execução diz isso quando nada se manteve, mas três ou mais casos mudaram uma vez, ou as duas taxas de aprovação estão 20 pontos ou mais apartadas.

A avaliação pode variar tanto quanto o modelo. Um juiz avaliador cujo critério fica no seu limiar — uma escala de 1 a 5 aprovando em 4, digamos — avalia quase a mesma resposta dos dois modos, de modo que a mesma versão pontua de modo diferente nos mesmos casos. Uma [sessão de Improve](authoring.md#the-improve-wizard) lê isso a partir de suas próprias verificações, sem nenhuma nova chamada ao modelo, e seu Result diz isso quando respostas foram avaliadas dos dois modos ao serem reperguntadas dentro de uma tentativa, ou a versão de hoje mudou entre tentativas nas perguntas de holdout que elas compartilharam — menos de cinco compartilhadas são poucas demais para julgar.

Use critérios claros de sim/não, verificações determinísticas para formato e comprimento, e casos representativos suficientes. Escolha um modelo de avaliação independente apropriado explicitamente na aba **Avaliação** do conjunto de dados; preço de modelo não estabelece qualidade de avaliação.

### Quão estáveis as respostas são { #how-steady-the-answers-are }

Uma **execução de estabilidade** mede o ruído antes que qualquer coisa seja comparada. Ela pergunta todos os casos do conjunto de dados, depois pergunta cada um de novo — `reruns` vezes, uma por padrão — e não compara nada. A execução conta os casos avaliados aprovando uma vez e reprovando outra: até dois deles, ou um quinto dos casos perguntados, significam que uma comparação neste conjunto de dados mais provavelmente não mostraria nada, porque as respostas ou sua avaliação variam por si só. Somente um caso com uma primeira resposta avaliada e uma repergunta avaliada conta.

Antes que uma [sessão de Improve](authoring.md#the-improve-wizard) comece, o teste de como o agente responde hoje é uma execução de estabilidade do rascunho, perguntando cada pergunta duas vezes: por padrão para um conjunto de dados de menos de 40 perguntas, e sob solicitação para um maior, já que ela dobra o custo. Quando ela encontra as respostas instáveis, a tela de início diz que a sessão mais provavelmente não mostrará nada, com um link para os critérios de avaliação e para o modelo de Avaliação. A execução mais recente desse tipo do rascunho é mostrada de novo após a página ser recarregada.

Pela API, é `stability: true` em uma execução do rascunho ou de uma versão, sem `paired_baseline` ou `baseline_run_id`; sua leitura tem `purpose` `stability` e `stability` com `asked`, `unstable` e `noisy`.

### O que o veredito diz { #what-the-verdict-says }

O veredito se apoia somente nas mudanças de resultado confirmadas. Uma regressão confirmada torna o candidato `worse` — um caso que ele quebra toda vez é razão suficiente para não publicar — correções confirmadas sozinhas o tornam `better`, ambas o tornam `mixed`, e nenhuma mudança de resultado confirmada é `no_difference`. Cada mudança informa a pergunta do caso.

Separadamente, um teste exato de McNemar sobre as mudanças de resultado confirmadas dá `overall`: `worse` ou `better` quando ele distingue os dois lados em `EVAL_SIGNIFICANCE`, e nulo quando as mudanças de resultado são poucas demais, como são na maioria dos conjuntos de dados pequenos.

A taxa de aprovação conta cada caso pela maioria de suas tentativas decididas — sua primeira resposta sozinha quando ele não foi reexecutado, e o veredito de uma pessoa sobre aquela resposta acima de ambos — de modo que ela concorda com as mudanças de resultado confirmadas. A própria taxa das primeiras respostas é mantida ao lado dela como `first_pass_rate`.

### Um juiz avaliador diferente invalida a comparação { #a-different-judge-invalidates-the-comparison }

Cada nota registra o [juiz avaliador que a avaliou](datasets.md#judge): seu modelo, sua versão, uma impressão digital da rubrica e a versão do próprio prompt do juiz avaliador. Quando os dois lados foram pontuados com configurações de pontuação diferentes, ou avaliados por um juiz avaliador, modelo, rubrica ou prompt diferentes, a comparação é `invalid` e não dá veredito — uma mudança de resultado ali diz algo sobre a avaliação, não sobre o agente. Uma linha de base avaliada sob um prompt de juiz avaliador anterior diz isso, e não é reutilizada como linha de base em cache.

Uma execução cujo juiz avaliador mudou enquanto seus casos eram avaliados também é `invalid`: um caso cujas tentativas carregam notas de dois juízes avaliadores é decidida pelo que avaliou mais delas.

### Dois eixos, qualidade primeiro { #two-axes-quality-first }

O veredito é sobre qualidade. A eficiência é relatada ao lado dele, nunca incorporada: custo por caso aprovado, tokens e latência são cada um `better`, `worse` ou `unchanged`, onde uma alteração dentro de `EVAL_EFFICIENCY_TOLERANCE` é inalterada.

## Comparando modelos { #comparing-models }

Indicar vários `model_profile_ids` executa o candidato uma vez por modelo na mesma execução, cada um como um braço próprio. Cada braço relata sua taxa de aprovação, custo e latência lado a lado. Com uma linha de base na mesma execução, a linha de base é executada no primeiro modelo nomeado, e cada braço é comparado com ela.

## Suítes { #suites }

Uma **suíte** é uma execução de avaliação que ninguém precisa lembrar de iniciar. Ela referencia o agente, o conjunto de dados, o ambiente cuja versão ela verifica e um limiar que cada resultado precisa atender, e ela é executada por si só. O cartão **Suites** fica sob as execuções na aba Evals de um agente: o conjunto de dados de cada suíte, quando ela é executada, seu limiar e como ela saiu por último. Abrir uma lista cada resultado, por que ele ficou aquém, os casos que quebraram e um link para a execução de avaliação por trás dele; a página daquela execução informa a suíte que a iniciou.

A lista e o detalhe da suíte retornam `owner_email` somente a leitores com `members:view`. Outros leitores ainda podem ver as suítes às quais têm acesso, com `null` naquele campo.

### Quando uma suíte é executada { #when-a-suite-runs }

Qualquer combinação de:

- **Em um agendamento** — uma expressão cron lida pelo horário local (wall-clock) de um fuso horário, de modo que `0 6 * * *` em `Europe/Warsaw` são seis em Varsóvia em qualquer lado de uma mudança de relógio. Ela verifica a versão que seu ambiente serve — a versão de produção verificada diariamente captura um modelo de provedor derivando e uma base de conhecimento mudando sob ela. Um disparo perdido enquanto o worker estava fora é executado uma vez.
- **Ao publicar** — cada nova versão, com a versão antes dela executada ao lado dela na mesma execução de avaliação.
- **Ao promover** — uma versão promovida para o ambiente da suíte (o padrão quando ela não referencia nenhum), medida contra a versão que ela substituiu.
- **Quando uma dependência muda** — uma skill ou um arquivo de contexto que a versão verificada vincula é editado, ou um documento em uma base de conhecimento que ela busca é adicionado, reingerido ou excluído. Especialistas que a versão define contam como a versão. Uma rajada de alterações é uma execução, devida `EVAL_SUITE_DEPENDENCY_DEBOUNCE_SECONDS` após a primeira. Um perfil de modelo não pode ser alterado diretamente — apontar um agente para outro é uma publicação — e um provedor mudando o modelo por trás dele é o que o agendamento captura.
- **Executar agora** — à mão, como quem o pressiona.

Uma suíte esperando para verificar uma versão absorve o próximo gatilho para a mesma versão, de modo que uma publicação seguida pela promoção daquela versão é uma execução. Uma suíte executa uma execução de avaliação por vez; uma alteração que chega enquanto ela é executada espera pela próxima. Uma suíte pausada não é executada, por qualquer gatilho ou à mão.

Uma suíte que **protege um ambiente** também é executada antes de uma promoção para ele — na versão prestes a ser promovida, ao lado daquela que o ambiente serve — e a promoção espera que ela aprove; veja [Protegendo uma promoção com avaliações](environments.md#guarding-a-promotion-with-evals). Seus resultados leem *Before promotion* (`gate`). Uma suíte que protege um ambiente é fixada na versão do conjunto de dados e na pontuação que ela tinha quando se tornou uma proteção, de modo que editar o conjunto de dados não muda o que ela verifica até que o pino seja movido. Ela não pode ser excluída até ser retirada dali.

### O que um resultado precisa atender { #what-a-result-must-meet }

Sem uma taxa mínima de aprovação ou um resultado comparável anterior, uma primeira medição completa lê **Baseline set**, mesmo quando todos os casos reprovaram. Ela é uma referência para comparações posteriores, não uma aprovação: ela não abre uma trava de promoção nem move um ambiente seguinte. Defina um mínimo se a suíte precisar impor um piso absoluto de qualidade. Aprovações existentes concedidas sem nenhuma das barras são reclassificadas na atualização; ambientes já promovidos são deixados para um operador avaliar.

Um resultado **reprova** quando mais casos quebram de forma reproduzível contra a linha de base do que a suíte permite — nenhum por padrão, de modo que uma regressão confirmada o reprova — ou quando a taxa de aprovação consolidada, cada caso contado pela maioria de suas tentativas, cai abaixo do mínimo da suíte. A direção de McNemar é mostrada ao lado do resultado e nunca o decide. Dois tetos opcionais verificam a eficiência: a elevação no custo por caso aprovado e na latência p95 contra a linha de base; deixados vazios, eles não verificam nada.

Um resultado cuja comparação é [inválida](#a-different-judge-invalidates-the-comparison), ou com qualquer caso deixado incompleto ou não avaliado, é **inconclusivo** — nunca aprovado — a menos que algo tenha reprovado de imediato: uma regressão confirmada, ou um mínimo que a taxa de aprovação perde mesmo que cada caso indeciso aprovasse. Ele referencia os casos deixados indecisos.

Um bloqueio de barreira de proteção é avaliado como uma recusa, inclusive sua razão registrada; conteúdo retido por uma barreira de proteção de saída não é pontuado. Esperar por aprovação ou pela resposta de uma pessoa, cancelamento e uma execução inacabada deixam um caso incompleto. Uma execução que falhou, um laço parado ou um limite de passos conta como uma falha. A contagem de falhas registra as primeiras respostas independentemente da maioria consolidada: qualquer falha dessas reprova uma suíte mesmo se reexecuções aprovam ou empatam.

Um caso isolado nunca espera por uma pessoa: uma aprovação ou uma pergunta que alcança o fim de um passo, no agente ou em qualquer delegado, é resolvida dentro da execução: a aprovação é recusada nas palavras que a proteção de isolamento usa, à pergunta é dito que ninguém pode respondê-la, e a resposta é avaliada com isso dentro.

Uma proteção mantém sua publicação de juiz avaliador bem como seu conjunto de dados e pontuação. Republicar o juiz avaliador não muda execuções de proteção nem sua reavaliação. Mover aquele pino precisa de `promotions:override` e registra as versões antiga e nova do juiz avaliador em `agent.environment_guards_changed`. Um juiz avaliador fixado ausente deixa a avaliação incompleta; ela nunca recorre a uma nova publicação. Após a atualização, execuções antigas sem um pino de juiz avaliador registrado não podem abrir uma proteção.

Para uma suíte não protegida, republicar o juiz avaliador muda como as respostas são avaliadas, de modo que sua próxima comparação é inconclusiva uma vez e seu proprietário é informado. Uma taxa de aprovação abaixo do mínimo reprova um resultado qualquer que seja sua comparação: o mínimo não precisa de linha de base. Um resultado cuja execução de avaliação foi cancelada também é inconclusivo, e diz isso; um cuja execução falhou é um erro.

Uma suíte não é executada quando sua estimativa excede o orçamento restante ou seu próprio teto, quando ela não tem versão publicada para verificar, ou quando nenhum pontuador obrigatório pode decidir um caso.

Execuções agendadas e de dependência são comparadas com a última execução aprovada da suíte da mesma versão — o último estado conhecido como bom, de modo que um caso que quebrou permanece quebrado até ser corrigido — e assim medem a deriva; uma publicação ou uma promoção executa sua linha de base na mesma execução. Após um resultado que não pôde ser comparado com aquela execução — a avaliação mudou desde então — a próxima executa a versão anterior ao lado dela, avaliada do modo que é agora, para que ela possa aprovar de novo e se tornar a execução com a qual as seguintes são comparadas.

Quando executar ambas cruzaria o `max_run_usd` da suíte e o candidato sozinho não cruzaria, o candidato é executado sem a versão anterior ao lado dele: contra a última execução comparável daquela versão, se uma restar, senão mantido nos seus próprios números. Quando nada compara, o resultado diz "Not compared: running the earlier version too would exceed the suite's cost cap.", e uma aprovação que diz isso informa seu proprietário.

Uma [verificação das sugestões do assistente de autoria](authoring.md#check-with-evals) executada em uma suíte é mantida no mesmo limiar, mas ela não é um resultado da suíte: ela não está em nenhum do seu histórico e não notifica ninguém.

### Com qual identidade ela é executada, e quem é informado { #who-it-runs-as-and-who-is-told }

Uma suíte é executada como quem a salvou por último — seu **proprietário** — com a autoridade daquela pessoa como ela é quando a execução começa. Ninguém assiste uma execução agendada começar, de modo que salvar uma suíte é concordar com seu gasto, e o formulário precifica uma execução e um mês do agendamento primeiro. Outra pessoa que altera a suíte a assume. Uma suíte cujo proprietário sai da organização, ou não pode mais executá-la, pausa com a razão e diz isso — como faz uma cujo ambiente é removido, já pausada ou não, em vez de verificar silenciosamente outra versão. Ela retoma uma vez que alguém escolhe um ambiente para ela de novo.

O proprietário é informado quando um resultado reprova, é inconclusivo ou não é executado — uma vez por sequência de tais resultados em uma versão, referenciando os casos que quebraram ou ficaram não avaliados — no centro de notificações e por e-mail onde ele o tem ligado. Slack ainda não é um canal de notificação.

## Configurações { #settings }

| Configuração | Padrão | O que ela decide |
|---|---|---|
| `EVAL_RUN_CONCURRENCY` | `3` | Casos que uma execução executa de uma vez |
| `EVAL_ORG_CONCURRENCY` | `6` | Casos que uma organização executa de uma vez, entre suas execuções |
| `EVAL_RERUNS` | `2` | Reexecuções de um caso que mudou de resultado; uma execução pode pedir de 0 a 5 |
| `EVAL_BASELINE_CACHE_HOURS` | `24` | Quão antiga uma linha de base correspondente pode ser e ainda ser reutilizada |
| `EVAL_SIGNIFICANCE` | `0.05` | O nível abaixo do qual mudanças de resultado confirmadas são um veredito |
| `EVAL_EFFICIENCY_TOLERANCE` | `0.05` | Uma alteração relativa em custo, tokens ou latência contada como nenhuma |
| `EVAL_FALLBACK_INPUT_TOKENS` | `2000` | Os tokens de entrada pelos quais uma requisição é precificada em um modelo sem histórico |
| `EVAL_FALLBACK_OUTPUT_TOKENS` | `400` | Os tokens de saída pelos quais uma requisição é precificada em um modelo sem histórico |
| `EVAL_FALLBACK_TOOL_ROUNDS` | `2` | As requisições que uma resposta de um agente com ferramentas leva além de uma, em um modelo sem histórico |
| `EVAL_FALLBACK_CASE_COST_USD` | `0.05` | A estimativa por caso em um modelo sem histórico e sem preço conhecido |
| `EVAL_ESTIMATE_SAMPLE` | `50` | Quantas execuções recentes a estimativa tira a média |
| `EVAL_ABANDONED_AFTER_MINUTES` | `10` | Por quanto tempo uma execução em andamento pode ficar parada, seu worker silencioso, antes que a varredura a falhe |
| `EVAL_HEARTBEAT_SECONDS` | `60` | Com que frequência uma execução trabalhando diz que está viva |
| `EVAL_SUITE_DEPENDENCY_DEBOUNCE_SECONDS` | `600` | Por quanto tempo uma suíte espera após uma skill, arquivo de contexto ou base de conhecimento mudar, para que uma rajada de alterações seja uma execução |

## Acesso { #access }

Iniciar uma execução — ou perguntar quanto custaria — precisa de `runs:view` primeiro: uma execução é paga, e quem não poderia lê-la ou cancelá-la não pode iniciá-la, quaisquer concessões que ele detenha. Se o console de outro modo lhe oferecesse um controle de início, ele o mostra desativado, dizendo por quê. Cada modo de iniciar uma pergunta o mesmo: Run evals, uma suíte, Test draft e o Check with evals do assistente.

Um início então precisa de `datasets:run` no conjunto de dados e `agents:run` no agente, cada um resolvido com as concessões do recurso. Executar o rascunho também precisa de `agents:edit` no agente, porque o rascunho é o trabalho em andamento dos editores. O juiz avaliador, quando um pontua o conjunto de dados, precisa do que a [pontuação](datasets.md#scoring) diz.

Ler uma execução precisa de `runs:view`, e que o leitor possa ver tanto o agente quanto o conjunto de dados — uma execução sobre um conjunto de dados que o leitor não pode abrir não é listada, e pedi-la por id responde `404`, como uma execução de outra organização faz. As execuções de um conjunto de dados também precisam de `datasets:view` nele, e listam somente os agentes que o leitor pode ver.

Decidir sobre uma das respostas de uma execução, ou avaliá-la de novo, precisa de `runs:view` e do agente que respondeu bem como da própria permissão do conjunto de dados — `datasets:edit` para decidir, `datasets:run` para avaliar. Qualquer um altera o veredito da execução e o que foi construído sobre ele: a trava de uma suíte, uma sessão de melhoria, uma verificação de skill. Uma concessão somente no conjunto de dados não os abre.

Configurar, alterar, pausar ou executar uma suíte precisa de `agents:edit` e `agents:run` no agente, `datasets:run` no conjunto de dados e `runs:view`, e uma pessoa conectada com a própria conta: uma suíte gasta como quem a salva, de modo que nem uma chave de API nem um administrador agindo como alguém pode. Ler as suítes de um agente precisa de `runs:view` e do agente; as perguntas dos casos que um resultado informa são mostradas somente a um leitor que pode abrir o conjunto de dados.

## O que uma execução mantém { #what-a-run-keeps }

Um resultado contém a resposta do agente e os argumentos de cada chamada que ele fez, de modo que ele pode conter dados pessoais do caso que ele respondeu e da gravação a partir da qual ele foi respondido. Ele é excluído com sua execução, e uma execução com seu agente ou seu conjunto de dados; excluir a conversa de onde um caso foi tirado não exclui resultados já produzidos a partir dele. [Proteção de dados](data-protection.md) o lista com os outros armazenamentos.

Segredos reconhecidos em respostas retidas, evidência de chamadas de ferramenta e erros são substituídos pelos mesmos marcadores usados em Revisão e casos de conjunto de dados. A pontuação inicial avalia a resposta original em memória antes da persistência; a reavaliação usa a evidência retida, ocultada. A atualização também oculta resultados existentes e não pode restaurar segredos removidos no rebaixamento.
