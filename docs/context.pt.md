---
source_sha: "c1cc038d6618"
---

# Arquivos de contexto { #context-files }

Um **arquivo de contexto** é um item de conhecimento permanente escrito uma vez e anexado a
muitos agentes: um glossário, uma voz de marca, uma matriz de escalonamento, a lista de
produtos que você realmente vende.

Se você escreveu um `AGENTS.md` para um agente de codificação, esta é a mesma ideia com
a mesma forma — um arquivo Markdown que diz como as coisas são feitas aqui, mantido ao lado
do trabalho em vez de dentro de um prompt. A diferença é quem o lê: um
`AGENTS.md` em um repositório é lido por qualquer ferramenta que por acaso o abra, e um
arquivo de contexto aqui é anexado aos agentes que você escolhe, versionado com eles, e
editável pela pessoa que realmente sabe a resposta.

É a resposta a um problema que toda empresa encontra ao chegar ao seu terceiro agente — os mesmos
três parágrafos colados em três conjuntos de instruções, e depois editados em um
deles.

No Builder do agente, **Context → New context file** (Contexto → Novo arquivo de contexto) cria um arquivo diretamente no painel de capacidades e o anexa ao rascunho atual, habilitando Context. Você pode então escolher como esse agente o usa. Publicar continua sendo um passo separado. A criação exige permissão para editar tanto o agente quanto arquivos de contexto.

## Onde ele fica entre skills e conhecimento { #where-it-sits-between-skills-and-knowledge }

Três coisas colocam texto diante de um modelo, e escolher errado é a causa habitual
de um agente que ou ignora o que lhe foi dito ou não lê nada.

| | Ele contém | O modelo o vê |
|---|---|---|
| **Arquivo de contexto** | Fatos permanentes, pequenos e estáveis — um glossário, um guia de tom, um organograma | Sempre, ou sob demanda — você escolhe |
| **[Skill](skills.md)** | Um procedimento para um tipo de tarefa — como tratar uma requisição de reembolso | Quando o modelo decide que aquela tarefa é o que está acontecendo |
| **[Coleção de conhecimento](file-processing.md)** | Um corpus grande demais para ler — cada documento de política, cada ticket | Apenas os trechos que uma busca retorna |

A regra prática: **se é curto e sempre relevante, é um arquivo de contexto.
Se é longo, é conhecimento. Se é um procedimento, é uma skill.**

A página **Context** mostra a abertura de cada arquivo em seu cartão. `GET
/api/v1/context` a retorna como `excerpt`: algumas linhas delimitadas, nunca o corpo inteiro.

## Dois modos, e a diferença é custo { #two-modes-and-the-difference-is-cost }

Cada arquivo de contexto anexado tem um modo nas configurações da capacidade **Context** do agente. O mesmo arquivo compartilhado pode ser injetado para um agente, vinculado para outro, ou desligado para um terceiro.

Em salas, o agente e seus delegados podem usar arquivos de contexto vinculados apenas sob demanda. Mesmo arquivos definidos como `inject` ficam fora do prompt inicial. Listar nomes e descrições e ler um arquivo exigem, cada um, aprovação separada de um membro da sala com direitos de aprovação. Se a ferramenta de leitura do agente estiver desligada, esses arquivos ficam indisponíveis em salas.

=== "`inject` — sempre lá"

    O corpo vai para o modelo a cada turno, sem uma chamada de ferramenta. Ele vai com
    autoridade `user`, abaixo das próprias instruções do agente: o agente o segue
    onde ele não conflita com elas
    ([autoridade de instrução](security.md#instruction-authority)).

    Use-o para coisas que o agente nunca deve errar: como seus produtos são
    chamados, para quem escalar, como se referir à empresa.

    **Ele é lido em cada único turno**, então faz parte do custo de cada
    mensagem. Mantenha arquivos injetados curtos.

=== "`link` — ler sob demanda"

    O corpo fica fora do prompt e é exposto por meio de uma ferramenta. O modelo
    o lê apenas quando decide que o arquivo é relevante, escolhendo a partir do nome
    e de uma descrição de uma linha que você escreve.

    Use-o para referência que importa às vezes: uma política raramente necessária, uma
    variação regional, uma lista longa.

    Não custa nada em turnos que não precisam dele, e nada se o modelo
    nunca olhar — que também é o risco.

!!! tip "Escreva a descrição para um modelo, não para uma pessoa"

    Um arquivo vinculado é escolhido apenas a partir de seu nome e descrição. "Política de
    devoluções" diz a um modelo menos do que "quando um cliente pode devolver um item, os
    limites de tempo, e as três exceções" — e a diferença é se o
    arquivo algum dia é aberto.

## Anexá-los a um agente { #attaching-them-to-an-agent }

Arquivos de contexto são de uma organização, não de um agente. Você escreve um, e qualquer
número de agentes se vincula a ele.

Ligue a capacidade **Context** no agente, depois vincule os arquivos que ele deve
ter. Editar o arquivo depois muda o que cada agente vinculado sabe **em sua
próxima execução** — sem republicar, em nenhum deles.

Esse é todo o ponto, e a coisa com a qual ter cuidado: uma alteração em um
arquivo injetado é uma alteração em cada agente que o carrega. Trate-o como o texto
compartilhado, estrutural, que ele é.

No Builder, cada arquivo selecionado tem **Use in this agent** (Usar neste agente) e um seletor de modo. Essas configurações pertencem ao rascunho do agente e entram em vigor quando publicadas. O editor da biblioteca só altera conteúdo e descrição compartilhados; seu formato segue o nome do arquivo. Versões existentes de agente sem overrides por arquivo mantêm seu modo e disponibilidade anteriores.

A capacidade também controla se sua ferramenta de leitura está disponível. Desligar a ferramenta de leitura
significa que apenas arquivos injetados chegam ao modelo e nada é lido sob demanda — uma
escolha razoável quando você quer as entradas de um agente inteiramente previsíveis.

Você também pode começar a partir do arquivo: **Adicionar a um agente** em seu cartão o adiciona ao
rascunho do agente com a capacidade Context ligada, e o cartão diz quais
agentes já o carregam. Uma base de conhecimento tem a mesma ação em sua própria página.

## Alterações que o assistente propõe { #changes-the-assistant-proposes }

**Improve with the assistant** (Melhorar com o assistente), no editor de um arquivo, pede ao
[assistente de autoria](authoring.md#context-files) um corpo melhor, escrito a partir
das execuções dos agentes que leem o arquivo. O que ele propõe não é aplicado: isso
aguarda acima da lista na página Context, com o porquê, as execuções nas quais se apoia, e
os agentes vinculados ao arquivo.

Aplicá-lo é o mesmo que editar o arquivo à mão — no ar na hora para cada
agente cuja versão publicada lê o arquivo — então **Check with evals** (Verificar com avaliações) vem
primeiro, em um daqueles agentes. Ao lado de **Aplicar** a alteração diz o que aplicar
faz: cada agente e ambiente para o qual ela entra no ar, os conjuntos de avaliação que ela enfileira,
e as proteções que a verificam apenas na próxima promoção do agente. Um arquivo
que alguém editou depois que a alteração foi proposta recusa a alteração; a edição
nunca é sobrescrita.

Pedir ao assistente de novo reescreve a alteração aguardando em vez de adicionar uma
segunda. Uma decisão registra a versão da alteração que você leu, então de duas tomadas
ao mesmo tempo só uma conta, e uma página aberta antes da reescrita é recusada com
"The proposal changed since you opened it" (A proposta mudou desde que você a abriu) até você revisar a nova versão. Uma
alteração que diz o que o arquivo já diz não é proposta de forma alguma.

Qualquer edição em um arquivo — aplicada ou feita à mão — e apagá-lo enfileiram os conjuntos de avaliação
que executam quando uma dependência muda, para cada agente que o lê, e
aplicar uma alteração avisa os proprietários daqueles agentes.

## Acesso { #access }

Um arquivo de contexto tem um proprietário e uma visibilidade, como qualquer outro recurso aqui, e
`context:view` controla a leitura do catálogo. Um arquivo que alguém não recebeu em concessão
é um arquivo que essa pessoa não pode vincular, e as [mesmas três camadas](permissions.md) decidem
isso como em qualquer outro lugar.

Qualquer coisa genuinamente secreta não vai em um — um arquivo de contexto é texto que um agente
lê em voz alta quando recebe a pergunta adequada. Credenciais pertencem ao
[cofre (vault)](secrets.md).

Os editores de um arquivo veem nele o texto que corresponde a um padrão de ataque conhecido, no
editor do arquivo e em uma alteração aguardando nele. O aviso não bloqueia nada. Veja
[avisos de padrão](security.md#pattern-warnings).

## Recapitulação { #recap }

- Um arquivo de contexto é **conhecimento permanente escrito uma vez, vinculado a muitos agentes**.
- **`inject`** está sempre no prompt e custa em cada turno; **`link`** é
  lido sob demanda e não custa nada até ser.
- Um arquivo vinculado é escolhido por sua **descrição**, então escreva isso para o modelo.
- Editar um arquivo atualiza **cada agente vinculado em sua próxima execução**, sem nada
  republicado.
- Curto e sempre relevante → contexto. Longo → [conhecimento](file-processing.md).
  Um procedimento → [uma skill](skills.md).
