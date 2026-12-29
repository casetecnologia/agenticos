---
source_sha: "c5a69d2f6d38"
title: "Transforme um artigo em posts sociais na voz da sua marca"
description: "Anexe um pequeno artigo sintético e faça um agente escrever um post por canal, cada um rastreável à fonte e dentro dos limites de seu canal."
---

# Transforme um artigo em posts sociais na voz da sua marca { #turn-one-article-into-social-posts-in-your-brand-voice }

Dê a um agente um artigo e uma skill (habilidade) contendo suas regras de voz e limites por canal,
e faça-o escrever um post para o LinkedIn, um para o X e um texto curto de newsletter. O conjunto de teste é curto o bastante para conferir cada afirmação nos posts em relação
ao artigo à mão. Este é um procedimento para executar, com uma execução (run) registrada como
referência. Ele não mede quão bem a voz corresponde à sua.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Não há sandbox, modelo de embedding nem conexão MCP — este agente só precisa da
  [capacidade de skills](../reference/capabilities.md#skills) e de um anexo de
  chat.

## Prepare a entrada { #prepare-the-input }

Salve isto como uma skill, em **Skills → Nova skill**. Nomeie-a `brand-voice`, dê-lhe
uma descrição como "Tom, frases proibidas e limites por canal para
transformar um artigo em posts sociais", e cole este corpo:

```text
Simples, confiante, específico. Diga o que aconteceu e o que isso significa para o
leitor. Use a segunda pessoa ao se dirigir ao leitor, e "nós" ao
descrever o que a empresa fez. Declare apenas fatos, números e resultados que
apareçam no artigo de origem — nunca arredonde um valor nem acrescente um resultado que o
artigo não fornece.

## Frases proibidas

Nunca use nenhuma de: "game-changer", "revolutionize", "cutting-edge", "seamless",
"unlock your potential", "at the end of the day", "in today's fast-paced
world".

## Limites por canal

| Canal | Limite | Formato |
|---|---|---|
| LinkedIn | 80-150 palavras | Abra com o resultado concreto, dois ou três parágrafos curtos, no máximo uma hashtag |
| X | 280 caracteres ou menos, contando espaços | Uma ideia, sem sequência de posts, nenhuma hashtag necessária |
| Texto curto de newsletter | 40-60 palavras | Uma frase de gancho, uma frase de detalhe, termine com o marcador [link] |

Escreva um post por canal a partir do artigo anexado. Cada afirmação em um post
precisa rastrear até uma frase no artigo. Se o artigo não declarar um
número ou resultado, o post também não declara.
```

Depois salve este artigo sintético, cerca de 400 palavras, como `article.md`. Os
valores são inventados para este teste; uma empresa fictícia, um piloto fictício,
nada nele é real.

```text
Northwind Robotics reduz tempos de coleta em armazém em piloto de seis semanas

A Northwind Robotics, uma empresa fictícia de robótica logística, executou um piloto de seis semanas
de seu robô de coleta atualizado, o Pallox-3, em três armazéns regionais.
O piloto mediu o tempo desde um pedido chegar até um item deixar a estação de
coleta.

O tempo médio de coleta caiu de 12 segundos para 9 segundos por item, uma redução de 25 por cento,
medida em 40.000 coletas durante o piloto. A bateria do Pallox-3
dura 8 horas por carga, acima das 5 horas do modelo anterior,
o que permitiu que dois dos três locais executassem um turno completo sem uma troca ao meio-dia.

Nenhuma lesão de trabalhador foi registrada em qualquer dos três locais do piloto durante as
seis semanas, de acordo com o registro interno de segurança que a Northwind compartilhou com a equipe do
piloto. O novo sensor de obstáculos do robô, acrescentado após a revisão de projeto do ano passado,
para a unidade dentro de 4 centímetros de um objeto inesperado, comparado
com 15 centímetros no sensor anterior.

A equipe do armazém nos locais do piloto foi pesquisada ao final das seis semanas.
68 por cento disseram que a nova base de carregamento do robô era mais fácil de usar do que a antiga;
12 por cento relataram nenhuma opinião; o restante não respondeu a essa
pergunta.

Com base nos resultados do piloto, a Northwind planeja implantar a atualização do Pallox-3
em 40 armazéns adicionais durante o quarto trimestre. A implantação
acontecerá em quatro lotes de dez locais, começando com as duas regiões que executaram
o piloto. Espera-se que cada lote leve uma semana para instalar e configurar,
com base no tempo de instalação registrado durante o piloto.

O próprio hardware do Pallox-3 não mudou durante o piloto; a
melhoria veio de uma atualização de software no algoritmo de coleta, que a
equipe de engenharia da Northwind vinha testando internamente por quatro meses
antes de o piloto começar. A atualização é entregue sem fio às unidades
Pallox-3 existentes, então os armazéns não precisam substituir hardware para obter os
tempos de coleta mais rápidos.

A Northwind ainda não publicou preços para armazéns fora dos três
locais originais do piloto, e um porta-voz da empresa disse no balanço do piloto que
uma decisão sobre preços para a implantação do Q4 ainda está em revisão. A empresa
também se recusou a dizer se a atualização seria oferecida às unidades
Pallox-2 mais antigas.

Este é um estudo de caso sintético; a Northwind Robotics, o Pallox-3 e cada
valor acima são inventados para este teste.
```

Fatos de referência para conferir depois: 25% mais rápido (12s para 9s), 40.000 coletas,
uma bateria de 8 horas, uma distância de parada do sensor de 4 cm, 68% da equipe achando a nova base de carregamento
mais fácil de usar, uma atualização apenas de software, nenhuma lesão, e uma implantação no Q4 para 40 locais em quatro
lotes. O artigo também diz o que *não* se sabe ainda: preços para a implantação
e se unidades Pallox-2 mais antigas recebem a atualização.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Skills** e vincule a skill `brand-voice` que você acabou de
   criar.
3. Defina as instruções abaixo, depois **Publicar**.

```text
Você transforma um artigo em posts sociais.
Siga a skill brand-voice vinculada para tom, frases proibidas e limites por canal.
Escreva exatamente um post por canal: LinkedIn, X e o texto curto de newsletter.
Cada afirmação precisa rastrear até uma frase no artigo anexado. Não invente um
fato, um número ou um resultado que o artigo não declare.
Rotule cada post com o nome de seu canal.
```

## Execute { #run-it }

Abra um novo chat com o agente, anexe `article.md` e envie:

```text
Transforme o artigo anexado em um post por canal: LinkedIn, X e o
texto curto de newsletter.
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Comprimento do post no X | 280 caracteres ou menos, incluindo espaços |
| Comprimento do post no LinkedIn | 80-150 palavras |
| Comprimento do texto curto de newsletter | 40-60 palavras |
| Frases proibidas | Nenhuma das sete frases da skill aparece em qualquer post |
| Cada número e resultado | Rastreia até uma frase em `article.md` — 25%, 12s para 9s, 40.000 coletas, 4 cm, nenhuma lesão, implantação no Q4 para 40 locais |
| Mesmo pedido sem arquivo anexado | O agente pede o artigo em vez de inventar um |

Conte os caracteres do post no X à mão ou com um script curto; não confie na
própria afirmação do modelo sobre o comprimento.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente chamou
    `read_skill` para `brand-voice`, depois respondeu diretamente com todos os três
    posts. O post no X teve 185 caracteres. O post no LinkedIn teve 113 palavras e
    o texto curto de newsletter 50 palavras, ambos dentro de seus limites. Nenhuma frase proibida
    apareceu em qualquer post. Cada número nos três posts — 25%, 12s para 9s,
    40.000 coletas, a distância de parada do sensor de 4 cm e a implantação no Q4 para 40 locais
    em quatro lotes — bateu com o artigo. Custo: 0,016 USD.

    Sem arquivo anexado, o agente ainda carregou a skill, depois disse "I
    don't see any article attached to your message" e pediu-o, em vez
    de escrever posts a partir do nada.

## Quando algo dá errado { #when-it-goes-wrong }

- **Um post excede seu limite.** A skill declara o limite como uma regra, não uma
  sugestão; aperte as instruções para dizer que o agente precisa contar antes de
  responder, ou encurte os comprimentos de exemplo da própria skill.
- **Uma frase proibida passa.** Confira se o corpo exato da skill está vinculado e
  não foi sombreado por uma versão mais antiga — Skills mantém uma versão por skill,
  e uma conversa desatualizada pode ter carregado uma resposta anterior antes de uma edição.
- **O agente inventa uma estatística.** Peça-lhe que cite a frase de onde um número
  veio; um número que ele não consegue citar de volta é um que ele inventou.
- **O agente escreve posts sem artigo anexado.** Se ele não recusar,
  aperte as instruções para exigir recusa quando nenhum arquivo estiver presente.

## Registre o teste { #record-the-trial }

Guarde o artigo, o corpo da skill, os três posts, a versão do agente e a
execução em Atividade. Guarde também uma execução em que um limite foi excedido — ela mostra se
a falha foi a redação da skill ou a aritmética do modelo.

Uma pessoa ainda decide se a voz realmente soa como a marca e
se um post está apto a publicar. A contagem de caracteres e a verificação de frases proibidas
são mecânicas; o julgamento de voz não é.

## Próximos passos { #next-steps }

Adicione a voz de uma segunda marca como uma skill separada e vincule aquela de que uma
conversa precisa, em vez de inflar uma skill com uma variante por cliente.
Veja [Skills](../skills.md) para como uma skill é delimitada e compartilhada.
