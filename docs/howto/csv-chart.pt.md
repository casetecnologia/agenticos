---
source_sha: "c2f42c5e922e"
title: "Transforme um CSV em um gráfico que você pode conferir"
description: "Anexe um pequeno arquivo sintético de vendas, deixe o agente calculá-lo e plotá-lo em uma sandbox, e reconcilie cada número com as linhas de origem."
---

# Transforme um CSV em um gráfico que você pode conferir { #turn-a-csv-into-a-chart-you-can-check }

Dê a um agente um pequeno arquivo de vendas e peça totais mensais, um gráfico e o script que os produziu. O cenário de teste é pequeno o bastante para somar à mão, então cada número que o agente relata pode ser conferido contra as linhas de origem. Este é um procedimento para executar, com uma execução (run) registrada como referência. Ele não mede precisão nos seus próprios dados.

## Prepare a entrada { #prepare-the-input }

Use uma [instalação em execução](../install.md) com um perfil de modelo. Salve isto como `sales.csv`:

```csv
month,product,revenue_eur
2026-01,A,120
2026-01,B,80
2026-02,A,150
2026-02,B,100
2026-03,A,90
2026-03,B,110
```

Os números são inventados. Os totais de referência são 200 EUR para janeiro, 250 para fevereiro e 200 para março, 650 no total, a partir de seis linhas de dados.

## Confira a sandbox { #check-the-sandbox }

O agente lê o arquivo e executa seu script em um container. Isso precisa do serviço de sandbox e de uma conexão registrada:

- `make dev` e o perfil `sandbox` do Docker Compose iniciam o serviço. Veja [instalar](../install.md).
- **Sandboxes → Adicionar conexão** o registra para a organização. A conexão oferece o ambiente de execução `workbench`, que tem `pandas` e `matplotlib`. Veja [a sandbox](../sandbox.md#which-environments-an-agent-may-ask-for).
- `agenticos cmd doctor` relata se cada conexão registrada responde com um ambiente de execução.

A primeira sessão constrói a imagem `workbench`, cerca de 2 GB. Reserve um minuto ou dois para o primeiro turno em um host novo.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Na **Caixa de ferramentas**, ative **Sandbox**. Escolha **Contêiner**, não **Arquivos**: o workspace (espaço de trabalho) Arquivos não tem shell, então o agente não pode executar um script. Selecione a conexão e o ambiente de execução `workbench`, e mantenha o escopo de conversa.
3. Ative **Gráficos**. Ele desenha números que o agente já tem, então o gráfico mostra o que o script calculou.
4. Defina um orçamento e um limite de etapas para o teste. A execução registrada usou 25 etapas e custou cerca de 0,11 USD.
5. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You analyse CSV files the user attaches.
Read the file from the workspace before calculating anything.
Show the totals as a table and state the number of rows you read.
Draw charts with create_chart from numbers you computed.
Save any code and output files in the workspace and give their paths.
Do not fetch data from the internet.
```

## Execute { #run-it }

Abra um novo chat com o agente, anexe `sales.csv` e envie:

```text
Sum revenue_eur by month. Return the totals as a table, draw a bar chart of them, and save the calculation script and a PNG of the chart in the workspace.
```

O anexo é escrito no workspace em `uploads/`, e a mensagem diz ao agente onde. [Processamento de arquivos](../file-processing.md) descreve o roteamento.

Quando o agente quer executar seu script, o chat mostra **Aprovação de ferramenta necessária**. Executar um comando de shell é um efeito colateral, então por padrão uma pessoa o aprova. Leia o comando, depois clique em **Aprovar**. A execução continua de onde parou. Para pular isso para um agente de teste confiável, altere a configuração de aprovação de `execute` no Builder (construtor). Veja [aprovações](../governance.md#approvals).

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Totais mensais na resposta, na saída do script e no gráfico | 200, 250 e 200 EUR, em ordem de mês |
| Total geral | 650 EUR |
| Linhas lidas | 6 |
| Gráfico | Barras começam em zero, o eixo referencia a unidade |
| Workspace | O script e o PNG existem e abrem |
| A mesma mensagem sem arquivo anexado | O agente diz que o arquivo está ausente, e não inventa dados |

Compare cada número com as linhas de origem, não com o próprio resumo da resposta. Depois abra o workspace a partir do painel de arquivos do chat. Abra o próprio PNG e leia o script. Um caminho em uma resposta não prova que o arquivo existe.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente chamou `read_file` no upload, `write_file` para `analysis/revenue_by_month.py`, depois `execute`, que ficou em espera para aprovação. Depois da aprovação, o script imprimiu os três totais, `Total rows read : 6` e `Grand total (€) : 650`. `create_chart` desenhou 200, 250 e 200. O workspace continha o script e um PNG de 1050×600. Custo: 0,115 USD.

    A resposta final deu os totais em prosa e listou os arquivos salvos, mas não repetiu a tabela nem a contagem de linhas. Esses estavam na saída do script. Sem um arquivo, o agente listou um workspace vazio e pediu o CSV.

## Quando algo dá errado { #when-it-goes-wrong }

- **O agente diz que não tem shell.** A capacidade (capability) usa **Arquivos** em vez de **Contêiner**.
- **O primeiro turno aguarda muito tempo.** A imagem `workbench` está sendo construída. Sessões posteriores a reutilizam.
- **A execução para depois que o agente escreve seu script.** Ela está aguardando aprovação de `execute`. Abra o chat, ou a aba **Aprovações** em **Atividade**.
- **Um erro de conexão informa a sandbox.** Execute `agenticos cmd doctor`, depois confira a conexão em **Sandboxes**.
- **Um total está errado.** Leia o script antes de alterar o prompt. Um erro de cálculo e um ambiente de execução ausente são problemas diferentes, e os resultados de ferramenta em Atividade mostram qual aconteceu.

## Registre o teste { #record-the-trial }

Mantenha o CSV exato, o prompt, a versão do agente, o perfil de modelo, a execução em Atividade, o script e o PNG. Mantenha também execuções com falha. Se você publicar o resultado, diga que os dados são sintéticos e mostre o bastante da tabela para conferir o gráfico.

Uma pessoa aprova o comando, compara os totais com a fonte e abre os arquivos. O agente não substitui essa verificação. Ele lhe dá tudo de que você precisa para fazê-la rapidamente.

Depois que isto funcionar, adicione uma dificuldade de cada vez: um valor ausente, um mês repetido ou uma segunda moeda. Cada uma mostra como o agente lida com dados que não somam de forma limpa. Para repetir o relatório em um agendamento, continue com [agende um relatório semanal](scheduled-report.md).
