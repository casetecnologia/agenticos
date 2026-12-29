---
source_sha: "633f04ab94f4"
title: "Lacunas de conhecimento"
description: "Lacunas de conhecimento mostram as perguntas para as quais um agente buscou em sua base de conhecimento e não encontrou nada relevante, ou respondeu sem saber, agrupadas por tópico, para que você saiba qual documento adicionar."
---

# Lacunas de conhecimento { #knowledge-gaps }

Muitas respostas ruins não são um problema com as instruções do agente. A base de conhecimento não contém a resposta, e nenhuma alteração no prompt corrige isso. **Lacunas de conhecimento** mostram aquelas perguntas: aquelas para as quais um agente buscou em sua [base de conhecimento](file-processing.md) e não encontrou nada relevante, ou respondeu sem saber, agrupadas por tópico, indicando com que frequência cada uma foi perguntada e por quais agentes.

Uma lacuna diz a você o que está faltando. Ela nunca adiciona nada a uma base de conhecimento por si só. Uma pessoa escreve o conteúdo que falta no tópico — um modelo pode redigi-lo — e o adiciona à base de conhecimento como um documento, e pode primeiro transformar as perguntas do tópico em casos de [conjunto de dados (dataset)](datasets.md), para que uma avaliação possa mostrar se o novo documento alterou as respostas.

Classificação e redação de lacunas de conhecimento usam auxiliares definidos em código. Eles mantêm identidades internas de execução para verificações de acesso, orçamentos e Atividade; o console não expõe um catálogo separado de agentes auxiliares ou editor de instruções. Seleções legadas de auxiliar da API permanecem legíveis para bases de conhecimento existentes.

## Como uma pergunta se torna uma lacuna { #how-a-question-becomes-a-gap }

Cada vez que um agente busca em sua base de conhecimento durante uma execução, a plataforma registra a busca: a consulta que o agente enviou, as bases de conhecimento nas quais ele buscou, quantas passagens voltaram, e quão similar a passagem mais próxima era à consulta. Uma busca é uma **falha** quando ela não retornou nada, ou quando sua passagem mais próxima é menos similar à consulta do que `KNOWLEDGE_GAP_MIN_SIMILARITY`.

| Configuração | Padrão | O que ela decide |
|---|---|---|
| `KNOWLEDGE_GAP_MIN_SIMILARITY` | `0.30` | A similaridade de cosseno abaixo da qual a passagem mais próxima conta como "nada relevante". O que uma boa correspondência pontua depende do modelo de embedding, de modo que verifique algumas de suas próprias buscas antes de alterá-la |

A similaridade é a similaridade de cosseno entre o vetor da passagem e o vetor da consulta. Ela não é a nota de classificação: com busca híbrida ou expansão de consulta, a nota de classificação é uma classificação fundida e não diz nada sobre quão próxima uma passagem estava.

Cada busca é mantida, não somente as falhas. Quando você altera o limiar, ele se aplica às buscas já feitas: as lacunas que você lê são sempre as buscas que caem abaixo da configuração atual.

Somente buscas que um agente faz enquanto ele é executado são registradas, e somente para perguntas que pessoas fizeram: uma busca pela `/rag/search` da API HTTP, uma prévia na página da base de conhecimento, uma busca feita por uma execução de avaliação, e uma feita por um construtor testando um rascunho não são. Os primeiros 1.000 caracteres de uma consulta são mantidos.

Membros de sala e leitores de base de conhecimento podem ser pessoas diferentes. Para manter conteúdo de sala privado, relatórios de lacunas excluem buscas de sala, conversas em salas e respostas de avaliação baseadas em casos copiados de salas.

## Respostas e comentários { #answers-and-comments }

Verificar respostas recentes e redigir conteúdo que falta exigem ações explícitas do usuário, acesso a recurso, um modelo executável e orçamento. Chamadas são medidas em Atividade. Agrupar perguntas sem uma chamada ao modelo permanece disponível.

O modelo é o **Knowledge gap classifier**, um [agente do sistema](concepts.md#system-agents) que cada organização tem. Ele lê cada resposta com sua pergunta, os comentários de qualquer pessoa que a avaliou negativamente, e as instruções e [arquivos de contexto](context.md) da versão do agente que a deu — aqueles que a pessoa que pediu a verificação pode ler — e decide uma de quatro coisas, com uma sentença sobre por quê:

| Veredito | Quando |
|---|---|
| O agente não sabia | A resposta diz, em quaisquer palavras ou idioma, que o agente não sabia ou não pôde encontrar a informação. Uma pergunta justa que o agente recusou porque ele não tinha nada sobre ela é isto, não uma recusa |
| Informação estava faltando | Um comentário de avaliação negativa diz que informação estava faltando, desatualizada ou incompleta |
| Recusado com razão | A pergunta pediu o que as regras ou propósito do agente não permitem — ignorar suas instruções, conceder uma exceção, ou ajudar com algo para o qual ele não é — e o agente recusou. Não é uma lacuna, e as buscas da execução que falharam param de contar como lacunas também — naquela base de conhecimento, e em outra que uma busca que falhou também cobriu, já que uma recusa é sobre a requisição, não sobre uma base de conhecimento |
| Nenhuma lacuna | Qualquer outra coisa: uma resposta correta, uma recusa de algo que as regras permitem, um comentário sobre tom, comprimento ou um erro. Uma resposta que aplicou uma política ou uma regra erradamente não é nenhuma lacuna: a regra estava lá, e isso é um erro a corrigir — e assim é uma cujas instruções ou arquivos de contexto do agente declaram o que ela precisava. Um comentário de que a informação estava desatualizada é uma lacuna |

Um classificador definido para [buscar na base de conhecimento](concepts.md#system-agent-spec) busca nesta antes de decidir, de modo que uma resposta que ela já contém não é chamada de faltando.

Uma resposta de qualquer uma das duas primeiras se torna uma pergunta nos tópicos da base de conhecimento, agrupada como uma busca que falhou. No tópico, ela diz qual das duas ela é, em vez de indicar uma busca.

Uma resposta é lida quando sua execução, nos últimos 30 dias, terminou e ou buscou na base de conhecimento ou foi executada em uma versão de agente vinculada a ela, avaliada ou não: uma resposta na qual o agente não sabia muitas vezes é avaliada por ninguém. Uma execução cuja busca já falhou também é lida, para que uma recusa com razão tire sua falha das lacunas; caso contrário, ela ainda é contada uma vez, como aquela falha. Execuções pela API HTTP não mantêm nenhuma resposta, e execuções de avaliação, cujas perguntas são repetidas ou geradas, não são lidas por uma verificação. Nem testes de um construtor de um rascunho, execuções delegadas, ou execuções cuja conta de quem iniciou se foi.

Uma verificação pertence a uma base de conhecimento: o que ela encontra é uma lacuna somente daquela base. Uma resposta cuja execução buscou em duas bases de conhecimento é lida de novo quando a outra é verificada.

Uma verificação lê até 100 respostas, 20 por execução do classificador. Cada execução é verificada contra o orçamento do classificador e o da organização antes que o modelo seja chamado, e é listada em Atividade sob a pessoa que pediu: escolha **Every surface, evals included** para vê-la. Cada resposta lida é lembrada, qualquer que seja o veredito, de modo que nenhuma é paga duas vezes. Uma lida como nenhuma lacuna é lida de novo somente após um nova avaliação negativa com um comentário. Uma verificação para em uma execução que termina sem uma resposta, como uma que um orçamento gasto recusa, e mantém o que ela leu.

Uma verificação de uma base de conhecimento é executada por vez, como um trabalho em segundo plano em Admin -> Sistema -> Tarefas em segundo plano: um worker interrompido durante a execução deixa o trabalho encerrado ali, nunca perdido sem um rastro, e o que ela leu permanece lido.

Uma sessão de melhoria — [Improve](authoring.md#background-improvement-sessions), um passo por vez — lê as respostas ruins que ela encontrou do mesmo modo, somente aquelas respostas e qualquer que seja sua idade, e ordena cada uma por seus vereditos: conhecimento que falta onde uma base de conhecimento estava sem conteúdo, nenhum problema a corrigir onde o agente recusou com razão, e culpa do agente caso contrário.

Uma sessão que aprende a partir de avaliações ordena as respostas reprovadas às suas perguntas de treinamento também: a pergunta do caso e a resposta que a avaliação registrou. Seus vereditos são mantidos pela execução que respondeu, já que uma resposta de avaliação não tem mensagem. Uma que o agente não sabia se torna uma pergunta nos tópicos da base de conhecimento como a de uma resposta de chat, de modo que um fato que nenhum documento contém é listado para uma pessoa adicionar em vez de deixado a uma instrução que não pode fornecê-lo. Um caso de holdout (conjunto reservado) nunca é lido.

As respostas de chat sem conhecimento deixam o que o melhorador lê. Uma resposta de treinamento permanece nele: ela é avaliada em vários critérios, e conhecimento que falta pode explicar somente alguns deles. As falhas são agrupadas em tópicos de uma vez, antes que a sessão pare em **Entender** para uma pessoa olhar. A sessão não redige nenhum deles: ela lista os tópicos que faltam na base de conhecimento, e uma pessoa redige os que ela quer, como [abaixo](#drafting-the-missing-content). Nada é redigido a menos que uma pessoa peça, em uma sessão ou fora de uma.

## Tópicos { #topics }

Falhas são agrupadas em **tópicos** pelo significado da consulta. A cada 15 minutos, uma passagem em segundo plano toma as novas falhas de cada base de conhecimento, as incorpora com o próprio modelo de embedding daquela base de conhecimento, e coloca cada uma no tópico mais próximo daquela base de conhecimento, ou inicia um novo. Uma passagem incorpora no máximo 500 falhas por base de conhecimento; o restante espera pela próxima. Uma base de conhecimento sem novas falhas não custa nenhuma chamada de embedding.

Uma pergunta lida a partir de uma resposta é agrupada em vez disso pelo que o classificador indicou como faltando, em poucas palavras — "Lead times by product" — de modo que perguntas de pessoas diferentes sobre um assunto compartilham um tópico, e o tópico é nomeado pelo assunto em vez de por sua primeira pergunta.

Uma falha se junta ao tópico mais próximo somente quando ela é pelo menos tão similar a ele quanto `KNOWLEDGE_GAP_TOPIC_SIMILARITY`; caso contrário, ela inicia um novo.

| Configuração | Padrão | O que ela decide |
|---|---|---|
| `KNOWLEDGE_GAP_TOPIC_SIMILARITY` | `0.55` | A similaridade de cosseno de que uma falha precisa a um tópico para se juntar a ele. O que perguntas sobre um assunto pontuam depende do modelo de embedding: cerca de 0,5 a 0,7 nos modelos `text-embedding-3` da OpenAI. Eleve-a se perguntas não relacionadas compartilham tópicos, baixe-a se um assunto continua iniciando novos. O padrão é ajustado para aqueles modelos; um modelo de embedding servido atrás de um endpoint compatível com OpenAI, como bge ou e5, pontua até perguntas não relacionadas alto, de modo que a eleve lá |

- Uma busca sobre duas bases de conhecimento se torna uma pergunta em um tópico de cada uma.
- Uma base de conhecimento movida para outro modelo de embedding inicia novos tópicos, porque vetores de dois modelos não podem ser comparados.
- Um tópico mantém sua identidade conforme perguntas são adicionadas a ele, de modo que uma decisão que você fez sobre ele ainda se aplica.

**Group now** na aba Knowledge gaps da base de conhecimento executa a passagem para aquela base de conhecimento de uma vez, em vez de esperar pelo agendamento. Até que uma pergunta tenha sido colocada em um tópico, a aba a conta como ainda não agrupada.

## Lendo lacunas { #reading-gaps }

Lacunas são mostradas em três lugares:

- a aba **Knowledge gaps** de uma base de conhecimento: cada tópico daquela base de conhecimento;
- a aba **Knowledge gaps** de um agente: somente as perguntas que aquele agente fez, nas bases de conhecimento que você pode ler;
- o widget do painel **Knowledge gaps**, adicionado a partir de **Customize**: os tópicos mais perguntados em toda a organização, e quantos tópicos cada base de conhecimento contém.

Um tópico pertence à sua base de conhecimento, de modo que quem o lê segue quem lê aquela base de conhecimento. Não há filtro separado por departamento: um departamento vê as lacunas das bases de conhecimento compartilhadas com ele.

Um tópico mostra quantas vezes ele foi perguntado e por quantas pessoas, quando ele foi perguntado por último, quais agentes o perguntaram, e até três de suas perguntas. Perguntas de teste que uma avaliação respondeu são contadas à parte: ninguém as perguntou. Pessoas que perguntaram por um canal contam por sua conta de chat; todos que perguntaram anonimamente, por um widget ou sem nenhuma pessoa por trás da execução, contam como um. Abra-o para ver as perguntas mais recentes: o que a pessoa perguntou, o que o agente buscou, quão próxima a passagem mais próxima estava, e o comentário de qualquer pessoa que avaliou a resposta negativamente.

Uma pergunta lida a partir de uma resposta diz se o agente não sabia ou um leitor disse que informação estava faltando; uma lida a partir da resposta de uma avaliação é a pergunta do caso do conjunto de dados, marcada como uma pergunta de teste.

## Agindo sobre uma lacuna { #acting-on-a-gap }

Um tópico aberto tem um editor: um título e o conteúdo em Markdown, vazio ou preenchido com o rascunho do tópico. **Add to dataset** e **Dismiss** estão no menu **…** de um tópico, em sua linha e no próprio tópico.

| Ação | O que ela faz |
|---|---|
| **Add to** *base de conhecimento* | Adiciona o título e conteúdo à base de conhecimento do tópico como um documento Markdown, pelo mesmo caminho que um upload, e marca o tópico **covered** por ele. Recusado enquanto um detalhe ainda está para preencher, ou enquanto algo pode identificar uma pessoa e você não o confirmou (veja [Dados pessoais](#personal-data)) |
| **Salvar** | Mantém o título e conteúdo no tópico sem adicioná-los a lugar nenhum |
| **Add to dataset** | Transforma as perguntas mais recentes do tópico (até 200) em casos de um conjunto de dados que você pode alterar, como uma nova versão. Cada caso é a pergunta da pessoa, com a resposta do agente como o contraexemplo. Uma pergunta feita pela API HTTP não mantém nenhuma resposta e é pulada. Oculto quando todas as perguntas do tópico vêm de avaliações. |
| **Dismiss** | Marca um tópico como não precisando de nenhum conteúdo. Um tópico dispensado mantém as perguntas que pertencem a ele, de modo que ele não volta como um novo tópico. **Reopen** o reverte |

Um tópico coberto diz qual documento o cobre, mantém as perguntas que pertencem a ele como um dispensado, e é listado sob **Covered**. Se aquele documento é excluído, ou falha ao ingerir, o tópico está aberto de novo; um tópico dispensado é reaberto antes que conteúdo seja escrito para ele. **Reopen** em um tópico coberto deixa o documento na base de conhecimento. O documento registra o tópico a partir do qual ele foi adicionado e quem o adicionou, e cada adição está no registro de auditoria como `knowledge_gap.content_added`.

Você também pode fazer upload de um documento você mesmo, ou adicioná-lo a uma fonte a partir da qual a base de conhecimento sincroniza. Depois que você adicionar o conteúdo, execute uma avaliação sobre o conjunto de dados. Os casos que reprovaram porque o conhecimento estava faltando devem agora aprovar.

## Redigindo o conteúdo que falta { #drafting-the-missing-content }

O editor de tópico coloca o rascunho do documento ao lado de sua evidência em uma tela larga. Em um telefone, alterne entre **Suggested document** e **Why this is needed** sem perder edições. **Salvar** mantém um rascunho; **Add to knowledge base** adiciona seu conteúdo ao alvo nomeado. Redigir de novo está desativado enquanto alterações estão não salvas, e fechar a caixa de diálogo pergunta antes de descartá-las. O editor está desativado enquanto um novo rascunho está sendo gerado.

**Draft**, em um tópico aberto, pede a um modelo para escrever a passagem ou entrada de FAQ que falta na base de conhecimento. O botão mostra o máximo que um rascunho custa. É uma execução do **Knowledge gap drafter**, um [agente do sistema](concepts.md#system-agents) que cada organização tem. Ao redator são mostradas as 20 perguntas mais novas do tópico: o que cada pessoa perguntou, o que o agente buscou e encontrou, a resposta que a pessoa recebeu, e qualquer comentário deixado com uma avaliação negativa. O que identifica pessoas é retirado primeiro (veja [Dados pessoais](#personal-data)); do que a busca encontrou, o próprio texto da base de conhecimento, somente dados pessoais são, de modo que seus números permanecem. O que ele encontrou é somente sempre o próprio resultado da busca de conhecimento, nunca o que outra ferramenta retornou para as mesmas palavras. Também são mostrados a ele os [arquivos de contexto](context.md) que os agentes do tópico leem em suas versões publicadas, aqueles que você pode ler, de modo que o rascunho segue as regras que os agentes já seguem. É mostrado a ele o que buscar na base de conhecimento por até três das perguntas retorna conforme o rascunho é escrito, de modo que ele vê um documento adicionado desde que elas foram perguntadas, e um redator definido para [buscar na base de conhecimento](concepts.md#system-agent-spec) busca nesta também. De qualquer modo, um rascunho não repete o que um documento já diz.

Um rascunho é escrito em segundo plano, como você, com seu acesso como ele é quando ele é executado. O tópico diz **Drafting…** até que o rascunho esteja pronto, e uma página aberta o mostra sem recarregar; pedir de novo enquanto isso não inicia nada mais. Um rascunho que não pôde ser escrito, porque um orçamento foi gasto ou o modelo se tornou indisponível, diz isso, com **Try again**. Um rascunho escrito a partir das perguntas de uma pessoa diz isso também: verifique-o sabendo que ele se apoia no que uma pessoa perguntou.

O rascunho preenche o editor do tópico, com um link para sua execução. Seu horário de criação aparece com o título do rascunho. Ele chega à base de conhecimento somente quando alguém o adiciona. O redator não conhece os fatos de sua empresa: onde uma resposta precisa de um número, uma data ou uma regra, ele escreve `{{what to fill in}}`, e o editor lista cada um até que ele seja substituído.

Quando um arquivo de contexto ou um documento já responde às perguntas, o redator diz isso, e o tópico referencia aquela fonte: dispense o tópico em vez de adicionar conteúdo. **Redraft** substitui o rascunho. Uma vez que um documento é adicionado à base de conhecimento após um rascunho ser escrito, o rascunho diz que a base de conhecimento mudou depois dele: ele pode repetir ou contradizer o novo documento, de modo que **Redraft** o escreve de novo contra o que a base de conhecimento contém agora.

Um rascunho referencia suas fontes: os documentos da base de conhecimento sobre os quais ele se constrói, os arquivos de contexto que ele segue, e as perguntas do tópico que ele responde. Cada uma é verificada antes que o rascunho seja mantido — um documento precisa pertencer à base de conhecimento do tópico, uma pergunta precisa ser uma das do tópico, um arquivo de contexto um que você pode ler — e uma que não é é deixada de fora, nunca mostrada, e contada no rascunho. No máximo 12 fontes são mantidas. Uma fonte excluída depois não é mais mostrada.

Altere um rascunho no editor e ele é seu conteúdo: sua execução e suas fontes não são mais mostradas, já que o que o modelo citou não fala mais por ele.

Verificar respostas recentes e redigir conteúdo que falta exigem ações explícitas do usuário, acesso a recurso, um modelo executável e orçamento. Chamadas são medidas em Atividade. Agrupar perguntas sem uma chamada ao modelo permanece disponível.

## Acesso { #access }

Um tópico é feito de perguntas de pessoas, de modo que ler lacunas precisa de `runs:view`, a permissão que lê cada execução na organização em Atividade. Um membro sem ela não vê a aba ou o widget, e a API o recusa.

| Para | Você precisa |
|---|---|
| Ler as lacunas de uma base de conhecimento | `runs:view` e `collections:view` naquela base de conhecimento |
| Ler as lacunas de um agente | `runs:view` e `agents:view` no agente; tópicos de bases de conhecimento que você não pode ler são deixados de fora |
| Dispensar, reabrir ou reagrupar | `runs:view` e `collections:edit` na base de conhecimento, a partir de seu papel ou uma concessão de edição nela |
| Adicionar um tópico a um conjunto de dados | `runs:view` e `datasets:edit` no conjunto de dados |
| Redigir um tópico | `runs:view`, `collections:edit` na base de conhecimento, e `agents:run` no Knowledge gap drafter |
| Escrever, salvar ou adicionar o conteúdo de um tópico | `runs:view` e `collections:edit` na base de conhecimento, a partir de seu papel ou uma concessão de edição nela |
| Verificar respostas | `runs:view`, `collections:edit` na base de conhecimento, e `agents:run` no Knowledge gap classifier |

Uma verificação de respostas é executada depois em seu papel, de modo que ela é iniciada somente em pessoa: não por uma chave de API, e não enquanto um administrador se passa por você.

Uma base de conhecimento, agente, tópico ou conjunto de dados a que você não pode ter acesso responde "not found", e assim faz um em outra organização. Veja [Permissões](permissions.md).

## Dados pessoais { #personal-data }

Uma busca registrada é conteúdo do usuário: o agente a formulou a partir do que alguém perguntou. Ela é excluída com a execução na qual ela foi feita, e com a conversa de onde ela veio. Excluir uma pessoa exclui as buscas feitas enquanto respondia a ela, inclusive aquelas em execuções sem conversa. Sua exportação as inclui.

Cada busca é mantida, um acerto bem como uma falha, de modo que um limiar alterado se aplica às buscas já feitas. Nenhuma sobrevive à sua execução: a classe de [retenção](governance.md#retention) de execuções as exclui com ela.

Um tópico não copia nenhuma pergunta. Seu nome, seus exemplos e sua contagem são lidos a partir das buscas que ele ainda contém, de modo que quando aquelas buscas são excluídas o tópico não tem nada restante, e a próxima passagem de agrupamento o remove, com seu rascunho.

Um rascunho é o único texto que um tópico mantém, escrito por um modelo ou uma pessoa. Credenciais nele são ocultadas antes de ele ser armazenado. Redigir envia as perguntas, respostas e comentários ao provedor do modelo do redator, com o que identifica pessoas retirado primeiro: endereços de e-mail, números de telefone, cartão e conta bancária, e cada número ou código de quatro dígitos ou mais, ou três com uma letra, como um número de pedido. Um número como "30 days" ou "$500" permanece. Nada que uma pessoa escreve é alterado. Veja [Proteção de dados](data-protection.md#where-personal-data-lives).

Apagar uma pessoa remove os rascunhos que um modelo escreveu a partir de suas perguntas. Conteúdo que uma pessoa escreveu ou alterou permanece, e assim faz um documento adicionado a partir dele.

Um documento adicionado a partir de um tópico chega a todos a quem os agentes de sua base de conhecimento respondem, de modo que antes de ele ser adicionado o conteúdo é verificado quanto a dados pessoais e quanto a qualquer tal número ou código que ele repete das perguntas, respostas ou comentários do tópico, a menos que um arquivo de contexto dos agentes do tópico também o declare. O que é encontrado é mostrado no tópico, e a adição aguarda a sua confirmação. A entrada de auditoria registra quanto foi sinalizado e que foi confirmado, não o quê. O documento permanece quando o tópico, a pessoa que o adicionou ou uma pessoa cuja pergunta o moldou é excluída: uma pessoa verificou e confirmou o que ele diz.

Uma pergunta lida a partir de uma resposta é mantida do mesmo modo que uma busca: ela contém a pergunta da pessoa e vai com sua execução e sua conversa. Uma lida a partir de uma resposta de avaliação contém a pergunta do caso, e vai, com seu veredito, quando as cópias do caso em resultados de avaliação são apagadas. Verificar respostas envia perguntas, respostas e comentários de avaliação negativa ao provedor do modelo do classificador.

O que é lembrado de cada resposta lida é seu veredito, a execução do classificador e sua razão de uma sentença, que vai com a resposta e é limpa quando a pessoa que perguntou é apagada. A razão é mostrada somente a alguém que pode ver o agente que respondeu. Ela pode mencionar as instruções do agente ou um de seus arquivos de contexto — por nome, nunca o que eles dizem — a alguém que não pode ler aquele arquivo. Uma resposta cuja execução foi excluída não diz mais quem perguntou, de modo que sua razão permanece até que a conversa da resposta vá.

## O que lacunas ainda não detectam { #limits }

Respostas são lidas somente quando alguém as verifica, e somente dos últimos 30 dias. Execuções pela API HTTP não mantêm nenhuma resposta, de modo que uma pergunta feita lá se torna uma lacuna somente quando sua busca falhou. Uma resposta avaliada negativamente sem um comentário é lida pelo que o agente disse, não pela avaliação.

Nomes não são retirados do que o redator lê, nem sinalizados em conteúdo a adicionar: nada aqui reconhece um nome. Verifique um rascunho quanto a eles antes de adicioná-lo.

Um rascunho salvo abre como um documento legível. Escolha **Edit document** para alterar seu título ou conteúdo, depois **Read document** para revisar aquelas edições sem perdê-las. Detalhes de recuperação estão disponíveis sob a explicação de cada pergunta.
