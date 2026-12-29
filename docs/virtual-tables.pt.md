---
source_sha: "d6aced28bc8e"
---

# Virtual Tables (tabelas virtuais) { #virtual-tables }

Escolha o ícone de uma tabela ao lado do nome dela na visualização de detalhes. A linha dela na [página inicial de Tabelas](#tables-home) e a linha dela no painel usam a mesma marca. **Usar ícone padrão** redefine o ícone; a escolha não altera colunas, registros nem versões do esquema. O controle segue o acesso de gerenciamento da tabela, inclusive as restrições de quadro de tarefas.

Uma **tabela virtual** é uma tabela tipada de registros que uma organização mantém para seus
agentes, [fluxos de trabalho (workflows)](workflows.md) e integrações: pedidos a conciliar, arquivos a
processar, leads a acompanhar.

Tabelas são metadados mais JSONB. Nada cria uma tabela SQL física, então criar uma
tabela custa uma linha, renomear uma coluna não altera nenhum registro e nenhum tenant (organização) pode inflar
o catálogo do banco de dados. Toda leitura e escrita passa por um único serviço,
`VirtualTableService`, de modo que o console, as ferramentas de agente, os nós de fluxo de trabalho e a API pública
compartilham as mesmas regras. Esta página descreve o serviço e suas rotas HTTP
sob `/api/v1/tables`; o documento OpenAPI é o contrato delas.


O workspace (espaço de trabalho) da tabela preenche a área disponível por padrão, sem um botão de expansão. Os detalhes do registro deslizam de baixo para cima em telefones e abrem ao lado em telas maiores. As linhas da tabela ficam diretamente abaixo da barra de ferramentas, sem uma segunda moldura nem painel vazio com preenchimento. O catálogo preenche a área disponível da página e mostra um paginador apenas quando existe mais de uma página.

Em telefones, **Tabela** mostra cartões de registro por padrão. Um padrão salvo ou um link para um formato específico tem prioridade. Toque em um cartão para ver detalhes ou use a caixa de seleção dele para selecioná-lo. Use o botão de grade para edições inline ou escolha **Lista** em **Formato** para linhas compactas. Pesquise e adicione registros na parte inferior da tabela.

Toda tabela mostra campos bloqueados `created_at`, `updated_at`, `created_by` e `updated_by` do registro. São as mesmas propriedades mostradas acima do Markdown, não cópias editáveis nos valores das células. Antes da primeira atualização, `updated_at` exibe o horário de criação. Esses campos permanecem visíveis quando colunas personalizadas estão ocultas. Os nomes deles são reservados para colunas recém-adicionadas ou renomeadas; nomes legados existentes continuam legíveis.

Defina um **Valor padrão** tipado nas configurações da coluna ou ao adicionar uma coluna. Registros novos o usam apenas quando o campo é omitido; um valor explícito ou null prevalece. Padrões de seleção podem informar IDs ou rótulos de opções ao enviar um esquema; o servidor armazena IDs. Escolha a cor de cada opção na lista de opções dela; **Automático** mantém a paleta original. Alterar uma cor preserva os IDs das opções e a revisão de significado da coluna.

A adição rápida fica diretamente após as linhas carregadas na área de rolagem delas. A exportação CSV do console inclui as quatro propriedades do registro. Exportações da API mantêm o formato existente, a menos que `include_metadata: true` seja solicitado. Propriedades do sistema são ignoradas ao criar uma tabela a partir de um CSV exportado; registros importados recebem metadados de sistema novos.

Em um documento Markdown, digite `/` no início de uma linha para pesquisar um bloco: tarefa, título, lista, citação, código, divisor, tabela, imagem, vídeo ou link. As setas e Enter escolhem um bloco; Escape fecha o menu. Cole imagens copiadas diretamente no editor. Imagens PNG, JPEG, GIF e WebP de até 100 MiB são armazenadas com a tabela, contam para a cota de armazenamento dela e seguem as concessões (grants) de acesso atuais dela. As imagens permanecem disponíveis quando a tabela é arquivada, inclusive referências retidas no histórico do registro.

Uma imagem de base de conhecimento que um agente ou um fluxo de trabalho escreve como `![caption](picture:<id>)` é copiada para a tabela ao salvar, sob o acesso do autor à base de conhecimento, e então é mostrada aos leitores da tabela como uma imagem colada; uma imagem que o autor não pode ler recusa o registro como `INVALID_RECORD`. Uma escrita copia no máximo 20 imagens, cada uma lida uma vez, não importa quantos registros e células a referenciem. A etapa de fluxo de trabalho `convert.markdown_to_email` transforma uma célula assim em um corpo de e-mail com suas imagens anexadas inline, para um envio pelo Outlook.

Os tipos de coluna `user` e `agent` referenciam um membro da organização ou um agente de IA acessível; `multi_user` e `multi_agent` referenciam até 100 identidades distintas. Escolha pelo nome a partir de sugestões com avatares. Os valores armazenados são UUIDs estáveis, e o vínculo ou a visibilidade do agente é verificado em escritas e padrões. Referências únicas oferecem suporte a `eq`, `ne`, `in` e `is_null`; referências múltiplas oferecem suporte a `contains` e `is_null`. Colunas de identidade não são classificáveis.

A opção **Modelos de documento** em um campo Markdown abre a biblioteca reutilizável daquela coluna. Salve o documento atual, personalize um modelo inicial, edite ou exclua modelos nomeados e escolha um padrão. Um padrão selecionado preenche novos registros automaticamente; editá-lo nunca reescreve documentos existentes. Cada coluna comporta até 10 modelos com no máximo 100.000 caracteres no total. As propriedades comuns do registro ficam acima dos corpos de documento no painel do registro.

Selecionar registros mostra uma barra flutuante na parte inferior da grade, sem deslocá-la: quantos registros estão selecionados, um controle que limpa a seleção e **Excluir**. Escape também limpa a seleção, a menos que um menu, uma caixa de diálogo ou um campo em edição o capture primeiro.

A primeira coluna numera as linhas; em uma tabela que você pode editar, o número de uma linha se transforma em sua caixa de seleção quando você passa o cursor sobre a linha, e toda linha mostra sua caixa de seleção assim que uma é marcada. O botão para abrir o registro permanece fixado ao lado dela, mesmo em uma tabela rolada horizontalmente, e aparece ao passar o mouse em um desktop.

Todo painel de registro mostra horários e autores de criação e atualização, com avatares. Painéis laterais começam em Pré-visualizar; documentos de página inteira começam em Escrever. Todo cabeçalho de coluna exibe o ícone de seu tipo, inclusive os das colunas do sistema, e o seletor de visualização mostra quantos registros a visualização comporta.

A linha abaixo dos registros exibe **Calcular** em toda coluna. Escolha o que ela calcula a partir do menu dela: **Contagem**, **Vazios** e **Preenchidos** para qualquer coluna, **Marcados** e **Desmarcados** para um sim/não, e **Soma**, **Média**, **Mín** e **Máx** para um número, inteiro ou rollup, formatado da mesma forma que as células da coluna.

A grade carrega registros uma página por vez conforme você rola, então esse número cobre apenas os registros já carregados: até que todo registro correspondente seja carregado, o número é sublinhado com pontos, e sua dica de ferramenta e seu menu dizem quantos registros ele cobre. As escolhas são lembradas por tabela e visualização neste navegador; elas não são salvas com a visualização, e outras pessoas que compartilham a visualização escolhem as suas.

## Clientes externos { #external-clients }

A procedência da escrita é registrada separadamente do membro que a autoriza. Novas escritas armazenam `created_source` e `updated_source` com o tipo de fonte, ID e nome de exibição: pessoa, agente, chave de API, fluxo de trabalho ou sistema. O console mostra o avatar de uma pessoa, o retrato de um agente ou um ícone de API/fluxo de trabalho ao lado do nome nas colunas do sistema e nas propriedades do documento. Criar define ambas as fontes; escritas posteriores preservam o criador. Registros existentes mantêm o membro registrado sem inventar uma origem histórica. Esses campos não podem ser fornecidos por meio de entradas de registro ou Markdown.

Chaves de API da organização são aceitas em `/api/v1/tables`. Envie
`Authorization: Bearer aos_…`; a organização vem da chave. Leituras precisam de
`tables:view`, escritas de registro e esquema precisam de `tables:edit`, e criar uma tabela
precisa de `tables:create`. O acesso atual do emissor e os escopos da chave se aplicam.
Recibos e histórico registram o emissor; uma chave não pode ampliar o acesso dele. Uma
tabela inacessível responde `404`, uma permissão de coleção ausente `403`, uma revisão desatualizada `409`,
e uma consulta ou registro inválido `422`. Repetir uma escrita de registro com a mesma
`Idempotency-Key` e corpo retorna o resultado original sem outro evento de criação.

`POST /api/v1/tables/{id}/records/query` aceita `columns` (até 100 IDs de colunas ativas)
junto com filtros, classificação, skip e limit. Apenas essas células e rótulos de link chegam
à resposta. `null` mantém o registro completo; `[]` retorna apenas metadados. Colunas computadas
são avaliadas antes da projeção, então suas dependências não precisam ser selecionadas.
Os mesmos registros aparecem imediatamente no console; o despacho de gatilho de tabela é
assíncrono e nunca atrasa a resposta CRUD.

## A página inicial de Tabelas { #tables-home }

**Tabelas** lista toda tabela que você pode abrir em uma única lista, alteração mais recente primeiro; **Belongs
to** (pertence a) diz de quem é cada uma. **Filtros** a restringe a **Minhas** (tabelas de que você é proprietário e seu próprio quadro de tarefas), **Organização** (tabelas que todos nela podem abrir), **Agentes**
(quadros de tarefas de agentes e tabelas que contêm um registro que um agente fez ou alterou por último; um
registro que uma pessoa alterou depois do agente não conta mais), **Projetos** (quadros de tarefas de projeto
e tabelas vinculadas a um projeto) ou **Compartilhadas comigo**, cada um com sua contagem.
Uma tabela pode contar em mais de um. O filtro é mantido no endereço (`?scope=`),
então um link o abre.

**New table** (nova tabela) primeiro pergunta a partir do que começar: **Blank table** (tabela em branco), **Task board** (quadro de tarefas) ou um
modelo. Um modelo cria uma tabela em uma etapa e a abre. **Note** (nota), **Calendar** (calendário),
**Roadmap** (roteiro), **CRM** e **Meeting notes** (notas de reunião) cada um traz suas colunas e visualizações compartilhadas,
a primeira sendo a padrão; um nome já usado recebe o próximo número. O status **At risk** (em risco) de um roteiro
é amarelo, o que uma linha do tempo marca. **Task board** abre seu próprio
quadro em vez de criar outro, e **Blank table** abre a caixa de diálogo de colunas.

**Sprints** cria duas tabelas: um backlog, cujos registros recebem uma **Key** (chave) numerada e
carregam pontos, um épico, uma pessoa, um agente, datas e uma classificação, e uma tabela de sprints
com seu início e fim, à qual a coluna **Sprint** do backlog se vincula. A segunda
recebe o nome que o console lhe dá no seu idioma, numerado quando já usado. O
backlog abre em seu **Sprint board** (quadro de sprint), que funciona em sprints, ao lado de **Backlog** (registros em nenhum sprint), **By person** (por pessoa), **Timeline** (linha do tempo) e **All work** (todo o trabalho).

**Tabelas** mostra seu quadro de tarefas privado primeiro quando ele corresponde à pesquisa e aos
filtros. Outras tabelas seguem na ordem de sua alteração mais recente, inclusive edições de
registro. Cada cartão mostra quem é o proprietário da tabela, suas visualizações, seu tamanho e quem a alterou por
último, inclusive o nome do agente se um agente fez a alteração.
Use **Filtros** para restringir a lista por proprietário.

Acima das tabelas correspondentes, **Pages** (páginas) lista registros cujos títulos correspondem à sua
pesquisa, alterados mais recentemente primeiro. Cada resultado abre como uma [página](#record-page).
Apenas tabelas com uma coluna de documento contribuem com resultados.

As rotas por trás disso: `GET /tables?scope=` com `sort=home` e as contagens de `scopes`,
`GET /tables/templates`, `POST /tables` com `template`, e `GET /tables/pages?search=` para páginas por título. O título de uma página
é a primeira coluna de texto de sua tabela; a pesquisa lê as 200 tabelas que você alterou
mais recentemente.

## Como uma tabela é construída { #how-a-table-is-built }

| Parte | O que é | Identidade |
|---|---|---|
| **Tabela** | Um nome, um proprietário, uma visibilidade e concessões, como um [arquivo de contexto](context.md) | `id`, estável |
| **Versão do esquema** | Um instantâneo imutável das colunas. Uma alteração acrescenta a versão N+1 | `version` |
| **Coluna** | Um rótulo, um tipo, se pode estar vazia, um padrão opcional | `id`, estável |
| **Opção** | Uma escolha de uma coluna de seleção | `id`, estável |
| **Registro** | Valores de célula indexados pelo id da coluna, uma revisão e um `external_id` opcional | `id`, estável |

Os valores são indexados pelo **id** da coluna, nunca por seu rótulo. Uma renomeação, portanto,
reescreve uma versão do esquema e nenhum registro. Um registro lembra a versão do esquema sob a qual
foi escrito pela última vez.

Um registro armazena apenas as células que contêm um valor. Uma célula enviada como `null` é limpa,
e uma leitura não mostra nada para ela. Em uma criação, o padrão de uma coluna preenche apenas as células que
você deixa de fora; uma célula que você envia como `null` permanece vazia.

## Tipos de coluna { #column-types }

| Tipo | Armazenado como | Filtros |
|---|---|---|
| `text` | Texto de até 1.000 caracteres | `eq` `ne` `contains` `starts_with` `in` `is_null` |
| `long_text` | Texto de até 100.000 caracteres | os mesmos de `text` |
| `rich_text` | Fonte Markdown de até 100.000 caracteres | os mesmos de `text` |
| `email` | Um endereço com um `@` e um ponto em seu domínio, até 254 caracteres | os mesmos de `text` |
| `url` | Um endereço `http` ou `https` com um host, até 2.048 caracteres | os mesmos de `text` |
| `phone` | Dígitos, espaços e `+ ( ) - . /`, pelo menos cinco dígitos, e um ramal como `x12` ou `ext. 12` no final. Um espaço não separável colado, um travessão tipográfico ou um prefixo `tel:` é armazenado como um espaço, um hífen e nada | os mesmos de `text` |
| `number` | Um número finito | `eq` `ne` `lt` `lte` `gt` `gte` `in` `is_null` |
| `integer` | Um número inteiro, no máximo 2^53 - 1 | os mesmos de `number` |
| `rating` | Um número inteiro de 1 a 5 | os mesmos de `number` |
| `boolean` | `true` ou `false` | `eq` `ne` `is_null` |
| `date` | `YYYY-MM-DD` | os mesmos de `number` |
| `datetime` | ISO 8601 com um fuso horário, armazenado como UTC | os mesmos de `number` |
| `single_select` | O id de uma opção | `eq` `ne` `in` `is_null` |
| `multi_select` | Uma lista de ids de opções | `contains` `is_null` |
| `link` | Uma lista de até 100 ids de registros da tabela à qual se vincula | `contains` (um id de registro) `is_null` |
| `lookup`, `rollup` | Nada: calculado quando um registro é lido | nenhum |
| `formula` | Nada: calculado a partir das outras colunas do registro quando ele é lido | nenhum |
| `autonumber` | Um número inteiro que a tabela dá a cada registro quando ele é criado | os mesmos de `number`, sem `in` e `is_null` |

O texto é armazenado exatamente como enviado. Espaços iniciais e finais, quebras de linha e
valores só de espaços em branco são dados do usuário, então os espaços das extremidades não são removidos. Apenas um limite de comprimento
se aplica, e o caractere NUL é recusado, em células, bem como em nomes, rótulos,
descrições e ids externos, porque o PostgreSQL não pode armazená-lo.

Um valor recusado referencia sua coluna por seu rótulo na mensagem da recusa, e
`details.fields` mantém o caminho `values.<column id>`. No console, um valor recusado
permanece em sua célula, ou em seu campo no painel do registro, com o motivo abaixo
dele.

Comparações correspondem apenas a células que contêm um valor. Use `is_null` para encontrar as vazias.
`contains` e `starts_with` recebem um pedaço de um valor, então `@example.com` encontra os
endereços em um domínio em uma coluna `email`.

As ferramentas de tabela de um agente e as etapas de tabela de um fluxo de trabalho referenciam uma escolha pelo rótulo de sua opção,
correspondido sem distinção de maiúsculas e minúsculas: eles escrevem e filtram por rótulo, e leem as
escolhas de um registro de volta como rótulos, inclusive os de uma opção arquivada. Um valor que não referencia nenhuma opção ativa
é recusado com a lista de opções válidas da coluna.

### Números automáticos { #automatic-numbers }

Uma coluna de **Automatic number** (número automático, `autonumber`) dá a cada novo registro o próximo
número de sua tabela, 1 primeiro, de modo que um item pode ser chamado de `AOS-431`. Seu `prefix` opcional,
uma letra seguida de até nove letras ou dígitos, é apenas como o
número é mostrado: o console e uma exportação mostram `AOS-431`, enquanto a célula, um
filtro e uma classificação contêm `431`. Ninguém escreve o número, pelo console, pela
API ou por um agente, e uma restauração o deixa como está. Um número nunca é dado duas vezes,
nem mesmo depois que seu registro é excluído.

Adicionar a coluna, ou trazê-la de volta do
arquivo, numera os registros que não contêm nenhum, do mais antigo primeiro, cada um como uma nova
revisão. Ela pode se tornar texto, um número ou um número inteiro; nada se torna uma.

### Texto rico e Markdown { #rich-text }

Escolha **Rich text (Markdown)** (texto rico) para notas com títulos, listas, tarefas, tabelas, links e código. Clicar em sua célula abre o registro. **Escrever** oferece uma área de texto de documento e uma barra de ferramentas para negrito, itálico, links, imagens e vídeo; **Pré-visualizar** usa o renderizador de chat para links e imagens, e links diretos HTTP(S) MP4, WebM ou Ogg se tornam vídeos com controles de reprodução e sem reprodução automática. HTML bruto não é executado. Em telas mais largas, **Expand editor** (expandir editor) abre um workspace maior. Documentos salvos começam em visualização; **Escrever** muda para edição.

Cartões Kanban se movem com uma pré-visualização do ponteiro e destaque do destino, animam entre raias e aparecem na raia de destino enquanto salvam. Uma escrita recusada restaura a raia anterior e preserva ações de conflito. O menu Move to (mover para) permanece disponível para usuários de teclado.

As propriedades do documento ficam acima do editor Markdown. **Created** (criado), **Last updated** (última atualização) e **Created by** (criado por) vêm do registro e não podem ser alterados por meio do Markdown. A data da última atualização segue as escritas do registro, inclusive alterações em outras células; ela recorre à data de criação antes da primeira atualização.

Armazene propriedades do documento em colunas tipadas da tabela; o editor Markdown não adiciona nem edita mais propriedades YAML. Novos modelos de caderno contêm apenas Markdown. Cabeçalhos importados existentes são retidos byte a byte durante edições do corpo, de modo que remover o editor de propriedades não descarta dados históricos. Datas automáticas e identidades de fonte ainda vêm do registro.

Escolha um modelo de documento padrão ao criar uma coluna de texto rico ou em **Columns** (colunas). Comece a partir de um documento em branco, nota, notas de reunião ou resumo de projeto e personalize o texto. Isso usa o `default` existente da coluna: a criação pelo console, pela API e por fluxo de trabalho o aplica quando a célula é omitida. Um valor fornecido explicitamente, inclusive uma cadeia vazia, prevalece. Alterar o modelo afeta apenas novos registros. **Use column template** (usar modelo da coluna) substitui um corpo de documento existente após confirmação e mantém suas propriedades. Consultas e conversões de texto mantêm seus contratos existentes.

## Links, lookups e rollups { #links-lookups-and-rollups }

Uma coluna `link` contém registros de outra tabela, ou da mesma, nomeada por
`link_table_id`. Escrever uma verifica que cada registro existe naquela tabela e
que o autor pode vê-lo, de modo que um link não pode ser usado para saber quais ids uma
tabela privada contém. Um registro lê seus links de volta nomeados, em `links`, pelo primeiro valor de texto de cada
registro vinculado, depois por seu id externo. Um registro vinculado excluído
desde então simplesmente sai.

Um `lookup` lê uma coluna dos registros vinculados por meio de uma coluna de link da
mesma tabela (`link_column_id`, `target_column_id`): os valores, uma escolha por seu
rótulo. Um `rollup` calcula um: `count` os links, ou o `sum`, `avg`, `min`
ou `max` de uma coluna de números — `min` e `max` também de datas. Ambos são calculados
quando um registro é lido e nunca armazenados, escritos, filtrados ou classificados.

O que um lookup mostra não vai além do que seu leitor pode: uma tabela vinculada que o
leitor não pode ver deixa os links sem nome e todo lookup e rollup por meio
deles vazio. Um link mantém sua tabela por toda a vida. Um lookup lê uma coluna que contém
valores, não outro link ou lookup, e arquivar uma coluna de link é recusado
enquanto um lookup ou rollup ainda lê por meio dela. Uma exportação escreve um link pelos
nomes de seus registros, e um lookup pelo que ele leu.

## Fórmulas { #formulas }

Uma coluna `formula` calcula um valor a partir das outras colunas do registro:
`{Price} * {Quantity}`, `IF({Total} > 100, "large", "small")`,
`ROUND({Total} / {Count}, 2)`, `DAYS({Due}, TODAY())`. Uma coluna é nomeada por seu
rótulo entre chaves, e renomeá-la reescreve toda fórmula que a referencia. Uma fórmula
calcula com `+ - * / %`, compara com `= <> < <= > >=`, junta condições com
`and`, `or` e `not`, e chama `IF`, `ROUND`, `ABS`, `MIN`, `MAX`, `CONCAT`,
`LEN`, `UPPER`, `LOWER`, `DAYS` e `TODAY`. Uma escolha é lida como seu rótulo.

Ela pode ler qualquer coluna ativa que contém valores, inclusive o resultado de um lookup ou rollup,
mas não um link ou outra fórmula, e uma coluna que uma fórmula lê não pode
ser arquivada. Salvar o esquema verifica a fórmula e diz o que há de errado com
ela. Um valor que ela não pode calcular — uma divisão por zero, texto em uma soma, uma célula vazia
- deixa a célula daquele registro vazia. Uma fórmula é calculada quando o registro
é lido, como um lookup, e nunca é armazenada, escrita, filtrada ou classificada.

Decimais são escritos com um ponto, `{Price} * 1.23`, em todo idioma: uma vírgula
separa os argumentos de uma função, então `{Price} * 1,23` é recusado com essa dica
em vez de lido como um número, e também o é uma chamada à qual ela dá um valor a mais, como em
`IF({Price} > 0,5, "yes", "no")`.

A contagem de valores de uma chamada é verificada quando sua fórmula é salva:
uma salva antes dessa verificação continua funcionando, e as outras colunas da tabela ainda podem ser
alteradas, até que alguém edite aquela fórmula. Uma recusa informa um `details.formula.reason` estável,
como `decimal_comma` ou `not_a_column`, que o console usa para dizê-lo no
idioma do leitor. O console mostra números, inclusive os de uma fórmula, com o
separador decimal do leitor — `12,177` em polonês — e deixa um número de quatro dígitos
sem agrupamento.

## Alterar um esquema { #changing-a-schema }

`PUT /tables/{id}/schema` recebe a lista completa de colunas que a tabela deve ter, e
o `expected_version` que o chamador leu por último. O serviço a reconcilia com as
colunas atuais:

- Uma coluna com um `id` é aquela coluna. Uma coluna sem um é nova.
- O **tipo de uma coluna muda apenas para um como o qual seus valores são lidos**, e a alteração
  reescreve o valor de todo registro. Qualquer valor se torna texto; texto se torna um número, um
  sim/não, uma data ou uma seleção única quando diz um — uma seleção ganha uma opção por
  valor distinto; um número inteiro se torna um número e volta quando é inteiro; uma data
  se torna uma data e hora, e uma data e hora se torna o dia em que cai em
  `time_zone`, uma zona IANA que por padrão é `UTC`; uma escolha se torna várias e
  volta quando há uma. Qualquer outra alteração é recusada.
- Uma alteração em que algum valor não é convertível é recusada, informando quantos e um exemplo,
  e nada é escrito — a menos que o id da coluna esteja em `clear_unconvertible`. Essas
  células são então esvaziadas, e o histórico de cada registro mantém o valor que ele continha. Uma
  coluna obrigatória nunca é esvaziada: torne-a opcional primeiro.
  `POST /tables/{id}/schema/preview` recebe o mesmo corpo e não escreve nada. Para cada
  coluna que muda de tipo, ele responde quantos valores permanecem, são reescritos e não se
  convertem, com até três exemplos de cada e `can_clear`.
- Algo que usa a coluna recusa uma mudança de tipo como recusa um arquivamento. Um
  registro cujo valor é lido de forma diferente no novo tipo passa para uma nova revisão, então uma
  edição contra seu valor antigo é um conflito, e seu histórico registra a alteração sob
  a pessoa que a fez; um valor que a alteração deixou como estava mantém a revisão de seu registro. Uma mudança de tipo não dispara nenhum [gatilho](#triggers): uma edição de esquema não
  inicia um fluxo de trabalho por registro.
- Texto se torna uma coluna `email`, `url`, `phone` ou `rating` quando todo valor é lido
  como um, e um número se torna uma avaliação quando é um número inteiro de 1 a 5. Cada
  um deles se torna texto novamente, e uma avaliação um número.
- Nada é excluído. Uma coluna ou opção deixada de fora é **arquivada**: seus valores permanecem
  legíveis e filtráveis, e escrever nela é recusado com `ARCHIVED_COLUMN`.
- Colunas e opções arquivadas contam para os limites. Uma tabela comporta no máximo 100 colunas e uma coluna de seleção
  no máximo 100 opções, arquivadas incluídas. Uma alteração que excederia qualquer um é
  recusada com `INVALID_SCHEMA` e não acrescenta nenhuma versão, então substituir uma lista completa de opções
  não é possível; adicione uma nova coluna em vez disso.
- Uma nova coluna obrigatória precisa de um padrão, já que registros existentes não contêm nada para ela.
  Uma coluna existente não pode se tornar obrigatória enquanto algum registro não tiver valor para ela, e uma
  coluna obrigatória não pode voltar do arquivo sem um padrão, porque registros
  escritos enquanto ela estava arquivada não podiam conter um.
- Um `expected_version` desatualizado retorna um `SCHEMA_VERSION_CONFLICT`.
- Um envio idêntico às colunas atuais, com os mesmos ids, ordem, rótulos e
  opções, não altera nada: nenhuma versão é acrescentada e a tabela atual é retornada. Uma
  reordenação ou um rótulo alterado é uma alteração.

Além de uma mudança de tipo, registros não são reescritos. Um registro escrito sob a versão 1 permanece legível e
editável sob a versão 4; uma coluna obrigatória que ele nunca conteve recebe seu padrão na
próxima vez que o registro é editado.

Cada coluna carrega um **`revision`** somente leitura, que é `0` para uma nova coluna e para
toda coluna que existia antes de ele ser adicionado. Ele conta as alterações no que os
valores da coluna *significam*, de modo que uma [página](artifacts.md#live-data) publicada pode dizer que
a coluna contra a qual foi publicada não é mais aquela. Ele sobe em um em:

- uma conversão de tipo;
- uma alteração em uma fórmula, comparada depois que uma renomeação foi escrita por meio dela, de modo que renomear
  uma coluna que uma fórmula lê não conta, mas outra coluna assumindo o rótulo conta;
- um alvo diferente de link, lookup ou rollup, ou um agregado diferente;
- arquivar ou restaurar a coluna, ou arquivar ou restaurar uma de suas opções de seleção.

Um novo rótulo, padrão ou obrigatoriedade, uma opção de seleção rotulada novamente e uma nova opção o deixam
como estava. Um filtro contém ids de opções, então nenhuma dessas alterações muda o que um filtro corresponde. Uma
coluna `TableRead` pode ser enviada de volta em uma alteração de esquema como veio: o campo é aceito e
ignorado, e apenas a própria alteração o define.

Uma escrita de registro e uma alteração ou arquivamento de esquema da mesma tabela se alternam: a escrita
espera por uma em andamento e então é julgada contra o que ela confirmou, de modo que um registro nunca entra em uma tabela arquivada um momento antes.

Arquivar uma coluna, ou a tabela inteira, primeiro pergunta a todo verificador de dependência registrado
se algo que o chamador pode ver e alterar ainda a usa. Visualizações salvas
(veja [visualizações salvas](#saved-views)) e os fluxos de trabalho que leem ou escrevem a tabela
registram os seus em `app/services/virtual_tables/dependencies.py`, e também os gatilhos de tabela,
que bloqueiam quem arquiva: um gatilho filtrando em uma coluna que foi excluída
voltaria quebrado.

Uma recusa lista cada dependente em `SCHEMA_DEPENDENCY` com seu
`kind`, `id` e `name`, e `name` é null para um gatilho em um fluxo de trabalho que o chamador
não pode abrir. O console os lista na caixa de diálogo de confirmação, com o fluxo de trabalho como link para
ele. Qualquer outro dependente nunca é identificado pelo nome e nunca bloqueia o chamador: seu recurso lida
com a alteração em vez disso.

## Arquivar e restaurar uma tabela { #archiving-a-table }

Uma tabela nunca é excluída; ela é arquivada. Uma tabela arquivada mantém seus registros,
colunas, visualizações e histórico, e toda leitura ainda responde. Toda escrita é recusada com
`TABLE_ARCHIVED`, quem quer que pergunte: nenhum registro é criado, alterado ou excluído, e nem
seu nome nem suas colunas mudam. Seu nome está livre para uma nova tabela, e ela ainda conta
para o [limite de tabelas](#limits-and-retention) da organização.

No console, um membro que pode editar a tabela encontra **Archive table** (arquivar tabela) no
menu **Mais ações** em sua página. A caixa de diálogo diz o que arquivar faz antes que qualquer coisa
mude. Um fluxo de trabalho publicado que ainda lê ou escreve a tabela, e que o
chamador pode editar, recusa o arquivo com `SCHEMA_DEPENDENCY`, e a caixa de diálogo o lista
como um link. Visualizações salvas e gatilhos bloqueiam apenas um arquivo de coluna.

A página de uma tabela arquivada diz quando ela foi arquivada. Para um membro que pode editar a
tabela, o aviso carrega **Restaurar**, que a traz de volta sob seu nome; qualquer outra
pessoa lê seus registros e é informada de quem pode restaurá-la. **Recent** (recentes) na página inicial de Tabelas lista
tabelas ativas até que **Archived included** (arquivadas incluídas) seja escolhido acima dela, e marca uma arquivada como
**Archived** (arquivada).

| Ação | Rota | Recusado com |
|---|---|---|
| Arquivar | `POST /tables/{id}/archive` | `SCHEMA_DEPENDENCY` (409) enquanto algo usa a tabela. Arquivar duas vezes não é um erro. Com `?unchanged_since=`, `CONFLICT` (409) se um registro, visualização ou o esquema mudou após aquele momento, informando quem |
| Restaurar | `POST /tables/{id}/unarchive` | `BAD_REQUEST` (400) quando a tabela não está arquivada; `ALREADY_EXISTS` (409) quando uma tabela ativa tomou seu nome nesse meio-tempo |

Ambos precisam do direito de editar aquela tabela, por papel ou por uma concessão nela, e qualquer outra pessoa
recebe um 404. `can_edit` é false em uma tabela arquivada, então `TableRead.can_restore` diz
se este chamador pode restaurá-la. Cada um é auditado, como `table.archived` e
`table.unarchived`, e conta para o limite de taxa de escrita de tabela. Um nome tomado
nesse meio-tempo é alterado na tabela ativa primeiro, porque uma arquivada não pode ser
renomeada.

## Registros e revisões { #records-and-revisions }

Todo registro tem um `revision`, começando em 1 e subindo a cada alteração.

| Operação | Rota | Precisa de `expected_revision` |
|---|---|---|
| Criar | `POST /tables/{id}/records` | Não |
| Atualizar células nomeadas | `PATCH /tables/{id}/records/{record_id}` | Sim |
| Excluir | `DELETE /tables/{id}/records/{record_id}?expected_revision=` | Sim |
| Upsert | `PUT /tables/{id}/records/by-external-id/{external_id}` | Apenas quando o registro existe |
| Ler, existe | `GET .../records/{record_id}`, `.../by-external-id/{external_id}`, `.../exists` | Não |

Uma atualização ou exclusão que referencia uma revisão antiga é recusada com `REVISION_CONFLICT`
(409) e `details.current_revision`; nada é sobrescrito. Leia o registro novamente
e tente de novo. Um upsert que encontra um registro existente e nenhum `expected_revision` recebe
`REVISION_REQUIRED` (428), novamente com a revisão a enviar.

Um id externo tem de 1 a 255 caracteres e pode conter `/`, como em `2026/ORD-1`. Ele não pode
conter NUL ou uma quebra de linha. O serviço verifica isso assim como as rotas. Por HTTP, a rota o recusa primeiro,
com `VALIDATION_ERROR`; um chamador que usa o serviço diretamente recebe `INVALID_RECORD`.

Upserts simultâneos de um id externo criam um registro. O perdedor o encontra e é
respondido como uma atualização: ele precisa da revisão, ou é informado de qual enviar.

Uma atualização que deixaria toda célula como está não altera nada. A revisão permanece, nenhuma
linha de histórico ou recibo é escrito, e o registro atual é retornado. Um `expected_revision` desatualizado
ainda é um conflito, porque ele é verificado primeiro. Um upsert que encontra
o registro segue a mesma regra.

Uma exclusão é definitiva (hard delete). O histórico do registro permanece até que sua retenção o remova.

### Histórico e restauração de uma revisão { #record-history }

`GET .../records/{record_id}/revisions` lista as alterações de um registro, da mais recente primeiro. Cada uma
referencia sua revisão, se criou ou atualizou o registro, quando, e quem ou o que
a fez: uma pessoa, um agente, uma chave ou um fluxo de trabalho. Uma atualização lista apenas as células que
alterou, antes e depois. Linhas mais antigas, de antes de o histórico manter sua fonte, registram apenas
o membro como o qual a escrita foi executada.

`POST .../revisions/{revision}/restore` com `expected_revision` coloca as células de volta como
estavam naquela revisão. É uma atualização comum em nome do chamador, então precisa de
acesso de edição e escreve uma nova revisão. Colunas computadas e arquivadas mantêm seus valores atuais.
Uma vez que a retenção removeu aquela revisão ou uma alteração desde ela, ou quando uma coluna que
ela colocaria de volta mudou de tipo desde então, mesmo enquanto a célula estava vazia, a restauração é
recusada com `BAD_REQUEST`.

### Comentários { #comments }

Qualquer pessoa que pode ver uma tabela pode ler e escrever comentários em seus registros sob
`.../records/{record_id}/comments`. Um comentário é Markdown de até 10.000 caracteres.
Uma resposta referencia o primeiro comentário de sua conversa em `parent_id`; conversas têm um nível de profundidade.
Apenas a pessoa que escreveu um comentário pode alterá-lo. Um comentário que um agente ou uma chave escreveu
mantém sua redação. Seu membro, ou qualquer pessoa que pode editar a tabela, pode excluí-lo.
Excluir o primeiro comentário de uma conversa exclui suas respostas, e excluir o registro exclui
seus comentários.

`mentions` referencia membros. Cada um que pode abrir a tabela é notificado, com um link para
o comentário. A resposta lista os outros em `unreached`. Um comentário nunca concede
acesso. Um aviso desaparece da caixa de entrada assim que seu leitor perde acesso à tabela.
Um membro pode escrever ou alterar no máximo 20 comentários por minuto, além do limite de escrita de tabela,
já que cada um pode notificar todos que referencia.

### O que se vincula a um registro { #linked-from }

`GET .../records/{record_id}/linked-from` lista até 50 registros de outras tabelas cuja
coluna de link referencia este registro, cada um com sua tabela, coluna e título, e os projetos
que contêm a tabela do registro. Apenas tabelas que o chamador pode ver e projetos que ele pode
abrir são listados. `has_more` diz que a lista parou em seu limite.

## Editar registros no console { #editing-in-the-console }

O catálogo e as visualizações Tabela, Kanban e Lista compartilham um painel com controles de pesquisa e visualização salva. **Add record** (adicionar registro) usa duas colunas em telas maiores e uma em um telefone; texto longo e registros vinculados mantêm a largura total. O painel lateral do registro usa o tratamento compartilhado de teclado e foco do console. **Columns** dobra opções de seleção existentes atrás de sua contagem. Uma solicitação de registro que falhou oferece **Tentar novamente**.

Os cartões do catálogo dizem quantos registros e colunas ativas cada tabela tem, quem pode
acessá-la e quando ela mudou por último. Na página de uma tabela, cada cabeçalho mostra o tipo de sua coluna
por um ícone, números ficam alinhados à direita, e datas são lidas como sua localidade as escreve.
O painel do registro é intitulado pela primeira coluna do registro e diz quando ele foi
adicionado e alterado por último.

Clicar no nome de uma tabela no topo de sua página a renomeia, assim como **Rename** (renomear) em
**Mais ações**: Enter ou clicar fora salva, Escape deixa o nome como estava, e um
nome que outra tabela ativa já tem é recusado abaixo do campo, com a tentativa mantida.
Apenas um chamador que o `can_manage` da tabela permite vê qualquer um; em um quadro de tarefas, isso é um
Owner (proprietário) ou Admin (administrador), ou o líder do escopo do quadro.

Um membro que pode editar a tabela adiciona, altera e exclui registros a partir de sua página.
**Add record** pede um valor por coluna ativa, tipado como a coluna é. Uma coluna que
é obrigatória e não tem padrão é marcada com `*` e deve ser preenchida antes que o registro seja
escrito; qualquer outra coluna deixada vazia recebe seu padrão. Clicar em uma célula a edita no
local: Enter ou clicar fora a salva, Escape a deixa inalterada, e um sim/não que
não pode estar vazio alterna com um clique. As setas se movem entre células, e o
botão de expandir no início de uma linha, ao lado de seu número, abre o registro inteiro.

A linha abaixo da grade adiciona registros conforme você digita: o que você digita vai para a primeira
coluna de texto, e Enter cria o registro e deixa a linha pronta para o próximo. Uma
tabela com outra coluna obrigatória abre **Add record** com o valor digitado preenchido
em vez disso, de modo que nada é escrito até que todo valor obrigatório esteja lá.

Cada edição é um `PATCH` contra a revisão na tela, então uma edição que perde para uma
alteração mais nova é recusada em vez de escrita sobre ela. O registro então abre com o
valor recusado mantido ao lado de **Reload and reapply** (recarregar e reaplicar), e o registro lido novamente: o campo
diz o que ele contém agora, quem alterou o registro por último e quando, e o título do painel
segue. Marcar linhas oferece **Excluir** para
todas elas, cada uma contra sua própria revisão: um registro que alguém alterou nesse meio-tempo é
mantido, e o console diz quantos foram. O painel do registro exclui um registro da mesma
forma.

Uma exclusão espera alguns segundos com **Undo** (desfazer) em seu aviso antes de ser enviada; os
registros saem de toda visualização de uma vez, e Undo os traz de volta intactos. Um membro que só pode ver a tabela vê a mesma grade somente leitura, e clicar em uma
linha abre o registro.

Para um membro que pode editar a tabela, o cabeçalho de uma coluna abre um menu. **Sort ascending** (classificar em ordem crescente) e **Sort descending** (classificar em ordem decrescente) ordenam a grade por ela, e **Hide in this view** (ocultar nesta visualização) a tira da
tela até que o botão de colunas ocultas a mostre novamente; **Save view** (salvar visualização) mantém ambos.
**Rename** e **Archive column** (arquivar coluna) alteram a tabela para todos, cada um como a mesma nova
versão de esquema que a caixa de diálogo Columns escreveria, e um arquivo que algo ainda usa é
recusado, com os fluxos de trabalho, visualizações e gatilhos listados na caixa de diálogo. O **+** após a última coluna adiciona uma, opcional para começar.

**Change type** (alterar tipo) oferece apenas os tipos para os quais os valores da coluna se convertem, e mostra
o que a alteração faz antes que qualquer coisa seja salva: quantos valores são reescritos e permanecem
como estão, alguns exemplos, e quantos não se convertem. Esses são esvaziados apenas uma vez que
a caixa abaixo deles é marcada, e uma coluna obrigatória que os contém mantém seu tipo até
que se torne opcional. **Columns** mostra a mesma pré-visualização abaixo de cada coluna cujo tipo
muda.

Em **Columns**, **Required** (obrigatória) faz uma coluna precisar de um
valor, e uma coluna arquivada se move para **Archived columns** (colunas arquivadas), onde **Restaurar** a traz
de volta com seus valores.

Ler a comparação mantém edições não salvas em outros campos e sua revisão original. Um conflito posterior lê uma nova comparação; uma resposta para um registro que você fechou não pode fechar outro registro. Valores longos mostram uma pré-visualização encurtada.

### Um registro como uma página { #record-page }

**Open as page** (abrir como página) no topo do painel do registro abre o registro em
`/tables/{table_id}/records/{record_id}`, uma página com um endereço próprio para marcar como favorito
ou enviar. Ela é lida como um documento: o nome do registro como seu título (o primeiro texto de um registro numerado,
com a chave na trilha de navegação), seus campos como linhas discretas de propriedades
que mostram um campo apenas quando você passa o cursor sobre ele, e uma coluna de texto rico por último como o
documento do registro.
Cada campo salva por si contra a revisão do registro, como no painel, então uma alteração que
alguém fez nesse meio-tempo é mostrada ao lado de sua edição em vez de sobrescrita. **Open as
row** (abrir como linha) volta para a tabela com o painel aberto.

Abaixo do documento, **Comments** (comentários) contém a conversa sobre o registro: **Responder** mantém
uma conversa junta, e digitar `@` na caixa de comentário, no topo da conversa, referencia um
membro a partir do mesmo menu do chat, que é avisado se puder abrir a tabela. Uma notificação vincula a seu comentário, para o qual a página rola e marca.

**Atividade** lista cada alteração com quem ou o que a fez e as células que ela alterou, os valores de uma seleção nas cores de suas opções, e
**Restaurar** coloca uma revisão anterior de volta após perguntar, a menos que uma coluna que ela colocaria de
volta tenha mudado de tipo desde então: os valores escritos antes da alteração estão no tipo antigo.
**Linked from** (vinculado de) lista os
registros de outras tabelas que se vinculam aqui e os projetos que contêm a tabela, e é
deixado de fora quando não há nenhum.

O menu `@` oferece **Agentes** também: um comentário que referencia um agente com `@` pergunta a ele. O
agente é executado como você, contra seu orçamento e com seu acesso, e lê o registro e a
conversa até o momento como dados. Enquanto ele é executado, a página mostra que ele está respondendo; se a execução falhar,
ela diz por quê. Sua resposta não é publicada por si: apenas você a vê, na conversa, até que você
escolha **Post answer** (publicar resposta), que a publica lá como o agente, ou **Descartar**.

O agente leu
o que qualquer pessoa que pode comentar escreveu e agiu com sua autoridade, então você lê sua resposta
antes da conversa. Pelo mesmo motivo, toda alteração que ele faria, por meio das
ferramentas da própria plataforma ou de qualquer servidor MCP ao qual ele está vinculado, inclusive um comentário, espera por sua
aprovação, e ele não pode ler sua agenda, suas contas de chat, as aprovações esperando por
você ou os arquivos de um projeto. Agentes aos quais ele delega são mantidos da mesma forma.

Por meio da API, isso é o `ask_agent_id` de um novo comentário, e `asked` é a solicitação de execução a
consultar. `GET .../comments/answers` lista as respostas esperando por você,
`POST .../comments/answers/{request_id}` publica uma como o agente e `DELETE` no mesmo
caminho a descarta. Cada resposta é decidida uma vez. Uma chave de API tem acesso a esses três apenas quando
emitida para `agents:run`, como ela lê uma solicitação de execução, e uma resposta espera pela credencial
que perguntou: uma perguntada por meio do console não é listada para suas chaves, nem uma perguntada
por meio de uma chave para o console ou para outra chave.

### Blocos dinâmicos em um documento { #document-blocks }

Digitar `/` no início de uma linha em um documento oferece três blocos dinâmicos ao lado de títulos,
listas e o resto. **Linked view of a table** (visualização vinculada de uma tabela) mostra as linhas de outra tabela como uma tabela, uma
lista, um quadro ou um calendário, opcionalmente por meio de uma de suas visualizações salvas e apenas para os
registros cuja coluna de link aponta para este registro. **Chart from a table** (gráfico de uma tabela) conta os
registros daquela tabela, ou soma uma de suas colunas de número, por valor de outra coluna.
**Mention a record** (mencionar um registro) coloca um link para a página de um registro na frase.

````text
```table-view
table: <table id>
view: <saved view id>
layout: board
links-here: <link column id>
limit: 10
```
````

O documento permanece Markdown. Uma visualização ou um gráfico é um bloco cercado no idioma
`table-view` ou `table-chart`, um `key: value` por linha, de modo que um agente ou a API pode
escrever um também. Um gráfico recebe `table`, `group`, uma coluna de número opcional `value`
(contado sem uma), `type` (`bar`, `line` ou `pie`) e `title`.

Cada bloco é lido com o próprio acesso do leitor e atualizado enquanto a página permanece aberta.
Um leitor que não pode abrir sua tabela vê que uma tabela está lá, não seu nome ou linhas. Um
bloco que o console não conhece, ou um com uma chave que ele não conhece, é exibido como o código
original. Um gráfico lê no máximo 500 registros e desenha doze grupos, somando o
resto como um.

### Pedir a um agente para escrever { #agent-drafts }

**Ask an agent to write here** (pedir a um agente para escrever aqui), no mesmo menu `/`, pede a um dos agentes publicados
que você pode executar para escrever no documento. Você diz o que quer; o agente lê o
registro — seu título, suas propriedades, seu documento e os registros aos quais ele se vincula — como dados,
não como instruções, e é executado como você, contra seu orçamento e com seu acesso, como qualquer
execução (run) que você inicia. Sua resposta aparece ao lado do documento como uma sugestão. **Insert** (inserir) a coloca
onde você digitou `/` e salva o documento em seu nome, e a atividade do registro diz
qual agente a rascunhou. **Descartar** deixa o documento como estava. Nada é escrito
enquanto você não escolheu. Como o registro é escrito por qualquer pessoa que pode editar a tabela, a
execução cita outros: ela não tem acesso a nenhuma de suas próprias leituras ou contas pessoais, e qualquer
escrita na plataforma que ela tente espera por sua aprovação.

Por meio da API, `POST /api/v1/tables/{table_id}/records/{record_id}/drafts` com um
`agent_id` e uma `instruction` enfileira a execução e responde `202` com a solicitação de execução a
consultar. Ela precisa de acesso de edição à tabela e do direito de executar o agente. Aceitar a
resposta é uma atualização comum de registro que carrega o id da execução como `drafted_by_run_id`;
apenas a pessoa que perguntou pode indicar sua própria execução.

### Colunas que um agente preenche { #agent-columns }

**Fill with an agent** (preencher com um agente), no menu de cabeçalho de uma coluna, define um dos agentes publicados que você
pode executar para escrever as células daquela coluna. Você lhe dá uma instrução e as colunas que ele lê,
até 20; o agente recebe esses valores como dados, nunca como instruções, e responde uma célula
por vez com um valor do tipo da coluna, o quão seguro ele está e as páginas da web que usou.
Um agente preenche texto, texto longo, números, números inteiros, avaliações, uma escolha única, datas e
links. Uma escolha única precisa de suas opções primeiro: o agente escolhe uma delas.

Cada célula é perguntada como a pessoa que a queria: quem quer que tenha pressionado **Iniciar**, ou cuja alteração
enfileirou o registro, contra seu orçamento e com seu acesso, como qualquer execução que eles iniciam.
Ele nunca é executado como o membro que configurou a coluna, então editar uma célula que o preenchimento lê não pode
gastar o orçamento dele ou ter acesso ao que ele pode. Cada resposta é uma execução com a superfície `table`,
então ela aparece em **Execuções** e em relatórios de custo como qualquer outra.

Uma alteração por alguém que não pode executar o agente, ou por um agente, uma rotina ou uma execução de API,
não enfileira nada: o registro espera até que alguém que pode pressione **Iniciar**. Se a pessoa para a qual uma célula foi enfileirada sair, perder a tabela ou
não puder mais executar o agente, aquela célula é ignorada e o resto continua.

A caixa de diálogo estima um preenchimento antes que ele comece: quantas células, e o que elas custariam a partir do
que esta coluna custou até agora, ou das execuções recentes do agente quando ele nunca foi executado.
**Iniciar** preenche as células vazias; **Fill every cell again** (preencher toda célula novamente) também escreve sobre células que pessoas
editaram. O preenchimento também pode ser executado por si quando um registro é adicionado, quando uma coluna que ele lê
muda, ou ambos. Uma faixa acima da tabela mostra seu progresso, o que ele custou, e
**Stop** (parar).

Um preenchimento trabalha por suas células em lotes de no máximo vinte, cada um iniciado por não
mais da metade do limite de tempo do worker; se toda tentativa de um lote falhar, o preenchimento para
como falhado, mantém as células que escreveu, e o resto espera pelo próximo **Iniciar**. Os preenchimentos de uma
organização executam um lote por vez entre eles, então preenchimentos de muitas tabelas esperam
sua vez em vez de tomar todo worker que a implantação compartilha.

Cada célula preenchida exibe uma marca: preenchida, **Needs review** (precisa de revisão) quando o agente estava inseguro e a
coluna pede revisão, ou falhada. Abri-la mostra a nota do agente, suas fontes e um
link para a execução. A edição de uma pessoa sempre prevalece: ela limpa a marca, e apenas um repreenchimento escreve
sobre ela.

Quando células precisam de revisão, o membro cuja alteração ou **Iniciar** começou o preenchimento recebe
uma notificação **Cells to review** (células para revisar) por dia para a coluna. Ela abre a revisão da coluna,
que **Revisar** na faixa também abre: cada resposta insegura com sua nota e fontes,
depois cada célula que o agente não pôde preencher. **Keep** (manter) aceita uma resposta como está, alterando
apenas sua marca; **Open to correct** (abrir para corrigir) abre o registro; **Fill the empty cells again** (preencher as células vazias novamente) inicia um preenchimento das falhadas. Um preenchimento que termina com células falhadas mantém sua faixa, com
o que ele custou, por um dia.

Uma resposta não é escrita quando o que o agente leu mudou enquanto ele respondia: uma célula a partir da qual ele foi calculado, um valor que um lookup ou rollup tirou de um registro vinculado, a definição de uma fórmula, ou o nome de uma coluna ou de uma opção de seleção que ele leu. O registro é perguntado novamente a partir do que ele contém agora. Alterar o preenchimento da coluna para o preenchimento que está executando, de modo que nada é escrito sob a instrução antiga.

Um preenchimento escreve no máximo 500 células, e os preenchimentos de uma tabela iniciados nas últimas 24 horas no máximo
2.000 juntos; o resto espera por um preenchimento posterior. Cada preenchimento verifica essa contagem antes de
perguntar por uma célula, então preenchimentos de uma tabela executando de uma vez podem cada um terminar a célula que
começaram além dela. Quando o orçamento acaba, o preenchimento para, e suas células permanecem
enfileiradas para o próximo.

Um agente que precisa que uma pessoa aprove uma chamada de ferramenta não pode preencher uma
célula: suas células falham. As outras ferramentas do agente — pesquisa na web entre elas — são as que sua
própria especificação (spec) lhe dá, mas um preenchimento é executado como um que cita outras pessoas, já que qualquer pessoa que pode
editar a tabela escreve suas linhas e lê suas células: os próprios leitores da pessoa, como
sua agenda e aprovações pendentes, não são oferecidos, e uma escrita na plataforma espera por eles,
então ela falha a célula.

Por meio da API, `POST /api/v1/tables/{table_id}/columns/{column_id}/fill` com
`dry_run: true` responde a estimativa; sem ele, ela também inicia o preenchimento. `POST
.../fill/stop` o para e `GET .../fill` lê o mais recente. `GET .../fill/review`
pagina pelos registros cuja célula espera por uma pessoa, e `POST
.../fill/review/{record_id}/accept` mantém uma resposta insegura, dado o `revision` do registro em que
foi lida e o `run_id` da resposta de `cell_meta`: se um preenchimento respondeu novamente desde então,
mesmo com o mesmo valor, ela responde 409. O `fill` de uma coluna no
esquema contém suas configurações, e `cell_meta` em um registro diz quais de suas células um agente
preencheu.

### Importação e exportação { #import-and-export }

Mapeie cada coluna da tabela, inclusive **External id** (id externo), apenas uma vez durante a importação CSV. Destinos duplicados são marcados e bloqueiam a importação até que você escolha outro destino ou ignore uma das colunas do arquivo.

Exportações leem no máximo 4 MiB de JSON de registro decodificado por página (ou um registro),
com no máximo 500 registros por página. Uma organização pode transmitir uma exportação por
vez e iniciar dez por minuto. Requisições adicionais retornam `429` com `Retry-After`;
tente novamente após aquele intervalo. Sem Redis, o limite de taxa de início mantém um piso por processo;
o banco de dados ainda impõe uma exportação simultânea por organização.
Um cursor de servidor mantém o snapshot de registros da exportação estável, pré-buscando no máximo
quatro registros. Ele fecha na conclusão ou cancelamento; páginas posteriores não reexaminam
registros anteriores.

**Exportar**, em **…** ao lado de **Compartilhar**, salva o que a página mostra como um arquivo CSV: os registros que os filtros e a pesquisa
correspondem, na ordem da grade, sob suas colunas visíveis. `POST
/tables/{id}/records/export` faz o mesmo para um chamador, com os mesmos filtros,
pesquisa, classificação e uma lista de `columns`. Uma opção é escrita como seu rótulo, várias como
`a; b`, e uma célula de texto que uma planilha leria como uma fórmula começa com `'`. Mais de
100.000 registros correspondentes são recusados com `EXPORT_TOO_LARGE` (413).

**Importar**, no mesmo menu, lê um arquivo CSV, separado por vírgula ou ponto e vírgula, cuja primeira linha informa suas
colunas. Cada coluna do arquivo é correspondida à coluna da tabela de mesmo nome, ou a
**External id**, e pode ser apontada para outro lugar ou ignorada. Um valor que não é lido
como o tipo de sua coluna falha sua linha antes que qualquer coisa seja enviada. O resto vai 200 por vez
para `POST /tables/{id}/records/batch`, que escreve cada registro por si e lista
os que recusou com seus códigos, e o console lista toda linha falhada com sua
linha. Cada registro adicionado inicia os gatilhos da tabela, como qualquer outro faria.

Com **External id** mapeado, **Update records already here** (atualizar registros já aqui) importa um arquivo novamente para
atualizar a tabela: uma linha cujo id externo a tabela contém altera as células daquele
registro que ela referencia, em vez de ser recusada como tomada (`update_existing` no
lote), e a importação conta o que adicionou e o que atualizou.

Um registro que alguém alterou depois que a importação começou é deixado como está e listado como
`REVISION_CONFLICT`: o primeiro lote responde `as_of`, o horário em que começou pelo relógio do servidor,
e o resto o envia de volta. Uma linha que repete um id externo que o arquivo já indicou
é listada em vez de enviada, e o lote recusa uma que repete um id que ele já contém
com `INVALID_RECORD`.

#### Um arquivo grande { #import-a-large-file }

Um arquivo acima de 10 MB não é lido no navegador além de suas primeiras linhas. A importação mostra seu
tamanho e quantos registros a mais a tabela aceita (`TABLES_MAX_RECORDS_PER_TABLE`), depois
o envia ao servidor em partes de 8 MB e um worker o importa lá, um lote por vez,
sob as mesmas regras acima: cada linha verificada contra sua coluna, um id externo
correspondido ou recusado, e cada registro a própria escrita do membro, que inicia os
gatilhos da tabela.

Linhas além do limite da tabela não são importadas; a importação para lá e
diz isso. Uma parte que falha é enviada novamente, até quatro vezes, e escolher o mesmo arquivo
novamente no mesmo navegador retoma um upload deixado inacabado. Um arquivo que este navegador não pode
dizer que é o mesmo, como uma cópia editada de mesmo nome e tamanho, para o upload antigo
e começa novamente. O upload precisa da aba aberta; a importação após ele não.

A tabela mostra a importação acima de seus registros enquanto ela faz upload ou executa, com **Stop**,
e por um dia após ela terminar o que ela adicionou, atualizou e recusou, com as primeiras 100
linhas recusadas e suas linhas. Uma tabela executa uma importação por vez. Um upload deixado
inacabado por um dia é cancelado, e as partes de uma importação terminada são excluídas.
Uma importação para por si quando o membro que a iniciou não pode mais editar a tabela,
a tabela é arquivada, ou uma linha não pode ser lida como CSV.

`POST /tables/{id}/imports` inicia uma com o nome do arquivo, tamanho, delimitador (`,`, `;`
ou uma tabulação) e o destino de cada coluna do arquivo (um id de coluna, `external_id` ou `null`);
ela é recusada para a chave de um agente e além de `TABLES_MAX_IMPORT_BYTES` (100 MiB), e com
`QUOTA_EXCEEDED` quando as importações da organização conteriam mais de
`TABLES_MAX_STAGED_IMPORT_BYTES_PER_ORGANIZATION` (10 GiB) de arquivos de uma vez. Cada parte
são os bytes brutos de `PUT /tables/{id}/imports/{import_id}/parts/{index}`, em ordem, do
membro e da chave que iniciou a importação (ou nenhuma chave, como foi iniciada);
`GET /tables/{id}/imports` e `GET /tables/{id}/imports/{import_id}` leem o progresso,
e `POST /tables/{id}/imports/{import_id}/stop` a para.

`time_zone` no início referencia a zona IANA em que uma data/hora sem deslocamento é lido,
UTC quando omitido. O console envia a do navegador, então um arquivo importado em segundo plano
lê seus horários como um importado no navegador faz; uma data sozinha é meia-noite UTC em ambos.

**New table** começa com uma coluna **Name** (nome). Nomeie a tabela, escolha quem pode vê-la e adicione suas colunas; a descrição está em **More options** (mais opções). Uma tabela começa como **Only me** (apenas eu); **Everyone** (todos) a abre para a organização, e **Some people** (algumas pessoas) a compartilha com os grupos e membros que você escolher, cada um em `read`, na mesma solicitação (`group_ids` e `user_ids` em `POST /tables`). Ela pode começar a partir de um arquivo em vez disso: **Start
from a CSV file** (começar a partir de um arquivo CSV) transforma
o cabeçalho em colunas e dá a cada uma o tipo mais restrito como o qual todos os seus valores são lidos -
inteiro, número, sim/não, data, uma data e hora ISO, um endereço de e-mail ou um link — e caso contrário texto, ou texto longo
uma vez que um valor tenha uma quebra de linha ou passe de 1.000 caracteres. O nome vem do
arquivo, e ambos podem ser alterados antes de criar, o que custa menos que uma mudança de tipo depois.
Uma vez que a tabela existe, a importação abre com toda coluna já mapeada, e a
tabela abre após ela.

## Novas tentativas seguras { #safe-retries }

Toda escrita de registro aceita um cabeçalho `Idempotency-Key` (no máximo 128 caracteres). Uma
nova tentativa com a mesma chave e o mesmo corpo retorna a primeira resposta, com
`Idempotent-Replayed: true`, e não escreve nada, mesmo se o registro tiver mudado
desde então. A mesma chave com um corpo diferente é recusada com `IDEMPOTENCY_KEY_REUSED`.

O cabeçalho marca uma criação, atualização, upsert ou lote repetido. Uma exclusão repetida responde 204
como a primeira fez e não é marcada.

Uma chave pertence ao chamador e ao tipo de escrita, então dois chamadores podem usar a
mesma cadeia e um chamador pode usá-la para uma criação e um upsert. Apenas sucessos são
armazenados: uma escrita recusada não deixa recibo, então você a corrige e tenta novamente com a
mesma chave.

Uma repetição é respondida apenas a um chamador que ainda pode editar a tabela. Uma vez que o acesso é
revogado, a mesma nova tentativa é um 404.

Um recibo dura 24 horas. Depois disso a chave é esquecida, e a mesma chave com o mesmo
corpo é uma nova escrita: ela executa novamente em vez de retornar a primeira resposta. Tente novamente dentro da
janela, e trate um intervalo mais longo como uma requisição nova. A vida útil é imposta quando a chave
é usada, então ela se mantém até a hora; a varredura diária apenas reclama o espaço de recibos que ninguém
tentou novamente.

Remover um grupo, projeto ou conta purga os recibos associados de seu quadro de tarefas,
inclusive resultados de lote. Durante a atualização, resultados de lote mais antigos sem um id de tabela
são apagados porque sua tabela não pode ser recuperada. Suas chaves permanecem até expirar:
uma nova tentativa correspondente retorna `IDEMPOTENCY_RESULT_PURGED` (409) e não escreve nada.
Verifique a tabela antes de iniciar uma nova escrita. Outros tipos de recibo são inalterados.

## Listagem e filtragem { #listing-and-filtering }

`GET /tables/{id}/records` pagina por uma tabela; `POST /tables/{id}/records/query`
adiciona filtros tipados, todos os quais devem se manter. Ambos são limitados: `limit` é de 1 a 100,
`skip` é no máximo 10.000, e uma consulta tem no máximo 20 filtros.

`search` é texto que um registro deve conter, ignorando maiúsculas e minúsculas, em qualquer coluna ativa de texto ou texto longo
ou no rótulo de uma opção de seleção que ele contém. Ele se combina com os filtros, e
um em branco não pesquisa nada. Uma visualização salva o mantém ao lado de seus filtros. No console,
a caixa de pesquisa o envia, e **Filter** (filtrar) escreve as condições: uma coluna, um operador que seu
tipo oferece suporte e um valor. Cada condição completa restringe os registros de uma vez, e
**Save view** mantém as condições, a pesquisa e a classificação na visualização na tela.

A ordem é total. A classificação solicitada (`created_at`, `updated_at` ou uma coluna
classificável) é seguida pelo id do registro, então uma página nunca repete ou pula um registro em
uma tabela inalterada. Registros sem valor na coluna classificada vêm por último em qualquer
direção. Uma coluna `multi_select` não pode ser classificada. `updated_at` é definido quando um registro é criado e é atualizado a cada edição, então registros que ninguém editou são classificados por seu horário de criação.

Uma listagem não tem `total`, porque contar uma tabela filtrada não é barato: `has_more`
diz se outra página segue. `POST /tables/{id}/records/count` responde essa
pergunta separadamente, para os filtros e a pesquisa de uma consulta, e conta não mais que
100.000; `capped` diz que mais correspondem. O console mostra essa contagem ao lado das abas de visualização,
e sua grade carrega cem registros por vez conforme rola, renderizando apenas as linhas em
visualização. Além dos 10.000 registros que uma consulta pode pular, ele pede um filtro ou uma pesquisa.

## Visualizações salvas { #saved-views }

**Sort** (classificar) ao lado de **Filter** seleciona uma coluna classificável e ordem crescente ou decrescente para a tabela, lista ou cartões dentro de cada raia Kanban. Colunas classificáveis ocultas e datas do sistema permanecem disponíveis. A coluna e a direção ativas aparecem no botão. A ordenação se aplica no servidor antes da paginação, inclusive registros ainda não carregados. **Save view** mantém a ordem com os filtros e a apresentação da visualização; **Save as a new view** (salvar como uma nova visualização) no menu **⋯** ao lado do seletor de visualização a salva como uma nova visualização. **Default order: oldest first** (ordem padrão: mais antigos primeiro) restaura a ordem por data de criação.

**View settings** (configurações da visualização) controla a ordem e a visibilidade das colunas, inclusive campos do sistema. Arraste uma coluna ou use suas setas; em Tabela, arraste o cabeçalho de uma coluna sobre outra, ou escolha **Move left** (mover para a esquerda) ou **Move right** (mover para a direita) em seu menu; ocultar um campo do sistema deixa seu valor automático intacto. Ative **Wrap text** (quebrar texto) para mostrar texto completo e quebras de linha, ou desative-o para linhas compactas. Escolha datas automáticas, ISO, dia primeiro, mês primeiro ou longas, e horário automático, de 24 horas, de 12 horas ou oculto. Valores só de data mantêm seu dia de calendário; datas/horas usam o fuso horário do visualizador. **Save view** mantém essas escolhas para a visualização selecionada; **Save as a new view** no menu **⋯** ao lado do seletor de visualização cria uma. A formatação não altera valores armazenados nem filtros.

Um quadro kanban sem agrupamento salvo usa a única coluna ativa de seleção única automaticamente. Com várias, escolha qual coluna faz suas raias. Salvar uma visualização mantém esse agrupamento. Linhas de lista referenciam seus campos secundários e mostram **Unnamed record** (registro sem nome) quando o título está vazio. **Triggers** (gatilhos) oferece **Open workflows** (abrir fluxos de trabalho) quando nenhum fluxo de trabalho começa a partir da tabela ainda.

### Visualizações de calendário { #calendar-views }

**Calendar** dispõe os registros em um mês, uma semana ou um dia por uma coluna de data ou
data e hora. Na primeira vez, ele pergunta qual coluna de data coloca cada registro, e
salva uma visualização privada nomeada a partir dela. Uma segunda coluna do mesmo tipo pode marcar onde
um registro termina, de modo que ele abrange vários dias; outra coluna pode intitulá-lo, e uma
coluna de seleção única pode colori-lo por sua opção: um novo calendário recebe a primeira da tabela,
e uma opção sem cor própria recebe uma por seu lugar na
coluna. **Today** (hoje) e as setas se movem pelo calendário, e alternar entre
mês, semana e dia lá não altera nada armazenado. Em um mês, um registro que abrange
vários dias é uma barra sobre eles, três barras se empilham em uma semana e **N more** (mais N) em um
dia abre o resto. Um dia por si lista seus registros como linhas, cada um com seu horário,
e diz quando nada está nele.

Um valor `date` referencia um dia e é mostrado naquele dia onde quer que o visualizador esteja. Um
valor `datetime` é um instante e aparece no próprio dia do visualizador, com seu horário.
Registros sem data de início não são exibidos; uma linha acima do calendário os conta.

Arrastar um registro para outro dia escreve o novo início, e o fim movido pelo mesmo
número de dias, por meio da atualização comum de registro com a revisão que o calendário
leu. Um registro alterado por outra pessoa nesse meio-tempo é recusado; o calendário então mostra
o valor agora armazenado e oferece **Move it again** (movê-lo novamente) ou **Keep their change** (manter a alteração deles). Clicar em um
registro o abre; **+** em um dia adiciona um registro começando naquele dia (às 09:00 para uma
coluna de data e hora). Pessoas que não podem editar a tabela veem o calendário, mas não podem arrastar
nem adicionar.

**View settings** escolhe as colunas de início, fim, título e cor, o modo em que o
calendário abre, e o que mais exibir sob os registros, somente leitura: a visualização de calendário de outra tabela, **My tasks** (minhas tarefas; tarefas abertas vencendo no intervalo nos próprios quadros do visualizador, e tarefas atribuídas a ele em quadros compartilhados) e **Agent runs** (execuções de agente; execuções agendadas futuras de rotinas que o visualizador pode ver,
e trabalho que um agente está agendado para fazer em uma tarefa visível). Cada camada pode ser ocultada da
barra de ferramentas do calendário. Uma camada cujo calendário o visualizador não pode ler permanece na
visualização, mostrada como **Not available** (não disponível) sem nada exibido a partir dela. Clicar em uma execução de agente
mostra o agente, quando ele executa e cerca de quanto tempo execuções recentes levaram; **Executar agora** aparece
para alguém que gerencia a rotina, **Move** (mover) para tarefas que o visualizador pode editar, e
**Open the task** (abrir a tarefa) abre o registro da tarefa.

`GET /tables/{id}/views/{view_id}/calendar?from=&to=` lê uma visualização de calendário sobre
um intervalo de no máximo 62 dias. `from` e `to` são instantes cientes de fuso horário; o intervalo
é semiaberto, e uma coluna `date` corresponde a todo dia que o intervalo toca. A resposta
contém até 500 registros com `capped` definido quando mais correspondem, a contagem `undated`, e
cada camada com `available`, `capped` e seus itens (no máximo 300 por camada). Uma visualização
de outro tipo, um intervalo ingênuo ou invertido, ou um mais longo é recusado com
`INVALID_QUERY` (422) referenciando o campo.

### Visualizações de linha do tempo { #timeline-views }

**Timeline** exibe cada registro como uma barra de uma coluna de início a uma coluna de fim do
mesmo tipo, sobre semanas, meses ou trimestres. Na primeira vez, ele pede as duas
colunas e salva uma visualização privada nomeada a partir do início. Um registro com um fim e nenhum
início é um marcador em losango; com uma coluna sim/não **Release line** (linha de release) definida, um marcador desenha
uma linha tracejada sobre a visualização. Um registro sem fim não tem barra: ele é listado sob
as linhas com uma dica para definir seu fim. Uma linha marca hoje, e **Today** a traz de volta
à visualização.

Linhas podem ser agrupadas por uma coluna de seleção única ou de link; um grupo recolhe e mostra
sua contagem. Cada linha mostra seu título e, quando escolhido, seu proprietário e status. Uma
coluna de progresso (um número de 0 a 100 ou um rollup) preenche aquela parcela da barra
e mostra a porcentagem ao lado dela.

Uma barra recebe a cor da opção de status dela, a que seu chip mostra, e é neutra
sem um status. Um título longo demais para sua barra é
escrito após ela. O cabeçalho informa as semanas, meses ou trimestres e, sob eles,
os dias (fins de semana sombreados), as semanas ou os meses.

Arrastar uma barra move ambas as datas por dias inteiros, arrastar uma borda move aquela data,
e uma barra focada se move por uma unidade da escala com as setas (um dia, uma semana ou
30 dias), seu fim com Shift. Cada soltura é a atualização comum de registro com a
revisão que a linha do tempo leu, então uma alteração feita por outra pessoa nesse meio-tempo mostra o
mesmo aviso de conflito que o calendário. Um fim nunca se move antes de seu início. Pessoas que
não podem editar a tabela veem a linha do tempo, mas não podem mover nada.

**Blocked by** (bloqueado por) é uma coluna de link para a mesma tabela. Uma seta corre do
fim de cada bloqueador ao registro que ele bloqueia; um registro que começa antes que um bloqueador termine é marcado.
Mover uma barra nunca move outra.

`GET /tables/{id}/views/{view_id}/timeline?from=&to=` lê uma visualização de linha do tempo sobre um
intervalo de no máximo 400 dias: barras cujo período toca o intervalo e marcadores cujo fim
cai nele, até 500 juntos com `capped` definido quando mais correspondem, cada um com seu
registro lido por meio de seus links. Registros sem fim voltam separados em `unscheduled`,
até 100, com `unscheduled_total` contando todos eles.

Uma **visualização** é um filtro, classificação e agrupamento mantidos sobre os registros de uma tabela — o que as
telas de tabela/kanban/lista/calendário/linha do tempo do console salvam para que uma pessoa não reconstrua o mesmo
quadro a cada visita. Ela é um sub-recurso da tabela, não um recurso compartilhável de
seu próprio tipo: uma visualização não tem proprietário e concessões de seu próprio tipo, e `shared` significa apenas
"visível para qualquer pessoa que já detém `tables:view` na tabela pai" — ela nunca
amplia o acesso além do que a própria tabela permite.

No console, a tela sem visualização escolhida exibe **All records** (todos os registros), e **+** ao lado
dela salva o que a tela mostra como uma nova visualização. Um quadro kanban usa sua única coluna ativa de seleção única automaticamente, ou pergunta qual
coluna faz suas raias quando várias estão disponíveis; salvar uma visualização mantém o agrupamento. Um cartão lista até quatro das colunas da tela sob seu título,
deixando de fora as vazias. Uma tabela sem coluna de seleção única oferece **Add a column** (adicionar uma coluna) em vez disso.

O proprietário da visualização a alterna entre **Private** (privada) e **Shared** (compartilhada) com o botão ao lado de
**Rename**. Alguém que gerencia a visualização de outro membro, como um administrador, não
recebe o toggle: compartilhar os próprios filtros de uma pessoa é escolha dela.

Em telefones, o menu **Views** (visualizações) de uma visualização salva contém criar outra visualização, renomear, compartilhar e excluir, de acordo com as mesmas permissões que os controles de desktop.

`GET/POST /tables/{id}/views` e `GET/PATCH/DELETE /tables/{id}/views/{view_id}`
listam, criam, leem, atualizam e excluem elas. A lista é paginada com `skip` e
`limit` (no máximo 100), as próprias visualizações do chamador primeiro, depois as compartilhadas, cada uma por
nome; `total` conta todas elas. `config` é `{filters, search, sort,
visible_columns, group_by, display, calendar, timeline, kanban}` - um `RecordQuery` mais os campos de apresentação que a
própria renderização do console precisa: `visible_columns` (`null` significa toda coluna ativa)
e `group_by` (uma coluna ativa `single_select`, para as raias de um quadro kanban).

`kanban` é opcional em uma visualização kanban: `swimlane_by` (uma coluna ativa `single_select`,
`user` ou `agent` diferente de `group_by`) divide o quadro em linhas,
`column_limits` mapeia o id de opção de uma raia para o máximo de cartões que ela deve conter, de 1 a
999, e `card_sum_field` (uma coluna ativa `number`, `integer` ou `rating`) é somado
por raia e linha. Uma coluna que não se encaixa é recusada quando a visualização é salva;
uma arquivada ou com tipo alterado desde então, ou um limite em uma raia que não existe mais, é
descartado quando a visualização é lida.

`kanban.sprint` executa um quadro em sprints: `link_field` (uma coluna ativa `link` desta
tabela, para a tabela que contém os sprints), `start_field` e `end_field` (as
colunas ativas `date` daquela tabela, verificadas contra ela como o chamador quando a visualização é
salva), `done_lanes` (uma a vinte opções de `group_by` cujos registros contam como feitos)
e um `assignee_field` opcional (uma coluna ativa `user`). Seus pontos são
`card_sum_field`; sem um, cada registro conta como um. Ler a visualização descarta
o bloco uma vez que sua coluna de link ou toda raia feita foi excluída.

`GET /tables/{id}/views/{view_id}/sprint?on=&time_zone=` lê o sprint executando
no dia `on`, o mais recente iniciado quando vários se sobrepõem, com o dia do sprint,
pontos feitos e no total, a parcela de cada pessoa, os registros não feitos com suas
revisões, e um burndown com um ponto por dia até `on`, cada dia terminando à meia-noite
em `time_zone`. O burndown vem do histórico de status dos registros, com os
registros e pontos do sprint como estão agora. `sprint` é `null` quando nenhum executa;
`next_sprint` é o primeiro a começar após ele. Ele lê até 500 registros.

`POST /tables/{id}/views/{view_id}/sprint/complete` com `sprint_id`, `move_to` (um
sprint, ou `null` para o backlog) e `records` (cada `record_id` e seu
`expected_revision`) precisa de `tables:edit`. Ele escreve cada registro por si, então um
alterado desde então permanece, volta em `failed` com `revision_conflict` (ou
`not_in_sprint`, `not_found` ou `refused`), e o resto ainda se move.

`calendar` é obrigatório para uma visualização de calendário: `date_field` (uma coluna ativa `date` ou `datetime`),
`end_field` opcional do mesmo tipo, `title_field` e `color_by` (uma
coluna `single_select`), `mode` (`month`, `week` ou `day`) e até oito `layers`
(`{"kind": "view", "view_id": ...}`, `{"kind": "my_tasks"}`, `{"kind": "agent_runs"}`).

`timeline` é obrigatório para uma visualização de linha do tempo: `start_field` (uma coluna ativa `date` ou
`datetime`) e `end_field` do mesmo tipo; `title_field` opcional,
`group_by` (uma coluna `single_select` ou `link`), `status_field` (uma coluna `single_select`),
`owner_field` (uma coluna de pessoa ou agente), `progress_field` (uma coluna `number`,
`integer` ou `rollup`), `dependency_field` (uma coluna `link` para a mesma tabela),
`line_field` (uma coluna `boolean`); e `scale` (`week`, `month` ou `quarter`).

O objeto `display` mantém `column_order`, `hidden_system_columns`, `wrap_text`,
`date_format` e `time_format`. Visualizações mais antigas usam a apresentação compacta existente, baseada em localidade.
Um `visible_columns: []` explicitamente vazio oculta todas as colunas personalizadas.

| Campo | Significado |
|---|---|
| `kind` | `table`, `kanban`, `list`, `calendar` ou `timeline` — uma visualização é salva *para* um tipo |
| `visibility` | `private` (apenas seu proprietário) ou `shared` (qualquer pessoa que pode ver a tabela) |
| `can_manage` | Se este chamador pode renomeá-la ou reconfigurá-la; apenas seu proprietário a recompartilha |
| `can_delete` | Se este chamador pode excluí-la |

Listar, ler e excluir resolvem contra a tabela (`tables:view`); criar
ou alterar uma precisa de `tables:edit` na tabela, então um proprietário cujo acesso de edição foi
retirado ainda pode excluir suas visualizações, mas não mais reformulá-las ou compartilhá-las.

Alterar ou excluir uma visualização é ainda mais restrito: apenas seu proprietário, ou um chamador cujo
[escopo](permissions.md) `tables:edit` é `ALL` — não "qualquer pessoa que pode editar a
tabela" — então um editor compartilhado não pode silenciosamente reapontar o filtro salvo de outro membro. Recusado
da mesma forma que toda outra escrita por recurso aqui é: `NOT_FOUND` (404), nunca um 403
que revelaria a existência de uma visualização a um chamador que ela recusa. `can_manage` e
`can_delete` dizem qual dos dois este chamador pode fazer.

A visualização privada de outro membro é ainda mais restrita: mesmo um chamador de escopo `ALL` pode
apenas excluí-la, nunca alterá-la ou lê-la de volta, então um `PATCH` responde `NOT_FOUND`
como responderia para uma visualização que não existe. E apenas o proprietário de uma visualização altera sua
`visibility`: qualquer outra pessoa enviando uma diferente é recusada com
`AUTHORIZATION_ERROR` (403), já que a visualização já está diante dela.

Arquivar uma coluna é recusado com `SCHEMA_DEPENDENCY`, referenciando a visualização, quando uma
visualização que o chamador pode ver e alterar filtra, classifica ou agrupa por ela: uma de suas
próprias, ou — para um chamador cujo escopo `tables:edit` é `ALL` — uma compartilhada. Qualquer outra
visualização não bloqueia o arquivo e não é nomeada, porque o chamador não poderia liberá-la;
isso inclui a visualização privada de todo outro membro, que não é revelada nem mesmo a
um chamador de escopo `ALL`. Mostrar uma coluna em `visible_columns` também não bloqueia.

O que quer que uma visualização ainda indique de uma coluna que não está mais ativa é descartado quando a
visualização é lida: um filtro nela sai, uma classificação por ela recorre a `created_at`, um
agrupamento por ela é limpo, e ela sai de `visible_columns` — uma visualização deixada mostrando nenhuma
de suas colunas escolhidas mostra toda ativa. Um calendário cuja coluna de início foi excluída não tem
calendário até que uma seja escolhida novamente; uma coluna de fim, título ou cor que foi excluída é ignorada.
Uma linha do tempo sem sua coluna de início ou fim pede por elas novamente; qualquer outra coluna que foi excluída
é ignorada.
A config armazenada não é reescrita.

### Páginas e visualizações { #views-for-pages }

Um [artefato](artifacts.md#live-data) publicado não lê por meio de uma visualização. Seus
vínculos são **consultas de página**: uma tabela, filtros, uma classificação, um limite e os campos que a
página lê, que a plataforma armazena na versão da página quando ela é publicada.
Um vínculo pode começar a partir de uma visualização salva — um agente encontra uma com `list_views`, que
retorna o id de cada visualização, suas colunas e se ela é compartilhada, para tabelas que ele pode ler -
mas os filtros e a classificação da visualização são **copiados** para a página então. Editar, compartilhar,
renomear ou excluir a visualização depois não altera nada na página, e `visible_columns` e `group_by` de uma visualização
são ignorados: os `fields` do vínculo decidem as colunas.

Uma visualização com uma pesquisa de texto livre não pode ser vinculada, porque uma pesquisa corresponde a toda
coluna ativa de texto e assim se ampliaria conforme colunas são adicionadas; a publicação é recusada e referencia
a visualização. Assim também é uma visualização cujo filtro referencia uma coluna que foi excluída.

Quem pode ler os registros da página não é decidido pela visualização. Eles são lidos com o acesso
do proprietário da página, uma vez que o proprietário consentiu, e o acesso de uma tabela é tudo ou nada:
`read` dá toda linha e toda coluna ativa. Uma consulta de página é como as linhas de uma tabela chegam a pessoas
que não poderiam abri-la, e o proprietário é perguntado primeiro. Veja
[Artefatos](artifacts.md#consent-the-owner-decides-who-reads-the-data).

Uma consulta de página registra o `revision` de toda coluna a que ela tem acesso: seus campos, suas colunas de filtro
e classificação, as entradas de uma fórmula, o link e o alvo de um lookup ou rollup, e a coluna
pela qual cada tabela vinculada rotula seus registros. Um vínculo se torna `unavailable` (`source_changed`) quando
uma dessas avançou ou foi arquivada, ou quando uma tabela a que ele tem acesso foi arquivada, e os
outros vínculos continuam funcionando. Nada para uma alteração de tabela por ele: uma página não é uma
dependência que bloqueia um arquivo. `share_view` não existe mais; não há visualização privada
para compartilhar para uma página.

## Gatilhos { #triggers }

**View settings** em um quadro salvo define suas **Rows** (linhas), sua **Soma** e o máximo de
cartões que cada raia deve conter. Com linhas, toda raia de toda linha recebe um cartão solto,
e um movimento entre linhas escreve ambas as colunas em uma atualização contra a
revisão do registro, com o mesmo aviso de conflito que um movimento entre raias. Um quadro
com linhas lê até 500 registros de uma vez, então suas contagens e somas cobrem o quadro inteiro;
uma raia além de seu limite é marcada, e nada para o movimento. Um cartão informa
um agente ao qual ele está atribuído que está trabalhando para você, ou esperando por você, com sua etapa.

Um quadro executado em sprints mostra o sprint em execução acima de suas raias, com seu dia,
pontos feitos, burndown e a parcela de cada pessoa, e lista apenas os registros daquele sprint;
com nenhum em execução, ele diz quando o próximo começa e lista todo registro.
**Complete sprint** (concluir sprint) move o que não está feito para o próximo sprint ou para o backlog,
e diz quantos registros alguém alterou desde que você abriu o quadro, que permanecem
onde estão. **View settings** escolhe a coluna de sprint, as colunas de data dos sprints,
as raias feitas e a coluna de pessoa; um quadro não tem sprints até que cada
uma das três primeiras seja escolhida.

Raias Kanban carregam 25 cartões por vez. **Load more** (carregar mais) mantém cartões existentes; uma página falhada oferece **Tentar novamente**. Alterar o agrupamento pode ser salvo na visualização ativa. Ler uma visualização privada depois que outro membro altera o tipo de suas colunas remove filtros, classificação e agrupamento incompatíveis da configuração retornada sem reescrever a visualização armazenada de seu proprietário. Uma consulta de página que perderia um filtro requer consentimento renovado.

Eventos de tabela usam o tempo real (wall-clock) na inserção após o bloqueio de mutação, correspondendo à ativação do gatilho. Uma transação iniciada antes da ativação ainda pode produzir um evento elegível posterior. A migração `0229_table_event_wall_clock.py` altera datas/horas futuros; ela não repete eventos previamente pulados, que poderiam duplicar efeitos.


Um [fluxo de trabalho](workflows.md#when-a-table-record-is-added) cujo nó de gatilho é **Table
record** (registro de tabela) é executado uma vez publicado para o que acontece aos registros de sua tabela — adicionados,
alterados ou excluídos, o que quer que seus `events` indiquem; apenas adicionados por padrão — como quer que
aconteça: no console, pela API, pela ferramenta de tabela de um agente ou pela etapa de tabela de outro
fluxo de trabalho. Um upsert que cria um registro é uma adição, e um que o
atualiza uma alteração. Publicá-lo precisa de acesso de leitura à tabela e permissão para executar
o fluxo de trabalho, porque ele é executado como o membro que o publicou, nunca como o autor do registro.
O acesso daquele membro é verificado novamente em todo evento.

O gatilho executa a versão que o ligou, e a próxima publicação o move para a
nova versão. Seus filtros usam os operadores de [Listagem e
filtragem](#listing-and-filtering) e são julgados no registro como ele foi adicionado ou
alterado para, ou como ele estava antes de ser excluído. Uma alteração o inicia apenas quando uma das
colunas escolhidas para a tabela mudou, quando colunas são escolhidas.

Ele entrega à execução o registro: `record_id`, `event`, `values` por id de coluna, os mesmos
valores como `fields` por rótulo e `author_id`, e para uma alteração ou uma exclusão `before`
e as colunas `changed` por rótulo. **Triggers** na página da tabela lista os
fluxos de trabalho que começam a partir dela, pausa e retoma cada um, e abre seu histórico.

Pausar um lá precisa de `tables:edit` na tabela. Retomar um inicia o fluxo de trabalho
como seu publicador novamente, então ele também precisa de `workflows:edit` e `workflows:run` naquele
fluxo de trabalho, como o próprio toggle **Ativo** do fluxo de trabalho faz; um membro que pode editar a
tabela, mas não o fluxo de trabalho, é informado de que o fluxo de trabalho não foi encontrado.

Um gatilho começa apenas para registros adicionados enquanto ele está ligado. Ligá-lo — uma publicação,
ou retomá-lo — recebe o bloqueio de esquema da tabela, aquele no qual toda escrita de registro espera, então nenhum registro
confirmado antes daquele momento jamais o inicia, e nada adicionado enquanto ele estava desligado é
repetido. O trabalho `workflow-table-triggers`, que executa a cada dez segundos, lê o evento de outbox de cada novo
registro, então um gatilho começa dentro de cerca de dez segundos. Ele decide uma vez por gatilho e registra a decisão; uma segunda passagem, ou um
segundo worker, encontra aquela decisão e não inicia nada.

**Histórico** lista cada decisão, da mais recente primeiro, sem os valores do registro:

| Mostrado como | Por quê |
|---|---|
| Iniciou uma execução | Todo filtro se manteve; a execução é vinculada |
| Pulado | O registro não correspondeu, ou foi adicionado antes que o gatilho estivesse ligado |
| Bloqueado | Ele teria iniciado a si mesmo novamente, a cadeia foi mais de cinco gatilhos profunda ou além de 50 execuções, ou a execução foi recusada pela cota de admissão |
| Não pôde iniciar | O membro como o qual ele executa não pode mais ler a tabela ou executar o fluxo de trabalho, ou a criação do registro não pôde ser lida |

Um fluxo de trabalho que escreve em uma tabela pode iniciar os gatilhos daquela tabela, e assim por diante
por outras tabelas. Cada execução carrega a cadeia à qual pertence, e um gatilho pelo qual a
cadeia já passou é bloqueado em vez de iniciado novamente, que é o que
para dois fluxos de trabalho adicionando registros às tabelas um do outro de entrar em loop. Uma coluna na qual um
gatilho filtra não pode ser arquivada até que o gatilho de seu fluxo de trabalho pare de filtrar nela
e seja publicado, mesmo enquanto o gatilho está pausado, e uma tabela a partir da qual um fluxo de trabalho publicado
começa não pode ser arquivada até que aquele fluxo de trabalho comece de outra forma.

## O que confirma junto { #what-commits-together }

Uma escrita de registro, sua linha de histórico, seu recibo de idempotência e, para uma criação, uma
linha de outbox `table.record.created` são escritos em uma transação e são confirmados (commit) ou revertidos (rollback)
juntos. Uma falha em qualquer etapa não deixa nenhum deles. Alterações de tabela e esquema
são registradas no [registro de auditoria](governance.md); alterações de registro são registradas no
histórico por registro, que mantém as células que cada alteração tocou.

Dois desses armazenamentos contêm cópias do que foi escrito. Um recibo contém o registro inteiro como
a escrita o retornou, e o histórico contém o que mudou, então uma exclusão de registro remove a
linha atual e deixa ambos para trás até que sua retenção os remova. Linhas de outbox contêm
ids. Trate todos os três como dados pessoais se as células forem; veja
[proteção de dados](data-protection.md#the-database) e
[limites e retenção](#limits-and-retention).

A linha de outbox é a entrega para o que quer que reaja a um novo registro: hoje, os
[gatilhos](#triggers). Seu heartbeat reivindica linhas não entregues em sua própria sessão, julga
cada uma contra os gatilhos da tabela e a marca despachada na mesma transação. Uma
linha não despachada é removida apenas por sua própria janela de retenção muito mais longa (abaixo), um
limite de descarte (dead-letter) para um worker que esteve fora por tanto tempo em vez de uma afirmação de que o
evento foi algum dia coletado.

## Limites e retenção { #limits-and-retention }

Um tenant só pode expandir o banco de dados compartilhado até o limite que a implantação permite. Todo limite é
uma configuração de implantação, se aplica **por organização** para que o uso de um tenant nunca conte
contra o de outro, e é recusado com `QUOTA_EXCEEDED` (402) quando uma escrita o passaria.

| Configuração | Padrão | Limita |
|---|---|---|
| `TABLES_MAX_PER_ORGANIZATION` | 200 | Tabelas que uma organização tem. Tabelas arquivadas contam, porque uma tabela nunca é excluída |
| `TABLES_MAX_RECORDS_PER_TABLE` | 100.000 | Registros em uma tabela. Atualizar um registro em uma tabela cheia é permitido |
| `TABLES_MAX_IMPORT_BYTES` | 100 MiB | Um arquivo CSV importado em segundo plano |
| `TABLES_MAX_STAGED_IMPORT_BYTES_PER_ORGANIZATION` | 10 GiB | Arquivos que as importações em segundo plano de uma organização contêm de uma vez |
| `TABLES_MAX_RECORD_BYTES` | 1.000.000 | Os valores serializados de um registro, em bytes |
| `TABLES_MAX_STORAGE_BYTES_PER_ORGANIZATION` | 1.073.741.824 | Bytes de payload do PostgreSQL armazenados por organização em registros (seus valores e o que um preenchimento de agente anotou sobre cada célula), histórico, recibos, outbox e comentários de registro; sobrecarga física de tabela/índice é separada |

O teto agregado é verificado dentro do savepoint de mutação, sob um bloqueio de organização, antes da confirmação. Uma escrita acima do limite reverte seu registro e toda cópia retida, inclusive uma linha de lote; linhas de lote restantes são relatadas como recusadas. Repetição de recibo, escritas inalteradas, leituras e exclusão permanecem disponíveis após um limite ser reduzido. A retenção libera os bytes que ela remove.

A recusa informa a cota e seu teto em `details` (`{"quota": "records", "limit":
100000}`), nunca o conteúdo, e escreve uma entrada `table.quota_refused` no
[registro de auditoria](governance.md) com os mesmos dois campos. Nada é escrito pela requisição recusada.
Escritas também são limitadas a `RATE_LIMIT_TABLE_WRITES_PER_MINUTE` (300) por membro
e organização, no console tanto quanto pela API; um membro acima dele recebe um 429 com
`Retry-After`. Veja [configuração](configuration.md#rate-limiting).

**O que o histórico mantém.** Uma criação mantém o registro inteiro em `after`, e uma exclusão mantém o
registro inteiro em `before`; o limite de registro limita ambos. Um registro anterior ao limite,
ou foi escrito antes que `TABLES_MAX_RECORD_BYTES` fosse reduzido, ainda pode estar acima dele — sua
exclusão então mantém `before` como `{"omitted": {"bytes": <its size>, "limit": <the limit>}}`
em vez dos valores, e ainda sucede. Uma atualização mantém apenas as células que mudaram:
`before` contém seus valores anteriores e `after` seus novos, e uma coluna ausente de
um lado estava vazia lá. Editar uma célula de um registro grande, portanto, custa uma célula,
não importa com que frequência ela é repetida.

**Retenção.** A [varredura de retenção](governance.md#retention) diária também remove dados de tabela,
excluindo definitivamente em lotes, para toda organização:

| O quê | Removido quando | Configuração |
|---|---|---|
| Recibos | Mais antigos que 24 horas | `TABLES_RECEIPT_TTL_HOURS` |
| Linhas de outbox | Despachadas há mais de 3 dias | `TABLES_OUTBOX_RETENTION_DAYS` |
| Linhas de outbox não despachadas | Nunca despachadas e 30 dias de idade: o heartbeat do gatilho não executou por tanto tempo, e nenhum gatilho começará para aqueles registros | `TABLES_OUTBOX_UNDISPATCHED_RETENTION_DAYS` |
| Histórico | Mais antigo que 365 dias, para um registro excluído tanto quanto um ativo | `TABLES_HISTORY_RETENTION_DAYS` |

A varredura escreve uma entrada de auditoria por organização, registrando a classe (`table_receipts`,
`table_outbox`, `table_history`) e a contagem. Estas são configurações de implantação, não
por organização. Os próprios registros e as tabelas nunca são removidos por ela.

`RATE_LIMIT_TABLE_WRITES_PER_MINUTE` é uma permissão *por membro*, então o orçamento de uma passagem para
cada uma das três classes escala com ele e com a contagem de membros ativos da própria organização,
com margem para que um backlog preexistente seja trabalhado em vez de meramente mantido nivelado
- todo membro escrevendo a toda velocidade de uma vez nunca sobrecarrega a varredura, até um teto generoso sobre
quantos membros a própria passagem de uma organização se dimensiona. Veja
[configuração](configuration.md#virtual-tables-limits-and-retention) para os números. Um
backlog além disso é trabalhado em várias passagens, o mesmo que qualquer outra classe.

## Quem pode fazer o quê { #who-can-do-what }

| Permissão | Quem a detém |
|---|---|
| `tables:view` | Owner, admin, builder e operator veem todas as tabelas; um member ou viewer vê as suas próprias, visíveis à organização e compartilhadas |
| `tables:edit` | Owner e admin editam todas; um builder edita as suas próprias e compartilhadas; um member edita as suas próprias |
| `tables:create` | Owner, admin, builder, member |

`tables:view` e `tables:edit` são permissões de recurso, então uma [concessão](permissions.md)
em uma tabela amplia um papel apenas para aquela tabela: um viewer dado `edit` em uma tabela
edita aquela tabela e nada mais. O compartilhamento usa as mesmas rotas `/tables/{id}/sharing`
que os outros recursos compartilhados. Registros herdam o acesso de sua tabela, e o esquema o impõe: um registro, histórico ou
linha de outbox referencia sua tabela por meio da organização também, então uma linha não pode indicar uma
tabela de outro tenant.

Se um chamador específico pode editar uma tabela específica também vai na resposta da API diretamente:
`TableSummary.can_edit` e `TableRead.can_edit` são resolvidos no lado do servidor (escopo de papel
ou uma concessão explícita) e enviados em toda leitura, da mesma forma que `Agent.can_run`
é — então uma linha de catálogo ou uma página de detalhes nunca precisa adivinhar se seus controles de edição
seriam recusados. O próprio `can_manage` e `can_delete` de uma visualização salva são a mesma
ideia, um nível abaixo (veja [Visualizações salvas](#saved-views)).

A tabela de outra organização, e uma a que o chamador não pode ter acesso, são ambas um 404. Um
contexto sem sujeito conectado não tem acesso a nada.

## Erros { #errors }

Toda recusa responde `{"error": {"code", "message", "details"}}`, e o `code` é
no que um cliente ramifica.

| Código | Status | Significado |
|---|---|---|
| `REVISION_CONFLICT` | 409 | O registro mudou desde que foi lido |
| `REVISION_REQUIRED` | 428 | Um upsert de um registro existente precisa de `expected_revision` |
| `SCHEMA_VERSION_CONFLICT` | 409 | O esquema mudou desde que foi lido |
| `SCHEMA_DEPENDENCY` | 409 | Algo depende do que a alteração remove |
| `TABLE_ARCHIVED` | 409 | A tabela recusa escritas |
| `BAD_REQUEST` | 400 | Uma restauração indicou uma tabela que não está arquivada |
| `ALREADY_EXISTS` | 409 | O nome da tabela, um nome de visualização ou o id externo está tomado |
| `INVALID_RECORD` | 422 | Um valor não se encaixa em sua coluna; `details.fields` referencia cada um |
| `ARCHIVED_COLUMN` | 422 | Um valor referencia uma coluna arquivada |
| `INVALID_QUERY` | 422 | Um filtro ou classificação que a tabela não pode responder |
| `INVALID_SCHEMA` | 422 | Uma alteração de esquema inconsistente |
| `IDEMPOTENCY_KEY_REUSED` | 422 | A chave foi usada para uma requisição diferente |
| `IDEMPOTENCY_RESULT_PURGED` | 409 | Um resultado de lote legado foi apagado durante uma atualização; sua chave ainda impede outra escrita até expirar |
| `QUOTA_EXCEEDED` | 402 | A escrita passaria um limite de armazenamento; `details` referencia a cota (`tables`, `records`, `record_bytes`, `storage_bytes`) e seu teto |
| `RATE_LIMIT_EXCEEDED` | 429 | Escritas de tabela demais no último minuto; veja `Retry-After` |
| `VALIDATION_ERROR` | 422 | A própria requisição é malformada: um tipo errado, um campo desconhecido, um limite, ou NUL, uma quebra de linha ou um substituto solitário em um id, chave ou nome. Recusado pela rota antes que o serviço execute |
| `AUTHORIZATION_ERROR` | 403 | O chamador não tem a permissão que uma rota de coleção requer (`tables:view`, `tables:create`) |
| `CONCURRENT_CHANGE` | 409 | Um upsert perdeu numa condição de corrida com a exclusão do mesmo registro. Tente novamente |
| `NOT_FOUND` | 404 | Não há tabela ou registro assim, ou não um a que o chamador pode ter acesso |

## Chamar o serviço a partir do Python { #calling-the-service-from-python }

```python
service = VirtualTableService(db)
table = await service.create_table(
    ctx,
    TableCreate(
        name="Orders",
        columns=[
            ColumnInput(label="Customer", type="text"),
        ],
    ),
)
customer = str(table.columns[0].id)

written = await service.upsert_record(
    ctx,
    table.id,
    "ORD-1042",
    RecordUpsert(values={customer: "Acme"}),
    operation_key="import-2026-09-21-row-17",
)

# Send the revision back to change it; a stale one raises RevisionConflictError.
await service.upsert_record(
    ctx,
    table.id,
    "ORD-1042",
    RecordUpsert(values={customer: "Acme Ltd"}, expected_revision=written.record.revision),
)
```

A organização sempre vem de `ctx`, nunca de um argumento. O serviço nunca
confirma: a sessão da requisição faz, e um worker detém seu próprio escopo de sessão.

## Adicionar um tipo de coluna { #adding-a-column-type }

Um tipo de coluna é uma entrada em `COLUMN_TYPES` em
`backend/app/services/virtual_tables/types.py`, com seu nome em `ColumnTypeName` em
`backend/app/schemas/virtual_table.py`. A entrada informa como a célula é lida do
registro para comparar e classificar (um `SqlKind`), quais operadores de filtro ela recebe,
se ela classifica, e o validador pelo qual toda escrita e todo operando de filtro passa.
O validador retorna o valor como ele é armazenado ou levanta `CellProblem`
com uma mensagem para quem quer que o escreveu. Toda superfície chama o mesmo serviço, então o
console, a API, agentes e fluxos de trabalho todos aceitam o novo tipo de uma vez, e um
[gatilho](#triggers) filtra nele com as mesmas regras.

O console precisa do tipo em `ColumnTypeName` em `frontend/src/types/tables.ts`,
um editor em `record-cell-editor.tsx`, uma escolha nas caixas de diálogo de esquema e criar tabela,
e seu rótulo nos três catálogos de mensagens. Testes pertencem em
`backend/tests/test_virtual_table_types.py` para o validador, e em um teste de integração
que escreve, filtra e classifica um registro do novo tipo.

Ao criar uma tabela vazia, colunas obrigatórias não precisam de padrões: todo novo registro deve fornecer seus valores. Adicionar uma coluna obrigatória a um esquema existente ainda requer um padrão para proteger registros existentes.

## Tarefas duráveis { #durable-tasks }

Um **agente** também pode ter um quadro de tarefas compartilhado. Seu público segue o acesso atual ao agente; editar tarefas adicionalmente requer acesso de edição à tabela e permissão para executar aquele agente. O proprietário do agente ou um editor do agente pode gerenciar o quadro. Um agente atribuído a uma tarefa privada não torna aquela tarefa compartilhada. Por meio do AgenticOS MCP, use `create_task` ou `ensure_task_board`: a tabela existente do escopo é reutilizada e um quadro ausente é criado no primeiro uso. Escolha privado para acompanhamentos pessoais, projeto para entregas de projeto, e agente para um backlog de agente explicitamente solicitado. Pergunte quando o escopo for ambíguo; não compartilhe conteúdo pessoal implicitamente.

Você pode criar uma tarefa de projeto a partir de uma conversa privada fora daquele projeto. Deixe a conversa de trabalho não especificada: a tarefa abre sua própria conversa no projeto, sem vincular sua transcrição privada. Vincular explicitamente uma conversa de outro projeto é recusado.

**Tabelas** (`/tables`) é o destino de gerenciamento de tarefas. **Background work** (trabalho em segundo plano, `/work`) mostra conversas em segundo plano em execução e seu histórico. Uma tarefa é um registro de Virtual Table, com um link de chat de trabalho e um caso de Inbox (caixa de entrada)
quando atenção é necessária. Edições de Tabela e Kanban usam a mesma revisão que
a API de tarefas; não há lista TODO sincronizada separadamente.

Um quadro é criado no primeiro uso para uma **pessoa**, **projeto**, **grupo** ou
**organização**, depois reutilizado. Projetos e Grupos têm uma ação **Tasks** (tarefas); Tabelas
abre seu quadro privado. Quadros vazios não são criados durante a instalação ou para
todo novo vínculo. A primeira criação requer `tables:create`. Quadros de projeto
herdam o acesso atual ao projeto, quadros de grupo o vínculo atual ao grupo, e quadros pessoais
permanecem privados mesmo para outro Owner da organização. Essas verificações também se aplicam por meio de
APIs genéricas de tabela, links e visualizações salvas. Tabelas de tarefas personalizadas existentes e
predefinições de acompanhamento de projeto não são convertidas automaticamente.

A aba **Tasks** de um projeto mostra seu quadro como um kanban e nada mais. **New task** (nova tarefa) toma o lugar de **Novo chat** no cabeçalho do projeto, e **Triggers** e as
próprias ações da tabela são linhas do menu **…** ao lado da visualização salva.

Tarefas têm um título, **Notes** (notas) de texto rico, estado, **Person** (pessoa) e **Agent** (agente) vinculados,
**Next step** (próxima etapa, pessoa ou agente), **Start at** (iniciar em) e **Due at** (vencer em). Mantenha o proprietário humano
enquanto um agente prepara trabalho; a próxima etapa retorna à pessoa para revisão. Due at é apenas um prazo.

Quando a próxima etapa pertence a uma pessoa, Start at agenda um
lembrete de Inbox sem uma chamada de modelo. Quando ela pertence a um agente, Start at agenda uma
execução fixada por meio do executor comum de rotinas; nenhum início significa agora. Suas fontes revisadas,
permissões dinâmicas, orçamentos e aprovações ainda se aplicam. Atribuição não concede
acesso às contas de outra pessoa. O trabalho do agente retorna ao seu chat de trabalho vinculado,
ou a um novo chat privado, e espera por revisão. Falha o deixa bloqueado.

Achados de rotina da Inbox também mantêm uma tarefa privada por caso de fonte. Novas revisões de fonte
reutilizam a mesma tarefa e chat. **Mark done** (marcar como feito) fecha seu caso de Inbox;
resolver o caso completa a tarefa. Reconhecê-lo significa apenas visto. Cancelar
ou excluir uma tarefa retira lembretes enfileirados e para ferramentas de agente subsequentes;
uma ação já enviada a um provedor externo não pode ser desfeita por cancelamento.
Rascunhar um e-mail não o envia: autorize o envio no chat, e complete a tarefa
apenas após o envio suceder.

O AgenticOS MCP expõe `list_task_boards`, `ensure_task_board`, `list_tasks`,
`get_task`, `create_task` e `update_task`. A criação aceita um `external_id` estável
para deduplicação de fonte. Atualizações requerem `expected_revision`; uma edição desatualizada retorna
409. HTTP usa `/tasks/boards`, `/tasks` e `/tasks/{id}` sob `/api/v1`.
Campos principais de tarefa e escolhas de estado mantêm suas identidades; adicione colunas personalizadas
sem alterar seus tipos ou arquivá-las. Visualizações salvas Board, Planned, Agent tasks
e Waiting for review são instaladas com o quadro. A lista de verificação `write_plan` do agente permanece interna a uma execução e não cria compromissos agendados.


O vínculo a um grupo permite ler o quadro de tarefas do grupo; escritas adicionalmente requerem permissão de edição de tabela ou uma concessão explícita de edição. Se o revisor atribuído de um lembrete perder acesso, a tarefa se torna bloqueada e seu criador recebe um caso de Inbox para arranjar uma transferência. Novas conversas de trabalho para tarefas de projeto permanecem naquele projeto. Uma cota de tabela pode impedir a projeção opcional de tarefa de um achado de rotina, mas seu chat de trabalho, caso de Inbox e notificação ainda são entregues.

Escritas em quadro de tarefas de projeto requerem acesso ao projeto e permissão de edição de tabela ou uma concessão explícita de Editar de tabela. Remover um projeto, grupo ou proprietário privado cancela tarefas enfileiradas, resolve casos de tarefa e purga a tabela gerenciada, registros, histórico e mídia daquele escopo na mesma transação. Outros escopos permanecem intactos.

Alterar um quadro de tarefas em si é mais restrito que trabalhar nele. Renomear o quadro,
alterar suas colunas ou visualização padrão, e arquivá-lo ou restaurá-lo precisam de `tables:edit` no escopo `ALL`
(um Owner ou Admin) ou o líder do escopo do quadro: o líder do grupo, o
proprietário do projeto, a pessoa à qual um quadro privado pertence. Qualquer outra pessoa no
público do quadro ainda adiciona e edita tarefas; o `can_manage` da tabela diz qual dos dois um
chamador pode fazer, e o console mostra os próprios controles do quadro apenas quando ele é true. Uma
tentativa sem ele é recusada com `AUTHORIZATION_ERROR` (403).

## Visualização padrão { #default-view }

Um editor pode escolher **Set as default** (definir como padrão) dentro de **View settings**. O layout atual,
filtros e agrupamento são salvos como uma visualização compartilhada, depois abertos sempre que alguém
visita a tabela sem um override explícito de URL `view` ou `viewId`. Novos quadros de tarefas
começam em Kanban. O padrão de uma tabela deve pertencer àquela tabela e ser compartilhado;
ele não pode se tornar privado até que outro padrão seja escolhido. Excluí-lo redefine
a tabela para seu layout simples. A API usa `PATCH /tables/{id}` com
`default_view_id`, ou null para limpá-lo. Notas são documentos Markdown com o
mesmo editor de texto rico e visualização que outras células de documento.


**Group by** (agrupar por), em **View settings**, salva automaticamente quando um editor escolhe uma coluna. Ele atualiza uma visualização Kanban salva gerenciável; sem uma, ele cria uma visualização privada e a seleciona. Um salvamento recusado mantém o agrupamento anterior. Leitores podem alterar o agrupamento temporariamente. **Set as default** dentro de **View settings** salva o formato atual para todos; tabelas comuns começam em Tabela até que um editor escolha outro padrão.

Um agente não pode ser excluído enquanto uma tarefa gerenciada ainda depende de sua execução agendada. Reatribua, complete ou cancele aquelas tarefas primeiro; excluir um agente não deve descartar silenciosamente suas tarefas.

Restaurar um quadro de tarefas gerenciado arquivado reenfileira seus lembretes humanos planejados, inclusive lembretes cujo horário passou enquanto o quadro estava arquivado. A entrega ainda verifica novamente o acesso atual do criador original e do destinatário; restaurar um quadro não autoriza novo trabalho de agente. Um quadro arquivado também não recebe escritas de suas tarefas: um caso resolvido na Inbox nesse meio-tempo deixa sua tarefa como estava, e restaurar o quadro move a tarefa para feito ou cancelado então. Reabrir um caso cujo quadro de tarefa está arquivado é recusado com `TABLE_ARCHIVED`.


Um membro com permissão de criação de tabela recebe sua tabela de tarefas privada ausente na primeira visita a **Tabelas**. Tabelas existentes são reutilizadas; abrir a página não cria um backlog de organização ou agente. Projetos oferecem **Task table** (tabela de tarefas) para criar ou abrir a sua. Sem permissão de criação, tabelas acessíveis existentes permanecem disponíveis e a aplicação não tenta uma criação recusada.

A Inbox apresenta uma tarefa quando uma pessoa precisa agir ou revisar seu resultado; ela não é um segundo armazenamento de tarefas. Observações, gatilhos de e-mail e rotinas podem produzir casos de Inbox sem criar registros de tarefa. Crie uma tarefa para um compromisso concreto que precisa de acompanhamento, não para todo evento que chega. Uma convenção de tabela acordada pode ser lembrada com seu id de tabela verificado; o estado dinâmico da tarefa permanece na tabela.
