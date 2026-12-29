---
source_sha: "d8f1a51c851b"
---

# Testes de carga e resiliência { #load-and-resilience-testing }

O AgenticOS transmite, executa trabalho em segundo plano e mantém sockets abertos, e nada disso
diz qualquer coisa sobre quanto disso uma implantação pode fazer de uma vez. Código
assíncrono não é um resultado de capacidade, e uma suíte unitária verde não é um teste de carga. Portanto,
há uma suíte que mede isso, em `loadtest/`, e esta página é o que ela
mede, o que ela chama de aprovação, e como executá-la novamente.

Os números que uma execução produz pertencem à máquina em que ela executou. Nada aqui prova
o alvo de arquitetura de mil usuários de NFA-006, e uma única execução num host prova
o alvo de latência de NFA-001 apenas para esse host — ambos são notados onde tocam um
limiar, em vez de reivindicados silenciosamente.

## A carga de trabalho { #the-workload }

O tráfego de uma implantação é principalmente pessoas lendo listas, algumas delas falando com um
agente, algumas fazendo upload de um documento, e um fluxo pequeno e contínuo de eventos disparando rotinas que ninguém
está observando. A mistura diz isso em números:

| Carga de trabalho | Participação | O que uma requisição é |
|---|---|---|
| `api_read` | 45% | Uma lista autenticada — agentes, execuções, conversas |
| `chat_stream` | 20% | Um turno de chat sobre o WebSocket, um em cinco cancelado no meio |
| `agent_run` | 15% | `POST /agents/{id}/run` — o mesmo executor sem um socket |
| `rag_query` | 12% | Recuperação: um embedding, uma busca vetorial |
| `ingest` | 5% | Um documento enviado, que esta API aceita e um worker indexa |
| `trigger_fire` | 3% | Uma entrega de webhook assinada disparando uma rotina |

As participações estão em `loadtest/scenario.py`, elas são uma linha cada, e elas são
a parte disto com a qual discordar. Uma implantação cujo tráfego parece diferente
as edita e executa novamente; o que não deve acontecer é um número citado de uma mistura
que ninguém olhou.

### Taxa de chegada, não um pool de workers { #arrival-rate-not-a-worker-pool }

Requisições são oferecidas num **agendamento**. Um loop fechado de N workers, cada um aguardando
o seu predecessor, reduz a sua própria taxa de chegada exatamente quando o servidor desacelera
— de modo que um servidor que caiu relata latências confortáveis e uma
vazão que silenciosamente reduziu pela metade. Um modelo de chegada aberta continua oferecendo trabalho na
taxa enunciada e deixa a fila crescer, que é a coisa sob teste.

Qual carga de trabalho cada requisição é vem de uma sequência de baixa discrepância, em vez de
um dado, de modo que duas execuções na mesma taxa emitem o mesmo número de uploads e qualquer
diferença entre elas é da plataforma.

### As fases { #the-phases }

| Fase | Segundos | Oferecidas por segundo | Para que serve |
|---|---|---|---|
| `ramp` | 60 | 4 | Um cache frio não é estado estacionário |
| `sustain` | 180 | 12 | **Todo limiar é julgado contra esta** |
| `burst` | 45 | 36 | Três vezes a taxa, que é como uma ramificação parece |
| `recover` | 60 | 12 | Uma plataforma que se recupera e uma que permanece degradada parecem idênticas durante a rajada |

## O que conta como aprovação { #what-counts-as-a-pass }

Estes limiares são **propostos, não acordados**. A aceitação de NFA-004 pede
acordados; enunciá-los aqui dá a uma execução um veredito em vez de uma parede de
números, e torna a conversa sobre um número específico, em vez de sobre
se deveria haver um. Nada aqui é um compromisso feito em nome de
ninguém.

| Carga de trabalho | Métrica | Limite | Por que ali |
|---|---|---|---|
| `api_read` | p95 | 300 ms | Uma consulta atrás de uma verificação de permissão; acima disso é enfileiramento, não trabalho |
| `api_read` | taxa de erro | 0,1% | Espaço para uma conexão reciclada e nada mais |
| `chat_stream` | p95 primeiro token | 1500 ms | A parte da plataforma: socket, autenticação, spec, capacidades, linha de execução |
| `chat_stream` | taxa de erro | 1% | Um socket derrubado custa a uma pessoa a sua resposta |
| `agent_run` | p95 | 5000 ms | Todo o caminho de execução contra o simulado, de ponta a ponta |
| `rag_query` | p95 | 1200 ms | O que isso limita é o pgvector e o pool na frente dele |
| `ingest` | taxa de erro | 0% | Um upload aceito e depois perdido é a pior falha aqui |
| `trigger_fire` | taxa de erro | 0% | Um 2xx assumiu responsabilidade pelo evento |

Cada um é julgado por carga de trabalho de propósito. Um número sobre uma execução misturada não descreve
nada: um upload e uma lista não são a mesma requisição.

Uma carga de trabalho que não produziu amostras parece **não medida**, nunca como aprovação.
Uma execução que pulou um cenário e relatou verde para ele é a falha que o arquivo inteiro
existe para evitar.

## O modelo é um simulado, e lento de propósito { #the-model-is-a-stub-and-slow-on-purpose }

`loadtest/stub_model.py` serve a API Chat Completions e um endpoint de embeddings,
com um atraso de primeiro token e um ritmo por token que a execução enuncia. Um teste de carga
cujo modelo responde instantaneamente mede uma plataforma sob uma carga de trabalho que
não pode existir: todo provedor real leva centenas de milissegundos, e quanta
concorrência uma implantação detém é decidido por quanto tempo uma execução mantém os seus recursos
enquanto aguarda.

Também pode ser dito a ele para se comportar mal — `--error-rate` recusa essa proporção com um 500
e `--timeout-rate` as mantém abertas — que é a metade de resiliência de NFA-004.
O que a plataforma faz quando o seu provedor falha é uma propriedade da plataforma, e
não pode ser medido contra um provedor que está se comportando.

Nada numa execução padrão toca um provedor pago. Os embeddings também são do simulado,
acessados da forma como um endpoint Ollama sem chave é, de modo que uma implantação sem nenhuma
chave de provedor ainda pode ser medida. Uma medição de ponta a ponta contra um
provedor real é um ato deliberado: aponte o perfil de modelo do cenário de teste para ele, e
espere a própria latência e limites de taxa do provedor nos números.

## Executando { #running-it }

Quatro coisas precisam estar no lugar, e `run.py` recusa iniciar sem qualquer uma
delas, em vez de medir uma implantação que não pode fazer o trabalho:

1. um banco de dados migrado e Redis;
2. o modelo simulado respondendo, **num endereço a que a API pode ter acesso** — veja abaixo;
3. o cenário de teste — `make load-seed`, uma vez;
4. um worker (`python -m app.worker`), se a carga de trabalho `trigger_fire` deve significar
   qualquer coisa. Sem um, um webhook é aceito e o seu disparo aguarda na fila,
   de modo que a carga de trabalho mede a porta e não a execução.

### Onde o simulado precisa escutar { #where-the-stub-has-to-listen }

A *API* chama o simulado, não o condutor, de modo que o endereço semeado no perfil de modelo
precisa funcionar de onde quer que a API execute. Duas topologias:

| A API executa | Vincule | Semeie |
|---|---|---|
| Neste host (`uv run uvicorn …`) | `127.0.0.1` (o padrão) | `http://127.0.0.1:4020` (o padrão) |
| Na pilha Compose (`make dev`) | `LOAD_STUB_BIND=0.0.0.0` | `LOAD_STUB_URL=http://host.docker.internal:4020` |

Loopback dentro do contêiner `app` é o contêiner, não o host, de modo que a segunda
linha não é opcional ali — e errar isso falha a pré-verificação com uma mensagem
sobre uma coleção vazia, em vez de sobre um endereço, porque os embeddings
nunca têm acesso ao simulado também.

```bash
make load-stub-model                       # terminal one
make load-seed                             # once
make load-test API_PID=$(pgrep -f uvicorn | head -1) \
  DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/agenticos \
  > loadtest/results/$(date +%F)-thismachine.md
```

`API_PID` e `DATABASE_URL` são opcionais. Sem eles, a execução mede requisições
e **referencia as verificações que não pôde fazer** no relatório, em vez de imprimir
zeros para elas.

O arquivo do cenário de teste detém **nenhuma credencial**. A execução entra por si mesma com
`--email` e `--password` (os padrões semeados), de modo que nenhum token bearer é escrito
em disco e um cenário de teste semeado ontem ainda executa hoje — um token expirando num
arquivo era tanto um segredo em repouso quanto uma execução que recusava sem bom motivo.

Duas configurações vale elevar para uma execução de capacidade, e a linha de topologia do relatório
deveria dizer quando elas foram:

- **`RATE_LIMIT_RUN_PER_MINUTE`**. O limite é por chamador e o condutor é uma
  identidade no lugar de muitas, de modo que no seu padrão de 30 o experimento mede
  o limitador, em vez da plataforma.
- **`UVICORN_WORKERS`**, se a pergunta é sobre o host, em vez de sobre um
  worker.

`--scale 0.1` encurta toda fase e não muda nada mais, para verificar o
harness (ambiente de execução do teste) em si. Encurtar uma execução baixando a sua *taxa* seria um experimento diferente
vestindo o mesmo nome.

`--connections` limita os próprios sockets do condutor, e tem como padrão a taxa de pico do cenário
vezes a requisição mais lenta — 3240 para as fases lançadas. Um teto abaixo
disso transforma uma execução de chegada aberta numa fechada durante a rajada, exatamente quando
importa: requisições enfileiram dentro do cliente, e parte da latência que o relatório
mostra é do próprio condutor.

### A partir de uma partida fria, e no CI { #from-a-cold-start-and-in-ci }

`make load-cold` é a execução inteira a partir de um banco de dados vazio: ele migra,
inicializa um proprietário, inicia o simulado, a API e um worker neste host, semeia
o cenário de teste, conduz o cenário e para tudo novamente. A semente faz upload do
seu corpus através da API e aguarda até que todo documento seja buscável, de modo que ela
precisa do worker. O status de saída é o veredito — um limiar que falhou ou
não foi medido falha a execução — e `LOAD_SCALE` e `LOAD_REPORT` definem o
comprimento e para onde o relatório vai.

O fluxo de trabalho `Load` executa exatamente isso toda noite em `main`, sob demanda, e num
pull request rotulado `load-test`, e publica o relatório como resumo do job
e um artefato. Ele não é uma verificação obrigatória: a CPU de um runner compartilhado é compartilhada, de modo que
ele pega uma regressão de uma ordem diferente, não uma tarde mais lenta.

## Lendo o relatório { #reading-the-report }

Quatro seções, na ordem em que as perguntas são feitas: o que foi executado, o que aconteceu
durante `sustain`, o que aconteceu durante `recover`, e se ele passou. O
veredito é o último de propósito — um veredito no topo convida alguém a ler apenas
isso, e as contagens de amostras abaixo dele são o que diz se uma cauda é uma
descoberta ou três requisições.

O cabeçalho carrega dois números que vale verificar antes de qualquer outra coisa. **Oferecidas
contra registradas** precisa corresponder: toda requisição oferecida deixa uma amostra, bem-sucedida
ou falha, inclusive uma abandonada quando a execução terminou, e uma contagem menor significa que as
taxas de erro são computadas sobre um denominador menor que a carga — o relatório
diz isso numa faixa e chama a si mesmo de inutilizável. **Despachos tardios** é o condutor
admitindo que ficou atrás do seu próprio agendamento e se tornou parte da medição.

A vazão é mostrada duas vezes para a fase sustentada: conclusões que chegaram dentro
da janela, e requisições oferecidas durante ela. Elas divergem quando a implantação está
atrás, que é o único momento em que o número é interessante.

Percentis são **posto mais próximo**, não interpolados: um p99 interpolado sobre
noventa amostras é um número entre duas medições que nada observou. E a
latência é medida apenas sobre requisições **bem-sucedidas**. Uma requisição recusada em 3 ms
não é uma requisição rápida, e deixá-la entrar na distribuição é como uma execução que
caiu relata os seus melhores percentis de sempre; as falhas são contadas separadamente
e nomeadas.

CPU é uma diferença do tempo cumulativo de CPU do processo entre cada intervalo de amostragem,
não o `%CPU` do `ps` — o procps define isso como tempo de CPU sobre toda a vida do processo
e diz diretamente que não é utilização, de modo que amostrá-lo faria a média
desaparecer a saturação curta que uma rajada deve causar. A resolução é,
portanto, a granularidade do relógio do `ps` sobre o intervalo de amostragem, que no
Linux é um segundo em dois.

## O que esta suíte não mede { #what-this-suite-does-not-measure }

Enunciado, em vez de deixado para ser descoberto:

- **Vazão do worker.** As cargas de trabalho `ingest` e `trigger_fire` medem
  *admissão* — a API responde 202 e entrega o trabalho a um fluxo. Quão rápido o
  worker drena essa fila é uma medição onde o worker está, e ela não é
  reivindicada aqui.
- **Qualquer coisa sobre um provedor real.** Toda latência numa execução padrão é da
  plataforma mais o atraso configurado do simulado.
- **O console.** O frontend não é testado; estes são caminhos de API.
- **O que uma resposta custa para mover.** O condutor executa na mesma máquina que a
  implantação, de modo que todo número aqui é latência que não inclui nenhum enlace de rede. É também por
  isso que as execuções abaixo não dizem nada sobre compressão de resposta: em loopback ela é
  CPU gasta e largura de banda não economizada, e a carga de trabalho que mais ganha com ela —
  uma transcrição longa — não está na mistura.
- **Um cluster.** Uma implantação, um banco de dados. O alvo de NFA-006 é arquitetural
  e uma execução num único host não diz nada sobre ele em nenhum sentido.

## As execuções medidas { #the-measured-runs }

Versionadas em `loadtest/results/`, cada uma com a máquina, a topologia e a
data no topo, porque um número sem isso não é um resultado.

Duas execuções foram versionadas até agora, na mesma máquina, diferindo numa configuração:

| | `2026-09-16-macbook-default-pool.md` | `2026-09-16-macbook-pool-raised.md` |
|---|---|---|
| Pool | 5 + 10 de transbordamento (os padrões) | 20 + 30 de transbordamento |
| Sustentado 12/s | todo limiar atendido, nenhuma falha | todo limiar atendido |
| Execução inteira, rajada incluída | **1537 de 4740 falharam**, 6559 timeouts de pool | 13 falharam, nenhum timeout de pool |
| **Depois da rajada** | **66–100% ainda falhando** | **nenhuma falha; latência drenando** |

A descoberta, e o motivo pelo qual há duas: **o pool de conexões é a restrição
vinculante nesta carga de trabalho, não a CPU.** Ambas as execuções atingiram pico em torno de 90% de *um* núcleo
numa máquina de dez núcleos, porque havia um worker. Portanto, a ordem para elevar as coisas
é o pool, depois `UVICORN_WORKERS` — e o produto deles precisa permanecer abaixo do
`max_connections` do banco de dados, já que um worker já atingiu pico em 84 dos
100 padrão.

A linha de recuperação é a que ler primeiro. Com o pool padrão, uma requisição que
não pode obter uma conexão aguarda o `DB_POOL_TIMEOUT` inteiro de trinta segundos, de modo que
o acúmulo sobrevive à rajada que o criou e a implantação ainda está
falhando a uma taxa que ela tratou confortavelmente dez minutos antes. Cada arquivo de resultado
carrega todo o raciocínio.
