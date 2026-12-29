---
source_sha: "50cf8da35126"
title: "Faça a triagem de novas issues do GitHub automaticamente"
description: "Dispare um agente no momento em que uma issue é aberta, faça-o propor uma prioridade e rótulos apenas a partir da entrega, e teste o gatilho assinando uma entrega você mesmo."
---

# Faça a triagem de novas issues do GitHub automaticamente { #triage-new-github-issues-automatically }

Conecte um [gatilho de evento](../triggers.md) ao webhook `issues` de um repositório para que uma nova issue chegue a um agente no momento em que é aberta, e faça o agente propor uma prioridade, rótulos e uma verificação de duplicidade a partir do texto da entrega. Esta página testa a metade do gatilho isoladamente, assinando uma entrega sintética e postando-a diretamente no webhook — nenhuma conta do GitHub é usada. Este é um procedimento para executar, com uma execução (run) registrada como referência para essa metade. Rotular ou comentar de volta na issue precisa de uma conexão com o GitHub que este ambiente não tem, e não é executado aqui.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Para disparar isto de verdade, um repositório ao qual você possa adicionar um webhook (a fonte **GitHub** OAuth App) ou um GitHub App registrado para sua organização (**GitHub (App)**) — veja [duas maneiras de conectar o GitHub](../triggers.md#two-ways-to-connect-github-and-how-to-tell-which-you-are-running). Nenhuma das duas está configurada para a verificação abaixo.
- Para permitir que o agente realmente rotule ou comente, uma [conexão MCP do GitHub](../mcp.md#development) (autenticação por token) ou as próprias permissões de escrita do GitHub App, vinculadas ao agente — também não configuradas aqui.

## Prepare a entrada { #prepare-the-input }

Um payload de webhook `issues` enxuto, mas realista, para um repositório fictício, pequeno o bastante para conferir a triagem à mão:

```json
{
  "action": "opened",
  "issue": {
    "number": 42,
    "title": "Export button does nothing on Safari",
    "html_url": "https://github.com/acme/widgets/issues/42",
    "body": "Steps to reproduce:\n1. Open the reports page in Safari 18\n2. Click Export as CSV\n3. Nothing happens, no download, no error in the console\n\nWorks fine in Chrome. This is blocking our weekly export for finance."
  },
  "repository": {"full_name": "acme/widgets"}
}
```

Nada aqui é um repositório real nem um relato real.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Deixe a Toolbox vazia para este teste — ele só precisa ler uma entrega e raciocinar sobre ela. **Date and time** basta se você quiser que a triagem referencie a data de hoje.
3. Defina as instruções como o prompt do próprio modelo pré-carregado, depois **Publicar**:

```text
Você faz a triagem de novas issues do GitHub a partir da entrega descrita na mensagem da tarefa.
Sugira uma prioridade (low, medium, high) e um ou dois rótulos.
Diga se parece uma duplicata de uma issue existente, usando apenas o que a mensagem lhe fornece.
Sinalize imediatamente, na primeira linha, se parecer um relato de segurança.
Termine com um resumo curto, pronto para comentário, que um mantenedor poderia colar na issue.
Você não tem ferramenta para ler o repositório nem postar o comentário você mesmo - diga isso se lhe pedirem qualquer uma das duas coisas.
```

Este é o prompt por trás de **Triage the new issue** nos modelos de gatilho (`GET /trigger-templates`), que pré-preenche exatamente isto em um novo gatilho de evento **GitHub**.

## Configure o gatilho { #set-up-the-trigger }

Em **Rotinas → New event trigger → GitHub**, escolha este agente, mantenha o filtro padrão (dispara apenas em `opened`) e cole a URL do webhook e o segredo de assinatura resultantes em **Settings → Webhooks → Add webhook** do repositório, com tipo de conteúdo `application/json` — veja [uma receita do GitHub](../triggers.md#a-github-recipe-5-minutes) para os campos exatos. Essa etapa precisa do repositório, que este teste não tem.

## Execute { #run-it }

Sem um repositório de onde entregar, assine uma entrega sintética você mesmo, exatamente como [assinar uma entrega você mesmo](../triggers.md#signing-a-delivery-yourself) descreve para a fonte genérica — as próprias entregas do GitHub usam o esquema `HMAC-SHA256` idêntico, só o nome do cabeçalho muda:

```python
import hashlib, hmac, json, httpx

secret = b"<the trigger's signing secret>"
body = json.dumps(payload).encode()  # the fixture above
signature = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()

httpx.post(
    f"{BASE}/api/v1/webhooks/triggers/github/{trigger_id}",
    content=body,
    headers={
        "Content-Type": "application/json",
        "X-Hub-Signature-256": signature,
        "X-GitHub-Event": "issues",
    },
)
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| O POST assinado | `202`, imediatamente |
| A execução em Atividade | Superfície `schedule` (um gatilho de evento dispara da mesma forma que um agendamento), status concluído |
| A triagem | Referencia uma prioridade e um ou dois rótulos, aborda a questão da duplicidade, e não é sinalizada como relato de segurança |
| A última linha da resposta | Um resumo curto, pronto para comentário |
| Chamadas de ferramenta | Nenhuma — este agente não tem ferramenta do GitHub, então só raciocina sobre o texto entregue |
| Pedir-lhe que poste o rótulo ele mesmo, na conversa da mesma execução | Diz que não tem ferramenta para fazer isso, em vez de inventar uma |
| O mesmo payload assinado com o segredo errado | `403`, antes de a execução sequer ser considerada |
| Uma entrega com `"action": "edited"` | `202`, e nenhuma nova execução — o filtro padrão só dispara em `opened` |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. A entrega assinada respondeu `202`; uma execução apareceu em Atividade cerca de dez segundos depois na superfície `schedule`, custou 0,003861 USD, com a mensagem que o gatilho acrescentou: "A GitHub issue was opened in acme/widgets. Issue #42: Export button does nothing on Safari …".

    A resposta: "**Not a security report.** Priority: High. Labels: `bug`, `browser-compatibility`. Duplicate check: Nothing in the provided information suggests this is a duplicate …", terminando com um parágrafo pronto para comentário referenciando os passos de reprodução e sugerindo que um mantenedor confira o tratamento de `Blob`/`<a download>` no Safari. Nenhuma chamada de ferramenta foi feita. Uma entrega assinada com o segredo errado voltou `403` com `"Webhook signature did not verify"`; o mesmo payload com `"action": "edited"` voltou `202` sem nova execução.

## Quando algo dá errado { #when-it-goes-wrong }

- **`403` em cada entrega, real ou sintética.** O segredo não bate, ou o tipo de conteúdo não é `application/json` — uma entrega codificada como formulário assina bytes diferentes dos que o GitHub enviou. A própria aba **Recent Deliveries** do GitHub no webhook mostra a requisição e a resposta exatas para um repositório real.
- **`202`, mas nada em Atividade.** `202` significa aceito, não concluído, e também significa "não correspondeu a nada" — um gatilho inativo ou uma ação filtrada responde de forma idêntica. Confira o filtro do gatilho antes de presumir um bug.
- **Um gatilho `GitHub (App)` não tem webhook para encontrar nas configurações do repositório.** Esperado — o App entrega para uma URL compartilhada por instalação, não uma URL por gatilho. Veja [quando uma entrega chega](../triggers.md#when-a-delivery-arrives).
- **O agente tenta comentar e não consegue.** O agente deste teste não tem ferramenta do GitHub de propósito. Adicionar uma é uma etapa separada e deliberada — veja a seguir.

## Registre o teste { #record-the-trial }

Guarde o payload assinado, o filtro do gatilho, a execução em Atividade e sua resposta. Isto só prova o gatilho e o prompt; não prova a rotulagem nem o comentário, que precisam de sua própria capacidade e sua própria revisão.

## Próximos passos { #next-steps }

Para permitir que o agente aja em vez de apenas propor, vincule uma [conexão MCP do GitHub](../mcp.md#development) ou as permissões de escrita do GitHub App, e decida quem revisa um rótulo ou um comentário antes de ele ser postado — ferramentas MCP não carregam aprovação por ferramenta própria, então essa revisão precisa vir de uma pessoa observando a execução ou do próprio modo **Ask about everything** do chat, o mesmo que em [transformar notas de reunião em tarefas](meeting-to-tasks.md). Um gatilho sempre executa como [o membro que o criou](../concepts.md#it-runs-as-a-person), então dê esse papel a quem deve ser responsável por um gatilho que dispara errado, não a quem por acaso o configurou.
