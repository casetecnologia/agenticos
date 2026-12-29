---
source_sha: "ab718afc45fa"
---

# Traduzir uma página { #translate-a-page }

Este site publica em inglês, polonês, alemão e espanhol a partir de uma única árvore `docs/`.
O inglês é o idioma fonte: uma página é escrita em inglês primeiro, e
os outros três são traduções dela que podem ficar para trás e devem
dizer isso quando ficarem.

## Onde fica uma tradução { #where-a-translation-lives }

Uma tradução fica ao lado da página que ela traduz, com o locale no nome do
arquivo.

```text
docs/install.md      the English source
docs/install.pl.md   Polish
docs/install.de.md   German
docs/install.es.md   Spanish
```

[mkdocs-static-i18n](https://github.com/ultrabug/mkdocs-static-i18n) compila um
site por locale a partir dessa árvore. O inglês mantém as URLs que sempre publicou -
`/install/` ainda é `/install/` — e cada tradução é adicionada ao lado dele em
`/pl/install/`, `/de/install/` e `/es/install/`. O seletor de idioma no
cabeçalho alterna entre eles sem perder o lugar do leitor.

Nada mais muda. Não há arquivo de navegação separado, nenhum segundo `docs_dir`
e nenhuma cópia por locale de `mkdocs.yml`: a navegação em `mkdocs.yml` é compartilhada, e
seus títulos de seção são traduzidos pela tabela `nav_translations` sob cada
locale ali. O próprio título de uma página na barra lateral vem do primeiro título do
arquivo traduzido, então traduzir o título traduz a entrada de navegação.

## Toda tradução registra a partir do que foi feita { #every-translation-records-what-it-was-made-from }

A primeira coisa em um arquivo traduzido é seu front matter, e a impressão digital nele
é o ponto de todo o arranjo:

```markdown
---
source_sha: "4f2b9c1ad07e"
---

# Instalacja
```

Isso são os primeiros doze caracteres hexadecimais do SHA-256 de `install.md` como ele
estava quando a página foi traduzida, tirados do texto com suas quebras de linha
normalizadas para que um checkout no Windows responda o mesmo que o CI.
`scripts/docs_i18n.py` o calcula, e duas coisas o leem de volta.

`python3 scripts/check_docs_i18n.py` executa em `make lint` e reprova a compilação em uma
página sem tradução, uma tradução cuja impressão digital não corresponde mais à sua
fonte em inglês, e uma tradução cuja página em inglês foi renomeada ou excluída.

A compilação do site lê a mesma impressão digital e coloca um admonition de aviso, no
próprio idioma do leitor, no topo de qualquer página que esteja sem tradução ou
atrasada. Sem isso um locale parece terminado quando não está: uma página que ninguém
traduziu ainda responde em `/de/...`, em inglês, dentro de uma navegação alemã,
e nada a distingue de uma página que alguém realmente traduziu.

!!! warning "`--update` é o último passo de traduzir, não uma forma de ficar quieto"

    `python3 scripts/check_docs_i18n.py --update docs/install.pl.md` carimba a
    impressão digital atual do inglês nesse arquivo. **Indique os arquivos que você realmente
    retraduziu**, e nada mais é tocado — carimbar uma página que ninguém
    retraduziu esconde uma tradução desatualizada tanto da barreira quanto do leitor,
    que é a única falha que este projeto existe para prevenir.

    É por isso que ele recebe caminhos em vez de atualizar tudo o que encontra. Altere
    duas páginas em inglês, retraduza uma, e uma atualização geral marcaria ambas
    como atuais: a página intocada mantém seu texto antigo, perde seu aviso, e
    nunca mais é mencionada.

## Todo título fixa sua âncora em inglês { #every-heading-pins-its-english-anchor }

Um título traduzido carrega a âncora da página em inglês explicitamente, na
forma `attr_list`:

```markdown
## Berechtigungen { #permissions }
### Wer welche Rolle vergeben darf { #who-may-hand-out-which-role }
```

Sem isso, um título traduzido para alemão recebe uma âncora alemã, e todo
link escrito como `../permissions.md#who-may-hand-out-which-role` chega ao topo
da página alemã em vez de à seção. Há mais de cem
links entre páginas neste site e muitos carregam um fragmento, então isso não é um caso
de borda — e `mkdocs build --strict` valida o caminho de um link, mas **não** seu
fragmento, então nada mais percebe.

Fixar também significa que um link funciona nos quatro idiomas sem ser reescrito
por locale, e um permalink que alguém compartilhou continua funcionando quando eles trocam de
idioma.

`scripts/check_docs_i18n.py` compara as duas listas de âncoras em ordem de documento, então
um título que é descartado, adicionado, reordenado ou deixado sem âncora fixada reprova `make lint`
e diz qual. Para ler a lista que você precisa fixar antes de começar:

```bash
python3 scripts/check_docs_i18n.py --anchors docs/permissions.md
```

Não deduza a âncora manualmente. O título que diz
`Layer 1: users.is_app_admin - the deployment superadmin` responde a
`layer-1-usersis_app_admin-the-deployment-superadmin`: o ponto é descartado em vez de
transformado em um separador, e os underscores sobrevivem.

!!! note "Duas âncoras de título não são suas para fixar"

    Um título repetido recebe `_1` acrescentado pela extensão `toc` — `screens.md`
    tem dois chamados "MCP servers", o segundo dos quais responde a
    `mcp-servers_1`. Fixe o mesmo texto em ambos e o sufixo é aplicado à
    tradução da mesma forma. Os títulos de símbolo gerados nas
    páginas `docs/reference/` vêm das docstrings e não têm título no
    Markdown para fixar.

## O que traduzir, e o que manter intacto { #what-to-translate-and-what-to-leave-alone }

Traduza a prosa, os títulos, os cabeçalhos de tabela e o texto de célula que é
prosa, os títulos de admonition, o texto alternativo de imagem e o texto do link.

Deixe estes exatamente como estão em inglês:

| Nunca traduzido | Por quê |
|---|---|
| Blocos de código, e tudo neles | Um leitor os digita literalmente |
| Nomes de comando, flags, variáveis de ambiente | `make check`, `--strict`, `DATABASE_URL` |
| Caminhos de API, métodos HTTP, códigos de status | `POST /api/v1/agents` |
| Chaves de campo e de configuração | `spec_version`, `budget.monthly_cap` |
| Nomes de permissão | `agents:edit` é uma string que o produto compara |
| Caminhos de arquivo e diretório | `backend/app/core/vault.py` |
| Nomes de classe de erro e exceção | `AuthorizationError` |
| Nomes de produto | Docker Compose, PostgreSQL, Slack, Logfire |
| Blocos Mermaid | Um rótulo com um colchete ou uma aspa nele quebra o grafo, e a compilação não pode lhe dizer — o Mermaid renderiza no navegador |
| Um rótulo do console que o leitor precisa encontrar na tela | Se a UI o mostra em inglês, `Admin → Response Ratings` é um marco, não uma frase. Se o próprio catálogo do console o traduz (`frontend/messages/pl.json`, `de.json`), escreva o rótulo que a UI do leitor mostra com o inglês entre parênteses — „Głos (Voice)” — para que seja encontrável em qualquer um dos idiomas |
| Caminhos de imagem | Uma captura de tela serve todos os quatro locales |

Um comentário dentro de um bloco de código é prosa que um leitor lê em vez de digitar, então ele
pode ser traduzido — mas apenas onde o bloco é uma ilustração. Nunca traduza
um comentário em um bloco que alguém deve colar, porque a colagem o incluirá.

## Os próprios substantivos do produto permanecem em inglês { #the-products-own-nouns-stay-english }

O console já faz isso, e pela mesma razão: essas palavras referenciam coisas que
um leitor também encontra na API, no YAML em que uma spec (especificação) exporta para seu próprio
repositório, e em toda página em inglês deste site. Traduzi-las aqui e
em nenhum outro lugar dá a um produto dois vocabulários, e um leitor polonês que procura
a palavra traduzida não encontra nada.

**agent · spec · capability · skill · dataset · embed · budget · run · prompt ·
provider · token · vault · workspace · sandbox · MCP**

Flexione-os em vez de substituí-los, e traduza tudo ao redor deles.

O console ucraniano é uma exceção: use substantivos ucranianos naturais e flexione
toda a frase, incluindo todo ramo plural ICU. Mantenha marcas, identificadores,
código, nomes de argumento ICU e chaves de select inalterados. Outros locales mantêm a regra
acima.

| Termo do console | Texto ucraniano |
|---|---|
| agent | агент |
| run | запуск para uma execução registrada; виконання para o processo ou ação |
| skill | навичка |
| provider | постачальник |
| dataset | набір даних |
| budget | бюджет |
| vault | сховище секретів |
| Routines | Регулярні завдання |
| Evals | Оцінювання |

| Inglês | Polonês | Alemão | Espanhol |
|---|---|---|---|
| the agent's spec | spec agenta | der Spec des Agents | el spec del agent |
| publish a version | opublikuj wersję | eine Version veröffentlichen | publica una versión |
| grant a capability | przyznaj capability | eine Capability gewähren | concede una capability |
| the run failed | run zakończył się błędem | der Run ist fehlgeschlagen | el run ha fallado |
| a vault secret | sekret w vault | ein Secret im Vault | un secreto del vault |

Todo o resto é vocabulário comum e deve ler naturalmente: base de conhecimento,
organização, membro, papel, permissão, aprovação, teto de orçamento, notificação,
canal, implantação.

### Um substantivo mantido precisa de um gênero, e ele ganha um aqui { #a-kept-noun-needs-a-gender-and-it-gets-one-here }

Um substantivo inglês jogado em uma frase alemã, polonesa ou espanhola precisa receber um
artigo e uma terminação, e deixado para cada página ele recebe um diferente. A primeira
passagem alemã produziu "der Sandbox" em uma página e "ein Sandbox" em outra; o
leitor encontra ambos. Então a escolha é feita uma vez, aqui:

| Substantivo | Alemão | Polonês | Espanhol |
|---|---|---|---|
| agent | der Agent | ten agent, agenta | el agent |
| spec | der Spec | ten spec, speca | el spec |
| capability | die Capability | ta capability (nieodmienne) | la capability |
| skill | der Skill | ten skill, skilla | el skill |
| dataset | das Dataset | ten dataset, datasetu | el dataset |
| embed | das Embed | ten embed, embeda | el embed |
| budget | das Budget | ten budżet | el budget |
| run | der Run | ten run, runa | el run |
| prompt | der Prompt | ten prompt, promptu | el prompt |
| provider | der Provider | ten provider, providera | el provider |
| token | das Token | ten token, tokena | el token |
| vault | der Vault | ten vault, vaulcie | el vault |
| workspace | der Workspace | ten workspace, workspace'u | el workspace |
| sandbox | die Sandbox | ten sandbox, sandboksie | la sandbox |
| MCP server | der MCP-Server | ten serwer MCP | el servidor MCP |

O alemão os compõe com um hífen quando a segunda metade é alemã — Run-Kosten,
Vault-Eintrag, Sandbox-Session — e mantém a própria maiúscula da palavra inglesa.

### Uma pessoa genérica é masculina, nos três idiomas { #a-generic-person-is-masculine-in-all-three-languages }

O inglês diz "the reader", "an operator", "whoever wrote the agent" sem
escolher um gênero, e todo idioma aqui precisa escolher um. Deixado para cada página
ele sai diferente: a primeira passagem alemã produziu "der Betreiber" em uma
página e "die Betreiberin" na próxima, para a mesma pessoa, e um leitor encontrou
ambos.

Então a forma genérica de um papel é masculina — der Leser, der Betreiber, der Autor,
der Entwickler, der Administrator, der Besitzer, der Kunde; czytelnik, operator,
autor; el lector, el operador, el autor. Isso é sobre uma pessoa que ninguém mencionou.
Um exemplo nomeado mantém o gênero que o exemplo lhe dá, e o mesmo vale para uma frase
sobre uma pessoa particular.

## Terminologia que precisa ser exata { #terminology-that-has-to-be-exact }

Páginas de permissão, governança e segurança descrevem recusas, e uma recusa
descrita de forma vaga é pior do que uma não descrita de forma alguma. Mantenha estas
distinções em todo idioma:

| Inglês | A distinção a preservar |
|---|---|
| permission / grant | Uma permissão vem de um papel; uma concessão é presa a um recurso e o amplia |
| role / membership | A autoridade fica em uma linha de vínculo, não em um usuário |
| owner / admin / editor / viewer | Nomes de papel, correspondidos contra o catálogo — mantenha o nome em inglês entre parênteses no primeiro uso |
| budget cap / spend | O limite, e o que foi gasto contra ele |
| approval / refusal | Uma decisão que está pendente, e uma que é final |
| organization / deployment | Um tenant, e toda a instância instalada |
| published / draft | Uma versão de spec que agentes executam, e uma que nada executa ainda |

Quando uma frase enuncia o que a plataforma recusa, traduza a recusa
literalmente. Não suavize "is refused" para "may not work", e não transforme uma
afirmação sobre o que não pode acontecer em conselho sobre o que você não deveria fazer.

## As palavras que as telas de avaliação usam { #the-words-the-eval-screens-use }

A aba Evals de um agente, um conjunto de dados e o veredito de uma execução de avaliação referenciam cada um destes de
uma forma, e uma frase que referencia uma aba a referencia como a aba o faz. Os catálogos do console
os detêm, e `frontend/messages/eval-terms.test.ts` recusa as formas mistas
que eles substituíram nos namespaces de avaliação. Uma página que cita uma dessas telas
usa a mesma palavra, e `scripts/check_docs_glossary.py` mantém as páginas polonesas e
alemãs sobre elas nisso em `make lint`, a partir dos mesmos padrões em
`frontend/messages/eval-terms.json`.

| Inglês | Polonês | Alemão | Espanhol |
|---|---|---|---|
| case | przypadek, przypadki, przypadków | der Fall, die Fälle | el caso |
| eval, the Evals tab | ewaluacja, zakładka Ewaluacje | das Eval, der Tab Evals | el eval, la pestaña Evals |
| judge | sędzia | der Bewerter | el juez |
| review | przegląd | die Prüfung | la revisión |
| environment | środowisko | die Umgebung | el entorno |
| draft: an agent's unpublished spec | wersja robocza | der Entwurf | el borrador |
| draft: a text waiting to be accepted — a gap's content, a generated case | szkic | der Entwurf | el borrador |
| the Build tab | zakładka Budowa | der Tab Bauen | la pestaña Build |
| breaks / fixes a case | psuje / naprawia przypadek | verschlechtert / behebt einen Fall | rompe / arregla un caso |
| AI assistance | wsparcie AI | die KI-Unterstützung | la asistencia de IA |
| the Activity page | Aktywność | die Aktivität | Activity |
| the Publish button | Opublikuj | Veröffentlichen | Publicar |

Um rascunho ainda nunca é a versão publicada: o par publicado / rascunho sob
[Terminologia que precisa ser exata](#terminology-that-has-to-be-exact) mantém sua
distinção, seja lá qual palavra o rascunho receba. O console não tem catálogo em espanhol,
então a coluna em espanhol é o vocabulário das páginas em espanhol.

## Os quatro arquivos que o GitHub renderiza, não este site { #the-four-files-github-renders-not-this-site }

`README.md`, `CONTRIBUTING.md`, `SECURITY.md` e `CODE_OF_CONDUCT.md` são
traduzidos da mesma forma e registrados da mesma forma, e
`scripts/check_docs_i18n.py` pergunta sobre eles também. Três coisas diferem, todas
porque o GitHub renderiza esses arquivos e o MkDocs não.

**A impressão digital vai em um comentário, não em front matter.** O GitHub renderiza um bloco `---`
como uma tabela, então um leitor encontraria `source_sha` antes do nome do projeto.
`--update` escreve `<!-- source_sha: 4f2b9c1ad07e -->` na primeira linha em vez disso,
e o lê de volta dali. Em uma página do site o valor é citado, porque
cerca de uma impressão digital em 281 é toda dígitos decimais e o YAML leria isso como um
número.

**Títulos não podem fixar uma âncora.** `{ #permissions }` é `attr_list`, que é uma
extensão do Python-Markdown; o GitHub não tem equivalente e imprime as chaves.
Um título traduzido portanto responde à sua própria âncora, derivada pela regra do GitHub
em vez da extensão `toc` — próxima, mas não a mesma, porque o
GitHub mantém uma letra que o site dobra para ASCII e transforma cada espaço em seu próprio
hífen. Então **reescreva todo link que o arquivo mira em si mesmo**, e verifique o resultado:

```bash
python3 scripts/check_docs_i18n.py --anchors README.pl.md
```

A barreira compara a forma das seções em vez de âncoras — tantos
títulos, aninhados da mesma forma — e reprova em qualquer link dentro da página ao qual nenhum título
responda. Essa segunda metade é o que captura um arquivo deixado meio traduzido:
títulos não traduzidos mantêm a forma daqueles dos quais foram copiados, então a forma
sozinha não pode vê-lo, mas os links acima deles ainda apontam para títulos que se
moveram. Nada mais perceberia, porque o GitHub serve um fragmento morto como o
topo da página, silenciosamente.

**Todo outro link aponta para o próprio idioma do leitor.** Um README em espanhol vincula
para `docs/install.es.md`, não `docs/install.md` — caso contrário escolher um idioma
dura exatamente um clique. A barreira verifica cada um contra o link da página em inglês
na mesma posição, então um link descartado, reordenado ou não localizado a reprova.
Uma página sem tradução, como `docs/ROADMAP.md`, permanece em inglês, e a
barra de idiomas é mantida intacta: apontar para outros idiomas é para o que ela serve.

**Cada arquivo carrega uma barra de idiomas** para suas três traduções, e as
traduções vinculam de volta. Atualize toda barra de idiomas de README quando um idioma for adicionado.

Uma tradução da comunidade pode cobrir apenas o README. Registre-a em
`ROOT_EXTRA_LOCALES` em `scripts/docs_i18n.py`; `README.tr.md` é o exemplo
turco. Ela recebe as mesmas verificações de impressão digital, forma de seção e link,
sem adicionar um locale do site ou exigir arquivos de política traduzidos. Seus
links de documentação permanecem em inglês onde nenhuma tradução existe; diga isso no
README. Locales do site permanecem inglês, polonês, alemão e espanhol.

`CHANGELOG.md` não é traduzido, pela razão pela qual `release-notes.md` não é: ele é
o histórico de commits.

## Duas coisas que um locale não recebe { #two-things-a-locale-does-not-get }

As páginas de referência sob `docs/reference/` são geradas a partir de docstrings Python
pelo mkdocstrings. Traduzir um desses arquivos traduz sua prosa e seus
títulos; a documentação de símbolo gerada permanece em inglês, porque ela é lida
da fonte no momento da compilação. Isso é pretendido — diga isso na página em vez de
parafrasear as docstrings em uma segunda cópia que diverge.

`release-notes.md` mostra `CHANGELOG.md`, substituído no momento da compilação. Uma página de notas de versão
traduzida traduz o próprio enquadramento da página ao redor do marcador; as
entradas do changelog em si permanecem em inglês, porque elas são o histórico de commits.

## Pesquisando em polonês { #searching-in-polish }

lunr.js, que alimenta a pesquisa do site, não tem stemmer polonês, então a pesquisa em `/pl/`
corresponde a palavras inteiras em vez de radicais de palavra. Alemão e espanhol fazem stemming normalmente.
Não há nada para configurar — a compilação diz isso em seu log — mas vale
saber antes que alguém relate isso como um bug.

## O fluxo de trabalho { #the-workflow }

1. Copie a página em inglês para `<page>.<locale>.md`.
2. Traduza-a, mantendo a estrutura de títulos idêntica e fixando a âncora em inglês de cada
   título.
3. Verifique se todo link relativo ainda resolve. Um link para `../mcp.md` a partir de uma
   página traduzida resolve para o `mcp.md` traduzido automaticamente; um link
   escrito para `../mcp.pl.md` está errado e reprova a compilação.
4. `python3 scripts/check_docs_i18n.py --update <page>.<locale>.md` — o arquivo
   que você acabou de traduzir, e nenhum outro.
5. `make docs-build` — ele executa `--strict`, então um link morto o reprova.
6. `python3 scripts/check_docs_paragraphs.py` — o limite de parágrafo de 115 palavras
   se aplica em todo idioma, e uma tradução que funde dois parágrafos em inglês
   em um geralmente o dispara.

Alterar uma página em inglês é o mesmo loop a partir da outra ponta: altere-a, depois
ou retraduza as três traduções na mesma alteração, ou deixe-as e
deixe a barreira relatá-las — o que você não pode fazer é carimbar `--update` sobre elas.

## Resumo { #recap }

- Uma tradução é `<page>.<locale>.md` ao lado da página em inglês; URLs em inglês não se
  movem.
- Seu front matter registra a impressão digital do texto em inglês a partir do qual foi feita,
  e todo título fixa sua âncora em inglês.
- `scripts/check_docs_i18n.py` reprova `make lint` em uma tradução faltante, desatualizada ou órfã
  e em títulos que não se alinham, e o site marca uma
  página não traduzida ou desatualizada para o leitor.
- Código, comandos, chaves e caminhos permanecem inalterados. Substantivos do produto seguem o
  glossário acima, incluindo a exceção do console ucraniano; a prosa ao redor
  é traduzida.
- A redação de permissão e governança é exata, não aproximada.
