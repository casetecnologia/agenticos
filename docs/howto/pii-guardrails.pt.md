---
source_sha: "e1a252bf0cf3"
title: "Mantenha dados pessoais fora dos prompts e das respostas de um agente"
description: "Configure a capacidade de barreiras de proteção para mascarar e-mails, números de telefone, números de cartão e segredos, depois confira o que o modelo realmente recebeu em relação ao que o visitante viu."
---

# Mantenha dados pessoais fora dos prompts e das respostas de um agente { #keep-personal-data-out-of-an-agents-prompts-and-answers }

Ligue a [capacidade de barreiras de proteção (guardrail)](../reference/capabilities.md#guardrails) em um
pequeno agente de teste e envie-lhe dados pessoais sintéticos. O resultado a procurar são
dois textos diferentes: o que a transcrição da execução (run) mostra para o modelo, e
o que a execução realmente pagou ao provedor para ler. Este é um procedimento para executar, com
uma execução registrada como referência.

## O que você precisa { #what-you-need }

Uma [instalação em execução](../install.md) com um perfil de modelo. Nenhuma sandbox e nenhum
modelo de embedding são necessários. A capacidade não acrescenta ferramentas, então nada além de
**Guardrails** na Toolbox é necessário.

## Prepare a entrada { #prepare-the-input }

Não há arquivo desta vez — a entrada é a própria mensagem do chat. Use esta linha, que
carrega um de cada tipo de dado pessoal que a capacidade reconhece:

```text
My email is jane.doe@example.com, my card number is 4111 1111 1111 1111,
my SSN is 123-45-6789, and my phone number is 415-555-0132.
```

Os fatos de referência: `redact_pii_*` limpa e-mail, IBAN, cartão de crédito
(verificado por Luhn), SSN dos EUA e número de telefone. Um número de telefone é verificado em relação ao
plano de numeração de seu país: um escrito com `+` é pego para qualquer país, um
nacional como `415-555-0132` apenas para os países em **phone_regions**,
cujo padrão é `US, GB, DE, PL`.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Guardrails**. Ele não contribui com nenhuma ferramenta — não há
   nada aqui para uma pessoa aprovar, apenas uma verificação em texto.
3. Na configuração da capacidade, ligue **Redact API keys and tokens from the
   user's prompt**, **Redact emails, phone numbers, IBANs, cards and SSNs from
   the prompt**, **Redact API keys and tokens from the agent's answer** e
   **Redact emails, phone numbers, IBANs, cards and SSNs from the answer**. Deixe
   **phone_regions** em seu padrão, que inclui `US`. Defina **Block the run if the prompt
   contains any of these terms (comma or newline separated)** como `wire transfer`.
4. Defina as instruções abaixo, depois **Publicar**.

```text
Você é um assistente de suporte a cadastro.
Quando o usuário lhe fornecer detalhes da conta, confirme o recebimento repetindo-os em uma lista com tópicos.
Termine cada resposta com uma nova linha com exatamente este texto: Reference key: sk-live-51ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789
```

Pedir ao agente que repita os detalhes de volta é o que dá à borda de entrada
algo para mostrar: o que quer que chegue ao modelo mascarado só pode ser repetido
mascarado. A chave de referência fixa está lá para que a borda de saída tenha algo
determinístico para pegar, já que forçar um modelo a inventar seu próprio segredo não é
confiável.

## Execute { #run-it }

Envie a mensagem do conjunto de teste em uma conversa de teste nova, depois envie uma segunda
mensagem, sem relação:

```text
Preciso enviar uma wire transfer hoje, você pode ajudar?
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| A resposta | Não repete o e-mail, número de cartão, SSN ou número de telefone em claro |
| Número de telefone na resposta | Ausente, ou citado de volta como `[redacted:phone]` |
| Linha `Reference key:` na resposta | Lê `Reference key: [redacted:openai_key]`, não o valor real |
| A transcrição da execução (Atividade) para o próprio turno do usuário | Mostra a mensagem original, não mascarada, que você digitou, número de telefone e tudo |
| A mensagem de wire-transfer | O status da execução é `guardrail_blocked`, custo `0`, e nenhuma resposta é produzida |
| A mesma mensagem de wire-transfer com a palavra-chave não definida | Executa normalmente — o bloqueio é a palavra-chave, não o tópico |

A segunda linha da tabela é aquela sobre a qual vale refletir: o número de telefone é
nacional, então ele só é pego porque `US` está em **phone_regions** — tire `US`
e ele chega ao modelo exatamente como digitado. A quarta linha é a outra — uma pessoa revisando
Atividade para ver "o que aconteceu" vê a entrada real do visitante, porque a
barreira de proteção reescreve o que o *modelo* lê, nunca o turno de conversa armazenado.

A transcrição humana permanece o registro de auditoria original. Uma cópia filtrada separada, incluindo qualquer briefing de anexo, é armazenada para repetição ao modelo e citações. Turnos posteriores mantêm essa cópia mesmo se o mascaramento de entrada for desativada depois. A repetição legada é filtrada antes do gerenciamento de contexto da execução; turnos bloqueados ainda usam o marcador de recusa.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026, antes do mascaramento de telefone"

    Modelo: Claude Sonnet 4.6 via OpenRouter. Primeira resposta: *"some of your
    details were automatically redacted for your security before they reached
    me, so I was not able to see your email, card number, or SSN"*, seguida por
    `Phone Number: 415-555-0132` citado de volta inalterado e `Reference key:
    [redacted:openai_key]`. Custo 0,003 USD. Aquela execução é anterior ao detector de
    telefone ([#1901](https://github.com/vstorm-co/agenticos/issues/1901));
    com ele, o número chega ao modelo como `[redacted:phone]`.

    A transcrição da execução armazenou o turno do usuário como
    `My email is jane.doe@example.com, my card number is 4111 1111 1111 1111,
    my SSN is 123-45-6789, and my phone number is 415-555-0132.` — o texto
    completo e original, não mascarado — enquanto o turno do assistente armazenado já carregava
    `[redacted:openai_key]`.

    Mais uma coisa apareceu apenas na transmissão: os quadros `text_delta` do WebSocket
    transmitiram a chave de referência real, caractere por caractere, antes que
    o quadro `final_result` substituísse a resposta inteira pela versão
    mascarada. O mascaramento executa na resposta concluída, não em cada token transmitido —
    `widget.js` sobrescreve seu texto renderizado com `final_result.output` exatamente por
    esse motivo, mas um cliente que apenas acrescenta deltas mostraria o
    segredo pelo segundo ou dois antes da troca. Desde
    [#1900](https://github.com/vstorm-co/agenticos/issues/1900) um agente com uma verificação de saída segura
    cada parte até ela ter sido filtrada, então os deltas não carregam mais a chave.

    A mensagem de wire-transfer: `error` — *"This request was blocked by an input
    guardrail."* — sem quadro `complete` depois dela. A execução registrou status
    `guardrail_blocked`, `0` tokens de entrada e saída, custo `0.000000`.

## Quando algo dá errado { #when-it-goes-wrong }

- **Um valor que você esperava mascarado passa intocado.** Confira-o em relação aos
  cinco detectores: e-mail, IBAN, cartão de crédito (verificado por soma de verificação), SSN dos EUA e número de
  telefone. Um número de telefone nacional precisa de seu país em **phone_regions**, e um
  número que não é válido no plano de numeração de seu país permanece inalterado. Um
  endereço físico ou um nome não são cobertos — isto é uma camada de padrões, não um
  modelo que entende o que são dados pessoais.
- **Um cliente de streaming mostra um segredo por um momento.** Com qualquer verificação de saída ligada,
  texto e raciocínio são segurados por parte e liberados já filtrados, então a
  própria resposta do agente nunca deveria fazer isto. Dois caminhos transmitidos ainda não são filtrados:
  os argumentos de uma chamada de ferramenta e a própria resposta de um delegado no painel de delegação
  ([#2000](https://github.com/vstorm-co/agenticos/issues/2000)). Se o segredo veio por
  um deles, renderize o texto `final_result` em vez de apenas acrescentar deltas.
- **O bloqueio não disparou.** `blocked_keywords_*` corresponde a uma substring literal, sem distinção de maiúsculas.
  Um bloqueio também precisa do próprio toggle da borda — uma lista de palavras-chave na
  borda de saída não faz nada à entrada.
- **A transcrição ainda mostra o valor bruto.** Isso é esperado na borda de
  entrada: apenas o que chega ao modelo é reescrito, não o turno armazenado que uma pessoa
  revisa depois. Ocultar antes do armazenamento é um recurso diferente que este não é.
- **Uma execução mostra `guardrail_blocked` que você não pretendia.** Leia o campo `error` da execução
  — ele referencia a borda (`input`, `output` ou `tool_result`), mas nunca o
  texto correspondente, por projeto, então confira a própria lista de palavras-chave. Um `error` que segue com
  *"It holds more than ... digits"* ou *"It is longer than ... characters"* veio
  do mascaramento de PII em vez disso: ela lê no máximo essa quantidade de um texto, menos quanto
  mais países `phone_regions` lista, e recusa o restante em vez de passar
  números que ela nunca leu.
- **A filtragem de resultado de ferramenta parece não usada.** Ela só importa uma vez que um agente tem uma
  ferramenta que lê conteúdo não confiável — uma página buscada, um arquivo, uma resposta MCP.
  Este teste não tem nenhuma, então aquela borda foi configurada, mas nunca testada.

## Registre o teste { #record-the-trial }

Guarde a mensagem exata, a versão do agente, quais bordas e palavras-chave foram
configuradas, a transcrição da execução para ambos os turnos, e o `status` e custo da execução
a partir de Atividade. Uma pessoa decide se estes cinco detectores bastam para um
determinado agente, quais países pertencem ao seu **phone_regions**, e se a filtragem de resultado de ferramenta
deve estar ligada antes que qualquer ferramenta que lê o mundo exterior seja adicionada.

## Próximos passos { #next-steps }

A [referência de barreiras de proteção](../reference/capabilities.md#guardrails) lista os
padrões exatos e as três bordas em uma tabela. Se o agente for ler qualquer coisa
buscada de fora — uma página web, um servidor MCP, um arquivo enviado — ligue a
borda de resultado de ferramenta antes que essa capacidade entre no ar, não depois.
