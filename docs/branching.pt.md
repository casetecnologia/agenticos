---
source_sha: "28afea3d3ce0"
---

# Branches e o que as protege { #branches-and-what-protects-them }

Uma branch de longa duração.

```
feat/… fix/… ──pull request──▶ main
```

`main` é o que um leitor deste repositório clona e de onde as tags são cortadas.
Tudo que chega a ela o faz como um commit consolidado (squash) de uma branch de curta duração,
depois que o CI executou no pull request.

Um push para `main` e uma tag `v*` também publicam, cada um, as duas imagens de contêiner -
`ghcr.io/vstorm-co/agenticos-backend` e `-frontend`, `edge` e `sha-<short>`
a partir da branch, a versão e `latest` a partir da tag — por meio de
`.github/workflows/images.yml`. Ele não tem gatilho de pull request, então um fork não pode
publicar sob o nome da organização, e ele recusa um commit que não está na
`main`, então uma tag enviada de uma branch também não pode mover `latest`;
[Implantação](deploy.md#the-images) diz o que as puxa.

Não há `dev`. Houve, brevemente: o trabalho chegava lá e alcançava `main` em
pull requests de release. Neste tamanho ela comprava uma branch de staging de que ninguém precisava e
custava um segundo lugar para cada alteração ficar, então foi removida.

## O que é imposto, e por quê { #what-is-enforced-and-by-what }

| Regra | Imposto por |
|---|---|
| Nenhum push direto para `main` | Conjunto de regras — um pull request é exigido |
| CI verde antes do merge | Verificações de status obrigatórias: `lint`, `test`, `test-frontend`, `e2e`, `docs`, `Security Scan` |
| Nenhum novo alerta de code scanning com merge | Proteção de merge de code scanning no conjunto de regras. **Não** o próprio status dos jobs `analyze`, que é verde seja lá o que a análise tenha encontrado — veja [CodeQL](#codeql-runs-on-the-pull-request) abaixo |
| Consolidação (squash) no merge | Conjunto de regras — o único método de merge permitido |
| Conversas resolvidas | Conjunto de regras |
| Aprovações desatualizadas descartadas em um novo push | Conjunto de regras |
| Nenhum force push, nenhuma exclusão | Conjunto de regras |
| Nenhum commit feito estando na `main` | `no-commit-to-branch` em `.pre-commit-config.yaml` |
| Ortografia, em todo arquivo rastreado | codespell — como um hook nos arquivos que um commit toca, e como `make lint-spelling` no job `lint` do CI sobre toda a árvore |
| Rotas detêm apenas roteadores, nenhum comentário banner, nenhum código morto | `check_routes.py`, `check_comments.py` e `vulture` — hooks em `.pre-commit-config.yaml` (cada um escaneia toda a árvore, `pass_filenames: false`) e etapas de `make lint-backend` no job `lint` do CI |
| Nenhuma dependência declarada que nada importa | `deptry` — uma etapa de `make lint-backend` no job `lint` do CI, com barreira em DEP002 e DEP004. Não é um hook de pre-commit: ele lê todo o manifesto contra toda a árvore, então não há versão por arquivo da pergunta |
| Formatação YAML, segurança de fluxo de trabalho, o básico do pre-commit, em todo arquivo rastreado | yamlfmt, zizmor e `pre-commit-hooks` (`end-of-file-fixer`, `trailing-whitespace`, `check-yaml/json/toml`, `detect-private-key` …) — como hooks nos arquivos que um commit toca, e como `make lint-precommit` no job `lint` do CI sobre toda a árvore. Como a ortografia, estes são por arquivo por natureza, então um aumento de `rev:` que traz uma nova regra quebra todo arquivo existente sem nada perceber até uma edição não relacionada ser recusada por ela |

Um hook só lê o que um commit toca, o que o torna uma barreira fraca por si
só: um erro de ortografia que faz merge com seu arquivo fica lá até alguém editar esse
arquivo por um motivo não relacionado, e o commit dele é recusado por uma palavra que ele não
escreveu. É por isso que a verificação de ortografia está na tabela duas vezes — o hook é o
feedback rápido, `make lint-spelling` é o que mantém a afirmação verdadeira para a árvore.

As verificações de status são listadas individualmente hoje. Elas deveriam colapsar em um
único job agregador `All Checks Passed`, para que adicionar um job de CI pare de significar
"lembre-se de editar um conjunto de regras" — uma lista de verificações obrigatórias que diverge do
fluxo de trabalho é como uma compilação acaba passando em nada.

### Uma verificação obrigatória pode legitimamente relatar `skipped` { #a-required-check-may-legitimately-report-skipped }

!!! info "Uma verificação obrigatória `skipped` é uma aprovação, não um problema"

    O GitHub satisfaz uma verificação de status obrigatória com `success`, `skipped` **ou**
    `neutral`. Então uma branch só de backend não recebe resposta de frontend nenhuma — o que
    significa que "verde" em tal branch é uma afirmação sobre menos jobs do que `make check`
    executa.

Três dessas seis não executam em todo pull request. `test`, `test-frontend` e
`e2e` são 8,2, 5,3 e 5,1 minutos faturados cada, e um job `changes` decide quais
delas um conjunto de alterações pode comprovadamente não afetar — `scripts/ci_changed_scope.py`, então
a regra é testável em vez de um glob em um arquivo YAML
([#317](https://github.com/vstorm-co/agenticos/issues/317)).

É por isso que a barreira é um `if:` no nível do job e **não** um
filtro `paths:` no fluxo de trabalho: um fluxo de trabalho filtrado nunca posta suas verificações
de forma alguma, então o conjunto de regras espera por seis contextos que nunca chegarão e o botão de merge
fica cinza para sempre.

O classificador é escrito de forma conservadora: **um job é pulado apenas quando todo
caminho alterado é comprovadamente irrelevante para ele**, então um caminho não reconhecido executa tudo.

A versão permissiva da mesma ideia deixaria um novo diretório parar silenciosamente uma
suíte de executar — o que não é uma compilação vermelha, mas uma verde com uma barreira faltando
nela, e este repositório já pagou por isso duas vezes (#143, #165).

Só existem duas isenções, ambas verificadas em vez de presumidas:

- `docs/**`, `mkdocs.yml` e um `*.md` de nível superior, porque nenhum teste lê nenhum deles;
- a metade oposta da árvore, para cada uma das duas suítes unitárias.

`e2e` não é isento de nenhuma das metades, e `lint` nunca é barrado — porque
`make lint-spelling` e `make lint-precommit` leem todo arquivo rastreado.

A segunda isenção para antes de um diretório. `frontend/src/app/api/**` é
o BFF, e `backend/tests/api/test_bff_forwarded_paths.py` verifica os
caminhos `/api/v1/…` que esses handlers hardcoded contra a própria tabela de rotas do backend
— então uma alteração em um proxy executa a suíte do backend também. Pulá-la ali seria
a mesma falha verde-com-barreira-faltando de acima, no único teste escrito para
capturá-la.

Dois detalhes de que a direção tímida precisa para realmente se sustentar, ambos os quais a
primeira versão disto errou:

- Cada job barrado carrega `!cancelled()` ao lado da verificação de saída. Sem isso, um
  job `changes` que **falhou** — um 502 da API, um limite de taxa — pularia todas as
  três suítes sem que suas condições fossem jamais lidas, e como `changes` não é
  ele mesmo um contexto obrigatório, o botão de merge ficaria verde sobre uma branch onde nenhuma
  suíte executou.
- O job alimenta `previous_filename` além de `filename`. Uma renomeação relata apenas
  o caminho ao qual ela chegou, então um módulo movido para fora de `backend/` de outra forma seria um
  caminho de frontend e pularia a suíte do backend por uma alteração que excluiu um módulo do backend.

O que um conjunto de alterações pula é impresso no log do job `changes`. Localmente nada é
pulado: `make check` executa todo o conjunto.

### Um pull request empilhado também executa CI { #a-stacked-pull-request-runs-ci-too }

Duas branches que editam o mesmo arquivo são instruídas a empilhar — a segunda é aberta
contra a primeira em vez de contra `main` — então o gatilho `pull_request` do `ci.yml`
carrega **nenhum filtro `branches:`**. Esse filtro corresponde na *base*, e enquanto ele
estava lá um pull request empilhado não correspondia a nenhum gatilho e não executava absolutamente nada
([#359](https://github.com/vstorm-co/agenticos/issues/359)).

A metade perigosa não era a execução faltante, era como ela lia. Um pull request sem
jobs mostra uma lista de verificações **vazia**, não uma vermelha: `gh pr checks` responde "no
checks reported" e o rollup está vazio, o que parece uma execução que ainda não começou.
Quatro pull requests fizeram merge dessa forma em um dia, cada um verificado apenas em um laptop.
Nada fechava a lacuna até o filho ser reapontado para `main` depois que seu pai
fez merge, que é precisamente quando ninguém espera por uma nova execução de sete minutos.

Custa pouco: o job `changes` classifica um filho empilhado em seu próprio diff — ele
lê `pulls/{n}/files`, que é a comparação contra a própria base daquele pull request
— e o grupo de concorrência abaixo cancela as execuções substituídas do filho como as de qualquer
outro.

Que o gatilho não carrega filtro de base é afirmado em vez de presumido, em
`backend/tests/test_ci_workflow.py`. Precisa ser: um fluxo de trabalho que não dispara
não produz evidência de que não disparou, então nada sobre uma execução pode revelar a
regressão. O mesmo arquivo afirma a outra propriedade que nenhuma execução pode mostrar — que todo
job limita seu próprio tempo de execução, abaixo.

Um limite que vale deixar claro: **um pull request empilhado verde foi verificado contra
seu pai, não contra `main`** — verificações pertencem a um commit head, então reapontar
carrega o resultado antigo adiante inalterado; isso é inerente a empilhar em vez de
algo que um gatilho possa corrigir, e é uma razão para manter pilhas curtas.

### O CodeQL executa no pull request { #codeql-runs-on-the-pull-request }

O CodeQL costumava ser o segundo limite aqui. Ele executava da configuração padrão do GitHub em um cronograma
semanal, cujos gatilhos não estavam neste repositório, então um achado chegava à `main`
depois do merge que o introduziu. `.github/workflows/codeql.yml` substitui isso
([#1415](https://github.com/vstorm-co/agenticos/issues/1415)): a análise executa no
pull request, no mesmo gatilho que tudo o mais aqui, e a execução completa semanal
é mantida para os pacotes de consulta que atualizam entre merges.

Duas configurações do repositório acompanham o fluxo de trabalho, e ele não pode fazer nenhuma das duas. A primeira é
que a configuração padrão precisa ser desligada — o GitHub recusa um upload avançado enquanto
ela está configurada, então as duas não podem coexistir:

```bash
gh api -X DELETE repos/vstorm-co/agenticos/code-scanning/default-setup
```

A segunda é o que realmente recusa um merge. **Um job `analyze` verde significa que a
análise executou, não que ela não encontrou nada**: `codeql-action/analyze` faz upload de seus
resultados e sai com 0 seja lá o que esteja neles. Bloquear o pull request é a
[proteção de merge de code scanning](https://docs.github.com/en/code-security/code-scanning/managing-code-scanning-alerts/about-code-scanning-alerts),
uma regra no conjunto de regras da `main` ao lado das seis verificações de status obrigatórias, configurada com uma
ferramenta e um limiar de severidade. Sem ela o alerta é visível no pull request
e na aba Security, e nada para o merge — que é onde este repositório
estava antes, só mais lento.

### Todo job limita seu próprio tempo de execução { #every-job-bounds-its-own-runtime }

`changes` era o único job em `ci.yml` carregando um `timeout-minutes`, então os outros
sete herdavam o padrão do GitHub de **360 minutos**
([#364](https://github.com/vstorm-co/agenticos/issues/364)), então um job travado teria
segurado sua verificação de status obrigatória por seis horas sem nada neste repositório
encerrá-lo mais cedo. Isso foi escrito como uma precaução contra algo que ninguém tinha
visto. Quatorze execuções `e2e` atingiram o limite nos quatro dias até 18 de agosto
([#879](https://github.com/vstorm-co/agenticos/issues/879)) — e como é um job
quando ele faz isso está abaixo.

| Job | Limite | Observado |
|---|---|---|
| `changes` | 5 | 7s |
| `lint` | 10 | 22s |
| `Security Scan` | 10 | 14s |
| `docs` | 15 | 4m34s |
| `test-frontend` | 45 | 20m07s |
| `backend-shards` | 45 | — |
| `test` | 10 | — |
| `e2e` | 25 | 8m01s |

A maioria dos tempos observados é da execução 31116003994, uma matriz completa na `main`. O tempo do backend
é da execução 41102882122 e o tempo do frontend de 41108431368, ambas em
30 de outubro de 2026. Compilações de imagem executam separadamente em `images.yml`. Cada limite é
várias vezes seu job em vez de apenas acima dele: o timeout existe para encerrar um travamento,
e um apertado o bastante para interromper uma compilação com cache legitimamente frio é uma compilação vermelha por uma razão
não relacionada ao diff.

### Uma execução por branch { #one-run-per-branch }

`ci.yml` carrega um grupo de concorrência indexado por `github.ref`, então enviar de novo para uma
branch cancela sua execução anterior. Isso importa porque `AGENTS.md` pede um commit
e um push por peça terminada: sem nada cancelando, 75 das 369 execuções nos
primeiros seis dias de agosto foram substituídas ainda em andamento — cerca de 1.800 minutos faturados
respondendo perguntas sobre commits pelos quais ninguém estava esperando.

**Um push para `main` é isento, e a forma como ele é isento é a parte interessante.**

A própria execução do merge é o que faz o histórico e o badge significarem alguma coisa, então uma
execução da `main` não deve ser cancelada nem enfileirada.

`cancel-in-progress: false` dá apenas o primeiro deles. `false` significa *enfileirar*, e
o GitHub cancela qualquer execução previamente **pendente** em um grupo quando uma mais nova é enfileirada.

Com um único grupo para `main` — merge A executando, B pendente — C chegando cancelaria
B de imediato, e o commit de B não receberia CI nenhum. Com quatorze releases em seis dias
contra uma execução da `main` de ~10 minutos, dois merges dentro de uma janela não são um cenário raro.

Então o grupo carrega `github.run_id` em um push, que é único por execução: todo
merge recebe um grupo próprio e não colide com nada. Pull requests todos resolvem
para o mesmo sufixo e continuam se cancelando por `github.ref`.

### Duas coisas relatam `cancelled`, e só uma delas é isso { #two-things-report-cancelled-and-only-one-of-them-is-that }

A seção acima é o cancelamento que está funcionando como projetado, e é a
explicação à qual todo mundo recorre. **A outra é um job que esgotou seu
`timeout-minutes`** — o GitHub registra um job que ele encerrou no limite como `cancelled`,
não como uma falha — e uma verificação obrigatória `cancelled` *não* é tratada como aprovação da
forma como uma `skipped` é, então o merge permanece bloqueado em um diff que está bem.

Distingui-las leva um olhar:

| | Substituída (#317) | Encerrada em seu limite (#879) |
|---|---|---|
| O que mais está na execução | todo job em andamento cancelado junto | **um** job; o resto está verde |
| A própria conclusão da execução | `cancelled` | `success`, menos o único job |
| Duração do job cancelado | o que quer que ele tivesse alcançado | seu `timeout-minutes`, até o segundo |
| Um push mais novo na branch | sim — essa é a causa | não |
| A última linha do log | `The operation was canceled.` | a mesma linha, que é a armadilha |

A duração é o sinal. `gh api repos/vstorm-co/agenticos/actions/runs/<id>/attempts/<n>/jobs`
dá `started_at`, `completed_at` e conclusões por passo — **e precisa ser a
forma `attempts/<n>`**, porque uma nova execução reescreve o que o endpoint simples `runs/<id>/jobs`
responde, então um job reexecutado até o verde relata `success` lá e a
conclusão original não existe mais.

O que as quatorze tinham em comum era um passo: `playwright install --with-deps`
chamando `apt-get`, que trava sem limite quando o espelho Azure do runner está
inacessível. O job e2e não instala mais pacotes do sistema de forma alguma, e
`backend/tests/test_ci_workflow.py` recusa uma etapa que o faria. A lição geral
sobrevive a essa etapa, porém: **uma etapa que tem acesso a um terceiro é uma etapa que pode travar
sem um limite próprio**, e um que o faz gasta todo o orçamento do job e
depois relata como o cancelamento de outra pessoa.

## Consolidação (squash), e por que o título do pull request importa { #squash-and-why-the-pull-request-title-matters }

!!! important "A descrição do pull request *é* a mensagem de commit que sobrevive"

    `main` mantém um commit por pull request, construído a partir do título e do corpo em vez de
    a partir dos próprios commits da branch. `AGENTS.md` tem o formato.

Então `wip`, `fixup` e `try again` nunca chegam lá — e a descrição não é uma
cortesia.

## A válvula de escape { #the-escape-hatch }

!!! warning "Não há atores de bypass"

    Um proprietário que precisa fazer merge de algo agora desabilita o conjunto de regras, faz o merge e
    o liga de volta — três cliques e uma entrada de auditoria, que é a quantidade certa
    de atrito para algo que deveria ser raro.

Isso é deliberado: um bypass que está sempre disponível é um bypass que é usado
semanalmente, e um caminho de release que ninguém pode descrever.

## Atualizações de dependências { #dependency-updates }

O backend executa semanalmente, com os frameworks de agentes agrupados separados de tudo o
mais — eles evoluem rápido e esta base de código deve acompanhá-los. `fastmcp` e
`fastmcp-slim` são um grupo próprio: `fastmcp` não detém código e fixa
`fastmcp-slim` em sua própria release, e o backend declara ambos, então os dois são
propostos juntos, e `tests/test_mcp_transport.py` falha se eles se separarem. O frontend executa mensalmente, depois de um período de espera de sete dias.

O Dependabot propõe atualizações para dependências **diretas**. Tudo sob elas só é atualizado quando uma direta o arrasta junto, que é por isso que
`.github/workflows/dependency-freshness.yml` existe: uma vez por semana ele atualiza todo o
lock — pacotes transitivos incluídos —, executa toda a suíte contra ele,
e abre uma issue se isso quebrar. Nada é commitado; a atualização é jogada
fora com o runner. `make deps-upgrade-all` é a mesma coisa localmente, e é
como uma issue vermelha dele se reproduz.

Os frameworks de agentes recebem uma verificação mais estreita própria. `pydantic-ai-slim` fixa
`pydantic-graph` exatamente e `pydantic-ai-harness` fixa slim exatamente, então os três são atualizados juntos, como uma tupla, com `pydantic-ai-skills` viajando em ambos, e o
grupo `agent-frameworks` detém todos os quatro. `.github/workflows/agent-frameworks.yml`
executa `make test-agent-frameworks` (Code Mode e seus checkpoints, barreiras de proteção e
revisores, Skills, delegação aninhada) em duas pernas: a tupla que o lock fixa, e
a mais nova que o resto do lock permite. `pydantic-monty` permanece em seu pin em
ambas, porque um movimento do Monty precisa dar conta de checkpoints pausados do Code Mode.

Ele executa semanalmente e à mão, como `dependency-freshness.yml` faz, e também em um pull request
ou um push para `main` que altera `backend/pyproject.toml` ou `backend/uv.lock`, um
aumento de framework do Dependabot incluído. Alterações no adaptador de checkpoint do Code Mode,
barreiras de proteção de entrada ou proteção de loop também executam ambas as verificações.

O resumo do job informa a tupla testada ao lado da
release mais nova, e uma falha a informa em sua anotação. Quando a release mais nova
não resolve, a perna `next` avisa e o resumo carrega o
motivo do resolvedor. Para reproduzir essa perna, execute `uv lock --upgrade-package` para os
quatro pacotes agrupados e `uv sync --dev` em `backend/`, depois
`make test-agent-frameworks`.

Duas coisas sobre isso não são óbvias, e ambas custaram tempo antes de serem
entendidas:

- **Um padrão de grupo precisa carregar um `*` final para corresponder a uma dependência escrita com
  extras.** `pydantic-ai-slim[openrouter,…]` não é correspondido por
  `pydantic-ai-slim`. Esse silêncio custou meses: o grupo `agent-frameworks`
  nunca abriu um único pull request, e o runtime viajou em
  `backend-everything-else` com seus majors. Inversamente `fastapi` permanece exato
  porque é declarado sem extras e não precisa de curinga; ele costumava precisar
  evitar um, já que `fastapi*` também capturava `fastapi-cache2`, até essa
  dependência ser removida no #155.
- **O Dependabot não pode atualizar `frontend/bun.lock`.** Seu ecossistema npm conhece
  `package-lock.json`, `yarn.lock` e `pnpm-lock.yaml`, e não o do bun. Então um
  aumento de frontend chega como `package.json` sozinho e `bun install
  --frozen-lockfile` recusa a incompatibilidade, tornando `test-frontend` e `e2e` vermelhos
  por uma razão não relacionada à dependência. **Regenere-o à mão** na
  branch do pull request:

  ```bash
  cd frontend && bun install --lockfile-only && git commit -am "build(deps): sync bun.lock"
  ```

  Automatizar isso é mais difícil do que parece: um fluxo de trabalho em `pull_request` recebe um
  token somente leitura quando o Dependabot o disparou, seja lá o que seu bloco `permissions`
  diga, então ele não pode enviar o resultado de volta.

**O Dependabot não pode ler o backend enquanto ele exige Python 3.15.** Seu job uv
para na linha `requires-python`, então ele não abre pull requests de backend -
`make deps-upgrade` move o lock à mão — e seus alertas continuariam correspondendo
às versões travadas antes. `.github/workflows/dependency-graph.yml` portanto
envia o grafo ele mesmo: em todo push para `main` que move `backend/uv.lock`,
`scripts/dependency_snapshot.py` lista cada versão travada, e alertas abrem e
fecham contra essas.

## Revisões { #reviews }

O [revisor automatizado](code-review.md) executa em todo pull request. Ele nunca é
uma verificação obrigatória, então não pode reprovar uma compilação — mas seus achados são threads de revisão,
e o conjunto de regras acima exige que essas sejam resolvidas. Responder não é suficiente —
alguém precisa marcar a thread como resolvida antes que o botão de merge volte. Veja
[code-review.md](code-review.md).

A metade de qualidade do CodeQL abre threads nos mesmos termos, como
`github-code-quality[bot]`. Ela não pode ser filtrada por regra ou por caminho — o único
toggle é desligado, para uma linguagem inteira, que não é uma troca que vale fazer —
então [code-review.md](code-review.md#codeql-and-the-findings-that-block-a-merge)
lista os achados já julgados em vez disso, e resolver um daqueles custa um
clique em vez de um ensaio.

## Resumo { #recap }

- **Uma branch de longa duração.** Branch, pull request, consolidação (squash) no merge.
- Um push cancela a execução em andamento, então enviar de novo também é uma decisão de parar de
  se importar com a resposta anterior.
- O CI executa **menos jobs do que `make check`** — uma verificação obrigatória pulada é uma aprovação, não
  um problema.
- `main` é isenta de cancelamento, e a forma como ela é isenta é um grupo de concorrência
  carregando `github.run_id` — único por execução, então nenhuma execução da `main` cancela outra.

## Pull requests em rascunho { #draft-pull-requests }

Rascunhos executam lint de backend/frontend e verificações de dependência/segurança. Suítes de teste de backend e
frontend, a compilação de produção, E2E, a compilação da documentação e o CodeQL esperam
até **Ready for review**. Essa transição inicia as verificações sem outro
push. Pushes subsequentes em um PR pronto executam as verificações aplicáveis como antes.
Voltar a rascunho cancela sua execução substituída e deixa as verificações leves ativas.
Use testes locais focados enquanto itera; marque o PR como pronto quando precisar de CI completo.
Um rascunho não pode fazer merge. PRs prontos mantêm as verificações obrigatórias existentes e a proteção de code-scanning;
alterar o status de rascunho não as dispensa.

## Cortes de release e trens de release { #release-cuts-and-release-trains }

A cadência de release é a [decisão do mantenedor na discussão #3208](https://github.com/vstorm-co/agenticos/discussions/3208#discussioncomment-19796269). Uma release por PR com merge não é exigida.

Mantenha PRs separados e use um **trem de release diário manual** quando houver
alterações Não lançadas. Não há corte agendado nem publicação automática. O fluxo de trabalho da equipe é:

1. Durante o desenvolvimento, use rascunhos, testes locais focados e verificações leves de CI.
2. Marque o PR Ready for review para iniciar o CI completo aplicável e o CodeQL.
3. Faça merge de cada PR revisado e verde independentemente. Não espere pela release do PR anterior.
4. Uma vez por dia, prepare um corte contendo todas as alterações Não lançadas com merge. Use um aumento minor para funcionalidades ou alterações incompatíveis e um patch apenas para correções.
5. Antes de publicar, exija CI e CodeQL bem-sucedidos para o SHA de merge do corte, incluindo reutilização permitida de fonte verificada. Publique a release e a tag juntos. A implantação em produção mantém sua aprovação separada.
6. Envie hotfixes urgentes imediatamente pelo mesmo processo de revisão, verificações, corte e aprovação, fora da cadência diária.

PRs empilhados fazem merge em ordem de dependência e podem compartilhar a mesma release. Combinar
alterações não relacionadas em um PR grande é desnecessário. Cada PR pronto e cada merge de fonte
ainda executa seu CI aplicável: agrupar releases reduz a sobrecarga de release,
não a validação devida por uma alteração individual.

Faça merge dos PRs de funcionalidade primeiro, depois prepare um corte para o trem. Selecione o maior
aumento enviado: `make release-cut BUMP=patch` ou `BUMP=minor` imprime um plano a partir de
`origin/main` fresco. Adicione `CREATE_PR=1` para criar um worktree dedicado, atualizar apenas o
changelog (registro de mudanças) e três versões da aplicação, commitar, enviar e abrir o PR de corte usando
seu login `gh`. Ele recusa seções Não lançadas vazias e cortes abertos concorrentes.
Ele nunca faz merge nem publica. Depois que o corte faz merge, crie a release e sua tag
juntos, mirando o commit de merge do corte, como descrito em `AGENTS.md`.

Tanto o CI quanto o CodeQL reconhecem cortes por suas árvores git reais. Apenas CHANGELOG e
versões da aplicação podem diferir; dependências, configuração, modos de arquivo e toda a
outra fonte devem corresponder a uma execução completa bem-sucedida anterior. O CI exige que todas as três suítes pesadas
tenham sido bem-sucedidas, e o CodeQL exige todas as quatro análises. Jobs pulados
não são evidência. A evidência do PR registra o SHA de merge sintético realmente verificado,
em vez de confiar no SHA do head da branch da API de execução.

As últimas 30 execuções bem-sucedidas são pesquisadas; evidência faltante ou falha de API
executa verificações completas. Isso se aplica ao PR de corte e seu merge na `main`.
Alterações ordinárias de fonte executam as verificações existentes, e o CodeQL agendado permanece completo.
O conjunto de regras e a proteção de merge de code-scanning permanecem habilitados.

A reutilização do CodeQL exige adicionalmente todos os quatro relatórios SARIF retidos de uma análise completa.
Ele os faz upload para o novo commit e espera o processamento, então a proteção de merge de code-scanning
ainda recebe resultados para esse commit. Execuções reutilizadas não semeiam
reutilização adicional; análises agendadas permanecem completas.

Imagens ainda compilam backend e frontend para o SHA do corte porque essas imagens
contêm a versão da aplicação. Uma tag reutiliza os manifestos publicados desse SHA;
escaneamentos e todos os seis SBOMs ainda executam, e SBOMs se anexam à release existente. Cada
imagem faltante é compilada separadamente. Imagens de navegador também podem reutilizar um manifesto indexado por seu contexto Docker completo, digest base Debian fixado e semana ISO: atualizações de pacote
forçam uma atualização na primeira compilação de cada semana. Aliases de SHA e versão
permanecem disponíveis para implantação e rollback.

A implantação em produção é oferecida quando uma release estável é publicada. Rascunhos e
pré-releases não a oferecem. A aprovação de produção, a verificação de ancestralidade da main e o
`workflow_dispatch` manual permanecem; selecione explicitamente um commit ou tag para rollback.
O observador de fila compara com a release estável mais recente, em vez de commits não lançados
na main, e relata atraso desconhecido depois de uma implantação manual.
