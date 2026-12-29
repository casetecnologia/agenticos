#!/usr/bin/env bash
# A API pública a partir de um terminal, sem navegador em lugar nenhum: entre, emita uma
# chave de organização somente leitura, chame a API com ela e revogue a chave ao sair.
#
#   BASE=https://agenticos.example.com EMAIL=you@example.com PASSWORD=... \
#     bash docs/examples/public-api.sh
#
# ORG_ID escolhe a organização; sem ele, o script usa a sua pessoal.
# AGENT_ID, quando definido, também executa aquele agente e lê a execução de volta, o que precisa de uma
# chave com agents:run e runs:view - o script então emite uma com essas duas.
# Precisa de curl e jq. Veja docs/api.md#without-a-browser.
set -euo pipefail

: "${BASE:?defina BASE como a origem da implantação, ex.: http://localhost:8000}"
: "${EMAIL:?defina EMAIL}"
: "${PASSWORD:?defina PASSWORD}"
API="$BASE/api/v1"

# O login recebe um corpo de formulário, o grant de senha do OAuth2, não JSON.
SESSION=$(curl -fsS -X POST "$API/auth/login" \
  -d "username=$EMAIL" --data-urlencode "password=$PASSWORD" | jq -r .access_token)
as_member() { curl -sS --fail-with-body -H "Authorization: Bearer $SESSION" -H "X-Organization-Id: $ORG_ID" "$@"; }

if [[ -z "${ORG_ID:-}" ]]; then
  ORG_ID=$(curl -fsS "$API/orgs" -H "Authorization: Bearer $SESSION" \
    | jq -r '[.items[] | select(.is_personal)][0].id')
fi

if [[ -n "${AGENT_ID:-}" ]]; then
  SCOPES='["agents:view", "agents:run", "runs:view"]'
else
  SCOPES=$(as_member "$API/api-keys/scopes" | jq -c '.presets[] | select(.id == "read_only") | .scopes')
fi

# O gerenciamento de chaves é só por sessão, por design, para uma chave vazada não poder gerar outra.
CREATED=$(as_member -X POST "$API/api-keys" -H "Content-Type: application/json" \
  -d "{\"name\": \"public-api example\", \"scopes\": $SCOPES}")
KEY_ID=$(jq -r .id <<<"$CREATED")
KEY=$(jq -r .key <<<"$CREATED")
trap 'as_member -X DELETE "$API/api-keys/$KEY_ID" >/dev/null && echo "chave revogada $KEY_ID"' EXIT
echo "chave emitida $(jq -r .prefix <<<"$CREATED") com $SCOPES"

# Daqui em diante só a chave é usada: sem sessão, sem cabeçalho de organização.
as_key() { curl -sS --fail-with-body -H "Authorization: Bearer $KEY" "$@"; }

echo "permissões: $(as_key "$API/me/permissions" | jq -c '[.permissions[].permission]')"
echo "agentes:     $(as_key "$API/agents?limit=5" | jq -r '[.items[].name] | join(", ")')"
echo "execuções:   $(as_key "$API/runs?limit=5" | jq -r '.total')"

# Uma rota fora das permissões da chave é recusada com o envelope de erro.
REFUSED=$(curl -sS -o /dev/null -w '%{http_code}' -X POST "$API/agents" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" -d '{}')
echo "criar um agente com esta chave responde $REFUSED"

if [[ -n "${AGENT_ID:-}" ]]; then
  # A primeira chamada abre uma conversa; a segunda a continua, e o agente
  # lê o que foi dito antes (docs/api.md#running-an-agent).
  ANSWER=$(as_key -X POST "$API/agents/$AGENT_ID/run" -H "Content-Type: application/json" \
    -d '{"prompt": "Remember the word: heron. Reply with one word: ready"}') \
    || { echo "execução recusada: $ANSWER" >&2; exit 1; }
  echo "resposta:    $(jq -r .output <<<"$ANSWER")"
  as_key "$API/runs/$(jq -r .run_id <<<"$ANSWER")" | jq -c '{status, input_tokens, output_tokens, cost_usd}'
  CONVERSATION=$(jq -r .conversation_id <<<"$ANSWER")
  AGAIN=$(as_key -X POST "$API/agents/$AGENT_ID/run" -H "Content-Type: application/json" \
    -d "{\"prompt\": \"Which word did I ask you to remember?\", \"conversation_id\": \"$CONVERSATION\"}") \
    || { echo "execução recusada: $AGAIN" >&2; exit 1; }
  echo "lembrou:     $(jq -r .output <<<"$AGAIN")"
  echo "turnos:      $(as_key "$API/conversations/$CONVERSATION/transcript" | jq -r '.total')"
fi
