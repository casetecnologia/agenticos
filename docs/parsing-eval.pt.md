---
source_sha: "fdb7c346af62"
title: Benchmark de análise
description: 126 PDFs, de prosa simples a digitalizações, arquivos quebrados e desenhos hostis, analisados por PyMuPDF e LiteParse e pontuados nas suas palavras, ordem, títulos, listas e tabelas, com uma linha de base à qual o CI mantém toda mudança.
---

# Benchmark de análise { #parsing-benchmark }

O que uma base de conhecimento pode encontrar é o que o seu analisador leu. Uma palavra dividida em duas, uma
coluna lida transversalmente, uma tabela achatada num parágrafo ou uma página perdida para uma falha
passam todos despercebidos até que uma busca não encontre. Portanto, há um benchmark de PDFs com
conteúdo conhecido, e um harness (ambiente de execução de testes) que analisa cada um da forma como um upload faz e
pontua o que volta, em `evals/parsing/`. Nenhum modelo é chamado: ele mede a
análise, não uma resposta, de modo que leva minutos e não tem custo, e executa no CI.

Ele começou com os acompanhamentos do trabalho de ingestão de PDF
([#3993](https://github.com/vstorm-co/agenticos/issues/3993)). O
[corpus de PDF](testing.md#the-pdf-corpus) afirma trechos exatos de documentos que ferramentas reais
exportaram; este benchmark mede muitos mais documentos com números, de modo que uma
mudança que lê um tipo de PDF melhor e outro pior aparece nos dois lados — melhora e piora.

## Os documentos { #the-documents }

`evals/parsing/pdf/` contém 126 PDFs, todos inventados para o benchmark. A maioria é
escrita a partir de uma descrição (`spec.py`) por vários produtores, de modo que as mesmas palavras
e estrutura chegam da forma como ferramentas diferentes as escrevem:

| Produtor | Como o PDF é feito |
|---|---|
| `story` | O escritor HTML do PyMuPDF, como um gerador de relatórios faria |
| `chrome` | Chrome imprimindo o mesmo HTML (marcadores vetoriais, as suas próprias fontes) |
| `writer` | LibreOffice Writer exportando um `.docx` construído a partir da descrição |
| `scan` | Um deles renderizado em pixels, com ruído, uma inclinação ou uma camada OCR |
| `draw` | Construído à mão com PyMuPDF, para o que nenhum produtor gera sob demanda |
| `raw` | Bytes que nem sequer são um PDF |

| Categoria | Casos | O que contêm |
|---|---|---|
| `text` | 13 | Prosa, tamanhos, tipografia, polonês, alemão, grego e russo, CJK e escritas da direita para a esquerda |
| `headings` | 3 | Quatro níveis de título |
| `lists` | 3 | Marcadores, números e três níveis de aninhamento |
| `formatting` | 3 | Negrito, itálico, links, avisos em vermelho e destaques |
| `layout` | 7 | Duas e três colunas, um relatório longo |
| `tables` | 30 | Grade, apenas regras, sem linhas, zebra, células mescladas e vazias, larga, longa, legendas |
| `pictures` | 5 | Imagens com legendas, uma grade delas |
| `vectors` | 4 | Um fluxograma, um gráfico de barras, decoração, cinco mil pequenas marcas |
| `scans` | 6 | Limpa, ruidosa, uma tabela, duas colunas, uma camada de texto, metade digitalizada |
| `robustness` | 17 | Criptografado, truncado, um xref quebrado, rotacionado, formulários, fontes Symbol, A0, um cartão de visita, não um PDF |
| `scale` | 1 | Duzentas páginas curtas |
| `hard` | 34 | O que as pessoas realmente enviam, listado abaixo |

Os casos `hard` são os que quebram analisadores: títulos com espaçamento entre letras,
linhas hifenizadas, caracteres de largura zero dentro de palavras, subscritos e sobrescritos, uma
tabela em paisagem, colunas que uma tabela interrompe, slides, uma fatura, texto branco numa
faixa escura, um fluxo de conteúdo desenhado ao contrário, palavras desenhadas em ordem embaralhada, texto
desenhado um caractere de cada vez, uma marca d'água e um carimbo, texto sobre uma foto, texto
fora da caixa de corte, objetos de formulário aninhados, um fluxo que informa um comprimento falso,
páginas em branco, uma página de cabeça para baixo, uma camada OCR sobre uma página nascida digital, dois
mil rótulos de mapa, e um relatório monoespaçado disposto com espaços.

`cases.py` e `hard.py` guardam o gabarito de cada caso: o seu texto em ordem de leitura, os seus
títulos, listas e tabelas, sobre quantas imagens o descritor deve ser consultado,
o que pode ser lido ou deixado de fora (os rótulos de um gráfico), o que nunca deve chegar ao índice
(um endereço `javascript:`), e se o PDF deve ser lido ou recusado.

## Os executores { #the-runners }

Cada PDF passa por `DocumentProcessor.process_file`, o caminho que um upload toma,
com um descritor que responde `A picture.` e conta quantas vezes foi consultado. Cada
análise executa num processo filho com um prazo, de modo que uma falha em código nativo ou um travamento
resulta em um único caso falhado, em vez de encerrar a execução inteira, e a memória medida é a dessa análise.

| Executor | Analisador |
|---|---|
| `pymupdf` | PyMuPDF, OCR desligado (o seu OCR é um modelo de visão) |
| `liteparse` | LiteParse, OCR desligado |
| `liteparse-ocr` | LiteParse com o seu próprio Tesseract |

O executor OCR lê o modelo em inglês de `tessdata_fast` 4.1.0, aquele que o
`tesseract-ocr-eng` do Debian e o `tesseract` do Homebrew instalam. O harness o busca uma vez
do GitHub para `evals/parsing/tessdata/` e verifica o seu SHA-256, de modo que toda máquina
pontua OCR com o mesmo modelo.

## O que é medido { #what-is-measured }

Toda medida é uma proporção entre 0 e 1, exceto o erro de imagem, e é computada
sobre palavras, ignorando maiúsculas e minúsculas, de modo que o markdown em torno delas nunca conta a favor ou contra um
analisador.

| Medida | O que ela diz |
|---|---|
| resultado | `ok` (texto voltou), `refused` (um `ValueError` ou `RuntimeError` enunciado), `crash` (qualquer outra exceção) ou `timeout`. Uma falha ou um timeout sempre falha |
| `content_f1` | Precisão e revocação das palavras da análise contra as do documento. Revocação é texto perdido; precisão é texto inventado ou sobrando |
| `order` | Um menos a distância de edição entre as duas sequências de palavras, as palavras extras da análise deixadas de fora |
| `heading_f1`, `heading_level` | As palavras das linhas de título, e a proporção encontrada no nível certo |
| `list_f1`, `list_depth` | As palavras dos itens de lista, e a proporção encontrada na profundidade certa |
| `table_cell_f1`, `table_rows` | As palavras das células, e a proporção de linhas lidas como uma linha com as células certas nas suas colunas, uma célula vazia mantendo o seu lugar |
| `picture_error` | Quantas imagens a mais ou a menos foram enviadas ao descritor |

Os três F1s são pontuados em todo caso que pontua estrutura, inclusive um sem
títulos, listas ou tabelas: ali o conjunto esperado está vazio, de modo que prosa lida como
itens de lista ou um bloco de código emoldurado lido como tabela pontua 0. As medidas de nível, profundidade e
linha precisam de algo com que comparar e são deixadas de fora.

## Executando { #running-it }

```bash
make eval-parsing                                   # every runner, a report in results/
make eval-parsing-check                             # the same, failing on a regression
EVAL_ARGS="--runner pymupdf --case table" make eval-parsing
```

Uma execução leva cerca de cinco minutos em doze núcleos. Ela imprime uma tabela por executor e
categoria, e escreve o relatório inteiro, uma linha por análise, em
`evals/parsing/results/` como Markdown e JSON. `generate.py` escreve os PDFs novamente;
um caso cujo produtor não está instalado (Chrome, LibreOffice) mantém o seu PDF versionado.

## A trava { #the-gate }

`evals/parsing/baseline.json` armazena o resultado e as medidas de toda análise.
`make eval-parsing-check` falha em caso de crash ou timeout, num resultado diferente de
um que a linha de base passou, numa métrica que deixou de ser coletada, e em qualquer medida abaixo do seu
valor armazenado por mais de 0,005 (0,03 para o executor OCR, cujos últimos dígitos podem
diferir entre máquinas). Uma imagem a mais enviada ao descritor também falha. Um caso
que a linha de base ainda não contém falha até ser acrescentado, de modo que um novo caso é olhado uma vez
antes de proteger qualquer coisa.

O job `parsing-eval` no CI executa a verificação em todo pull request que pode mudar
o backend. Uma mudança que move uma análise de propósito faz commit da nova linha de base junto
com ela, escrita por `EVAL_ARGS=--update-baseline make eval-parsing`, e é pelo diff do
`baseline.json` que se revisa o que mudou.

`backend/tests/test_parsing_eval.py` mantém o próprio harness no seu contrato: a
aritmética, a trava, e que todo caso tem o seu PDF e a sua entrada de linha de base.

## Onde os analisadores estão { #where-the-parsers-stand }

Todas as 378 análises dão o resultado esperado pelo gabarito, e nenhuma falha. As médias
sobre todo caso:

| Executor | conteúdo | ordem | títulos | listas | células de tabela | linhas de tabela |
|---|---|---|---|---|---|---|
| `pymupdf` | 0,999 | 0,995 | 0,640 | 0,932 | 0,763 | 0,762 |
| `liteparse` | 0,994 | 0,987 | 0,977 | 0,534 | 0,970 | 0,956 |
| `liteparse-ocr` | 0,993 | 0,980 | 0,977 | 0,534 | 0,970 | 0,956 |

Quando as médias ficam aquém, a causa é conhecida:

- **PyMuPDF** lê títulos a partir das tags de um PDF ou do seu esboço, nunca do tamanho
  do tipo, de modo que os PDFs `story` sem tags não apresentam títulos. Ele encontra uma tabela pelas suas
  linhas, de modo que uma tabela desenhada apenas com regras ou sem linhas de forma alguma, uma fatura
  entre elas, é lida como texto.
- **LiteParse** escreve os itens de uma lista Chrome como um parágrafo, lê uma
  página nascida digital com uma camada OCR invisível sobre ela duas vezes, cola rótulos de mapa
  que ficam próximos, e lê, atravessando a tabela, duas colunas que ela
  interrompe.
- **OCR** mantém as palavras de uma digitalização ruidosa ou de duas colunas, mas nem sempre a sua ordem.
- **Todo analisador** descarta o título no topo de cada página do
  caso de duzentas páginas, `Entry 1`, `Entry 2` e assim por diante: uma linha que se repete de
  página em página com apenas o seu número mudando parece um cabeçalho recorrente,
  e a regra de texto recorrente a remove.
