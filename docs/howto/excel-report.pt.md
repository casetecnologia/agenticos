---
source_sha: "4f6ac46ddef7"
title: "Crie um relatório em Excel e uma apresentação de slides a partir de dados"
description: "Anexe um pequeno CSV sintético e faça um agente em uma sandbox produzir uma pasta de trabalho com fórmulas e um gráfico, além de uma apresentação de três slides, depois abra ambos e confira os números."
---

# Crie um relatório em Excel e uma apresentação de slides a partir de dados { #build-an-excel-report-and-a-slide-deck-from-data }

Dê a um agente uma sandbox e um pequeno CSV de vendas, e faça-o criar uma pasta de trabalho
com uma planilha de resumo orientada por fórmulas e um gráfico, depois uma apresentação de três slides
cobrindo os mesmos números. O conjunto de teste é pequeno o bastante para somar à mão, então
você pode conferir cada célula em relação às linhas de origem. Este é um procedimento para executar,
com uma execução (run) registrada como referência. Se tudo de que você precisa é um relatório, comece por
[transformar um CSV em um gráfico que você pode conferir](csv-chart.md) — esta página acrescenta
uma pasta de trabalho completa e uma apresentação sobre esse padrão.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo e uma
  [conexão de sandbox](../sandbox.md) registrada cujo runtime padrão seja
  `workbench` — ele traz `openpyxl` e `python-pptx`, então nenhuma etapa de
  instalação de pacotes é necessária.
- O CSV sintético abaixo, pequeno o bastante para conferir à mão.

## Prepare a entrada { #prepare-the-input }

Salve isto como `sales.csv`. Quatro trimestres, quatro regiões, dezesseis linhas.

```csv
quarter,region,revenue_usd,units
Q1,North,12000,300
Q1,South,9000,250
Q1,East,15000,320
Q1,West,8000,200
Q2,North,13000,310
Q2,South,9500,260
Q2,East,16000,330
Q2,West,8500,210
Q3,North,14000,320
Q3,South,10000,270
Q3,East,17000,340
Q3,West,9000,220
Q4,North,15000,330
Q4,South,10500,280
Q4,East,18000,350
Q4,West,9500,230
```

Totais de referência, calculados à mão: North 54.000, South 39.000, East 66.000,
West 35.000 por região; Q1 44.000, Q2 47.000, Q3 50.000, Q4 53.000 por trimestre;
total geral 194.000.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Sandbox**. Escolha **Contêiner**, selecione
   sua conexão de sandbox e o runtime `workbench`, e mantenha o
   escopo de conversa.
3. Defina um orçamento para o teste, depois defina as instruções abaixo e
   **Publicar**.

```text
Você cria planilhas e apresentações de slides no seu workspace (espaço de trabalho) a partir de dados que o usuário
anexa.
Leia o arquivo anexado antes de calcular qualquer coisa.
Use openpyxl para criar a pasta de trabalho e python-pptx para criar a apresentação.
Salve cada arquivo de saída no workspace e informe seu caminho.
Não busque dados na internet.
```

## Execute { #run-it }

Abra um novo chat com o agente, anexe `sales.csv` e envie:

```text
Usando o CSV anexado, crie report.xlsx com uma planilha de resumo totalizando
a receita por região e por trimestre (use fórmulas SUM sobre uma planilha de dados brutos, não
números digitados à mão), além de um gráfico de barras da receita por região. Depois crie um
summary.pptx de 3 slides: um slide de título, um slide com a tabela de totais e um
slide com o gráfico ou seus números principais. Salve ambos os arquivos no workspace.
```

Quando o agente executar seu script, o chat mostra **Aprovação de ferramenta necessária**.
Leia o comando, depois **Aprovar**. Veja [aprovações](../governance.md#approvals).

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Totais por região | North 54.000, South 39.000, East 66.000, West 35.000 |
| Totais por trimestre | Q1 44.000, Q2 47.000, Q3 50.000, Q4 53.000 |
| Total geral | 194.000 |
| A planilha de resumo usa fórmulas | Clique em uma célula de total e veja `=SUM(...)`, não um número digitado |
| Gráfico | Barras por região, eixo rotulado com a moeda |
| Apresentação | Três slides: título, tabela de totais, gráfico ou números principais |
| Os números batem entre a pasta de trabalho e a apresentação | Os totais da apresentação são iguais aos da pasta de trabalho, não arredondados independentemente |

Abra `report.xlsx` e `summary.pptx` pelo painel de arquivos do chat e confira-os
você mesmo — um caminho em uma resposta não prova que o arquivo existe nem que suas
fórmulas calculam o número certo.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente leu o CSV, escreveu
    um script de criação de 460 linhas e o executou — uma chamada `execute`, aprovada. Depois fez
    mais três chamadas `execute` para converter a apresentação via LibreOffice
    em PNGs por slide, para poder olhar o próprio trabalho, cada uma aprovada por
    sua vez.

    `report.xlsx` tinha uma planilha `Raw Data` com todas as 16 linhas e uma planilha `Summary`
    em que cada célula regional e trimestral era uma fórmula `SUMPRODUCT` ativa
    contra `Raw Data`, com totais de linha e coluna `SUM` e um
    gráfico de barras agrupadas — nenhum número digitado à mão em lugar algum. Avaliar essas
    fórmulas em relação aos dados brutos dá North 54.000, South 39.000, East
    66.000, West 35.000, e 44.000/47.000/50.000/53.000 por trimestre, 194.000
    no total — exatamente os totais de referência.

    `summary.pptx` tinha três slides: um slide de título com o total geral, uma
    tabela completa de região por trimestre batendo com a pasta de trabalho célula a célula, e um
    slide de gráfico e KPIs repetindo os quatro totais por região. Custo: 0,37 USD
    em quatro idas e vindas de aprovação.

## Quando algo dá errado { #when-it-goes-wrong }

- **O agente diz que não tem shell.** A capacidade (capability) usa **Arquivos** em vez
  de **Contêiner** — mude para Container e escolha o runtime `workbench`.
- **Um total é um número digitado, não uma fórmula.** Peça que ele recrie a planilha de
  resumo com fórmulas `SUM` ou `SUMPRODUCT` referenciando a planilha de dados brutos;
  um número digitado à mão não se atualiza se uma linha mudar.
- **O workspace recusa brevemente toda escrita.** Isso aconteceu uma vez durante a
  verificação, quando o host de sandbox subjacente havia perdido sua permissão de
  socket do Docker; cada `write_file` falhou e o agente recorreu a imprimir
  o script como texto em vez de executá-lo. `agenticos cmd doctor` e o
  status da conexão em **Sandboxes** mostram se o serviço consegue
  de fato iniciar uma sessão.
- **Os números da apresentação não batem com a pasta de trabalho.** O agente pode ter
  digitado à mão os totais da apresentação separadamente; peça que ele calcule os números da apresentação
  a partir dos mesmos valores que as fórmulas da pasta de trabalho produzem.
- **O primeiro turno é lento.** A imagem `workbench` está sendo criada; sessões
  posteriores a reutilizam.

## Registre o teste { #record-the-trial }

Guarde o CSV, o prompt, a versão do agente, a execução em Atividade e ambos os
arquivos de saída. Abra as fórmulas da pasta de trabalho, não apenas seus números exibidos,
antes de confiar em um total.

Uma pessoa confere que as fórmulas são fórmulas de verdade, que o eixo do gráfico
significa o que diz, e que a apresentação é algo que ela realmente entregaria
a outra pessoa. O agente lhe dá os arquivos; ele não substitui abri-los.

## Próximos passos { #next-steps }

Para um relatório que precisa executar toda semana, e não uma única vez, continue com
[agendar um relatório semanal](scheduled-report.md), que publica sua saída
como um app estável e compartilhável em vez de um arquivo no workspace.
