---
source_sha: "dbf40f028eaa"
title: "Chame um agente a partir da sua própria aplicação"
description: "Autentique-se, envie o cabeçalho da organização e execute um agente publicado via HTTP, depois leia o mesmo envelope de erro, orçamento e limite de taxa que qualquer outra superfície recebe."
---

# Chame um agente a partir da sua própria aplicação { #call-an-agent-from-your-own-application }

Chame um agente publicado da mesma forma que o console, o Slack e qualquer outra superfície fazem: um `POST` autenticado que passa pelo mesmo executor, a mesma verificação de orçamento e a mesma trava de aprovação. Esta página percorre a [API HTTP](../api.md) com um pequeno agente e cola respostas reais e enxutas dela. Este é um procedimento para executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo, e uma conta de membro para entrar.
- Um agente publicado sem nenhuma capacidade que precise de uma conta que você não tem — a execução registrada abaixo usa um sem nenhuma capacidade, então nada aqui depende de uma sandbox, uma coleção ou uma conexão MCP.

## Construa o agente { #build-the-agent }

Crie um agente em **Agentes → Novo agente**, selecione seu perfil de modelo, deixe a Toolbox vazia, defina um pequeno orçamento e limite de etapas, e defina instruções curtas:

```text
Você é um pequeno assistente de suporte acessível via API HTTP.
Responda brevemente, em duas ou três frases.
Se lhe perguntarem algo que você não pode saber, diga-o claramente em vez de adivinhar.
```

**Publicar** e copie seu id da URL ou de `GET /agents`.

## Autentique-se e execute { #authenticate-and-run-it }

Entre para obter um token de acesso, depois chame o endpoint de execução com ele e o cabeçalho da organização:

```bash
TOKEN=$(curl -s -X POST "$BASE/api/v1/auth/login" \
  -d "username=$EMAIL&password=$PASSWORD" | jq -r .access_token)

curl -s -X POST "$BASE/api/v1/agents/$AGENT_ID/run" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Organization-Id: $ORG_ID" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "In one sentence, what is a model profile?"}'
```

```python
import httpx

login = httpx.post(f"{BASE}/api/v1/auth/login",
                    data={"username": EMAIL, "password": PASSWORD})
token = login.json()["access_token"]

resp = httpx.post(
    f"{BASE}/api/v1/agents/{AGENT_ID}/run",
    headers={"Authorization": f"Bearer {token}", "X-Organization-Id": ORG_ID},
    json={"prompt": "In one sentence, what is a model profile?"},
)
resp.raise_for_status()
print(resp.json()["output"])
```

`X-Organization-Id` decide em qual tenant (organização) a chamada executa — veja [o cabeçalho da organização](../api.md#the-organization-header). Um cabeçalho `X-API-Key` funciona da mesma forma para um serviço sem nenhuma pessoa por trás dele; um JWT de membro é o que as duas chamadas acima usam.

## Faça streaming em vez disso { #stream-it-instead }

`ws://…/api/v1/ws/agent` é o mesmo socket autenticado que o próprio chat do console usa, com o token no subprotocolo (`access_token.<JWT>` e `chat`) em vez de um cabeçalho, porque o `WebSocket` de um navegador não consegue definir um. Um quadro carrega `message`, `agent_id` e um `conversation_id` opcional; o socket responde com eventos `text_delta` conforme o modelo escreve, `tool_call` e `tool_result` para cada etapa, `tool_approval_required` se uma ficar em espera, e `complete` com o uso da execução no final. Veja [streaming](../api.md#streaming).

## Trate erros, orçamentos e limites de taxa { #handle-errors-budgets-and-rate-limits }

Cada recusa volta como o mesmo envelope, `error.code`, `error.message` e `error.details`:

```json
{"error": {"code": "VALIDATION_ERROR", "message": "prompt: Field required",
  "details": {"fields": [{"field": "prompt", "message": "Field required"}]}}}
```

Uma execução que este endpoint aceita ainda passa pela governança: o [orçamento](../governance.md#budgets) é verificado antes da requisição ao modelo e a execução falha em vez de gastar demais, e uma ferramenta com trava [fica em espera aguardando aprovação](../governance.md#approvals) exatamente como faria no chat — um chamador de API não pode pular nenhum dos dois. A própria rota carrega um limite de taxa em vez de uma trava de permissão, indexado pelo chamador: 30 execuções por minuto por padrão (`RATE_LIMIT_RUN_PER_MINUTE`), recusadas com uma mensagem para esperar em vez de uma fila.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Uma execução normal | `status: "completed"`, uma string `output`, `cost_usd` e contagens de tokens |
| Sem cabeçalho `Authorization` | `401`, `www-authenticate: Bearer` |
| Um `X-Organization-Id` errado | `404`, `NOT_FOUND`, o mesmo formato de um agente que não existe |
| Um `agent_id` desconhecido | `404`, referenciando `agent_id` em `details` |
| Um corpo sem `prompt` | `422` (`VALIDATION_ERROR`), `details.fields` referencia o campo |
| Duas organizações, um chamador | A execução só vê o tenant nomeado no cabeçalho para aquela chamada |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter, agente `uc-api-demo`. `POST /run` com um prompt real respondeu `{"status": "completed", "cost_usd": "0.000582", "output": "A model profile is a structured description of an AI model's key characteristics, capabilities, limitations, and intended use cases."}`.

    Omitir `X-Organization-Id` **não** recusou a chamada aqui: ela recorreu à organização pessoal do membro conectado e executou lá, em vez de responder "no tenant to act in". Enviar um id de organização inventado voltou `404` com `"Organization not found or access denied"`. Omitir `Authorization` voltou `401` com `www-authenticate: Bearer`. Um corpo vazio voltou `422` com `details.fields: [{"field": "prompt", "message": "Field required"}]`, correspondendo exatamente ao envelope acima.

## Quando algo dá errado { #when-it-goes-wrong }

- **`404` em um id de agente que você sabe que existe.** Confira primeiro o cabeçalho da organização — uma leitura entre tenants responde `404`, idêntica a um agente ausente, de propósito.
- **`429` no meio de um teste de integração.** O limite de taxa da rota de execução é por chamador, não por agente; recue em vez de tentar novamente imediatamente.
- **Uma execução responde, mas nunca chega a uma ferramenta que você habilitou.** Confira Atividade em busca de uma aprovação em espera — o caminho HTTP pausa exatamente como o chat, e `POST /run` não se retoma sozinho.
- **O custo que você vê não bate com o próprio painel do seu provedor.** `cost_is_partial` na resposta diz se o número é um piso (valor mínimo) em vez de um valor final; um `true` aqui significa que parte da execução não pôde ser precificada.

## Registre o teste { #record-the-trial }

Guarde a requisição e a resposta para cada verificação, a versão do agente, e o perfil de modelo. Uma pessoa ainda decide qual capacidade um agente servidor a servidor pode ter, se ele precisa de sua própria chave de API em vez de uma compartilhada, e qual orçamento o limita — o endpoint aplica essas decisões, não as toma.

## Próximos passos { #next-steps }

Para um token que ninguém precisa renovar, use uma chave de API em vez de entrar para obter um JWT: [autenticação](../api.md#authenticating) cobre ambos. Para saber como as chamadas de ferramenta e o custo de uma execução aparecem depois que chegam ao produto, veja [governança](../governance.md#budgets).
