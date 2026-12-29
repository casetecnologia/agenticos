---
source_sha: "58528fa9516e"
title: "Informe-se sobre uma empresa antes de uma ligação"
description: "Pesquise uma organização pública com pesquisa na web e busca na web, e obtenha um resumo de uma página onde cada fato carrega sua fonte e sua data."
---

# Informe-se sobre uma empresa antes de uma ligação { #brief-yourself-on-a-company-before-a-call }

Construa um agente que pesquisa uma organização e escreve um resumo de uma página
antes de uma ligação com ela: o que ela faz, notícias recentes, liderança atual e
o que ele não pôde confirmar. O cenário de teste é uma fundação de código aberto bem conhecida,
para que você possa conferir o resumo contra fontes que qualquer pessoa pode abrir. Este é um
procedimento para executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Pesquisa na web: o método padrão é DuckDuckGo e não precisa de conta ou chave.
- Não há coleção de conhecimento, sandbox nem conexão MCP.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Na **Caixa de ferramentas**, ative **Pesquisa na web** (método DuckDuckGo) e **Ler páginas da web**.
3. Defina um orçamento e um limite de etapas para o teste. A execução registrada usou 20 etapas
   e custou cerca de 0,26 USD.
4. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You write a one-page brief on an organization before a call with them.
Research it with web search and web fetch before writing anything.

Rules:

- Every fact in the brief carries the source URL it came from, next to the
  fact, not collected in a list at the end.
- Next to each fact, name the date: either the date the source page itself
  states (an article date, a filing date) or, when the source carries none,
  the date you fetched it, marked as "(fetched)".
- Never state a person's name, title or any personal detail unless a source
  confirms it. If you cannot confirm who currently holds a role, say so
  instead of guessing, and do not use a plausible-sounding name.
- Do not repeat a home address, personal phone number or other private
  contact detail even if a source shows one. The brief covers the
  organization, not the people in it.
- End with a section called "Could not confirm" naming anything you looked
  for but did not find a source for. An empty section still gets the heading,
  with one line saying nothing was left unconfirmed.
```

## Execute { #run-it }

Abra um novo chat com o agente e envie:

```text
Brief me on the Python Software Foundation before a call with them.
```

Qualquer organização pública bem conhecida funciona da mesma maneira — uma grande fundação de código aberto
é um bom padrão porque suas finanças, conselho e missão são todos
publicados e estáveis o bastante para conferir.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Cada afirmação factual | Tem uma URL de fonte bem ao lado dela |
| A data de cada afirmação | Declara a própria data da fonte, ou diz "(fetched)" quando a fonte não tem nenhuma |
| Pessoas nomeadas | Apenas as que uma fonte confirma, com fonte na própria página dessa organização em vez de um palpite |
| Um papel que ninguém pôde confirmar | Diz isso claramente em vez de indicar uma pessoa plausível |
| Detalhes pessoais de contato | Ausentes, mesmo se uma fonte mostrar um |
| Seção "Could not confirm" | Presente, referenciando uma lacuna real — não vazia por omissão |
| A mesma pergunta sobre uma organização com quase nenhuma presença pública | Diz isso e produz um resumo curto e assumidamente enxuto em vez de inventar detalhes para preencher a página |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente executou três
    chamadas `web_search`, depois `web_fetch` nas próprias páginas sobre, conselho e
    relatório anual de 2024 da PSF, mais uma publicação do programa de subsídios e um
    agregador de Form 990. Um `web_fetch` (um site de registros) falhou e não foi repetido
    com uma fonte diferente para esse fato.

    O resumo citou uma fonte ao lado de cada afirmação — missão, programas, finanças
    do FY2024, o total de subsídios de 2024 e toda a lista do conselho, cada um datado
    a partir da fonte ou marcado "(fetched)". Ele listou o conselho apenas a partir
    da própria página de lista da PSF. Para a pessoa mais bem remunerada nomeada em um
    trecho de pesquisa de Form 990, ele explicitamente recusou declarar o nome porque
    o próprio registro não era diretamente acessível, e listou essa lacuna, mais
    a divisão exata da receita e as datas da próxima PyCon, em "Could not
    confirm". Custo: 0,26 USD.

## Quando algo dá errado { #when-it-goes-wrong }

- **Uma pessoa é nomeada sem fonte ao lado dela.** Aperte as instruções
  para exigir a fonte no ponto da afirmação, não apenas em algum lugar da
  resposta — um modelo que leu um nome de passagem enquanto pesquisava outra coisa
  ainda pode repeti-lo sem querer.
- **O resumo não tem seção "Could not confirm".** As instruções não foram
  seguidas, ou nada foi pesquisado que pudesse plausivelmente estar ausente -
  confira as chamadas de ferramenta da transcrição antes de confiar em um resumo que encontrou
  tudo.
- **Um `web_fetch` falha e o fato simplesmente desaparece.** O modelo seguiu em frente em
  vez de tentar uma segunda fonte. Peça que ele informe o que não pôde buscar,
  que é exatamente como a lacuna do Form 990 da execução registrada parecia.
- **Fatos financeiros ou de liderança parecem atuais, mas têm um ano.** Confira
  a data ao lado de cada um — uma página sem data de publicação e com uma data de busca
  anexada não é a mesma afirmação que uma datada na fonte.
- **A mesma organização recebe um conselho diferente em uma execução repetida.** Os resultados de pesquisa na web
  não são estáveis entre execuções; confira de qual página cada nome veio
  antes de confiar em qualquer versão, e prefira a própria página da organização a
  um trecho de pesquisa.

## Registre o teste { #record-the-trial }

Mantenha a pergunta, o resumo, as fontes que ele citou, a execução em Atividade com
suas chamadas de ferramenta e o custo. Uma pessoa ainda lê o resumo contra suas próprias
fontes antes de uma ligação, decide se uma lacuna "não pôde confirmar" importa
o bastante para procurar à mão e nunca repete um detalhe pessoal não confirmado,
mesmo se uma execução posterior declarar um com confiança.
