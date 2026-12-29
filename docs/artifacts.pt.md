---
source_sha: "d2574e208566"
---

# Apps { #artifacts }

Um **app** é uma página que você ou um agente pode publicar, como um relatório semanal,
um painel ou uma apresentação. Os leitores podem favoritar um link e abri-lo
novamente depois que você publicar a próxima versão. Você decide [quem pode abri-lo](#who-can-open-it).

## Criar e editar um app { #create-and-edit-an-app }

Em **Apps → Novo app**, escolha **Documento**, **Slides** ou **HTML**. Você precisa de
uma conta de membro com `artifacts:create` para criar um app. Você é o proprietário do novo app.
Ele começa privado, com um rascunho de trabalho e nenhuma versão publicada.

Você também pode começar a partir de conteúdo existente.

- Em um app publicado, **Editar rascunho** abre a cópia de trabalho para todos com
  acesso de edição. **Usar como modelo** cria um rascunho privado separado a partir da
  fonte publicada que você pode ler. Comentários, concessões (grants), consultas ao vivo e ações
  permanecem com o original.
- No chat, ajuste uma alocação ou selecione uma oferta e escolha **… → Salvar em Apps**.
  Isso salva sua escolha como um rascunho privado em Markdown. Mover um controle deslizante ou
  selecionar uma oferta não envia sua escolha ao agente.

Somente editores podem ver o rascunho, quem mais está editando e o **Histórico de edição**.
O editor salva automaticamente e pode mesclar alterações em partes separadas da
fonte. Se as alterações se sobrepuserem ou alguém publicar uma versão mais nova, o
editor interrompe o salvamento conflitante. Use **Salvar uma cópia** para manter seu trabalho
em um rascunho privado antes de recarregar. O histórico mantém até 50 salvamentos,
com um limite de 16 MiB que pode encurtar a lista.
Selecione um salvamento no histórico para compará-lo com o anterior.

Uma organização pode manter histórico de rascunhos de até 10.000 Apps. As revisões salvas
compartilham 1 GiB, incluindo as de Apps não publicados. Um salvamento que exceda
qualquer um dos limites deixa o histórico anterior inalterado.

Aguarde **Salvo**, revise o rascunho e confirme **Publicar alterações**.
Se o rascunho mudar nesse meio-tempo, a publicação é interrompida. Os leitores veem a
versão anterior até você publicar e qualquer [consentimento de dados](#consent-the-owner-decides-who-reads-the-data) necessário
estar vigente. Publicar preserva o público. Para alterá-lo, use **Compartilhar**.
Um link público fixado em uma versão anterior continua abrindo essa versão.

### Documentos e slides { #documents-and-slides }

Use os ícones de lápis e olho para alternar entre editar e visualizar um rascunho.
Isso mantém o slide atual e deixa a versão publicada inalterada.

**Documento** armazena Markdown. Formate títulos, listas, citações e texto no
editor visual, ou edite a fonte. **Inserir um visual** copia um
[visual](#visuals) recente para o documento. Todos que podem abrir o documento publicado
podem ver essa cópia. Atualizar o original deixa a cópia inalterada.

**DOCX** importa texto do corpo e tabelas na seleção e exporta parágrafos
e tabelas editáveis. As importações aceitam arquivos de até 10 MiB. Verifique a formatação
após a conversão. O layout da página e a mídia incorporada não são transferidos, e o Word
recebe uma legenda para cada visual.

**Slides** abre uma tela 16:9. Adicione, duplique ou reordene slides e depois mova
e redimensione caixas de texto, imagens PNG ou JPEG e gráficos de série única. Uma apresentação
pode ter até 50 slides, 50 objetos por slide e 300 objetos no total.
Cada gráfico contém até 24 pontos. Use imagens com menos de 3 MB e até 16 megapixels.
O [limite de tamanho do app](#supported-formats) inclui as imagens incorporadas.

Selecione um objeto no slide ou em **Camadas**. Altere fonte, tamanho, cor,
alinhamento e ênfase do texto. Edite rótulos e valores do gráfico e depois escolha um
gráfico de colunas, barras, linhas ou área. Você também pode adicionar um retângulo, elipse, seta
ou linha.

Em **Arquivos de apresentação**, revise o número de objetos ignorados antes de
confirmar uma importação PPTX. Ela substitui os slides do rascunho. **Exportar PPTX**
cria objetos editáveis do PowerPoint. Você pode editar os quatro tipos de gráfico. Fontes
e layout podem mudar. Mantenha o arquivo original se precisar de objetos não suportados.

**Baixar modelo HTML** salva a apresentação editável com seu reprodutor. Se você pedir
a um agente para adaptá-la, faça-o alterar apenas o JSON `agenticos-slides` e
manter o reprodutor intacto. Outras páginas HTML, incluindo apresentações personalizadas de navegador,
não têm exportação PPTX.

No editor **HTML**, clique no texto na pré-visualização ou escolha-o na lista. Você pode
alterar texto, cor e tamanho da fonte sem reconstruir a página. Selecione um slide pelo
número quando seu HTML usa `data-slide` ou a classe `slide`. Um agente pode escolher seus
próprios componentes e layout. Use **Fonte** para marcação aninhada, folhas de estilo ou scripts.
A pré-visualização do rascunho bloqueia scripts do App e requisições remotas. Teste interações em uma
versão publicada privada. A conversão DOCX e PPTX requer `artifacts:view`.

DOCX e PPTX compartilham um limite de 6 importações por membro e 30 por organização
a cada minuto. As exportações têm limites separados com as mesmas contagens. Cada worker de API
aceita uma exportação ativa por organização e no máximo duas entre organizações.
Se uma exportação estiver ocupada, aguarde o tempo no cabeçalho `Retry-After` da resposta 429.
Envie o corpo JSON em até 30 segundos. Seu limite é o dobro do limite de tamanho do App
mais 1 KiB para JSON, até 10 MiB mais 1 KiB.

Apps rejeitam arquivos compactados com mais de 1.024 partes,
mais de 24 MiB de conteúdo expandido ou compressão excessiva. Os limites da implantação
podem ser menores.

Escolha **Inserir arquivo** (clipe de papel) em um documento, slide ou página HTML. Escolha um arquivo ou
solte-o na caixa de diálogo. Selecione **Pré-visualização**, **Cartão de arquivo** ou **Link**. Você pode alterar a
exibição depois. Ajuste a largura em um documento ou página, ou mova e redimensione o objeto
em um slide. Um PDF mostra sua primeira página e um link para o original.

Os arquivos suportados incluem PDF, PNG, JPEG, GIF, WebP, MP4, WebM, MP3, M4A, Ogg, Opus e
WAV. A reprodução depende do seu navegador. O limite é 100 MiB por arquivo ou o
limite de upload da implantação, se menor. Cada App pode armazenar 500 MiB, incluindo capas.
Em todos os Apps, uma organização pode armazenar até 5 GiB e 10.000 arquivos.
As requisições de upload são limitadas a seis por membro e trinta por organização por minuto.
As pré-visualizações de PDF contam para os limites de bytes.

Cada organização tem dois limites separados de download de anexos por minuto.
Membros podem baixar 512 MiB e links públicos podem servir outros 512 MiB.
O servidor reserva antecipadamente o intervalo solicitado. Se um download parar cedo,
ele devolve a parte não usada ao mesmo limite daquele minuto.
Cada worker de API serve até 16 downloads simultâneos. Uma única
organização pode usar 10 vagas. Um editor de rascunho ou um token de visualização assinado pode
usar seis. Links públicos compartilham 10 vagas no worker e oito por organização.
A API retorna 429 com `Retry-After` quando um limite é atingido.

As versões compartilham os mesmos arquivos. Remover um bloco deixa as versões anteriores intactas e
não libera armazenamento. **Usar como modelo** copia cada arquivo da fonte publicada
uma vez. Quando você salva uma cópia privada após um conflito de edição, a cópia
inclui os arquivos referenciados pelo seu rascunho de trabalho. Esses arquivos e suas pré-visualizações
de PDF contam para os limites de armazenamento do novo App e da organização.
Exportações DOCX e PPTX usam o nome do arquivo como legenda.

### Valores de tabela em um rascunho { #table-values-in-a-draft }

Para incluir um número de [Virtual Tables (tabelas virtuais)](virtual-tables.md), escolha **Vincular dados**
e selecione uma tabela, registro e coluna. A referência se parece com
`{{table:<tableUUID>:<recordUUID>:<columnUUID>}}`. Em um documento, insira-a
em texto Markdown simples. Para slides, copie a referência e cole-a em uma
caixa de texto ou use-a como valor numérico de gráfico.

Você pode usar até 20 referências distintas em um rascunho. Escolha uma célula com um
único valor de até 2.000 caracteres. Referências não funcionam em URLs, código,
visuais incorporados ou HTML arbitrário.

Cada editor carrega os valores com suas próprias permissões de tabela. **Congelar valores**
substitui as referências no rascunho pelos valores exibidos, para que todos os editores
possam lê-los.

O editor verifica as células vinculadas a cada 10 segundos. Se uma referência não puder ser
resolvida, corrija-a ou remova-a antes de publicar. A confirmação mostra
os valores exatos que serão publicados. Se você mantiver as referências no
rascunho, poderá publicar novamente quando os números mudarem.

!!! warning "Verifique o público antes de publicar"

    Confirmar a publicação inclui os valores que você vê na versão publicada.
    Qualquer pessoa que possa abrir essa versão pode lê-los, mesmo sem
    acesso à tabela. Uma alteração posterior na tabela deixa essa versão
    inalterada. Para um painel que se atualiza conforme os leitores o abrem, use
    [dados ao vivo](#live-data), que têm regras separadas de consentimento do proprietário.

### Comentários e sugestões { #comments-and-suggestions }

Em **Compartilhar**, escolha o acesso para um membro ou grupo. Concessões diretas e de grupo
se combinam com o papel do membro. Um link público não carrega acesso à discussão.

| Acesso | O que permite |
|---|---|
| **Visualizar** | Abrir a página publicada sem comentários. |
| **Comentar** | Também ler a discussão, iniciar um tópico, responder, mencionar alguém e sugerir alterações. |
| **Editar** | Também editar rascunhos, revisar sugestões e publicar. |

Selecione texto no editor ou em uma página publicada e depois escolha **Adicionar um comentário**.
O campo abre com a seleção anexada. Tópicos abertos destacam o texto correspondente
na pré-visualização quando a passagem ocorre uma vez. Cada comentário e resposta
mostra sua data e hora local. Passe o cursor sobre a hora para ver segundos e fuso horário.

Pressione **Enter** para postar um comentário ou resposta. **Shift+Enter** inicia uma nova linha.
Quando o menu `@` está aberto, use as teclas de seta para selecionar uma pessoa ou agente.
**Enter** ou **Tab** insere o nome. **Esc** fecha o menu.

O editor abre com comentários recolhidos, a menos que você siga um link de tópico. Em um
documento, selecione um avatar ao lado do texto para abrir o tópico correspondente. A seta de voltar
retorna à lista ou ao chat de onde você veio.

Os comentários permanecem com sua versão publicada. **Somente editores** mantém notas na
cópia de trabalho entre publicações. Menções notificam apenas pessoas que podem ver a
discussão. O autor do tópico com acesso de comentário ou um editor pode resolver
e reabrir um tópico independentemente da alteração sugerida.

Selecione texto e digite `@` em um novo comentário. Escolha um agente que você pode executar,
descreva a alteração e selecione **Perguntar a um agente**. A instrução e a seleção
aparecem no tópico e vão para o agente. Revise o resultado privadamente e
escolha **Compartilhar sugestão** para cada proposta que você quer que outros vejam.

Um editor aceita ou rejeita cada sugestão separadamente. A aceitação altera
apenas o rascunho e requer exatamente uma correspondência para o texto original na
fonte atual. Se a seleção mudou ou ocorre mais de uma vez, faça
a edição manualmente. Use o editor de fonte para marcação HTML.

## Atribuição em páginas compartilhadas { #shared-page-attribution }

Visualizadores públicos de apps mostram um selo flutuante com o logotipo do AgenticOS e um link do GitHub por padrão. Páginas de conversa compartilhadas mostram o mesmo selo abaixo da conversa. Um Owner (proprietário) ou Admin (administrador) pode ocultar o rodapé para toda a organização em **Configurações da organização → Governança → AgenticOS em páginas compartilhadas**. O próximo carregamento da página usa a configuração atual. Apps protegidos por senha mostram o rodapé apenas após o desbloqueio. O rodapé pertence ao visualizador; arquivos baixados e conteúdo incorporado do app não são modificados.

## Aparência do app { #app-appearance }

A pré-visualização no chat, o visualizador completo e os links públicos seguem o tema
**claro** ou **escuro** do leitor. Com **Sistema** selecionado, eles seguem o dispositivo.
No visualizador completo ou em um link público, use o botão de tema para substituir
essa preferência para o app aberto. Alternar mantém seu lugar no documento
e deixa o tema do console e as versões salvas inalterados.

Relatórios Markdown e os modelos HTML incluídos suportam ambos os modos. HTML personalizado
pode responder a `prefers-color-scheme`. Cores fixas permanecem como escritas.

A página ainda é dona do contraste. Nos estilos de página incluídos, `--ao-muted` é uma
cor de fundo; texto secundário usa `--ao-muted-fg` ou a classe `.ao-muted`.
Usar o token de fundo como texto pode torná-lo ilegível em qualquer modo.

## Publicar a partir de um agente { #publishing-one }

Ative a capacidade (capability) **Apps** para seu agente. Ele pode publicar
(`publish_artifact`), encontrar (`list_artifacts`), ler (`read_artifact`) e
pré-visualizar (`preview_artifact`) páginas publicadas. Ele também pode solicitar compartilhamento
(`share_artifact`) ou exportar um PDF para seu [workspace (espaço de trabalho)](sandbox.md)
(`export_artifact`). Essas ferramentas funcionam com versões publicadas. Um agente
pode publicar diretamente enquanto você tem um rascunho aberto.

A página vem de um de três lugares:

- **Um arquivo no workspace do agente**, terminando em `.html` ou `.md`. Este é o
  caso usual para um agente com a capacidade
  [Sandbox](reference/capabilities.md#files-shell): ele escreve `report.html`, executa o que a constrói e depois publica
  o arquivo. Os bytes são lidos pelo backend de workspace da própria execução (run), então funciona
  em todo backend de sandbox.
- **A página passada inline**, para um agente sem workspace ou uma página curta.
- **Edições na página já publicada** sob esse nome — veja abaixo.

O chat mostra um cartão para a página publicada. O cartão vincula à versão que
*esta* execução publicou, então ler a conversa depois ainda mostra o que foi
publicado nela, não o que a página mostra hoje.

### Alterar parte de uma página { #changing-part-of-a-page }

Alterar uma palavra não deveria custar a página inteira novamente. O agente chama
`read_artifact` com o nome da página, que retorna a versão atual como foi
escrita, depois `publish_artifact` com o mesmo nome e `edits`: substituições exatas,
aplicadas em ordem. Cada uma deve corresponder a exatamente um lugar na
página; uma falha ou correspondência ambígua é devolvida ao modelo para corrigir. O resultado
é uma nova versão como qualquer outra.

As edições carregam a versão contra a qual foram feitas. Se outra execução publicou nesse
meio-tempo, nada é escrito e diz-se ao modelo para ler a página novamente, para que uma
cópia editada de uma página mais antiga nunca substitua uma mais nova. A leitura segue a
mesma regra que abrir a página no console: a pessoa por quem a execução age deve
ter permissão para abri-la. Uma página com mais de 100.000 caracteres é retornada cortada, e diz
isso; uma edição ainda pode nomear texto além do corte.

### Encontrar uma página novamente { #finding-a-page-again }

Cada mensagem é uma nova execução, e uma execução vê os turnos anteriores apenas como texto, então o
modelo não mantém os nomes sob os quais publicou. `list_artifacts` lista as
páginas do agente no ambiente da execução, mais novas primeiro e no máximo 50: cada uma com
seu nome, título, versão atual, formato, vinculações ao vivo, visibilidade, se um
link público está ativo, quando foi publicada, seu link do console e `may_edit` -
se publicar sob esse nome a partir desta execução atualiza a página em vez de
ser recusado. O modelo verifica isso antes de escolher um novo nome.

A lista é lida como a pessoa para quem a execução é, pela regra do console: suas próprias
páginas, as da organização e as compartilhadas com ela, ou toda página para um papel
que vê toda página. Em um chat em grupo, o canal vê apenas páginas de toda a organização:
nunca as páginas privadas ou de equipe do falante, nem uma página compartilhada apenas com o
falante. Uma superfície sem ninguém conectado, como um widget público, não lista
nada.

## Dados ao vivo { #live-data }

Uma página pode mostrar registros de [Virtual Tables](virtual-tables.md) que permanecem
atuais, em vez da cópia com a qual foi publicada. O agente passa `bindings` para
`publish_artifact`: cada vinculação é um nome e uma **consulta de página** — uma tabela, os
campos que a página lê dela e, opcionalmente, filtros, uma ordenação e um limite. A
página chama `agenticos.onData(render)`, e `render(data)` executa com os primeiros
dados e novamente a cada atualização. `agenticos.data` é uma Promise dos primeiros dados.

```js
agenticos.onData((data) => {
  // data.tickets = { status, records, fields, count, truncated, limit }
});
```

Cada vinculação chega como `status` (`ok` ou `unavailable`), `records`
(`{id, <field>: value}`), `fields` (rótulo, tipo, opções e estado para cada um),
`count`, `truncated` e `limit`. Uma página que não recebe resposta em 10 segundos
vê toda vinculação `unavailable`; um ouvinte adicionado depois disso pergunta mais uma vez.

**Todos que abrem uma página ao vivo leem os mesmos registros**, seja qual for seu próprio
acesso às tabelas. A consulta é lida com o acesso do
[proprietário](#who-owns-a-page) da página, e somente depois que o proprietário concordou em compartilhá-la
([consentimento](#consent-the-owner-decides-who-reads-the-data)). Então uma página é para
dados que todos que podem abri-la podem ver. Os registros são lidos quando alguém visualiza
a página e nunca são armazenados nela.

### O que uma vinculação congela { #what-a-binding-freezes }

Uma consulta de página não é um link para uma visualização salva. O agente referencia uma `table`, ou uma
[visualização salva](virtual-tables.md#saved-views) por id ou nome exato, e a plataforma
**copia** os filtros e a ordenação da visualização para a página quando publica. Editar
ou excluir a visualização depois não altera nada na página.

| Na vinculação | Significado |
|---|---|
| `table` ou `view` | A tabela a ler, ou uma visualização cujos filtros e ordenação são copiados. Não ambos |
| `fields` | Cada nome que a página lê, mapeado para uma coluna por id ou rótulo |
| `filters` | `{column, op, value}`, todos devem se manter; adicionados aos filtros da visualização |
| `sort` | `{by, direction}`; substitui a ordenação da visualização |
| `limit` | No máximo 1.000, que também é o padrão; substitui o da visualização |

`visible_columns` e `group_by` de uma visualização são ignorados: os `fields` da vinculação
decidem as colunas. Um filtro pode nomear uma coluna que a página não lê, e o
proprietário é informado de qual. Não há busca de texto livre em uma consulta de página, então uma visualização que
tem uma busca **não pode ser vinculada**; a publicação é recusada e a referencia. Uma visualização
cujo filtro referencia uma coluna que sumiu é recusada da mesma forma.

Fórmulas, buscas (lookups), rollups e rótulos de link são permitidos. Eles leem mais do que a
coluna que a página informa, então a consulta registra tudo que acessa: as colunas de entrada de uma fórmula,
o link e o alvo de um lookup ou rollup, cada tabela vinculada e
a coluna pela qual cada tabela vinculada rotula seus registros. A especificação (spec) do agente deve conceder
leitura na tabela, e a pessoa por trás da execução deve ler toda tabela que a consulta
acessa, porque ninguém pode vincular o que não pode ler.

O resultado da publicação descreve cada consulta em palavras — sua tabela, filtros, ordem,
limite e cada campo com o que lê (`Status (single_select)`, `Pay band:
formula over Salary, Level`). É o texto com o qual o proprietário concorda, então o agente
verifica se é o que pretendia. Uma vinculação mantida inalterada diz `kept`.

Um nome de vinculação é letras minúsculas, dígitos e `_`. Um nome de campo pode ser escrito
como sua coluna é rotulada: palavras de letras em qualquer caixa, dígitos e `_`, com espaços simples
entre elas, como `Status` ou `Created At`. Ambos têm no máximo 64
caracteres, e `__proto__`, `constructor` e `prototype` são reservados para ambos
(`id` também, para um campo). Uma página tem no máximo 5 vinculações, e uma vinculação no máximo 50
campos.

A versão 3 do [kit de página](#the-library-set) desenha uma vinculação para o agente:
`AO.records("#tickets", data.tickets)` dentro de `agenticos.onData` renderiza os
registros como uma tabela com um cabeçalho a partir dos rótulos dos campos, números e datas
alinhados à direita, escolhas como selos e todo valor escrito como texto. Antes dos
dados, mostra uma linha de carregamento, e uma vinculação `unavailable` ou vazia e uma lista cortada
recebem cada uma sua própria mensagem. `AO.onData` na versão 3 é
a mesma chamada que `agenticos.onData`. Uma página vinculada cujo script nunca pede seus
dados ainda publica, com um [aviso](#the-page-contract-and-the-publish-warnings).

### O log de um fluxo de trabalho como dados ao vivo { #a-workflows-log }

Uma vinculação também pode ler o log de um [fluxo de trabalho (workflow)](workflows.md) — as linhas que os Quick Logs de seus passos
escreveram — para construir um painel em uma página que permanece atual. Dê à vinculação
`"kind": "workflow_log"` (uma vinculação sem `kind` lê uma tabela, como toda vinculação
publicada antes disso fazia). É um segundo tipo de consulta de página e segue as mesmas
regras: é resolvida quando a página é publicada, congelada, lida com o acesso do
[proprietário](#who-owns-a-page) da página e somente após o
[consentimento](#consent-the-owner-decides-who-reads-the-data).

| Na vinculação | Significado |
|---|---|
| `workflow` | O id ou nome exato do fluxo de trabalho. Deve ser um que a capacidade Workflows do agente vincula, como para uma [ação](#actions), e a pessoa por trás da execução deve poder visualizá-lo — e o proprietário da página também deve, quando a publicação altera a vinculação |
| `step` | Opcional: apenas as linhas deste passo, pelo id do passo, seu rótulo ou — para um passo sem rótulo — o nome de seu tipo, como `Send email`, quando isso é inequívoco. Deve estar na versão ao vivo ou no rascunho. Um passo sem Quick Log é permitido, e o resultado da publicação observa que ele não lerá linhas |
| `outcomes` | Opcional: apenas linhas que saíram por um destes — uma porta, ou `error`. Qualquer um deles corresponde, e uma linha que saiu por várias portas, armazenada como `a, b`, conta como cada uma |
| `run` | Opcional: um id de execução, ou os 4 ou mais caracteres com os quais começa |
| `include_test` | Linhas escritas por execuções de teste também. Desativado por padrão |
| `lines` | Servir as N linhas mais novas, mais novas primeiro. Até 500 em uma vinculação; a própria rota do log pagina 100 por vez |
| `per_day` com `days` e `tz` | Servir em vez disso a contagem de linhas por dia e resultado: `days` é 7, 30 ou 90, hoje incluído, e `tz` um nome IANA (UTC por padrão) cujos dias são contados |

Dê `lines` ou `per_day`, não ambos. Estes são os filtros e limites de
`GET /workflows/{id}/logs` e `GET /workflows/{id}/logs/summary`, servidos pelo mesmo
código. O fluxo de trabalho e o passo são resolvidos para ids quando a página é publicada e armazenados
com os filtros: renomear o fluxo de trabalho ou o passo depois não altera nada na página.
Um fluxo de trabalho desconhecido, um que o agente não vincula ou que a pessoa não pode visualizar (todos ditos da
mesma forma, para que uma recusa nunca confirme que ele existe), um passo desconhecido, um filtro que não se mantém ou um limite acima de 500
recusa a publicação, e a mensagem diz qual.

A página o recebe pela mesma chamada `agenticos.onData`. Com `lines`, uma vinculação
chega como `status`, `records` (cada `{id, created_at, step, outcome, status, message, run_id}`), `count`, `truncated` e `limit`, cortada pelos limites de registros e bytes da página como
os de uma tabela. Com `per_day`, chega como `status`, `days` (todo dia da janela, mais antigo
primeiro, cada `{day, counts: {outcome: n}}`), `total`, `window_days` e `tz`, sem
limite de registros.

```js
agenticos.onData((data) => {
  const week = data.errors_per_day;
  if (week.status !== "ok") return;
  AO.chart("#errors", {
    type: "bar",
    data: {
      labels: week.days.map((d) => d.day),
      datasets: [{ label: "Errors", data: week.days.map((d) => d.counts.error ?? 0) }],
    },
  });
});
```

Publicada com `bindings: {"errors_per_day": {"kind": "workflow_log", "workflow": "Order intake", "outcomes": ["error"], "per_day": true, "days": 30, "tz": "Europe/Warsaw"}}`.

O resultado da publicação e o consentimento do proprietário dizem isso em palavras: qual fluxo de trabalho, quais
filtros e se serve as N linhas mais novas ou contagens por dia ao longo de D dias.

Qualquer
alteração em uma vinculação de log — o fluxo de trabalho, o passo, os resultados, a execução, linhas de teste, linhas
ou por dia, o limite, os dias ou o fuso horário — altera as consultas da página, então precisa
do consentimento do proprietário novamente, e uma [revisão de alteração de dados](#consent-the-owner-decides-who-reads-the-data)
a marca como mostrando mais.

Um log não tem colunas, então não pode divergir; em vez disso, a vinculação fica
`unavailable` quando o proprietário não pode mais visualizar o fluxo de trabalho (`creator_lost_access`) ou o
passo não está mais nele (`source_changed`, referenciando `step`). Dois limites são diferentes dos de uma
tabela: uma página que lê um log **não pode ter um link público**: publicar uma vinculação de log é
recusado enquanto o link está ativo, o link não pode ser ativado ou fixado em uma versão que
lê um log, e tal versão não pode ser restaurada enquanto o link está ativo. Uma vinculação de log
nunca é servida em uma página pública.

Os papéis que leem toda tabela também leem o log de uma página sem consentimento somente quando
visualizam todo fluxo de trabalho, o que todo papel incorporado que lê toda tabela faz; um que
não faz aguarda o consentimento do proprietário como um editor.

### Quem vê o quê { #who-sees-what }

Qual versão é servida a um visualizador, e se seus dados são lidos para ele, depende
de quem ele é.

| Visualizador | Servido | Seus dados |
|---|---|---|
| O proprietário da página | A versão mais recente | Sempre |
| Owner, Admin, Builder e Operator, mesmo somente visualização | A versão mais recente | Sempre, para os papéis que leem toda tabela (`tables:view` em ALL) |
| Qualquer outra pessoa que pode editar a página | A versão mais recente, para que o agente de um editor continue editando o que está atual | Enquanto o consentimento do proprietário para essa versão se mantiver |
| Todos os outros que podem abri-la (o **público**) | A versão mais nova que já foi consentida, ou que não lê dados | Enquanto o consentimento do proprietário para ela se mantiver |

O público nunca recebe uma versão que ninguém concordou em compartilhar. Quando o consentimento dos dados
não se mantém mais — um editor o retirou, ou o proprietário mudou — o
público ainda recebe essa **página inteira**, e toda vinculação chega `unavailable`
com o motivo `awaiting_consent`; a página diz "The data appears once
the page's owner confirms it." Quando nenhuma versão é consentida ou livre de
dados, o público vê "This page isn't available yet" e nada mais.

Uma vinculação também fica `unavailable` quando o que ela lê mudou desde que a página foi
publicada. O motivo é dito apenas a alguém que pode editar a página; um leitor
vê quantas fontes estão indisponíveis.

| Motivo | O que aconteceu |
|---|---|
| `creator_gone` | O proprietário da página não é mais um membro ativo |
| `creator_lost_access` | O proprietário não pode mais ler uma tabela a que a consulta tem acesso, ou visualizar o fluxo de trabalho cujo log ela lê |
| `source_changed` | O passo de uma vinculação de log de fluxo de trabalho não está mais no fluxo de trabalho (`step` é nomeado), ou o significado de uma coluna mudou (seu tipo, uma fórmula, um alvo de link ou lookup, um agregado, uma opção arquivada ou restaurada), ou uma coluna ou tabela foi arquivada, ou uma tabela vinculada agora rotula seus registros por outra coluna. O rótulo atual da coluna é nomeado |
| `awaiting_consent` | O proprietário não confirmou compartilhar os dados desta versão, ou ele foi retirado |
| `public_link` | Uma vinculação de log de fluxo de trabalho foi pedida em uma página pública, que nunca serve uma |

Uma vinculação ficar `unavailable` deixa as outras funcionando. A página nunca é
bloqueada por uma alteração de tabela: nada impede uma coluna de ser alterada, e a
vinculação para de servir até o agente publicar a página novamente, o que resolve a
consulta contra a tabela como ela está agora. Renomear uma coluna não altera uma vinculação;
a página continua lendo-a pelo nome que o agente deu. Adicionar uma opção a uma seleção,
ou renomear uma, também não.

### Consentimento: o proprietário decide quem lê os dados { #consent-the-owner-decides-who-reads-the-data }

Os dados de uma página são lidos com o acesso de seu proprietário, então o proprietário decide quem mais
os lê, por versão. Essa decisão é o **consentimento**: o proprietário revisa as consultas da página
em palavras — a tabela, filtros, ordem, limite e campos de cada consulta, toda
tabela vinculada a que ela tem acesso e quem a lerá — e confirma.

A revisão informa quem verá a página: os papéis que veem toda página (Owner,
Admin, Builder e Operator), a visibilidade da página, as pessoas com quem é compartilhada
e os grupos, incluindo futuros membros. O proprietário só pode
confirmar o que ele mesmo lê.

Os dados de uma versão estão em um destes estados:

| Estado | Significado |
|---|---|
| `not_needed` | A versão não tem vinculações |
| `pending` | Ninguém a confirmou. O público mantém a versão que tinha |
| `consented` | O proprietário a confirmou, ou ela foi consentida automaticamente |
| `declined` | Uma solicitação para confirmá-la foi recusada |
| `withdrawn` | Um consentimento que não se mantém mais: um editor o retirou, ou seu proprietário não é mais o proprietário da página |

Uma nova versão é consentida **automaticamente** quando suas consultas de página — e
tudo a que elas têm acesso — são as que o proprietário já consentiu. Caso contrário, ela
fica `pending`: isso inclui a primeira versão vinculada, a menos que o proprietário tenha
[consentimento automático](#auto-consent) ativado.

O proprietário, e somente o proprietário, pessoalmente, confirma no visualizador. Enquanto a
versão mais recente aguarda, a faixa sob o título da página diz isso, com **Confirmar dados**:
ela abre o que a versão compartilha e com quem, e a confirmação carrega uma
impressão digital de exatamente o que foi mostrado. Se a página foi republicada nesse meio-tempo, ou suas
consultas se moveram, a confirmação é recusada e o proprietário olha novamente. Confirmar
também verifica que o proprietário ainda pode ler toda tabela a que a consulta tem acesso.

Um Owner ou Admin pode confirmar pelo proprietário. Isso é auditado como consentido por ele
para o proprietário, e o acesso do proprietário ainda respalda os dados. Qualquer pessoa com uma concessão `edit`
não pode: uma concessão para editar a página não é autoridade sobre de quem são os dados que ela lê.

**Retirar** retira o consentimento. Qualquer pessoa que pode editar a página, como
ela mesma, usa **Parar de compartilhar dados** no menu do visualizador. Todo consentimento dado
até agora é nulo, não apenas o mais recente, e o consentimento automático desliga. Toda
concessão `edit_data` na página cai para `edit` também, para que a próxima republicação de um editor de dados
aguarde o proprietário em vez de desfazer a retirada. O público
mantém a página e perde seus dados até o proprietário confirmar novamente. Retirar
apenas estreita quem lê, razão pela qual todo editor pode fazê-lo.

Quando o proprietário deixa a organização, seus consentimentos expiram com seu
vínculo. Um proprietário que é removido e convidado novamente começa do zero. Um proprietário que
é desativado e reativado reativa seus consentimentos: reativar é um
ato de toda a conta, em toda organização à qual a conta pertence.

Ser proprietário de uma página não empresta nada uma vez que o vínculo termina. Uma execução agindo por um proprietário
que saiu ou foi desativado não lista, abre ou altera mais suas páginas,
e ele para de receber as notificações da página.

#### Republicar { #republishing }

Quando um editor que não o proprietário publica uma versão que lê dados diferentes,
a versão fica `pending` e a plataforma registra uma **solicitação de versão**
para o proprietário — veja [Solicitações de compartilhamento](#share-requests). Até o proprietário decidir,
o público ainda vê a versão anterior. O resultado da publicação diz "The audience
still sees v2 until Alex confirms this version's data in the console." ("O público ainda vê a v2 até Alex confirmar os dados desta versão no console", com o
nome do proprietário, ou "the page's owner").

Uma execução sem pessoa por trás dela pode republicar uma página vinculada apenas inalterada — os mesmos
bytes e as mesmas consultas, o que não precisa de pessoa nem consentimento. Ela não pode trocar
o código que recebe os registros do proprietário. Uma publicação por um editor é recusada quando
o proprietário da página não pode ler uma tabela a que a consulta tem acesso.

#### Consentimento automático { #auto-consent }

O proprietário pode ativar **Compartilhar novas versões automaticamente** para uma página. Está
desativado por padrão e somente o proprietário, pessoalmente, o ativa, nunca um agente. Ele
pergunta primeiro: "Any data change your runs make to this page, including new tables and
columns, reaches everyone who can open it without asking you. This includes API runs."
A entrada de auditoria registra o texto confirmado.

Ele cobre apenas as próprias republicações do proprietário. A republicação de um editor ainda aguarda.
Consentimentos automáticos são registrados como automáticos, e quando um alcança mais do que a versão
servida antes dele, a faixa do proprietário o lista: "v4 was shared automatically and
shows more data: +Deals, +Salary". O proprietário ou um Owner ou Admin o desliga, e
retirar ou entregar a página a outra pessoa também o desliga.

Ele nunca cobre uma execução que começou enquanto um administrador personificava o proprietário,
por mais tarde que essa execução publique: uma execução em segundo plano, um etapa de fluxo de trabalho ou uma execução retomada
após uma aprovação o carrega consigo, e o mesmo vale para a concessão de editor de dados de um editor
(abaixo). Republicar consultas que o proprietário já confirmou ainda é consentido.

#### Editores de dados { #data-editors }

O menu de compartilhamento oferece Visualizar, Comentar e Editar. Concessões `edit_data` existentes ainda
permitem que uma pessoa ou grupo altere consultas de dados na republicação. Escolher Editar
não concede esse consentimento adicional.

Uma republicação por alguém com `edit_data` é consentida automaticamente, registrada como feita
por meio de sua concessão. Ele ainda precisa ler toda tabela a que a consulta tem acesso, e o
proprietário também. O escopo dos papéis de Owner ou Admin nunca concede isso automaticamente. Qualquer pessoa que pode
editar a página o reduz ou remove, e uma troca de propriedade derruba toda
concessão `edit_data` para `edit`.

### Quem é proprietário de uma página { #who-owns-a-page }

O primeiro proprietário é o membro que criou o rascunho ou a pessoa por quem a
primeira execução de publicação agiu. As permissões do proprietário se aplicam a consultas ao vivo,
e o proprietário consente em compartilhar os resultados. A propriedade nunca
muda automaticamente. Se você excluir o proprietário, a página fica sem proprietário.

O proprietário a entrega a outro membro ativo da organização com **Alterar
proprietário** no menu do visualizador, e um Owner ou Admin pode reatribuir qualquer página, uma
cujo proprietário sumiu incluída. Cada um faz isso pessoalmente, não personificando
alguém. Uma concessão para editar a página não o permite. Não há ferramenta de agente para isso.

A troca é imediata, sem etapa de aceitação. Os dados da página param de chegar
ao público até o novo proprietário confirmá-los, todo consentimento até agora é nulo para sempre
(para que devolver a página nunca reviva um antigo), o consentimento automático desliga, qualquer
solicitação pendente é anulada, toda concessão `edit_data` cai para `edit`, e o antigo e
o novo proprietário são notificados, exceto quem fez a troca. Isso é auditado como
`artifact.owner_changed`.

Dar a uma página sem proprietário visibilidade `private` conta como assumi-la, e é aberto
apenas a um Owner ou Admin. Passa pelas mesmas regras.

### Solicitações de compartilhamento { #share-requests }

Ampliar quem pode abrir uma página que lê dados — uma visibilidade mais ampla, ou uma nova
concessão ou um nível mais alto — é decisão do proprietário, ou de um Owner ou Admin pelo
proprietário. Estreitar é aberto a todo editor. Uma página que não lê dados mantém as
regras ordinárias de compartilhamento.

Qualquer outra pessoa que pode editar a página e tenta ampliá-la não recebe uma recusa.
A plataforma registra uma solicitação. Há três tipos:

| Tipo | Feita por | Pede |
|---|---|---|
| `audience` | Um editor, na caixa de diálogo Compartilhar ou pela `share_artifact` de seu agente | Ampliar quem abre a página |
| `access` | Um membro da organização da página que abre seu link sem acesso | Abrir a página, com uma nota opcional |
| `version` | A publicação de outro editor cuja versão lê dados diferentes | Confirmar essa versão |

Um membro pode ter uma solicitação `audience` pendente e uma `access` pendente por página,
e uma página tem uma solicitação `version` pendente; uma mais nova substitui a mais antiga.
As solicitações são limitadas a dez por hora por pessoa por organização por padrão
([`RATE_LIMIT_ARTIFACT_SHARE_REQUESTS_PER_HOUR`](configuration.md)). Uma solicitação `version`
conta para a cota do publicador também: passado isso, uma republicação ainda
substitui a solicitação pendente, mas o proprietário não é notificado novamente.

O proprietário da página decide. Quando ela não tem mais proprietário, os
Owners e Admins podem recusar; para aprovar, eles primeiro entregam a página a um membro
(**Alterar proprietário**), que confirma os dados. Uma solicitação expira sem decisão quando as consultas da página mudam, o proprietário muda ou a página é
arquivada.

O proprietário é notificado no console e por e-mail, conforme definido em **Configurações →
Notificações** ("Solicitações de página"). A notificação informa a página e o
solicitante, nunca seus dados.

Elas são respondidas em uma seção **Solicitações** da caixa de diálogo Compartilhar, e um botão **Solicitações** na
faixa do visualizador mostra quantas aguardam. Aprovar uma solicitação `audience` ou `access`
aplica a visibilidade e concessões que ela pediu, cada uma apenas onde ainda amplia.
**Nunca consente dados**: quando a versão servida ao público não tem consentimento
que se mantenha, aprovar é recusado com "Confirm the page's data before sharing it", e
o proprietário confirma os dados primeiro, depois aprova. Recusar não compartilha nada.

Uma solicitação `audience`
ou `access` feita sob um vínculo que desde então terminou — o membro foi
removido e convidado novamente — não pode ser aprovada; recuse-a.

A lista de solicitações (`GET /api/v1/artifacts/{id}/share-requests`) sempre contém toda
solicitação pendente. Com `include_decided=true`, ela adiciona as decididas e nulas, que
são mantidas, mais novas primeiro e uma página por vez com `skip` e `limit` (50 por padrão, no
máximo 100); `total` conta todas elas, e a caixa de diálogo Compartilhar diz quando mostra apenas as
decididas mais novas.

O solicitante não é informado quando ela é decidida: a página abrir, ou não, é a
resposta. Uma página que não lê dados recebe uma solicitação `access` simples, que qualquer
editor dela pode aprovar.

#### Solicitar acesso { #requesting-access }

Um membro da organização que abre o link de uma página que não pode abrir vê "You
don't have access to this page", um campo de nota e **Solicitar acesso**. Nada mais
é revelado: nenhum título, proprietário ou agente. Um visitante desconectado ou alguém de outra
organização recebe o não encontrado ordinário.

#### Revisar uma versão alterada { #reviewing-a-changed-version }

Uma solicitação `version` abre a página para o proprietário na versão pendente, com seus dados reais.
A faixa diz quem alterou os dados que a versão mostra, com **Revisar alteração de
dados**. O painel compara as consultas de página da versão com a que o público
vê agora, vinculação por vinculação e em palavras: campos, filtros, ordem, limite e tabelas vinculadas
adicionados, removidos ou alterados, cada um marcado **Mostra mais**, **Mostra menos** ou sem
alteração, novas vinculações com seu detalhamento completo e as inalteradas recolhidas.

Um alternador, **O que outros veem**, mostra a página como o público a tem. O painel informa
quem publicou a versão e quando, e vincula à conversa quando o proprietário pode
abri-la. **Aprovar** confirma a versão. **Recusar** mantém o público na versão anterior
e marca a versão `declined` em seu histórico; uma republicação posterior pergunta novamente.
Na lista de Solicitações, uma solicitação de versão oferece **Revisar alteração de dados**, não Aprovar:
ela é confirmada a partir da revisão.

### Compartilhar uma página a partir de um agente { #sharing-a-page-from-an-agent }

`share_artifact(name, visibility?, people?)` permite que um agente peça que uma página seja
compartilhada: `visibility` é `team` ou `org`, `people` são membros por nome completo ou
e-mail e grupos por nome, cada um pedido em nível de visualização. Ele **nunca compartilha nada**. Ele
registra uma solicitação `audience` para a pessoa para quem a execução é — a própria execução do proprietário
incluída — e responde "Waiting for Alex to approve in the page's Share dialog".
A aprovação é uma pessoa no console, conectada com a própria conta, nunca uma chamada de ferramenta.

Um nome que não corresponde a ninguém, ou a várias pessoas, é relatado de volta, nunca adivinhado. Ele
não pede nada público: o link público é configurado apenas no console. Uma execução sem
pessoa por trás dela, como um visitante de widget, não pode pedir.

### O que o visualizador vê { #what-the-viewer-sees }

Uma página com vinculações mostra um selo **Ao vivo** em seu cartão, no widget de artefato do painel
e no visualizador. No visualizador, seu ponto pulsa enquanto os dados
chegam e fica âmbar quando algumas fontes estão indisponíveis para este visualizador. Um
visualizador que não pode ler nenhuma delas não vê selo, e nem uma versão mais antiga.

O visualizador tem **Atualizar**, que lê os dados novamente e atualiza uma página que
usa `agenticos.onData` no lugar, com quando foi lido pela última vez na dica de ferramenta do botão.
Ao lado está um menu para atualizar automaticamente: Desativado, a cada minuto, a cada 5
ou 15 minutos, ou a cada hora. Cada visualizador escolhe o seu, e a escolha é
lembrada por página naquele navegador.

A atualização automática não faz nada enquanto a aba está oculta e lê uma vez quando a aba
volta se um tique foi perdido. Ela para quando os dados são recusados (a página
sumiu para este visualizador) e quando nenhuma fonte na página pode ser lida, até o
visualizador clicar em Atualizar e uma leitura responder. Uma falha que não diz nada sobre a
página, como um erro de servidor, mantém a sondagem. Uma resposta ocupada (429) é tentada
novamente duas vezes, com um segundo de intervalo, antes de o visualizador ser informado "Busy, try again in a
moment."

Uma linha sob a faixa aparece apenas quando algo precisa de atenção: uma versão
aguardando confirmação, uma solicitação para revisar ou fontes que não podem ser lidas. Uma
página recusada diz "This page's live data is not available to you." Um leitor cujas
fontes não podem ser lidas vê quantas ("2 of 3 sources unavailable to you"). Um editor
também vê por quê para cada fonte, com um link **Abrir a tabela** para a tabela vinculada.

Quando um agente publica uma nova versão enquanto alguém tem a atual aberta,
a próxima leitura (uma atualização, manual ou automática) move o visualizador para a versão
que agora lhe é servida: a página é carregada novamente, com seus próprios dados. Um visualizador que
escolheu uma versão no menu de versões permanece nela.

Em uma versão mais antiga, dados ao vivo não são lidos. O visualizador diz "Live data only on the
current version." com **Abrir atual** e, para um editor, **Restaurar** para essa
versão. Uma restauração resolve as consultas de página da versão contra as tabelas como elas
estão agora, então é uma nova consulta quando uma tabela avançou, e aguarda consentimento como
qualquer outra republicação.

### Como os dados chegam à página { #how-the-data-reaches-the-page }

Quando o console abre uma página, ele pede um endereço assinado que carrega quem o visualizador
é. A rota de conteúdo lê cada vinculação **uma vez, no carregamento**, e escreve o resultado
no script de plataforma da página, para que a primeira chamada `onData` já tenha seus dados
e nenhuma ida e volta se siga. Um [link público ou um embed](#live-data-on-a-public-link) é
escrito da mesma forma, sob travas mais rigorosas. Nada é injetado para uma miniatura, um
cartão ou uma versão do histórico.

Atualizar e atualização automática continuam usando a rota de dados e um `postMessage` do console,
que agora responde as mesmas linhas de consulta de página para todos servidos com essa versão. A rota
nunca é armazenada em cache, o endereço é de curta duração e o conteúdo de um registro é mantido fora dos logs.
Uma vinculação que não pode ser lida a tempo ou falha no banco de dados é injetada `unavailable`
e a página ainda renderiza.

### Limites { #limits }

Toda resposta é limitada, para que uma página não possa derrubar a implantação:

| Limite | Valor |
|---|---|
| Vinculações por página | 5 |
| Registros por vinculação | 1.000 |
| Dados formatados por página | 4 MiB, divididos justamente entre as vinculações |
| Uma consulta | no máximo 2 s |
| Uma página | prazo de 5 s |
| Carregamentos de dados | 30 por minuto por visualizador, um em andamento por visualizador e um teto por processo |
| Leituras apenas de motivos (`rows=false`, faixa de um editor) | Os mesmos limites, contados separadamente dos carregamentos de dados |
| Solicitações de compartilhamento | 10 por hora por pessoa por organização (audience, access e version) |

Uma vinculação cortada diz `truncated: true`, com `limit` definido como `records` ou `bytes`
e `count` como o número de registros servidos. `bytes` também cobre uma leitura cujo
custo medido se esgotou antes que os dados formatados preenchessem a parte da página.

O prazo é verificado antes de cada consulta, sem cancelar nenhuma: cada consulta executa
no máximo o menor de 2 s e o tempo restante dos 5 s, e nenhuma consulta começa uma vez que
os 5 s são gastos, então uma página responde em cerca de 5 s e o relógio de parede pode alcançar cerca de
7 s. Carregamentos injetados contam para os 30 por minuto, como atualizações. Passado um limite de taxa,
a rota de dados responde 429, o console tenta novamente uma resposta ocupada duas vezes, e uma página servida com
seus dados recebe vinculações `busy`. Quando o Redis está fora, o piso local do limite de taxa e o
limite em andamento contam por worker de API, e o teto por processo ainda limita cada worker.

### Quem pode publicar uma página vinculada { #who-may-publish-a-bound-page }

Uma página se vincula a uma tabela apenas se a spec do agente publicador concede leitura nela, e
a pessoa por trás da execução lê toda tabela a que a consulta tem acesso, verificado quando a
página é publicada ou uma versão restaurada. Revogar qualquer um depois não para
páginas já publicadas; o acesso do proprietário é verificado novamente a cada carregamento.

Publicar um rascunho no console verifica novamente as consultas e ações existentes.
Quando um agente altera uma página vinculada, sua execução deve agir por um membro. Isso pode
ser um membro conectado no chat ou na API HTTP, um remetente de canal vinculado ou o
criador de um agendamento. Uma republicação inalterada não precisa de pessoa.

Um visitante de um widget, embed ou página hospedada, um remetente de canal não vinculado
e uma entrega de evento de agente (relé de GitHub, e-mail ou webhook) não se qualificam.
O mesmo se aplica por toda uma cadeia de execuções de fluxo de trabalho iniciadas por um ponto de entrada público.

## Copiar um App { #copy-an-app }

Em uma exportação de projeto, selecione o App e revise suas dependências. A cópia inclui
a fonte HTML ou Markdown atual e seus ativos inline. ZIP armazena a fonte
como um arquivo separado. Verifique a fonte em busca de texto privado antes de compartilhar o arquivo compactado.
Você precisa de permissão para editar o App de origem e o agente publicador de destino.

O novo App é privado. Links públicos, concessões de compartilhamento, registros ao vivo e aprovações
ficam para trás. Se a origem declara ações, consultas ou um formulário, a cópia atual
abre como uma página estática. Mapeie o formulário para um fluxo de trabalho com o mesmo ID de passo de gatilho Form.
Pular esse fluxo de trabalho remove a vinculação do formulário da cópia.
Para usar as declarações, publique o agente e os fluxos de trabalho mapeados,
revise as vinculações em **Histórico** e restaure a versão 1. Restaurar verifica o acesso novamente.
Consultas podem precisar de novo consentimento.

Consultas de tabela precisam de rótulos e tipos de coluna correspondentes. Quando você seleciona uma tabela diferente,
revise os rótulos de opção também. Um App sem agente publicador ou uma consulta para uma
execução passada específica só pode mapear para um App existente. Uma consulta que precisa de outra tabela vinculada
requer configuração manual. IDs escritos diretamente no código da página permanecem inalterados.

Se você pular uma dependência, a importação omite as ações e consultas que a usam.
Uma consulta com uma coluna ou opção arquivada torna o App disponível apenas por referência.
Um filtro em um etapa de fluxo de trabalho mantém seu ID de passo.

## Ações { #actions }

Uma página pode iniciar um [fluxo de trabalho](workflows.md), ou pedir algo a um agente existente
([um agente como uma ação](#agent-actions)), mas apenas quando uma pessoa concorda. A página
não age: ela pede, o console mostra à pessoa o que aconteceria, e a execução
pertence a ela. É assim que uma página se torna um pequeno app — um formulário que registra uma solicitação,
um botão que aprova uma fatura — sem a página deter qualquer poder próprio.

### Declarar ações { #declaring-actions }

O agente declara os fluxos de trabalho que uma página pode iniciar quando publica, com o argumento `actions`
de `publish_artifact`: até cinco entradas, cada uma um fluxo de trabalho (seu id ou nome exato)
e um **rótulo**, a palavra que a página usa para ele.

```json
{"actions": [{"workflow": "Approve invoice", "label": "Approve"}]}
```

Uma entrada pode nomear um agente em vez disso, com `agent`; veja
[um agente como uma ação](#agent-actions).

Um fluxo de trabalho pode ser uma ação apenas quando tudo isso se mantém:

- o agente publicador o tem na [capacidade Workflows](reference/capabilities.md#workflows),
  para que o que uma página pode iniciar seja parte do que o autor do agente revisou;
- ele está ao vivo (publicado, não arquivado) e começa a partir de um gatilho **Manual** ou **API**;
- a pessoa por trás da execução pode visualizá-lo e executá-lo. Um que ela não pode é respondido como se
  não estivesse vinculado, para que uma recusa nunca nomeie um fluxo de trabalho que a pessoa não pode ver.

O rótulo é texto simples de no máximo 60 caracteres com caracteres de controle e invisíveis
removidos; vazio, ele se torna o nome do fluxo de trabalho. Deixar `actions` de fora mantém as da
versão atual, e `[]` as remove. O resultado da publicação lista cada ação declarada
em palavras, ou diz `kept`. Uma página Markdown não pode ter ações. Uma execução com
ninguém por trás dela não pode adicioná-las ou alterá-las, e só pode republicar inalterada uma página
que já tem algumas. Restaurar uma versão mais antiga verifica suas ações novamente contra
o agente como ele está agora, e é recusado se uma não se mantiver mais.

Ações são armazenadas com a versão, então uma nova versão substitui a lista inteira e uma
mais antiga mantém a sua. Desvincular um fluxo de trabalho do agente depois não edita uma
versão publicada; o próprio estado do fluxo de trabalho e o acesso de cada visualizador são verificados toda
vez que a página é aberta e novamente quando uma execução começa.

### Acesso de visitante { #visitor-access }

Links públicos e embeds começam em modo somente visualização. Em um link sem senha, o
proprietário do App pode abrir **Acesso de visitante** e selecionar um fluxo de trabalho declarado que ele pode editar
e executar. Revise suas conexões, custos e resposta final antes de ativar a execução.
Qualquer pessoa com o link pode iniciar esse fluxo de trabalho como o proprietário e ver seu texto final
e resposta estruturada. O visitante nunca recebe uma conta do console ou um log de execução.

Defina um limite de 1–30 inícios por minuto para o App e 1–168 horas de retenção após a
conclusão. Uploads de arquivo e downloads de resultado começam desativados. Para uploads, liste extensões permitidas
e defina os limites por execução (até 10 arquivos e 25 MB no total).

Use `agenticos.chooseFiles`, `run`, `onRun` e `openFile` como em um App de membro. O host pode
pré-visualizar texto e imagens raster comuns. Ele exibe HTML como fonte. Apenas arquivos retornados
por esta execução estão disponíveis. Baixe-os antes de fechar ou recarregar a aba, o que
descarta seu recibo privado. Execuções e arquivos expirados saem na próxima limpeza.

Alterar configurações do link, rotacionar o link ou desativar a execução revoga recibos existentes.
Uma versão diferente de App ou fluxo de trabalho precisa de revisão. Revogar acesso
não cancela trabalho já iniciado.

### Quem vê quais ações { #who-sees-which-actions }

Quando o console abre uma página, ele lista as ações que a **versão servida** declara
que este visualizador pode executar agora: cada uma com o nome real do fluxo de trabalho, o rótulo da página e
os campos que seu gatilho pede. Uma que o visualizador não pode executar é deixada de fora. A faixa do visualizador
tem um menu **Workflows**, com links para as execuções de cada fluxo de trabalho; uma página que também
executa agentes o chama de **Executar** e vincula a página de cada agente.

Uma página não recebe ações, e sua chamada `run` é rejeitada de imediato, quando ela é mostrada:

- em um link público ou embed sem [acesso de visitante](#visitor-access), em uma pré-visualização ou uma miniatura;
- como uma versão mais antiga do histórico, ou uma que não é a versão servida a este visualizador
  (um público ainda aguarda consentimento para a mais nova);
- a um membro que não pode executar nenhum de seus fluxos de trabalho, ou a uma sessão personificada.

A rota de início recusa tudo o mesmo, então uma página que pulasse o console
não ganharia nada. Uma página em um link público ou em um embed ainda pode enviar valores ao único
[formulário](#public-form) que declara.

### Executar uma a partir da página { #running-one-from-the-page }

Na página, `agenticos.run(action, input)` — `AO.run` no
[kit de página](#the-library-set) — pede ao console para iniciar uma ação. `action` é um
id de fluxo de trabalho, o rótulo da página ou o nome do fluxo de trabalho. O console corresponde ao id
exatamente primeiro, depois ao rótulo, depois ao nome, ignorando caixa. Um nível que se encaixa em duas
ações não corresponde a nada e não cai para o próximo.
`input` é um objeto contendo exatamente os valores que o gatilho do fluxo de trabalho declara. A
chamada retorna uma Promise da execução concluída, e `onRun` (`AO.onRun`) ouve cada alteração
no caminho:

```js
AO.run("Approve", { invoice: "INV-204" }).then(
  (run) => show(run.status, run.output_text),
  (error) => show("not run", error.message),
);
```

O console não inicia nada até a pessoa concordar. Toda execução, quantas vieram
antes, abre uma caixa de diálogo de confirmação:

- seu título é o **próprio nome do fluxo de trabalho**, e o rótulo da página aparece apenas como uma citação;
- ele mostra todo valor que a página envia, por completo e como texto, com caracteres que não desenham
  nada ou reordenam o texto escritos por extenso (`\u{202E}`);
- **Executar** fica desativado por meio segundo e nunca recebe foco, para que um clique já a
  caminho não concorde; Cancelar tem o foco;
- uma pergunta fica aberta por vez, entre caixas de diálogo de execução e link, e uma solicitação que chega
  nesse meio-tempo é recusada como `busy`;
- após **três recusas** para uma abertura da página (recarregar o quadro mantém a
  contagem), o console para de perguntar e recusa solicitações adicionais até a página ser
  aberta novamente.

Uma solicitação é recusada sem caixa de diálogo quando é cedo demais (o quadro não carregou),
referencia uma ação que a página não declara, não se encaixa nos campos do fluxo de trabalho, ou vem
de qualquer coisa que não o próprio quadro da página sob o nonce que o console cunhou para aquele carregamento.
Uma mensagem de outro quadro, ou uma página obsoleta, é descartada sem resposta.

A promise rejeita com um `Error` cuja `message` é um código curto, para que a página redija
sua própria cópia:

| Código | Quando |
|---|---|
| `cancelled` | A pessoa recusou |
| `busy` | Outra pergunta estava aberta |
| `too_many_cancels` | Três recusas; a página não é perguntada novamente até ser reaberta |
| `not_ready` | A página pediu antes que seu quadro tivesse carregado |
| `unknown_action` | Nenhuma ação declarada que o visualizador pode executar se encaixa |
| `invalid_input` | Um valor está faltando, é desconhecido ou do tipo errado; `error.problems` lista `{field, kind}` apenas quando o console encontrou o problema, e está ausente quando o servidor respondeu 422 |
| `rate_limited` | Execuções demais desta pessoa, ou a cota de admissão do chamador ou da organização |
| `not_found`, `unavailable` | A ação sumiu, não é mais iniciável manualmente ou está arquivada, ou a página não pode executar ações aqui de forma alguma (um link ou embed somente visualização, uma pré-visualização, histórico, um visualizador sem ação executável) |
| `failed` | A execução não pôde ser iniciada ou acompanhada |
| `page_changed` | A página foi substituída enquanto a pergunta estava aberta |
| `no_task` | A entrada referencia um arquivo, e nenhuma [tarefa](#app-tasks) que a pessoa pode continuar está aberta |

### O que a execução é { #what-the-run-is }

A execução é do **visualizador**: ela começa com suas permissões e conta contra seu
orçamento, como se ele tivesse executado o fluxo de trabalho a partir do console. Seu gatilho é **App** (`app`), e ela registra a página e a versão que a pessoa estava olhando. A página
não confere nada; a execução é recusada quando a pessoa não poderia tê-la iniciado
ela mesma. Uma execução que aguarda uma aprovação ou alguém olhar para ela permanece no
[histórico de execuções](workflows.md#running-a-workflow) do fluxo de trabalho, e o visualizador mostra uma linha com
**Abrir execução**.

A página nunca recebe a execução inteira. Ela lê uma projeção: o status, o texto da resposta,
a resposta estruturada com referências de arquivo removidas, a primeira linha de um erro
(no máximo 200 caracteres) e, enquanto a execução aguarda alguém, o caminho para ela no
console. Uma execução em uma [tarefa](#app-tasks) também carrega seu `task_id`, os arquivos que
entregou por nome e id, nunca seus bytes ou onde são mantidos, e `delivering`
enquanto ainda estão sendo salvos. Apenas a pessoa que iniciou a execução pode lê-la, e apenas por meio da página
que a iniciou.

O console lê a execução com um atraso crescente e posta cada alteração para a página.
Uma execução que aguarda alguém é lida por dez minutos da aba visível. Depois
disso, a promise da página se resolve com o último estado, `paused: true` e sem `finished`,
e a página não ouve mais nada; a linha no visualizador é o caminho para a execução. Uma página
que é recarregada ou fechada não é informada de nada.

### Um agente como uma ação { #agent-actions }

Uma ação pode nomear um agente existente em vez de um fluxo de trabalho, para que uma página entregue uma solicitação
a um agente em que a organização já confia:

```json
{"actions": [{"agent": "Contract reviewer", "label": "Review"}]}
```

O agente deve ser um dos [subagentes](reference/capabilities.md#delegation) do agente publicador,
que é o que o autor desse agente revisou, e a pessoa por trás da execução de publicação deve
poder executá-lo. Um visualizador só o recebe quando pode executá-lo ele mesmo; uma restauração
o verifica novamente, como faz com um fluxo de trabalho.

Uma ação de agente recebe dois campos: `prompt`, a solicitação em palavras (obrigatório, no máximo
500.000 caracteres), e `files`, 1 a 20 ids das entradas atuais da [tarefa](#app-tasks) aberta.
Cada arquivo chega ao agente como o próprio anexo de chat da pessoa, lido como
[qualquer outro anexo](file-processing.md#who-reads-an-attachment). Arquivos precisam de uma tarefa.

A execução é do **visualizador**: ela é enfileirada como uma execução de API do agente, com suas
permissões, aprovações e orçamento, e auditada como `artifact.action_started` com o
agente e a solicitação de execução. Em uma tarefa, toda execução de agente continua uma conversa, no
Project da tarefa, de propriedade da pessoa que executou a primeira; outro membro executando o
agente nessa tarefa é recusado, porque a conversa é dela. A barra da tarefa a vincula.

Quando o agente faz uma pergunta, a execução aguarda (`awaiting_answer`). Um cartão acima da página
mostra as perguntas, e responder ali continua a **mesma execução** por meio da própria rota de respostas da execução
(`POST /runs/{id}/answers`). Uma execução aguardando uma aprovação vincula sua
conversa, onde ela é aprovada. O cartão lista os arquivos que o agente apresentou com
`present_file`, com **Abrir** e **Baixar**: cada um abre onde é mantido, sob o
próprio acesso do visualizador, e nada é copiado ou feito novamente.

A página lê a projeção que a execução de um fluxo de trabalho dá, mais `questions` (a redação, cabeçalho, escolhas de cada pergunta e se várias podem ser escolhidas) e `results` (o id de cada
arquivo apresentado dentro da execução, seu nome e seu tamanho), nunca onde um arquivo é mantido.

### Trabalhar em uma tarefa { #app-tasks }

Um editor pode escolher **Destino do Project** acima de um App interno. Selecione um fluxo de trabalho com uma entrada de arquivo, o Project, a pasta raiz e um layout. Opcionalmente, insira o nome de um campo de texto de nível superior na saída do fluxo de trabalho. O console usa seu valor como um nome de pasta. Se a pasta existir, escolha se para ou cria uma subpasta com a data e hora UTC. Envios simultâneos recebem nomes distintos.

Sem tarefa aberta, escolha um arquivo no formulário. Verifique o destino antes de adicioná-lo. Adicionar o arquivo inicia uma tarefa quando a entrada identifica um fluxo de trabalho configurado. A confirmação usual de execução ainda se aplica. Abra **Resultados** para verificar a entrega separadamente do processamento. Se o nome de saída estiver faltando ou for inseguro, corrija-o ali e tente novamente enquanto os arquivos estiverem disponíveis. A mesma execução fornece os arquivos. Tarefas manuais, links públicos e embeds mantêm seu comportamento existente.

Uma execução iniciada a partir de uma página termina, e a próxima não lembra de nada. Quando o trabalho recebe
arquivos ou mais de uma sessão — um contrato para revisar, um lote de faturas — a pessoa
trabalha em uma **tarefa de App**: uma frente de trabalho por meio de um App, com suas respostas, os arquivos
que recebeu, suas execuções e o que elas entregaram.

A barra acima de uma página com ações informa a tarefa aberta. Seu seletor lista as tarefas mais
recentemente ativas, cada uma com seu status, e encontra qualquer outra por nome. **Nova tarefa** pede seu nome e
onde seus arquivos são mantidos, e nada é presumido:

- **Em um Project.** Seus arquivos vão para uma pasta de um Project que a pessoa pode usar, por
  padrão `<App>/<task>`: os originais para `inputs/`, o que as execuções entregam para
  `results/`, nunca sobre um arquivo existente. Quem pode visualizar o Project lê a tarefa;
  quem pode usá-lo a continua, cada um pessoalmente. O Project a lista em sua
  [aba Execuções de fluxo de trabalho](projects.md#workflow-runs).
- **Pessoal.** A tarefa mantém seus arquivos ela mesma, e apenas seu criador a vê.

**Resultados** mostra os arquivos entregues e onde a tarefa os mantém.

A tarefa está no endereço (`?task=`), então um recarregamento ou um link do Project abre a
mesma. Compartilhar o App ou seu fluxo de trabalho não concede nada sobre uma tarefa.

As execuções de uma tarefa são lidas como as execuções de um agente são. Uma execução feita para uma tarefa, uma nova tentativa dela e
um fluxo de trabalho que ela chama são lidos por qualquer pessoa detendo `runs:view` (Builders, Operators, Admins
e Owners por padrão), e por quem pode visualizar a tarefa: qualquer pessoa que pode visualizar o
Project, ou para uma tarefa pessoal a pessoa que a iniciou. Um membro que pode apenas visualizar
o fluxo de trabalho não lê nenhuma delas, nem as linhas que seus
[Quick Logs](workflows.md#the-logs-page) escreveram. As execuções permanecem assim depois que a tarefa é
excluída.

A página trabalha com a tarefa por meio do console, sob o mesmo nonce que uma execução, e
nunca detém um caminho, uma chave de armazenamento ou uma credencial:

| Chamada (`AO.` no kit) | O que faz |
|---|---|
| `agenticos.onTask(fn)` | Chama `fn` com a tarefa aberta, ou `null` sem nenhuma, agora e a cada alteração: seu título, status, destino, respostas salvas, `can_continue`, suas entradas atuais por campo e os arquivos que suas execuções entregaram, cada um por nome e id |
| `agenticos.saveTask(state, {confirmed})` | Salva as respostas da página (um objeto, no máximo 64 KB) contra a versão lida por último; um salvamento mais novo por outra pessoa é `conflict`, nunca sobrescrito |
| `agenticos.chooseFiles(field, {multiple})` | Pede arquivos à pessoa para um campo `file` ou `files` que as ações da página declaram, de seu computador ou do Project da tarefa, e resolve com os arquivos adicionados |
| `agenticos.removeFile(id)` | Retira uma entrada atual da tarefa |
| `agenticos.openFile(id, {download})` | Abre uma entrada ou um resultado no visualizador do console, ou o baixa |

Cada uma rejeita com um código: `no_task`, `read_only` (a pessoa pode apenas ler esta tarefa),
`cancelled`, `busy`, `unknown_file`, `conflict`, `too_large`, `invalid` ou `failed`.

Um fluxo de trabalho recebe arquivos por meio de campos de entrada **file** e **files** em seu gatilho Manual ou API.
Em `agenticos.run`, o valor de tal campo é o id de uma das entradas atuais da tarefa,
ou um array de 1 a 20 ids distintos; qualquer outra coisa, ou um arquivo sem
tarefa aberta, é recusado antes que a execução exista. O console mostra o nome de cada arquivo na
caixa de diálogo de confirmação, com onde a tarefa mantém seus arquivos, e inicia a execução na
tarefa sob uma chave, para que um clique duplo inicie uma execução.

A execução recebe sua própria cópia de cada
arquivo, para que a retenção da execução nunca leve a da tarefa; uma nova tentativa e um fluxo de trabalho que ela chama recebem os
mesmos arquivos.

Quando a execução tem sucesso, um trabalho em segundo plano entrega seus arquivos de saída como o próprio principal da execução:
para a pasta do Project, ou para a tarefa pessoal. Um principal que não pode mais
escrever ali não entrega nada, e o histórico da tarefa diz isso. O mesmo faz uma
entrega da qual o trabalho em segundo plano desiste após sua última tentativa, seja o que for que a encerrou. A
promise da página se resolve uma vez que a entrega terminou, com os arquivos no resultado ou o
motivo de nenhum ter vindo.

Uma entrega que falha é mostrada nos resultados da tarefa e na aba de execuções do Project, com
o motivo. **Salvar novamente** salva os arquivos da execução novamente como a pessoa que o pressiona, se
ela pode continuar a tarefa; a execução não executa novamente, e isso funciona enquanto os arquivos da execução
são mantidos. Uma entrega repetida após uma falha encontra o arquivo que já escreveu, byte
por byte, e não escreve uma segunda cópia.

Os resultados de uma tarefa pessoal abrem no visualizador do console lado a lado, para que um resultado HTML
que carrega uma folha de estilo ou uma imagem por um endereço relativo encontre o arquivo que a mesma execução
entregou sob esse nome.

Respostas, histórico, arquivos entregues e as próprias cópias da tarefa de suas entradas permanecem até a
tarefa ser excluída. Um operador que quer cópias ociosas removidas define `APP_TASK_SCRATCH_DAYS`:
as cópias de uma tarefa que ninguém tocou por esse número de dias são então removidas, e adicionar um
arquivo novamente a continua. Excluir uma tarefa remove seu histórico e
suas próprias cópias, nunca os arquivos do Project. Excluir o Project ou o App exclui suas
tarefas.

### Limites e auditoria { #limits-and-audit }

| Limite | Valor |
|---|---|
| Ações por página | 5 |
| Rótulo | 60 caracteres |
| Execuções iniciadas a partir de uma página | 10 por minuto por pessoa e página (`RATE_LIMIT_ARTIFACT_ACTIONS_PER_MINUTE`) |
| Recusas antes que o console pare de perguntar | 3 por abertura da página (recarregar o quadro mantém a contagem) |
| Trabalho pendente | a própria cota de admissão das execuções de fluxo de trabalho, que também responde `rate_limited` |

Passado um limite, a pessoa vê uma mensagem e a página recebe `rate_limited`. Todo início é
auditado como `artifact.action_started` com a página, a versão, o fluxo de trabalho ou agente e a execução
- nunca a entrada, que é da pessoa e está na própria execução. Veja
[governança](governance.md#audit) e [a página de segurança](security.md#a-page-that-starts-workflows).

### Um formulário no link público { #public-form }

Um link público e um embed não executam ações: ninguém ali é um membro que poderia confirmar uma
execução. Tal página ainda pode enviar o que um visitante inseriu, por meio do
[gatilho Form](workflows.md#from-a-form) de um fluxo de trabalho. O agente declara um formulário quando publica,
com o argumento `form` de `publish_artifact`: o id ou nome exato de um fluxo de trabalho.

```json
{"form": "Contact request"}
```

O fluxo de trabalho deve estar vinculado na capacidade Workflows do agente e ser executável pela pessoa
por trás da execução de publicação, e deve começar a partir de exatamente um gatilho Form cuja página é
publicada e não pausada. Deixar `form` de fora mantém o formulário da versão atual, e `""`
o remove. Como ações, o formulário é armazenado com a versão, apenas uma execução agindo por um
membro o declara, altera ou remove, e uma restauração o verifica novamente.

No link público e em seus embeds, e em nenhum outro lugar, a página chama
`agenticos.submit(values)` — `AO.submit` no kit de página — com exatamente os campos do formulário:

```js
AO.submit({ name: "Ada", email: "ada@example.com" }).then(
  () => show("Thank you"),
  (error) => show("not sent", error.message, error.problems),
);
```

A página ainda não pode ter acesso à rede. Ela posta os valores para a página ao redor de seu
quadro, a página pública ou o documento do embed, que os envia para a rota de formulário do link,
`POST /api/v1/public/apps/<key>/form`, com a versão mostrada ao visitante e, para um
link atrás de uma senha, a senha.

O servidor verifica que o link abre a página e
ainda serve essa versão, encontra o formulário que essa versão declara e entrega os valores a
ele como a própria página do formulário faria: os mesmos campos, o mesmo campo honeypot (armadilha) oculto e o mesmo
`RATE_LIMIT_FORM_SUBMISSIONS_PER_MINUTE`. A execução começa como o membro que publicou o
formulário, com o gatilho **Form** (`form`), e registra a página e sua versão, que os
passos leem como [`source`](workflows.md#from-an-app).

Ninguém é perguntado primeiro, já que o formulário é tão público quanto seu próprio link. O visitante vê todo
valor que a página enviou, como texto, em uma barra sob a página, e se ele foi. A página ouve
um código, nunca o endereço do formulário, seu título ou sua resposta:

| Código | Quando |
|---|---|
| `sent` | O formulário recebeu os valores; a promise resolve com `{status: "sent"}` |
| `invalid_input` | Um valor está faltando, é desconhecido ou do tipo errado; `error.problems` lista `{field, kind}` quando o formulário os nomeou |
| `rate_limited` | O formulário ou o link recebeu solicitações demais neste minuto, ou trabalho demais da organização está em andamento |
| `unavailable` | A versão não declara formulário; o formulário está pausado ou seu publicador não pode mais executá-lo; o link está desativado, expirado ou serve outra versão agora; ou a página está aberta no console, onde ela executa ações em vez disso |
| `busy` | O envio anterior da página ainda não foi respondido |
| `not_ready` | A página pediu antes que seu quadro tivesse carregado |
| `failed` | A solicitação não chegou ao servidor, ou o servidor falhou |

Pausar o formulário, desativar o link da página ou publicar uma versão sem formulário o para
de imediato. Substituir o próprio link do formulário não altera nada aqui: a página nunca o conheceu.

## Um nome, um link { #one-name-one-link }

Um app que você cria no editor recebe um nome único automaticamente. Um agente
identifica um app por seu **nome dentro do agente**, como `weekly-report`
ou `churn-dashboard`. Publicar sob esse nome a partir do chat, da API, de um
[gatilho](triggers.md) ou de um fluxo de trabalho atualiza o mesmo app. Um novo nome
cria uma nova página. Nomes usam até 64 letras minúsculas, dígitos e hífens.

O nome também está **dentro do ambiente** de onde a execução respondeu. Uma execução em um
[ambiente](environments.md) nomeado — `staging`, `dev` — publica uma página própria
ao lado da do ambiente padrão, para que tentar uma nova versão de um agente não possa
republicar a página que leitores de produção favoritaram. O ambiente é lido
da própria execução, nunca do modelo, e a lista e a página o informam.

O nome é compartilhado por todos que executam o agente, mas a página não. Uma execução
republica um app existente apenas quando a pessoa por quem ela age é sua proprietária ou
detém `artifacts:edit` nele — do papel ou de uma concessão `edit`, a mesma
regra que gerenciá-lo no console. A execução de qualquer outra pessoa é informada de que o nome está ocupado
e publica sob outro, para que um colega pedindo ao mesmo agente compartilhado um
`weekly-report` não possa substituir a página atrás do seu link.

A lista de versões registra publicações separadamente do
[histórico de edição](#create-and-edit-an-app) do rascunho.

- Se um agente republica conteúdo, consultas e ações idênticos, o resultado
  diz `unchanged`. Isso reinicia o período de retenção sem adicionar uma versão.
- Apenas as versões mais novas são mantidas, `ARTIFACT_MAX_VERSIONS` delas (20 por
  padrão). Uma versão mais antiga é removida quando uma nova chega — exceto uma na qual o
  link público está fixado. Uma conversa que vincula a uma versão removida diz que
  a versão não é mais mantida e oferece a mais recente.

**Restaurar esta versão** coloca uma versão mantida de volta. Um membro que pode editar a página
abre a versão e a restaura; isso adiciona uma nova versão com os bytes da antiga,
para que o histórico mantenha o que aconteceu e a restauração possa ser desfeita da mesma
forma. Nada novo é armazenado. Isso é registrado na trilha de auditoria. A nova versão
diz de onde veio: a lista de versões a mostra como `v4 · restored from v2`,
e a API dá seu número `restored_from`, que uma publicação deixa vazio.

## Formatos suportados { #supported-formats }

| Formato | O que é armazenado | O que é servido |
|---|---|---|
| HTML (`.html`, `.htm`, ou `format: html`) | HTML publicado, incluindo o reprodutor e os dados de slides para uma apresentação Slides | O documento com um curto [script de plataforma](#how-the-page-is-isolated) |
| Markdown (`.md`, `.markdown`, ou `format: markdown`) | Markdown publicado | Uma página com tabelas e snapshots visuais isolados. HTML bruto é escapado. |

Uma versão é um documento autossuficiente de no máximo `ARTIFACT_MAX_BYTES`
(5 MiB por padrão). Não há pacotes de vários arquivos: incorpore seu próprio script,
estilos e imagens (como URIs `data:`) no único arquivo.

!!! warning "A página não tem rede"

    Scripts executam, então um gráfico desenhado por uma biblioteca funciona. Mas a página não pode carregar
    nada de lugar nenhum e não pode enviar nada para lugar nenhum — um script de CDN, uma
    fonte web de uma URL e uma chamada de API todos falham. As exceções são o
    conjunto de bibliotecas abaixo, que a implantação serve ela mesma, e os
    [dados ao vivo](#live-data) que o console entrega a uma página que declarou vinculações.
    A ferramenta diz isso ao modelo. É deliberado, e
    [Como a página é isolada](#how-the-page-is-isolated) diz por quê.

### O conjunto de bibliotecas { #the-library-set }

A implantação serve alguns arquivos ao lado de cada página, para que o modelo pare de colar uma
biblioteca de gráficos inteira em cada uma. Uma página os carrega por um endereço relativo, e
continua funcionando se a implantação depois mover seu conteúdo para outra origem:

| Endereço na página | O que é |
|---|---|
| `lib/chart-4.5.1.umd.min.js` | Chart.js 4.5.1, como `window.Chart` |
| `lib/d3-7.9.0.min.js` | d3 7.9.0, como `window.d3` |
| `lib/lucide-1.46.0.min.js` | Ícones Lucide 1.46.0, como `window.lucide` — o próprio conjunto de ícones do console |
| `lib/agenticos-3.css` | O kit de página: a aparência do console para páginas, claro e escuro, e os componentes `ao-` dos quais uma página é construída |
| `lib/agenticos-3.js` | `window.AO`: Chart.js no estilo do console, formatação de números no idioma da página, ícones, abas, `AO.onData`, `AO.records`, `AO.run` e `AO.onRun` para [ações](#actions), e `AO.onTask`, `AO.saveTask`, `AO.chooseFiles`, `AO.removeFile` e `AO.openFile` para [tarefas](#app-tasks) |
| `lib/agenticos-2.css`, `lib/agenticos-2.js` | A versão anterior do kit, mantida para as páginas publicadas contra ela |
| `lib/agenticos-1.css` | A primeira versão da aparência, mantida para as páginas publicadas contra ela |
| `lib/three-0.186.0/three.module.js` | three.js 0.186.0 como um módulo ES, com `addons/controls/OrbitControls.js` ao lado — mapeie `three` e `three/addons/` para eles com um mapa de importação |
| `lib/mermaid-12.1.0.min.js` | Mermaid 12.1.0, como `window.mermaid` |
| `lib/leaflet-1.9.4/leaflet.js`, `leaflet.css` | Leaflet 1.9.4, como `window.L` — desenha nos [blocos de mapa](#visuals) da implantação, quando ela tem algum |
| `lib/agenticos-map-2.js` | `window.AOMap.itinerary`: pinos numerados mostrados em ordem e soltados um por um mediante solicitação, um mapa 16:9 da largura da página, uma linha juntando-os e cartões para as paradas — em blocos de mapa, ou como um contorno das paradas sem eles. `lib/agenticos-map-1.js`, que solta os pinos no carregamento em uma altura, permanece servido para as páginas que o referenciam |
| `lib/agenticos-map-1.js` | `window.AOMap.itinerary`: pinos numerados soltados em ordem, uma linha juntando-os, pausar e repetir, e cartões para as paradas — em blocos de mapa, ou como um contorno das paradas sem eles |
| `lib/topojson-client-3.1.0.min.js`, `lib/world-atlas-2.0.2-110m.js`, `lib/agenticos-worldmap-1.js` | `window.AOWorldMap.draw`: um mapa-múndi em SVG — países sombreados por um valor, pinos e rotas de círculo máximo — sem servidor de blocos; carregue-os após d3, nesta ordem |

Todo nome carrega sua versão e é armazenado em cache por um ano. Os arquivos respondem
`Access-Control-Allow-Origin: *`, porque um script de módulo é buscado em modo CORS
e uma página em uma origem opaca envia `Origin: null` — sem isso, three.js não
importaria. Uma atualização adiciona um novo
arquivo ao lado do antigo, para que uma página publicada contra uma versão continue recebendo-a.
Nada é buscado de fora da implantação, então uma isolada da rede (air-gapped) funciona da
mesma forma. Os arquivos estão listados em `backend/app/core/catalog/artifact_lib/`.

A versão 3 mantém toda classe e chamada da versão 2. Ela também tolera marcação que um
modelo escreve de forma imprecisa: um título, subtítulo e linha meta colocados diretamente na
pilha do cabeçalho em vez de se espalharem por ela, uma tabela construída sem `<thead>`
ainda recebe sua linha de cabeçalho, e uma mensagem escrita no invólucro de uma tabela é preenchida.
Ela adiciona linhas de carregamento e nota, uma linha de legenda, um ponto ao vivo, listas, uma barra de ferramentas
com entradas, e o ícone e ações do cabeçalho. Ícones que um script adiciona após a
página carregar, como os registros de uma página ao vivo fazem, também são desenhados.

A [skill (habilidade)](skills.md) incluída **`artifact-pages`** ensina um agente a usá-los:
o esqueleto obrigatório, toda classe do kit, três modelos (um painel, um
relatório e uma tabela ao vivo desenhada com `AO.records`), o estilo da casa, ícones em vez
de emoji, e como alterar uma página com `read_artifact`. Uma nova organização a recebe
com as outras skills incluídas, uma existente por meio de `seed-skills`, e a
aba **Estilo de página** da capacidade Apps no Builder a oferece. Edite a
skill para descrever sua própria marca, e o agente a segue.

### O contrato da página e os avisos de publicação { #the-page-contract-and-the-publish-warnings }

A capacidade Apps e a ferramenta `publish_artifact` explicam como escrever um
relatório Markdown editável, uma página HTML ou uma apresentação de slides. As instruções incluem
um esqueleto de página, classes comuns do kit, ícones Lucide e `AO.records` para dados vinculados.
Agentes também podem definir seus próprios componentes e CSS. `artifact-pages`
oferece modelos adicionais e orientação de marca. Carregar a skill é opcional.

No desktop, a aba **Apps** abre no chat conforme o agente escreve uma nova página.
O avatar e status do agente mostram quando a escrita dá lugar à publicação.
Quando o modelo transmite `content`, o painel renderiza uma pré-visualização estática do
texto que chega. Scripts e dados ao vivo aguardam a publicação. Para um caminho de arquivo
ou um patch, o painel mostra progresso até a versão estar disponível. Você pode
fechar o painel a qualquer momento e reabri-lo a partir do workspace. Em um telefone,
abra-o manualmente.

A pré-visualização ao vivo atualiza no lugar. O cursor e avatar do agente seguem o último
texto visível. Role para cima para ler uma seção conforme o agente escreve. Role de volta
para o fundo para seguir novo texto novamente. O cartão do chat mostra o título e
progresso. Após a publicação, ele mostra a versão, e o avatar permanece no
cabeçalho do painel.

Uma página HTML publicada é então verificada, e o resultado carrega um `warning` com
uma linha para cada problema encontrado. A página é publicada de qualquer forma. As verificações:

- nenhum `<!doctype html>` como a primeira linha, ou nenhum meta de viewport;
- uma classe `ao-`, na marcação ou nomeada em um script, que a versão do kit que a
  página carrega não define e seu próprio `<style>` também não;
- uma tabela sem `<thead>`, ou sem a classe `ao-table`;
- ícones `data-lucide` sem `lib/lucide-1.46.0.min.js`;
- `AO.onData`, `AO.records`, `AO.run`, `AO.onRun` ou uma das chamadas de [tarefa](#app-tasks) em uma página que não carrega `lib/agenticos-3.js`;
- uma página vinculada cujo script nunca chama `agenticos.onData` ou lê
  `agenticos.data`, então ela não mostra registros.

### Ver a página: pré-visualização { #seeing-the-page-preview }

`preview_artifact` desenha a versão atual de uma página como alguém abrindo-a
a veria, 1280 pixels de largura, e entrega ao modelo uma imagem e um relatório escrito.
O relatório dá os dados de cada vinculação (registros, cortados, ou indisponíveis e
por quê), se a página pediu seus dados, erros não capturados com sua linha,
erros e avisos do console, o que a política de segurança da página recusou, solicitações
recusadas, caixas de diálogo e os avisos de publicação acima. A imagem tem no máximo 2400
pixels de altura; uma página mais longa informa qual é a sua altura total. Uma página ainda executando após 15
segundos é relatada como tal, sem imagem.

Cada renderização admite no máximo 2.048 eventos de navegador, com no máximo 256 aguardando para serem
processados, incluindo solicitações e mensagens do console. A carga JSON codificada em ASCII de cada evento
é limitada a 64 KiB, com um total de 1 MiB por renderização, incluindo
eventos já processados. Exceder um limite aborta a renderização, descarta seu
contexto de navegador e não retorna captura de tela ou PDF. Reduza mensagens de log e solicitações repetidas ou grandes
antes de tentar novamente.

A conexão do navegador também limita mensagens que chegam a 4 MiB. Respostas de captura de tela
e trechos de PDF transmitidos usam esse limite de transporte separadamente da
cota de eventos.

Os dados são lidos como a pessoa para quem a execução é, exatamente como o console os
leria para ela, e contam contra a cota de dados dessa pessoa. Em um chat em grupo,
apenas uma página de toda a organização pode ser pré-visualizada, as mesmas páginas que a lista mostra
ali, e ela é desenhada sem dados. O mesmo vale para uma página pré-visualizada por uma execução pela qual ninguém responde
- uma que um estranho iniciou por meio de um webhook, um formulário, uma mensagem de canal, um
e-mail ou um evento de repositório — seja quem for como ela executa. Uma superfície sem ninguém conectado
não pré-visualiza nada.

O renderizador responde solicitações com a página, o
[conjunto de bibliotecas](#the-library-set) ou uma recusa. `preview_visual`, pré-visualizações de App e
exportações PDF bloqueiam blocos de mapa, incluindo visuais sem imagens ou vinculações de dados ao vivo.
Fonte de autoria do modelo pode conter texto privado de conversa, que
coordenadas de bloco selecionadas pela página poderiam divulgar ao provedor.

Use os mapas SVG incluídos `AOWorldMap` para pré-visualizações sem rede. Blocos de rua configurados pela implantação
não são buscados para essas capturas de tela ou exportações PDF.

A imagem precisa de um navegador que o operador executa, nomeado por
[`ARTIFACT_RENDER_CDP_URL`](configuration.md#published-artifacts), e o extra `browser` do backend.
Essa configuração é somente do operador: ela é separada dos
hosts que um agente de navegação pode dirigir, e nenhum agente pode apontar um navegador para ela. Sem qualquer um, a ferramenta ainda retorna o relatório, sem a
imagem, e diz que a implantação não tem renderizador. Desative **Captura de tela de pré-visualização**
nas configurações da capacidade para um modelo que não pode ler imagens; o
relatório ainda volta. `agenticos cmd doctor` diz se o renderizador
responde.

Três skills incluídas adicionais constroem uma **apresentação de slides** como um app: `presentation-decks` (a variada apresentação HTML 16:9 de `artifact-pages`, com navegação por teclado, visão geral, seleção de paleta e um slide por página impressa), `deck-storyline` (o público, a decisão e uma linha de história de afirmações antes que qualquer slide exista) e `deck-review` (títulos que leem como o argumento, uma mensagem por slide, todo número rastreado, legível de longe). Use [Slides](#documents-and-slides) para um arquivo PowerPoint editável.

## Visuais { #visuals }

Um [visual](reference/capabilities.md#visuals) é um app que não foi salvo:
um desenho que um agente escreve na conversa com `draw`, mostrado sob sua
mensagem enquanto é escrito. É o mesmo tipo de documento — um visual `html` é
uma página, e um `svg` ou `mermaid` se torna uma página que o contém — e é
desenhado com o mesmo isolamento.

**O quadro.** `/api/v1/artifact-content/visual-frame` é uma página fixa na
origem de conteúdo, servida com a própria política que a página de todo app recebe. Ele não contém
desenho: o console posta o desenho nele conforme ele transmite, então nada precisa
ser armazenado antes que possa ser mostrado, e o isolamento vem do cabeçalho de resposta
em vez de uma tag meta `srcdoc`. Enquanto a chamada transmite, o quadro transforma
a marcação no lugar com scripts e manipuladores `on*` removidos; quando está completa,
ele escreve o documento inteiro para que seus scripts executem, exatamente como a página salva fará.
O quadro relata seu tamanho, seus erros e um heartbeat; um desenho que para de
enviar heartbeats é encerrado em vez de ficar segurando a aba.

**No chat.** Um desenho se alinha com o texto da mensagem e tem no máximo 672 pixels de
largura. A pré-visualização encaixa um SVG por seu `viewBox` até 480 pixels de altura e uma página
até 640 pixels de altura. Ela reserva a altura inicial até o primeiro conteúdo
aparecer gradualmente. Progresso aparece acima do desenho. Se o agente o revisa na
mesma resposta, você vê apenas a revisão mais recente.

Abra o painel lateral a partir do canto superior direito do desenho ou toque na pré-visualização
em um telefone. No painel, você pode ampliar e rolar, ler o código, salvar em Apps
e baixar a fonte SVG, HTML ou Mermaid. O agente recebe erros de renderização
durante o turno. **Corrigir** coloca uma solicitação com o erro no compositor.

Para um SVG concluído, você também pode copiar a imagem ou baixar um PNG de 2000 pixels de
largura com as mesmas proporções. **Baixar** fica desativado enquanto seu navegador
prepara o PNG. Se a exportação falhar, uma mensagem diz como tentar novamente.

**Abrir painel lateral** mantém um visual ao lado da conversa e compositor em telas largas. A resposta mantém uma linha em seu lugar, informando o visual, com **Mostrar aqui** para trazê-lo de volta. Arraste a fronteira do painel, use as teclas de seta para redimensioná-lo, e alterne entre **Pré-visualização** e **Código**. Chats estreitos usam a janela inteira. A mesma página ao vivo permanece montada por meio de visualizações de código e painel lateral e quando você fecha o painel, então entradas de formulário, controles deslizantes e posições de câmera 3D permanecem intactos. Abrir outro visual o seleciona sem reiniciar a página anterior. Trocar de conversa encerra esse workspace.

As abas **Visuais**, **Navegador** e **Arquivos** compartilham este workspace. Trocar de aba mantém o visual e arquivo selecionados montados, incluindo seus controles e posição de rolagem. A sessão do navegador também permanece selecionada; seu feed ao vivo pausa enquanto sua aba está oculta. Navegação automática não substitui uma aba que você selecionou. Abrir um anexo seleciona Arquivos, onde **Voltar a todos os arquivos** retorna à listagem. Fechar o workspace preserva sua seleção até você trocar de conversa.

**Verificar antes de salvar.** Peça ao agente para chamar `preview_visual` após desenhar ou revisar. Ele retorna uma captura de tela e diagnósticos de renderização do mesmo renderizador isolado usado por Apps. Você pode solicitar largura de telefone ou modo escuro. Isso verifica uma cópia nova da fonte, não os valores atuais em sua pré-visualização ao vivo. Ele requer o renderizador de Apps da implantação; sem um, a ferramenta relata explicitamente que nenhuma captura de tela foi tirada.

**Acompanhamentos.** Um controle em um desenho pode entregar a escolha da pessoa de volta à
conversa — *Plan this stop*, *Use these numbers* — chamando
`agenticos.followUp(text)`. O desenho apenas pede. O console mostra o texto exato
sob o desenho com *Enviar*, *Editar* e *Descartar*, e ele se torna a
mensagem da pessoa apenas quando ela clica em *Enviar*, um clique que o desenho não pode fazer
por ela. Uma solicitação chegando sem interação do usuário por trás dela — no carregamento, em um
temporizador — é descartada, assim como uma acima de 2.000 caracteres, e enquanto uma aguarda uma
segunda não pode substituí-la. Acompanhamentos são oferecidos apenas no chat:
`agenticos.canFollowUp()` é falso em um tópico compartilhado, o widget e um app,
onde `followUp` não faz nada e retorna `false`, então um desenho salvo continua
funcionando.

**Mapas.** Com [`VISUAL_MAP_TILES`](configuration.md#published-artifacts) definido, um
desenho ou um app pode desenhar em blocos de mapa reais: a implantação busca cada bloco
desse servidor e o serve de seu próprio caminho de bloco, `agenticos.map` diz
onde, e o kit de mapa desenha um itinerário nele com o crédito do servidor
abaixo. Sem isso, a mesma chamada desenha um contorno das paradas — pinos e
a linha entre eles, sem ruas — e o mesmo faz um mapa cujos blocos não carregam.
O agente diz isso em sua resposta: que nenhum servidor de mapa está conectado, e que um
administrador ativa mapas reais com esta configuração.

O mapa em uma miniatura de lista de Apps mostra todo pino no lugar.

**Mapas-múndi não precisam de nenhum.** Para qualquer coisa sobre países — clientes por país, escritórios, uma rota entre duas cidades — `AOWorldMap` desenha um mapa em SVG a partir de contornos de países que a implantação serve ela mesma: sem servidor de blocos, sem rede e sem contêiner extra. Este é o padrão para novos mapas, incluindo itinerários entre cidades. O agente carrega os contornos de países incluídos e desenha pinos e rotas sem requerer configuração. Mapas em nível de rua permanecem uma opção do administrador por meio de `VISUAL_MAP_TILES`; um serviço de blocos indisponível deve recorrer a este mapa SVG.

**Escolher a forma.** A skill `visual-design` diz ao agente quando um desenho
é a resposta certa de forma alguma: texto para um fato ou conselho, uma tabela Markdown para
valores exatos, `create_chart` para números para ver — então "now chart it" transforma uma
tabela em um gráfico nativo — e um desenho para explicar como algo se move, para
fazer uma ferramenta para o momento, ou para seguir lugares em um mapa. Seus modelos são um
diagrama, um explicador com controles deslizantes, uma aeronave 3D com pitch, roll e yaw, uma
calculadora e um itinerário; eles mostram fiação funcionando, não uma aparência para repetir.
A skill faz o agente escolher uma direção para cada desenho — silencioso e exato para um
diagrama ou uma ferramenta, editorial para um explicador, um mundo iluminado próprio para uma cena
ou um jogo, cor e tipo para um pôster — em vez de um estilo para todos. Um chat vazio com um agente que desenha abre em
um inicial para cada. Ativar Visuais no Builder vincula Gráficos também.

**Baixar um.** Um arquivo aberto do disco não tem quadro ao redor dele, então o
download carrega o que o quadro impôs. Um SVG mantém o desenho e perde
o que poderia executar ou acessar fora: scripts, manipuladores, documentos incorporados e qualquer
referência fora do arquivo. Uma página abre com a política do quadro à frente de
tudo que escreveu, e carrega suas bibliotecas da origem de artefato desta implantação.

**Salvar um como um app.** *Salvar em Apps* pede apenas um título, preenchido, e publica o visual como uma versão de um app sob o agente cujo turno
o desenhou, no ambiente em que esse turno executou, de propriedade da pessoa que o salva e
privado para ela até ela compartilhá-lo.
O servidor reconstrói o visual da transcrição — revisões aplicadas — em vez
de receber bytes do navegador, então o app é exatamente o que o agente desenhou.
O nome de um novo app é feito do título e nunca é um sob o qual o agente já tem
um app (`-2`, `-3` são adicionados), então dois desenhos com o mesmo título fazem dois
apps. Um desenho salvo antes — ou uma revisão dele — atualiza esse app com uma nova
versão, que é como uma revisão atualiza a página como a qual foi compartilhada. Pela API,
`name` em `POST .../visuals/{id}/publish` ainda escolhe o app. Salvar recebe
`artifacts:edit`.

**De um delegado.** Um desenho permanece na execução que o fez, então um agente
trabalhando como delegado de outro agente não desenha: `draw` diz isso a ele, e ele
descreve a imagem em seu resultado para o agente para quem trabalha desenhar na
conversa.

## Quem pode abri-lo { #who-can-open-it }

Todo novo app começa **privado**. Papéis Owner, Admin, Builder e Operator
também podem ler páginas publicadas privadas porque seu `artifacts:view` tem
[escopo](permissions.md#scope) `ALL`. Membros e Viewers podem abrir suas próprias
páginas e páginas compartilhadas com eles. Ler uma página sozinha nunca dá acesso
ao seu rascunho. Membros com direitos de edição de toda a organização, incluindo Owners
e Admins, podem editar rascunhos privados.

Seu link — aquele para o qual o cartão do chat e a resposta do agente apontam — abre a própria página
(a partir do cartão do chat, em uma nova aba), preenchendo a janela sob uma faixa com seu título, sua versão e
**Compartilhar**. Ninguém entra apenas por esse link: ele abre apenas para um membro conectado
que as regras abaixo já deixam entrar. Ele referencia a organização em que o app está
(`?org=`), então um membro de várias chega na certa.

Para renomear um app que você pode editar, clique no título ou escolha **Mais ações →
Renomear**. Pressione Enter ou clique fora do campo para salvar, ou Escape para cancelar.
Renomear preserva o conteúdo e o link.

Em **Compartilhar**, qualquer pessoa que pode gerenciá-lo pode compartilhá-lo de três formas:

| Alcance | Como | Quem |
|---|---|---|
| Membros ou grupos | `read` com [acesso à discussão](#comments-and-suggestions) opcional, `edit` ou `edit_data` | Membros desta organização |
| A organização | Visibilidade definida para toda a organização | Todo membro cujo papel tem acesso a apps compartilhados |
| Qualquer pessoa com o link | **Criar um link público** | Qualquer pessoa detendo o endereço, sem uma conta |

Compartilhamento e visibilidade usam o mesmo painel e as mesmas regras que agentes e
skills; veja [Permissões](permissions.md). Gerenciar um app — compartilhá-lo,
seu link público e suas configurações, restaurar uma versão, excluí-lo — precisa de
`artifacts:edit` nesse app, do papel ou de uma concessão `edit`.
Abri-lo precisa de `artifacts:view`.

A `share_artifact` do agente registra uma solicitação. Uma pessoa decide se
compartilha o app. Uma primeira publicação por um agente é privada, e [dados ao vivo](#live-data)
requerem [consentimento](#consent-the-owner-decides-who-reads-the-data). Para requerer
aprovação humana para cada publicação de agente, defina `tool_approval` em
`publish_artifact` na spec.

### Compartilhar uma página ao vivo { #sharing-a-live-page }

Abrir uma [página ao vivo](#live-data) mostra seus dados a qualquer pessoa servida com ela, lidos com o
acesso do proprietário em vez do seu próprio, então ampliar quem pode abri-la é decisão do proprietário.
O proprietário, ou um Owner ou Admin por ele, a amplia diretamente na caixa de diálogo Compartilhar
uma vez que os dados são confirmados; a tentativa de qualquer outro editor se torna uma
[solicitação](#share-requests). Estreitar é aberto a todo editor.

### O link público { #the-public-link }

Um link público é `/a/<key>` no próprio endereço do console, com uma chave aleatória de 192 bits
- a mesma regra que a chave da página de chat hospedada segue. Ele não diz nada sobre quem
o publicou ou a qual organização pertence.

**Substituir o link** emite uma nova chave, e a antiga para de abrir qualquer coisa de
imediato. **Desativar** o remove. Ambos são registrados na trilha de auditoria. Uma página que
alguém já tem aberta continua mostrando o que tem, mas recarregá-la, ou abrir
seu endereço de conteúdo novamente, responde 404 de imediato: o endereço referencia a chave do link,
e a rota verifica essa chave a cada carregamento. A própria vida útil do endereço,
`ARTIFACT_VIEW_TTL_SECONDS` (cinco minutos por padrão), é apenas o limite externo.

Um membro revogado está na mesma posição que antes: ele perde o app em sua
próxima solicitação, e uma página que já tinha aberta permanece por essa mesma janela no máximo.

Sob o link, **Compartilhar** contém suas configurações. Elas permanecem quando o link é substituído,
e um link desativado e ativado novamente as mantém:

| Configuração | O que faz |
|---|---|
| **Para de abrir após** | Uma data após a qual o link não abre nada, como se estivesse desativado |
| **Mostra** | A versão mais nova, ou uma versão mantida fixada para que uma nova publicação não altere o que pessoas com o link já viram. Uma versão fixada nunca é removida pela retenção |
| **Senha** | Pedida antes que a página abra. O link não diz nada — nem o título, nem quando foi publicado — até ela estar certa. Armazenada com hash, nunca mostrada novamente; toda tentativa conta contra o limite de taxa do link. Alterá-la ou removê-la encerra os endereços abertos sob a antiga: eles não carregam dados |
| **Sites que podem incorporá-lo** | Veja abaixo |

O cartão também diz quantas vezes o link foi aberto e quando por último. Ele conta
aberturas, não pessoas: nada sobre um visitante é armazenado. Toda alteração nas
configurações é auditada, informando quais configurações mudaram e nunca uma senha.

### Incorporá-lo em outro site { #embedding-it-on-another-site }

Uma página pública pode ser colocada em uma página de intranet, em um wiki ou no site de um cliente
com um `<iframe>`. Liste os sites em **Sites que podem incorporá-lo** — esquema e
host apenas, `https://intranet.example.com`, ou `https://*.example.com` para os
subdomínios de um site — e copie o **Código de incorporação** que Compartilhar então mostra.

O código enquadra `/api/v1/artifact-embed/<key>` na origem de conteúdo: um pequeno
documento próprio desta implantação, que enquadra a página no mesmo sandbox que em
todo lugar. Sua política permite apenas os sites listados enquadrá-lo, e a própria política da página
permite apenas esse documento e o console enquadrarem a página. Sem site
listado, ninguém pode. Uma página atrás de uma senha não pode ser incorporada — o embed diz
para abri-la em sua própria página em vez disso — e ninguém entra dentro de um quadro no
site de outra pessoa.

Um embed carrega os dados de uma página nos mesmos termos que seu link; veja
[Dados ao vivo em um link público](#live-data-on-a-public-link). Adicionar um site amplia
quem lê esses dados, então ele limpa o consentimento de dados.

### Dados ao vivo em um link público { #live-data-on-a-public-link }

A expiração do link público também rejeita tokens de conteúdo público emitidos anteriormente antes que bytes do documento sejam carregados. Um token cunhado logo antes do corte não pode estender esse link por sua própria vida útil de token. Tokens de conteúdo de membro permanecem governados pelo acesso do membro e expiração do token.

Uma [página vinculada](#live-data) mostra seus registros em seu link público e em seus embeds apenas
quando duas decisões separadas foram tomadas, e uma terceira verificação se mantém a cada carregamento.
Sem elas, a página pública renderiza como publicada, com toda vinculação `unavailable`.

1. **A organização o permite.** Um Owner ou Admin ativa **Páginas públicas com
   dados ao vivo** nas configurações da organização. Está desativado por padrão, ele avisa antes de
   ser ativado, e deve ser alterado conectado com a própria conta, nunca em
   nome de alguém. É um toggle de desligamento, não uma reinicialização: desativá-lo oculta os
   dados em toda página pública e embed no próximo carregamento e deixa o próprio consentimento de cada página
   sozinho, então ativá-lo novamente restaura as páginas cujo consentimento ainda se mantém.
2. **O proprietário da página o confirma para o link.** Nas configurações do link em **Compartilhar**,
   **Confirmar dados** abre uma tela com o que o consentimento dos membros mostra — as consultas de página da
   versão servida em palavras, toda tabela vinculada a que elas têm acesso — e
   quem pode lê-lo: qualquer pessoa com o link, sem conta e sem entrar, se uma
   senha o protege, quando ele expira e cada site incorporador. O proprietário, ou um Owner
   ou Admin por ele, o confirma conectado com a própria conta; uma concessão `edit` não é suficiente.
   Ele precisa que o link esteja ativo, o toggle da organização ativo e o próprio
   [consentimento](#consent-the-owner-decides-who-reads-the-data) dos membros para essa versão. Qualquer
   editor pode retirá-lo, conectado com a própria conta; um Owner ou Admin não pode fazê-lo
   personificando um.
3. **Toda trava se mantém a cada carregamento.** Veja [o que um visitante anônimo recebe](#what-an-anonymous-visitor-gets).

A confirmação é para a versão que o link serve — a fixada, senão a que
o público da página recebe — e está vinculada a dois resumos: a impressão digital de suas consultas de página
e um resumo de quem o link alcança (os sites incorporadores, se uma senha
está definida, se o link está ativo). Ela é recusada com um conflito se qualquer um mudou após a
tela ser desenhada. Ela é registrada sob o vínculo do proprietário, e auditada por nomes de tabela e
coluna, nunca por linha.

#### O que o anula, e o que não { #what-voids-it-and-what-does-not }

O que quer que amplie o público ou altere de quem são os dados limpa o consentimento, auditado
como `artifact.public_data_voided` com o motivo. Ativá-lo novamente recebe uma nova
confirmação.

| Anula o consentimento | Deixa-o sozinho |
|---|---|
| Desativar o link, ou arquivar a página | Substituir a chave do link: isso altera o endereço, não os dados |
| Remover a senha | Alterar a senha, a expiração do link, ou a versão fixada |
| Adicionar um site incorporador | Remover um site incorporador |
| Entregar a página a outro proprietário | O toggle da organização desligando |
| Retirar o consentimento dos membros para os dados | |

Uma versão fixada diferente, ou uma republicação que altera as consultas de página, não
anula o consentimento, mas para de ele se manter: a impressão digital da versão servida não
corresponde mais, então a página pública não mostra dados até alguém confirmar novamente. Um link expirado
também não mantém nada.

O proprietário e os outros editores veem por quê na faixa acima da página: o toggle está
desativado, o link não serve versão, as consultas mudaram, o proprietário saiu ou mudou, o
consentimento dos membros está faltando ou o link expirou.

#### O que um visitante anônimo recebe { #what-an-anonymous-visitor-gets }

Um visitante não é informado de nada sobre por quê. Antes que qualquer coisa seja lida, todo carregamento verifica que
o link ainda tem a chave para a qual o endereço foi cunhado, que ele não expirou, que
o estado da senha é aquele sob o qual o endereço foi aberto, que a versão ainda é
a que o link serve, que o toggle da organização está ativo, e que o consentimento de dados da página
e o consentimento dos membros se mantêm. Se qualquer um falhar, a página renderiza com toda vinculação
`unavailable` e sem motivo.

Então cada vinculação é verificada por si só: o proprietário ainda deve
ser um membro ativo que lê a tabela, e a tabela não deve ter divergido da
consulta. Uma vinculação que falha ali fica `unavailable`; as outras ainda carregam.

Os registros são escritos na página no carregamento e são daquele carregamento. A página pública
e o embed não têm Atualizar e nenhuma rota de dados, e a página não pode pedir mais;
o visitante recarrega para ver uma alteração. Uma chave rotacionada ou removida é um 404, não uma página
sem dados, e uma senha alterada ou removida dá a um endereço antigo uma página sem dados.

#### O cache e o teto { #the-cache-and-the-cap }

Um carregamento anônimo custa leituras de tabela, então leituras são compartilhadas. Os registros de uma vinculação são mantidos por
30 segundos na memória do processo de API, indexados pela versão, a vinculação, a impressão digital das consultas
e o vínculo do proprietário — **nunca no Redis**, porque eles são registros. Toda
trava acima executa antes que o cache seja perguntado, então uma organização desligada, uma chave rotacionada ou
um consentimento retirado tem efeito de imediato, seja o que for mantido. Uma leitura falhada ou indisponível nunca é mantida.

A memória é limitada: `ARTIFACT_PUBLIC_DATA_CACHE_BYTES` (32 MiB por padrão) e 64 leituras
por processo, a menos recentemente usada descartada primeiro, e uma leitura maior que o orçamento não é mantida.
Separadamente, cada página pode ler de suas tabelas `RATE_LIMIT_ARTIFACT_PUBLIC_DATA_PER_MINUTE`
vezes por minuto (60) entre todos os seus visitantes. Um carregamento que precisa ler das tabelas conta uma vez, então uma
página movimentada é limitada pelo teto e não por seu público. Passado isso, ou enquanto o processo
já serve tantos carregamentos de dados quanto pode, uma vinculação que precisa de uma leitura volta
`unavailable` para esse visitante.

## Como a página é isolada { #how-the-page-is-isolated }

HTML de App pode incluir scripts escritos por uma pessoa ou gerados por um
agente. A plataforma isola a página do console e da sessão do leitor.

- Os bytes vêm de uma rota separada, `/api/v1/artifact-content/<token>`,
  que não lê cookie nem sessão. O token é assinado, referencia uma versão,
  e expira em minutos. Ele é cunhado apenas após uma concessão ou um link público
  admitir o chamador.
- Toda resposta de conteúdo carrega `Content-Security-Policy: sandbox
  allow-scripts allow-modals`, sem `allow-same-origin`. A página executa em uma
  origem opaca, então ela não pode ler cookies, armazenamento ou página do console, e uma
  solicitação que ela fizesse não carregaria nada do visualizador. Isso se mantém mesmo quando
  alguém abre o endereço de conteúdo por si só.
- A mesma política define `default-src 'none'` e `connect-src 'none'`. A única
  fonte remota que ela referencia é o próprio caminho do conjunto de bibliotecas na origem de conteúdo,
  para scripts, estilos e fontes — e, em uma implantação que define
  `VISUAL_MAP_TILES`, imagens de seu próprio caminho de bloco,
  `/api/v1/artifact-content/tiles/{z}/{x}/{y}`. Essa rota recebe três números,
  cada um verificado contra o zoom em que pode existir, e busca o próprio bloco, então
  uma página nunca aprende o endereço ou chave do servidor de blocos e não pode enviar a ele nada
  que escolheu. `frame-ancestors` referencia apenas o console — e,
  para uma página com um link público e sites incorporadores, o documento do embed e
  esses sites. O quadro no console carrega a mesma lista `sandbox` como uma
  segunda trava.
- Não há `allow-popups`. `connect-src` não governa navegação, então um link
  que abrisse uma nova janela seria uma forma de enviar o que a página mostra para um
  endereço que a página escolheu. Em vez disso, toda página servida recebe primeiro um curto script de plataforma:
  um clique em um link para outro site se torna uma mensagem para o pai do quadro.
  O console e a página pública mostram o endereço completo e o abrem em uma
  nova aba apenas quando a pessoa concorda; o documento do embed faz o mesmo em uma barra
  sob a página. A página poderia enviar essa mensagem ela mesma, então ela é uma solicitação e
  nunca uma permissão — a pessoa lendo o endereço é o que fica entre uma
  página com prompt injetado e o endereço para o qual ela enviaria seus números. Um
  [acompanhamento](#visuals) é o mesmo tipo de solicitação: o console mostra o texto
  e uma pessoa o envia.
- Dados ao vivo chegam à página de um membro de duas formas, ambas decididas por visualizador no
  servidor. No carregamento, a rota de conteúdo escreve os registros de cada vinculação no script de plataforma da página
  para o membro que o endereço assinado informa; uma atualização chega por
  `postMessage` do console, que a busca da rota de dados com a
  própria sessão do visualizador. A solicitação da página carrega um nonce que permite ao console
  corresponder cada resposta ao carregamento certo da página; isso é **correlação, não controle de acesso**.
  Um link público ou um embed recebe seus dados apenas no carregamento, escritos pelo
  servidor, e nunca os pede: ele não tem rota de dados e nenhuma atualização. Veja
  [dados ao vivo em um link público](#live-data-on-a-public-link) e
  [a página de segurança](security.md#a-pages-data-and-its-address).
- Uma página pode pedir para iniciar um [fluxo de trabalho](#actions) pela mesma ponte, com
  `agenticos.run`. Hosts públicos requerem [acesso de visitante](#visitor-access). No console,
  a solicitação é **apenas uma solicitação**. O console a aceita
  de seu próprio quadro sob o nonce daquele carregamento, a corresponde a uma ação que o servidor
  listou para este visualizador e a versão servida, e pergunta à pessoa em uma caixa de diálogo antes que
  qualquer coisa comece. A execução é então dela, então uma página com prompt injetado pode fazer a pessoa
  ler uma pergunta, nunca respondê-la por ela.
- Em um link público e em um embed, uma página que declara um [formulário](#public-form) pode pedir
  à página ao redor de seu quadro para enviar valores para esse formulário, novamente por meio de `postMessage` e
  sob o nonce de seu carregamento. A própria política da página não muda. A página pública envia
  apenas para a rota de formulário do link, e o mesmo faz o documento do embed, cuja política então permite
  `connect-src 'self'` e nada mais. O endereço do formulário nunca chega à página.
- Um endereço assinado carrega sua página algumas vezes por minuto no máximo, contado por
  endereço antes que qualquer coisa seja lida. O console e a página pública cunham um
  endereço novo cada vez que desenham o quadro, e cunhar um por meio de um link público
  é ele mesmo limitado por link.

Cartões na lista **Apps** usam uma imagem em cache da versão publicada.
Sem um renderizador de captura de tela, o cartão mostra o primeiro slide de uma apresentação nativa,
omitindo anexos de arquivo e gráficos que precisam de dados ao vivo.
Outras páginas abrem em uma sandbox sem scripts, interação ou dados ao vivo.
Abra o App para ver gráficos desenhados por scripts.

Além disso, uma implantação pode servir conteúdo de um **domínio registrável separado**
definindo `ARTIFACT_ORIGIN` — por exemplo
`https://agenticos-content.example.net`, roteado para a mesma API. A página está
então em outro site inteiramente. A origem opaca já a isola, então isso é
endurecimento que uma revisão de segurança pode pedir, não um requisito. Defina a variável para
o backend e para o frontend, que adiciona a rota de conteúdo dessa origem ao seu
`frame-src`. Veja
[Configuração](configuration.md#published-artifacts).

## Arquivar uma página { #archiving-a-page }

Arquivar tira uma página de todos sem perdê-la. Alguém que pode
editar a página escolhe **Arquivar** no menu **Mais ações** acima dela, e
uma caixa de diálogo diz o que isso faz antes que qualquer coisa mude. A página, suas versões,
suas concessões e seu nome são mantidos. Nada a serve até ela ser restaurada, da
mesma página. Arquivar é auditado como `artifact.archived`, e restaurar como
`artifact.unarchived`.

Enquanto uma página está arquivada, todo caminho que a mostraria responde como se ela
não estivesse ali:

- **O console.** Sua visualização e seus dados ao vivo são recusados, e o mesmo vale para um endereço assinado
  cunhado antes do arquivo. Um leitor que abre seu link é informado de que ela
  não está disponível. Alguém que pode editá-la vê quando ela foi arquivada, com
  **Restaurar** e **Excluir**.
- **Listas.** A lista de Apps e o widget do painel a deixam de fora. Escolha
  **Arquivados incluídos** na lista para vê-la, com um anel tracejado ao redor de sua página
  onde uma página servida tem um verde; um leitor de tela a lê como **Arquivado**.
  Apenas aqueles que podem editá-la a veem ali.
- **O link público e o embed.** Ambos não abrem nada.
- **O agente.** `publish_artifact` recusa o nome com uma mensagem informando o
  arquivo, então uma execução não pode iniciar uma segunda página sob ele. `read_artifact`,
  `preview_artifact` e `list_artifacts` tratam a página como ausente. Uma execução que
  não pode editar a página ouve apenas que o nome não é dela para alterar.

Arquivar desativa o link público, auditado como `artifact.public_link_disabled`,
e limpa seu [consentimento de dados](#what-voids-it-and-what-does-not). Restaurar não ativa
nenhum dos dois novamente. Um endereço enviado antes do arquivo permanece morto até alguém
fazer um novo a partir de **Compartilhar**. A expiração do link,
versão fixada, senha e sites incorporadores são mantidos para isso.

Pela API, `POST /api/v1/artifacts/{id}/archive` arquiva uma página, e
arquivá-la novamente não altera nada. `POST /api/v1/artifacts/{id}/unarchive`
a restaura, e responde `400` para uma página que não está arquivada. Ambos pedem o
direito de editar essa página, uma concessão incluída. `GET /api/v1/artifacts` lista
páginas arquivadas, para aqueles que podem editá-las, apenas com `include_archived=true`, e
`archived_at` em cada página diz quando ela foi arquivada.

## Seguir uma página { #following-a-page }

**Seguir** na barra de uma página coloca um aviso em sua caixa de entrada cada vez que ela recebe uma nova
versão — um agente a republicou com conteúdo diferente, ou alguém restaurou
uma versão mais antiga. Uma republicação que não altera nada não informa ninguém, então um agendamento
que não encontrou nada novo permanece silencioso. A pessoa cuja execução ou restauração fez a
versão não é informada sobre sua própria alteração.

Seguir não dá acesso. Qualquer pessoa que pode abrir a página pode segui-la, e um
seguidor que perde acesso para de receber avisos sem deixar de seguir. A
caixa de entrada verifica o acesso novamente quando é lida, então um aviso sobre uma página que não é
mais sua para abrir desaparece com esse acesso. O aviso também pode ser enviado
por e-mail; desative qualquer canal em **Configurações → Notificações → App
atualizado**.

## Retenção e exclusão { #retention-and-deletion }

Apps são uma [classe de retenção](governance.md#the-classes) própria,
medida a partir da **última publicação** — um relatório republicado toda semana está
vivo por mais antiga que sua primeira versão seja. Como toda classe, ela mantém apps para
sempre até uma organização ou a implantação definir um período.

Excluir um app — manualmente ou por retenção — remove toda versão, seus
bytes armazenados, suas concessões e seu link público. Uma página arquivada envelhece e é
excluída como qualquer outra. Excluir o agente não exclui
seus apps: eles permanecem legíveis e simplesmente não têm publicador. Excluir um ambiente nomeado
faz o mesmo às páginas publicadas a partir dele, então elas nunca chegam na
página do ambiente padrão de mesmo nome. Excluir a organização
os remove. Os apps de uma pessoa excluída permanecem e perdem seu proprietário, da forma como
seus agentes e skills fazem.

Os bytes vivem no [armazenamento de arquivos](configuration.md#uploaded-files-at-rest) da implantação,
sob `artifacts/<organization>/<artifact>/`.

## Limitações { #limitations }

- **Um documento autossuficiente por versão.** Sem pacotes, e sem rede de
  dentro da página além do conjunto de bibliotecas servido e os [dados ao vivo](#live-data)
  que o console entrega a ela.
- **Dados ao vivo são limitados.** Cada página pode usar cinco vinculações com 1.000 registros
  cada e cerca de 5 s por carregamento. Veja os [limites](#limits). [Valores copiados na
  publicação](#table-values-in-a-draft) permanecem fixos para essa versão.
- **Consultas ao vivo usam o acesso do proprietário.** Todos que podem abrir a página
  veem os mesmos registros. Consultas de página não têm busca de texto livre, nenhum filtro por visualizador
  como "me" ou "today", e nenhuma restrição de linha ou coluna além
  da própria consulta.
- **Links públicos e embeds precisam de duas confirmações para dados ao vivo.** A
  organização deve permiti-lo e o proprietário deve confirmá-lo para o link.
  Até então, uma página vinculada mostra "unavailable". Os dados são lidos com o
  acesso do proprietário quando a página carrega, podem ter até 30 segundos e não
  se atualizam. Veja [dados ao vivo em um link público](#live-data-on-a-public-link).
- **Uma página age apenas por meio de suas ações declaradas.** Um formulário ou um botão não tem para onde
  enviar o que coleta, exceto para iniciar um de até cinco fluxos de trabalho que seu publicador
  declarou, que a pessoa confirma toda vez e que executam como ela. Ela não pode
  chamar uma API, escrever um registro ou enviar uma mensagem ela mesma, e recebe de volta apenas o status e resposta de uma execução.
  Veja [ações](#actions).
- **Uma página aberta permanece acessível após a revogação de uma concessão até o fim da validade do endereço assinado**, cinco
  minutos por padrão. Desativar um link público ou substituir sua chave a encerra no
  próximo carregamento.
- **Um link dentro de uma página pede primeiro.** Ele abre em uma nova aba após uma pessoa
  concordar; a própria página não pode abrir uma janela ou navegar o console.
- **Um embed precisa do link público e nenhuma senha.** Membros não podem entrar
  dentro do quadro de outro site.
- **Versões removidas sumiram.** Uma conversa que vincula a uma versão mais antiga
  que a janela mantida só pode oferecer a mais recente.
- **Sem um renderizador, o agente não vê sua página.** Os avisos de publicação
  leem a marcação e não podem dizer como ela parece. Com um, a imagem é de um
  Chromium headless: fontes e tamanhos podem diferir levemente do navegador de um leitor.
- **Um visual desenha apenas no chat web e um tópico compartilhado.** Um app de chat recebe uma
  imagem dele onde `VISUAL_RENDER_CDP_URL` referencia um navegador, e seu título
  caso contrário; o widget e um embed em outro site mostram seu título.
- **Um tópico compartilhado mostra seus doze visuais mais novos**, e não mais que 16 MB
  deles entre eles. Qualquer pessoa detendo o link pode abri-lo quantas vezes quiser,
  então uma visualização é limitada; um turno passado qualquer um mantém seu texto e não mostra desenho.

## Resumo { #recap }

- Editores trabalham em um rascunho compartilhado, revisam sugestões e publicam uma revisão salva.
  Leitores veem versões publicadas.
- Um agente publica com `publish_artifact`. Seu ambiente e o nome da página
  determinam qual de seus apps ele atualiza. O link permanece o mesmo e
  você pode restaurar qualquer versão retida.
- Privado por padrão; compartilhado com concessões, a organização ou um link público, por
  uma pessoa. O link público pode expirar, fixar uma versão, pedir uma senha e ser
  incorporado em sites listados.
- Uma página pode se vincular a uma consulta de página — uma tabela, filtros, uma ordenação, um limite e campos -
  e mostrar dados ao vivo, lidos no momento da visualização com o acesso de seu proprietário, apenas uma vez que o proprietário
  confirmou compartilhá-los, e nunca armazenados na página. Qualquer pessoa com edição pode
  retirar esse consentimento; ampliar quem pode abrir uma página vinculada é do proprietário, ou uma solicitação.
  Um link público ou um embed mostra os dados apenas quando um Owner ou Admin o permitiu para
  a organização e o proprietário o confirmou para o link, e limpar o público do link
  limpa essa confirmação.
- Uma página pode declarar até cinco fluxos de trabalho que um agente vinculou; seus botões pedem ao
  console para iniciar um com `AO.run`, e o visualizador confirma cada execução em uma caixa de diálogo
  que referencia o fluxo de trabalho real e mostra todo valor. A execução é do visualizador, com
  o gatilho `app`, e a página lê de volta apenas seu status e resposta.
- O proprietário pode entregar uma página a outro membro, que deve confirmar seus dados novamente.
- Um curto contrato de página nas instruções de todo agente Artifacts, e avisos no
  resultado da publicação para o que parece errado na marcação.
- Servido de uma rota sem cookies em uma origem opaca sem rede além do
  próprio conjunto de bibliotecas da implantação, links que pedem antes de abrir, e opcionalmente
  um domínio próprio.
- Arquivar mantém uma página e não serve nada dela, o link público desativado, até
  alguém que pode editá-la a restaurar.
- Uma classe de retenção própria, medida a partir da última publicação.

## Carregamento de pré-visualização e compartilhamento { #preview-loading-and-sharing }

Selecione um cartão de App sob uma resposta para abrir ou fechar essa versão no painel lateral.
**Abrir o app** abre a mesma versão em uma nova aba do navegador ou no
app móvel. O próprio cartão não carrega documento ou miniatura.

Pré-visualizações visuais reservam seu espaço enquanto o renderizador carrega e aparecem gradualmente apenas quando a renderização termina; preferências de movimento reduzido desativam a animação. Listagens de Apps usam miniaturas estáticas em cache, específicas da versão, em vez de executar todo App novamente ao retornar à lista.

Falhas temporárias do renderizador e tempos limite recebem no máximo duas novas tentativas automáticas com atrasos crescentes. Um renderizador não configurado e acesso recusado não são repetidos. Retornar a um cartão ou alterar sua visibilidade não reinicia um orçamento de novas tentativas esgotado. Imagens bem-sucedidas permanecem em cache para sua versão autorizada.

A skill Apps inclui apresentações de slides HTML interativas, estilos de impressão para PDF e exemplos de componentes reutilizáveis. Exportação PDF precisa do renderizador configurado; uma pré-visualização apenas de validação não prova que um script executou com sucesso. Use a pré-visualização renderizada real para verificar gráficos, tabelas e conteúdo interativo. Para exportação PPTX, abra uma apresentação no [editor de slides](#documents-and-slides).

A ferramenta MCP da plataforma `create_app_public_link` requer acesso de edição e confirmação explícita de que o App pode ser compartilhado publicamente. Ela reutiliza um link existente e preserva sua senha, expiração e versão fixada. Dados ao vivo requerem consentimento separado do proprietário. Uma chamada é bem-sucedida apenas quando a API confirma a URL pública.

O exemplo de apresentação incluído usa cinco composições distintas: capa ilustrada, métrica grande, comparação, sequência e decisão. O exemplo de relatório recalcula totais selecionados e seu gráfico a partir das mesmas contagens. Design visual também inclui um estúdio de produto procedural com formas chanfradas, acabamentos de material, iluminação local de estúdio, separação de montagem, visualizações nomeadas e um fallback WebGL. Estes são exemplos HTML adaptáveis, não uma exportação PowerPoint ou de modelo de fabricação. Organizações existentes recebem revisões de skill por meio do fluxo normal de atualização e revisão da biblioteca; cópias editadas localmente permanecem protegidas.
