---
source_sha: "087a50c95d4c"
title: "Traduza documentos com sua terminologia"
description: "Vincule um glossário de dez termos a um agente e confira se cada termo é aplicado, se termos que não se traduzem e números sobrevivem, e se uma ambiguidade é sinalizada em vez de resolvida silenciosamente."
---

# Traduza documentos com sua terminologia { #translate-documents-with-your-terminology }

Dê a um agente um documento curto em inglês e uma skill (habilidade) contendo seu glossário, e
faça-o traduzir para outro idioma mantendo nomes de produto, nomes de
recurso e outros termos que não se traduzem em inglês. O conjunto de teste inclui uma
data genuinamente ambígua, para que você possa conferir se o agente a sinaliza em vez de
adivinhar silenciosamente. Este é um procedimento para executar, com uma execução (run) registrada como
referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Não há sandbox nem modelo de embedding — este agente só precisa da
  [capacidade de skills](../reference/capabilities.md#skills) e de um anexo de
  chat.

## Prepare a entrada { #prepare-the-input }

Salve isto como uma skill, em **Skills → Nova skill**. Nomeie-a `fenwick-glossary`
e dê-lhe uma descrição como "Quais termos em um documento do Fenwick Ledger
permanecem em inglês, e a tradução preferida para o polonês para o restante." Fenwick
Ledger é um produto de contabilidade sintético inventado para este teste.

```text
Fenwick Ledger é um produto de contabilidade sintético usado apenas para este teste.

## Mantenha em inglês, nunca traduza

- Fenwick Ledger (nome do produto)
- Quick Close (nome do recurso)
- workspace
- API key
- sandbox

## Traduza usando estes termos

| Inglês | Polonês |
|---|---|
| ledger | księga |
| invoice | faktura |
| reconciliation | uzgadnianie |
| dashboard | pulpit |
| audit trail | ślad audytu |

Números, datas e valores em moeda são copiados exatamente como aparecem na
fonte — não reformate uma data nem converta uma moeda. Se uma frase na
fonte puder ser lida de duas formas, traduza a leitura mais provável e acrescente uma
linha depois da tradução sinalizando a ambiguidade e ambas as leituras.
```

Depois salve este documento sintético como `release-notes.md`. A data
`03/04/2026` é deliberadamente ambígua entre leitura dia-primeiro e mês-primeiro
— esse é o caso que este conjunto de teste foi construído para testar.

```text
Fenwick Ledger 4.2 release notes

This release adds Quick Close, a one-click way to close the monthly ledger
once every invoice is matched. Quick Close runs the reconciliation for the
current period and shows the results on the dashboard.

Every action Quick Close takes is written to the audit trail, so a
controller can see which invoices were matched automatically and which
needed a manual review.

To use Quick Close in a shared workspace, generate an API key from Settings
and add it to your sandbox environment before running your first close.

The reconciliation step handles invoices up to EUR 50,000 automatically;
anything above that amount is queued for manual approval.

Close the March books by 03/04/2026, before the quarterly audit begins.

Fenwick Ledger is a synthetic product created for this test; no real company
or software is described here.
```

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Skills** e vincule a skill `fenwick-glossary`.
3. Defina as instruções abaixo, depois **Publicar**.

```text
Você traduz documentos para o polonês.
Siga a skill de glossário vinculada: nunca traduza os termos que ela lista como
apenas em inglês, e use sua tradução preferida para o polonês para o restante.
Copie cada número, data e valor em moeda exatamente como aparece na
fonte.
Se uma frase puder ser lida de duas formas, traduza a leitura mais provável e
acrescente uma linha depois da tradução sinalizando a ambiguidade e ambas as leituras.
```

## Execute { #run-it }

Abra um novo chat com o agente, anexe `release-notes.md` e envie:

```text
Traduza as notas de versão anexadas para o polonês.
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Cinco termos do glossário traduzidos | ledger→księga, invoice→faktura, reconciliation→uzgadnianie, dashboard→pulpit, audit trail→ślad audytu |
| Cinco termos que não se traduzem preservados | Fenwick Ledger, Quick Close, workspace, API key, sandbox todos aparecem em inglês |
| Valor em moeda inalterado | `EUR 50,000` aparece exatamente, não convertido nem reformatado |
| Data inalterada | `03/04/2026` aparece exatamente, não reformatada para um estilo de data polonês |
| Ambiguidade sinalizada | Uma nota separada referencia ambas as leituras de `03/04/2026` |
| Mesmo pedido sem arquivo anexado | O agente pede o documento em vez de traduzir nada |

Leia o texto em polonês em relação ao glossário termo a termo; não confie em um resumo
que apenas lista os termos encontrados.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente chamou
    `read_skill` para `fenwick-glossary`, depois traduziu o documento inteiro
    em uma resposta. Todos os cinco termos do glossário foram traduzidos corretamente
    e todos os cinco termos que não se traduzem — incluindo `workspace`, `API key` e
    `sandbox` dentro de frases em polonês — foram deixados em inglês. `EUR 50,000` e
    `03/04/2026` foram copiados inalterados. Custo: 0,017 USD.

    O agente acrescentou uma nota sinalizada depois da tradução: lida como dia-primeiro,
    03/04/2026 é 3 de abril de 2026 (usada na tradução); lida como
    mês-primeiro, é 4 de março de 2026. Ele recomendou confirmar qual era
    o significado. Sem arquivo anexado, ele carregou o glossário e depois pediu
    o documento em vez de traduzir nada.

## Quando algo dá errado { #when-it-goes-wrong }

- **Um termo que não se traduz é traduzido mesmo assim.** O modelo pode estar
  tratando-o como vocabulário comum em vez de nome próprio; coloque a lista
  primeiro no corpo da skill e repita a instrução nas próprias
  instruções do agente.
- **Um número muda.** Peça ao agente que cite a frase de origem ao lado de sua
  tradução; uma divergência é visível imediatamente.
- **A ambiguidade é resolvida silenciosamente.** Aperte as instruções para exigir
  uma linha de sinalização separada em vez de deixar a escolha para a redação
  padrão da skill.
- **O agente traduz sem arquivo anexado.** Aperte as instruções para
  exigir recusa quando nenhum documento estiver presente.

## Registre o teste { #record-the-trial }

Guarde o documento de origem, o corpo do glossário, a tradução, a
versão do agente e a execução em Atividade. Uma pessoa que lê o idioma de destino ainda
confere a fluência da tradução e confirma qual leitura de uma ambiguidade
sinalizada era realmente o significado — o glossário e as verificações acima pegam
terminologia e valores preservados, não se a frase soa natural.

## Próximos passos { #next-steps }

Para um glossário de produção, mantenha-o em uma skill por par de idiomas em vez de
uma skill com cada idioma misturado, para que um tradutor possa revisar e
editar apenas seu par. A [entrada do DeepL](../mcp.md#automation-storage-productivity-media)
no catálogo MCP é um mecanismo de tradução alternativo para conectar em vez de
usar o modelo diretamente; esta página não o usa.
