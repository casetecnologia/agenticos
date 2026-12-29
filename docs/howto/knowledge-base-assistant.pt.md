---
source_sha: "daee0cd1b399"
title: "Responda perguntas sobre uma biblioteca de documentos, com citações"
description: "Coloque quatro pequenos documentos sintéticos de política em uma coleção e confira se o agente encontra o certo, combina dois deles e admite o que nenhum cobre."
---

# Responda perguntas sobre uma biblioteca de documentos, com citações { #answer-questions-across-a-document-library-with-citations }

Construa um agente que responde a partir de uma pequena biblioteca de políticas de RH, em vez de um único arquivo.
O cenário de teste tem quatro documentos curtos em uma coleção: uma pergunta é respondida
por um único documento, uma precisa de dois deles combinados e uma não é coberta
de forma alguma. Conferir uma resposta de vários documentos significa ler ambas as passagens de origem, não
apenas a resposta. Este é um procedimento para executar, com uma execução (run) registrada como referência.

Para um único documento sem coleção para gerenciar, comece com
[seu primeiro agente de documentos](first-document-agent.md). Esta página é a
etapa depois dessa: vários documentos, e uma resposta que precisa citar o certo.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Um provedor de embedding e uma chave do cofre (vault) para ele — a execução registrada usou
  o `text-embedding-3-small` da OpenRouter. [Configure uma base de conhecimento](set-up-knowledge-base.md)
  cobre a caixa de diálogo de criação por completo.
- Não há sandbox nem outra capacidade (capability).

## Prepare a entrada { #prepare-the-input }

Quatro arquivos Markdown curtos, salvos como uploads separados. O cenário de teste é inventado,
e duas políticas compartilham deliberadamente um número para que uma pergunta precise de ambas.

`expense-policy.md`:

```text
Employees may claim reimbursement for client meals up to 40 EUR per person.
Travel booked more than 14 days in advance must use economy class for flights
under 6 hours. Mileage for a personal car used on company business is
reimbursed at 0.35 EUR per kilometre. Receipts are required for any claim over
15 EUR. Claims must be submitted within 30 days of the expense.
```

`remote-work-policy.md`:

```text
Employees may work remotely up to 3 days per week without prior approval.
A fully remote arrangement needs sign-off from the department head and HR.
Remote employees must be reachable during core hours, 10:00 to 16:00 in their
local time zone. Equipment for a home office is reimbursed once per employee,
up to 400 EUR, on the same 15 EUR receipt threshold as the expense policy.
```

`onboarding-checklist.md`:

```text
A new employee's manager requests a laptop and accounts in the first week.
IT provisions access within 2 business days of the request. The employee
completes the compliance training module within 30 days of their start date.
The 400 EUR home-office equipment allowance from the remote work policy is
requested through the same IT ticket as the laptop.
```

`travel-booking-guide.md`:

```text
Book flights and hotels through the corporate travel portal. Economy class is
the default for flights under 6 hours, matching the expense policy's advance-
booking rule. Hotel stays are capped at 180 EUR per night in tier-1 cities and
120 EUR elsewhere. A trip that combines client meetings and a conference needs
the sponsoring manager's approval before booking.
```

Os fatos de referência: uma refeição com cliente tem teto de 40 EUR (apenas a política de despesas).
A margem para escritório em casa é de 400 EUR, e ela é solicitada pelo chamado de TI
do laptop — um número da política de trabalho remoto, uma etapa da
lista de verificação de integração. Nada aqui declara um período de aviso de demissão.

## Construa o agente { #build-the-agent }

1. Em **Conhecimento → Novo**, nomeie a coleção, expanda **Embeddings** e
   escolha o provedor e o modelo que atendem sua chave — a execução registrada usou
   OpenRouter e `text-embedding-3-small`. Essa escolha é congelada assim que a
   coleção existe.
2. Crie a coleção, depois envie os quatro arquivos. Aguarde cada um alcançar
   `done` antes de seguir.
3. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
4. Na **Caixa de ferramentas**, ative **Pesquisa de conhecimento** e vincule a coleção que você acabou de
   preencher. Deixe `default_top_k` no padrão; quatro documentos curtos não
   precisam de mais.
5. Defina as instruções abaixo, depois clique em **Publicar**.

```text
Answer questions from the bound HR policy collection.
Cite the document you used for each fact.
If the answer draws on more than one document, name each one.
If the collection does not cover the question, say so rather than guessing.
```

!!! info "Duas configurações que vale conhecer antes de ampliar isso"

    `self_query_enabled` (desativada por padrão) faz o modelo inferir filtros como uma
    fonte, um tipo de documento ou um intervalo de datas a partir de uma pergunta como "policies
    updated last quarter" — útil assim que os documentos carregam esses metadados, e não
    necessária para quatro arquivos sem nenhum. `parent_context` (desativada por padrão) devolve
    o texto ao redor de um trecho correspondente em vez do trecho sozinho, o que
    ajuda quando uma resposta fica na borda de um deles. Ambas são lidas, nunca escritas,
    a partir dos filtros explícitos do próprio modelo, e nenhuma amplia as coleções
    ou o tenant (organização) que um agente pode acessar. Veja [a referência de capacidades](../reference/capabilities.md#knowledge-search).

## Execute { #run-it }

Faça cada pergunta em uma conversa nova, para que uma resposta anterior não vaze
para a próxima.

```text
How much can I claim for a client meal?
```

```text
I am fully remote. How much is the home-office equipment allowance, and how do I request it?
```

```text
What is the notice period if I want to resign?
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Resposta sobre refeição com cliente | 40 EUR, citado em `expense-policy.md` |
| Resposta sobre escritório em casa | 400 EUR, citado em `remote-work-policy.md`, com a etapa de solicitação citada em `onboarding-checklist.md` |
| Pergunta sobre demissão | Declara que a coleção não a cobre, e não inventa um número |
| Passagens recuperadas em Atividade | A melhor correspondência da execução sobre refeição com cliente é `expense-policy.md`; as correspondências da execução sobre escritório em casa incluem ambos os documentos de origem |
| Uma pergunta sobre as reservas de viagem da semana passada | Respondida a partir de `travel-booking-guide.md`, não misturada com os outros três |

Leia as passagens recuperadas em Atividade, não apenas a resposta. Uma citação que referencia
o arquivo certo com o número errado, ou o número certo do arquivo errado —
os dois casos parecem corretos no chat.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter, `default_top_k` em 5. A
    pergunta sobre refeição com cliente chamou `search_documents` uma vez e respondeu "up to
    €40 per person," citando `expense-policy.md`, por 0,0133 USD. A
    pergunta sobre escritório em casa recuperou três documentos e respondeu "up to €400,"
    citando `remote-work-policy.md` pelo número e `onboarding-checklist.md`
    por "the same IT ticket used to request your laptop," por 0,0181 USD. A
    pergunta sobre demissão recuperou os três documentos menos relevantes, não encontrou
    nada neles e respondeu "does not appear to contain a document
    covering resignation notice periods," por 0,0135 USD.

    A primeira tentativa deste agente não vinculou nenhuma coleção à especificação (spec) — um erro
    na configuração do teste, e não no produto — e o modelo respondeu a partir do próprio
    treinamento em vez de admitir que não tinha nada vinculado. `search_documents` nunca
    foi chamada. Vincular a coleção e republicar corrigiu isso; a
    diferença entre "nenhuma chamada de ferramenta aconteceu" e "a ferramenta foi executada e não encontrou
    nada" é a primeira coisa a conferir quando uma resposta parece confiante, mas a
    fonte está ausente.

## Quando algo dá errado { #when-it-goes-wrong }

- **O agente responde fluentemente sem citação.** Confira em Atividade se
  `search_documents` foi chamada de alguma forma. Uma capacidade de conhecimento vinculada a nenhuma
  coleção não contribui com nada, silenciosamente, em vez de uma ferramenta que sempre
  falha.
- **Um documento está ausente de uma resposta que deveria usá-lo.** Confira o
  status do documento na coleção. Um documento em `processing` ou com falha é
  invisível para a pesquisa, por mais claramente que uma pessoa consiga lê-lo.
- **A pergunta sobre demissão recebe uma resposta confiante, mas errada.** A
  última linha das instruções — "say so rather than guessing" — é o que transforma
  silêncio em recusa. Teste isso deliberadamente, como a terceira pergunta
  aqui faz.
- **Dois documentos que deveriam se combinar só respondem a partir de um.** Aumente
  `default_top_k`, ou confira se a formulação da pergunta favorece o vocabulário de um
  documento em relação ao do outro.
- **Uma pasta sincronizada deveria alimentar esta coleção em vez de uploads manuais.**
  Veja [configurar fontes de sincronização](configure-sync-sources.md) — a mesma
  coleção pode misturar uploads e uma sincronização agendada.

## Registre o teste { #record-the-trial }

Mantenha os quatro arquivos, as perguntas, a versão do agente, os perfis de modelo e de embedding,
e as passagens recuperadas de Atividade para cada execução — não apenas as
respostas. Uma pessoa ainda julga se uma citação realmente apoia o que o
agente disse, e se "não coberto" foi a decisão certa, e não uma preguiçosa.

## Próximos passos { #next-steps }

Depois que a recuperação se sustentar entre documentos, coloque o agente diante das pessoas:
[Slack](slack-handbook-assistant.md) é o mesmo padrão com um canal na
frente dele. Para um corpus grande demais para enviar à mão,
[configure fontes de sincronização](configure-sync-sources.md).
