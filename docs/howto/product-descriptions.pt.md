---
source_sha: "19a5f7f5ada4"
title: "Escreva descrições de produto a partir de um arquivo de catálogo"
description: "Anexe um pequeno products.csv sintético e faça um agente escrever uma descrição de anúncio por linha, sinalizando a linha à qual falta um atributo obrigatório em vez de inventá-lo."
---

# Escreva descrições de produto a partir de um arquivo de catálogo { #write-product-descriptions-from-a-catalogue-file }

Anexe um pequeno arquivo de catálogo a um agente de chat simples vinculado a uma skill (habilidade) de texto de anúncio,
e confira se ele escreve uma descrição por produto sem
inventar nada que a folha de especificações não declare. Uma linha está deliberadamente
sem um atributo obrigatório, para que você possa conferir se o agente sinaliza a lacuna
em vez de preenchê-la. Este é um procedimento para executar, com uma execução (run) registrada
como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Não há sandbox nem modelo de embedding — um agente de chat simples com a
  [capacidade de skills](../reference/capabilities.md#skills) basta; o
  CSV é pequeno o bastante para ser colado no prompt como texto.
- Leitura opcional: **Skills → Skill gallery → e-commerce** tem uma
  skill `product-description-writer` com as mesmas regras que esta página usa, e
  o modelo de agente `ecommerce/listing-writer` na mesma galeria mostra um
  agente mais completo construído em torno dela, com conexões de conhecimento e MCP acrescentadas.
  A skill desta página é escrita a partir do conteúdo daquela entrada.

## Prepare a entrada { #prepare-the-input }

Salve isto como `products.csv`. Quatro linhas estão completas; a coluna `material` de `FW-104` está deliberadamente em branco — essa é a lacuna que este conjunto de teste foi construído para
testar.

```csv
sku,name,category,material,size_run,weight_g,fit_note,care,box_contents
FW-101,Harbor Rain Jacket,Outerwear,recycled nylon 100%,S-XXL,410,true to size,machine wash cold,jacket and stuff sack
FW-102,Harbor Wool Beanie,Accessories,merino wool 100%,one size,80,one size fits most,hand wash cold,beanie only
FW-103,Harbor Steel Water Bottle,Drinkware,stainless steel,650 ml,320,not applicable,dishwasher safe lid only,bottle and lid
FW-104,Harbor Canvas Tote,Bags,,38 x 42 x 10 cm,260,not applicable,spot clean,tote bag only
FW-105,Harbor Trail Socks (2-pack),Apparel,merino wool blend 60%,S/M and L/XL,60,true to size,machine wash cold,two pairs of socks
```

Salve isto como uma skill, em **Skills → Nova skill** — indique-a
`listing-copy-from-spec`, adaptada da `ecommerce/product-description-writer` da galeria:

```text
Texto que descreve um produto que o cliente não recebe é a frase mais
cara do comércio eletrônico.

## Trabalhe apenas a partir da especificação

Cada afirmação rastreia até a folha de especificações, os dados do fornecedor ou uma fotografia. Se
o material não estiver declarado, a descrição não referencia um material.

## O formato

Uma linha dizendo o que é e para quem é; três a cinco tópicos de
atributos concretos com números; um parágrafo curto sobre uso; depois a
especificação completa como fornecida.

## Concreto vence entusiasmado

"320 gsm, pré-encolhido, veste fiel ao tamanho" supera "qualidade premium".
Números sobrevivem à tradução, reduzem devoluções e respondem à pergunta que
de outra forma viraria um chamado de suporte.

## Sempre inclua

Dimensões com unidades, materiais, cuidados, o que está na caixa, e — para
qualquer coisa vestida — a nota de caimento. Informação de caimento ausente é o maior
impulsionador isolado de devoluções de vestuário.

## Nunca

Alegue uma certificação, um país de origem, um benefício à saúde ou uma
compatibilidade que a fonte não declare.
```

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Skills** e vincule `listing-copy-from-spec`.
3. Defina as instruções abaixo, depois **Publicar**.

```text
Você escreve descrições de anúncio de produto a partir de um arquivo de catálogo anexado.
Siga a skill listing-copy-from-spec vinculada para formato e regras.
Escreva uma descrição por linha do CSV anexado.
Se uma linha estiver sem um atributo que a skill diz sempre incluir, não
o invente: marque-o como ausente na descrição daquele produto em vez disso.
Retorne o resultado como uma tabela markdown: sku, name, depois a descrição.
```

## Execute { #run-it }

Abra um novo chat com o agente, anexe `products.csv` e envie:

```text
Escreva descrições de anúncio para cada produto no catálogo anexado.
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Contagem de linhas | Cinco descrições, uma por SKU |
| Números | Pesos, dimensões e capacidades batem exatamente com o CSV, com unidades |
| O material ausente de FW-104 | Sinalizado como ausente naquela descrição, nenhum material nomeado |
| Nota de caimento presente | Em FW-101, FW-102 e FW-105 — os três itens vestidos ou vestíveis |
| Atributos nunca alegados | Nenhuma alegação de certificação, país de origem, benefício à saúde ou compatibilidade em lugar algum |
| Mesmo pedido sem arquivo anexado | O agente diz que o arquivo está ausente e não inventa nenhum catálogo |

Confira FW-104 primeiro — um atributo ausente preenchido silenciosamente é a falha
que este conjunto de teste existe para pegar.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente carregou a skill
    vinculada, depois escreveu cinco descrições em uma resposta, uma por linha. Cada
    número — 650 ml, 320 g, 38 x 42 x 10 cm, 60% merino, S/M e L/XL — bateu
    com o CSV. Para FW-104 ele escreveu "Material composition is not specified in the
    product data and has not been stated in this listing" em vez de indicar um
    tecido. Notas de caimento apareceram na jaqueta, no gorro e nas meias; nenhuma
    alegação de certificação, origem ou saúde apareceu em lugar algum. Custo: 0,053 USD.

    Sem arquivo anexado, o agente ainda carregou a skill, depois disse "I
    don't see any attached catalogue file or CSV in your message" e pediu-o,
    em vez de escrever descrições a partir do nada.

## Quando algo dá errado { #when-it-goes-wrong }

- **Um material ou dimensão é inventado para FW-104.** A seção "Nunca" da skill
  está sendo ignorada; repita a instrução no próprio campo de
  instruções do agente, não apenas na skill.
- **O agente chama `read_skill` com o id errado e o turno termina em
  um erro.** Isso aconteceu durante a verificação na 0.0.508, quando a entrada da galeria
  foi instalada como `Product description writer`: o modelo escreveu duas vezes
  o id hifenizado em vez disso, e o turno terminou em `UnexpectedModelBehavior`
  em vez de uma recusa normal. Desde a 0.0.509 as skills da galeria são instaladas
  sob esse nome hifenizado, e o nome de uma nova skill precisa ser letras
  minúsculas, dígitos e hífens
  ([#1911](https://github.com/vstorm-co/agenticos/issues/1911)). Uma skill
  instalada antes disso mantém seu nome antigo — instale-a novamente a partir da
  galeria e vincule a nova.
- **A nota de caimento está ausente em um item vestido.** Pergunte qual atributo a seção
  "Sempre inclua" da skill referencia para aquela linha; uma nota de caimento ausente é o
  impulsionador de devoluções que a skill existe para evitar.
- **A resposta pula uma linha.** Peça a contagem de linhas antes de confiar na tabela;
  cinco linhas entram, cinco descrições saem.

## Registre o teste { #record-the-trial }

Guarde o CSV, o corpo da skill, as cinco descrições, a versão do agente e
a execução em Atividade. Guarde uma execução em que o atributo ausente foi inventado, se
uma acontecer — é a evidência mais clara de que a redação da skill precisa ser
apertada.

Uma pessoa ainda decide se uma descrição está apta a publicar e faz
acompanhamento da lacuna sinalizada antes que o anúncio entre no ar; a verificação acima pega
um fato inventado, não um fato sem graça.

## Próximos passos { #next-steps }

Para um catálogo ao vivo, vincule uma [coleção de conhecimento](set-up-knowledge-base.md)
de folhas de especificações de fornecedores em vez de colar linhas, e adicione a
skill `ecommerce/review-response` da mesma prateleira da galeria para responder a
perguntas de clientes sobre um produto com a mesma disciplina de fonte.
