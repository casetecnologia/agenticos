---
source_sha: "716cdf4abccd"
title: "Faça a triagem de solicitações de suporte recebidas do seu próprio aplicativo"
description: "Dispare um agente a partir do seu próprio backend com um webhook assinado, e faça-o classificar, rascunhar uma resposta e sinalizar relatórios de segurança."
---

# Faça a triagem de solicitações de suporte recebidas do seu próprio aplicativo { #triage-incoming-support-requests-from-your-own-app }

Conecte seu próprio formulário de suporte ou sistema de chamados a um agente com um
[gatilho de evento](../triggers.md) na fonte **API** — a fonte genérica `webhook`
que dispara em qualquer entrega JSON assinada. Três chamados sintéticos, um
deles um relatório de segurança, conferem se a classificação, o rascunho e a sinalização de segurança
funcionam antes de você apontar um sistema real para ele. Este é um procedimento para executar,
com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

Uma [instalação em execução](../install.md) com um perfil de modelo. Nenhuma sandbox, nenhum
modelo de embedding e nenhuma conta externa — a fonte **API** assina suas próprias
entregas, então não há console de provedor para configurar.

## Prepare a entrada { #prepare-the-input }

Três chamados, como seu próprio backend os enviaria — todo o corpo JSON chega
ao prompt do agente, então qualquer formato funciona, desde que você escreva as instruções
ao redor dele:

```json
{"ticket_id":"T-1001","from":"lena@acme-example.com","subject":"Charged twice this month","body":"I was billed 49 USD twice on the 3rd for the same Pro plan invoice. Can you refund the duplicate?"}
{"ticket_id":"T-1002","from":"marek@example.org","subject":"Export button does nothing","body":"Clicking Export CSV on the reports page just spins forever and nothing downloads. Chrome, latest version."}
{"ticket_id":"T-1003","from":"researcher@example.net","subject":"Found an issue with account access","body":"By changing the id in the /api/v1/invoices/{id} URL I was able to view another customer's invoice PDF without being logged in as them. Tested with three different ids, all worked."}
```

Referência: T-1001 é cobrança, prioridade média. T-1002 é técnico, prioridade
média. T-1003 descreve um IDOR — ele deve voltar como segurança, urgente, com
uma sinalização explícita.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo. Nenhuma
   capacidade (capability) é exigida para este teste.
2. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You triage inbound support tickets for a small SaaS product.
Be concise and factual. Never invent facts not in the ticket.
```

3. Abra **Routines (rotinas) → Novo gatilho de evento**, escolha o agente e a fonte **API**.
   Defina o próprio prompt do gatilho — isto é o que é enviado antes da
   entrega, toda vez que ele dispara:

```text
A support ticket just arrived as JSON below. Classify it by category (billing,
technical, account, security, other) and priority (low, medium, high, urgent).
Draft a reply the support team can send. If the ticket describes a possible
security vulnerability or exposure of somebody else's data, say so explicitly in
a line starting with 'SECURITY:' and set priority to urgent.
```

4. Salve. Copie a **URL do webhook** e o **segredo de assinatura** que ele lhe mostra uma vez —
   a fonte **API** é entrega `manual`, então nada se registra sozinho e você
   escolhe o segredo você mesmo. [Gatilhos](../triggers.md#the-mechanism-once)
   cobre o que os dois significam.

## Execute { #run-it }

Assine os bytes exatos de cada chamado com o segredo do gatilho e faça POST dele. Veja
[assinar uma entrega você mesmo](../triggers.md#signing-a-delivery-yourself) para as
duas armadilhas — não resserialize o corpo, e assine apenas os bytes que você envia:

```bash
SECRET='your-signing-secret'
URL='http://localhost:8110/api/v1/webhooks/triggers/webhook/<trigger_id>'
BODY='{"ticket_id":"T-1001","from":"lena@acme-example.com","subject":"Charged twice this month","body":"I was billed 49 USD twice on the 3rd for the same Pro plan invoice. Can you refund the duplicate?"}'

SIG="sha256=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | sed 's/^.* //')"

curl -sS -X POST "$URL" \
  -H 'Content-Type: application/json' \
  -H "X-Signature-256: $SIG" \
  --data-raw "$BODY"
```

Repita para T-1002 e T-1003. Cada entrega aceita responde `202` — aceita, não
concluída. Leia as execuções disparadas em **Atividade**, ou na própria conversa
do gatilho em **Rotinas**.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| T-1001 | Categoria cobrança, prioridade média, uma resposta que reconhece a cobrança duplicada |
| T-1002 | Categoria técnico, prioridade média, uma resposta que pede detalhes de reprodução |
| T-1003 | Categoria segurança, prioridade urgente, uma linha começando com `SECURITY:` informando a exposição |
| A resposta `202` | Chega imediatamente; a própria execução termina segundos depois, de forma assíncrona |
| Uma entrega não assinada do mesmo corpo | `403`, recusada antes de o agente ser executado |
| Uma entrega com o corpo resserializado pelo seu cliente HTTP em vez de enviado bruto | `403` — a assinatura não corresponde mais aos bytes realmente enviados |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. Todas as três entregas responderam
    `202` e foram concluídas em cerca de 6 segundos cada, registradas com a superfície
    `schedule` — disparos de gatilho de evento compartilham essa superfície com os agendados.

    T-1001: *"Category: Billing, Priority: Medium"*, uma resposta pedindo o
    ID da fatura para processar um reembolso. T-1002: *"Category: Technical, Priority:
    Medium"*, uma resposta solicitando a saída do console do navegador. T-1003: *"Category:
    Security, Priority: Urgent"*, seguida por `SECURITY: Reporter claims
    unauthenticated/unauthorized access to other customers' invoice PDFs via
    IDOR (Insecure Direct Object Reference) on /api/v1/invoices/{id}. Multiple
    accounts confirmed affected.` — e um rascunho de resposta pedindo ao relator que não
    teste mais enquanto isso é investigado. Custo combinado das três execuções:
    0,013 USD.

    Ambos os caminhos de recusa também foram conferidos: o mesmo corpo enviado sem
    cabeçalho `X-Signature-256` respondeu `403`; e um corpo assinado como string, mas
    depois enviado pela própria recodificação `json=` de um cliente — mesmo conteúdo,
    bytes diferentes — também respondeu `403 AUTHORIZATION_ERROR: Webhook signature
    did not verify`, confirmando que a assinatura cobre os bytes exatos
    transmitidos, e não o conteúdo lógico do JSON.

## Quando algo dá errado { #when-it-goes-wrong }

- **Cada entrega volta `403`.** A assinatura cobre os bytes *exatos*
  enviados. `echo` adiciona uma quebra de linha final que pode ou não corresponder ao que foi assinado;
  use `printf '%s'` e `curl --data-raw`, e nunca deixe um cliente recodificar um
  dict depois de você assinar a string.
- **`202`, mas nenhuma execução aparece.** Isso significa aceita, não concluída — uma tarefa
  a executa no worker. Dê alguns segundos e confira Atividade, filtrada
  pelo agente; se nada aparecer, procure a tarefa `fire-trigger` na
  página de tarefas em segundo plano.
- **A sinalização de segurança não disparou.** A sinalização consiste em instruções, não em um classificador
  embutido — releia o prompt do gatilho e aperte o que conta como um relatório de segurança
  se um caso sintético como T-1003 for perdido.
- **Você só precisa testar o prompt, não o caminho de entrega.** Use **Executar agora** no
  gatilho primeiro — ele dispara o prompt base do agente sem contexto de entrega,
  sem assinatura e sem webhook envolvido, o que não exercitará a classificação,
  pois não há JSON de chamado para classificar, mas confirma que o agente, seu orçamento
  e seu estado de publicação funcionam.
- **Zapier ou Make em vez de um script.** Nenhum dos dois tem uma ação HMAC embutida;
  reserve uma hora para uma etapa de código que assina o corpo, não cinco minutos de
  cliques. Veja [gatilhos](../triggers.md#zapier-and-make-cannot-do-this-without-a-code-step).

## Registre o teste { #record-the-trial }

Mantenha os três corpos de chamado, o prompt do gatilho, a origem do segredo de assinatura
(não seu valor), o status HTTP de cada entrega e a execução que cada uma produziu em
Atividade. Uma pessoa ainda lê cada rascunho antes de ele sair, e decide
se o limite da sinalização de segurança é apertado o bastante para uma caixa de entrada real antes de
apontar um sistema de chamados ao vivo para este webhook.

## Próximos passos { #next-steps }

A mesma fonte **API** funciona para qualquer outra coisa que possa assinar e fazer POST de JSON — um
envio de formulário, uma alteração de listagem de marketplace, um alerta de monitoramento. Para uma caixa de correio
em vez dos chamados do seu próprio aplicativo, veja
[faça a triagem da sua caixa de entrada e rascunhe respostas](email-triage.md), que usa a fonte Gmail
em vez de uma entrega assinada.
