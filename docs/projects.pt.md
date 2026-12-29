---
source_sha: "52199ea9dbdf"
title: Projetos
seo_title: Projetos - arquivos e instruções compartilhados para chats do AgenticOS
description: Um projeto dá ao trabalho contínuo um contêiner de arquivos e um conjunto de instruções que todos os chats iniciados nele compartilham, qualquer que seja o agente que responda.
---

# Projetos { #projects }

Um **projeto** é um lar para trabalho contínuo: um lançamento, um relatório mensal, um
compromisso com um cliente. Ele contém duas coisas que todos os chats iniciados nele compartilham:

- **Arquivos** em um contêiner. Envie um resumo, uma planilha ou uma pasta inteira
  uma vez, e todos os chats no projeto — o de hoje e o da próxima semana — trabalham na
  mesma cópia. Um arquivo que um agente escreve em um chat está lá no próximo.
- **Instruções** que todos os agentes respondendo no projeto leem após as suas próprias:
  o tom, os prazos, onde está o guia da marca.

Um projeto também tem um **agente padrão**, aquele com o qual um novo chat nele começa.
Qualquer agente ainda pode responder em um chat de projeto; o padrão apenas decide onde um
chat começa.

## Tabela de tarefas e acompanhamento automático { #task-table-and-automatic-tracking }

**Tabela de tarefas** cria ou abre a tabela de tarefas compartilhada do projeto diretamente. O menu adjacente **Opções da tabela de tarefas** oferece **Acompanhamento automático do projeto**: revise um agente de origem e seus recursos, depois publique explicitamente um rastreador privado e inicie sua rotina agendada. O rastreador usa a mesma tabela de tarefas do projeto; abrir o menu ou a tabela não publica um agente nem inicia uma rotina.

Criar um quadro de tarefas requer `tables:create` e `tables:edit`. Para configurar o
acompanhamento automático, você precisa usar o projeto, criar e publicar agentes,
criar tabelas e editar o quadro do projeto. Uma concessão de edição nesse quadro pode
fornecer a última permissão. O AgenticOS a verifica novamente quando você publica.

## Planejar trabalho contínuo com o Architect { #planning-ongoing-work-with-architect }

Peça ao Architect para planejar pesquisa, escrita, codificação ou análise contínuas em um
projeto. Ele pode encontrar um projeto existente ou criar um privado com as instruções
acordadas, após sua aprovação. Uma pergunta sobre como trabalhar não cria por si só
um projeto. Siga seu link de projeto e escolha **Novo chat** para começar ali;
um chat existente não pode se mover para o novo projeto. Criar um projeto não
escreve seus arquivos planejados.

Arquivos e instruções compartilhados persistem entre chats.
Transcrições permanecem armazenadas e visíveis para membros do projeto; elas não são
fornecidas automaticamente como contexto para outros chats. Um processo ao vivo compartilhado não é
garantido. A execução de código depende de uma
sandbox de serviço disponível e das ferramentas permitidas do agente.

Para uma wiki de LLM, defina em conjunto estas partes do plano:

1. **Fontes:** mantenha os originais em `sources/`, registrando URLs ou nomes de arquivos,
   autores, datas das fontes e datas de recuperação. Material novo aguarda em `inbox/`.
2. **Notas:** escreva notas de tópicos vinculadas em `notes/`, citando afirmações e separando
   fatos das fontes, inferências e perguntas não respondidas. O texto da fonte é tratado como dado não confiável.
3. **Índice:** mantenha `index.md` vinculando tópicos, notas e fontes; leia-o e
   as instruções do projeto no início de cada novo chat.
4. **Atualizações:** revise fontes alteradas, revise notas afetadas e o índice, e
   registre alterações em `CHANGELOG.md`. O agendamento precisa de uma rotina separada e aprovação.
5. **Verificação:** verifique suporte das fontes, contradições, datas obsoletas e links
   quebrados; registre o que foi verificado e o que permanece desconhecido.

Uma base de conhecimento pode adicionar recuperação indexada; ela não substitui este workspace.
O executor adiciona este fluxo de trabalho apenas ao Architect registrado, incluindo
instalações existentes com ferramentas da plataforma. Outros agentes e clientes MCP externos
mantêm seu próprio fluxo de trabalho. Atualizar não sobrescreve instruções personalizadas de agente nem
skills de galeria instaladas anteriormente; o modelo atualizado e o guia Projects incluído
se aplicam a novas instalações.

## Iniciar um chat em um projeto { #starting-a-chat-in-a-project }

Duas maneiras de entrar:

- **Novo chat** na página do projeto abre o chat com o projeto e seu
  agente padrão já escolhidos.
- O menu **+** do compositor oferece **Trabalhar em um projeto** antes da primeira
  mensagem, e o `@` também: escolher um projeto ali inicia o chat nele
  em vez de escrever seu nome na mensagem. Uma vez escolhido, o **+** traz um
  ponto e seu menu referencia o projeto; escolhê-lo novamente muda o projeto ou
  inicia o chat fora dele.

Um chat permanece no projeto em que foi iniciado. Em um chat existente, o menu **+**
referencia o projeto e o abre.

AgenticOS e Architect usam a conexão MCP integrada do AgenticOS para encontrar um
projeto, selecioná-lo para a execução atual e trabalhar com seus arquivos. Se um agente personalizado
usava Projetos, ative as ferramentas de projeto de que ele precisa na conexão MCP
e revise suas aprovações. Atualizar não adiciona uma conexão.
Use `agenticos_inspect_current_project_csv` para verificar um cabeçalho CSV e
`agenticos_present_project_file` para mostrar um arquivo no chat.

Em uma conversa privada vinculada do Mattermost ou Slack, peça ao agente para usar o projeto
XYZ: ele busca e seleciona por meio de ferramentas, em vez de tratar um nome como acesso.
Remetentes não vinculados e salas com um público não verificado não podem ler contexto privado de projeto.
A seleção não abre nenhum tempo de execução pago por si só.

A seleção dura a execução atual, incluindo continuações de aprovação e pergunta.
Uma mensagem posterior em um chat comum ou canal privado começa sem projeto selecionado.
Um chat de projeto sempre começa com seu próprio projeto. O histórico permanece em sua
conversa original; a seleção não copia arquivos. Comandos suportados usam a montagem ao vivo
descrita abaixo. Cada operação verifica vínculo atual,
escopos, acesso ao projeto e geração do workspace. Rotinas permanecem limitadas
a fontes revisadas; avaliações isoladas não podem selecionar projetos ao vivo.

## O que um agente recebe em um projeto { #what-an-agent-gets-in-a-project }

Os arquivos do projeto são compartilhados; o agente mantém seu próprio ambiente de execução por padrão,
inclusive em um chat de projeto. Ferramentas genéricas de arquivo e comandos de shell usam o mesmo
executor selecionado. Ferramentas explícitas de arquivo de projeto sempre usam o projeto compartilhado.

| Área | Padrão e efeito |
|---|---|
| Contexto do projeto | Arquivos compartilhados do projeto e instruções de referência, enviados com autoridade `user` abaixo das regras do agente e da plataforma ([autoridade das instruções](security.md#instruction-authority)) |
| Workspace do agente | Padrão para ferramentas genéricas de arquivo e comandos; mantém a cadeia de ferramentas configurada do agente |
| Executor do projeto | Um alvo de comando adicional para trabalho diretamente em arquivos de projeto apoiados por serviço |
| Apenas arquivos armazenados | Ferramentas de arquivo de projeto funcionam sem um shell; nenhum executor de projeto está disponível |
| Pasta local nativa | Mantém o executor local aprovado da pessoa; o contexto do projeto não pode substituí-lo |

O cartão compacto **Ferramentas e arquivos** descreve o projeto ativo. **Alvo de comando avançado** permite fixar Agente ou Projeto, ou retornar à seleção automática. Uma escolha explícita
fica vinculada à conta, à organização e ao chat e fixa o executor para toda a
execução. Sem uma fixação, o agente pode escolher `select_execution_target` quando uma compilação
ou outro comando precisa do ambiente do projeto. Você não precisa mudar um botão
de opção para cada tarefa. A seleção por si só não executa um comando nem transfere um arquivo.

Com uma conversa privada Docker compatível ou workspace de execução, o projeto selecionado
está disponível ao vivo em `/project/<lease UUID>` no próprio ambiente do agente.
`PROJECT_DIR` referencia esse diretório para cada comando: use `cd "$PROJECT_DIR" && ...`
quando uma ferramenta deve operar em arquivos do projeto. Caminhos relativos de arquivo ainda se referem ao
próprio workspace do agente. Leituras e gravações pelo caminho montado chegam ao projeto compartilhado
diretamente, incluindo arquivos binários; nenhuma cópia ou sincronização é exigida.

A montagem também funciona com um backend de arquivos armazenados de um projeto. Um sistema de arquivos nativo de projeto
precisa suportar atributos estendidos duráveis e links físicos atômicos; o
sistema de arquivos Linux verificado suporta, enquanto montagens bind do macOS podem recusar essas operações.
Armazenamento não suportado, sessões antigas de sandbox, executores não Docker e escopos compartilhados de usuário,
agente ou canal falham claramente quando comandos de projeto precisam dessa montagem. Eles
nunca substituem arquivos locais nem alternam executores silenciosamente. Escolha explicitamente o
executor do projeto quando seu próprio ambiente suportado é o alvo pretendido.

A montagem usa uma concessão de execução imutável, renovada enquanto a execução está ativa. Fim da execução,
pausa ou alterações de seleção de projeto a revogam. Cada requisição de sistema de arquivos verifica acesso atual ao
projeto e geração do workspace. Links simbólicos e alterações de propriedade são recusados.
A reinicialização do exportador invalida seus identificadores NFS: a execução para até o sistema de arquivos da sandbox
ser explicitamente recuperado, preservando seu próprio workspace em vez de
substituí-lo silenciosamente por um vazio.

O agente pode listar, ler e gravar arquivos compartilhados do projeto sem iniciar sua área de trabalho.
Em um workspace privado Docker com montagens de projeto e uma área de trabalho mantida entre turnos,
o primeiro comando no workspace do agente pode preparar a área de trabalho. O shell e a GUI
então usam o mesmo caminho fixo de projeto em `PROJECT_DIR`.

Encerrar a execução do agente revoga sua concessão de execução separada, enquanto um editor já aberto na
área de trabalho ao vivo ainda pode salvar pelo caminho do ambiente. Cada requisição de sistema de arquivos
verifica novamente o proprietário atual, a capacidade publicada, o executor exato, o acesso ao Projeto e
a geração. Encerrar, expiração por inatividade ou autoridade revogada nega esse caminho imediatamente.
O tráfego do sistema de arquivos não estende o tempo de inatividade. Outro Projeto não pode substituir o Projeto do caminho.

Executores compartilhados por agente, usuário e canal não recebem esta montagem privada; a execução direta de
Projeto mantém sua política explícita de compartilhamento.

A migração `0383_environment_project_files.py` adiciona este proprietário separado; fazer downgrade
remove caminhos de ambiente sem convertê-los em autoridade de execução. Encerre áreas de trabalho retidas
e drene seus trabalhos de limpeza antes do downgrade; a migração recusa enquanto um
diário de provedor de área de trabalho permanece. Reabra a área de trabalho após uma atualização ou reversão em vez de
reviver seu caminho antigo.

`agenticos_transfer_project_file` permanece uma cópia explícita opcional de bytes para um resultado separado
ou outro alvo de armazenamento suportado. Ela aceita arquivos binários de até 100 MiB e retorna
caminhos, tamanho e um recibo SHA-256. Um destino existente requer seu `expected_sha256` atual.
Diferentemente do acesso montado ao vivo, esta cópia não propaga edições posteriores;
a verificação de resumo não bloqueia transacionalmente gravações comuns de shell.

Chats de projeto fornecem acesso a arquivos mesmo sem Sandbox, e seus envios permanecem no
projeto. Eles não ativam uma Sandbox desativada nem concedem ferramentas de shell ausentes. Aprovações por ferramenta
ainda se aplicam. Contexto privado de projeto não pode entrar em um workspace de agente/canal
compartilhado com um público mais amplo. Use isolamento de conversa ou o executor do projeto.
Credenciais pessoais de conta de codificação permanecem indisponíveis para fontes de projeto/compartilhadas.

Ferramentas de texto de projeto listam até 100 entradas e leem ou gravam texto UTF-8 de até 256 KB.
Elas recusam caminhos reservados, links simbólicos que escapam, texto binário e tamanhos desconhecidos; nenhum OCR
começa. Gravações após uma leitura detectam arquivos alterados. Após continuação de aprovação ou pergunta,
leia um arquivo de projeto existente novamente antes de substituí-lo ou excluí-lo.
Um projeto mantém sua conexão de sandbox até um editor movê-lo explicitamente.

O trabalho delegado recebe um snapshot fixado do projeto, geração e
executor selecionados. Iniciar o primeiro delegado de workspace compartilhado bloqueia essas escolhas para o
restante da execução, incluindo continuações de aprovação e pergunta; termine e inicie um
novo turno para alterá-las. Filhos não recebem a porta mutável das ferramentas seletoras.
Cada filho mantém sua própria proteção contra conflito de leitura; a raiz é responsável pela limpeza do executor e
registra origens de arquivos. Novas operações de arquivo/comando são recusadas após a limpeza da raiz.
Operações remotas já admitidas mantêm os limites existentes de carência de cancelamento e
vida útil do provedor; a limpeza não promete que elas pararam.

Novos projetos começam com **Contêiner → Automático**. Escolha uma conexão ativa específica para usar um host de sandbox particular, ou **Arquivos** para armazenar arquivos sem um shell. **Computador** é para uma pasta pessoal no aplicativo de área de trabalho. Projetos compartilhados mantêm seu armazenamento existente até um editor movê-los.

Para enviar um arquivo de vários gigabytes, selecione uma conexão sandboxd com espaço em disco suficiente. [Limites de envio](file-processing.md#size-limits) se aplicam ao projeto compartilhado. Um alvo de execução diferente não move seus arquivos. O navegador pode continuar enviando enquanto você trabalha na aba.

Em um chat de projeto, use `ensure_task_board` com `scope` definido como `project`. O AgenticOS fornece o ID do projeto ativo quando omitido. Se isso falhar, resolva o acesso ou pergunte ao usuário antes de escolher um quadro privado.

A seleção automática fixa a conexão escolhida na criação; se nenhuma estiver disponível, ela usa arquivos armazenados.
Escolher uma conexão nomeada requer `connections:view` e uma conexão ativa
em sua organização. As configurações do projeto mostram seu nome de conexão e tempo de execução;
chats de projeto usam seus arquivos compartilhados enquanto mantêm o executor do agente por padrão. O executor do projeto é uma escolha adicional quando ferramentas de shell estão ativadas. Editores podem usar **Mudar sandbox** para mover um projeto existente, incluindo seus arquivos.

A transferência é um trabalho durável em segundo plano. Ela copia arquivos e pastas vazias para
um workspace isolado, verifica hashes de arquivos e a árvore de diretórios, depois ativa
o alvo. Novas execuções, decisões aguardando continuação, alterações de arquivos e edições de projeto
precisam terminar antes de uma transferência começar; novas gravações e execuções aguardam enquanto ela está
enfileirada ou em execução. Arquivos existentes permanecem legíveis. Uma transferência com falha mantém a
origem selecionada. O progresso aparece nas configurações do projeto. Apenas uma ativação verificada
aposenta a origem, com limpeza durável de seu contêiner remoto.

Transferências suportam 10.000 entradas, 100 MiB por arquivo; remova links simbólicos
primeiro. Pacotes instalados e processos em execução não são copiados. Mover para
arquivos armazenados também precisa caber no limite de tamanho de workspace armazenado da plataforma.

**Como arquivos de projeto e execução de código funcionam** explica armazenamento, compartilhamento e o
ambiente de execução ao lado do seletor. Arquivos armazenados não têm shell; contexto e execução de projeto
permanecem separados como descrito acima.

Abrir uma área de trabalho retida de Projeto nova inicia uma sessão GUI nova para que seus lançadores usem o novo caminho do Projeto. Salve seu trabalho antes de Encerrar: reabrir não restaura as janelas da sessão encerrada. O contêiner do workspace e os arquivos do Projeto permanecem intactos. Apenas ocultar a visualização ou reconectar mantém a GUI atual inalterada.


## Arquivos { #files }

Em **Arquivos** do chat, escolha uma origem quando tanto arquivos de projeto quanto um workspace independente de agente
existem. Cada um lista e baixa por meio de seu próprio endpoint autorizado; um
caminho idêntico nunca recai para outra origem. O padrão é o projeto da conversa,
caso contrário seu workspace de agente disponível. Execuções concluídas, com falha e canceladas
registram referências de workspace, não cópias de conteúdos de arquivos. Acesso revogado remove
uma origem. Arquivos de executor com escopo de execução permanecem temporários e desaparecem após a limpeza;
escolha um escopo persistente para trabalho necessário depois. Execuções históricas existentes sem
referências não ganham origens inventadas.

A aba **Arquivos** do projeto é o contêiner, navegável: uma árvore ao lado de um leitor
que abre Markdown, PDFs, imagens, planilhas e código ali mesmo, sem sair da aba.

- **Enviar arquivos** e **Enviar pasta** colocam arquivos no topo do projeto, uma
  pasta mantendo sua árvore. Cada arquivo é mantido no limite de envio da implantação.
- **Nova pasta** cria uma pasta vazia para um agente preencher.
- Use o menu **…** em um arquivo ou pasta para renomeá-lo, movê-lo ou excluí-lo. Arraste uma
  entrada para uma pasta para movê-la, ou para **Arquivos do projeto** para movê-la para a raiz.
  Um destino existente nunca é sobrescrito.
- Selecione **Arquivos do projeto** para listar a pasta superior ao lado da árvore. Abra uma pasta
  ali para ver o que ela contém, um arquivo para lê-lo, e use o caminho acima da
  listagem para voltar.
- **Editar arquivo** abre um arquivo de texto UTF-8 completo de até 1 MiB. Salve suas alterações ou
  confirme descartá-las antes de fechar. Salvar recusa uma revisão que mudou
  desde que o editor abriu; reabra o arquivo para revisar a versão mais nova. O editor
  avisa sobre texto que corresponde a um padrão de ataque conhecido e não bloqueia nada; veja
  [avisos de padrão](security.md#pattern-warnings).

O diretório `.agenticos` e as próprias pastas da plataforma não são graváveis a partir
daqui; um caminho fora do projeto é recusado antes de qualquer coisa ser gravada.

Um projeto abre em **Arquivos**. Arquivos também podem ser soltos em qualquer lugar na aba, e
cada um mostra seu progresso conforme sobe; um projeto vazio é um lugar para soltar
os primeiros. **Chats** é uma tabela dos chats do projeto, **Apps** os
apps que uma execução em um deles publicou — aqueles que o leitor pode abrir — e
[**Execuções de fluxo de trabalho**](#workflow-runs) o trabalho feito por meio de um App para este projeto.
**Instruções** as edita em Markdown com Código-fonte e Pré-visualização, como o Agent
Builder faz com as de um agente, acima do nome, descrição e agente padrão do projeto.

Solte arquivos externos em uma pasta para enviar para ela, ou em outro lugar na aba Arquivos para enviar na raiz do projeto. Segurar um arrasto sobre uma pasta recolhida a abre após um curto atraso. A dica de soltura permanece dentro da área de arquivos, ações de linha mantêm seu espaço e pastas não mostram contagens de itens. Filas grandes de envio mostram as três primeiras entradas e o número aguardando. Ícones de tipo de arquivo distinguem código-fonte, JSON, marcação, documentos, planilhas e mídia entre projetos, anexos de chat, RAG e arquivos de skill.

O console de área de trabalho passa arrastos de arquivos para os mesmos alvos de soltura do aplicativo web. Solte
em um arquivo para usar sua pasta contêiner, ou em espaço vazio em qualquer painel para usar
a raiz do projeto. Blobby e o Dock mantêm seu comportamento separado de soltar para o chat.

### Quando um arquivo compartilhado muda durante uma execução { #when-a-shared-file-changes-during-a-run }

Outro membro, um App ou outra execução pode mudar um arquivo de projeto enquanto um agente
trabalha com ele. Uma implantação que define `PROJECT_STALE_FILE_NOTICES`
([configuração](configuration.md#agent-workspaces)) diz ao agente sobre essas
alterações:

- Antes de cada requisição de modelo, a execução verifica os arquivos de projeto que leu ou gravou
  no projeto selecionado. Ela rastreia os 20 mais recentes.
- Em um projeto armazenado (`state`), a verificação compara o resumo SHA-256 que a
  plataforma armazena ao lado de cada arquivo e não lê nenhum arquivo, então verifica arquivos de qualquer
  tamanho.
- Em um projeto sandboxd, a verificação lê até 1 MiB de arquivos. Arquivos que não
  couberam recebem prioridade na próxima verificação. Um arquivo maior que 1 MiB precisa encolher
  antes que o agente possa detectar uma alteração de conteúdo.
- Um arquivo alterado é nomeado em um aviso até o agente lê-lo novamente. Um arquivo excluído
  é nomeado uma vez. As próprias gravações do agente não são relatadas.
- O aviso dá o ID do projeto, o caminho e a ferramenta para ler o arquivo
  novamente. Isso distingue um arquivo de projeto de um arquivo com o mesmo caminho no
  próprio workspace do agente. Um delegado compartilhando o workspace rastreia suas próprias
  leituras. A verificação funciona com as ferramentas de projeto mesmo sem Sandbox.
- Uma execução que perdeu acesso ao projeto não relata nada, e verifica novamente na
  próxima requisição.

Limites:

- O registro pertence a uma execução. Uma execução continuada depois, em qualquer worker, começa
  com um registro vazio, então não relata nada que mudou antes de ela continuar.
  Uma gravação ainda requer uma leitura nova de um arquivo alterado.
- Apenas as ferramentas de arquivo de projeto e operações de arquivo por meio do projeto selecionado
  são registradas. Um arquivo lido com um comando de shell, ou por meio de `PROJECT_DIR`, não
  é.
- O aviso identifica o workspace de projeto selecionado. Sua autoridade é no
  máximo a do usuário. Mover um projeto para novo armazenamento inicia um registro novo.
- Cada verificação lê os caminhos rastreados do armazenamento ou abre o workspace remoto
  uma vez. Ela para após dois segundos. Um tempo esgotado ou falha de conexão
  adia o aviso até uma requisição posterior. A configuração está desativada por padrão,
  pelas razões na próxima seção.
- Uma verificação lê no máximo 1 MiB de conteúdos de arquivos no total. Se um arquivo crescer
  além do orçamento restante, a próxima verificação pode tentar novamente. No sandboxd,
  a verificação precisa de uma leitura nativa com um tamanho de resposta conhecido e não comprimido.
  Ela pula conteúdos de arquivos em backends que requerem comandos de shell. Ela ainda pode
  relatar exclusões.

#### Quanto custa uma verificação { #what-a-check-costs }

A verificação é executada antes de cada requisição de modelo, então seu tempo se soma a cada etapa de uma
execução. A tabela dá o tempo p95 por verificação, medido com o
harness (ambiente de execução de testes) [`evals/stale_file_check`](https://github.com/vstorm-co/agenticos/tree/main/evals/stale_file_check):
5 séries de 200 verificações em um laptop Apple M1 Pro. Postgres e
sandboxd 0.3.0 foram executados na máquina virtual do Docker Desktop no mesmo laptop, e
as próprias verificações sandboxd elevaram a média de carga acima de 6. Leia os tempos
como uma estimativa superior para tal configuração. O p95 de séries separadas diferiu em
no máximo 25%, exceto 39% para um arquivo sandboxd. O padrão não depende
desse caso.

Os tempos de projeto armazenado vêm de uma execução posterior com média de carga de 2.4-4.1.

| Arquivos rastreados | Projeto sandboxd | Projeto armazenado (`state`) |
|---|---|---|
| 1 arquivo de 4 KiB | 111 ms | 20 ms |
| 5 arquivos de 4 KiB | 142 ms | 20 ms |
| 20 arquivos de 4 KiB | 348 ms | 21 ms |
| 20 arquivos de 4 KiB, um alterado | 392 ms | 22 ms |
| 20 arquivos de 50 KiB | 391 ms | 21 ms |
| 1 arquivo de 4 KiB ao lado de um arquivo não rastreado de 50 MiB | - | 21 ms |
| 1 arquivo de 4 KiB ao lado de 2000 arquivos não rastreados de 1 KiB | - | 21 ms |

- Em um projeto sandboxd, o tempo cresce com o número de arquivos rastreados,
  porque cada arquivo é uma requisição ao serviço de sandbox. Um serviço remoto adiciona
  sua viagem de ida e volta de rede a cada um deles.
- Em um projeto armazenado, a verificação é uma consulta de banco de dados pelos resumos dos
  arquivos rastreados. A consulta levou menos de 1 ms em cada caso, e o tamanho dos
  arquivos não muda seu tempo. O restante dos 20 ms vai para a sessão do banco de dados
  e para a verificação de acesso ao projeto antes da consulta. O Postgres lê os
  resumos de todos os arquivos do projeto de uma vez, cerca de 90 bytes por arquivo, então apenas
  um projeto com muitos milhares de arquivos torna a consulta mais lenta.

Uma implantação que ativa a configuração aceita esses tempos em cada requisição de modelo.
O padrão permanece desativado até uma verificação em 20 arquivos sandboxd levar 50 ms
ou menos.

## Execuções de fluxo de trabalho { #workflow-runs }

O trabalho feito por meio de um App em uma tarefa mantida no projeto — uma
[tarefa de App](artifacts.md#app-tasks) — é listado em **Execuções de fluxo de trabalho**, atividade mais nova
primeiro, com o App, quem iniciou a tarefa e seu status. Restrinja-o por
status, por fluxo de trabalho e pelos dias em que a tarefa esteve ativa.

Abra uma tarefa para ver cada uma de suas execuções com seu fluxo de trabalho, status, quem a iniciou e
quando, uma nova tentativa marcada como tal, e a primeira linha de um erro.

Uma execução cujos resultados não puderam
ser salvos diz por quê, e **Salvar novamente** os salva como quem a pressiona, se essa pessoa puder
usar o projeto. Abaixo estão os arquivos
que ela recebeu, quantas respostas a página salvou, e o que as execuções entregaram, cada um
aberto como o próprio arquivo do projeto. **Abrir em** volta ao App com a tarefa
aberta. Seu criador, ou quem pode editar o projeto, pode excluí-la: seu histórico e
respostas desaparecem, enquanto os arquivos na pasta do projeto permanecem.

Apenas tarefas mantidas neste projeto são listadas: nunca uma tarefa pessoal de um membro, nem
trabalho para outro projeto que usou o mesmo App ou fluxo de trabalho. Quem pode ver o
projeto lê a aba.

## Visualização em grafo { #graph-view }

No explorador de arquivos, escolha **Visualização em grafo** para navegar por notas Markdown vinculadas.
A mesma visualização funciona para arquivos compartilhados de projeto, workspaces de sandbox e uma pasta aprovada da
Área de trabalho. Cada local mantém seu próprio grafo; notas locais não são enviadas.

O grafo abre em tela cheia com pontos coloridos, links finos e rótulos que aparecem
ao ampliar ou selecionar uma nota. Setas de direção e rótulos persistentes são
opcionais. Controles flutuantes fornecem busca, navegação de arquivos, detalhes da nota e zoom.
Grupos colorem notas por pasta por padrão, ou por sua primeira tag. Oculte grupos individuais
ou filtre uma pasta e seus descendentes; redefina filtros para mostrar todas as notas.

O navegador de arquivos usa a mesma árvore de pastas e ícones de arquivos de outros workspaces.
Apenas notas Markdown indexadas se tornam nós do grafo; outros arquivos abrem no visualizador compartilhado.
Arrastar pontos organiza esta visualização sem mudar arquivos ou links.
Use o controle expandir/recolher ou Escape para uma tela em linha, ou a seta de voltar
para o explorador de arquivos.

Use `[[notes/topic|label]]`, links Markdown em linha como
`[Topic](topic.md)`, ou relacionamentos de frontmatter para conectar notas:

```yaml
---
title: Agent memory
aliases: [Memory]
tags: [agents, research]
related: ["[[notes/retrieval]]"]
sources: [sources/report.md]
---
```

`links`, `related` e `sources` aceitam uma cadeia ou uma lista de cadeias. URLs externas
permanecem citações em vez de nós. Links wiki resolvem por caminho exato ou um
nome de arquivo, título ou alias único; nomes duplicados permanecem não resolvidos. Links Markdown
são relativos à sua nota. Exemplos em código e comentários HTML são ignorados.

Busque títulos, caminhos, aliases ou tags. Selecione um nó para ver seus links, links de volta
e referências não resolvidas, depois **Abrir nota** para lê-la. Arquivos compartilhados de projeto
mantêm seu controle **Editar arquivo** e permissões existentes. Use os controles de zoom
e arraste espaço vazio da tela para se mover; a lista de notas também funciona por teclado.

A visualização relê arquivos a cada 30 segundos enquanto aberta, no foco da janela ou quando você
escolhe **Atualizar**. Agentes apenas atualizam notas e seus links; eles não regeneram
HTML. Apps já podem atualizar vínculos de tabelas e registros de fluxo de trabalho, mas não têm
vínculo de arquivo de workspace; este grafo lê as notas diretamente. Uma atualização do grafo
não agenda um agente para verificar fatos ou atualizar fontes.

Uma varredura inclui até 200 arquivos Markdown, 256 KiB por arquivo e 8 MiB no total, dentro
dos próprios limites da listagem de origem. Relacionamentos são limitados a 256 por nota e 2048
em todo o grafo; atingir qualquer limite também marca o grafo como incompleto. Aliases
e tags compartilham um orçamento de 128 entradas por nota e 4096 em todo o grafo. A visualização identifica arquivos omitidos ou ilegíveis,
YAML inválido e listagens incompletas. Uma referência ausente pode significar uma nota pulada,
não apenas um link quebrado. A atualização é eventual; edições simultâneas podem abranger duas varreduras.

## Pastas locais no aplicativo de área de trabalho { #local-folders-in-the-desktop-app }

A aba **Arquivos** separa **Arquivos compartilhados do projeto** de **Este computador**. Uma pasta aprovada durante a criação do projeto abre automaticamente nesta instalação; caso contrário, Arquivos compartilhados do projeto abre primeiro. Selecione Este computador para conectar uma pasta. Uma vez conectada, **Configurações da pasta** a muda ou desconecta; seu caminho e modo de acesso permanecem visíveis sem repetir o formulário de configuração.

Arquivos compartilhados do projeto contém cópias enviadas disponíveis para pessoas com acesso ao projeto. Para compartilhar um arquivo local, selecione essa origem e envie uma cópia. Esses locais não sincronizam: editar um arquivo local não atualiza uma cópia enviada, e compartilhar o vínculo do projeto não concede acesso ao disco. Os controles **Workspace compartilhado do projeto** sob Instruções mudam apenas o armazenamento do servidor; eles não conectam nem desconectam uma pasta pessoal.

O seletor nativo confirma a concessão da pasta, inicialmente somente para leitura. Esta conexão pertence à conta e organização atuais neste computador. Desconectá-la deixa concessões nativas usadas por outros chats intactas. A pré-visualização local lista até 500 entradas, pula pastas geradas como `.git` e `node_modules`, e mostra falhas de leitura sem alternar silenciosamente para arquivos na nuvem.

Novos chats de área de trabalho no projeto herdam esta pasta e seu modo de acesso aprovado.
Instruções do projeto ainda se aplicam, enquanto ferramentas de sandbox funcionam localmente em vez de
no contêiner compartilhado. Mude **Trabalhar em** para um chat individual para substituir
essa escolha; conversas existentes mantêm suas próprias configurações. O atalho de pasta
ao lado do compositor abre esses controles. Um computador indisponível ou concessão revogada
não alterna a execução para Nuvem. Celulares e navegadores continuam a usar arquivos compartilhados de projeto;
a conexão não lhes dá acesso remoto ao seu computador.
Respostas do agente e resultados de ferramentas salvos em um chat de projeto permanecem visíveis para pessoas
que podem ler esse chat, então considere seu público antes de discutir arquivos privados.

## Compartilhamento e permissões { #sharing-and-permissions }

Um projeto é privado para quem o criou até compartilhá-lo, com a mesma
caixa de diálogo **Compartilhar** que um agente ou uma skill usa: pessoas, [departamentos](departments.md)
ou toda a organização, cada um em um nível.

| Nível de concessão | Permissão      | O que permite                                                 |
| ----------- | --------------- | -------------------------------------------------------------- |
| `read`      | `projects:view` | Ver o projeto, seus arquivos e suas instruções                |
| `use`       | `projects:use`  | Conversar nele; adicionar, editar, renomear, mover e remover arquivos           |
| `edit`      | `projects:edit` | Mudar suas instruções e agente padrão, compartilhá-lo, excluí-lo |

Papéis detêm essas nos escopos usuais: um Owner (proprietário) ou Admin (administrador) tem acesso a todos os projetos, um
Builder trabalha e edita aqueles compartilhados com ele, um Member (membro) edita os seus próprios
e trabalha nos compartilhados, e um Viewer (leitor) lê o que foi compartilhado. Um chat cujo autor
perde `projects:use` para de ter acesso aos arquivos do projeto em seu próximo turno.

**Os chats de um projeto são de seus membros.** Quem pode ver um projeto lê todos os
chats nele, e quem pode trabalhar nele (`use`) os continua: seus turnos carregam
seu próprio nome e rosto, para que uma conversa em que várias pessoas trabalharam diga quem perguntou
o quê. Renomear, arquivar ou excluir um chat permanece com quem o iniciou. Na
aba **Chats**, cada linha diz de quem é o chat, quais agentes respondem nele, quando
foi a última atividade nele ou quem está trabalhando nele agora, e quem o teve aberto — os
rostos mais recentes, com cada nome ao passar o mouse; quem o tem aberto agora vem
primeiro, com um ponto verde. Um chat
fora de qualquer projeto permanece do seu autor, como em todos os lugares do console.

Quando você continua um chat no console, o agente pode usar argumentos e resultados anteriores de ferramentas
de sua transcrição. Ele pode reutilizar uma ferramenta que teve sucesso anteriormente se
essa ferramenta ainda estiver disponível. Novas chamadas usam o acesso do participante atual e
as regras atuais de aprovação.

O chat de um projeto não é compartilhado por si só, por link ou com uma pessoa: ele é lido
por meio do projeto, então compartilhe o projeto em vez disso.

**Trabalhar juntos em um chat.** Várias pessoas podem estar no chat de um projeto ao
mesmo tempo. Uma barra sobre a transcrição mostra quem mais o tem aberto, e seu proprietário pode
convidar alguém dali. Enquanto um deles escreve, os outros veem seu rosto e
"Anna está digitando" sobre o compositor. Uma pergunta que um deles faz, e a resposta do agente,
aparecem para todos no chat conforme são escritas. **Responder** em qualquer mensagem
a cita acima do compositor, e a resposta carrega a citação — na tela, e para
o agente, que lê o turno de cada pessoa sob seu nome e é informado de que o chat
pode ter várias pessoas nele, para que saiba quem perguntou o quê e sobre o que é "sim, faça isso".

## Excluir um projeto { #deleting-a-project }

Excluir um projeto remove seu contêiner e todos os arquivos nele. Seus chats são
mantidos como chats comuns, fora de qualquer projeto — exceto um cuja conta de quem o iniciou
foi excluída, ao qual apenas o projeto ainda tinha acesso e que desaparece com ele.

## Onde os projetos aparecem { #where-projects-show-up }

- **Projetos** na barra lateral lista os três que você usou mais recentemente, acima do
  link para todos eles. Um ícone de resposta não lida marca um projeto com uma resposta de chat que você não leu.
- A lista de chats arquiva todos os chats nos projetos que você pode ver — os seus e os de seus
  colegas — sob o nome do projeto, acima dos chats fora de qualquer projeto.
- O cartão **Projetos** do painel mostra uma linha deles, com os chats em cada um.
- `GET /api/v1/projects` e suas sub-rotas fazem parte da API pública, então um
  script pode criar um projeto e preenchê-lo com arquivos. Veja [a API](api.md).


## Manter um projeto no rumo { #keep-a-project-on-track }

Escolha **Manter projeto no rumo** na página de um projeto. Selecione um agente publicado que você pode editar, revise seus recursos e contas conectadas, nomeie o novo agente e a tabela de tarefas, escolha uma cadência e aprove explicitamente **Publicar e iniciar**. Isso cria uma cópia privada desse agente, uma tabela de tarefas (privada a menos que você escolha visibilidade para a organização), visualizações salvas Todas as tarefas, Quadro, Tarefas abertas e Bloqueadas, e uma rotina fixada na nova versão. O agente original permanece inalterado.

A rotina é executada como você dentro desse projeto e relata em sua conversa de projeto. Ela lê o estado das tarefas, verifica o progresso a partir das fontes revisadas, atualiza próximas ações e sinaliza bloqueios e prazos. Enviar um acompanhamento externo ainda precisa da autorização usual. Novas fontes, consentimento de conta ou uma substituição de workspace requerem uma nova revisão de acesso. Perder acesso ao projeto interrompe ferramentas subsequentes; notificações de projeto enfileiradas verificam novamente o acesso atual do destinatário ao projeto. Uma nova tentativa idêntica de configuração reutiliza seus recursos existentes. Gerencie sua cadência e revisão de acesso em Rotinas; abra sua tabela a partir da página do projeto.

Uma conversa agendada sem proprietário em um projeto pode ser renomeada, arquivada ou excluída por alguém com permissão para editar esse projeto. Chats iniciados por outra pessoa permanecem sob a gestão dessa pessoa.


Excluir um projeto também apaga suas afirmações de memória e cópias compartilhadas derivadas, e tenta remover seus webhooks de provedor registrados antes de colocar suas rotinas em cascata. Um provedor indisponível é registrado; ele não bloqueia a exclusão.


## Recursos vinculados { #linked-resources }

A aba **Recursos** agrupa agentes, fluxos de trabalho, apps e tabelas existentes sem copiá-los. Escolha **Adicionar recursos existentes**, selecione um ou vários itens e, opcionalmente, marque um fluxo de trabalho vinculado como o fluxo de trabalho principal. Um recurso pode pertencer a vários projetos. Busque nesta lista por nome ou descrição; os catálogos de agentes e fluxos de trabalho também oferecem um filtro de projeto. Nomes de projetos são pesquisáveis a partir da paleta de comandos.

Links não concedem acesso: cada recurso mantém suas próprias permissões, versões e agendamentos. Remover um link ou excluir um projeto deixa o recurso original intacto. Excluir um recurso remove seus links. Marcar um fluxo de trabalho principal não o executa.

Um projeto abre em **Chats** por padrão; um link explícito de aba ainda abre essa aba. Use o sinal de mais ao lado de um projeto recente na barra lateral do chat para iniciar um novo chat ali. Projetos somente para leitura não oferecem esta ação.

## Copiar um projeto { #copy-a-project }

Pré-visualizar e importar um pacote de projeto requer `projects:create`. O importador verifica permissões separadamente para cada recurso vinculado que você escolher criar ou reutilizar.

Você pode incluir links para recursos que pode ver e selecionar um fluxo de trabalho vinculado como ponto de partida. Mudar esses links ou o ponto de partida após a importação requer `projects:edit`. Restaurar arquivos e pastas de um ZIP requer `projects:use` no novo projeto.

Abra um projeto e selecione **Exportar**. Escolha as definições vinculadas a incluir. Para ZIP, selecione até 500 arquivos e pastas. Selecione uma pasta como `reports/` para preservá-la mesmo quando vazia. Selecione seus arquivos separadamente. A API aceita os mesmos caminhos em `project_paths`. Revise o conteúdo primeiro. Um arquivo pode conter informações privadas.

Em **Projetos**, selecione **Importar** e revise cada mapeamento. A cópia é privada e usa arquivos armazenados. Novos agentes e fluxos de trabalho permanecem rascunhos. Copie Apps e tabelas suportados, vincule existentes ou pule-os. Apps copiados abrem privadamente com ações e consultas desativadas até você revisar e restaurar a versão com vínculos. Compartilhamento, credenciais e histórico de execuções permanecem com o projeto original.

Com permissão para ver conexões, você pode mapear a sandbox de origem para um destino. A importação mantém arquivos em armazenamento. Revise a sandbox sugerida após a importação, depois confirme **Mover arquivos do projeto** para transferi-los. Verifique o tempo de execução separadamente nas configurações do projeto. Clientes de API usam o ID mapeado de `reused` em uma requisição separada `POST /projects/{project_id}/workspace-move`.

Para reverter um agente ou fluxo de trabalho, escolha **Restaurar um rascunho existente** após importar. Selecione a cópia privada e o destino que você pode editar. Confirme seu nome para substituir todas as alterações não publicadas. Qualquer pessoa com acesso ao rascunho pode ver o resultado. Versões publicadas, configurações de fluxo de trabalho e permissões permanecem inalteradas. Revise as dependências remapeadas antes de publicar. Clientes de API leem o rascunho importado e enviam seu grafo para `PATCH /workflows/{id}/draft` ou sua especificação com o nome e descrição do destino para `PUT /agents/{id}/draft`. Envie o `expected_revision` do destino em ambos os casos. Se outro editor salvou alterações, revise o novo rascunho antes de tentar novamente.

Para exportar especificações atuais publicadas de agentes e grafos de fluxos de trabalho, selecione **Usar agentes e fluxos de trabalho publicados em vez de rascunhos**. O projeto mantém suas configurações atuais. Publique o agente ou fluxo de trabalho raiz primeiro se você escolher esta opção.

Gerentes de tabelas podem copiar esquemas independentes para novas tabelas privadas. Escolha
**Registros de tabela** em ZIP para até 10.000 linhas ao vivo dentro do limite de manifesto de 4 MiB.
Revise os dados antes de compartilhar. Números automáticos permitem apenas cópias de esquema.
Mapeie tabelas com links, pessoas, agentes, texto rico, modelos ou preenchimentos automáticos
para uma tabela existente em vez disso. Cópias recebem novos IDs de coluna e opção.
Verifique vínculos de fluxo de trabalho que dependem desses IDs antes de publicar.
Células limpas permanecem vazias. Se um registro ainda usa uma opção arquivada,
substitua-a antes de exportar registros ou copie apenas o esquema.

## Gerar uma planilha compartilhada (workbook XLSX) com uma skill privada { #private-skill-workbook }

O [exemplo de planilha (workbook)](https://github.com/vstorm-co/agenticos/tree/main/examples/project-workbook)
contém uma skill importável com instruções, um gerador Python, referências,
um teste e um modelo XLSX binário real. Importe `quote-builder` para a biblioteca de skills,
mantenha-a privada e vincule sua versão publicada a um agente que os usuários
podem executar. Use um tempo de execução Docker com `openpyxl`, escopo privado de conversa ou execução,
e montagens ao vivo de Projeto. Deixe o alvo de comando em **Automático** ou **Agente**.
O modelo, scripts, credenciais e arquivos temporários permanecem com o agente.

1. Compartilhe um projeto com os colegas pretendidos usando um grupo ou concessões explícitas.
   Inicie seu chat e anexe `Wejście/Żółć 📊.xlsx` ali. A entrada de exemplo tem
   números em A1/B1 e pode manter fórmulas em outros lugares. Este envio é a entrada compartilhada;
   nenhum segundo envio para o workspace do agente ou ferramenta de transferência é necessário.
2. Abra **Ferramentas e arquivos**. Seu status verifica a configuração do agente selecionado
   e, em hosts atualizados, o transporte verificado do gateway sem provisionar
   uma sandbox ou concessão. Um caminho de comando indisponível ou não suportado referencia a
   ação do operador. Chat de texto e ferramentas autorizadas de arquivo de projeto permanecem disponíveis.
   O sucesso do transporte não promete autorização de vínculo ou saúde da montagem;
   cada comando e operação de arquivo ainda impõe essas verificações.
3. Peça ao agente para usar `quote-builder` e salvar explicitamente
   `Wyniki/Oferta v1.xlsx`. O gerador resolve ambos os argumentos sob o
   `PROJECT_DIR` fornecido pelo servidor, usa seu modelo privado e grava um novo arquivo
   exclusivamente. Ele preserva a entrada e recusa um caminho de resultado existente.
   Recupere o resultado exato dos Arquivos do projeto ou do seletor Arquivos do chat.
4. Um segundo membro autorizado inicia um chat separado no mesmo projeto e
   usa `Wyniki/Oferta v1.xlsx` como entrada, salvando `Wyniki/Oferta v2.xlsx`. O argumento final opcional
   do gerador muda o fator da fórmula, por exemplo `3`. O
   primeiro resultado permanece intacto. O compartilhamento de projeto nunca concede acesso direto à
   biblioteca privada de skills do proprietário do agente ou aos arquivos temporários de outro chat.

Para um gateway assinado por uma CA organizacional, o administrador da implantação precisa
usar uma compilação atualizada de sandboxd/exportador que suporte
`SANDBOXD_FILESYSTEM_CA_BUNDLE`. Monte um **pacote PEM público de CA** somente para leitura no
sandboxd e defina essa variável para seu caminho no contêiner, por exemplo
`/operator-ca/organization.pem`. O limite é 64 KiB; chaves privadas são recusadas.
O corretor estende raízes públicas e passa as mesmas raízes extras apenas ao seu
exportador privado. Verificações de nome de host e expiração permanecem ativadas. Ativar montagens ou
rotacionar este pacote não substitui silenciosamente um workspace privado existente:
inicie uma nova conversa ou recrie explicitamente seu sistema de arquivos enquanto preserva
seus arquivos. Nunca desative a verificação de certificado.

A conexão HTTPS do cliente de API ao sandboxd é um transporte separado. Se esse
endpoint também usa confiança organizacional, configure seu `SSL_CERT_FILE` normal
com um pacote contendo **ambas as raízes públicas e raízes organizacionais**. A
configuração do sistema de arquivos cobre a confiança sandboxd-para-gateway e exportador-para-gateway.
Nenhum caminho de confiança é selecionável pelo modelo ou por um membro do projeto.

O job de CI **Project files live acceptance** compila exatamente a fonte do sandboxd
revisada e fixada em seu workflow, sem publicar uma versão de dependência. Ele executa
PostgreSQL real, um gateway HTTPS e NFS no Linux, cobrindo: ativos privados importados,
entrada XLSX em Unicode, fórmulas, downloads compartilhados, novas versões, recusa de
sobrescrita e acesso revogado/expirado. Essa prova determinística, feita por comandos,
não afirma que um modelo específico selecionou a ferramenta correta.
