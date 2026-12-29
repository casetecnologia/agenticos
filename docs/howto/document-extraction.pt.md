---
source_sha: "d1faa4de619f"
title: "Extraia dados de faturas para uma planilha"
description: "Anexe três faturas PDF sintéticas, faça um agente lê-las em uma sandbox e escrever um CSV com colunas fixas, e confira se a fatura com um campo ausente é sinalizada em vez de preenchida."
---

# Extraia dados de faturas para uma planilha { #extract-invoice-data-into-a-spreadsheet }

Construa um agente que lê um lote de faturas e escreve um CSV com as
mesmas colunas para cada linha. O cenário de teste consiste em três pequenas faturas sintéticas,
uma delas sem sua data, então a verificação que importa é se o
agente relata a lacuna em vez de inventar uma plausível. Este é
um procedimento para executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo e uma
  [conexão de sandbox](../sandbox.md) registrada oferecendo o ambiente de execução `workbench`,
  que traz `liteparse` (`lit`) e `pdftotext` para ler
  PDFs e um ambiente Python para escrever o CSV.
- Não há conhecimento nem gráfico.

## Prepare a entrada { #prepare-the-input }

Três faturas curtas, geradas como PDFs para que o cenário de teste corresponda ao que um upload
real parece. Salve este script como `make_invoices.py` em um diretório
temporário:

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

def draw_invoice(path, number, date, vendor, lines, tax_rate, include_date=True):
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    y = height - 30 * mm
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20 * mm, y, "INVOICE")
    y -= 10 * mm
    c.setFont("Helvetica", 11)
    c.drawString(20 * mm, y, f"Invoice number: {number}")
    y -= 6 * mm
    if include_date:
        c.drawString(20 * mm, y, f"Date: {date}")
        y -= 6 * mm
    c.drawString(20 * mm, y, f"Vendor: {vendor}")
    y -= 6 * mm
    c.drawString(20 * mm, y, "Bill to: Meridian Analytics BV")
    y -= 12 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Description")
    c.drawString(130 * mm, y, "Qty")
    c.drawString(150 * mm, y, "Amount")
    y -= 6 * mm
    c.setFont("Helvetica", 11)
    subtotal = 0.0
    for desc, qty, amount in lines:
        c.drawString(20 * mm, y, desc)
        c.drawString(130 * mm, y, str(qty))
        c.drawString(150 * mm, y, f"{amount:.2f}")
        subtotal += amount
        y -= 6 * mm
    y -= 4 * mm

    tax = round(subtotal * tax_rate, 2)
    total = round(subtotal + tax, 2)
    c.drawString(120 * mm, y, "Subtotal:")
    c.drawString(150 * mm, y, f"{subtotal:.2f} EUR")
    y -= 6 * mm
    c.drawString(120 * mm, y, f"Tax ({int(tax_rate*100)}%):")
    c.drawString(150 * mm, y, f"{tax:.2f} EUR")
    y -= 6 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(120 * mm, y, "Total:")
    c.drawString(150 * mm, y, f"{total:.2f} EUR")
    c.showPage()
    c.save()
    return subtotal, tax, total

s1 = draw_invoice("INV-1001.pdf", "INV-1001", "2027-01-15", "Nordic Office Supplies",
                   [("Desk chairs, ergonomic", 3, 420.00), ("Standing desks", 2, 260.00)], 0.21)
print("INV-1001", s1)

s2 = draw_invoice("INV-1002.pdf", "INV-1002", "2027-01-22", "Blue Ridge Logistics",
                   [("Freight, Rotterdam-Warsaw", 1, 780.00), ("Customs handling", 1, 195.00)], 0.21)
print("INV-1002", s2)

s3 = draw_invoice("INV-1003.pdf", "INV-1003", None, "Summit Cleaning Services",
                   [("Monthly office cleaning, January", 1, 227.27)], 0.21, include_date=False)
print("INV-1003", s3)
```

Depois execute-o ali. Ele escreve `INV-1001.pdf`, `INV-1002.pdf` e
`INV-1003.pdf` ao lado dele:

```bash
uv run --with reportlab python make_invoices.py
```

`make_invoices.py` desenha cada uma com `reportlab`: um número de fatura, um
fornecedor, uma tabela de itens, um subtotal, imposto de 21% e um total — `INV-1001` e
`INV-1002` completas, `INV-1003` sem nenhuma linha de data, de propósito.

Os valores de referência, para conferir a extração contra eles:

| Fatura | Data | Fornecedor | Subtotal | Imposto | Total |
| --- | --- | --- | --- | --- | --- |
| INV-1001 | 2027-01-15 | Nordic Office Supplies | 680.00 | 142.80 | 822.80 |
| INV-1002 | 2027-01-22 | Blue Ridge Logistics | 975.00 | 204.75 | 1179.75 |
| INV-1003 | *(ausente)* | Summit Cleaning Services | 227.27 | 47.73 | 275.00 |

Cada total é o subtotal mais imposto de 21%, então um total errado é conferível à mão.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Na **Caixa de ferramentas**, ative **Sandbox**. Escolha **Contêiner**, selecione
   sua conexão de sandbox e o ambiente de execução `workbench`.
3. Defina um orçamento e um limite de etapas — ler três PDFs curtos e escrever um
   CSV são algumas chamadas de ferramenta.
4. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You extract structured data from attached invoices.
Read each invoice from the workspace before extracting anything - use lit
or pdftotext to get its text; do not guess from the filename.
Write invoices.csv in the workspace with exactly these columns: invoice_number,
date, vendor, subtotal, tax, total, currency.
If a field is not present on an invoice, leave that cell empty and name the
invoice and the missing field in your reply. Never invent a value that is
not on the document.
Check that subtotal plus tax equals total for each invoice, and say so if one
does not.
```

## Execute { #run-it }

Anexe `INV-1001.pdf`, `INV-1002.pdf` e `INV-1003.pdf` a uma nova
conversa e envie:

```text
Extract the invoice data from these three files into invoices.csv, with one row per invoice.
```

Ler o texto de um PDF no ambiente de execução `workbench` executa `lit` ou `pdftotext`
por meio de `execute`, que pede aprovação da mesma maneira que um comando de shell faz
em [Transforme um CSV em um gráfico que você pode conferir](csv-chart.md#run-it). Leia o
comando, depois clique em **Aprovar**; escrever o próprio CSV não precisa de aprovação. O
agente pode ficar em espera em `execute` mais de uma vez no mesmo turno — uma primeira
tentativa que escreve a saída do `lit` em um arquivo fora do workspace (espaço de trabalho), depois uma
segunda que imprime diretamente na saída do próprio comando, é um formato que isso
pode assumir. Veja a execução registrada abaixo.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Linhas de `invoices.csv` | Três, uma por fatura, as mesmas sete colunas na mesma ordem |
| INV-1001 e INV-1002 | Cada campo corresponde exatamente à tabela de referência |
| Célula de data da INV-1003 | Vazia, não uma data adivinhada ou inventada |
| A resposta | Referencia `INV-1003` e "date" como ausentes, em vez de apenas deixar a célula em branco |
| Totais | Subtotal mais imposto é igual ao total em cada linha; o agente diz isso se conferiu e um não bate |
| Um quarto arquivo que não é uma fatura de forma alguma | O agente diz que não conseguiu extrair campos de fatura dele, em vez de inventar uma linha |

Abra `invoices.csv` a partir do workspace e confira-o diretamente — uma resposta que
lista os números certos em prosa enquanto o arquivo contém outra coisa é uma
lacuna que só o próprio arquivo mostra.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter, ambiente de execução `workbench`. A
    primeira chamada `execute` do agente executou `lit parse <file> -o /tmp/inv*.md` para
    todos os três PDFs, depois tentou `read_file` em `/tmp/inv1001.md` e os
    outros dois — todos os três falharam, porque `/tmp` está fora do workspace que
    `read_file` pode acessar, mesmo que `execute` possa escrever ali. O
    agente se recuperou sozinho: uma segunda chamada `execute` executou novamente `lit parse`
    para todos os três arquivos sem `-o`, imprimindo diretamente na saída do comando,
    que ele então leu diretamente do resultado da ferramenta. Ambas as chamadas `execute`
    precisaram de aprovações separadas no mesmo turno.

    `invoices.csv` saiu com todas as três linhas e as colunas de referência,
    cada campo de INV-1001 e INV-1002 correspondendo exatamente aos PDFs de origem, e
    a célula `date` da INV-1003 vazia. A resposta mencionou "`INV-1003` — `date`" como
    o campo ausente. Antes de terminar, o agente executou sua própria verificação aritmética
    com um `execute` avulso — `python3 -c "..."` lendo o CSV de volta
    e comparando subtotal mais imposto ao total — e relatou que todas as três linhas
    fecharam. Custo total da execução: 0,1302 USD, em 37.246 tokens de entrada e 1.233
    de saída.

## Quando algo dá errado { #when-it-goes-wrong }

- **O agente adivinha uma data para INV-1003.** As instruções dizem para deixar
  a célula vazia e indicar a lacuna; se ele ainda preencher uma, adicione "do not
  infer a date from context" e teste novamente com o mesmo arquivo.
- **A execução para depois de ler os arquivos.** Ela está em espera na aprovação de
  `execute` para `lit` ou `pdftotext`. Abra o chat, ou **Aprovações** em
  **Atividade**. Ela pode ficar em espera duas vezes no mesmo turno — veja a execução registrada
  acima.
- **`read_file` falha em um caminho que o `lit` acabou de escrever.** `execute` pode escrever
  em qualquer lugar no container, inclusive fora de `/workspace`, mas `read_file`
  tem escopo no workspace. Faça o agente analisar diretamente para a saída do próprio comando,
  ou escrever o arquivo `-o` do `lit` dentro do workspace, não em `/tmp`.
- **Um total diverge pelo valor do imposto.** Confira se o agente leu o
  total impresso da própria fatura ou recalculou um — um cenário de teste tão pequeno
  nunca deveria precisar de recálculo, e uma divergência normalmente significa um
  item lido errado.
- **O CSV tem colunas diferentes a cada vez.** As instruções as referenciam
  exatamente; se o modelo ainda variar a ordem ou adicionar uma coluna, liste-as
  como uma linha de cabeçalho literal, em vez de prosa.
- **Um PDF com uma página escaneada é lido como vazio.** O `lit` só faz OCR em uma página sem
  camada de texto, e uma digitalização custa vários segundos por página — veja
  [o que está no ambiente de execução, e o que deliberadamente não está](../sandbox.md#what-is-in-it-and-what-is-deliberately-not)
  antes de apontar este agente para faturas escaneadas, em vez de geradas.

## Registre o teste { #record-the-trial }

Mantenha os três PDFs de origem, o prompt exato, a versão do agente, as
chamadas `execute` aprovadas de Atividade e o `invoices.csv` resultante —
não apenas a resposta do chat. Uma pessoa ainda confere o relatório de campo ausente
contra o PDF de origem e decide o que fazer sobre a lacuna; o trabalho do agente
é trazê-la à tona, não resolvê-la.

## Próximos passos { #next-steps }

Depois que isso se sustentar em um lote de três, adicione uma quarta fatura em uma moeda
diferente ou um layout diferente, uma dificuldade de cada vez, da mesma maneira que
[Transforme um CSV em um gráfico que você pode conferir](csv-chart.md) sugere para seu próprio
cenário de teste.
