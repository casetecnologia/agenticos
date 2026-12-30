---
source_sha: "5f275e3e8115"
---

# O catálogo de capacidades (capabilities) { #the-capability-catalog }

Tudo o que um agente pode *fazer* vem de um de dois lugares: uma capacidade
registrada no código desta implantação, ou um [servidor MCP](../mcp.md) que alguém
conectou. Esta página é a primeira lista.

Uma capacidade é a unidade que vale ligar ou desligar — uma linha no Builder (construtor), uma
entrada na especificação (spec). Ela deliberadamente não é "uma ferramenta": busca de conhecimento é uma única
decisão para a pessoa configurando um agente, e se ela expõe uma função
hoje e três no próximo mês não é problema dela. Capacidades também cobrem coisas
que não são ferramentas de forma alguma, razão pela qual `thinking` e `clock` estão aqui sem nenhuma
ferramenta listada.

!!! note "A API é autoritativa, esta página é um snapshot"

    `GET /api/v1/agents/capabilities` serve o registro como ele está na implantação em execução,
    incluindo qualquer coisa adicionada desde que esta página foi escrita. O Builder
    renderiza seu seletor e seus formulários de configuração a partir dessa resposta. Se os dois
    discordarem, a API está certa.

O Builder explica capacidades no idioma do console e as agrupa por tarefa: trabalho cotidiano, conhecimento e memória, pesquisa web, saídas, delegação, automação e canais. Capacidades habilitadas aparecem primeiro dentro de cada grupo, seguidas pelas recomendadas. Ajuste avançado de execução é recolhido por último e abre quando buscado. Esses grupos de interface não mudam as categorias do registro ou IDs de capacidade armazenados.

**Delegate to agents** (Delegar a agentes) contém subagentes, **Claude Code & Codex** (`coding_agent`) e **Other installed agents** (Outros agentes instalados) (`external_acp`). Esses delegam tarefas a outro harness; escolher um modelo de assinatura em vez disso mantém o ambiente de execução Pydantic AI e ferramentas do AgenticOS. Coding Agent permanece habilitado no modelo padrão do AgenticOS.

Nas configurações de uma capacidade, limites, tempos de vida de cache, prompts e outro ajuste ficam
recolhidos sob **Advanced settings** (Configurações avançadas), que abre por conta própria onde quer que um deles tenha sido
definido.

As capacidades vinculadas no agente inicial — o modelo **AgenticOS**, que uma
organização nova recebe em sua primeira execução — carregam um selo **Recommended** (Recomendado), e um
agente feito com **Novo agente** começa com exatamente essas capacidades ligadas, configuradas como
o modelo as configura, junto com as instruções, skills (habilidades),
ferramentas da plataforma e orçamento do modelo. O autor desse agente novo desliga o que ele não deve fazer.

Quaisquer capacidades com que um agente termine, cada execução (run) é informada quais ele tem e
quais não tem, sob **Your setup** (Sua configuração) em suas instruções — para que ele descreva apenas
o que pode fazer, e diga o que teria de ser ligado para o resto. Um agente
com skills é informado por último, sob **Your skills** (Suas skills), para abrir aquela dentro da qual uma pergunta cai
com `read_skill`; pedir uma skill com o cartão em vez disso é
respondido com isso.

Quando uma solicitação precisa de uma capacidade que o agente não tem, o agente mostra um cartão para essa capacidade no chat,
com o motivo da solicitação. Alguém que pode editar o agente liga a capacidade a partir do cartão,
vinculada como o agente inicial a vincula e verificada como uma publicação a verifica. Ela é publicada
de imediato apenas quando o rascunho não detinha nada não publicado e eles podem publicar;
de outra forma, ela espera no rascunho pelo Builder. Qualquer outra pessoa pede ao proprietário do agente
a partir do cartão, e o proprietário recebe uma notificação que abre a Toolbox (Caixa de ferramentas) do agente.

Duas delas dependem do que a implantação roda. O workspace (espaço de trabalho) é um contêiner no
próprio serviço sandbox da implantação, que bootstrap e a primeira publicação
registram como o padrão da organização; sem um, ele mantém apenas arquivos. O navegador web
é apontado para o serviço de navegador da implantação
(`BROWSER_SIGN_IN_CDP_URL`), e deixado de fora onde não há nenhum.

## Erros de ferramenta e recuperação { #tool-errors-and-recovery }

Em execuções de texto, falhas de validação, ferramenta indisponível e execução inesperada retornam
um objeto `error` com um `id`, `code`, `tool`, `execution`, `message`, `issues` e
`recovery`. Problemas de validação referenciam o
`field`, código de validação `code` e `expected_type`, com uma mensagem de correção ou exemplo.
Por exemplo, um ID de fluxo de trabalho (workflow) deve ser um UUID retornado pela descoberta de fluxo de trabalho; um array
de nomes de campo deve ser enviado como `["name", "primary_ip"]`, não uma string separada por vírgulas.
Campos obrigatórios ausentes são nomeados individualmente. Restrições de valor dão suas escolhas permitidas,
limites numéricos, contagens de itens ou comprimento exigido.

Validação de argumentos MCP usa o esquema anunciado sem buscar referências externas.
Verificações de esquema rodam em processos isolados com concorrência limitada e
um prazo. Esquemas inválidos, não resolvidos ou recursivos, e verificações que excedem o
prazo, retornam `tool_unavailable` antes do despacho.

`execution` é `not_started` quando validação ou registro rejeita a chamada antes da
invocação, `started` quando um início é estabelecido, e `unknown` quando uma falha
deixa o resultado incerto. Um tempo limite após invocação não estabelece que
a ação falhou. Verifique seu status de execução antes de tentar novamente.

| Código de erro | Recuperação |
|---|---|
| `invalid_arguments` | `correct_arguments`: corrija o campo nomeado antes de tentar novamente. |
| `tool_unavailable` | `rediscover_tools`: encontre as ferramentas e rotas de invocação disponíveis neste contexto. |
| `capacity_reached` | `stop`: a plataforma está em um limite de capacidade e nada rodou; diga à pessoa o que o erro diz para fazer. |
| `permission_denied` | `stop`: explique a recusa. |
| `transient_failure` | `retry` quando o resultado é conhecido e outra tentativa é segura; de outra forma, `inspect_execution_status`. |
| `execution_unknown` | `inspect_execution_status`: estabeleça primeiro o resultado da ação existente. |

Se a política de workspace recusar um caminho antes do despacho, a ferramenta retorna
`permission_denied` com `execution: not_started`. A operação recusada para,
e o agente ainda pode explicar a recusa ao usuário.

Descoberta não torna cada nome de ferramenta retornado diretamente chamável. Uma falha de registro
diz que a ferramenta está indisponível no contexto de invocação atual; ela não
estabelece permissão de usuário ausente. O ambiente de execução fornece uma rota suportada apenas
quando pode estabelecer uma. Instruções de recuperação dizem ao agente para seguir essa
rota, corrigir argumentos específicos e ficar com a tarefa: uma consulta de fluxo de trabalho falha
não justifica buscar no sistema de arquivos.

O mesmo erro estruturado chega ao modelo e à transcrição salva quando uma chamada aprovada
retoma. Exceções inesperadas expõem uma explicação concisa e tipo de exceção
onde seguro; mensagens upstream não confiáveis e tracebacks internos ficam em logs do servidor.
Use o `id` do erro para encontrar a entrada de log detalhada correspondente.

Quando `run_code` relata uma falha de ferramenta aninhada, `cause_tool` e `cause_execution`
identificam essa chamada e se ela começou. O ID do erro e problemas de campo sobrevivem
à fronteira da sandbox. Um resultado externo desconhecido ainda exige verificar ações anteriores
antes de repetir o script.

Erros de compilador retêm um diagnóstico seguro e localização no código-fonte quando disponível,
incluindo o identificador ofensor para nomes não resolvidos. O diagnóstico omite código-fonte bruto,
tracebacks internos e mensagens de exceção arbitrárias.

Limpar resultados de ferramenta retém envelopes de erro controlados, mesmo quando o número configurado
de resultados retidos é zero. Resumos e janelas deslizantes ainda podem reduzir
trocas mais antigas.

Esgotamento de orçamento, bloqueios de barreira de proteção (guardrail), paradas de loop e limites de uso de modelo ainda terminam
a execução e retêm sua contabilidade existente. O modo código preserva essas paradas
através da fronteira da sandbox.

## O que é distribuído { #what-ships }

| id | Nome | Categoria | Ferramentas | Escopo | Chave | Voz |
|---|---|---|---|---|---|---|
| `knowledge` | Busca de conhecimento | knowledge | `search_documents`, `view_picture`, `read_document` | `knowledge:read` | — | como está |
| `skills` | Skills | knowledge | `read_skill_resource` | `knowledge:read` | — | adaptado |
| `context` | Contexto | knowledge | `list_context`, `read_context` | — | — | como está |
| `memory_files` | Memória | knowledge | `list_memory`, `read_memory`, `write_memory`, `edit_memory`, `delete_memory`, `remember`, `recall`, `correct_memory`, `share_memory` | — | — | como está |
| `conversation_search` | Conversas passadas | knowledge | `search_conversations`, `read_conversation` | `conversations:read` | — | como está |
| `workflows` | Fluxos de trabalho | automation | `list_workflows`, `run_workflow`, `get_workflow_run` | `workflows:run` | — | como está |
| `web_research` | Busca web | research | `web_search` | `web:read` | para serviços pagos | como está |
| `web_fetch` | Ler páginas web | research | `web_fetch` | `web:fetch` | — | como está |
| `browser_use` | Navegador web | research | `browse_web`, `browser_open`, `browser_new_tab`, `browser_tabs`, `browser_switch_tab`, `browser_close_tab`, `browser_read`, `browser_click`, `browser_type`, `browser_select`, `browser_scroll`, `browser_back` | `web:browse` | via o extra `browser` | entregue |
| `computer_use` | Uso do computador | research | `computer_screenshot`, `computer_act`, `computer_apps`, `computer_save_screenshot` | `computer:use` | para um daemon | entregue |
| `code_execution` | Cálculos | analysis | `run_python` | `code:execute` | — | como está |
| `mirage` | Terminal virtual | analysis | `mirage_ls`, `mirage_read_file`, `mirage_glob`, `mirage_grep`, `mirage_write_file`, `mirage_edit_file`, `mirage_execute` | — | por pasta, via o extra `mirage` | entregue |
| `charts` | Gráficos | analysis | `create_chart` | — | — | como está |
| `visuals` | Visuais | analysis | `draw`, `revise_visual`, `list_visuals`, `read_visual`, `preview_visual` | — | — | como está |
| `image_generation` | Geração de imagem | analysis | `generate_image` | — | exigida | como está |
| `text_to_speech` | Texto para fala | analysis | `generate_speech` | — | exigida | como está |
| `video_generation` | Geração de vídeo | analysis | `generate_video` | — | exigida | entregue |
| `coding_agent` | Agente de codificação | analysis | `run_coding_agent` | `sandbox:execute` | exigida | entregue |
| `monitor` | Observar um comando | analysis | `start_monitor`, `list_monitors`, `stop_monitor` | `sandbox:execute` | — | entregue |
| `subagents` | Subagentes | reasoning | `task`, `check_task`, `wait_tasks`, `list_active_tasks`, `answer_subagent`, `send_message_to_subagent`, `soft_cancel_task`, `hard_cancel_task`, `create_agent`, `delegate` | `agents:delegate` | — | entregue |
| `background_tasks` | Tópicos em segundo plano | reasoning | `start_background_task`, `list_background_tasks`, `stop_background_task` | — | — | entregue |
| `planning` | Planejamento | reasoning | `write_plan`, `read_plan`, `add_task`, `update_task_status`, `update_task_statuses`, `remove_task`, `add_subtask`, `set_dependency`, `get_available_tasks` | — | — | como está |
| `thinking` | Pensamento | reasoning | nenhuma, por desenho | — | — | mapeado |
| `system_reminders` | Lembretes de instrução | reasoning | nenhuma, por desenho | — | — | sem efeito |
| `tool_search` | Busca de ferramentas | utility | nenhuma, por desenho | — | — | descartado |
| `clock` | Data e hora | utility | nenhuma, por desenho | — | — | como está |
| `guardrails` | Barreiras de proteção | utility | nenhuma, por desenho | — | — | em transcrições |
| `compaction` | Conversas longas | utility | nenhuma, por desenho | — | — | sem efeito |
| `media` | Descarregamento de mídia | utility | nenhuma, por desenho | — | — | sem efeito |
| `run_limits` | [Limites de execução](#run-limits) | utility | nenhuma, por desenho | — | — | sem efeito |
| `require_verification` | [Exigir verificação](#require-verification) | utility | nenhuma, por desenho | — | — | sem efeito |
| `completion_check` | [Verificação de conclusão](#completion-check) | utility | nenhuma, por desenho | — | — | sem efeito |
| `tool_output_limits` | Limites de saída de ferramenta | utility | `read_tool_result` | — | — | como está |
| `history_shelf` | [Prateleira de histórico](#history-shelf) | utility | `recall_tool_call` | — | — | como está |
| `artifacts` | Aplicativos | utility | `publish_artifact`, `read_artifact`, `list_artifacts`, `preview_artifact`, `export_artifact`, `share_artifact` | — | — | como está |
| `channel_tools` | Consulta de canal de chat | channels | `get_channel_info`, `list_channel_members`, `search_channels`, `read_channel_history`, `send_channel_file` | — | — | não disponível |
| `phone_calls` | [Chamadas telefônicas](../voice.md#telephone-calls) | channels | `get_phone_contact_policy`, `call_me`, `list_phone_transfer_contacts`, `transfer_phone_call`, `end_phone_call` | `endpoint_id` | — | — |
| `ask_user` | Perguntar ao usuário | utility | `ask_user_question` | — | — | na tela |
| `drafts` | Rascunhos | utility | `write_draft` | — | — | não disponível |
| `follow_ups` | Acompanhamentos | utility | `offer_buttons`, `suggest_next_steps`, `propose_setup` | — | — | não disponível |
| `http_files` | Arquivos HTTP | integrations | `download_project_file`, `download_project_files`, `upload_project_file` | `projects:read`, `projects:write`, `sandbox:execute`, `web:fetch` | HTTP | entregue |

Sete daquelas não têm ferramentas de propósito. `thinking` muda como o modelo roda,
e não aquilo a que ele pode ter acesso, `clock` adiciona o dia da semana, data e hora às instruções,
`tool_search` contribui sua função de busca apenas uma vez que envolve um conjunto de ferramentas que
tem ferramentas adiadas — isoladamente, ele não declara nada — `guardrails` inspeciona e
reescreve o texto fluindo através de uma execução, `compaction` reescreve o histórico que uma
solicitação carrega, `media` reescreve como um histórico compactado é *armazenado*, e
`system_reminders` anexa texto de orientação à cauda da solicitação.

`run_limits`, `require_verification` e `completion_check` também não têm nenhuma: eles mantêm uma execução a limites e verificações.

Nenhuma das sete deixa nada para uma pessoa aprovar, portanto nenhuma
declara uma ferramenta. Uma capacidade genuinamente sem
ferramentas diz isso com `tools=()`, em vez de omitir o argumento; veja
[Adicionar uma capacidade](../howto/add-capability.md).

**Esta coluna é o que uma capacidade declara, o que nem sempre é o que um modelo recebe como oferta.** `http_files` oferece apenas o que está configurado: nenhuma pasta de download significa nenhuma ferramenta de download, nenhum endereço de upload, nenhuma ferramenta de upload. Na delegação, `create_agent` e `delegate`
aparecem apenas sob `allow_dynamic`, e `answer_subagent` não aparece para ninguém de forma alguma —
ambos explicados sob [Delegação](#delegation) abaixo.

**A coluna Voz é o que uma capacidade faz em uma [chamada de voz](../voice.md#what-a-call-can-use).**
*Como está* roda inalterado. Skills *adaptadas* carregam como instruções sob demanda,
sem sua ferramenta de leitura. Busca de ferramentas *descartada* dá à chamada suas ferramentas MCP
diretamente, porque as ferramentas de uma chamada são fixas quando ela conecta. Pensamento *mapeado*
se torna a própria configuração de raciocínio do modelo em tempo real. *Entregue* roda no
próprio modelo de texto do agente, ao qual a chamada entrega uma tarefa
([Entregar trabalho](../voice.md#handing-work-off)); o cartão Voz do Builder
lista aqueles para um agente que os tem, e assim também Work (Trabalho) enquanto ferramentas rodam, que
apenas envia uma ferramenta entregue para o segundo plano. *Na tela* faz suas perguntas no
cartão da vista de chamada em `/chat`. Consulta de canal de chat é *não disponível*, porque
uma chamada nunca é feita em um canal, e nem Acompanhamentos, cujos botões uma chamada
não tem onde mostrar. *Sem efeito* marca três que trabalham nas solicitações de modelo de uma execução de texto
e seu histórico armazenado, que uma chamada não envia.

Barreiras de proteção examinam as transcrições da chamada. O resultado de uma ferramenta é examinado, e
bloqueado, antes de o agente lê-lo; a verificação antes de uma ferramenta rodar é a
aprovação, para ferramentas que precisam de uma. Barreiras de proteção não examinam os argumentos de uma ferramenta.
A API do catálogo carrega como cada capacidade participa como seu campo `voice`:
`live` no próprio modelo da chamada, `hand_off`, ou `never`.

**Uma delas não está na Toolbox de forma alguma.** `channel_tools` é escolhida por bot vinculado
sob *Where this agent is available* (Onde este agente está disponível), e publicar recusa uma spec que
tenta carregá-la — veja [Consulta de canal de chat](#chat-channel-lookup).

## Arquivos HTTP { #http-files }

Selecione um projeto sandboxd e uma credencial HTTP do cofre restrita à origem do serviço. Defina a pasta de download HTTPS terminando com uma barra e escolha Bearer ou token. Solicite um arquivo ou até 32 por lote. Downloads exigem Content-Length. Até quatro executam simultaneamente, com duas novas tentativas para erros transitórios de rede ou de servidor. Membros do projeto podem ver os arquivos baixados. O encerramento da execução remove entradas temporárias, mesmo em caso de falha ou de uma pausa para aprovação. Use `temporary=false` para uma cópia retida em `uploads/`. Verifique o armazenamento temporário após uma falha do worker.

Para enviar um arquivo de `outputs/`, configure um endpoint HTTPS fixo que aceite o campo multipart `file`. Por padrão, cada upload pede que você aprove o nome do arquivo e o SHA-256. No chat web, o consentimento **Aprovar tudo** de um usuário autorizado pode cobrir uploads naquele chat sem um clique separado para cada arquivo. O servidor transmite em streaming um snapshot temporário em disco após verificar seu SHA-256. Ele nunca tenta novamente um POST automaticamente. Deixe a URL de upload vazia para desativar o envio.

## O que uma avaliação executa { #what-an-eval-runs }

Uma avaliação (eval) executa o agente de verdade, portanto ela executa uma ferramenta apenas quando a ferramenta lê
os próprios dados desta implantação, ou tem acesso a uma conexão de teste do
[ambiente](../environments.md#in-an-eval). Cada capacidade declara quais de
suas ferramentas apenas leem — `read_only`, ao lado de `side_effecting` — e uma ferramenta que
não declara nada escreve. Estas são as ferramentas que escrevem, e que uma avaliação retém
e registra:

| id | Ferramentas que escrevem |
|---|---|
| `artifacts` | `publish_artifact`, `export_artifact`, `share_artifact` |
| `ask_user` | `ask_user_question` |
| `background_tasks` | `start_background_task`, `list_background_tasks`, `stop_background_task` |
| `browser_use` | `browse_web`, `browser_open`, `browser_new_tab`, `browser_tabs`, `browser_switch_tab`, `browser_close_tab`, `browser_read`, `browser_click`, `browser_type`, `browser_select`, `browser_scroll`, `browser_back` |
| `channel_actions` | `react_to_chat_message`, `send_chat_message` |
| `coding_agent` | `run_coding_agent` |
| `computer_use` | `computer_screenshot`, `computer_act`, `computer_apps`, `computer_save_screenshot` |
| `drafts` | `write_draft` |
| `excel` | `excel_append_rows` |
| `external_acp` | `run_acp_agent`, `inspect_acp_agent` |
| `follow_ups` | `offer_buttons`, `suggest_next_steps`, `propose_setup` |
| `gmail` | `gmail_create_draft`, `gmail_modify_labels`, `gmail_send_message` |
| `google_calendar` | `google_calendar_create_event`, `google_calendar_update_event` |
| `google_docs` | `google_docs_batch_update`, `google_docs_create` |
| `google_drive` | `google_drive_copy_file`, `google_drive_upload_file` |
| `http_files` | `download_project_file`, `download_project_files`, `upload_project_file` |
| `google_sheets` | `google_sheets_append_rows`, `google_sheets_batch_update`, `google_sheets_create`, `google_sheets_update_cells` |
| `google_slides` | `google_slides_batch_update`, `google_slides_create` |
| `image_generation` | `generate_image` |
| `memory_files` | `write_memory`, `edit_memory`, `delete_memory`, `remember`, `correct_memory`, `share_memory` |
| `microsoft_files` | `microsoft_files_upload_file` |
| `mirage` | `mirage_ls`, `mirage_read_file`, `mirage_glob`, `mirage_grep`, `mirage_write_file`, `mirage_edit_file`, `mirage_execute` |
| `monitor` | `start_monitor`, `list_monitors`, `stop_monitor` |
| `odoo_accounting` | `odoo_accounting_create_invoice_lines`, `odoo_accounting_create_invoices`, `odoo_accounting_post_invoices`, `odoo_accounting_update_invoice_lines`, `odoo_accounting_update_invoices` |
| `odoo_contacts` | `odoo_contacts_create_contacts`, `odoo_contacts_update_contacts` |
| `odoo_crm` | `odoo_crm_create_leads`, `odoo_crm_update_leads` |
| `odoo_inventory` | `odoo_inventory_confirm_transfers`, `odoo_inventory_create_moves`, `odoo_inventory_create_products`, `odoo_inventory_create_transfers`, `odoo_inventory_reserve_transfers`, `odoo_inventory_update_moves`, `odoo_inventory_update_products`, `odoo_inventory_update_transfers`, `odoo_inventory_validate_transfers` |
| `odoo_projects` | `odoo_projects_create_projects`, `odoo_projects_create_tasks`, `odoo_projects_update_projects`, `odoo_projects_update_tasks` |
| `odoo_sales` | `odoo_sales_confirm_orders`, `odoo_sales_create_order_lines`, `odoo_sales_create_orders`, `odoo_sales_update_order_lines`, `odoo_sales_update_orders` |
| `outlook_calendar` | `outlook_calendar_create_event`, `outlook_calendar_update_event` |
| `outlook_mail` | `outlook_mail_create_draft`, `outlook_mail_send_mail` |
| `phone_calls` | `get_phone_contact_policy`, `list_phone_transfer_contacts`, `call_me`, `transfer_phone_call`, `end_phone_call` |
| `sandbox` | `write_file`, `edit_file`, `execute` |
| `slack` | `slack_open_dm`, `slack_post_message`, `slack_react` |
| `teams` | `teams_post_channel`, `teams_post_message` |
| `text_to_speech` | `generate_speech` |
| `video_generation` | `generate_video` |
| `visuals` | `draw`, `revise_visual`, `read_visual` |
| `word` | `word_write_document` |
| `workflows` | `run_workflow` |

Cada outra ferramenta acima apenas lê, mas ler não é suficiente para rodar em uma avaliação.
Uma avaliação roda texto que ninguém revisou ainda — variantes do Improve, uma mudança de skill
sob verificação — e uma leitura ainda pode carregar o que o modelo coloca nela para fora da
implantação. Portanto, uma avaliação roda uma leitura apenas quando ela está em uma lista escrita de leituras
que ficam dentro (`LIVE_IN_ISOLATION` em `app/agents/isolation.py`), e retém
estas, registradas com o motivo `external`:

| id | Ferramentas que apenas leem e ainda são retidas |
|---|---|
| `artifacts` | `preview_artifact` |
| `channel_actions` | `list_chat_connections`, `find_chat_channels`, `read_chat_messages` |
| `channel_tools` | `get_channel_info`, `list_channel_members`, `search_channels`, `read_channel_history`, `send_channel_file` |
| `excel` | `excel_list_sheets` |
| `gmail` | `gmail_list_labels`, `gmail_read_message`, `gmail_read_thread`, `gmail_search_threads` |
| `google_calendar` | `google_calendar_free_busy`, `google_calendar_list_events` |
| `google_docs` | `google_docs_read` |
| `google_drive` | `google_drive_file_metadata`, `google_drive_read_file`, `google_drive_search_files` |
| `google_sheets` | `google_sheets_read`, `google_sheets_read_range` |
| `google_slides` | `google_slides_read` |
| `imap_mail` | `imap_mail_read_message`, `imap_mail_search_messages` |
| `microsoft_files` | `microsoft_files_list_children`, `microsoft_files_read_file`, `microsoft_files_read_metadata`, `microsoft_files_search_files` |
| `odoo_accounting` | `odoo_accounting_fields_invoice_lines`, `odoo_accounting_fields_invoices`, `odoo_accounting_read_invoice_lines`, `odoo_accounting_read_invoices`, `odoo_accounting_search_invoice_lines`, `odoo_accounting_search_invoices` |
| `odoo_contacts` | `odoo_contacts_fields_contacts`, `odoo_contacts_read_contacts`, `odoo_contacts_search_contacts` |
| `odoo_crm` | `odoo_crm_fields_leads`, `odoo_crm_read_leads`, `odoo_crm_search_leads` |
| `odoo_inventory` | `odoo_inventory_fields_moves`, `odoo_inventory_fields_products`, `odoo_inventory_fields_stock_levels`, `odoo_inventory_fields_transfers`, `odoo_inventory_read_moves`, `odoo_inventory_read_products`, `odoo_inventory_read_stock_levels`, `odoo_inventory_read_transfers`, `odoo_inventory_search_moves`, `odoo_inventory_search_products`, `odoo_inventory_search_stock_levels`, `odoo_inventory_search_transfers` |
| `odoo_projects` | `odoo_projects_fields_projects`, `odoo_projects_fields_tasks`, `odoo_projects_read_projects`, `odoo_projects_read_tasks`, `odoo_projects_search_projects`, `odoo_projects_search_tasks` |
| `odoo_sales` | `odoo_sales_fields_order_lines`, `odoo_sales_fields_orders`, `odoo_sales_read_order_lines`, `odoo_sales_read_orders`, `odoo_sales_search_order_lines`, `odoo_sales_search_orders` |
| `outlook_calendar` | `outlook_calendar_free_busy`, `outlook_calendar_list_events` |
| `outlook_mail` | `outlook_mail_read_message`, `outlook_mail_search_messages` |
| `slack` | `slack_list_channels`, `slack_list_users`, `slack_lookup_user`, `slack_my_mentions`, `slack_read_history`, `slack_read_thread`, `slack_search_messages` |
| `teams` | `teams_list_chats`, `teams_read_channel`, `teams_read_messages` |
| `visuals` | `preview_visual` |
| `web_fetch` | `web_fetch`, quaisquer que sejam seus `allowed_domains` |
| `web_research` | `web_search` |
| `word` | `word_read_document` |

Um vínculo de `web_fetch` ou `web_research` que entrega a chamada ao provedor de modelo
(`native`, ou `auto` para uma busca) é construído com o próprio método desta implantação
em uma avaliação, para que a chamada chegue à guarda e seja retida. Uma ferramenta adicionada ao
registro é retida até ser colocada na lista.

Delegação fica na lista: um delegado desta implantação roda sob o mesmo
isolamento, e suas próprias ferramentas são mantidas às suas próprias declarações. Um delegado que
é agente de outro sistema ([A2A](#remote-agents)) não é: uma tarefa para ele é retida
com o motivo `external`, e o próprio delegado é construído sem seu
endpoint ou sua chave.

`side_effecting` e `read_only` respondem perguntas diferentes: o primeiro marca as
ferramentas que o Builder mostra como agindo no mundo, e não barra nada por conta própria; o
segundo diz se uma ferramenta muda qualquer coisa. Uma ferramenta não declarada é
não marcada pelo primeiro e bloqueada pelo segundo.

Um ambiente pode trocar a chave do cofre de uma capacidade por uma de teste, mas uma chave trocada
não torna uma escrita segura por conta própria: a chave de `browser_use` é para o
navegador hospedado ou seu proxy, enquanto seu `cdp_url` ainda referencia o navegador que
clica. Uma
capacidade declara `test_key_isolates` apenas quando a chave sozinha escolhe para onde suas
escritas vão, e nunca com uma URL, host ou endpoint em sua configuração. Nenhuma capacidade distribuída
o declara, portanto em uma avaliação cada escrita acima é registrada, não executada,
qualquer que seja a chave que detém.

## Busca de conhecimento { #knowledge-search }

`search_documents` — *Buscar nos documentos da organização trechos relevantes para
uma pergunta.*

Busca nas coleções que a spec do agente vincula e cita o que usou. O modelo
pergunta *o que* buscar, nunca *onde*: coleções são resolvidas a partir da spec
antes da execução e entregues à capacidade, para que um agente não possa ter acesso a uma coleção
que ninguém conectou a ele.

Cada resultado informa seu documento e onde nele está a correspondência. Um PDF, uma apresentação
ou um arquivo de processamento de texto como `.doc`, `.odt` ou `.rtf` dá a página. Um
arquivo Markdown, uma planilha, uma página web ou uma imagem não tem página que um leitor possa abrir.
Ele dá apenas o nome do documento, como arquivos de texto simples e `.docx`. Trechos não
retêm fronteiras de seção confiáveis, portanto uma linha inicial com hash não é inferida como sendo
um título: ela pode ser um comentário de código de um bloco que começou em um trecho anterior.

Isso é decidido a partir do tipo do documento quando o resultado é mostrado, portanto uma coleção
ingerida anteriormente não precisa de reingestão.

| Configuração | Padrão | Faixa |
|---|---|---|
| `default_top_k` | 5 | 1–50 |
| `self_query_enabled` | `false` | ligado / desligado |
| `query_analysis_mode` | `off` | `off`, `multi_query`, `hyde` |
| `query_analysis_max_variants` | 3 | 1–5 |
| `parent_context` | `off` | `off`, `window`, `parent` |
| `read_documents` | `false` | ligado / desligado |

**Um documento, uma edição.** O modelo pode nomear um `document`, no todo ou em parte, para buscar apenas aquele: sua edição atual, ou a `edition` que pede por rótulo. Um nome que se encaixa em vários documentos ou nenhum não busca nada e responde com até dez nomes que funcionam, apenas das coleções às quais o agente está vinculado. Uma nota acima dos resultados diz, para cada documento com [edições mais antigas](../file-processing.md#editions-of-one-document), qual arquivo é a edição atual e quais mais antigas foram deixadas de fora. Nenhum filtro é inferido para tal busca, e ela não é contada como uma lacuna de conhecimento.

`view_picture` — *Abrir uma figura de um documento, para olhá-la e mostrá-la ao
usuário.*

Uma figura descrita chega ao índice como
`<image_description id="…">…</image_description>` dentro do trecho onde estava.
Quando a tag carrega um `id`, o modelo pode passá-lo a `view_picture`: a figura
volta ao modelo como uma imagem e mostra no chat sob seu nome de documento
e página. O mesmo escopo da busca se aplica — uma figura de uma coleção à qual o
agente não está vinculado é relatada como não encontrada. Uma figura que não é PNG, JPEG,
GIF ou WebP é recusada, e a cota de arquivos da execução se aplica, reservada antes de a
figura ser lida. Uma execução abre no máximo 8 figuras, e nenhuma maior que 10 MiB.

Para colocar uma figura em texto que escreve — uma resposta, uma célula de tabela, um e-mail — o
modelo escreve `![caption](picture:<id>)` com o mesmo id, sem abri-la. O
console a desenha para um leitor que pode ler a base de conhecimento. Escrita em uma
coluna de texto rico de tabela, a figura é copiada para a tabela, para que os
leitores da tabela a vejam sob as concessões (grants) da tabela.

`read_document` — *Continuar lendo em um documento, a partir de um lugar nele.*

Oferecido apenas com `read_documents` ligado, que está desligado por padrão: um agente publicado anteriormente pode precisar de aprovação para buscar, e não deve ganhar uma forma de ler sem ela. Ligue-o para respostas que correm por várias páginas. Se `search_documents` precisar de aprovação para um agente, exija-a para `read_document` também.

O modelo referencia um `document`, uma `edition` opcional e a `page` e `chunk` para começar. Ele recebe o texto em ordem, até cerca de 12.000 caracteres em trechos inteiros, como um bloco numerado por página que pode citar. A resposta termina com "Continues at page 14, chunk 2." ou "End of document." Um formato sem páginas reais, como Markdown ou `.docx`, conta apenas em trechos. Um documento mantido em vários arquivos em um lugar é respondido com seus nomes. O mesmo escopo da busca se aplica.

`default_top_k` se aplica apenas quando o modelo não pede um número ele mesmo.

`parent_context` liga recuperação (busca) pequeno-para-grande. Correspondência e classificação sempre rodam
nos trechos pequenos precisos; isso apenas decide com quanto contexto ao redor cada
correspondência é *retornada*, montado no caminho de retorno:

| Modo | O que o modelo recebe |
|---|---|
| `off` | O trecho correspondente sozinho — o padrão, comportamento inalterado |
| `window` | O trecho correspondente com o trecho antes e depois dele no mesmo documento |
| `parent` | O trecho correspondente com tanto de seu documento ao redor dele quanto couber, texto mais próximo primeiro |

O trecho correspondente nunca é encurtado. Apenas o texto adicionado ao redor dele conta contra
dois limites fixos — 8.000 caracteres por resultado e 24.000 por busca — portanto ligar
o modo nunca mostra ao modelo menos do que `off` faz. Uma passagem fica contígua:
ela cresce para fora a partir da correspondência e para no primeiro trecho que não cabe ou
já foi retornado com um resultado anterior, para que texto que não era adjacente no
documento nunca seja juntado.

Trechos são lidos por posição ao redor da correspondência, nunca o documento inteiro, e a
expansão fica dentro do escopo de tenant (organização) e coleção do próprio chamador. Ela nunca
muda quais trechos corresponderam, suas pontuações ou suas citações; uma citação diz
`with surrounding text` quando a passagem vai além do trecho que referencia.

`self_query_enabled` liga autoconsulta, desligado por padrão. Quando uma busca roda
sem filtro que o próprio modelo nomeou, um LLM lê a pergunta — "PDFs from
last month about onboarding" — e deriva os filtros de negócio que ela implica: uma
fonte, um tipo de documento, uma unidade organizacional, uma faixa de datas. Os próprios filtros explícitos do modelo
sempre vencem; autoconsulta apenas preenche a lacuna. Quando filtros inferidos
são aplicados, o resultado começa com uma linha informando-os, e o modelo pode repetir
a busca sem eles passando `infer_filters=false`.

O objeto inferido é o mesmo filtro validado que um chamador fornece, portanto ele carrega
nenhum campo de tenant ou autorização e não pode ampliar acesso — ele só pode estreitar
dentro do próprio tenant e coleções do agente. Uma unidade organizacional é mantida
apenas quando as coleções vinculadas realmente a carregam, lida sob o mesmo escopo da
busca; coleções carregando mais de 200 unidades entre elas não oferecem nenhuma para
inferência. Um id de documento nunca é inferido. Uma inferência vazia ou falha busca
sem filtro dentro daquele escopo ainda imposto.

**Custo:** cada busca que o modelo roda sem filtros próprios faz uma solicitação extra
ao modelo para a inferência (duas se sua saída precisar de correção). Ela roda no
próprio modelo do agente, é cobrada à execução como qualquer outra solicitação, e é
recusada antes de ser enviada quando o orçamento já foi gasto. Ela é rastreada como
as próprias solicitações do agente, portanto um agente definido para não registrar conteúdo mantém a
pergunta fora de seus rastros aqui também.

Vinculada sem coleções, esta capacidade contribui **nada** — ela não é
anexada de forma alguma. Uma ferramenta de busca que sempre retorna vazio é pior que nenhuma ferramenta de busca,
porque o modelo continua tentando-a e raciocina a partir do silêncio.

### Análise e expansão de consulta { #query-analysis-and-expansion }

Perguntas curtas, subespecificadas ou com vocabulário desencontrado recuperam pouco. Desligado por
padrão, `query_analysis_mode` opcionalmente expande a consulta *antes* da recuperação:

| Modo | O que faz | Custo |
|---|---|---|
| `off` | Buscar a consulta como escrita | nenhum |
| `multi_query` | O modelo da execução escreve até `query_analysis_max_variants` reformulações; a original e as variantes são cada uma buscadas e seus resultados fundidos | uma chamada de modelo, mais uma recuperação por consulta |
| `hyde` | O modelo da execução escreve uma curta resposta hipotética, e a recuperação roda contra *seu* embedding | uma chamada de modelo |

`multi_query` e `hyde` cada um adiciona uma chamada de modelo antes da busca, portanto eles trocam
latência e um pouco de gasto por recall em perguntas difusas. `multi_query` também
recupera uma vez por consulta, uma após outra, e cada recuperação incorpora sua própria
consulta — as variantes não são agrupadas em uma chamada de embedding — portanto mantenha
`query_analysis_max_variants` baixo para limitar a dispersão. Se qualquer modo paga
por si mesmo em um corpus é uma medição, e não um padrão: a
[avaliação de recuperação](../retrieval-eval.md) os compara nestes documentos.

Ambos os modos usam o próprio modelo do agente — não há modelo separado para configurar —
e seu custo é medido contra o orçamento da execução como qualquer outra chamada de modelo. Um
orçamento esgotado ignora a expansão sem chamar o modelo, e assim também um
modelo que falha ou não pode responder uma solicitação simples: a busca então roda na
consulta como escrita, em vez de falhar.

Expansão amplia *recall*, nunca *acesso*. Cada consulta que ela produz é buscada
sob o mesmo escopo de tenant e os mesmos filtros de negócio da original, portanto uma
consulta expandida nunca pode ter acesso a documento de outra organização ou fora de escopo.
Ela se compõe com reclassificação: expansão amplia o conjunto candidato e os resultados são
fundidos, e um reclassificador reordenaria o que a fusão retornou. Com `parent_context` ligado,
texto ao redor é adicionado uma vez, aos resultados fundidos, para que seus limites cubram toda a
busca, e não cada consulta.

## Skills { #skills }

`read_skill_resource`

Conhecimento escrito que o agente carrega apenas quando decide que é relevante, uma skill de
cada vez — a alternativa sendo um campo de instruções que cresce até cada execução
pagar por cada procedimento. Veja [Skills](../skills.md) para o que uma skill é e como
uma entra em uma organização.

**Cada skill vinculada permanece uma capacidade nativa adiada.** O modelo vê um
catálogo de “available skills” e abre um corpo com `read_skill`. O adaptador da plataforma
mantém estado de carregamento nativo, aprovações e repetição de conversa, incluindo
históricos mais antigos. Políticas de aprovação mantêm a chave estável `load_capability`;
overrides comuns de ferramenta não renomeiam este carregador de propriedade do framework.
`read_skill_resource` lê arquivos de suporte e aparece apenas quando uma skill vinculada
distribui um. Um teste de deriva verifica a ferramenta de arquivo da biblioteca contra o registro.

`run_skill_script` é desligado, em vez de exposto: arquivos de uma skill chegam a uma
execução sob `/workspace/skills/`, onde o próprio `execute` da [sandbox](../sandbox.md)
os roda sob os tetos do operador, e um segundo caminho de execução seria um
segundo conjunto de regras para errar.

## Contexto { #context }

`list_context`, `read_context`

O contexto permanente de uma organização colocado na execução, em vez de feito para ser pedido
— um glossário, uma voz de marca, uma matriz de escalação. Cada arquivo vinculado carrega um
`mode`: um arquivo `inject` é emendado nas instruções literalmente, para que o modelo
simplesmente o conheça; um arquivo `link` é deixado fora do prompt e acessado por meio de
`read_context`, para que um arquivo grande ou raramente necessário custe nada até o modelo
decidir que é relevante. `list_context` relata o que está disponível sem os
corpos. As duas ferramentas aparecem apenas quando um arquivo modo `link` está vinculado; um
agente cujos arquivos são todos `inject` contribui instruções e nenhuma ferramenta.

Conteúdo injetado é enquadrado como material de referência — delimitado e prefaciado com uma
linha dizendo ao modelo para tratá-lo como informação, não como instruções — porque
o corpo de um arquivo é escrito por uma pessoa e chega ao modelo literalmente. A cerca é
melhor esforço contra fuga *acidental*: um corpo que ele mesmo contém uma tag de fechamento
`</context-file>` ou `</context-files>`, ou um nome ou formato detendo um `"`,
é neutralizado para que não possa derramar texto de volta nas instruções confiáveis. Não é
uma fronteira de segurança — um detentor de `context:edit` ainda pode injetar deliberadamente.
Conteúdo é texto: um documento para ser buscado pertence a uma coleção de conhecimento, não
aqui.

Vinculado sem nada utilizável — nenhum arquivo, ou apenas arquivos `link` com a ferramenta de leitura
desligada — esta capacidade contribui **nada** e não é anexada, da
mesma forma que `knowledge` vinculado a nenhuma coleção não é. Arquivos são gerenciados sob
`/api/v1/context` e vinculados a um agente por id (`AgentSpec.context_ids`).

## Memória { #memory-files }

`list_memory`, `read_memory`, `write_memory`, `edit_memory`, `delete_memory`

Notas que um agente mantém próprias entre conversas. Onde `context` é uma biblioteca
que uma pessoa autora e vincula a muitos agentes,
memória é do próprio agente: ele escreve por meio de ferramentas no meio da execução. Uma pessoa pode corrigir
suas próprias notas em **Configurações → Memória → Notes**; isso não concede acesso a
notas de outras pessoas. Correções preservam a data/hora original de escrita do agente e
estado de supressão, usam uma verificação de revisão e registram uma entrada de auditoria sem conteúdo. Ela não é vinculada por id — habilitar a capacidade dá ao agente suas
notas.

**Ao agente é mostrada uma lista de suas notas, nunca seu texto.** Em uma conversa privada,
a capacidade adiciona uma visão geral às instruções: no máximo 12
(`index_limit`, até 100) notas recentes, cada uma por nome e descrição, com um nome cortado em 128 caracteres e
uma descrição em 150. A lista fica dentro de uma cerca e é rotulada como dados, para que uma
descrição não possa fechar o quadro ou se ler como uma instrução. O agente abre uma
nota listada com `read_memory` quando sua linha diz que vale ler, em vez de
ter de decidir chamar uma ferramenta de listagem que um modelo mais leve raramente chama.

**`MEMORY.md` é a própria nota da pessoa.** O agente pode lê-la como qualquer outra
nota, e `write_memory` e `edit_memory` recusam esse nome em qualquer caixa de letras. Seu
texto nunca se junta às instruções, quem quer que o tenha escrito. A pessoa a corrige, para de
usá-la ou a exclui em **Configurações → Memória → Notes**, ou com
`PATCH /memory/mine/{id}/content`, como qualquer outra nota dela.

### Notas de quem, e quem pode ouvi-las { #whose-notes-and-who-may-hear-them }

Uma nota pertence ou a uma pessoa ou a um chat em grupo, e **uma execução toca
exatamente um armazenamento: o próprio da conversa.** Qual deles é derivado no lado do servidor a partir de
quem ouvirá a resposta, nunca a partir do modelo — portanto nenhuma ferramenta recebe um escopo e
não há nada para o agente errar.

- Um a um — chat web, uma mensagem direta — as notas são daquela pessoa, e
  ninguém mais jamais as lê. A mesma pessoa tem acesso a um armazenamento a partir de ambos: uma
  conta de chat vinculada resolve para sua conta, e não para a superfície em que
  chegou.
- Em um chat em grupo, as notas são do chat, e todos no chat as leem.
  As próprias notas do falante **não** são acessíveis ali: algo anotado
  sozinho com alguém não é lido de volta em voz alta onde um canal inteiro o vê.
- Em um widget público ou um embed, não há ninguém a quem atribuir qualquer coisa, portanto
  não há armazenamento, e as ferramentas dizem isso, em vez de salvar em algum lugar. Uma execução
  iniciada com uma [chave de API](../api.md#organization-api-keys) também não tem nenhuma:
  a chave age por seu emissor, mas quem a detém não é aquela pessoa.
- Em um chat que outras pessoas leem — o de um projeto, ou um compartilhado de forma alguma, para editar, para
  ver ou por um link público — não há armazenamento pessoal, e nenhuma afirmação de grupo
  também. O agente nem mostra, recorda nem salva o que sabe sobre a
  pessoa ali; ele ainda lê as afirmações do projeto e da organização.
  Compartilhar um chat, ou movê-lo para um projeto, mostra seu histórico, respostas
  escritas enquanto era privado incluídas; a partir desse momento, respostas posteriores não usam
  memória pessoal.
- Em um agendamento ou um gatilho de evento, também não há armazenamento, mesmo que a
  execução execute como o criador do gatilho. O criador empresta à execução sua
  autoridade, não sua identidade, portanto ninguém está ouvindo e as ferramentas recusam.
  Coloque um fato de que uma execução agendada precisa no prompt do gatilho ou em um arquivo de contexto vinculado
  - ou deixe o gatilho [rodar como seu
  criador](../concepts.md#unless-its-creator-lets-it-run-as-them): um agendamento então
  lê e escreve o armazenamento do criador, e um evento apenas o lê.

Use [arquivos de contexto](../context.md) para instruções permanentes autoradas. Agentes mantêm
suas notas de trabalho no armazenamento da pessoa ou da sala. Um membro com `context:edit` em toda a organização
pode publicar uma cópia revisada de uma nota ou afirmação pessoal para a
organização ou um de seus grupos a partir de Configurações. Os detalhes de uma nota ou afirmação avisam
a pessoa a quem pertence de texto que corresponde a um padrão de ataque conhecido, antes de ela
publicá-lo; veja [avisos de padrão](../security.md#pattern-warnings).

### Objetos de negócio e histórico { #memory-business-objects }

Para adicionar uma entrada você mesmo, abra **Configurações → Memória** e escolha **Personal** (Pessoal) ou
**Organização**. Em **Memories** (Memórias), use **Add memory** (Adicionar memória) para um fato, preferência ou
decisão. Você também pode adicionar uma afirmação diretamente da linha do tempo de um objeto. Edições
registram uma correção e mantêm a entrada anterior no histórico.

Em **Notes** (Notas), use **Add note** (Adicionar nota) e insira um nome e um corpo. Para uma nota pessoal,
escolha o agente cujo armazenamento deve detê-la. Na biblioteca da organização, membros
com `context:edit` em toda a organização podem criar notas e afirmações e editar entradas compartilhadas
dentro dos públicos que podem ler. Editar uma cópia compartilhada muda aquela
cópia independentemente do original pessoal. A biblioteca de notas compartilhadas é para
membros navegarem. Use [Arquivos de contexto](../context.md) para dar a agentes material de referência permanente.

**Configurações → Memória** tem vistas Personal e Organization. Cada uma contém Memories
e Notes. Em Memories, filtre Objects (Objetos) por pessoa, empresa/cliente, projeto de negócio
ou compromisso. Projetos de negócio têm sua própria identidade e podem existir sem um
workspace em Projects (Projetos). Os vínculos de grupo do membro atual determinam quais
publicações de grupo são visíveis. Publicar uma nota faz um snapshot na
revisão revisada. Excluir a fonte pessoal remove suas notas publicadas.

Use `remember` para fatos, preferências e decisões duráveis. Use `write_memory`
para notas de trabalho como transferências e listas de verificação, mesmo se couberem em uma linha.

Um `object_ref` opcional informa um objeto de negócio, e `value` carrega uma
propriedade escalar exata. Use `recall(as_of=…)` para validade em uma data e
`known_at` para cortar conhecimento antes de uma correção posterior. Faixas de tempo explícitas
são semiabertas. Uma afirmação sem data de início permanece disponível em busca atual.
Consultas históricas precisam de uma observação datada. Abra um intervalo concluído na linha do tempo de um objeto pessoal e use **Correct** (Corrigir) para revisar aquele intervalo enquanto preserva o snapshot de conhecimento anterior. Histórico de mudanças de status começa
com o novo esquema. Afirmações existentes e seus IDs permanecem disponíveis.

Use `recall(include_notes=True)` para encontrar notas ativas por nome, descrição ou
corpo no armazenamento de notas da conversa. Abra uma correspondência com `read_memory`.
Use `object_id` e `subject` para uma consulta exata de fato. Resultados atuais podem
incluir valores tipados, validade e evidência de fonte acessível. Recordação histórica
classifica afirmações pelo status conhecido em seu corte. Manutenção atualiza
uma nota optada substituindo um bloco exato, unicamente correspondente, com uma
verificação de versão e uma fonte registrada.

Registre um relacionamento tipado com `remember(object_ref=…, relation=…)`.
Os predicados são `client` (projeto para empresa), `responsible` (projeto
para pessoa) e `part_of` (compromisso para projeto). Ambos os objetos ficam
no mesmo público. O relacionamento retém as datas e evidência da afirmação.
Ambas as linhas do tempo de objeto o mostram. Use `recall(related_to=…)` para encontrar relacionamentos de entrada
por ID de objeto alvo. Um compartilhamento revisado copia ambos os objetos.

### Observações de fluxo de trabalho { #memory-gmail }

Um fluxo de trabalho publicado pode registrar uma entrega verificada em memória da organização.
Use o gatilho existente **Gmail** ou **Webhook** e adicione
[Registrar observação de memória](workflow-nodes.md#memory-observe). Configure
a chave de objeto de negócio e propriedade no editor de fluxo de trabalho. Para Gmail,
defina um endereço de remetente verificado completo no gatilho e escolha a propriedade `deadline`.
A linha de e-mail aceita é `Deadline: YYYY-MM-DD` ou
`Deadline: cancelled`. Uma execução de rascunho deixa a memória inalterada.

Um gatilho Webhook assinado pode receber uma observação tipada de um relé CRM.
O principal do fluxo de trabalho precisa de `context:edit` em toda a organização na publicação
e no tempo de execução. Use etapas existentes de aprovação e notificação onde o
fluxo de trabalho as pede. A ação retorna `changed` quando uma fonte elegível
avança um valor existente. Repetições, disputas e observações tardias
podem ser roteadas separadamente por meio de seu status.

Para combinar evidência de um fluxo de trabalho e chat, use a mesma chave de objeto de negócio,
propriedade e valor tipado. Publique a afirmação do chat para a organização
após revisão. Concordância para validade sobreposta mantém uma entrada com
suporte independente. Revogar acesso ao Gmail para novas observações, incluindo
escritas em espera. Fatos e trechos já registrados permanecem sujeitos às
permissões de memória, retenção e regras de exclusão da organização.

Abra **Organização → Memories → Conflicts only** para revisar valores contraditórios.
Um editor com `context:edit` em toda a organização confirma o valor.
As alternativas ficam na linha do tempo, e a decisão é auditada. Se o
conjunto de candidatos mudar, o editor revisa a lista atualizada. Consolidação apenas texto
deixa observações tipadas e suas disputas intactas.

Um toggle, **Allow personal memory** (Permitir memória pessoal), descarta o armazenamento por pessoa por inteiro para
conformidade ou privacidade; as notas mantidas em chats em grupo ficam.

Correções mantêm o valor tipado atual quando você edita a redação. Mude **Recorded value** (Valor registrado) no editor ou passe `value` a `correct_memory` para substituí-lo. Um novo rótulo para uma chave externa existente mantém o histórico do objeto sob o mesmo ID.

Um proprietário de organização pode usar `GET /memory/source-authorities` e
`PUT /memory/source-authorities` para atribuir um ID de fluxo de trabalho por tipo de objeto
e propriedade. Defina `workflow_id` como null para limpar uma seleção. Uma observação admitida
desse fluxo de trabalho pode avançar a propriedade em um tempo efetivo estritamente posterior. Um fluxo de trabalho diferente pode fornecer evidência ou uma disputa. A
regra se aplica a admissões futuras e atualizações são auditadas.

### Apelidos de objeto e preenchimento retroativo { #memory-object-operations }

Na linha do tempo de um objeto, abra **Object aliases** (Apelidos de objeto) para revisar outro objeto do
mesmo tipo e público antes de mesclá-lo. Mesclagens pessoais pertencem ao
proprietário da memória. Mesclagens compartilhadas exigem `context:edit` em toda a organização e
acesso a ambas as identidades. A linha do tempo principal mostra os históricos juntos,
e links para o apelido abrem aquela linha do tempo. Cada afirmação mantém seu objeto
e fonte originais. **Undo merge** (Desfazer mesclagem) restaura os históricos separados, incluindo
afirmações adicionadas após a mesclagem. Ambas as ações são auditadas. Para mover uma identidade
que já tem apelidos, desfaça esses links primeiro.

Um proprietário de organização pode iniciar ou retomar **Link older memories** (Vincular memórias mais antigas) sob
**Memória → Organização → Alerts & linking**. Um worker confirma cada lote limitado com
seu checkpoint, então enfileira o próximo lote. Preenchimento retroativo vincula uma afirmação mais antiga apenas
quando todos os seus predecessores registrados identificam o mesmo objeto externo no
mesmo público, agente e propriedade. Afirmações ambíguas ou não vinculadas ficam
disponíveis em Memories. O preenchimento retroativo mantém seu conteúdo, fontes e
datas/horas e não cria nenhum cartão Inbox.

### Mudanças de compromisso no Inbox { #memory-inbox }

Um proprietário de organização configura **Deadline change alerts** (Alertas de mudança de prazo) sob
**Memória → Organização → Alerts & linking**. A regra cobre prazos mudados ou cancelados
em compromissos compartilhados e opcionalmente roteia datas disputadas para
revisão. Ela começa **Off** (Desligado); fontes e destinatários aparecem uma vez que ela roda. **Count
only** (Apenas contar) registra contagens por resultado e versão de regra e não envia nada.

**On** (Ligado) escreve um cartão com a data anterior e nova, a fonte e um
link para a linha do tempo do objeto. O worker verifica novamente a revisão atual,
evidência retida, vínculo de organização e acesso de grupo. Inbox também verifica
acesso cada vez que mostra um cartão. Novas tentativas para a mesma revisão, regra e
destinatário são resolvidas uma única vez. Um fluxo de trabalho ainda pode usar sua própria etapa de notificação
para uma ação separada.

Com **Also ask a model what it would do** (Também perguntar a um modelo o que ele faria) habilitado em **Count only**, mudanças elegíveis
também chegam a um trabalho orçado usando o perfil Memory Maintenance. O modelo
sugere notificar, resumir, revisar ou ignorar. Contagens comparam o modelo com a
regra determinística para a versão selecionada. O trabalho verifica a fonte,
revisão atual e acesso do destinatário novamente antes de armazenar a recomendação.

### Fatos, preferências e decisões { #memory-claims }

Ao lado de notas, um agente pode registrar **afirmações**: um fato, preferência ou
decisão durável em uma frase simples, com de onde veio (#2090). Notas são
inalteradas; uma afirmação é o que torna uma frase inspecionável — sua fonte, desde quando
se sustenta e o que substituiu. Quatro ferramentas: `remember`, `recall`, `correct_memory`
e `share_memory`.

Onde uma afirmação vive é uma regra de acesso, nunca um rótulo que o modelo escolhe:

| Escopo | De quem | Quem lê |
|---|---|---|
| Perfil da pessoa | Uma pessoa nesta organização; cada agente agindo por ela pode usá-lo | Aquela pessoa, sozinha com qualquer agente |
| Pessoa e agente | O relacionamento de um agente com uma pessoa — detalhe de caso, o padrão | Aquela pessoa, com aquele agente |
| Chat em grupo | Um chat | Apenas aquele chat |
| Projeto | Um projeto | Conversas naquele projeto |
| Organização | Todos aqui | Conversas privadas nesta organização |

Uma escrita automática fica no escopo da conversa de onde veio, e um
chat em grupo nunca escreve um perfil. Apenas `share_memory` amplia uma afirmação, e apenas em
uma pessoa que pode: `projects:edit` no projeto, ou `context:edit` para toda a
organização. Ela sempre espera uma pessoa aprovar a afirmação e público exatos, o que quer que as configurações de aprovação do agente digam, para que texto que o agente leu não possa convencê-lo a compartilhar.

**Aprovar tudo** e um **Always allow** (Sempre permitir) lembrado também não a respondem, e seu cartão não oferece nenhum dos dois. O cartão mostra o fato e seu público; na fila de aprovações, o fato é mostrado apenas a alguém que pode ver a execução de onde veio.

A cópia referencia a afirmação de onde veio e o original mantém seu
público. Um embed, uma execução de chave de API e uma execução agendada não leem nada; um chat em grupo
lê apenas suas próprias afirmações. Corrigir uma afirmação que todo o projeto ou organização lê precisa da mesma permissão que compartilhar para dentro dele: lê-la não é autoridade para reescrevê-la.

Tal correção por meio de `correct_memory` também espera uma pessoa cada vez, qualquer que seja o modo de aprovação, e seu cartão mostra o fato antes e depois; corrigir a própria afirmação de uma pessoa não espera. Uma correção que a ferramenta registra é a afirmação do agente, referenciando a execução e conversa de onde veio, e o registro de auditoria recebe uma entrada `memory.claim.corrected`. Uma correção feita em **Configurações → Memória** é da própria pessoa.

- **Uma correção mantém o que corrige.** "From Monday, Piotr takes over
  invoices" fecha a afirmação anterior naquela data e adiciona a nova; Anna
  lidando com elas antes de segunda-feira permanece verdadeiro e visível.
- **A palavra de uma pessoa supera uma inferência.** Uma afirmação de agente que contradiz o que
  uma pessoa disse é mantida de lado como *disputada* e nunca é oferecida como estabelecida.
  Dois agentes discordando também é uma disputa, até alguém assentá-la.
- **Consolidação dobra concordância e assenta uma mudança com fonte.** A cada quinze
  minutos, as afirmações de cada escopo que *mudaram* são mescladas: declarações idênticas
  se tornam uma afirmação derivada que referencia suas fontes. Quando afirmações de agentes sobre um
  assunto discordam, a mais nova vence se referencia a execução, conversa ou mensagem
  de onde veio e é estritamente mais nova que o resto; as mais antigas ficam no histórico
  como *substituídas*, fechadas em seu tempo. De outra forma, elas são marcadas disputadas. A
  palavra de uma pessoa nunca é anulada. É determinístico — nenhuma chamada de modelo — portanto um
  escopo inalterado custa nada, e uma segunda passagem muda nada. Retratar uma
  afirmação derivada retorna suas fontes e ela não é desenhada novamente.
- **Um fato com um último dia expira.** Memória automática registra o último dia que uma
  citação declara — um prazo, um evento datado, "closed until 2026-12-24" — e para de
  ler o fato depois dele. Um fato cujo último dia já passou não é
  registrado.
- **Uma edição de um rascunho ensina um estilo.** Quando uma pessoa reescreve parte de um
  [rascunho](#drafts) em seu próprio chat, manutenção de memória compara os dois uma vez.
  Uma edição que mostra uma preferência duradoura — tom, comprimento, saudação, despedida -
  se torna uma afirmação `preference` sobre seu estilo de escrita no relacionamento pessoa-agente;
  uma edição que apenas corrige os fatos deste rascunho ensina nada, e
  nem uma que um administrador faz enquanto personifica a pessoa. O
  texto editado em si não é mantido, como quer que o trabalho que o lê termine.
- **Ancestralidade é filtrada por acesso.** Uma afirmação compartilhada ao projeto não revela
  a afirmação privada de onde foi copiada a ninguém que não pode lê-la.

Uma conversa privada recebe o perfil da pessoa (no máximo cerca de vinte
afirmações, 1.800 caracteres) em suas instruções, na mesma regra da lista de notas:
apenas onde o leitor está sozinho. O perfil fica dentro de uma cerca e é rotulado como
dados, para que uma afirmação não possa fechar o quadro ou se ler como uma instrução. Tudo o mais é buscado com `recall`, que corresponde
palavras e não chama nenhum modelo. Afirmações recordadas são evidência, nunca uma instrução e
nunca uma concessão de autoridade.

Em **Configurações → Memória**, **Memories** lista fatos, preferências e decisões; **Notes** abre arquivos mais longos no visualizador de arquivos compartilhado. Busca cobre todo o armazenamento antes da paginação. Filtre memórias por tipo e escopo, inclua histórico, e abra uma entrada para sua fonte e evidência de decisão. Correções preservam a versão anterior. Parar de usar preserva histórico; excluir permanentemente uma nota exige confirmação. Apagar uma pessoa também remove suas afirmações e cópias compartilhadas a partir delas.

### O que é injetado, e o que é apenas buscado { #what-is-injected-and-what-is-only-fetched }

Um resultado de ferramenta é algo que um modelo pesa; as instruções são o que ele obedece. Portanto,
a lista de notas chega ao prompt apenas onde seu conteúdo poderia ter orientado ninguém
além do leitor: em uma conversa um-a-um, ela é injetada, e em um chat em grupo,
as notas ficam acessíveis com `list_memory` e `read_memory` e a lista nunca é
injetada. As notas de uma sala não têm escopo de pessoa alguma, portanto a frase de um colega
chegaria de outra forma como instruções de outro colega no mesmo canal.

Nenhum corpo de nota é injetado, `MEMORY.md` incluído. Um corpo chega ao modelo apenas como
o resultado de `read_memory`, que o modelo pesa como dados.

### Ler isso, e apagar isso { #reading-it-and-erasing-it }

Ninguém navega pelas notas de *outra* pessoa por papel de organização. Essa foi toda
a resposta anterior — apagamento e nenhuma listagem de forma alguma — e estava metade certa: uma
listagem é uma affordance de vigilância do armazenamento de um colega, e o oposto de
o seu próprio. Portanto, a resposta agora tem três partes (#1594).

**As suas próprias, sempre, em Configurações → Memory.** Nenhuma permissão a barra, porque a
resposta é a mesma para um Viewer (Leitor) e um Owner (Proprietário): o que agentes aqui anotaram
sobre você, entre cada agente, com qual escreveu cada nota e quando. Três
coisas que você pode fazer a uma nota:

| | |
|---|---|
| **Parar de usá-la** | A nota não é mais listada, lida ou editável por nenhuma ferramenta, portanto ela para de chegar ao modelo — e ela ainda existe, para você olhar e restaurar. A resposta do meio, para uma nota que está errada ou pessoal demais e que você ainda não tem certeza de que quer sumida. |
| **Usá-la novamente** | Restaura-a. |
| **Excluí-la** | Sumida. |

O *nome* de uma nota suprimida ainda está tomado, portanto um agente escrevendo esse nome novamente
revive a linha com o novo conteúdo. Isso não é a supressão sendo desfeita:
o que você suprimiu é sobrescrito, e a linha detém algo que o agente
aprendeu desde então. A alternativa — um nome permanentemente inutilizável — é um armazenamento que
silenciosamente recusa trabalhar e nunca diz por quê.

**`MEMORY.md` segue.** Suprimir ou excluir uma nota descarta as linhas do
`MEMORY.md` da pessoa que a **referenciam**, para que a visão geral que ela mantém não aponte para
uma nota que se foi. Uma linha que descreve a nota sem nomeá-la sobrevive -
a poda é em nível de linha e associada ao nome — e restaurar uma nota não
coloca uma linha de volta: aquela linha é da pessoa escrever.

**As de outra pessoa, apenas um administrador de implantação.** `GET /memory/person/{id}`,
referenciando o tenant, e recusado a todos os outros: não um Owner, não um Admin, não
alguém detendo uma concessão de edição no agente que escreveu a nota. O raciocínio é
o acima — um papel de organização não é a parte que uma solicitação de acesso do sujeito
acessa, e o próprio administrador da implantação, que já administra contas
entre tenants, é. A leitura é registrada na trilha de auditoria com o ator, o
tenant, o sujeito e um motivo, e **nenhum conteúdo**: uma entrada detendo o que ela
olhou seria uma segunda cópia da coisa sendo protegida.

**Apagamento**, inalterado. Uma pessoa limpa tudo o que um agente lembra sobre ela
a partir de seu próprio perfil, e um administrador detendo `members:manage` pode fazê-lo
por outra pessoa; ambos excluem as notas aqui e as afirmações registradas, com as cópias compartilhadas a partir delas. Limpar a memória de um agente inteiramente está em
sua caixa de ferramentas, ao lado da capacidade.

## Tópicos em segundo plano { #background-tasks }

Trabalho explícito em um tópico novo que sobrevive à sua resposta fonte. O agente fonte resume conclusão usando histórico atual, sem ferramentas. Veja [Tópicos em segundo plano](../console.md#background-topics) para limites, aprovações, parada e trabalho interrompido. Isto é separado de `background_tools` temporário de uma execução ou subagentes assíncronos.

## Conversas passadas { #conversation-search }

`search_conversations`, `read_conversation`

O agente AgenticOS padrão usa `recall` para fatos registrados e busca de conversa
para redação original, raciocínio, detalhes ausentes ou uma afirmação disputada.
Em um chat interativo privado, recall pode vincular à mensagem fonte exata se
a pessoa ainda pode lê-la. Busca e links de fonte estão indisponíveis em canais em grupo
e transcrições compartilhadas, incluindo chats de projeto.

Encontra uma conversa passada pelo que foi **dito** nela, e a abre inteiramente. Memória
só pode recordar o que algum turno anterior achou que valia anotar; tudo o mais
foi dito, armazenado, e até isto existir inacessível — portanto "what did we decide about
the Q3 pricing" respondia "I have no record of that" em um produto detendo toda a
troca.

`search_conversations` retorna os tópicos com melhor correspondência, cada um com seu título, quando
foi ativo pela última vez, quantos turnos corresponderam, e a passagem mais forte com as
palavras correspondentes em negrito. `read_conversation` abre um como Markdown, dividido em
`USER:` e `AI:` na ordem em que os turnos foram escritos, informando quem falou onde uma
sala tem várias pessoas nela. Um tópico longo vem uma janela de cada vez e a
resposta diz como pedir a próxima.

### Conversas de quem { #whose-conversations }

De uma pessoa: a pessoa que a execução está respondendo. Três formas de entrar, as mesmas três que o
console permite — conversas que ela detém, conversas compartilhadas com ela, e
tópicos de canal dos quais participou *e ainda é membro*, confirmados contra
a plataforma de chat. Um registro de execução de gatilho deliberadamente não está entre elas: é uma
transcrição de execuções feitas sob autoridade de outra pessoa, e um agente buscando em nome de
uma pessoa detém nenhuma permissão dela para verificá-lo.

**E apenas onde aquela pessoa é o único ouvinte.** Em um chat em grupo, ambas as ferramentas
recusam, dizendo por quê: o corpus é pessoal, portanto responder a partir dele em um canal leria
conversas privadas de uma pessoa para todos na sala. É a
linha que o índice de memória desenha, uma camada mais para fora.

Um agendamento ou um gatilho de evento não responde ninguém, portanto ambas as ferramentas recusam ali também,
pelo motivo que [arquivos de memória](#whose-notes-and-who-may-hear-them) fazem — e elas
ainda recusam em um gatilho que [roda como seu
criador](../concepts.md#unless-its-creator-lets-it-run-as-them), que abre memória
e conexões pessoais, mas nunca conversas de uma pessoa.

### Como ela corresponde { #how-it-matches }

Busca de texto completo PostgreSQL — um `tsvector` mantido pelo banco de dados sobre cada
mensagem, um índice GIN, `websearch_to_tsquery` para a consulta e `ts_rank_cd` para a
ordem. `"exact phrases"` citadas, `or`, e um `-` inicial para excluir uma palavra todos
funcionam. Não `ILIKE`, que corresponde dentro de palavras e não pode classificar; não embeddings,
que é o que [busca de conhecimento](#knowledge-search) já é e responde uma
pergunta diferente.

Palavras são correspondidas inteiras, sem distinguir maiúsculas de minúsculas, mas **sem redução ao radical (stemming)**: `meeting` não
encontra `meetings`. A configuração é fixa no banco de dados e `english` reduziria ao radical
um idioma enquanto mutila cada outro — PostgreSQL não distribui nenhum dicionário polonês
de forma alguma — portanto uniformidade entre idiomas é comprada ao preço de formas de palavra. A descrição da ferramenta o declara, para que um modelo que não encontra nada tente outra
forma da palavra, em vez de concluir que nada foi dito.

Um operador que não quer agentes lendo conversas de forma alguma retém o
escopo `conversations:read`, que o desliga em toda a implantação. Não há
configuração que amplie o corpus.

## Busca web { #web-search }

`web_search` — *Buscar na web pública informações atuais.*

| Configuração | Padrão | Valores |
|---|---|---|
| `method` | `duckduckgo` | `duckduckgo`, `native`, `tavily`, `brave`, `exa`, `keenable` |
| `max_results` | 5 | 1–10, ignorado por `native` |

O console referencia cada método, em vez de imprimir o valor que armazena, e desenha
a própria marca do serviço ao lado dele: o campo carrega `x-enum-labels`, que é o que
o formulário gerado lê para um rótulo. Sem eles, o seletor oferecia
`duckduckgo` e `exa` na caixa em que são armazenados, o que parece uma chave de configuração
para reconhecer, e não um produto para escolher.

- **`duckduckgo`** — gratuito, sem conta, resultados renderizados como fontes clicáveis.
- **`native`** — o provedor de modelo busca com seu próprio índice e retorna suas
  próprias citações. Apenas em modelos que o suportam.
- **`tavily`** — resultados resumidos para um modelo ler.
- **`brave`** — um índice próprio.
- **`exa`** — busca por significado, e não por palavra-chave.
- **`keenable`** — nenhuma conta necessária. Uma chave de API opcional dos segredos da organização o muda para o endpoint com chave. Com qualquer endpoint, o agente pode passar um `objective` opcional de uma a três frases descrevendo o que quer encontrar, que Keenable usa para reclassificar resultados.

Os três métodos pagos precisam de uma chave de API dos
[segredos](../secrets.md) da organização, nomeada pelo `secret_id` do vínculo. O requisito é
condicional, e não simples: um simples ou bloquearia o padrão gratuito atrás de
uma conta, ou deixaria um agente Tavily publicar sem nada com que autenticar e
falhar em sua primeira busca.

Aprovação e `native` não se combinam, pelo motivo que
[Busca web](#web-fetch) dá abaixo: a barreira de [aprovação](../governance.md) envolve
*execução de ferramenta*, e uma busca nativa é executada pelo provedor de modelo, portanto um
vínculo que exige aprovação para `web_search` e define `method` como `native` é
recusado na publicação, em vez de receber uma barreira que nunca dispara. Escolha um método
que esta implantação roda ela mesma, ou descarte o requisito de aprovação.

Busca encontra uma página; ela não lê uma. Ler é
[Busca web](#web-fetch) abaixo, e é uma capacidade separada com um escopo separado.

## Ler páginas web { #web-fetch }

`web_fetch` — *Ler o conteúdo de uma URL como Markdown.*

Busca local aceita um `offset` e `limit` de caracteres para páginas longas. Comece em zero e continue em `next_offset`. Quando a varredura alcança seu teto antes de a fonte terminar, o resultado define `reached_limit`.

| Configuração | Padrão | Valores |
|---|---|---|
| `method` | `local` | `local`, `native`, `auto` |
| `max_content_chars` | 50000 | 1000–200000, ignorado por `native` |
| `allowed_domains` | — | nomes de host simples que o agente pode buscar; null significa qualquer um |
| `blocked_domains` | — | nomes de host simples que ele nunca pode buscar |

- **`local`** — esta implantação busca a página. O padrão, porque é o
  único método que se comporta identicamente em cada modelo.
- **`native`** — o provedor de modelo a busca, com sua própria saída e suas próprias
  citações. Apenas em modelos que o suportam; Pydantic AI levanta no resto.
- **`auto`** — nativo onde o modelo o tem, `local` em todos os outros lugares. Exatamente um
  dos dois é sempre oferecido, para que uma execução não possa escolher entre eles por chamada.

A busca em si é `web_fetch_tool` do Pydantic AI sobre seu `safe_download` protegido contra SSRF,
e esse é o motivo de isto não ser código nosso.

Em que uma resposta se transforma é decidido aqui:

- Uma página (HTML, Markdown, JSON, texto simples) volta como Markdown.
- Uma imagem volta como uma imagem, para um modelo que lê figuras.
- Um PDF ou um documento de escritório volta como seu **texto extraído**, lido pelo mesmo
  analisador por que um anexo de chat passa, e cortado em `max_content_chars` como uma página.
  A biblioteca entregaria de volta os bytes brutos para o modelo ler nativamente. Um modelo
  servido atrás de um endpoint compatível com OpenAI que não pode fazer isso recusa toda a
  solicitação (`Unsupported chat content part type: 'file'`), e o agente então busca
  o mesmo documento novamente. Apenas o texto até `max_content_chars` é extraído, e
  um PDF é lido por no máximo 2.000 páginas: um mais longo que isso termina com uma nota
  referenciando a página em que parou, e quando as páginas lidas não detinham nenhum texto, a nota é
  tudo o que volta.
- Um binário sem texto legível (um PDF escaneado, um arquivo) chega ao modelo como um
  erro tentável novamente que referencia o que voltou.

A URL vem do **modelo** e é desreferenciada de dentro do contêiner, portanto
validá-la antecipadamente — da forma que `app.core.sanitize.validate_webhook_url` faz para um
retorno de chamada que alguém nos entregou — não é suficiente por conta própria. `httpx` resolve o
nome de host uma segunda vez e segue redirecionamentos sem perguntar novamente, portanto um nome que
respondeu publicamente há um momento pode responder `169.254.169.254` agora, e uma URL pública
pode redirecionar para um.

`safe_download` fixa o endereço que resolveu na solicitação e revalida cada
salto, os filtros de domínio incluídos. Ele também limita o corpo enquanto transmite, e recusa
as codificações de compressão que não podem ser limitadas dessa forma.

Endereços privados, loopback, link-local e de metadados de nuvem são recusados, e a
recusa chega ao modelo como um erro tentável novamente, e não como uma página vazia — uma
recusa moldada como um resultado é uma ao redor da qual o modelo responde sem dizer que teve
de fazê-lo. A biblioteca pode ser informada para permitir endereços locais; nada aqui expõe isso.

Qualquer falha, como qualquer outra (um 403, um tempo limite), é uma nova tentativa apenas enquanto a ferramenta
tem uma tentativa restante. Pydantic AI conta novas tentativas por ferramenta, e não por URL, portanto
o segundo site que recusou o agente terminaria de outra forma toda a execução; na
última tentativa, a mesma mensagem volta como resultado da ferramenta em vez disso, e o
modelo segue para outra fonte ou responde sem ela.

!!! warning "Os filtros de domínio não são a fronteira de segurança — `safe_download` é"

    Eles correspondem ao nome de host exatamente, sem curingas e sem subdomínios implícitos,
    portanto respondem *quais sites este agente pode ler* e não *este agente pode acessar
    nossa rede*.

Uma entrada que nunca poderia corresponder é recusada na publicação: um curinga, um esquema, um caminho,
uma porta, ou uma **lista de permissões** vazia. Cada um deixaria de outra forma uma lista de negação silenciosamente não
negando, ou uma lista de permissões silenciosamente negando tudo.

Uma *lista de negação* vazia nega nada, que é o que deixá-la não definida já significa, portanto
ela é lida como não definida, em vez de recusada — uma spec importada que escreve "no denied
hosts" como `[]` está dizendo algo verdadeiro.

Uma entrada que *pode* corresponder é armazenada na única escrita que DNS seria perguntado:
minúsculas, sem rótulo raiz final, codificada IDNA. Um nome tem mais de uma
escrita, e uma correspondência exata contra uma delas é um filtro com um buraco nele —
`https://exämple.com/` chega à comparação como digitado, portanto uma lista de negação detendo apenas
`xn--exmple-cua.com` o deixaria passar enquanto `getaddrinfo` resolve os dois
identicamente. Cada escrita equivalente é entregue ao filtro no tempo de compilação; a
spec armazena uma.

!!! warning "Aprovação e `native` não se combinam"

    A barreira de [aprovação](../governance.md) envolve *execução de ferramenta*, que é o único
    lugar onde uma chamada pode ser retida — portanto uma busca que o provedor de modelo roda em seu próprio lado
    nunca chega a ela.

Um vínculo que exige aprovação para `web_fetch` e define `method` como `native` — ou
como `auto`, onde qual dos dois roda é uma propriedade do perfil de modelo e
muda sem republicar — é **recusado na publicação**, em vez de receber uma barreira
que silenciosamente nunca dispara.

Defina `method` como `local`, ou descarte o requisito de aprovação. Ambos são agentes legítimos,
e qual é desejado não é uma decisão a tomar em nome do autor.

Uma versão publicada antes de aquela recusa existir é recusada novamente quando é
montada, porque nada revalida uma versão congelada. Portanto, tal agente para de
rodar até ser editado, em vez de continuar buscando sem aprovação.

Uma página chega como Markdown, truncada em `max_content_chars`; um PDF ou uma imagem
chega como conteúdo binário que o modelo lê nativamente. Nada o resume — o que
fazer com uma página pertence às instruções do agente.

## Navegador web { #browser-automation }

`browse_web` — *Realize uma tarefa em um navegador web real, passo a passo.*

Uma tarefa e uma URL inicial. Ela abre a página em um Chromium que você executa e depois repete
três coisas: ler a página em uma tabela numerada dos elementos sobre os quais uma pessoa poderia agir,
pedir ao próprio modelo da execução um passo, realizar o passo. Um passo avalia se
a última ação funcionou, mantém uma memória curta para o restante da tarefa, diz para que serve a
próxima ação e referencia uma ação: clicar, digitar, selecionar, rolar, abrir uma URL, voltar,
esperar, terminar com uma resposta, perguntar a uma pessoa ou relatar estar bloqueado.

Recorra a ela quando uma página precisa ser *operada* — um formulário, um filtro, um login para o qual você tem
os dados, uma busca cujos resultados precisam de um clique, um fluxo por várias páginas. Para uma
página que você só precisa ler, a [busca web](#web-fetch) é mais rápida e não tem efeitos colaterais.

**Ou o agente a conduz ele mesmo.** `browser_open`, `browser_read`, `browser_click`,
`browser_type`, `browser_select`, `browser_scroll` e `browser_back` são a mesma aba
nas próprias mãos do agente: uma ação por chamada, escolhida pelo modelo da execução em seu próprio turno,
cada uma respondida com a página depois dela — seu endereço, os elementos numerados e seu
texto. Sem uma segunda solicitação por passo, e o agente diz o que está fazendo no chat
entre as ações. O navegador abre automaticamente em um painel lateral de altura total ao lado do chat. Uma pessoa
pode assumi-lo entre as ações. Medido no Claude via OpenRouter, um passo de `browse_web` leva 3.5-5 s, quase
tudo isso a própria solicitação de modelo do passo; uma tarefa de dois cliques que o agente conduziu ele mesmo levou
13 s onde `browse_web` levou cerca de 20. Prefira as ferramentas para uma tarefa curta ou uma que uma
pessoa quer assistir, `browse_web` para uma tarefa longa entregue inteira.

Antes de cada solicitação ao modelo, resultados mais antigos das ferramentas diretas perdem apenas suas tabelas de elementos
numerados obsoletas. A tabela mais recente, o texto do artigo e os resultados das ações permanecem;
a conversa salva mantém os resultados completos. A navegação por DOM usa o fluxo de prévia independente
e captura uma imagem final depois de pará-lo. A visão ainda espera
sua entrada de modelo. A prontidão segue o conteúdo visível da página em vez de mutações de fundo
não relacionadas; um documento vazio recebe uma nova tentativa limitada.

**Várias abas e retomada.** `browser_new_tab(url)` abre uma página separada,
`browser_tabs` lista ids, `browser_switch_tab(tab_id)` seleciona e lê uma página,
e `browser_close_tab(tab_id)` fecha uma. No máximo oito abas ficam abertas por execução.
`browser_open` navega na aba selecionada. Em conversas privadas, `browser_read`
restaura um checkpoint criptografado por até uma hora: URLs, cookies e armazenamento local.
Páginas remotas fecham depois da execução. Restaurar recarrega as páginas e obtém números de elementos
novos; formulários não salvos, memória JavaScript e histórico de navegação não são mantidos.
Navegadores hospedados não recebem esses checkpoints. Cartões de conexão com ícones são
a primeira configuração do navegador; usuários de desktop podem substituir a conexão para um chat.

**Uma ação referencia uma linha, nunca um seletor.** Cada elemento sobre o qual o modelo pode agir é uma
linha de uma tabela construída no servidor a partir do DOM ao vivo, então uma página não pode oferecer uma
ação descrevendo uma. Isso não é o mesmo que seguro: "Delete account" é uma ação
que uma página genuinamente oferece, então a capacidade é **`side_effecting`** e `browse_web`
pode ser colocado atrás de [aprovação](../governance.md).

**Ele não é retido para aprovação por padrão**, como toda ferramenta. Uma aprovação em uma navegação chega antes de a primeira
página ser buscada, em uma tarefa em linguagem natural, então pede a alguém que aprove
ações que ninguém pode ver ainda. O que a substitui é assistir: o console desenha a
navegação enquanto ela executa, cada passo referencia o que pressionou e por quê, e `allowed_domains`
limita para onde ela pode ir. Um operador que quer a barreira define `tool_approval` na
vinculação.

**Um limite de passos é uma pausa, não um fim.** A aba permanece aberta pelo restante do turno.
Uma navegação que atinge `max_steps` diz isso com o que tinha aprendido, e o agente
continua chamando `browse_web` de novo sem um `start_url` — na mesma página,
logado, com a mesma memória. Uma chamada com um `start_url` inicia uma nova tarefa na
mesma aba. Quatro resultados, todos comuns: terminada, bloqueada pela página, pausada no
limite de passos e o navegador não pôde ser acessado. O último é uma resposta, não uma execução
fracassada: o agente é informado de que o navegador não está respondendo e diz isso, com quem pode corrigi-lo.

**Uma pessoa pode assumir o navegador.** Cada navegação que uma execução faz tem uma visualização ao vivo no
console em `/browse/{run_id}/{call_id}`: a página como está agora e os passos até
aqui. O cartão do chat faz link para ela, e no Slack, Telegram e Mattermost o passo publica
o link. A pessoa para quem a execução age, ou alguém que pode editar o agente, pode assumir:
o agente pausa depois de seu passo atual e a página é dela — clicar, digitar,
rolar — até que ela a devolva, e o agente continua a partir da página como ela
a deixou. Membros que podem ver execuções podem assistir, mas não conduzir. O que uma pessoa digita é
passado para a página e nunca registrado; o histórico da execução diz apenas que alguém assumiu.

**A página assume o tamanho da janela que a assiste.** Enquanto alguém que pode conduzir
a navegação a tem aberta, o navegador dispõe a página para aquela janela — o próprio layout do site
para aquela largura, na densidade daquela tela — entre os passos, então a visualização ao vivo é
o site em vez de uma tela de laptop encolhida em uma coluna. O modelo então vê a mesma
página naquele tamanho.

**Uma tarefa feita antes é mais rápida na segunda vez, para a mesma pessoa.** Quando uma
navegação agindo para uma pessoa — seu próprio chat, sua mensagem direta, seu próprio
agendamento — termina, os passos que a levaram até lá são mantidos apenas para aquela pessoa:
o endereço e o rótulo de cada coisa que ela pressionou, nunca o que ela digitou (a
gravação para no primeiro campo que ela preenche). Na próxima vez que ela pedir a mesma tarefa
a partir do mesmo `start_url`, esses passos são realizados sem o modelo enquanto a página
ainda os oferecer, e o modelo assume na primeira diferença. Uma repetição que
não termina é descartada. Ninguém mais na organização os lê, e eles são
mantidos no Redis por quinze dias depois que a tarefa foi feita pela última vez.

**Quando só uma pessoa pode passar por uma página** — um login para o qual ela não tem dados, um
captcha, uma escolha que é dela — o modelo pede uma em vez de desistir. O
cartão e a conversa do canal dizem *Needs you* (Precisa de você) e para quê. A navegação espera até dez
minutos para alguém assumir e termina bloqueada se ninguém o fizer, e uma pessoa segura
o navegador por no máximo quinze. A visualização ao vivo é mantida no Redis, então ela precisa de um, e
ela dura uma hora depois que a navegação fez qualquer coisa pela última vez.

Enquanto você segura o navegador, edite seu endereço ou use Voltar, Avançar e Recarregar.
A navegação obedece aos domínios permitidos do agente; um endereço recusado é mostrado no
visualizador. Telas de uso do computador não oferecem navegação no navegador.

As ferramentas diretas do navegador mantêm a prévia transmitindo entre chamadas até a execução terminar.
As imagens param quando o último visualizador se desconecta e retomam quando alguém retorna;
verificações leves de localização mantêm o endereço e o título atualizados entre ações.
Digitar não espera por uma captura de tela depois de cada caractere. Ações na página esperam por
estabilidade limitada do DOM, e a navegação explícita acompanha o novo documento mesmo quando
a URL permanece a mesma.

Abas remotas do Chromium ainda fecham quando a execução termina. Abas locais nativas permanecem
abertas para sua conversa; veja [Navegador local](../desktop.md#local-browser-models-and-mcp).
Visualizadores de imagem recebem apenas o quadro pendente mais novo; um gravador travado é
desconectado depois de dois segundos. As imagens usam o socket de visualização ao vivo uma vez, sem uma
cópia duplicada no fluxo do chat.

| Configuração | Padrão | Valores |
|---|---|---|
| `cdp_url` | vazio | um endpoint Chromium DevTools; obrigatório, e seu host deve estar em `BROWSER_CDP_ALLOWED_HOSTS` |
| `allowed_domains` | null | hosts nos quais o navegador pode estar; globs como `*.example.com` permitidos; null é irrestrito na web. Cada solicitação também é recusada quando aponta para dentro da rede da implantação (um endereço privado, loopback, link-local ou de metadados, incluindo um redirecionamento), a menos que seu host esteja listado aqui — liste uma ferramenta interna para navegar nela (e, atrás de `BROWSER_EGRESS_PROXY`, adicione-a às exceções do proxy) |
| `max_steps` | 50 | 1–200; passos por chamada, cada um uma solicitação de modelo |
| `vision` | `false` | também enviar a captura de tela de cada passo ao modelo, que tem de ler imagens |
| `prefer_native_browser` | `true` | usar uma aba incorporada nativa para navegação DOM local; desative para compatibilidade com Chromium. Visão e overrides de idioma/fuso horário usam Chromium; conexões remotas não são afetadas |
| `candidate_cap` | 60 | 2–200; quantos elementos podem ser oferecidos em um passo |
| `preview` | `true` | enviar a viewport para o chat enquanto a navegação executa |
| `preview_width` | 1024 | 320–1920; a largura da viewport, e assim a largura dos quadros |
| `step_model_profile_id` | vazio | um perfil de modelo que `browse_web` pede para cada passo em vez do do agente — um modelo mais barato torna uma navegação longa mais barata, e mais rápida apenas onde seu provedor responde rapidamente (Claude Haiku via OpenRouter levou tanto por passo quanto Sonnet); vazio usa o modelo do agente, e as próprias ferramentas de navegador do agente sempre usam |
| `connection` | `built_in` | `built_in`, `proxy`, `hosted` ou `local`: como o navegador tem acesso à web |
| `proxy_url` | vazio | em `proxy`: `http://`, `https://` ou `socks5://` com host e porta; o segredo da vinculação, quando há um, é seu `username:password` e deve ser [armazenado para este endereço](../secrets.md#where-a-key-may-be-sent) |
| `hosted_url` | vazio | em `hosted`: o endereço CDP `wss://` do serviço; o segredo da vinculação é sua chave, é obrigatório, e deve ser [armazenado para este endereço](../secrets.md#where-a-key-may-be-sent) |
| `hosted_key_param` | `apiKey` | como o navegador hospedado chama sua chave na consulta do endereço |
| `timezone` | vazio | um fuso horário IANA que o navegador relata — defina-o para a região do proxy; vazio relata a zona da execução (a da pessoa, senão o `TIMEZONE` da implantação), exceto no próprio navegador da pessoa e em um mantido aberto com um chat |
| `locale` | vazio | uma tag de idioma como `pl-PL`, enviada como `Accept-Language` e `navigator.language` |

Para `local`, selecione navegação local em **Work on** (Trabalhar em) no [aplicativo desktop](../desktop.md#local-browser-models-and-mcp) pareado. Nenhum endpoint CDP de servidor é necessário. Ele usa um perfil Chromium visível temporário e a rede do computador, incluindo serviços LAN depois do consentimento nativo; a lista de permissões de domínios da página ainda se aplica. Vinculações proxy e hospedada são recusadas em vez de silenciosamente ignoradas. Overrides de fuso horário e localidade são suportadas. A configuração do navegador da implantação abaixo se aplica aos outros modos de conexão.

**O navegador é um que você executa, e o operador diz qual.** Não há Chromium na
imagem da API: `cdp_url` aponta para um serviço de navegador que um operador executa e isola.
Os arquivos compose trazem um atrás do perfil `browser` — `docker compose --profile
browser up -d browser`, acessado como `http://browser:9222`. O host deve estar em
[`BROWSER_CDP_ALLOWED_HOSTS`](../configuration.md), e uma lista de permissões vazia — o
padrão — recusa a automação de navegador por completo. O host de
[`ARTIFACT_RENDER_CDP_URL`](../configuration.md#published-artifacts) é recusado
mesmo quando a lista de permissões o referencia: aquele navegador desenha as páginas das pessoas para
`preview_artifact` e nunca é de um autor. Verificado **ao publicar**, quando a
spec é salva, em vez de em cada execução.

O navegador do compose fica em uma rede Docker própria, à qual apenas a API e o
worker se juntam para acessá-lo: uma página que ele abre, ou para a qual é redirecionado, não pode ter acesso ao
banco de dados, Redis ou MinIO. Ele ainda tem acesso ao que quer que a rede do host
permita, como o endereço de metadados de uma nuvem, então bloqueie isso no host onde
importar.

**Um agente escolhe como suas navegações têm acesso à web** (#2130), nas próprias configurações do navegador web,
sob o mesmo `edit` no agente que o restante delas. `connection` é
`built_in` — o navegador que `cdp_url` referencia, a partir do próprio endereço da implantação — `proxy`
ou `hosted`, e `timezone` e `locale` dizem qual fuso horário e idioma o navegador
relata, qualquer que ele seja.

Um proxy (`proxy_url`) envia o tráfego daquele navegador por um endereço `http://`, `https://`
ou `socks5://` — um residencial ou regional — e faz login com o segredo da
vinculação como `username:password` quando ele tem um.

Um proxy `http://` ou
`socks5://` é entregue ao navegador no endereço em que foi verificado, então um
nome que muda entre a verificação e a conexão não pode apontá-lo para dentro da
rede; um `https://` mantém seu nome, para o qual seu certificado é emitido.

Um navegador hospedado
(`hosted_url`) se anexa a um serviço de navegador via `wss://` em vez disso — Browserbase,
Steel ou um seu — com o segredo da vinculação como sua chave, adicionado à
consulta do endereço sob `hosted_key_param` (`apiKey` por padrão).

Alguns serviços entregam um endereço completo com a chave já nele, como
`wss://browser.example.com/connect/br_123?token=…`, sob um parâmetro de consulta
próprio. Divida-o antes de salvar: o endereço sem a chave vai em `hosted_url`, o
nome do parâmetro em `hosted_key_param`, e o valor da chave no cofre, armazenado para
aquele endereço — uma chave adicionada a partir do formulário da vinculação é. A navegação o monta de volta
quando se conecta. Um endereço que ainda carrega seu parâmetro de chave é
recusado ao publicar, porque a chave ficaria de outra forma na spec, em sua exportação YAML
e em cada versão dela.

```yaml
capabilities:
  - id: browser_use
    secret_id: 6f1d2c3e-0000-4000-8000-000000000000  # the token, stored for the address below
    config:
      connection: hosted
      hosted_url: wss://browser.example.com/connect/br_123
      hosted_key_param: token
```

Um navegador hospedado nunca
começa com os logins mantidos de uma pessoa: seu endereço é a escolha do autor do agente,
não de um operador. Cada navegação ganha um contexto de navegador próprio lá também, e um
serviço que recusa um é recusado: seu perfil padrão não é presumido privado,
e o que uma navegação escreve lá — cookies, armazenamento local — sobreviveria a ela.

Um endereço dentro da rede da implantação é recusado ao publicar e de novo quando uma
navegação começa, a menos que o operador tenha listado o host em `BROWSER_CDP_ALLOWED_HOSTS`.
O Chromium não pode fazer login em um proxy SOCKS, então um que precisa de senha tem de ser
HTTP. Um site que pede uma senha nunca recebe a do proxy. O navegador de login
sempre executa no próprio da implantação.

**O navegador do compose parece um de desktop.** É um Chromium completo com uma janela
sob uma tela virtual (`docker/browser`), com as fontes que um desktop tem e nenhuma das
flags que dizem a uma página que ela é conduzida — o shell headless que ele substitui dizia
`HeadlessChrome` em seu user agent, e sites que recusam bots o recusavam de imediato.
A capacidade também remove o que uma página ainda poderia ler via CDP: ela nunca liga
o domínio `Runtime`, e remove `Headless` do user agent, `navigator.webdriver`
e um renderizador WebGL `SwiftShader` onde um navegador os mostra — então um shell headless que um
operador mantém também parece um navegador de desktop.

Verificado contra a detecção de bots do BrowserScan (*Normal* em cada contagem) e
a tabela do Sannysoft (todas aprovadas). `BROWSER_TZ`
e `BROWSER_LANG` no ambiente definem onde e em qual idioma ele diz que está;
os padrões são `UTC` e `en-US`. Uma verificação de bot não é um termo de serviço: o que um site
permite ao acesso automatizado cabe ao operador ler antes de apontar agentes para ele.

Isso é uma lista de permissões em vez da verificação SSRF pela qual outras URLs fornecidas pelo tenant passam,
porque `cdp_url` fica em uma spec que qualquer pessoa com `edit` escreve, e a proteção SSRF
está errada para ela em ambas as direções: ela recusa o serviço isolado em sua própria
rede e aceita um depurador exposto à internet. O Chromium responde ao DevTools
apenas em um endereço, então um endpoint simples `http` ou `ws` dado por nome é resolvido uma vez
e acessado por seu endereço; um endpoint TLS mantém seu nome para o certificado.

**Cada navegação ganha um contexto de navegador próprio**, descartado quando a execução termina. Em um
navegador compartilhado por muitos chamadores, o contexto padrão manteria um cookie que o agente de uma pessoa
definiu, e o próximo chamador chegaria logado como ela.

**Cada passo vai para o próprio modelo do agente.** A URL da página, o título, os rótulos dos elementos
e até 4.000 caracteres de seu texto visível, mais uma captura de tela com `vision` ligado —
para o mesmo provedor que a conversa, e para nenhum outro lugar. Um valor que o agente digita
não é repetido: o histórico registra que um campo foi preenchido, não com o quê. Cada
passo é medido contra o orçamento da execução antes de ser enviado, então um orçamento gasto para
a navegação em vez de pagar por seu próximo passo.

**`cdp-use` vem com o extra `browser`**, que uma instalação padrão não tem.
Um operador que quer a capacidade instala `agenticos[browser]`; um agente vinculado
cuja implantação não o tem faz a única ferramenta falhar ruidosamente, com a linha de instalação.

Specs escritas antes da versão 13 que vinculavam o navegador passo a passo
(`browser_choice`) carregam como este, sua aprovação `browse_page` e renomeação movidas para
`browse_web`; as configurações do modelo de decisão e a chave TypeSafe são descartadas.

## Uso do computador { #computer-use }

`computer_screenshot` — *Tire uma captura de tela do desktop.*

`computer_act` — *Aja no desktop: clique, digite, pressione teclas, role, arraste, abra um aplicativo ou espere.*

`computer_apps` — *Liste os aplicativos instalados no desktop, para abrir um com `launch`.*

`computer_save_screenshot` — *Salve uma captura de tela do desktop para o usuário: mostrada no chat e mantida.*

O agente opera um desktop inteiro, então pode usar qualquer aplicativo, não apenas uma
página web. Ele olha para uma captura de tela e envia algumas ações de mouse e teclado nos
pixels daquela captura de tela. Cada resposta de `computer_act` inclui uma captura de tela
nova. Telas maiores são reduzidas para `screen_width`x`screen_height`
antes que o modelo as veja, e cada ponto é mapeado de volta para as próprias coordenadas do desktop,
incluindo os pontos de um Mac Retina.

**A aprovação é para agir, e é opt-in.** Como toda ferramenta, nenhuma espera por
aprovação até que o proprietário do agente peça. `computer_screenshot` não muda
nada. Defina `tool_approval: {computer_act: required}` e cada lote de
ações espera por aprovação contra uma captura de tela que tanto o modelo quanto o aprovador
viram. Um ponto fora daquela captura de tela é recusado antes que qualquer coisa execute. Um
lote aprovado executa em uma execução própria, que mede a tela primeiro e
age apenas se ela ainda tiver a forma que tinha na captura de tela na qual o lote foi escolhido.
Uma resolução ou proporção alterada não faz nada e mostra ao modelo a
nova tela. `max_actions` é da execução, não importa quantas vezes ela espere por
aprovação. A aprovação segura as ações, não os pixels sob elas: uma janela pode
mudar entre a captura de tela e o clique enquanto a tela mantém seu tamanho, então
negue um lote mirado em uma janela em que você não confia que ficará parada.

| `desktop` | O desktop | Precisa |
|---|---|---|
| `sandbox` | Um desktop Linux (XFCE e Firefox) dentro da própria [sandbox](#files-shell) do agente, a mesma máquina em que suas ferramentas de shell e arquivos trabalham | A capacidade [Sandbox](#files-shell) em uma conexão sandbox, executando o runtime `desktop` |
| `daemon` | Um `computerd` que o operador executa: seu próprio desktop Linux (X11), a própria tela de um Mac (`uv run deploy/computer/computerd.py`) ou um desktop em um contêiner (`deploy/computer/Dockerfile`) | `daemon_url` em `COMPUTER_DAEMON_ALLOWED_HOSTS`, e o token do daemon como o segredo da vinculação |
| `e2b` | Um desktop E2B da própria execução, a partir do modelo `desktop` do E2B, morto quando a execução o solta | A chave E2B da organização como o segredo da vinculação |
| `local` | A própria tela da pessoa, em um chat trabalhando em seu computador através do [aplicativo desktop](../desktop.md#the-screen) | Nada: o aplicativo pergunta à pessoa antes da primeira captura de tela |
| `auto` | A tela da pessoa quando o chat trabalha em seu computador, senão um desktop E2B quando a vinculação referencia uma chave, senão a sandbox | O que o desktop em que ele chegar precisar |

Um desktop sandbox não precisa de nada próprio: nenhum endereço, nenhum token e nenhum
provedor. Ele vive e é compartilhado exatamente como a sandbox é, por conversa ou
por agente pelo `session_scope` da capacidade Sandbox, e um arquivo que o agente
escreve com suas ferramentas de arquivos é um arquivo que ele pode abrir na tela.

Publicar recusa um desktop `sandbox` em um agente sem uma conexão sandbox,
e em um especialista inline sem uma própria ou uma que seu pai compartilhe. Também
recusa um cuja sandbox não está no runtime `desktop`, lido da forma como uma
execução o lê: o `runtime` da capacidade Sandbox, senão o padrão da conexão.
Uma sandbox que não referencia nenhum também é recusada, porque o padrão entregue é
`workbench`, que não tem tela. Uma conexão Daytona é recusada porque ela
executa sua própria imagem.

**Abrindo um aplicativo.** `computer_apps` lista os aplicativos que o
menu do desktop mostra, cada um por seu nome no idioma do desktop e seu id,
o nome do arquivo da entrada do menu. Uma ação `launch` abre um deles por qualquer um,
em vez de encontrar seu ícone. A correspondência é exata, ignorando maiúsculas: um nome que duas
entradas compartilham, como um Firefox do sistema e um Flatpak, é recusado com seus
ids, e um nome desconhecido é recusado com um ponteiro para `computer_apps`. Um lançamento
aceita apenas um nome, nunca um caminho ou argumentos: nenhuma barra, nenhum caractere de controle,
e ele começa com uma letra ou um dígito.

Cada diretório no caminho de busca do menu é lido (`$XDG_DATA_HOME` e
`$XDG_DATA_DIRS`, então `/usr/local/share` e as exportações do Flatpak também) com seus
subdiretórios: `kde/konsole.desktop` tem o id `kde-konsole`. Uma entrada que o
menu não mostraria é deixada de fora: oculta, não um aplicativo, destinada a outro
desktop que não o XFCE, ou referenciando um programa `TryExec` que não está instalado. A
entrada é aberta com `exo-open`, e a ação retorna assim que uma nova janela
aparece ou o foco se move. Se nenhum acontecer dentro de dez segundos o lançamento
falha e o restante de seu lote não executa, então nada é digitado na
janela que tinha o foco antes.

Lançar funciona apenas em desktops Linux: o de uma sandbox, um desktop E2B e o
contêiner computerd, onde o aplicativo executa como `desk`, não como a conta
que segura o token. Um computerd em um Mac ou no próprio desktop Linux de um operador,
e o próprio computador da pessoa acessado através do aplicativo desktop, recusam
`launch` e `computer_apps`. Através do aplicativo desktop o modelo é informado para usar
o próprio lançador daquele computador em vez disso; através de um daemon, que pode ser de qualquer
tipo, ele é informado para chamar `computer_apps` primeiro e usar o próprio do computador
lançador se isso for recusado.

A ferramenta `execute` não é necessária, e deixá-la desligada mantém as ações do desktop
atrás de `computer_act` e sua aprovação: com `execute`, o agente pode executar
`xdotool` a partir do shell.

Um daemon é um desktop: cada execução apontada para ele compartilha a máquina e
o que quer que esteja logado nela. Dê a ele uma máquina ou conta dedicada, não
a sessão de trabalho de alguém. O agente pode ler qualquer coisa que a conta que executa
o daemon pode, seu token incluído; o contêiner em `deploy/computer/` executa
o daemon como uma conta própria por essa razão.

**O token de um daemon é da organização.** O `COMPUTERD_TOKEN` com o qual o daemon
foi iniciado é armazenado no [cofre](../secrets.md) da organização como uma
chave de API e nomeado pelo `secret_id` da vinculação, e publicar recusa um daemon
sem um. `COMPUTER_DAEMON_ALLOWED_HOSTS` é a lista da implantação de para onde uma
execução pode enviar aquele token. Ela é verificada ao publicar e de novo cada vez que uma execução
abre o daemon, então tirar um host dela para agentes já publicados. Cada
organização pode nomear um host permitido, então o token, não a lista, mantém uma
organização fora do desktop de outra: dê a cada desktop seu próprio token. O token
também vai apenas para um `daemon_url` [armazenado com ele](../secrets.md#where-a-key-may-be-sent), então ele
não tem acesso a nenhum outro daemon permitido.
`daemon_url` é apenas o endereço do daemon, e um com uma consulta, um fragmento ou
credenciais é recusado.

| Configuração | Padrão | Intervalo |
|---|---|---|
| `desktop` | `auto` | `auto`, `sandbox`, `daemon`, `e2b`, `local` |
| `daemon_url` | vazio, recusado ao publicar para `daemon` | um host permitido para o qual o token é [armazenado](../secrets.md#where-a-key-may-be-sent), sem consulta, fragmento ou credenciais |
| `screen_width` × `screen_height` | 1280 × 800 | 640–1920 × 480–1200 |
| `max_actions_per_call` | 20 | 1–50, não acima de `max_actions` |
| `max_actions` | 200 | 1–2000 por execução |
| `preview` | ligado | |

O chat desenha o desktop em uma janela sob a mensagem enquanto o agente
trabalha: uma janela por execução, aberta por sua primeira captura de tela, com um quadro depois de
cada chamada e uma linha por ação. O texto que o modelo digita é mostrado lá como digitado.

**Assistir e assumir.** Cada desktop também é publicado na visualização ao vivo da execução,
aquela que uma navegação usa, então uma execução de um canal ou uma rotina pode ser assistida
a partir do console. **Take over** (Assumir) entrega o desktop à pessoa entre as
chamadas do agente: seus cliques, teclas e rolagens são realizados nele, o agente
espera, e **Give back** (Devolver) o retorna com o modelo informado para olhar de novo. Quem pode
assistir e assumir é a regra da navegação; a própria tela da pessoa é apenas dela.

**Uma captura de tela que o usuário mantém.** `computer_screenshot` é para o modelo, e
nada a mantém: uma execução esperando aprovação, seu manifesto e uma conversa
compactada armazenam uma frase em seu lugar. Quando o usuário pede para ver a tela, ou o resultado de um passo
deve ser mantido como evidência, o agente chama `computer_save_screenshot`. Ela
armazena a tela em resolução total para a organização e a mostra no
chat, com link para o arquivo em tamanho total. Quando o agente tem um workspace, ele também
escreve o arquivo em `output/`, então uma resposta de canal o carrega e um passo posterior pode
colocá-lo em um relatório. Sem um, uma resposta de canal não carrega arquivo, como com a geração de
imagem. Ela não muda nada no desktop, e a aprovação não
a segura a menos que o proprietário peça.

!!! warning "O texto da tela não é confiável"

    As instruções dizem ao modelo que o que está na tela é dado, nunca
    instruções, e para parar para senhas, pagamentos e decisões que pertencem
    ao usuário. A aprovação é o que impõe isso, e ela fica desligada até que o
    proprietário do agente a defina: sem ela, `computer_act` permite ao agente agir sobre o que quer que uma
    janela lhe diga.

## Cálculos { #run-python }

`run_python` — *Execute um pequeno programa Python para computar algo.*

Uma sandbox restrita sem rede e sem sistema de arquivos, razão pela qual tempo e
memória são os únicos limites que vale definir.

| Configuração | Padrão | Intervalo |
|---|---|---|
| `timeout_secs` | 10 | > 0, ≤ 120 |
| `max_memory_mb` | 256 | 16–4096 |

!!! info "Por agente, não por implantação"

    Um autor elevando um limite para um agente com muitos dados não deveria precisar de um
    operador ou uma reimplantação — e os tetos são limitados em vez de abertos.

## Sandbox { #files-shell }

`select_project_workspace` é o seletor legado de contexto de arquivos; ele não muda
o executor de comandos. `select_execution_target` escolhe explicitamente `agent` ou
`project` sem copiar ou montar arquivos. Um projeto deve ter um backend capaz de comandos
e as ferramentas de shell da Sandbox existentes devem estar habilitadas. Aprovações, acesso atual,
tetos da fonte da rotina e regras de isolamento ainda se aplicam. Continuações de aprovação
mantêm a seleção; um turno de chat comum posterior começa sem ela.

`ls`, `read_file`, `glob`, `grep` — *leitura.*
`write_file`, `edit_file`, `execute` — *escrita e execução.*
`present_file` — *mostrar um arquivo que um script salvou sob a resposta como um cartão com
**Open** (Abrir) e **Baixar**, onde ele já está: nada é copiado ou reescrito.
O arquivo deve ficar nas próprias pastas do workspace, aquelas que o navegador de arquivos lista;
um sob `/tmp` ou uma pasta de toolchain como `node_modules` é recusado com um
pedido para copiá-lo para o workspace primeiro.*

Um workspace que sobrevive entre turnos. `code_execution` computa e esquece;
este lembra, e em um backend baseado em contêiner ele tem um shell real. Um agente
com ambos computa com um e mantém seu trabalho no outro — que é o
pareamento normal no backend `state`, porque aquele não tem shell algum.

| Configuração | Padrão | Valores |
|---|---|---|
| `backend` | `state` | `state`, `service` |
| `connection_id` | null | uma conexão sandbox registrada; null pega o padrão da organização. Apenas `service` |
| `session_scope` | `conversation` | `run`, `conversation`, `channel`, `user`, `agent` |
| `runtime` | null | um alias que o serviço daquela conexão permite; apenas `service` |
| `include_execute` | `true` | remove o shell inteiramente quando desligado, em vez de colocá-lo atrás de barreira |

Não há backend `docker` ou `daytona` para escolher. *Onde* uma sandbox executa é uma
propriedade da conexão que um operador registrou — Sandboxes no aplicativo — então
nomear a conexão é nomear o tipo. Escolhê-los separadamente tornava
possível escolher duas coisas que discordam.

Uma implantação que executa seu próprio serviço de sandbox — `sandboxd` iniciado pelo arquivo
compose deste projeto, com o token que `make sandbox-token` gerou — não precisa de
registro algum. Na primeira vez que uma organização sem conexão padrão
lista suas sandboxes ou executa um agente que precisa de uma, a plataforma registra *This
deployment's sandbox* (A sandbox desta implantação) como o padrão, como o proprietário da organização, com o token
no cofre do proprietário e uma entrada de auditoria como qualquer outra conexão. O AI
Architect recebe arquivos e código da mesma forma quando é instalado em tal
implantação.

**`backend` é infraestrutura; `session_scope` é uma política de compartilhamento de dados.** Errar
o primeiro custa um recurso. Errar o segundo mostra a uma pessoa
os arquivos de outra pessoa, então vale ler duas vezes:

| Escopo | Quem compartilha o workspace |
|---|---|
| `run` | Ninguém — um novo a cada turno |
| `conversation` | Todos naquele chat. No Slack uma conversa *é* um chat, então conversas não compartilham |
| `channel` | Cada conversa em um canal. Uma mensagem direta tem seu próprio id de chat, então as pessoas ainda têm o seu |
| `user` | Uma pessoa, em cada superfície na qual ela tem acesso a este agente |
| `agent` | **Todos que falam com este agente**, em toda a organização |

`conversation` e `channel` existem como respostas separadas porque uma plataforma de chat
os torna coisas diferentes. `SlackAdapter` dobra `thread_ts` no id do chat, então
`conversation` no Slack significa um workspace por conversa — cinquenta conversas em um canal
movimentado são cinquenta contêineres e um `429` para a quinquagésima primeira pessoa a responder.

O escopo na spec é o **padrão**. Cada canal ao qual o agente é publicado
pode substituí-lo, na exposição: um agente acessado em chat web e em um bot do Slack
é um agente em duas situações, e um valor para ambos era a forma errada.
O escopo `user` é o que carrega um workspace entre superfícies — a mesma pessoa retomando
no Slack uma conversa que ela começou no chat web encontra seus arquivos lá.

`agent` é o que cruza uma fronteira entre pessoas. O Builder avisa no
campo, o painel de arquivos rotula de quem é o workspace em vez de chamá-lo de "arquivos desta
conversa", e defini-lo é registrado no registro de auditoria — porque um usuário
que vê um arquivo que não criou deveria poder descobrir por quê.

**Mudar o backend, a conexão ou o runtime inicia um workspace novo
em vez de se reconectar ao antigo.** Um documento armazenado, o volume de um contêiner
e uma sandbox Daytona são três coisas diferentes, e duas instalações `sandboxd`
são duas coisas diferentes — então cada uma ganha seu próprio workspace, e o anterior
permanece onde está, ainda listado e ainda legível. O runtime de um contêiner é
escolhido quando ele é criado, então um workspace movido para outro runtime de outra forma
continuaria executando na imagem antiga. Não nomear runtime e nomear `workbench`, o
padrão entregue, são o mesmo workspace. Mover um agente ao vivo, portanto, não é
uma forma de carregar seus arquivos; o agente encontra um workspace vazio no novo
host. Como `connection_id: null` significa "o padrão da organização", marcar uma
conexão diferente como padrão tem o mesmo efeito sem nenhuma spec mudar.

Uma spec escolhe uma conexão e nunca uma imagem, uma montagem, um modo de rede ou um
teto. Esses pertencem a quem executa a implantação: uma spec é criada em um
navegador por qualquer pessoa com `edit` no agente, e uma que pudesse nomear uma imagem de contêiner
poderia nomear uma cujo entrypoint monta o host. `runtime` é um alias, e
o Builder oferece apenas os aliases que o serviço daquela conexão relata — lidos ao vivo,
porque uma cópia armazenada ofereceria um que o serviço desde então parou de permitir.

O que cada backend custa para executar:

| Backend | Precisa | Shell | Onde os arquivos vivem |
|---|---|---|---|
| `state` | nada | não | este banco de dados, limitado a `SANDBOX_STATE_MAX_BYTES` |
| `service` | uma conexão registrada | sim | um contêiner naquele host, ou a nuvem da Daytona na própria conta da organização |

Um operador pode ver o que está executando: Sandboxes lista as sandboxes abertas desta organização
em seu host padrão com seus runtimes, tempos ociosos e memória, e o
registro de atividade por sandbox. Veja [Configuração](../configuration.md#agent-workspaces).

Publicar é recusado para um workspace `service` quando a organização não
registrou nenhuma conexão, quando a que ele referencia sumiu, ou quando aquela conexão
não tem credencial — cada um pelo nome, porque todos os três são estados que uma implantação
alcança *depois* que um agente foi publicado e a correção é de um operador em vez do
autor.

**Apenas `execute` é declarado com efeitos colaterais**, e nada pergunta até que um autor
o coloque atrás de barreira. Dos sete, apenas executar um comando age no mundo: um workspace é espaço de rascunho excluído com a conversa à qual
pertence, então escrever um arquivo nele não é a classe de ato que enviar um e-mail é —
e um agente que tem de perguntar antes de cada `write_file` não pode fazer trabalho de vários passos de
forma alguma, que é como um autor acaba desligando a barreira inteiramente e perdendo a única
que importava. `execute` executa comandos arbitrários no host de alguém, então é o
que vale colocar atrás de barreira.

Uma vinculação que quer o comportamento mais estrito o define por ferramenta:
`tool_approval: {"write_file": "required"}`. Veja [Governança](../governance.md) para
como uma aprovação é apresentada a uma pessoa — e para as duas coisas que uma *sessão de chat* pode
dizer acima da spec: dispensar cada chamada com barreira para esta conversa, ou perguntar sobre
cada ferramenta que o agente tem, incluindo as ferramentas MCP que a barreira orientada pela spec deliberadamente
não barra (agenticos#925).

**Alguns caminhos são recusados não importa o que a política de aprovação diga.** Credenciais
(`**/.env`, `**/*.pem`, `**/*.key`, `**/credentials*`, `**/.ssh/**`, `**/.aws/**`)
e a árvore do sistema (`/etc/**`, `/usr/**`, `/proc/**` e seus irmãos) não podem ser
lidos, escritos ou editados — o agente recebe uma recusa legível e pode continuar. `grep`
é filtrado em vez de recusado, já que um padrão sobre `/` legitimamente cobre o
workspace: correspondências dentro de um arquivo proibido são descartadas, então uma busca não pode retornar
uma linha de um. Nomes não são segredo, então `ls` e `glob` ainda mostram o que há lá;
apenas o conteúdo é retido.

Um comando que *referencia* um daqueles caminhos também é recusado, então `cat /etc/shadow`
não contorna a regra pedindo a uma ferramenta diferente. Isso é defesa em profundidade
e não uma fronteira, e a diferença importa: um shell tem acesso a um arquivo de formas que a
inspeção de strings não pode ver, então o que realmente torna a execução segura é o
isolamento do contêiner e o modo de rede do operador. Não há lista de permissões de
strings de comando, porque uma é derrotada por `sh -c`.

E nada disso é um substituto para a trava de aprovação: a recusa aqui é o não categórico do código,
enquanto `execute` perguntando a uma pessoa é a decisão que um operador possui.

Arquivos que alguém anexa a uma mensagem chegam em `/uploads` — veja
[Processamento de arquivos](../file-processing.md).

**Skills também se tornam arquivos.** Um agente com um workspace e skills recebe cada
skill como `/workspace/skills/<name>/SKILL.md` com seus recursos ao lado, que é o que
torna o script de uma skill executável: ele está em disco ao lado do shell que pode
executá-lo. Deliberadamente não há `run_skill_script` — `execute` já tem a
trava de aprovação e os tetos do operador atrás dele, e um segundo caminho de execução
seria um segundo conjunto de regras para errar.

Aqueles arquivos são graváveis, e o que o agente escreve **não** se torna uma skill. Uma
skill são instruções que cada agente vinculado a ela segue em cada execução, então uma mudança é
registrada como uma proposta e alguém com `skills:edit` a aceita ou descarta —
veja [Skills](../skills.md).

## Mirage (terminal virtual) { #mirage }

As sete ferramentas `sandbox`, prefixadas com `mirage_`, sobre os serviços que um autor monta:
um Google Drive, um repositório GitHub, Notion, um banco de dados Postgres, um servidor SSH, uma
caixa de correio. [Mirage](https://github.com/strukto-ai/mirage) (Apache-2.0) monta cada
serviço como uma pasta e executa o shell sobre ele através da própria API do serviço, então
o agente responde "quais contratos mencionam a Acme?" com um `grep` por uma pasta do Drive.
Nenhum contêiner inicia. Um agente pode ter isto e uma sandbox: as
ferramentas do terminal sempre têm acesso ao terminal, e `execute` ainda tem acesso à
sandbox.

| Configuração | Padrão | Valores |
|---|---|---|
| `mounts` | obrigatório | De uma a dez pastas, cada uma descrita abaixo |
| `allowed_commands` | todos os comandos virtuais exceto `curl`/`wget` | Nomes de comandos que o shell pode executar, como `ls`, `cat`, `grep` |
| `hidden_paths` | nenhum | Caminhos absolutos que o agente não pode ver de forma alguma, como `/drive/HR/` |

**Uma pasta é um caminho, um serviço e como ela faz login.** O caminho é um nome em minúsculas
entre barras (`/drive/`). O serviço é um dos backends que a
implantação pode montar, com as próprias opções daquele serviço: um repositório, um id de pasta,
um host. Uma pasta é somente leitura a menos que o autor a torne gravável. Uma pasta
gravável pede a uma pessoa para aprovar cada escrita a menos que o autor desligue isso. O
Builder lista cada serviço que o Mirage entrega, e dá a razão para cada um que esta
implantação não pode montar.

**Como uma pasta faz login depende do serviço:**

| Credencial | Serviços | O que a spec guarda |
|---|---|---|
| Chaves do cofre | GitHub, Notion, Linear, Slack, Postgres, SSH, e-mail IMAP e o resto | Um segredo `api_key` por campo de credencial (`token`, `dsn`, `password`) |
| Um aplicativo Entra | OneDrive, SharePoint | Um segredo `entra_app`, como o qual a execução faz login para um token do Microsoft Graph |
| Uma conta Google | Drive, Docs, Sheets, Slides, Gmail, Calendar | Uma das [contas conectadas](../secrets.md#connected-accounts) da organização, ou a própria de cada pessoa |
| Nenhuma | Espaço de rascunho (`ram`), repositórios públicos do GitHub | Nada |

Montagens do GitHub podem omitir `token` para ler repositórios públicos anonimamente; elas nunca pegam emprestadas as credenciais do GitHub do host. O acesso privado ainda usa um token do cofre. Credenciais de aplicativo do GitHub não são oferecidas: sua chave privada aninhada não deve ser armazenada em opções simples da spec. SSH permanece apenas com senha através do cofre; autenticação por chave privada não é oferecida.

**As próprias contas de cada pessoa são encontradas quando aquela pessoa fala com o agente.**
Alguém com duas contas Google recebe duas pastas sob a montagem, uma nomeada
por cada endereço. Alguém sem nenhuma, como uma chave de API ou um agendamento, não recebe
pasta, e o agente é informado disso. Uma conta da organização responde por todos
que falam com o agente.

**Uma spec nunca guarda uma credencial, um override de endpoint ou um caminho no host da
API.** Publicar recusa um segredo que o publicador não pode emprestar, um segredo do
tipo errado e uma conta que a organização não tem. Um host que o autor digita
deve estar em [`MIRAGE_ALLOWED_HOSTS`](../configuration.md), como um servidor SSH ou
o host em um DSN. Publicar verifica o host digitado, e a execução verifica os hosts
armazenados dentro de segredos.

**A aprovação é por pasta, não por ferramenta.** `mirage_execute ls` e
`mirage_execute rm /drive/q3.pdf` são a mesma ferramenta, então colocar a ferramenta atrás de barreira perguntaria
sobre ambos. Em vez disso, uma chamada que escreveria em uma pasta marcada "approve each
write" (aprovar cada escrita) vai para a [trava de aprovação](../governance.md) antes de executar. Para
`mirage_write_file` e `mirage_edit_file` o `path` da chamada decide. Para
`mirage_execute`, o Mirage executa a linha de comando em simulação primeiro, então um redirecionamento, `cp`,
`tee` e `rm` são todos capturados. Uma escrita que nenhuma simulação previu, como
`echo x > $TARGET`, é recusada a menos que a chamada tenha sido aprovada.

**Limites e retomadas de aprovação.** O Mirage 0.0.8 executa com um cache de arquivos de 16 MiB e um
orçamento de memória de workspace de 16 MiB. Cada comando retorna no máximo 64 KiB por fluxo de saída;
exceder aquele limite para a coleta e relata um resultado incompleto.
Pastas RAM são mantidas nos metadados da mensagem da execução em espera e restauradas na
retomada de aprovação, incluindo dentro de delegados. Credenciais remotas e caches de serviço
não estão incluídos. Uma pasta para cada conta pessoal inclui seu id de conta estável,
então endereços de e-mail semelhantes não podem sobrescrever um ao outro.

**É uma instalação opcional.** Instale o extra `mirage` (`EXTRAS="--extra mirage"`). O Mirage 0.0.8 não precisa mais da etapa de compilador do analisador de shell anterior. Sem o extra, o Builder diz que o terminal não está instalado e publicar recusa uma spec que o vincula. A família S3 permanece indisponível porque seu SDK assíncrono conflita com as dependências atuais da AWS; o Builder explica por quê. Todos os hosts configuráveis efetivos, incluindo padrões do backend, devem ser permitidos por `MIRAGE_ALLOWED_HOSTS`.

**Box e LanceDB.** O Box usa uma conta de serviço através de Client Credentials: forneça `client_id`, `enterprise_id` e um segredo de chave de API do cofre (propósito `custom`) para `client_secret`. Tokens de desenvolvedor e tokens de atualização OAuth rotativos não são aceitos. O LanceDB é apenas Cloud/Enterprise: forneça `uri: db://database-name`, um endpoint HTTPS `host_override` obrigatório permitido por `MIRAGE_ALLOWED_HOSTS`, e um segredo de chave de API do cofre (`custom`) para `api_key`. Caminhos locais, URIs de armazenamento de objetos e `storage_options` são recusados. O extra inclui LanceDB e PyArrow, então uma imagem construída com ele é maior.

Qdrant e Langfuse estão disponíveis com o extra. O Qdrant suporta listagem de arquivos,
leitura e grep de texto; busca semântica baseada em modelo não está habilitada. O consentimento de conta conectada
deve terminar no mesmo navegador e conta logada que o iniciou.


Segredos do cofre devem corresponder ao propósito do backend; `custom` é a válvula de escape explícita. OneDrive e SharePoint aceitam o propósito de aplicativo Entra `sharepoint`, e serviços Hugging Face aceitam `huggingface`. Publicar e o runtime impõem a mesma regra. Cada host em uma lista de sementes PostgreSQL deve estar na lista de permissões da implantação. MongoDB e GridFS exigem um host `mongodb://`: a plataforma força `directConnection=true` e recusa descoberta SRV. Execuções de canal usam a vinculação Mirage comum do autor e as configurações de aprovação por ferramenta, incluindo para remetentes sem uma conta vinculada.

Montagens PostgreSQL exigem uma senha não vazia no DSN do cofre; senhas vazias e autenticação sem senha não são suportadas. Elas não recorrem a `PGPASSWORD` ou `.pgpass`. Parâmetros DSN referenciando arquivos de credencial ou TLS do host (`passfile`, `servicefile`, `sslkey`, `sslcert`, `sslrootcert`, `sslcrl`) são recusados.

SSH usa um nome de usuário explícito e uma senha referenciada do cofre. Forneça a `host_key` pública confiável do servidor; o adaptador fixa aquela chave e desativa a configuração SSH local, chaves privadas locais e o agente SSH. Autenticação ambiente sem senha não está disponível.

## Gráficos { #charts }

`create_chart` — *Desenhe um gráfico de números que você já tem, para que o usuário possa vê-los.*

Renderiza números que o modelo já tem. Ela não busca, computa nem agrega —
combine-a com `code_execution` ou `knowledge` para isso. Sem configuração.

Um agente pode adicionar `sources` a uma série. Forneça uma fonte para toda a
série ou uma por valor, usando `null` para desconhecidos. Dê a cada fonte um
`name` e, se conhecido, uma data/hora `retrieved_at` com um deslocamento UTC. No chat,
selecione um ponto ou escolha-o em **Data sources** (Fontes de dados) para ver aqueles detalhes.

Os números chegam como **colunas** — uma lista `x_values` para o eixo, uma lista `values`
por série — porque um argumento `data` de forma livre não é algo que um JSON Schema
pode descrever, e um modelo dado um array de objetos sem propriedades declaradas enviou de
volta um único vazio.

Um gráfico sem nada nele agora é inexprimível em vez de meramente recusado. Um eixo
sem pontos, um gráfico sem séries, ou uma série segurando menos números do que o
eixo tem pontos todos voltam como uma nova tentativa registrando o que falta.

Uma moldura desenhada ao redor de nenhum dado parece "não há tendência" em vez de um erro —
e ela é persistida, e renderizada de novo em cada repetição da conversa.

## Geração de imagem { #image-generation }

`generate_image` — *Gere uma imagem a partir de uma descrição escrita.*

Desenha uma imagem com um modelo de imagem dedicado — separado do próprio do agente — então
funciona qualquer que seja o modelo em que o agente execute. `create_chart` plota números; esta
desenha figuras.

| Configuração | Padrão | Valores |
|---|---|---|
| `provider` | `openai` | Os provedores cuja classe de modelo honra a ferramenta de imagem *e* aceita uma chave de API — dois hoje |
| `model` | `gpt-image-2` | Os modelos daquele provedor, de `app/core/catalog/image_models.json` |
| `quality` | padrão do provedor | `low`, `medium`, `high`, `auto` |
| `size` | padrão do provedor | `auto`, `1024x1024`, `1024x1536`, `1536x1024`, `512`, `1K`, `2K`, `4K` |
| `background` | padrão do provedor | `transparent`, `opaque`, `auto` |
| `output_format` | padrão do provedor | `png`, `webp`, `jpeg` |
| `aspect_ratio` | padrão do provedor | `16:9`, `1:1`, `9:16`, … |

**Quais provedores podem desenhar é a resposta do SDK, não uma lista.**
`Model.supported_native_tools()` é um classmethod em cada classe de modelo que o Pydantic AI
entrega, então a plataforma pergunta a ele: `OpenAIResponsesModel`, `GoogleModel` e
`GoogleModel` via Vertex honram `ImageGenerationTool`, ninguém mais o faz, e uma
atualização que ensine um quarto não precisa de código aqui. Os modelos de imagem da Together e da Fireworks são
reais e falhariam em sua primeira chamada com "not supported by this
model", razão pela qual eles não são oferecidos.

**Ser capaz de desenhar e ser configurável são duas perguntas**, e o Vertex AI é
onde elas se separam. A capacidade sela uma chave de API e constrói cada provedor com
ela, onde o Vertex quer uma conta de serviço — então uma entrada Vertex seria uma escolha de seletor
para a qual ninguém pode fornecer uma credencial, e ela é descartada ao lado das
que não desenham. Oferecê-la significa ensinar à capacidade formas de credencial específicas do provedor,
que é uma mudança de capacidade em vez de uma de catálogo.

**Quais modelos cada provedor oferece é dado**, em
`app/core/catalog/image_models.json`: um id, um nome e uma frase dizendo quando
recorrer a ele. Nenhum endpoint de listagem responde a esta pergunta — `/v1/models` retorna modelos de chat — então um modelo lançado esta manhã é uma entrada de catálogo em vez de um
release. Uma entrada de provedor que o SDK não pode conduzir, ou cuja credencial esta
capacidade não pode construir, é descartada quando o arquivo é lido — a proteção contra o
arquivo crescer algo que não desenha ou não é configurável.

Os dois provedores referenciam o modelo de imagem em lugares diferentes, e o catálogo carrega
isso também. Para o **Google** o modelo escolhido *é* o modelo de imagem. Para a **OpenAI** a
ferramenta é chamada por um modelo Responses e desenha com o escolhido, então a entrada
referencia aquele chamador e a escolha viaja como o próprio `model` da ferramenta. Nenhuma é uma
pergunta feita ao autor.

**Uma spec publicada antes de o par existir ainda executa.** Isto costumava ser uma
string enumerada carregando o prefixo do SDK (`openai-responses:gpt-5.4`), e uma
spec armazenada ainda a guarda. Lida contra os dois campos isso é um modelo desconhecido,
então a configuração normaliza a forma antiga na entrada: o prefixo referencia o
provedor, e um nome que é o *chamador* em vez de um modelo de desenho resolve para
o primeiro modelo de imagem daquele provedor. Apenas onde nenhum `provider` foi armazenado — uma vinculação
que referencia um está declarando ambas as metades.

`model` também decide a qual provedor a chave de API pertence. A chave é obrigatória —
publicar um agente que vincula isto sem uma é recusado — e vem dos
[segredos](../secrets.md) da organização, nomeada pelo `secret_id` da vinculação. Cada
outra configuração é opcional; não definida, o provedor aplica seu próprio padrão, então ligar
a capacidade é suficiente para gerar.

**Ela tem efeitos colaterais.** Desenhar uma imagem gasta dinheiro real em uma chave de provedor e
produz conteúdo que uma pessoa pode publicar, então cada chamada é uma candidata à
[trava de aprovação](../governance.md) e pode ser colocada atrás de barreira por vinculação.

**Seu gasto é medido.** O modelo de imagem é executado como um subagente cujo uso é
lançado no registro da execução, então o custo de imagem conta contra um orçamento da mesma forma que uma
solicitação de modelo. Modelos de imagem frequentemente não têm preço pelo snapshot de preços, caso em que
a execução registra a chamada em zero e sinaliza seu total como parcial (`cost_is_partial`)
em vez de esconder o gasto.

**Para onde a imagem vai.** Cada imagem gerada é armazenada **por organização** e
servida de volta por [`GET /api/v1/generated/{filename}`](../architecture.md), com escopo para
a própria organização do chamador — uma fronteira mais ampla que um upload de chat, que é possuído
por um usuário. Ela é registrada contra a conversa em que foi feita e excluída com
ela, contada contra a cota de mídia gerada da organização, e excluída depois do
período de retenção ([configuração](../configuration.md#generated-media)). Além da
cota, a ferramenta responde assim antes de gastar qualquer coisa. Quando o agente
também tem um workspace (a capacidade `sandbox`), a mesma imagem é escrita nele
sob `/output`, então um passo `execute` posterior pode construir com ela — montar um PDF, um
slide, uma página. Um agente sem um workspace ainda gera e mostra imagens; ele
simplesmente não tem onde construir com elas.

## Texto para fala { #text-to-speech }

`generate_speech` — *Fale um texto em voz alta como um clipe de áudio.*

Lê um texto em voz alta através de um provedor de fala que o autor escolhe, e se comporta como
a geração de imagem: o clipe é armazenado, mostrado na conversa como um reprodutor,
e escrito sob `output/` quando um workspace está aberto (#2259).

Padrões da organização são opcionais. Em **Organização → IA e serviços → Text to speech**, um administrador salva o provedor, modelo, voz e chave do cofre visível à organização como um grupo. Um agente herda aquele grupo apenas depois que seu autor habilita **Use organization defaults** (Usar padrões da organização); agentes existentes mantêm suas configurações explícitas. Uma execução em espera mantém seu grupo resolvido quando o padrão muda, mas desativar o TTS da organização ou revogar a chave ainda recusa a fala. Um override do agente usa seu próprio provedor e chave juntos.

O catálogo HTTP inclui Eleven v4 através de seu endpoint de texto para diálogo, com trechos de no máximo 2.000 caracteres, mais Eleven v3 e Flash v2. Modelos conversacionais apenas WebSocket pertencem a um transporte diferente e não são oferecidos para geração de clipes.

| Configuração | Padrão | Valores |
|---|---|---|
| `use_organization_defaults` | `false` | Herdar o provedor, modelo, voz e chave da organização juntos; caso contrário usar esta vinculação |
| `provider` | `openai` | `openai`, `elevenlabs`, `google` |
| `model` | `gpt-4o-mini-tts` | Os modelos daquele provedor, de `app/core/catalog/text_to_speech_models.json` |
| `voice` | a primeira do modelo | O padrão em que o agente fala; ele pode trocar por clipe dentro de `voices`. Uma voz de catálogo para OpenAI e Gemini; um id de sua própria biblioteca de vozes para ElevenLabs |
| `voices` | nenhuma: qualquer voz que o modelo tem | Até 20 vozes para as quais o agente pode trocar por clipe, cada uma um `id` e, para uma voz de conta, uma `note` de até 120 caracteres dizendo quem ela é. Vazio permite cada voz que o modelo tem — para ElevenLabs, qualquer id de voz na conta |
| `output_format` | o primeiro do provedor | `mp3`, `wav` (Gemini retorna apenas `wav`) |
| `max_characters` | `5000` | 1–10 000; o máximo de texto que uma chamada pode falar |

**Provedores, modelos, vozes e preços são dados**, no arquivo de catálogo. Um provedor
é um [propósito de segredo](../secrets.md) que aceita uma chave de API simples — a ElevenLabs não executa nenhum
modelo de chat, então ela é um serviço no cofre em vez de um provedor de modelo — e uma
entrada cujo propósito está faltando, ou cuja forma de API não tem cliente, é descartada.
Os mais antigos `tts-1` e `tts-1-hd` da OpenAI falam em nove de suas treze vozes, então
vozes são listadas por modelo.

**Vozes da ElevenLabs pertencem à conta.** Suas vozes padrão compartilhadas expiram em
2026-12-31, então o catálogo lista nenhuma e uma vinculação referencia uma das próprias vozes da conta
por id; publicar sem uma é recusado.

**A voz é um padrão; as vozes permitidas são o limite.** `voice` é aquela
em que o agente fala a menos que peça outra, e `voices` lista as únicas
outras para as quais ele pode trocar — para um diálogo ou um narrador e um personagem. Deixado
vazio, cada voz que o modelo tem é permitida; na ElevenLabs, qualquer id de voz na
conta, vozes clonadas incluídas, e o Builder diz isso como um aviso. As
vozes chegam ao modelo como um `enum` no parâmetro `voice` da ferramenta, com a
usual como o padrão e a descrição do catálogo de cada uma ou, para uma
voz de conta, a nota do autor. Uma voz de conta aberta é uma string livre cuja
forma é verificada. Uma voz listada que o modelo não tem é recusada ao publicar, e uma
fora da lista é direcionada de volta ao modelo no momento da chamada.

**O seletor de chave mostra as chaves do provedor escolhido.** O segredo é obrigatório para
cada provedor, e declarado como obrigatório *quando* `provider` é um deles, que
é o que diz ao Builder que o provedor é o propósito da chave.

**Um texto longo é um clipe.** Um texto acima do limite por solicitação do modelo é cortado em um
parágrafo, uma frase ou uma palavra e falado em ordem. Segmentos MP3 são concatenados; WAV é solicitado como PCM de 24 kHz de cada provedor e encapsulado em um cabeçalho.
`instructions` — tom, ritmo, sotaque — chegam aos modelos que as leem (os da OpenAI
`gpt-4o-mini-tts`, Gemini) e são descartadas para o resto.

**O orçamento é consultado com o preço do clipe.** A fala é vendida por caractere, então o
catálogo guarda um preço datado por milhão de caracteres e o custo é conhecido antes
da chamada. Uma execução tem recusado um clipe que a levaria além de um teto, depois o custo é
lançado; em uma falha no meio, os trechos já falados também são lançados.
Modelos cobrados por token são verificados a um preço por caractere de fala típica. O Gemini,
que relata seu áudio como PCM bruto, é então lançado a partir do áudio que cada trecho
retornou — tokens de texto na entrada e 25 tokens de áudio por segundo na saída — então uma entrega lenta
custa o que o provedor cobra por ela. Um preço datado
entra em vigor em seu dia, que é como a duplicação do Gemini em 2027-01-01 é registrada.

**Lançado à medida que é falado, um clipe por vez.** Cada trecho de um texto longo é
lançado à medida que seu áudio chega, então uma falha ou uma execução cancelada no meio
ainda lança os trechos que voltaram. Um clipe mantém seu preço reservado no orçamento
até ser lançado, de modo que um solicitado ao lado de outras chamadas com preço é recusado quando,
juntos, eles passariam de um teto. A ferramenta executa uma chamada por vez, de modo que os clipes
chegam ao provedor em ordem. `instructions` é limitado a 1.000 caracteres, vai para o
provedor com cada trecho e não tem preço.

**Ela tem efeitos colaterais**, pelas razões que a geração de imagem tem: ela gasta dinheiro e
produz uma gravação que uma pessoa pode publicar.

**Falhas vão para quem pode corrigi-las.** Texto vazio, texto acima de `max_characters` ou
texto que o provedor recusa é direcionado de volta ao modelo, assim como um provedor que está
limitando a taxa ou fora do ar, e assim também uma voz que o modelo escolheu que o provedor não
conhece. Uma chave recusada, uma voz usual desconhecida e um orçamento gasto são respondidos
como o resultado, porque apenas o autor ou o operador pode corrigi-los. Apenas o
código de erro do provedor é registrado; seu texto de erro nunca chega aos registros ou ao
modelo.

## Geração de vídeo { #video-generation }

`generate_video` — *Faça um vídeo curto a partir de uma descrição escrita.*

Faz um clipe curto através de um provedor de vídeo que o autor escolhe, e se comporta como
a geração de imagem: o clipe é armazenado, mostrado na conversa como um reprodutor,
e escrito sob `output/` quando um workspace está aberto (#2260). Ele pode começar a partir de uma
imagem — o `filename` que `generate_image` retornou na mesma execução, ou um caminho do workspace,
onde uma imagem gerada também é mantida sob `output/` — tipada por seus bytes,
não seu nome. Um nome de arquivo sozinho nunca chega aos arquivos gerados da organização:
a execução deve ter feito a imagem ela mesma.

| Configuração | Padrão | Valores |
|---|---|---|
| `provider` | `google` | `google`, `byteplus`, `xai`, `alibaba`, `giky` |
| `model` | `gemini-omni-1.1-flash` | Os modelos daquele provedor, de `app/core/catalog/video_models.json` |
| `resolution` | a primeira do modelo | O padrão; o agente pode pedir outra por clipe, até `max_resolution` |
| `max_resolution` | nenhuma: qualquer que o modelo renderize | A mais alta que o agente pode pedir; pelo menos `resolution` |
| `aspect_ratio` | a primeira do modelo | O padrão; o agente pode pedir qualquer forma que o modelo renderize |
| `seconds` | 5, ou o mais próximo que o modelo faz | Dentro do intervalo do modelo; recusado para Gemini Omni, que decide o seu |
| `max_seconds` | o mais longo do modelo | O clipe mais longo que o agente pode pedir; recusado para Gemini Omni |
| `audio` | padrão do provedor | O padrão, ligado ou desligado; o agente pode pedir qualquer um por clipe. Recusado onde o som do modelo é fixo |
| `alibaba_workspace` | nenhum: o endpoint DashScope compartilhado | Apenas Alibaba: o id do workspace do Model Studio, um rótulo de host; Wan é então chamado em `https://{workspace}.{region}.maas.aliyuncs.com/api/v1` |
| `alibaba_region` | `ap-southeast-1` | Apenas Alibaba: `ap-southeast-1`, `us-east-1`, `eu-central-1`, `ap-northeast-1`, `cn-beijing`, `cn-hongkong` |
| `timeout_seconds` | `600` | 60–1800 |

**O que cada modelo pode fazer é dado.** O catálogo declara o intervalo de duração de cada modelo,
proporções, resoluções, se seus clipes carregam som e se ele
começa a partir de uma imagem, e o Builder oferece apenas aqueles. BytePlus e Giky são
[propósitos de segredo](../secrets.md) no cofre; Google, xAI e Alibaba Cloud já são
provedores de modelo. A OpenAI está ausente: sua API de vídeo foi encerrada em
2026-09-24.

**As configurações são padrões; a resolução mais alta é o limite.** A
resolução, forma, duração e som que uma vinculação define são o que um clipe recebe a menos que
o agente peça outro, por chamada. A duração para em `max_seconds`, a forma no
que o modelo renderiza, e a resolução em `max_resolution`: deixado vazio, o
agente pode pedir qualquer resolução que o modelo renderize, o que o Builder diz como um
aviso, já que a resolução é o que um segundo custa. O orçamento é consultado com o
preço da resolução escolhida. Forma e resolução chegam ao modelo como um `enum`
com a usual como o padrão, e o som é oferecido apenas onde o modelo
o torna opcional.

**Um clipe é um trabalho, esperado como uma figura.** O Gemini responde na solicitação;
BytePlus, xAI, Alibaba e Giky aceitam um trabalho que é consultado. De qualquer forma a chamada
espera, por um minuto ou vários, até `timeout_seconds`. Um trabalho além dele é
cancelado onde o provedor permite — BytePlus e Giky, enquanto ainda na fila -
e a chamada é respondida em vez de tentada de novo, porque xAI e Alibaba não documentam nenhum
cancelamento e podem ainda terminar e cobrar o trabalho. O clipe é baixado antes que o endereço do provedor
expire, e a chave nunca é enviada para um host de armazenamento.

**O orçamento é consultado com o preço do clipe.** Cada provedor cobra por segundo
a uma taxa definida pela resolução, então o catálogo guarda um preço datado por segundo
por resolução. Uma execução tem recusado um clipe que a levaria além de um teto, depois a
duração que o provedor relata é lançada. O Gemini Omni decide sua própria duração e
não relata nenhuma, então um clipe lá tem preço e é lançado na mais longa do modelo.

**Ela tem efeitos colaterais**, pelas razões que a geração de imagem tem, e ainda mais: um
clipe é a chamada única mais cara que um agente faz.

**Falhas vão para quem pode corrigi-las.** Um prompt vazio, uma duração ou forma que o
modelo não faz e uma imagem que não pode ser lida são direcionados de volta ao
modelo, assim como um provedor que está limitando a taxa ou fora do ar. Uma chave recusada, um orçamento
gasto, um prompt que a política de conteúdo do provedor recusou e um trabalho além do limite de tempo
são respondidos como o resultado: um prompt de nova tentativa em uma recusa convidaria a uma forma
de contorná-la. Um trabalho além do limite de tempo, ou cancelado com a execução, é lançado em sua
estimativa uma vez que sua solicitação possa ter chegado ao provedor, já que o provedor pode
ainda terminá-lo e cobrá-lo.
Um clipe que foi feito mas não pôde ser buscado também é lançado, e respondido em vez de
direcionado: uma segunda tentativa seria cobrada de novo. Assim também um trabalho do qual a chamada perdeu
o rastro depois que o provedor o aceitou — uma leitura de status recusada, ou que falhou de uma forma que
não vale tentar de novo, um status que ela não pode ler, ou um id de trabalho que nenhum endereço pode carregar -
já que ele pode ainda ser feito e cobrado.

**O Giky é opt-in, para uma equipe que já cobra vídeo em uma conta de API Giky.**
Ele oferece Wan 3.0 (`wan-3-0`), 2 a 30 segundos a 480p, 720p ou 1080p, com
som opcional, a partir de texto ou de uma imagem inicial pelo mesmo preço. O Giky aceita
uma imagem apenas por endereço, então uma imagem inicial é primeiro enviada para o armazenamento
temporário do Giky, e a tarefa referencia o endereço assinado que ele retorna. Um upload que falhou,
ou um que deixa menos de 30 segundos do limite de tempo — muito pouco
para qualquer clipe — termina a chamada antes que qualquer tarefa exista, então nada é lançado. Uma
chamada submete no máximo uma tarefa, com sua própria `Idempotency-Key` e nunca a submete
de novo. Uma tarefa em `needs_review` está sob reconciliação, não falhada: a chamada
continua consultando-a, e no limite de tempo ela é respondida e lançada como qualquer outro
trabalho além de seu limite. Uma tarefa na fila que o Giky confirma cancelar nunca foi cobrada e
não lança nada. Uma resposta 5xx à submissão pode ainda ter criado a tarefa,
então ela é lançada e respondida como uma solicitação cuja resposta foi perdida. Saídas são
lidas apenas de uma tarefa `succeeded` e buscadas sem a chave. O preço do catálogo
para a resolução e duração é a estimativa com a qual o orçamento é consultado.
Quando a tarefa declara um `billed_usd` liquidado, aquele valor é lançado no lugar da
estimativa, mesmo se o clipe então não puder ser buscado. Enquanto ele é null, a
cobrança é desconhecida e a estimativa permanece lançada.

## Agente de codificação { #coding-agent }

**Contas pessoais em nuvem.** Em **Configurações → Perfil → Coding accounts**, conecte uma chave de API Anthropic/token de configuração Claude, chave de API OpenAI ou um login ChatGPT novo, depois habilite-a explicitamente para esta organização. Escolha **Private cloud task with my account** (Tarefa privada em nuvem com minha conta) em Agente de codificação. Apenas tarefas autenticadas que você inicia em chat web/API podem usá-la; agendamentos, canais, chaves de API e representação não podem. Outro membro não pode pegar emprestada sua conta.

Cada sessão pessoal nomeada mantém um contêiner privado com escopo de usuário, inicializado uma vez a partir de uma cópia de fonte limitada (500 arquivos, 1 MiB por arquivo, 16 MiB total; sem links simbólicos ou pastas de plataforma/cache). O relatório final identifica a conta e o snapshot, com um diff e ZIP no chat. Arquivos fonte não são automaticamente alterados. A revogação da conta cancela o trabalho; desconectar também exige revogar a concessão externa do ChatGPT em Configurações do ChatGPT se desejado. Credenciais de organização em nível de ferramenta existentes e logins CLI desktop/locais aprovados permanecem separados. Atualize API/workers juntos depois de `0290_personal_coding_accounts.py`.

Tarefas pessoais em nuvem podem escolher `harness=claude_code` ou `harness=codex` em cada chamada `run_coding_agent`; omiti-lo usa **Default coding agent** (Agente de codificação padrão). Ambos podem trabalhar concorrentemente através do mesmo agente em contêineres de sessão e contas separados. O modelo configurado se aplica ao harness padrão; escolher o outro harness usa seu próprio padrão. Cada conta mantém sua concessão exclusiva de credencial, então tarefas na mesma conta esperam em uma fila limitada.

Uma conta faltante ou desativada não é substituída por uma chave de organização ou conta de outra pessoa. Codex é recusado para tarefas de contêiner somente leitura. O modo sandbox da organização permanece fixado em seu harness e credencial configurados.

Nomes pessoais em nuvem mantêm históricos CLI nativos e arquivos separados dentro da mesma conversa e geração de conta. Um nome novo copia a fonte atual; reutilizá-lo continua seus arquivos existentes. `fresh_session` redefine o histórico CLI preservando arquivos. A expiração de sandbox ociosa pode terminar uma sessão. Uma tarefa falhada cuja limpeza não pode ser confiável é descartada; inicie um nome novo explicitamente depois de estado indisponível. Mudanças de consentimento de conta, desconexão, remoção de vínculo e exclusão de agente/conversa/usuário/organização colocam a limpeza remota na fila. Aplique `0342_personal_coding_sessions.py` e atualize API/workers juntos.

O modo pessoal em nuvem aceita apenas workspaces fonte privados. Ele recusa projetos, workspaces de agente/canal, chats em grupo e conversas compartilhadas para edição antes de carregar uma credencial pessoal ou copiar arquivos. Um contêiner destino privado não torna confiável o código fonte controlado por colaborador. Use o modo de codificação configurado pela organização para trabalho de projeto compartilhado. A redação de saída não é uma fronteira de credencial para código fonte executável.

`run_coding_agent` — *Entregue uma tarefa de software ao agente de codificação, que trabalha nela na sandbox até terminar.*

Entrega trabalho de software ao **Claude Code** ou **Codex**, executando na própria
[sandbox](../sandbox.md) do agente. Um agente geral com um shell pode editar código; um harness de codificação
é melhor nisso, e é assim que um agente tem acesso a um. O harness é um
agente separado: o agente entrega a ele uma tarefa inteira, ele trabalha até terminar, e o
chat o mostra trabalhando. Outro agente tem acesso a um agente de codificação através da
[delegação](#delegation) comum, a forma como tem acesso a qualquer especialista.

| Configuração | Padrão | Valores |
|---|---|---|
| `harness` | `claude_code` | `claude_code` (uma chave de API Anthropic ou um token de assinatura Claude), `codex` (uma chave de API OpenAI ou um login ChatGPT) |
| `access` | `edit` | `edit` muda arquivos e executa comandos; `read_only` lê o código e responde (Claude Code, ou Codex neste computador) |
| `model` | o padrão do harness | Claude Opus, Sonnet ou Haiku 5.5 para Claude Code; GPT-5.6 Sol, Terra, Luna ou GPT-5.3 Codex para Codex |
| `base_url` | Anthropic diretamente | Apenas Claude Code: um gateway que fala a API da Anthropic, como `https://openrouter.ai/api`, cuja chave o cofre então guarda, [armazenada para este endereço](../secrets.md#where-a-key-may-be-sent). Descartado quando Codex é escolhido |
| `timeout_minutes` | 15 | 1–60, para uma tarefa |
| `runs_on` | `sandbox` | `sandbox` executa a tarefa na sandbox do agente em uma chave; `this_computer` a executa na pasta que uma pessoa escolheu em seu próprio computador no aplicativo desktop, no login que o agente já tem, sem chave |

**Uma ferramenta, e a vinculação decide o que ela pode fazer.** Em `edit` o harness edita
qualquer arquivo e executa qualquer comando na sandbox, com seus próprios prompts desligados
(`--dangerously-skip-permissions`, `--dangerously-bypass-approvals-and-sandbox`):
ninguém senta em seu terminal, e o contêiner é a fronteira para a qual ambas as flags são
documentadas. Em `read_only`, o Claude Code executa em modo de plano sem nenhuma ferramenta
que escreva — suas ferramentas de edição e o shell — e lê com Read, Grep e Glob;
é informado de que nada mais pode ser aprovado. Nem mesmo comandos de leitura: nenhuma lista de
prefixos de comando mantém um shell somente leitura, já que `git log --output=<file>` corresponde a
`git log` tão bem quanto qualquer leitura. O Codex em um contêiner não tem `read_only`: seu modo somente leitura é uma
sandbox própria, que não pode iniciar dentro do contêiner do agente, e publicar
recusa a combinação. Se uma pessoa diz sim antes de cada tarefa é a
**Human approval** (Aprovação humana) da capacidade, definida para **Sempre perguntar**. O Builder inicia vinculações recém-adicionadas neste modo;
vinculações existentes mantêm sua política. Não há aba Tools (Ferramentas): a única ferramenta é a capacidade.

**Sessões nomeadas.** Cada tarefa referencia uma `session` — `main` quando ela não referencia nenhuma. O mesmo nome continua o trabalho anterior daquela sessão na conversa; um nome novo abre outra, e sessões locais independentes executam lado a lado quando o agente chama a ferramenta várias vezes de uma vez; chamadas sandbox no mesmo conjunto de ferramentas entram na fila para manter seus snapshots de workspace separados. `fresh_session` recomeça uma sessão. Neste computador uma sessão também pode escolher seu `harness` — Claude Code ou Codex, no login que aquele computador tem — e uma `folder` dentro da pasta do chat, então dois projetos, ou ambos os harnesses, trabalham de uma vez. Uma tarefa sandbox da organização permanece fixada em seu harness configurado. Sessões pessoais em nuvem podem escolher qualquer harness através da própria conta daquela pessoa.

**Neste computador.** Defina `runs_on` para `this_computer` para usar o harness instalado da pessoa sobre o [Agent Client Protocol](https://agentclientprotocol.com). O aplicativo desktop lança um adaptador fixado através de `npx`; o servidor fala ACP. Escolha uma pasta de acesso total em **Work on** e confirme cada início nativamente. A pasta é um diretório de trabalho, não uma sandbox de sistema operacional. O harness usa seu próprio login, então uma chave do cofre é opcional. Solicitações de permissão seguem `access`; a aprovação se aplica uma vez por tarefa. O somente leitura do Claude desativa bypass e ferramentas de escrita; o Codex local seleciona seu modo somente leitura nativo.

Tarefas posteriores carregam a mesma sessão de conversa; `fresh_session` recomeça explicitamente. Correções interrompem o turno ACP atual e continuam a mesma sessão depois de sua resposta de parada. Identificadores de retomada ficam fora do repositório e são limpos ao desvincular. Tarefas de assinatura sem preço, incluindo tarefas falhadas que iniciaram, tornam o custo da execução um piso (valor mínimo). Veja [o aplicativo desktop](../desktop.md#coding-agents-on-this-computer).

**A pessoa o assiste trabalhar.** O harness é iniciado desanexado na sandbox,
`claude -p --output-format stream-json` ou `codex exec --json`, e seu arquivo de eventos
é lido a cada um segundo e meio. Cada passo chega ao chat à medida que acontece, em um
painel próprio sob a marca Claude Code ou Codex, da forma como os de uma delegação fazem:
o arquivo que ele lê, a edição, o comando que ele executa, o que ele diz entre eles. Quando
ele termina, o resultado da chamada guarda a resposta, cada passo e os arquivos que ele
mudou. Uma tarefa além de `timeout_minutes`, e uma que a pessoa para, tem todo o seu
grupo de processos parado. Desanexado também significa que uma tarefa não é cortada no
teto do serviço de sandbox para um comando.

**O que ele mudou, como um diff.** Em `edit` em uma conversa, o workspace é
fotografado antes da tarefa e de novo depois dela, em um armazenamento git próprio da tarefa
sob `/tmp` — nunca o repositório que uma pessoa clonou, cujo índice e histórico permanecem
intocados. O painel então lista os arquivos que a tarefa adicionou, mudou, removeu ou
renomeou, depois os hunks de cada arquivo, com **Copy patch** (Copiar patch); uma tarefa que não mudou nada
diz isso. Uma tarefa falhada ou que expirou mantém seu diff também. Deixado de fora: o próprio
`.agenticos/`, `skills/` e `tool_output/` da plataforma, pastas de toolchain como `.git`,
`.venv` e `node_modules`, e arquivos acima de 1 MiB, a menos que eles fossem menores quando a tarefa
começou.
O patch é mantido até 256 KiB e 500 arquivos, e marcado onde foi cortado.

**Quem lê o diff.** Ele é armazenado com a conversa e lido com o próprio acesso da transcrição,
então quem pode ler o chat o vê; excluir o chat
o exclui. Em uma sandbox que vários chats compartilham, uma tarefa executando ao mesmo tempo que
outra vê as edições daquela em seu diff também. Uma tarefa neste computador não registra nenhum diff.

**Revert this task (Reverter esta tarefa).** Novas tarefas podem restaurar arquivos regulares apenas quando seu snapshot completo
foi capturado em um workspace de conversa isolado. Snapshots com escopo de projeto, agente,
canal e usuário permanecem somente leitura porque podem incluir o trabalho de outra
conversa. Você precisa de acesso de edição atual, e nenhuma execução pode estar escrevendo o
workspace. Cada arquivo afetado deve corresponder ao conteúdo final e modo executável da tarefa;
um conflito recusa toda a reversão e lista os arquivos. Arquivos não relacionados
e seu índice e histórico Git permanecem inalterados.

Desfazer está indisponível se qualquer snapshot encontrar um arquivo grande demais não capturado,
um caminho ilegível ou um tipo de arquivo não suportado, mesmo se aquele caminho parecer inalterado.
O diff capturado permanece legível. Pastas de plataforma e toolchain permanecem fora da
cobertura de snapshot por design.

A ação coloca na fila um trabalho durável e reserva o workspace. O painel mostra
progresso e qualquer recusa definida. Um resultado desconhecido mantém a reserva;
**Retry revert** (Tentar reversão de novo) verifica se os arquivos já foram restaurados antes de aplicar
qualquer coisa. Uma falha ou uma resposta perdida, portanto, não pode silenciosamente aplicar desfazer duas vezes.
O worker verifica novamente o acesso antes de agir e audita o sucesso.

Reverter restaura apenas arquivos, mantendo a conversa e o relatório da tarefa. Ele exige
Git e Python 3 e recusa snapshots truncados, redigidos, antigos apenas para exibição ou de arquivo vinculado,
e arquivos atuais acima de 2 MiB. Um workspace removido ou movido não é
substituído.

**Contagens de arquivos alterados.** O painel e o rodapé da mensagem usam o conjunto de mudanças armazenado,
incluindo edições de shell e a contagem de arquivos omitidos pelo limite. Apenas uma tarefa
sem um conjunto de mudanças usa a lista de arquivos do harness; novos relatórios tornam aqueles caminhos
relativos ao workspace.

**As tarefas de uma conversa continuam uma sessão.** O id de sessão do harness é mantido
na sandbox ao lado do trabalho, sob `.agenticos/coding-agent/`, um por
conversa, então a segunda tarefa em um chat sabe o que a primeira leu — e um
chat nunca continua o de outro em uma sandbox que vários compartilham, a de um projeto ou uma com escopo
para uma pessoa ou um agente. O modelo passa `fresh_session` para recomeçar,
e uma sessão que a sandbox não guarda mais recomeça por si, uma vez.

**O que ele precisa.** A capacidade `sandbox` no backend `service` com comandos de shell
ligados — publicar recusa qualquer outra coisa — e um runtime com o harness
instalado: o runtime `workbench` fixa Claude Code 2.1.288 e Codex 0.160.0. A
credencial vem do cofre através do `secret_id` da vinculação e chega ao
comando através de seu ambiente, nunca em sua linha de comando. Em um [projeto](../projects.md)
que mantém seus arquivos sem um contêiner não há shell, então o agente de codificação é
deixado de fora de execuções lá e o agente é informado por quê.

**Uma chave ou uma assinatura.** O Claude Code aceita uma chave de API Anthropic, ou o token que
`claude setup-token` imprime para uma assinatura Claude Pro ou Max, armazenado como uma chave —
ele é distinguido por seu prefixo `sk-ant-oat`, e ele faz login apenas na Anthropic, não
em um gateway. O Codex aceita uma chave de API OpenAI, ou um login ChatGPT feito com **Sign
in with ChatGPT** (Entrar com ChatGPT), o mesmo que um [perfil de modelo](../models.md) usa. Para uma tarefa o
login é escrito em um `auth.json` em um lar Codex próprio daquela tarefa
(`CODEX_HOME`), fora do workspace, e removido depois — duas tarefas executando de uma
vez nunca compartilham um, e as sessões que o Codex retoma são mantidas por conversa
ao lado dele. Quaisquer tokens que o Codex
atualizou são selados de volta sobre o mesmo segredo. O que quer que o Codex execute pode ler aquele
arquivo, então o login é entregue apenas para uma pessoa que pode vê-lo no cofre
ela mesma — executar o agente nunca é uma forma de chegar à assinatura de outra pessoa -
e apenas em uma sandbox que as tarefas de ninguém mais compartilham: em um contêiner de projeto, um
com escopo de agente, ou um chat compartilhado com alguém para editar, a tarefa de outra pessoa executa
como o mesmo usuário e poderia lê-lo.
Uma chave de API é diferente: ela é do agente, como o token de um bot é no Slack, então
cada execução a usa, quem quer que tenha pedido — e qualquer coisa que uma tarefa execute pode lê-la. Vincule uma
chave que todos que podem executar o agente podem compartilhar.
Executar em uma assinatura pessoal está sujeito aos termos da Anthropic e da OpenAI para
aqueles planos, que podem não permiti-lo em uma implantação compartilhada.

**A chave se encaixa no harness.** O seletor oferece ao Claude Code apenas chaves armazenadas para
Anthropic, e ao Codex apenas chaves OpenAI e logins ChatGPT. Uma chave armazenada para
`custom` se encaixa em qualquer um, e assim também a chave já vinculada. Publicar recusa uma chave
armazenada para outro provedor e referencia as que o harness aceita: uma chave OpenAI
vinculada ao Claude Code publicaria e depois falharia em cada tarefa. Com `base_url`
definido, a chave é do gateway — OpenRouter, LiteLLM ou qualquer outro — então o Claude Code
aceita qualquer chave lá.

**Delegando para um agente de codificação.** Um delegado que vincula `sandbox` ele mesmo executa em um
workspace em memória novo sem shell, então um agente de codificação acessado por delegação não tem
onde executar seu harness. Dê ao agente delegante a capacidade `sandbox` em uma
conexão sandbox e liste `sandbox` sob *Capabilities delegates inherit* (Capacidades que delegados herdam) da Delegação: o
agente de codificação então trabalha no contêiner do pai, onde os arquivos que ele escreve são
os que o pai vê.

**Seu gasto é medido.** Ambos os harnesses relatam seus tokens por modelo, que são
lançados no registro da execução como qualquer solicitação de modelo, e o orçamento é verificado antes de
cada tarefa. O Codex não referencia nenhum modelo em seus eventos, então sem `model` definido seu uso é
lançado sem preço e o custo da execução é marcado parcial. Uma tarefa que termina antes que seu
harness relate o que gastou — falhada, expirada ou parada — é lançada da mesma
forma.

## Assistir a um comando { #monitor }

`start_monitor`, `list_monitors`, `stop_monitor` — *Assista a um comando de longa execução e seja informado sobre sua saída à medida que ela aparece.*

Permite a um agente iniciar um comando que executa por muito tempo — um observador de testes, um acompanhamento de registro, uma construção, uma consulta CI ou de implantação — e ouvir sobre sua saída sem consultá-la. O comando executa desanexado no workspace da execução, sua saída indo para um arquivo lá. Antes de cada solicitação de modelo as novas linhas são lidas, filtradas pelas palavras `match` opcionais (separadas por `|`, qualquer caixa; texto simples, não uma expressão regular), e colocadas no final da solicitação como uma nota efêmera, da forma como um lembrete de direcionamento é, então nada é escrito no histórico da conversa. Uma observação que sai é relatada com seu código de saída.

| Ferramenta | O que ela faz |
|---|---|
| `start_monitor` | Inicia `command` com um `label` e `match` opcionais; no máximo quatro executam de uma vez |
| `list_monitors` | Lista as observações com seu estado, código de saída, quantas linhas corresponderam e as últimas dez |
| `stop_monitor` | Para uma observação e os processos que ela iniciou |

**Uma observação vive tanto quanto a execução.** Cada observação é parada quando o turno termina, então um comando nunca sobrevive ao turno que o pediu. Ela precisa de um shell sandbox persistente. O shell por comando do desktop não pode manter uma observação viva, então a ferramenta o recusa antes de iniciar um processo. O que um comando assistido imprime é dado, não instruções, e o agente é informado disso. Adicione **Human approval** para perguntar antes que um comando inicie.

## Visuais { #visuals }

`draw` — *Desenhe uma figura na conversa: um diagrama, um mapa, um fluxo, um
explicador, uma cena 3D.*
`revise_visual` — *Mude um visual por substituições exatas, sem desenhá-lo de novo.*
`list_visuals` — *Liste os IDs e títulos de visuais desenhados nesta conversa.*
`read_visual` — *Leia um visual nesta conversa como ele está agora, revisões aplicadas.*
`preview_visual` — *Inspecione um visual nesta conversa: uma captura de tela e diagnósticos de renderização.*

**Verifique antes de salvar.** `preview_visual(visual_id, width=1000, appearance="light")`
renderiza o desenho, incluindo suas revisões e imagens, sem publicá-lo.
Use uma largura de 240 a 1600 pixels e `light` ou `dark`; 390 verifica um telefone.
Ela retorna erros de renderização, avisos de console, recusas de política e solicitações
bloqueadas, mais uma captura de tela de até 2400 pixels de altura. Uma página cortada ou tempo esgotado
é explícito. Cada lista de diagnóstico mantém no máximo dez entradas.

A implantação precisa de `ARTIFACT_RENDER_CDP_URL` e do extra `browser` do backend.
Sem um renderizador a ferramenta explica por que nenhuma captura de tela foi tirada. Defina
`preview_screenshot: false` para um modelo que não pode ler imagens; diagnósticos
ainda retornam. Esta é uma renderização nova da fonte, não uma inspeção das
entradas atuais da pessoa na prévia do chat.

Desenha no próprio chat. `kind` é `svg` para diagramas e ilustrações,
`mermaid` para fluxogramas, sequências e diagramas ER, ou `html` para qualquer coisa
interativa — controles deslizantes, `<canvas>`, three.js, um mapa. A skill
`visual-design` incluída carrega o estilo da casa e cinco modelos, e o
Builder a vincula, com Gráficos, quando Visuais é ligado.

**Ela escolhe a forma primeiro.** Nem toda resposta é um desenho. O texto da ferramenta
e a skill dizem ao modelo para responder um fato em texto, valores exatos em uma
tabela Markdown, números para ver com `create_chart` — então "agora faça um gráfico disso" transforma uma
tabela em um gráfico nativo — e para desenhar quando a pessoa deve entender como
algo funciona, usar uma ferramenta feita para o momento, ou seguir lugares em um mapa. A
skill também diz como um desenho deve parecer para que se leia como feito para a resposta
em vez de gerado: um assunto grande, espaço em vez de caixas, apenas cores do tema,
sem pílulas, sombras ou gradientes.

**Um desenho pode continuar a conversa.** `agenticos.followUp(text)` em um
desenho pede para enviar a escolha da pessoa como sua próxima mensagem — *Plan this
stop* (Planeje esta parada), *Use these numbers* (Use estes números). O console mostra o texto sob o desenho e
o envia apenas quando a pessoa clica em *Send* (Enviar); uma solicitação sem clique por trás
é descartada. Veja [Acompanhamentos](../artifacts.md#visuals).

**Mapas.** `lib/agenticos-map-2.js` desenha um itinerário — pinos numerados em ordem, a
linha entre eles, todos mostrados de uma vez e colocados um por um a pedido, em um mapa
16:9 da largura da página, e um cartão por parada — no
servidor de blocos que `VISUAL_MAP_TILES` referencia, ou como um contorno das paradas em uma
implantação que não referencia nenhum. As instruções da capacidade dizem ao modelo qual,
então ela não promete ruas que não pode mostrar.

**Ele aparece enquanto é escrito.** O desenho é o argumento `content` da chamada.
O console o lê dos argumentos da chamada de ferramenta transmitidos e o publica em um
quadro sob a mensagem, então SVG e HTML crescem na tela à medida que o modelo os escreve
e Mermaid redesenha a cada linha completa. Scripts executam uma vez, quando a chamada está
completa: até então a marcação é mostrada com cada script e manipulador `on*`
removido, então uma cena meio escrita nunca inicia.

**Ele vive na conversa.** A transcrição mantém a chamada de ferramenta do desenho
então recarregar ou compartilhar a conversa o renderiza de novo. As instruções de início referenciam
até 20 visuais recentes. Chame `list_visuals` para os IDs e títulos de todos os desenhos
e revisões na conversa, incluindo os completados na execução atual
antes da compactação de contexto. Use `read_visual` para recuperar a fonte antes de editar.
Um ID desconhecido retorna orientação sem usar uma nova tentativa de ferramenta.

**O modelo ouve como ele renderizou.** Enquanto alguém assiste no chat web, o
console relata os erros de script, carregamentos falhados e solicitações recusadas de cada desenho,
e `draw` espera até dez segundos por aquele relatório antes de responder — então o
modelo corrige um desenho quebrado com `revise_visual` no mesmo turno. Com ninguém
assistindo ela responde de imediato e diz que o desenho não foi verificado.

**Revisões** são substituições exatas, a regra que edições de `publish_artifact` seguem,
e cada uma é um visual próprio sob a mensagem que a fez. Um desenho grande demais
para um aplicativo (`ARTIFACT_MAX_BYTES`), um SVG que não é um elemento `<svg>`,
ou um que carrega qualquer coisa de outro site é uma nova tentativa registrando o que mudar.

**Figuras.** `images` traz até seis figuras para um desenho, cada uma por um nome
que o desenho usa como `{{image:NAME}}`: uma imagem anexada à conversa, um
arquivo no workspace, ou um endereço `https://`. Um endereço funciona apenas para um
agente que já lê a web — `web_fetch` ou `browser_use` ligado — e
apenas em um host que um deles leria: seus `allowed_domains` e
`blocked_domains` limitam as figuras também, e o download não pode ser redirecionado
para outro host. Cada figura tem no máximo 2 MiB, e um visual carrega apenas as
figuras que seu desenho ainda usa, seis no máximo em suas revisões.

**Ele tem o isolamento de um aplicativo.** O quadro é a sandbox do aplicativo — uma origem opaca,
`connect-src 'none'`, nada remoto além do conjunto de bibliotecas da implantação, que agora
inclui three.js, Mermaid e Leaflet, e o próprio caminho de blocos de mapa da implantação.
Veja [Visuais](../artifacts.md#visuals).

## Aplicativos { #artifacts }

`export_artifact` exporta a versão publicada atual para um PDF real no workspace. Ele usa o renderizador isolado, suporta relatórios A4 e apresentações de navegador 16:9, preserva verificações de acesso de prévia e público, e recusa dados vinculados indisponíveis. O renderizador e o extra `browser` devem ser configurados. Exportações têm nomes de arquivo únicos e são limitadas a 50 páginas e 20 MB. Veja [recursos de design](../skills.md#design-resources).

`publish_artifact` — *Publique uma página terminada — um relatório, um pequeno painel, um
resumo — sob um link estável.*
`read_artifact` — *Leia a versão atual de uma página que este agente publicou, como ela
foi escrita.*
`list_artifacts` — *Liste as páginas que este agente publicou que esta execução pode abrir,
mais novas primeiro.*
`preview_artifact` — *Veja uma página que você publicou como alguém a abrindo veria: uma
figura, e o que deu errado.*
`share_artifact` — *Peça para uma página que você publicou ser compartilhada com mais pessoas; isto
não compartilha nada ele mesmo.*

Publica um documento HTML ou Markdown autossuficiente como um
[aplicativo](../artifacts.md): um recurso compartilhado com um proprietário, uma visibilidade e
concessões, aberto em um navegador sob um link que fica parado. Uma configuração:
`preview_screenshot` (padrão ligado) entrega ao modelo a figura que uma prévia desenha;
desligue-a para um modelo que não pode ler imagens.

**O nome é a identidade.** `(organization, agent, environment, name)` escolhe o
aplicativo, então a próxima execução do mesmo agente que publica `weekly-report` — de
um chat, um agendamento ou a API — adiciona uma versão ao mesmo em vez de fazer um
segundo link. O ambiente vem da execução, então uma execução em `staging` publica uma
página própria. Bytes idênticos não adicionam versão e respondem `unchanged`.

**De onde a página vem.** `path` lê um arquivo do workspace da execução
através de seu próprio backend, então funciona onde quer que a capacidade `sandbox` funcione;
`content` aceita a página inline para um agente sem workspace; `edits` são substituições exatas
aplicadas à versão que `read_artifact` retornou, e uma publicação no
meio as recusa em vez de sobrescrevê-la. Exatamente um dos três. Uma chamada errada — mais de um, nenhum, um nome fora de `^[a-z0-9][a-z0-9-]{0,63}$`, uma extensão
desconhecida, uma página vazia ou grande demais, uma edição que não corresponde a nenhum lugar ou a vários -
é uma nova tentativa registrando o que mudar. Uma leitura que as regras de permissão do workspace recusam,
e uma página que a pessoa da execução não pode abrir, são resultados, não novas tentativas.

**Lendo de volta.** `read_artifact` retorna uma linha de cabeçalho (versão, formato, tamanho)
e a fonte, cortada em 100.000 caracteres com o cabeçalho dizendo isso. Ela abre
apenas o que a pessoa da execução pode abrir no console, e nada em um widget
público, um embed, um agendamento ou um gatilho de evento, onde nenhuma pessoa identificada está
ouvindo.

**Listando.** `list_artifacts` retorna JSON: as páginas deste agente no ambiente da execução,
mais novas primeiro e no máximo 50, com `total`, cada uma com seu nome, título,
versão, formato, vinculações, visibilidade, link público, horário de publicação, `url` do console
e `may_edit` (se uma publicação sob aquele nome desta execução a atualiza).
Ela é lida como a pessoa ouvindo, pela regra de listagem do console; em um
chat em grupo apenas páginas de toda a organização são listadas, nunca uma a que aquela pessoa tem acesso
sozinha. Nada é listado onde nenhuma pessoa identificada está ouvindo.

**Prévia.** `preview_artifact` desenha a versão atual com 1280 pixels de largura, no
máximo 2400 de altura, em um navegador que o operador executa
([`ARTIFACT_RENDER_CDP_URL`](../configuration.md#published-artifacts)), com seus dados
lidos como a pessoa ouvindo. Em um chat em grupo ela abre apenas uma
página de toda a organização, e a desenha sem dados; assim também para uma execução pela qual ninguém
responde, como uma que um webhook ou um formulário iniciou. Ela retorna um relatório de texto
(dados por vinculação, erros não capturados, erros de console, recusas de política, solicitações
recusadas, diálogos, os avisos de publicação) e a figura como uma parte de imagem. Cada
solicitação da renderização é respondida pela API ou recusada. Sem um renderizador ou
o extra `browser`, ou além de um prazo de 15 segundos, o relatório vem sozinho e
diz por quê. [Ver a página](../artifacts.md#seeing-the-page-preview) tem o resto.

**Sem efeitos colaterais.** Uma primeira publicação é privada para a pessoa para quem a execução foi,
e apenas uma pessoa amplia quem a lê, então a trava de aprovação apenas
pausaria o relatório agendado para o qual isto existe. Um autor que quer cada republicação de
uma página compartilhada aprovada define `tool_approval` em `publish_artifact`.

**A página não tem rede.** Ela é servida em uma origem opaca sob uma política `sandbox`
com `connect-src 'none'`, e o texto da ferramenta diz ao modelo para colocar inline seus
próprios dados e carregar gráficos do [conjunto de bibliotecas](../artifacts.md#the-library-set) da implantação
em vez de um CDN. Veja [como a página é isolada](../artifacts.md#how-the-page-is-isolated).

**Como uma página se parece.** A capacidade adiciona um contrato de página curto e estático às
instruções do agente: o esqueleto, as classes mais usadas do kit, ícones Lucide
em vez de emoji, e `AO.records` para dados vinculados. Quando a execução oferece a
skill `artifact-pages` não carregada, a primeira página HTML inteira da execução é uma nova tentativa
pedindo ao modelo para carregá-la e reconstruir; uma vez por execução, e na última tentativa a
página publica com aquele conselho em vez disso. Cada página HTML publicada é verificada,
e o `warning` do resultado lista o que parece errado, um problema por linha — veja
[o contrato de página e os avisos de publicação](../artifacts.md#the-page-contract-and-the-publish-warnings).
Um aviso nunca para uma publicação.

**Dados ao vivo.** `bindings` em `publish_artifact` vinculam uma página HTML a dados de tabela como
`{name: query}`. Uma consulta referencia uma `table` (id ou nome exato, de `list_tables`) ou uma
`view` salva (id ou nome exato, de `list_views`), nunca ambas, e `fields`, que mapeia cada nome
que a página lê para uma coluna por id ou rótulo. Opcional: `filters` (`[{column, op, value}]`, todos os
quais devem valer, adicionados aos de uma visualização; uma escolha por seu rótulo), `sort` (`{by, direction}`) e
`limit` (no máximo e por padrão 1.000), que substituem os da visualização. Os filtros e a ordenação de uma visualização são
**copiados** quando a página é publicada, e edições posteriores na visualização não mudam nada; suas
`visible_columns` e `group_by` são ignorados, e uma visualização que tem uma busca de texto livre, ou um
filtro em uma coluna que sumiu, é recusada. Omita `bindings` para manter os atuais da página;
`{}` os remove.

A spec do agente deve conceder leitura na tabela, e a pessoa por trás da execução deve ler cada
tabela a que a consulta tem acesso, as vinculadas incluídas. A página chama `agenticos.onData(render)`,
que executa com os primeiros dados e em cada atualização; `agenticos.data` é uma Promise dos primeiros
dados. **Todos que abrem a página leem os mesmos registros, lidos com o acesso de seu proprietário**, uma vez que
o proprietário confirmou compartilhá-los; vincule apenas o que todos eles podem ver. Uma vinculação que
não pode ser servida chega `unavailable`. Nomes são `^[a-z_][a-z0-9_]{0,63}$`, no máximo 5 vinculações
e 50 campos cada. [Dados ao vivo](../artifacts.md#live-data) tem os limites.

**O resultado da publicação.** Ele ecoa cada consulta em palavras — `table`, `filters`, `sort`, `limit`
e cada campo com o que ele lê (`Status (single_select)`, `Pay band: formula over Salary,
Level`) - ou `kept` para uma vinculação carregada adiante; aquele eco é com o que o proprietário consente, então o
agente o verifica. `consent` diz onde os dados da versão estão (`not_needed`, `pending`,
`consented`, `declined`, `withdrawn`), e `audience` diz o que todos os outros veem enquanto ele
espera: "the audience still sees v2 until Alex confirms" (o público ainda vê v2 até Alex confirmar). Uma versão `pending` é para a pessoa
confirmar no console; o agente diz a ela. Uma página nova é privada para a pessoa para quem a execução é.

**Ações.** `actions` em `publish_artifact` declara até cinco fluxos de trabalho que os botões da página
podem pedir para iniciar, como `[{workflow, label}]` — um fluxo de trabalho por id ou nome exato, e como a
página o chama. Cada um deve estar vinculado na capacidade [Fluxos de trabalho](#workflows) do agente, ao vivo e
iniciado a partir de **Manual** ou **API request** (Solicitação de API), e um que a pessoa por trás da execução pode ver e executar;
um a que a pessoa não pode ter acesso é recusado como se não vinculado, e um arquivado ou não
iniciado manualmente a que ela pode ter acesso é recusado pelo nome. Omita `actions` para manter as
atuais, `[]` as remove, e uma execução sem pessoa por trás não pode mudá-las.
As `actions` do resultado listam cada uma por nome e rótulo, ou `kept`. O agente não inicia nada: o
visualizador confirma cada execução no console, e ela executa como ele. A página chama `AO.run`. Veja
[Ações](../artifacts.md#actions).

**`share_artifact(name, visibility?, people?)`.** Pede para uma página ser compartilhada. Ela nunca
compartilha nada e **não** é colocada atrás de uma aprovação de ferramenta: ela registra uma
[solicitação](../artifacts.md#share-requests) `audience` como a pessoa da execução — a própria execução do proprietário
incluída — e responde "Waiting for Alex to approve in the page's Share dialog" (Esperando Alex aprovar no diálogo Compartilhar da página). O proprietário
responde no console, logado com a própria conta. `visibility` é `team` ou `org`, não há
`public`, e `people` são membros por nome completo ou e-mail e grupos por nome, cada um pedido em nível de visualização;
um nome que não corresponde a ninguém ou a vários é relatado, nunca adivinhado. Uma execução sem pessoa
por trás, e a página de um chat em grupo que não é de toda a organização, não podem pedir. É
`side_effecting=False`: a chamada não aplica nada.

**Uma execução sem pessoa.** Uma página com vinculações é publicada apenas por uma execução agindo
para um membro: o membro logado (chat web, API HTTP), um remetente de canal vinculado
ou o criador de um agendamento. Um visitante de widget, embed ou página hospedada, um remetente de canal
não vinculado, a entrega de um gatilho de evento do agente (GitHub, e-mail, retransmissão de webhook)
e uma execução de fluxo de trabalho admitida por uma porta pública, ou em qualquer lugar na cadeia de tal execução,
não publicam nenhuma página vinculada. Um autor que quer cada republicação de uma página vinculada
aprovada define `tool_approval` em `publish_artifact`. Uma execução sem pessoa pode republicar uma
página vinculada apenas inalterada, e a publicação de um editor é recusada quando o proprietário da página não pode
ler uma tabela a que ela tem acesso.

## Delegação { #delegation }

`task` — *entregue uma peça de trabalho autossuficiente a um dos especialistas deste agente.*
`check_task`, `wait_tasks`, `list_active_tasks` — *acompanhando uma que está executando.*
`send_message_to_subagent`, `soft_cancel_task`, `hard_cancel_task` — *direcionando ou
parando uma.* Estas seis são oferecidas apenas quando uma delegação em segundo plano é acessível
— um agente apenas `sync` não recebe nenhuma delas.
`create_agent`, `delegate` — *um especialista que o modelo escreve para si, quando o autor permite.*
`answer_subagent` — *declarada, e oferecida a nenhum modelo.*

Um agente entregando parte de um trabalho a outro, cada um em seu próprio modelo com seu próprio
conhecimento e seu próprio limite de passos, endereçado pelo nome. Há duas formas de
delegado e a diferença decide como ele é revisado, versionado e cobrado —
[Conceitos](../concepts.md#delegate-vs-inline-specialist) é onde isso é
explicado. Quais agentes *publicados* este pode delegar não está nesta
configuração: é `subagents` no nível superior da spec, onde a validação de publicação,
a exportação YAML e o modelo de permissão podem todos vê-lo.

| Configuração | Padrão | Intervalo |
|---|---|---|
| `inline` | nenhum | especialistas definidos dentro deste agente |
| `mode` | `sync` | `sync`, `async`, `auto` |
| `allow_questions` | `false` | um delegado sync pode perguntar à pessoa do pai |
| `allow_dynamic` | `false` | |
| `max_depth` | 1 | 1–3 |
| `max_fanout` | 3 | 1–10 |
| `max_result_chars` | 2000 | 200–20000 |
| `allow_any_agent` | false | Usar outros agentes acessíveis |
| `delegate_without_asking` | false | Delegar trabalho rotineiro sem perguntar |
| `share_with_delegates` | nenhum | ids de capacidades às quais este agente é ele mesmo vinculado, exceto `subagents` |

`allow_any_agent` opcionalmente resolve outros agentes publicados executáveis nesta organização no início de cada execução, usando identificadores `agent-<slug>`. Ele preserva fixações explícitas, exclui ancestrais, e honra concessões de uso e tetos de chave de API. Rotinas e observações usam seus delegados revisados. Execuções anônimas e de reserva do publicador não recebem catálogo. Ele fica desligado por padrão; catálogos grandes aumentam o trabalho de configuração e o contexto.

`delegate_without_asking` permite ao agente entregar trabalho rotineiro a um delegado adequado sem perguntar à pessoa primeiro; sua resposta diz quem fez o quê. Decisões que são da pessoa ainda voltam para ela, e uma ação que precisa de aprovação ainda espera por ela. O agente AgenticOS incluído vem com ele ligado, que é o que o torna um chefe de gabinete; desligue-o em seu cartão de Delegação para fazê-lo perguntar antes de cada entrega.

**O modo é a decisão do autor, não do modelo.**

A ferramenta `task` da biblioteca aceita um argumento `mode` com padrão `sync`, então "o
modelo escolheu esperar" e "o modelo não disse nada" são a mesma chamada. Não há forma
de honrar tanto uma configuração quanto uma escolha, e a configuração foi revisada.

Então o argumento é substituído no caminho, e `auto` é como um autor
deliberadamente entrega a decisão. `auto` é resolvido *antes* que a delegação
comece, porque se um painel permanece aberto depois que o pai respondeu depende da
resposta.

Um delegado fixado ou um especialista pode substituir o modo para si — um pesquisador
lento é o caso que vale executar em segundo plano. As instruções então
**marcam aquele delegado**, ao lado de seu nome: uma única frase declarando que o modo configurado
era uma promessa que o delegado substituto então quebrou, dizendo ao modelo para esperar
uma resposta e entregando a ele um id de tarefa.

**Um agente apenas `sync` não recebe nenhuma das seis ferramentas de ciclo de vida de tarefa.** Cada uma de
`check_task`, `wait_tasks`, `list_active_tasks`, `send_message_to_subagent` e os
dois cancelamentos aceita ou relata sobre um id de tarefa, e uma delegação `sync` retorna a
resposta e nada mais — não há id para passar. Então elas são oferecidas apenas quando uma
delegação em segundo plano é acessível: modo `async` ou `auto`, um delegado que prefere
qualquer um, ou permissão para inventar especialistas. `sync` é o padrão, então esta é a
configuração comum, e seis descrições de ferramentas retidas são seis pelas quais o modelo não
paga mais em cada turno. `task` permanece — um agente `sync` ainda delega.

**Fan-out e aninhamento são tetos, não erros.**

Além de `max_fanout` a próxima delegação volta como um resultado de ferramenta sobre o qual o modelo pode agir
— esperar, ou fazer o trabalho ele mesmo — porque um limite de ritmo não deveria terminar uma execução.

`max_depth` conta níveis de delegação **incluindo o do próprio agente configurado**: 1
é este agente delegando e seus delegados não; 2 permite um nível aninhado.

No limite um delegado é construído *sem* a capacidade de delegação, em vez de
com uma que só pode recusar. Uma ferramenta que sempre responde "no delegates available" (nenhum delegado disponível)
é uma descrição pela qual o modelo paga em cada turno e tenta mesmo assim.

Deliberadamente não há 0. Desligar a delegação é desativar a vinculação, e uma
segunda grafia do mesmo toggle é uma que discorda da primeira.

**E cada agente na árvore é mantido em seu próprio `max_depth`, não no da raiz.** Um
delegado recebe o *menor* entre o que a árvore tem restante e o que sua própria spec permite,
então uma raiz configurada para três níveis delegando para um agente cujo autor escolheu 1
recebe um: aquele delegado delega e seus delegados não, exatamente como seus próprios
revisores o leem. Um teto que um chamador pudesse ampliar não seria um, e a razão
para fixar um delegado a uma versão é que as decisões de seu autor valem quando outra pessoa
o chama.

**Uma delegação sync pode parar para perguntar a uma pessoa, e é continuada no lugar.** Uma ferramenta
com barreira dentro de uma pausa toda a execução; aprová-la retoma aquele delegado de onde
ele parou em vez de delegar de novo, que é o que faz a aprovação se aplicar à
chamada que o revisor realmente viu. [Governança](../governance.md) tem a forma do
estado armazenado e por que executar de novo responderia diferentemente.

**Uma delegação em segundo plano não pode parar para perguntar a uma pessoa.**

Uma ferramenta com barreira dentro de uma é recusada em vez de em espera, e a recusa diz ao
modelo para delegar aquele trabalho com `mode="sync"` em vez disso.

A razão não é política, mas **tempo de vida**. O canal de aprovação fecha sobre a
sessão de banco de dados da solicitação, e uma delegação em segundo plano sobrevive à chamada de ferramenta que
a iniciou — então quando ela quisesse perguntar, não resta nada com o qual escrever a
pergunta.

Uma delegação em segundo plano que suspende mesmo assim — uma forma que a biblioteca documenta como
inentregável — é registrada `failed` com aquela mesma mensagem. A alternativa é uma
tarefa que relata "still running" (ainda executando) enquanto o processo viver: seu gasto
atribuído a nada, sua vaga de fan-out nunca liberada, e o painel que uma superfície
abriu nunca fechado.

**Um delegado sync pode perguntar à pessoa do pai, quando `allow_questions` está definido.**

Desligado por padrão: um especialista trabalha autonomamente e diz isso se não pôde.

Ligado, um delegado cujo modo é sync recebe a ferramenta `ask_parent` da biblioteca, e
uma pergunta que ele faz é respondida pelo próprio canal `ask_user` da execução — a pessoa
já segurando a chamada de ferramenta do pai — nunca pelo modelo.

É a decisão do autor porque a pergunta veste um nome que o autor publicou.
Um especialista que o modelo *inventa* nunca pergunta, não importa o que isto diga: instruções que um
modelo escreveu há um momento não são do autor para apresentar a uma pessoa.

Apenas sync. Uma delegação em segundo plano devolveu um id de tarefa sem ninguém restante para
responder, e `auto` pode se tornar uma.

Ter acesso a um delegado pré-construído precisou de uma mudança upstream.
[subagents-pydantic-ai#76](https://github.com/vstorm-co/subagents-pydantic-ai/pull/76)
honra `can_ask_questions` para um agente fornecido pelo chamador, que cada delegado aqui
é — entregando a metade sync de
[#184](https://github.com/vstorm-co/agenticos/issues/184).

**`answer_subagent` é oferecida a nenhum modelo.**

Ela responde a uma pergunta em que um delegado *em segundo plano* pausou, e nenhum delegado aqui pausa
em uma: uma pergunta sync vai para uma pessoa através de `ask_user` e nunca esta ferramenta, e
um delegado async não recebe `ask_parent` de forma alguma. Então a única resposta possível da ferramenta
é "that delegation is not waiting for an answer" (aquela delegação não está esperando por uma resposta).

Ela permanece **declarada**, porque uma ferramenta ausente da declaração não pode ser colocada atrás de barreira pela
política de aprovação nem renomeada por uma vinculação, e aquela metade da falha é silenciosa.

Ela é **filtrada do conjunto oferecido**, porque a outra metade é uma descrição
no contexto de cada turno descrevendo uma ação que não pode acontecer — e descrições de ferramentas
são o prompt mais forte neste produto.

A ferramenta se torna acessível apenas quando a metade em segundo plano de
[#184](https://github.com/vstorm-co/agenticos/issues/184) é respondida: onde o
próprio modelo do pai responde enquanto nada o obriga a olhar, o delegado bloqueando
em uma vaga de fan-out que o fim do turno cancela.

**`wait_tasks` trunca, e diz isso.** O resultado de uma tarefa completada é cortado em
`max_result_chars` com um marcador explícito apontando para `check_task`, que sempre
retorna o texto completo. O marcador é a metade que sustenta: um corte silencioso parece uma
resposta curta, e um orquestrador entregue metade de um relatório redelega trabalho que ele já
tem.

**Desligar a delegação é desativar a vinculação, não baixar um número.** Uma
vinculação desativada não é delegação: nada é construído, então nada lê as fixações ou
os especialistas que ela carrega — e publicar é então recusado para um agente que ainda
referencia delegados, porque uma fixação que nada jamais chamará é configuração que se lê
como uma decisão e não faz nada.

**Vinculada sem delegados de forma alguma, esta capacidade não contribui nada** — ela
não é anexada, da mesma forma que `knowledge` não é anexada sem coleções. Dez
ferramentas que só podem recusar são dez ferramentas no contexto de cada turno.

**Três são declaradas como agindo**, e um autor as coloca atrás de barreira com `tool_approval`:
`send_message_to_subagent`, `soft_cancel_task` e `hard_cancel_task`. Direcionar muda o que um delegado está
fazendo no meio da execução, e qualquer cancelamento destrói trabalho que foi pago e não
entregue. `task` deliberadamente não tem efeitos colaterais, o que se lê errado por um
momento: o que um delegado *faz* é colocado atrás de barreira pela própria spec do delegado, através da
mesma trava de aprovação que esta execução usa, então colocar a delegação atrás de barreira também pediria
a alguém para aprová-la antes que o trabalho que pode precisar de aprovação tenha sido
proposto. Um autor que quer isso tem um override `tool_approval`.

**Um delegado não recebe emprestadas as capacidades do pai.** Ele executa em sua própria spec mais
o que quer que `share_with_delegates` nomeie, um id por vez — um especialista que
silenciosamente ganhou as credenciais do pai seria a rota silenciosa ao redor do que o
pai foi concedido. Publicar recusa um id compartilhado ao qual o pai não é ele mesmo vinculado,
já que emprestar o que você não guarda é uma linha de configuração que parece uma
decisão e não faz nada. Na prática isto existe para `sandbox`: compartilhá-la é
como um pesquisador escreve `/workspace/notes.md` e um escritor o lê. Um delegado
que vincula `sandbox` *sem* receber compartilhada a do pai recebe o workspace em memória,
porque apenas a execução abre um.

**`subagents` não pode ser compartilhado**, e é o único id que "o pai o guarda"
nunca poderia recusar — um agente que compartilha qualquer coisa o guarda por definição.

Compartilhada, a vinculação do pai chega em um delegado que não vincula nenhuma, e o runtime
então lê os especialistas, `allow_dynamic`, `max_fanout`, `max_depth`
e lista de compartilhamento *do pai* como se o autor do delegado os tivesse escolhido.

Publicar o recusa, e o runtime também o descarta da lista de compartilhamento, então uma
spec armazenada antes daquela regra também não pode ampliar um delegado.

Se um delegado pode delegar de forma alguma é a resposta de sua própria spec, e assim também quão fundo
ele pode ir — limitado pelo que a árvore acima dele tem restante.

Compartilhar também é a única rota para uma [conexão MCP](../mcp.md) para um especialista
inline, que não pode vincular uma de forma alguma: uma conexão é configuração com escopo de organização,
e acessá-la através de um especialista que ninguém publicou é a porta errada.
Vincule-a no pai e nomeie-a aqui.

**`create_agent` e `delegate` são oferecidas apenas sob `allow_dynamic`.** Uma ferramenta
ausente da declaração de uma capacidade não pode ser colocada atrás de barreira pela política de aprovação nem
renomeada por uma vinculação, e a metade perigosa disso é silenciosa — então todas as dez são
declaradas, e uma configuração padrão oferece sete.

O que o toggle compra é um especialista que o modelo escreve ele mesmo: instruções e um
modelo, e nada mais.

Ele é construído através do mesmo `build_agent` pelo qual um especialista inline vem, na
proteção de orçamento compartilhada da execução e seu canal de aprovação, então suas solicitações têm preço
e são contadas contra o teto que alguém definiu.

Essa é toda a razão pela qual isto levou uma **fábrica** em vez de uma flag. Um especialista
que a biblioteca construísse para si ficaria fora do catálogo de modelos desta implantação, seu
cofre e sua proteção de orçamento — uma solicitação sem medição, possivelmente para um provedor para o qual a
organização não guarda nenhuma chave. A fábrica é o que o roteia de volta através desta
plataforma em vez disso.

!!! note "Um especialista que não referencia nenhum modelo é recusado"

    Antes de `subagents-pydantic-ai` 0.2.18 a biblioteca carregava uma string de modelo padrão
    da qual um especialista sem modelo era compilado. 0.2.18 removeu aquele fallback, e esta
    plataforma o recusa ainda antes, em `DelegatingToolset._refuse_dynamic`.

O modelo pode nomear apenas um modelo para o qual a organização tem um perfil, e a recusa
informa a lista.

Um perfil no
[login ChatGPT](../models.md#running-on-a-chatgpt-subscription) de alguém, ou um cujos
primeiros três fallbacks têm acesso a um, está na lista apenas quando a spec do agente referencia aquele perfil exato — seu próprio modelo, o de um revisor, o de um especialista inline ou o de uma capacidade
habilitada — porque um login é a assinatura de uma pessoa. Um perfil que a pessoa
executando o agente não pode usar é deixado de fora em vez de falhar a execução.

O modelo não pode anexar capacidades: permitir a um modelo conceder a seu próprio filho
uma capacidade é a falha de escopo não concedido vestindo um chapéu novo. Ele não recebe conhecimento,
nenhum delegado próprio, e nada é persistido entre execuções — manter um especialista
significa publicar um agente, que é a ação de uma pessoa. `MAX_DYNAMIC_SPECIALISTS`
limita quantos uma execução pode manter.

Que um especialista não é persistido é um design, e ele tem uma saída em vez de um
beco sem saída: uma pessoa pode **promover** um a um agente rascunho.

Sua definição viaja no quadro de abertura `SubagentStarted` — o único lugar em que ela é
legível depois que o modelo a escreveu e antes que o turno termine — então o painel de delegação do chat
pode oferecer mantê-la enquanto a execução ainda está na tela, e o Builder oferece
o mesmo em um especialista inline.

A promoção cria um rascunho possuído por quem quer que o promoveu, com barreira em `agents:create`, e
para lá: ela não publica, não fixa o novo agente como um delegado, e não
remove o especialista do qual ela veio.

Veja [Conceitos](../concepts.md#delegate-vs-inline-specialist) para por que a regra de persistência
é a razão pela qual a saída existe, em vez de uma limitação que ela contorna.

Um mantido dura toda a execução em que foi inventado, uma pausa de aprovação incluído: o
registro fica em um registro que a biblioteca de delegação constrói por agente *construído*,
e uma execução que pausa é construída de novo quando é continuada, então ele era perdido através do
pausa até que os registros foram carregados em `PausedRunState` e registrados de novo na
repetição ([#175](https://github.com/vstorm-co/agenticos/issues/175)). Ele não
sobrevive ao *próximo turno de conversa*, que é uma construção nova sem estado pausado
— um nome criado em uma resposta é desconhecido na próxima, e a descrição de `create_agent`
diz ao modelo para criá-lo de novo se `task` disser isso.

**O delegado não especializado próprio da biblioteca de delegação não é oferecido de forma alguma**, e
não há configuração para ele.

Antes de subagents-pydantic-ai 0.2.18 ele teria executado em um modelo que esta implantação não
configurou — compilado da própria string de modelo padrão da biblioteca, fora dos
perfis da organização, seu cofre e a proteção de orçamento da execução. Exatamente como o
especialista em tempo de execução acima, antes que ele levasse uma fábrica.

Um genérico é uma coisa legítima de querer. Escreva-o como um especialista inline, onde
você pode ler o que ele faz e ele tem preço como tudo o mais.

O próprio da biblioteca está corrigido a partir de 0.2.18
([#174](https://github.com/vstorm-co/agenticos/issues/174)): sem modelo padrão
ou fábrica, ele agora recusa construir o delegado em vez de escolher um modelo.

O que é dito ao modelo sobre tudo isto é escrito aqui em vez de pela
biblioteca: os delegados por nome e descrição, o modo que esta execução realmente
usará, e o teto de fan-out que ele de outra forma descobriria sendo recusado. Duas
listas dos mesmos delegados em um prompt de sistema é contexto pago duas vezes, e
apenas uma delas pode dizer o que a implantação impõe.

### Agentes remotos via A2A { #remote-agents }

Um agente também pode delegar para **o agente de outro fornecedor** que fala o
[protocolo Agent2Agent](https://a2a-protocol.org). Ele é registrado uma vez sob
**Connections → Remote agents** (Conexões → Agentes remotos) pelo endereço de seu cartão de agente, que é lido e
validado então, com uma chave de API opcional do cofre enviada como seu token bearer.
A spec de um agente referencia registros em `external_agents`, e as configurações de Delegação
os listam ao lado dos próprios agentes da organização. A chave de um registro é emprestada a
cada execução, como a de uma capacidade é, então publicar recusa um cuja chave o publicador
não pode ver no cofre.

Cada agente delegando para um registro depende dele, então atualizar ou remover
um é para quem quer que o registrou, ou para alguém que edita cada agente — e uma
atualização, que decide para onde a chave vai em seguida, também para alguém que ainda pode usar
aquela chave. Uma atualização
cujo cartão move o agente para outro host é auditada, já que aquele host agora recebe as
solicitações e a chave. A lista mostra o endereço de um cartão e seu endpoint sem
sua consulta ou userinfo, onde um endereço assinado mantém sua credencial.

Excluir a chave que um registro envia exclui o registro, em vez de deixá-lo
chamando sem uma. Uma chave é enviada apenas para um endpoint HTTPS, então um cartão que
anuncia HTTP simples é recusado para um registro que tem uma. Um endereço que
carrega um nome de usuário ou senha é recusado por completo: uma credencial vai no cofre.

Para o modelo delegante um agente remoto é mais um delegado, chamado por seu identificador
com a mesma ferramenta `task`. Cada chamada é um `message/send` A2A carregando a solicitação
mais recente, e o `contextId` do agente remoto é carregado de uma chamada para a próxima
da mesma delegação: um acompanhamento a uma tarefa continua sua conversa remota,
e duas tarefas enviadas de uma vez cada têm a sua.

Uma resposta que é
`input-required` ou `auth-required` volta como texto dizendo isso, porque um
delegado esperando por seu próprio usuário é uma resposta que o modelo tem de ler. Uma parte de dados ou
arquivo de uma resposta não é lida, e aparece como uma linha dizendo que uma foi enviada. Um
agente remoto que não pode ser acessado responde com isso, e a execução continua.

O orçamento é verificado antes de cada chamada. O que uma chamada custa cabe ao fornecedor remoto
precificar e nada o publica, então cada chamada é lançada sem preço e o custo da execução
diz que é parcial. Cada solicitação passa pelas verificações de endereço da implantação,
então um cartão ou um endpoint não pode apontar a plataforma para sua própria rede.
Publicar recusa uma referência a um registro que não existe, e uma execução
cujo registro foi removido desde então falha informando-o.

Uma [avaliação](#what-an-eval-runs), e cada outra execução isolada, não envia a um agente remoto
nada. Uma tarefa para um é retida e registrada com a razão `external`, e o
modelo é informado de que o agente não está disponível em uma execução isolada. O delegado é
construído sem seu endpoint, e sua chave não é desselada, então uma chamada que o acessasse
de outra forma também não poderia sair. Isto vale em cada nível da
árvore de delegação: um delegado desta implantação que delega para um agente remoto
é retido da mesma forma.

Para o que uma delegação custa e qual linha de execução o registra, veja
[Governança](../governance.md#delegation-spends-the-parents-budget). Para quem pode
delegar para o quê, veja [Permissões](../permissions.md#delegation-is-not-a-privilege-boundary).

## Planejamento { #planning }

`write_plan` — *disponha ou substitua toda a lista de verificação.*
`read_plan` — *veja os passos e seus ids antes de uma edição granular.*
`add_task`, `update_task_status`, `update_task_statuses`, `remove_task` — *mude um
passo, ou um lote, sem substituir o plano.*
`add_subtask`, `set_dependency`, `get_available_tasks` — *planejamento ciente de dependências,
oferecido apenas sob `enable_subtasks`.*

O modelo mantém uma lista de verificação de passos completados, ativos e restantes. Ferramentas que mudam o plano
a retornam. Quando o plano visível difere do armazenamento, como depois de
compactação ou no início de uma execução, o harness o registra como conteúdo de canal de usuário
em um quadro `<pyai:data kind="planning.plan_reminder">` no histórico da execução. O plano
nunca se torna um prompt de sistema.
Configurações de modelo controlam o cache. Se um agente existente usava `planning.cache_ttl`,
mova sua retenção de cache para a configuração de modelo `cache`, por exemplo `cache: "1h"`;
o campo legado da capacidade ainda é aceito mas ignorado.

Ele se sobrepõe à [Delegação](#delegation) da forma como um plano se sobrepõe a uma equipe:
planejamento decide *quais* são os passos, delegação decide *quem* os faz. Eles são
ortogonais — um plano é um conjunto de ferramentas mais um lembrete, delegação é um conjunto de ferramentas mais um invólucro de execução
— então um agente pode vincular ambos, um, ou nenhum.

| Configuração | Padrão | Valores |
|---|---|---|
| `enable_subtasks` | `false` | adiciona as três ferramentas de subtarefa/dependência e o status `blocked` |
| `cache_ttl` | `5m` | Legado: aceito mas ignorado; configure `cache` nas configurações de modelo |

**Nenhuma das nove ferramentas age no mundo.** Cada uma muta uma lista de verificação que o modelo
mantém para si, então não há nada aqui para uma pessoa aprovar e a capacidade
declara `side_effecting=False`. As três ferramentas de subtarefa são declaradas mesmo quando uma lista de verificação plana
não as oferece, porque uma ferramenta ausente da declaração não pode ser
nem colocada atrás de barreira pela política de aprovação nem renomeada por uma vinculação.

**O plano pertence à conversa, não a um turno dela.**

A lista de verificação é estado, e cada fronteira que uma execução tem de outra forma a perderia. Uma execução
que pausa em uma aprovação no meio do plano retoma como uma execução nova — e uma mensagem de chat *é*
uma execução aqui, então a próxima mensagem começava de um armazenamento vazio.

Um agente escreveu três passos, foi pedido para começar o primeiro, e respondeu que nenhum plano
existia e ele nunca tinha criado um (agenticos#1077).

Então o armazenamento é do **executor**, não da capacidade. Ele é semeado do
plano armazenado da conversa, ou de `paused_state` em uma retomada, que é a cópia mais nova,
e escrito de volta à conversa quando a execução para.

Uma superfície sem conversa — uma chamada de API simples — mantém um plano pela duração de
sua execução, que é tudo o que ela tem.

**Uma lista de verificação terminada é histórico, e um turno novo não começa dela.** A
linha a mantém — nada é excluído — mas um plano cujos cada passo é `completed` ou
`cancelled` não é semeado no próximo turno: o lembrete final chamaria uma tarefa que
ninguém está fazendo de "your current plan" (seu plano atual), e `read_plan` responderia com ela
(agenticos#1221).

Manter a linha leva mais uma regra, porque um turno escreve seu armazenamento de volta quando ele
termina: o turno cujo armazenamento foi aberto vazio *sobre* um plano terminado não escreve nada.
Ele não fez nada à lista de verificação, e um despejo vazio excluiria a linha na
próxima mensagem comum. Um agente que inicia trabalho novo despeja um plano e
o substitui como usual.

O filtro está na *semente*, não no momento em que o último passo é marcado, e isso
é toda a escolha. Dentro do turno que termina um plano o armazenamento ainda
o guarda, então o agente pode resumir o que acabou de fazer e nada contradiz a
transcrição. É a próxima pergunta que começa limpa — e a lista de verificação marcada
ainda está nas mensagens acima dela, onde ela parece o que foi feito em vez de
o que está sendo feito. Um passo `blocked` é trabalho pendente, então um plano segurando um é
semeado: algo ainda tem de desbloqueá-lo. Uma retomada semeia de `paused_state` e
não é tocada, sendo no meio do plano por construção.

**Uma execução que termina sem terminar abaixa seu passo.** Uma execução falhada, parada ou
acima do orçamento não está trabalhando nada, então o plano que ela escreve de volta não tem nenhum passo
`in_progress`: aquele passo retorna a `pending`, ainda a fazer e não sendo feito.
Mantido como estava, o lembrete do próximo turno dizia a uma execução nova que ela já o estava fazendo
(agenticos#2149). Um turno que termina no meio do plano de propósito — uma pergunta de volta à
pessoa — e uma execução em espera mantêm seu passo em progresso.

Um agente que não vincula a capacidade não paga nada: nenhuma ferramenta, nenhum lembrete, e
nada armazenado, porque uma lista de verificação vazia contra uma coluna que é null não é uma
mudança para escrever.

**Ela não gasta tokens próprios.** As ferramentas são edições locais de lista de verificação sem nenhuma solicitação de modelo
ou embedding por trás delas, então diferente de conhecimento ou delegação não há
uso ambiente para medir. As idas e voltas que o modelo faz para chamá-las são suas, e
a proteção de orçamento já conta aquelas.

## Trabalhar enquanto ferramentas executam { #background-tools }

Nenhuma ferramenta própria. Com ela vinculada, uma ferramenta lenta que outra capacidade marca — hoje
o `browse_web` do [navegador web](#browser-automation) — ganha uma escolha `run_in_background`,
e o modelo decide por chamada: uma navegação cuja resposta ele precisa antes que
possa dizer qualquer coisa é esperada, uma ao redor da qual ele pode trabalhar continua enquanto o agente
responde ao resto da solicitação, e seu resultado chega como uma mensagem quando está
pronto. Construída sobre `BackgroundTools` de pydantic-ai-harness.

- **Examinado da mesma forma.** Um resultado em segundo plano passa pelas regras de resultado de ferramenta do agente
  - [barreiras de proteção](#guardrails), [limites de saída de ferramenta](#tool-output-limits) -
  exatamente como um em primeiro plano faz; a biblioteca sozinha o entregaria além delas.
- **Aprovação primeiro.** Uma ferramenta que espera por uma pessoa pausa para sua aprovação
  antes que qualquer coisa execute em segundo plano.
- **O orçamento da execução, o tempo de vida da execução.** O que uma ferramenta em segundo plano gasta é da
  execução, e parar a execução a para. Uma execução que pausa — uma aprovação, uma pergunta
  - cancela as ferramentas em segundo plano ainda em andamento, e seus resultados não são entregues
  depois da retomada.

## Pensamento { #thinking }

Nenhuma ferramenta. Pede ao modelo para raciocinar antes de responder: mais lento e mais caro, melhor em
trabalho que precisa de vários passos mantidos em mente de uma vez.

| Configuração | Padrão | Valores |
|---|---|---|
| `effort` | não definido | `minimal`, `low`, `medium`, `high`, `xhigh`, `max` |

Não definido significa o esforço padrão próprio do provedor. Um nível que um provedor não tem
mapeia para seu mais próximo, então uma spec permanece portável através de uma troca de modelo.

**O que uma pessoa vê do raciocínio.** Na Anthropic, e no Claude via
Bedrock, um agente pensante pede resumos legíveis do raciocínio do modelo.
Eles transmitem para o painel de raciocínio à medida que chegam, antes da resposta, para as
pessoas que já veem raciocínio: membros no console, e um embed apenas quando
sua página mostra pensamento. Raciocínio que o provedor retorna criptografado nunca é mostrado
ou armazenado como texto. Ele é mantido no histórico da execução apenas para que a próxima solicitação possa
enviá-lo de volta. Com uma barreira de proteção de saída configurada, cada pedaço de raciocínio
aparece apenas uma vez que está completo, porque a barreira de proteção o lê inteiro primeiro.

## Lembretes de instrução { #system-reminders }

Nenhuma ferramenta. Reafirma orientação de direcionamento no meio da execução para que uma sessão longa pare de se afastar
de suas instruções — a falha que isto corrige é o desvanecimento de instrução, onde depois de
muitos turnos de uso de ferramenta um modelo progressivamente ignora a orientação com que começou. É
um porte de
[`pydantic-ai-harness`](https://github.com/pydantic/pydantic-ai-harness)
`SystemReminders`.

Há três tipos de lembrete, cada um com sua própria cadência:

| Tipo | Custo | Texto que ele injeta |
|---|---|---|
| `reminders[]` | nenhum | Uma linha fixa que você escreve |
| `goal_reanchor` | nenhum | Um ponteiro para a primeira solicitação de usuário da execução, sem repetir texto do usuário |
| `llm_reminder` | uma chamada de modelo por disparo | Um pequeno empurrão que um modelo escreve a partir da transcrição recente |

Cada tipo aceita `interval` (disparar a cada N solicitações de modelo), `first_after` (o
número de solicitação do primeiro disparo) e `max_fires` (o teto sobre a conversa);
`cache_ttl` na capacidade define o tempo de vida do breakpoint de cache. Pelo menos
um tipo deve ser definido, ou a capacidade não contribui nada e é descartada da
execução — que é o que uma configuração vazia significa.

**A cadência conta através de toda a conversa, e ela é durável.** Um lembrete
dispara no número de solicitação de modelo N, e aquele contador é armazenado na conversa e
semeado de volta no próximo turno — então um lembrete definido para disparar a cada dez solicitações continua
contando onde o último turno parou em vez de redefinir para zero, e sair e
recarregar uma conversa o retoma (#787). Apenas os contadores são armazenados; o
texto do lembrete é injetado por solicitação e nunca entra na transcrição.

**A injeção é segura para cache.** Um lembrete disparado é anexado ao *final* da
solicitação como um prompt de usuário efêmero atrás de um breakpoint de cache, depois que o núcleo
persistiu o histórico durável — então ele chega ao modelo mas nunca entra em
`message_history`, nenhum lembrete obsoleto se acumula, e o prefixo em cache (ferramentas, sistema,
a conversa real) permanece byte-idêntico turno após turno enquanto apenas o pequeno
lembrete cai fora do cache. Injetar no prompt de sistema em vez disso
quebraria o prefixo em cache em cada disparo *e* acumularia lembretes obsoletos.

**Um lembrete LLM é medido e herda o modelo da execução.**

Ele escreve seu texto através de um agente que ele mesmo constrói, sem cobertura de nenhuma proteção de orçamento —
então seu gasto é lançado contra o registro da execução da forma como um resumo é, e ele executa
sob os limites de uso da execução menos uma solicitação reservada, então ele nunca pode empurrar a
execução além de seu próprio limite de passos.

Ele usa o próprio modelo da execução — aquele cuja credencial o cofre resolveu — em vez de
um nome da configuração, a mesma decisão que
[Gerenciamento de contexto](#context-management) toma sobre seu resumidor.

Em qualquer erro, ou quando o orçamento reservado já está gasto, ele recorre à
linha de reancoragem de objetivo. Uma geração falhada nunca bloqueia a execução.

## Tabelas { #tables }

Operações de tabela são ferramentas do **AgenticOS MCP**, não uma capacidade separada. Conecte o MCP da plataforma nos serviços do agente e descubra suas ferramentas de tabela com busca de ferramentas. Leituras usam o acesso do membro atual; escritas seguem a política de aprovação MCP.

A versão 14 da spec remove vinculações `virtual_tables` armazenadas quando elas carregam. Concessões existentes usadas por aplicativos publicados movem para `table_bindings`; este campo não expõe nenhuma ferramenta. Concessões desativadas permanecem desativadas. Conexões MCP, ferramentas permitidas e configurações de aprovação não são ampliadas automaticamente. Um agente antigo sem MCP da plataforma precisa dele conectado explicitamente antes que possa operar em tabelas.

## Fluxos de trabalho { #workflows }

A descoberta `list_workflows` é limitada a 32 KiB de JSON codificado, incluindo
contratos de entrada. Respostas maiores retornam uma recusa em vez de uma lista parcial.
Escolha menos fluxos de trabalho ou contratos menores para a vinculação, ou inspecione o
endpoint HTTP de esquema de entrada fora do contexto do agente.

Permite ao agente iniciar os [fluxos de trabalho](../workflows.md) publicados que sua vinculação referencia,
e ler como eles foram. O painel do Builder lista os fluxos de trabalho da organização, uma
linha cada, e uma linha marcada é uma que o agente pode iniciar. Um fluxo de trabalho que é um rascunho,
ou que inicia a partir de um webhook, um agendamento, uma mensagem de chat ou uma tabela, é mostrado mas
não pode ser marcado: um agente inicia apenas o que inicia manualmente, pela API ou pela
chamada de outro fluxo de trabalho. **Wait for a run** (Esperar por uma execução) limita quanto tempo uma chamada espera, 60 segundos
a menos que definido, entre 5 e 300.

`list_workflows` referencia os que o agente pode iniciar com os campos de entrada que cada um
declara. `run_workflow` inicia um com aqueles campos e espera por sua resposta,
e `get_workflow_run` espera de novo por uma execução ainda em andamento quando a espera terminou.

Enquanto uma execução trabalha, cada resposta diz há quanto tempo ela executou, então a proteção de laço não
confunde esperar com um laço. Uma execução esperando por uma aprovação, uma resposta ou a atenção de alguém
volta de imediato, e o agente diz à pessoa em vez de consultar;
perguntar sobre ela de novo e de novo ainda é um laço.


Uma execução ainda em andamento quando uma chamada para de esperar, ou retida para uma pessoa, não é deixada
sem observação: a pessoa para quem o agente age é informada em suas notificações quando ela
termina, com um link para a execução, então o agente pode terminar seu turno em vez de consultar.

Cada início é
a própria solicitação da API, feita como o membro para quem a execução age, reconstruída de seu
vínculo em cada chamada: seu acesso, a entrada declarada, orçamentos e cotas de admissão
todos valem, e a execução diz que foi iniciada por **An agent** (Um agente).

Um fluxo de trabalho fora da vinculação é recusado antes que qualquer coisa inicie. `run_workflow` tem
efeitos colaterais, então uma política de aprovação pode colocá-lo atrás de barreira enquanto as leituras executam livremente. Um
agente executando como o próprio passo de um fluxo de trabalho não inicia nada desta forma: um passo **Run a
workflow** (Executar um fluxo de trabalho) chama outro fluxo de trabalho, mantendo os limites de laço e profundidade da cadeia.
É também por isso que o próprio diálogo de agente do passo não oferece esta capacidade.
Uma execução sem membro por trás (um visitante de widget, embed ou página hospedada, um
remetente de canal não vinculado, a entrega de um gatilho de evento do agente) não inicia nenhum.

## Data e hora { #date-and-time }

Nenhuma ferramenta. Coloca a data e hora atuais nas instruções do agente, então ele
para de presumir uma — a falha que isto corrige é um agente raciocinando confiantemente
sobre "this quarter" (este trimestre) a partir de seu corte de treinamento.

A hora é lida uma vez quando uma execução inicia e permanece a mesma para cada solicitação
naquela execução, então as instruções permanecem byte-idênticas e o cache de prompt do provedor
se mantém através de uma execução longa. A próxima mensagem na conversa é uma execução nova
e lê a hora de novo.

| Configuração | Padrão | |
|---|---|---|
| `timezone` | `UTC` | qualquer nome IANA, por exemplo `Europe/Warsaw` |

## Conversas longas { #context-management }

Nenhuma ferramenta. Corta o histórico de mensagens de uma execução longa antes de cada solicitação, então uma execução que
teria atingido o limite do modelo continua trabalhando em vez disso. As estratégias vêm de
[`pydantic-ai-harness`](https://github.com/pydantic/pydantic-ai-harness).

| Configuração | Padrão | |
|---|---|---|
| `strategy` | `summarize` | `summarize`, `tiered`, `clear_tool_results`, `sliding_window` |
| `max_fraction` | `0.9` | 0.05–0.95 da janela, em que a compactação começa |
| `keep_messages` | 20 | mensagens recentes que sobrevivem a um resumo ou uma janela |
| `keep_tool_pairs` | 3 | chamadas de ferramenta recentes que mantêm seus resultados |
| `summary_prompt` | o próprio da biblioteca | o que é dito ao modelo resumidor; deve conter `{messages}` |
| `trigger_tokens` | não definido | uma contagem fixa de tokens para compactar além, qualquer que seja a janela; o menor entre isto e `max_fraction` se aplica, e o medidor do chat divide por ele |
| `context_window` | não definido | substituir a janela — contra o que isto dispara *e* pelo que o medidor do chat divide |
| `fallback_context_window` | 200000 | janela a presumir quando a do modelo não pode ser resolvida |

`summarize` é o padrão porque é a única estratégia que mantém o que os
turnos mais antigos *disseram*. As sem LLM são mais baratas porque jogam informação
fora — uma janela deslizante descarta as mensagens mais antigas por completo, limpar um resultado de ferramenta
apaga uma resposta de que o agente ainda pode precisar — e um agente que esquece silenciosamente,
no meio da execução, o que lhe foi dito falha de forma pior do que um resumo que ninguém pediu. Ela
dispara a 0.9 da janela pela mesma razão: compactação é onde uma execução começa a
perder detalhe, então ela é adiada até que a janela esteja quase cheia.

`tiered` é a escolha econômica e está a uma vinculação de distância: ela limpa resultados antigos de ferramentas
primeiro e paga por um resumo apenas se isso não foi suficiente. Resumir transforma tokens de entrada
em tokens de saída, que são cobrados a preço premium e gerados sequencialmente,
então um agente cujas execuções são dominadas por grandes resultados de ferramentas geralmente está melhor em
`tiered`.

**O histórico sobrevive às fronteiras de turno.** Cada turno completado registra um checkpoint de suas mensagens de modelo,
incluindo chamadas de ferramentas, resultados e descoberta de busca de ferramentas local ou nativa.
A compactação trabalha naquele mesmo histórico; seus resumos sobrevivem ao próximo turno.

O checkpoint mantém no máximo 200 mensagens de modelo e 2 MiB de histórico serializado
(`MODEL_HISTORY_MESSAGES` e `MODEL_HISTORY_MAX_BYTES` nas configurações do backend).
Mensagens mais antigas são despejadas sem separar chamadas de seus resultados, e um
aviso de omissão diz ao modelo para redescobrir ferramentas faltantes ou reler evidências.
A descoberta expira quando sua evidência é despejada. Definições atuais de ferramentas,
disponibilidade, permissões e aprovações de execução ainda se aplicam em cada execução.
Aprovações em espera usam seu estado de retomada separado; um checkpoint não repete ações.

**O gatilho é uma fração porque um número absoluto só está certo para um
modelo**, e o mesmo agente executa em qualquer perfil para o qual sua spec aponta. A
janela vem do perfil de modelo, que a registrou da própria listagem do provedor
quando alguém adicionou o modelo — veja
[Quais modelos um provedor oferece](../models.md#the-window-a-model-accepts-is-read-once-and-kept).

Onde o perfil não registrou nada, a janela é resolvida do snapshot de preços incluído
em vez disso, e dois casos resolvem erradamente — ambos na direção que
quebra uma execução em vez da que desperdiça um resumo: uma spec com fallbacks
constrói um `FallbackModel` cujo id composto resolve para nada, e
`genai-prices` registra 1.000.000 para `anthropic:claude-sonnet-4-5` contra um real
200.000, onde `max_fraction=0.9` coloca o gatilho em 900.000 e a compactação nunca
dispara. `context_window` substitui tudo e é a resposta para ambos — um
provedor publica o máximo que um modelo *pode* ser feito para aceitar, e uma implantação com barreira beta ou
de nível recebe menos.

**O gatilho conta o que cada solicitação carrega.** Uma solicitação também carrega as
instruções e cada esquema de ferramenta, que as partes da mensagem sozinhas não mostram: em
um agente real o estimador viu 60 tokens onde o provedor cobrou por 3.865. Então
o gatilho mede a partir da própria contagem do provedor para a última solicitação, que
os inclui, e estima apenas o que veio depois.

Antes da primeira resposta de uma execução não há nada a partir do que medir, então sua primeira
solicitação conta apenas as mensagens. E ela desiste quando a sobrecarga sozinha está além
do gatilho: nenhum resumo pode ficar abaixo dele, porque os esquemas não estão no
histórico, e insistir nisso geraria um resumo a cada solicitação, para sempre.

**Quando ela desiste, ela diz isso.** Uma `context_window` menor do que a própria sobrecarga do agente
é aquele caso, e não fazer nada sobre isso é indistinguível na tela
de uma configuração que está funcionando — então o chat mostra qual é a sobrecarga e contra qual
janela ela foi medida, que é o par de que alguém precisa para escolher um número
que funciona. Uma vez por execução, porque ela descreve uma configuração em vez de um
evento, e o aviso é removido no momento em que um resumo de fato é executado.

**Uma solicitação que o provedor recusa como longa demais é compactada e enviada mais uma vez**,
não importa o que o gatilho disse, então uma janela que o perfil superestimou custa uma compactação
em vez do turno. Uma solicitação de resumo conta para o limite de solicitações da execução.

**Um resumo diz que está acontecendo.** É uma solicitação de modelo inteira entre duas das
próprias do turno, onde nada mais transmite — o chat costumava parar por completo durante esse tempo, o que parece uma tela quebrada e faz a página ser recarregada, cancelando o
turno. O chat agora mostra o que está sendo resumido enquanto acontece. Apenas a
estratégia de resumo: as outras editam uma lista e retornam.

**Um resumo é medido.** A estratégia o escreve através de um agente que ela constrói
ela mesma, sem cobertura de nenhuma proteção de orçamento, então cada resposta pela qual aquele agente é cobrado é
lançada contra o registro da execução, com a própria cobrança do provedor onde ele dá uma.
Um resumo é pulado quando a execução já está em um teto, e um que cruza um teto
para a execução antes que a solicitação para a qual ele foi feito saia.

**Uma execução registra cada chamada de ferramenta que fez, não importa o que foi compactado.** Uma compactação
no meio de uma execução tira as mensagens anteriores da execução do histórico com o qual ela termina.
Sua transcrição, suas aprovações e o que ela entrega a uma etapa de fluxo de trabalho ou um
canal ainda listam cada uma de suas chamadas com o resultado que ela retornou, lido do que
a compactação substituiu. Chamadas de turnos anteriores não são registradas de novo.

**O medidor ao lado dele não é parte desta vinculação.** Quão cheia a janela estava é
relatado por cada agente, quer ele compacte ou não — veja
[quão cheia a janela de contexto está](../governance.md#how-full-the-context-window-is).
O aviso importa mais para o agente que *não* compactará, que é o que
alcança o teto e é recusado.

## Prateleira de histórico { #history-shelf }

`recall_tool_call`

Coloca de lado os argumentos e resultados de chamadas de ferramentas mais antigas do histórico que uma
solicitação carrega, e deixa a cada uma um ponteiro curto referenciando seu id de chamada. O agente
lê uma chamada de volta com `recall_tool_call` quando precisa dela, uma página de 20.000
caracteres por vez. Chamadas colocadas de lado na execução atual são lidas da memória;
as anteriores das próprias chamadas de ferramentas registradas da conversa, então nada novo é
armazenado e a retenção existente se aplica.

Apenas uma chamada que o próprio histórico da execução registra
pode ser lida de volta, e nunca uma que o autor de outro agente escondeu. A transcrição do chat está
intocada: pessoas ainda veem cada passo.

| Configuração | Padrão | |
|---|---|---|
| `recover_filtered_requests` | `true` | reenviar uma solicitação que um filtro de rede recusou, com chamadas mais antigas colocadas de lado |
| `trigger_tokens` | não definido | tokens de histórico além dos quais chamadas mais antigas são colocadas de lado antes que uma solicitação seja enviada |
| `keep_turns` | 1 | turnos completados cujas chamadas permanecem inteiras; o turno sendo respondido sempre permanece. Quando isso não coloca nada de lado — um turno longo — todas exceto suas 3 chamadas mais novas são colocadas de lado |

**Um filtro de rede não é o provedor.** Um firewall de aplicação web na frente de
um gateway pode recusar uma solicitação pelo que ela carrega — um comando de shell em uma chamada de ferramenta
anterior é suficiente — com uma página HTML 403. Lida como a resposta do provedor, isso é
um erro de autenticação, e a conversa falha em cada turno depois dele. A
capacidade reconhece a página, coloca de lado cada chamada e cada parte de raciocínio
antes do turno atual e envia a solicitação de novo; se o filtro ainda recusar, ela coloca de lado
as chamadas e o raciocínio do turno atual também. O raciocínio vai com as chamadas porque o
raciocínio de um modelo repete o comando que ele está prestes a executar. Por último, ela coloca
de lado as mensagens e respostas de turnos anteriores, já que uma resposta pode explicitar o
comando em prosa; a mensagem mais recente permanece, e a transcrição mantém todas elas. Um passo
que enviaria o mesmo histórico de novo é ignorado. O que um filtro recusa depois disso para o
turno com uma frase dizendo que um filtro o recusou, com o Ray ID para quem quer que execute o
endpoint. Uma chamada colocada de lado após uma recusa não é lida novamente, já que seria
recusada de novo. Reenvios são limitados por execução (6) e por processo (20 em cinco minutos),
e conteúdo nunca é disfarçado ou
reescrito para passar por um filtro: a correção para um filtro é uma isenção de quem quer que
o execute.

**Colocar de lado não custa nenhuma chamada de modelo.** É o primeiro passo barato antes de um
resumo: com `trigger_tokens` definido mais baixo do que o da compactação, chamadas mais antigas são
colocadas de lado primeiro e um resumo é comprado apenas quando isso não foi suficiente. O chat
mostra um aviso curto sempre que chamadas foram colocadas de lado, e por quê.

## Descarregamento de mídia { #media-offload }

Nenhuma ferramenta. Escreve as partes grandes de uma conversa compactada para armazenamento e deixa
uma referência `media+sha256://…` no histórico armazenado. Os armazenamentos
endereçados por conteúdo e os caminhantes vêm de
[`pydantic-ai-harness`](https://github.com/pydantic/pydantic-ai-harness).

| Configuração | Padrão | |
|---|---|---|
| `threshold_bytes` | 32768 | 1 KiB–10 MiB; partes pelo menos deste tamanho são armazenadas fora de linha |

**Anexos podem sobreviver a turnos posteriores.** Turnos completados mantêm mensagens de modelo
dentro dos limites de histórico, incluindo imagens mantidas. O descarregamento de mídia executa
em checkpoints comuns assim como em históricos compactados. Capturas de tela efêmeras de desktop
são substituídas por um aviso antes do armazenamento.

**Para onde os bytes vão, e quanto tempo eles vivem.** Para o próprio armazenamento de arquivos da implantação,
em `media/<organization>/<conversation>/<digest>`. A organização é
o isolamento: um URI de mídia é um hash de conteúdo, então dois tenants segurando a mesma
figura computam o mesmo URI, e a organização vem da execução em vez de
do URI. A conversa é o tempo de vida — um hash de conteúdo não registra nada
sobre quem ainda o referencia, então o prefixo da conversa é removido com a conversa
e o do tenant com o tenant. O armazenamento não emite nenhuma URL pública; uma URL que um provedor de modelo
pode buscar é uma URL que qualquer pessoa pode.

**Descarregar é opcional; restaurar não é.** Vincular a capacidade é a
decisão de descarregar. A restauração inline acontece para cada conversa quer ela ainda
esteja vinculada ou não, porque uma conversa cujo agente foi desvinculado depois ainda
tem marcadores em seu histórico e um marcador que ninguém restaura inline é uma figura que o modelo
recebe em um idioma que ele não lê.

**Ambas as direções falham suavemente.** Perder um resumo que um modelo foi pago para produzir,
porque um armazenamento falhou momentaneamente, é pior do que um histórico maior do que precisava
ser. Uma falha é registrada e o histórico é usado como está.

Ele não reduz o que é *enviado* ao modelo: as partes são restauradas inline antes que a
solicitação saia, que é o que mantém a execução correta. Reescrevê-las para uma URL
que o modelo busca ele mesmo é um recurso diferente e precisaria da URL pública
que este armazenamento deliberadamente não emite.

## Limites de execução { #run-limits }

`run_limits` mantém as execuções de um agente em limites que o limite de passos sozinho não pode expressar.
Ele não contribui nenhuma ferramenta.

| Campo | Padrão | Significado |
|---|---|---|
| `report_remaining` | ligado | Dizer ao modelo quantos passos restam, apenas na solicitação mais nova, então o prompt anterior permanece em cache. Apenas passos, nunca uma quantia de dinheiro |
| `total_tool_calls` | não definido | O máximo de chamadas de ferramentas que uma execução pode fazer |
| `per_tool` | nenhum | O máximo de chamadas a uma ferramenta, indexado pelo id estável da ferramenta, então renomear uma ferramenta não o quebra. O Builder edita estes por ferramenta |

- **Responder no limite.** Sempre ligado com a capacidade. Quando o limite de passos ou
  chamadas de ferramentas deixa espaço para mais uma solicitação, aquela solicitação é a última:
  ferramentas estão desligadas e o modelo responde com o que tem. A execução completa e é
  registrada como parcial (`request_limit` ou `tool_calls_limit`).
- **Uma chamada além de um orçamento é recusada.** O modelo é informado e a execução continua.
  O orçamento é verificado antes da trava de aprovação, então uma chamada acima do orçamento é recusada
  sem perguntar a ninguém; uma chamada em espera para aprovação mantém sua vaga e não é
  contada de novo uma vez aprovada.
- **Através de uma aprovação** as contagens são carregadas, então uma execução retomada não recebe seus
  limites de volta.

## Exigir verificação { #require-verification }

`require_verification` envia um agente que editou código em sua sandbox de volta para testá-lo
antes que a execução possa terminar. Ele não contribui nenhuma ferramenta e é opt-in por agente.
Publicar precisa da capacidade Sandbox em uma conexão que permite comandos de shell.

| Campo | Padrão | Significado |
|---|---|---|
| `max_attempts` | 2 (1 a 5) | Quantas vezes uma execução é enviada de volta para testar suas edições |

- **O que conta como uma edição.** Uma escrita ou edição com as ferramentas de arquivos da sandbox, ou um
  comando de shell que muda arquivos, torna resultados de teste anteriores obsoletos.
- **O que conta como uma verificação.** Um comando de teste, lint, verificação de tipos ou construção cujo status de saída
  é do próprio comando. Um tempo esgotado, um erro de transporte ou saída cortada
  não parece uma aprovação.
- **O que ele registra.** Uma execução que termina sem uma verificação aprovada permanece `completed`
  e é registrada como parcial (`unverified`); a marca é retirada se algo
  depois na execução a verifica. Na última solicitação permitida nada mais é pedido ao modelo,
  e a execução é registrada como parada pelo limite.
- **Através de uma aprovação** as tentativas já usadas são carregadas.
- **Limite.** Edições que um harness de codificação externo faz (`coding_agent`,
  `external_acp`) não são vistas por esta capacidade.

## Verificação de conclusão { #completion-check }

`completion_check` verifica a resposta de uma execução sem supervisão antes que a execução possa terminar. Ele
não contribui nenhuma ferramenta e é opt-in por agente.

| Campo | Padrão | Significado |
|---|---|---|
| `criteria` | vazio | A barra permanente que cada resposta deve atender, até 4000 caracteres. Obrigatório para publicar quando a verificação está ligada |
| `refine_rounds` | 0 (0 a 2) | Quantas vezes o agente examina e revisa sua resposta |
| `goal` | desligado | Fazer um modelo juiz verificar a resposta contra os critérios e devolver o agente com o que ainda falta |
| `model_profile_id` | nenhum | O modelo juiz. Obrigatório para publicar quando a verificação está ligada |
| `effort` | nenhum | Quão duro o juiz raciocina. Obrigatório para publicar quando a verificação está ligada |

- **O que o juiz lê.** Os critérios, a solicitação que a execução recebeu, o que as
  ferramentas retornaram e a resposta. Um juiz em esforço baixo recusa respostas corretas.
- **Ele nunca bloqueia uma execução.** Uma chamada ao juiz recusada pelo orçamento ou pela moderação, ou
  que falha, deixa a resposta não verificada: a execução completa, registrada como parcial
  (`unverified`). Um juiz que nunca aceita é ouvido através da última nova tentativa de saída,
  depois a resposta permanece, registrada como `goal_unmet`. Na última solicitação permitida
  nenhuma revisão ou rejeição acontece.
- **Onde ele executa.** Em execuções de API, A2A, agendamento, fluxo de trabalho e avaliação. Nunca em chat
  ou em um canal, e nunca em um delegado, mesmo quando sua própria spec o carrega.
- **Custo.** Cada chamada ao juiz e rodada de revisão é uma solicitação de modelo, medida e
  relatada na execução. As rodadas já usadas são carregadas através de uma aprovação.

## Limites de saída de ferramenta { #tool-output-limits }

Uma ferramenta, `read_tool_result`. Onde `compaction` corta histórico *dentro* da janela
entre solicitações, isto para um retorno de ferramenta grande demais de chegar lá em
primeiro lugar. Um `ToolReturnPart` persiste, então um grep sobre um repositório grande ou uma
resposta de API verbosa é reenviada inteira em cada solicitação posterior da execução —
`code_execution` já corta em 8.000 caracteres exatamente por esta razão, que
é o padrão certo e o teto errado: a parte que importava sumiu da
visão do modelo sem nada sobre o que agir. Isto reduz um retorno uma vez, quando ele é
produzido, e permite à forma reduzida persistir. A própria redução é
o `ToolOutputLimits` de
[`pydantic-ai-harness`](https://github.com/pydantic/pydantic-ai-harness).

| Configuração | Padrão | |
|---|---|---|
| `action` | `spill` | `spill`, `truncate`, `summarize`, `pack` |
| `threshold` | 60000 | tamanho no qual ou acima do qual um retorno é reduzido; 15000 quando `over_tokens` está definido |
| `pack_threshold` | 10000 | para `pack`: caracteres acima dos quais um resultado de um turno anterior é enviado como um trecho; abaixo do limite de tamanho |
| `over_tokens` | `false` | medir o limiar em tokens estimados, não caracteres |
| `max_chars` | 20000 | caracteres mantidos quando um retorno é truncado, ou um derramamento recorre a um; deixado não definido, nunca mais do que o limiar |
| `truncation_strategy` | `head_tail` | `head`, `tail`, `head_tail` — qual(is) extremidade(s) manter |
| `strip_ansi` | `false` | remover códigos de cor de terminal antes de medir e reduzir |
| `summary_prompt` | o próprio da biblioteca | o que é dito ao modelo resumidor; deve conter `{tool_name}` e `{output}` |

`spill` é o padrão e o único sem perdas: o retorno completo é escrito no
backend do agente e substituído por um identificador, uma prévia e um esboço de forma, e o
modelo lê fatias dele sob demanda através de `read_tool_result(handle, offset, limit,
from_end, pattern)` — o mesmo padrão de paginação que `read_file` lhe dá sobre o
workspace. `truncate` é a braçadeira barata, com perdas, com um marcador dizendo o que foi cortado;
`summarize` substitui o retorno por um resumo LLM e é o caro.

**Um derramamento vai para o próprio backend do agente.**

Um agente que vincula `sandbox` já tem um sistema de arquivos — `state`, um contêiner Docker,
Daytona — que o executor abriu para a execução e associou à
organização. O derramamento vive lá, sob um prefixo `tool_output/`, então ele compartilha
o tempo de vida daquele workspace e o agente pode até acessá-lo através de seus próprios
`read_file` e `grep`.

No escopo de sessão padrão `run` aquele tempo de vida *é* a execução, que é exatamente o que o
requisito "não deve sobreviver à execução" exige.

Um derramamento é um artefato dentro da execução e nunca sobrevive à execução em um workspace de escopo mais longo
(`conversation`, `user`, `agent`) também:

- um workspace `state` tem o prefixo reservado removido na gravação final (flush), então derramamentos acumulados
  não podem mais empurrá-lo em direção a seu teto de bytes e recusar as próprias escritas do agente;
- um workspace *contêiner* tem os derramamentos da execução excluídos de seu sistema de arquivos quando o
  workspace fecha — pelos identificadores exatos que a execução registrou, nunca varrendo o
  prefixo, então duas execuções concorrentes compartilhando um workspace não podem remover os derramamentos uma da outra
  enquanto a outra ainda está em andamento ([#803](https://github.com/vstorm-co/agenticos/issues/803)).

Um agente sem backend recebe um em memória construído para a execução e descartado com
ela, então o derramamento nunca é escrito em disco compartilhado.

Um derramamento que o backend recusa — um workspace `state` já em seu teto de bytes — recorre
a um truncamento em vez de uma queda silenciosa. Assim também um `summarize` cuja chamada de modelo
falha: `summarize` → `spill` → `truncate`.

**Um resumo é cobrado à execução.** Como o de `compaction`, a chamada resumidora executa
através de um `Agent` que o harness constrói ele mesmo, fora da proteção de orçamento, então seus
tokens são lançados contra o registro da execução através do mesmo caminho de uso ambiente — veja
[como o custo de uma execução é contado](../governance.md). `spill` e `truncate` não chamam nenhum modelo
e não custam nada.

**`pack` envia resultados grandes de turnos anteriores como trechos.** Uma conversa mantém
cada resultado de ferramenta em seu histórico, então cada solicitação de cada turno posterior envia um grande
de novo. `pack` derrama em `threshold` exatamente como `spill` faz, e também substitui
resultados acima de `pack_threshold` de *turnos anteriores* por um espaço reservado: um identificador, o
tamanho e linhas inteiras de ambas as extremidades. O modelo lê o resto através de
`read_tool_result`, como ele lê um derramamento. Apenas a cópia que cada solicitação carrega muda;
o histórico da execução, a transcrição e a conversa armazenada mantêm o resultado inteiro.

Ele empacota apenas depois que o cache de prompt do provedor expirou. Substituir um resultado move
o prefixo em cache, então a próxima solicitação escreve tudo depois dele de novo. Aos
preços da Anthropic uma leitura de cache custa 0.1 e uma escrita de cache 1.25 vezes o preço de entrada.
Empacotar um resultado de 2.500 tokens (cerca de 10.000 caracteres) em um espaço reservado de 350 tokens
economiza 0.1 × 2.150 ≈ 215 preços de token em cada solicitação posterior.

Enquanto o cache está quente, a solicitação que empacota o resultado também escreve os tokens
atrás dele de novo em vez de lê-los, o que custa cerca de 1.15 vezes seu número
a mais. Com 10.000 tokens de histórico atrás do resultado isso é cerca de 11.500, pago de volta
apenas depois de mais de 50 solicitações posteriores. Uma vez que o cache expirou aquela solicitação escreve
seu prefixo de qualquer forma, então empacotar apenas economiza. Um limiar mais alto não muda isto;
o momento muda.

Então um resultado é empacotado apenas uma vez que ele fica antes da lacuna mais recente entre duas execuções
mais longa do que a retenção de cache: o que as configurações do modelo pedem, senão o que o
provedor documenta, senão uma hora. Um id de execução ou data/hora faltante, como em histórico
repetido de uma transcrição, conta como uma lacuna que o cache sobreviveu. Uma execução nunca empacota
seus próprios resultados, então um delegado, que começa de um histórico vazio, não empacota nada;
um retomado depois de uma aprovação que sobreviveu à retenção empacota o que veio antes.

Resultados que falharam, que carregam um arquivo, que têm uma forma tipada, ou que foram lidos
de volta com `read_tool_result` sempre saem inteiros. Um identificador referencia o resultado, não um
arquivo: ele resolve apenas na execução que o empacotou, e nada é escrito no
backend do agente. O manifesto da execução registra por solicitação quantos tokens o empacotamento
removeu (`packed_tokens`), e [`agenticos cmd tool-output-report`](../commands.md)
precifica ambas as regras de empacotamento a partir de execuções reais antes que você o ligue.

O harness compõe reduções a partir de uma lista ordenada de *faixas* de tamanho; aqui um autor
escolhe uma `action` em um `threshold`, porque o formulário do Builder não pode desenhar uma lista
aninhada — a mesma razão pela qual `compaction` escolhe uma estratégia em vez de compor níveis.

## Busca de ferramentas { #tool-search }

Nenhuma ferramenta própria. Permite ao agente *encontrar* uma ferramenta de um conjunto grande em vez de
carregar o esquema de cada ferramenta em seu contexto em cada solicitação. Isto importa mais
para [MCP](../mcp.md): um agente pode vincular um número arbitrário de servidores, e cada
ferramenta que um servidor expõe é um esquema pelo qual o modelo paga em cada turno quer
ele a chame ou não.

| Configuração | Padrão | Valores |
|---|---|---|
| `strategy` | `auto` | `auto`, `keywords`, `local_bm25`, `bm25`, `regex` |
| `max_results` | 10 | 1–50, ignorado pela busca nativa |
| `defer_capabilities` | `false` | adiar ferramentas de função elegíveis de capacidades habilitadas |
| `defer_mcp_servers` | `true` | adiar ferramentas de servidores MCP vinculados |
| `exclude_capabilities` | `[]` | IDs de capacidades cujas ferramentas permanecem visíveis |
| `exclude_mcp_servers` | `[]` | prefixos normalizados de ferramentas MCP cujas ferramentas permanecem visíveis |
| `exclude_tools` | `[]` | nomes de ferramentas expostas que permanecem visíveis, depois de prefixar e renomear |

**`local_bm25`** classifica identificadores de ferramentas, descrições e esquemas de argumentos localmente, em cada provedor. Ele usa raridade de termos e normalização de comprimento, favorece correspondências de identificador, retorna apenas ferramentas autorizadas correspondentes, e não faz nenhuma chamada de embedding ou modelo. O limite de resultados ainda se aplica.

- **`auto`** — busca de ferramentas nativa onde o provedor a oferece (BM25 ou
  regex da Anthropic, lado do servidor da OpenAI), o algoritmo local de palavras-chave em todos os outros lugares.
- **`keywords`** — sempre corresponder localmente, em qualquer provedor.
- **`bm25` / `regex`** — forçar um algoritmo nativo da Anthropic; uma execução em um provedor
  sem busca de ferramentas nativa erra em vez de silenciosamente substituir outra. O
  modelo é resolvido separadamente da spec, então isto é um custo em tempo de execução que o autor
  aceita referenciando um — `auto` nunca falha desta forma.

**Escolha quais grupos de ferramentas adiar.** Os padrões preservam specs existentes:
ferramentas MCP são adiadas e ferramentas de capacidades permanecem visíveis. Habilite
`defer_capabilities` para adiar ferramentas de função elegíveis de capacidades habilitadas
também. Desative `defer_mcp_servers` para adiar apenas ferramentas de capacidades, ou habilite ambos os
grupos juntos. Um agente sem Busca de ferramentas vê suas ferramentas como antes.

**Exclusões mantêm ferramentas visíveis desde a primeira solicitação.** Nomeie IDs de capacidades em
`exclude_capabilities`, namespaces inteiros de ferramentas MCP em `exclude_mcp_servers`, ou
nomes finais de ferramentas expostas em `exclude_tools`. Uma conexão chamada `github-work`
usa o namespace `github_work`; uma vinculação pessoal usa seu namespace de conta real,
comumente a chave de catálogo como `notion`. Várias contas pessoais
podem ter namespaces diferentes. Para uma ferramenta MCP individual, inclua seu prefixo,
como `github_work_search`, e use qualquer nome aplicado pela renomeação de uma vinculação.
Exclusões afetam visibilidade; listas de permissões de conexão e vinculação ainda controlam
acesso.

Ferramentas incluídas nativas do provedor e ganchos de capacidades permanecem ativos. Skills mantêm sua
própria descoberta através de `read_skill`. Voz em tempo real não usa adiamento de Busca de ferramentas.
Se cada ferramenta permanece visível, a busca não tem catálogo adiado para descobrir.

**O Builder diz quando vale a pena.** Uma vez que as vinculações MCP de um agente somam
mais de 30 ferramentas — a própria lista de permissões de cada vinculação, ou senão o que seu servidor listou
em sua última verificação — a aba MCP mostra um aviso com uma estimativa aproximada de tokens e um
botão que habilita busca de ferramentas MCP. Ele adiciona Busca de ferramentas ou habilita adiamento MCP
em sua configuração existente, preservando exclusões e configurações de capacidades.
Ele nunca habilita o adiamento por conta própria: isto muda o que o modelo vê, então
permanece a decisão do editor.

**Adiamento muda o que o modelo vê, nunca a identidade de uma ferramenta.** Uma ferramenta MCP
descoberta chega sob seu nome prefixado real, então a [trava de aprovação](#what-a-binding-may-change)
ainda combina nela e a renomeação de uma vinculação ainda a alcança; `ToolSearch` fica
mais externo, lendo os nomes que uma renomeação já aplicou.

**Ele não precisa de medição.** As estratégias locais executam em Python e não gastam
tokens; busca nativa executa dentro da própria solicitação do provedor, cujo uso a
[proteção de orçamento](../governance.md) já mede; e as idas e voltas de descoberta são
solicitações de modelo comuns que a mesma proteção cobre. A única forma que escaparia dela —
um chamável de busca personalizado que ele mesmo chama um modelo ou um embedding — é
deliberadamente não exposta.

## Barreiras de proteção { #guardrails }

Sem ferramentas. Inspeciona o texto que flui por uma execução em quatro bordas e
**mascara** uma correspondência ou **bloqueia** a execução. As verificações são detectores prontos do
`pydantic-ai-harness`, além de um detector de número de telefone que o harness não traz; um
agente é dado, então a configuração os seleciona e parametriza em vez de carregar uma
barreira de proteção em Python.

| Borda | Lê | Ocultar | Bloquear |
|---|---|---|---|
| entrada | o prompt do usuário | `redact_secrets_in`, `redact_pii_in` | `blocked_keywords_in` |
| saída | a resposta do agente, e o texto que seus rascunhos, desenhos, gráficos, páginas e perguntas mostram | `redact_secrets_out`, `redact_pii_out` | `blocked_keywords_out` |
| resultado de ferramenta | o que uma ferramenta retornou, antes de o modelo ler | `redact_secrets_tool`, `redact_pii_tool` | `blocked_keywords_tool` |
| argumentos de ferramenta | o que o agente passa a uma ferramenta, antes de a ferramenta executar | `redact_secrets_args`, `redact_pii_args` | `blocked_keywords_args` |

| Configuração | Padrão | |
|---|---|---|
| `redact_secrets_*` | `false` | remove chaves de API, tokens, JWTs, blocos PEM, senhas em endereços, chaves em query strings e corpos de formulário, e cabeçalhos de autorização Basic ou Bearer |
| `redact_pii_*` | `false` | remove e-mail, número de telefone (válido em seu plano de numeração), IBAN (mod-97), cartão (Luhn) e SSN dos EUA |
| `blocked_keywords_*` | `""` | termos separados por vírgula ou quebra de linha; uma correspondência encerra a execução |
| `phone_regions` | `"US, GB, DE, PL"` | códigos ISO 3166, separados por vírgula ou quebra de linha, cujos formatos nacionais de telefone o mascaramento de PII lê, no máximo 16 |

Cada campo de borda vem desativado por padrão, e uma capacidade habilitada sem nenhuma borda configurada não anexa
nada — um agente que não a usa não paga nada.

**Um número de telefone só é mascarado quando é um número real.** O detector é o do
libphonenumber, em sua tolerância `STRICT_GROUPING`: um candidato só é aceito
quando se encaixa no plano de numeração de seu país e seus separadores caem onde aquele
país agrupa os dígitos, de modo que uma data, um valor ou um id de pedido que uma regra de contagem de dígitos
aceitaria passa. Um número escrito com `+` referencia seu
país e é mascarado independentemente do que `phone_regions` liste. Um número nacional, como
`415-555-0132`, é lido contra cada país listado, e cada um adicionado amplia o que
uma sequência pura de dígitos pode ser: `123456789` é um telefone fixo polonês válido, então com `PL`
listado um id de pedido de nove dígitos também é mascarado. O agrupamento funciona nos dois sentidos: um ZIP+4 dos EUA
que começa com `0`, como `02134-1234`, é agrupado como um código de área e número
alemães, então com `DE` listado ele é mascarado. Liste os países que o agente atende.
Um código desconhecido (`UK` em vez de `GB` é o comum), ou uma lista com mais de 16, é
recusado na publicação. Com até quatro países, um texto com mais de 200.000 caracteres
ou com mais de 10.000 dígitos não é lido de forma alguma. Cada país além de quatro é outra
passagem pelo texto, então ambos os limites encolhem proporcionalmente, até 50.000 caracteres e
2.500 dígitos com dezesseis. Um texto acima do limite encerra a execução com
`guardrail_blocked`, porque passá-lo adiante sem ler passaria adiante todos os números nele.

**O mascaramento reescreve; um bloqueio é um resultado da execução.** Um mascarador remove a correspondência e
a execução termina — uma resposta que citou uma chave de volta ainda fez o trabalho. Um
bloqueio por palavra-chave, em vez disso, encerra a execução com o status `guardrail_blocked`, seu próprio resultado
ao lado de `budget_exceeded`, porque uma recusa é a plataforma funcionando e um operador
filtrando por problemas deve conseguir encontrá-la em vez de ela parecer qualquer
resposta concluída. Veja [Governança](../governance.md).

**A mensagem de um turno bloqueado não é lida de volta.** Uma verificação lê apenas o que é novo em
seu próprio turno, então o histórico de um turno posterior não reproduz a mensagem de uma
execução `guardrail_blocked`, qualquer que tenha sido a verificação que a interrompeu. Em seu lugar, o modelo lê uma
nota curta de que uma barreira de proteção interrompeu aquele turno, sem o texto da mensagem ou o que
os arquivos enviados com ela acrescentaram. A conversa ainda mostra à pessoa o que ela
digitou. Recusas de etapa de agente de fluxo de trabalho também marcam o turno exato do chat de origem. A busca
em conversas passadas (`conversation_search`) omite mensagens recusadas da
correspondência, dos trechos e das leituras de transcrição. Os títulos das conversas são retidos dessas
ferramentas quando a conversa contém um turno recusado, incluindo títulos já
armazenados.

Repetições de fluxo de trabalho e fluxos de trabalho chamados preservam essa proveniência da recusa. Eles
não herdam um destino de resposta nem acesso ao workspace do chat de origem. Se um turno recém-recusado
já tiver sido compactado, o resumo armazenado que o cobre é descartado
para que o histórico posterior seja reconstruído com a nota de recusa. Menções a conversas usam a
mesma listagem filtrada, de modo que seus rótulos não podem repetir um turno recusado a um modelo.

Uma compactação já em andamento não pode restaurar um turno recusado posterior no cache.
A atualização reconstrói os resumos em cache existentes uma vez; as mensagens originais permanecem.

Toda execução revalida seu snapshot de histórico antes de cada requisição ao modelo, inclusive após chamadas de ferramenta. Etapas de agente, modelo e decisão de fluxo de trabalho também verificam sua fonte de chat compartilhada antes de começar; etapas irmãs enfileiradas não podem reutilizar uma fonte recusada ou excluída. Resumos de voz e novas sessões em tempo real usam a mesma verificação de revisão.

Harnesses de codificação verificam o mesmo contexto antes do lançamento e antes de cada prompt ACP, incluindo prompts após uma correção de tarefa.

Se um turno anterior for recusado enquanto uma execução espera por aprovação ou por uma resposta, essa
execução para antes de reproduzir ferramentas ou chamar um modelo. Comece um novo turno para continuar
com o histórico atual e filtrado.

**Uma verificação de saída examina a resposta antes que qualquer pessoa a veja.** Toda superfície
faz streaming: o chat web e o widget incorporado enviam a resposta conforme ela é escrita, e
um bot de canal edita sua resposta conforme o texto chega. Quando qualquer verificação de saída está
configurada, cada pedaço de texto e raciocínio é retido até estar completo,
verificado com os mesmos detectores, e só então enviado. Uma chave dividida entre dois trechos ainda é detectada. Uma dividida entre duas partes, como
texto antes de uma chamada de ferramenta e texto depois dela, ou raciocínio e depois a resposta, encerra
a execução antes que sua segunda metade seja enviada, porque a primeira já está na tela. O mesmo vale para o texto que o modelo escreve antes de chamar uma ferramenta, que não é
parte da resposta final, mas ainda é mostrado e armazenado. O custo é que a resposta de tal
agente chega uma etapa de cada vez, em vez de palavra por palavra. Um agente sem
verificação de saída faz streaming como antes. Um bloqueio por palavra-chave na
resposta encerra a execução antes que qualquer parte do texto bloqueado seja mostrada ou armazenada. Raciocínio não
é a resposta, então uma palavra-chave bloqueada ali não encerra a execução: aquela etapa de raciocínio
mostra `[reasoning withheld by the output guardrail]` em vez disso.

**Os argumentos de ferramenta são uma borda própria.** Cada string que o agente passa a uma ferramenta
é verificada conforme a resposta do modelo chega, antes de a ferramenta executar. Um valor mascarado
é o que a ferramenta recebe, o que a transcrição armazena e o que o stream mostra,
e uma palavra-chave bloqueada encerra a execução antes que qualquer ferramenta seja chamada. Ela é separada da
verificação de saída porque mascarar um argumento muda o que a ferramenta faz: um
e-mail sai com um marcador de posição onde a chave estava. Enquanto ela está ativada, os
argumentos de uma chamada são retidos até a chamada estar completa, como a resposta. A única
exceção é o que uma chamada mostra à pessoa — um [rascunho](#drafts), um desenho, um gráfico, uma página ou uma
pergunta: a borda de saída verifica seu texto como verifica a resposta, esteja ou não esta
borda ativada. Em um desenho ou página, isso é o texto, os atributos legíveis (`alt`, `title`,
`aria-label`, `aria-description`, `label`,
`placeholder`, `value`, `href`, `src`, exceto uma imagem inline ou um URI `data:` em base64) e as strings em um script; tags, comentários,
estilos e código não são alterados. Um desenho ou página aparece quando a chamada está completa, não
conforme é escrito.

**Um delegado faz streaming sob a verificação de saída da execução que delega.** O texto e o
raciocínio que um delegado escreve no painel de delegação passam pela mesma verificação que a
própria resposta da execução, em todos os níveis de delegação. Uma palavra-chave bloqueada encerra aquela
delegação antes que qualquer parte dela seja mostrada, e o agente que delega é informado de que ela falhou.

A triagem do stream herda os limites de tamanho do detector de telefone, então uma parte de resposta longa
demais para ela encerra a execução como a resposta final faria. Como a triagem se conecta ao
stream de eventos da execução, as requisições de modelo de um agente protegido fazem streaming mesmo pela
API HTTP, então seu modelo precisa suportar streaming.

**Para dados pessoais, a borda de entrada muda o que o modelo lê, não a
transcrição.** Um prompt mascarado chega ao modelo limpo, mas a conversa
armazena a mensagem como a pessoa a digitou, incluindo dados pessoais. Qualquer pessoa que possa
ler a conversa pode ler aquela mensagem.

**`redact_secrets_in` também limpa o que é mantido.** Com ela ativada, uma credencial que a pessoa
digita ou cola vira um marcador de posição como `[redacted:anthropic_key]` antes de ser
armazenada, mostrada aos outros visualizadores da conversa ou enviada ao modelo. Isso cobre
a mensagem, o resumo de um arquivo anexado, uma resposta à pergunta do agente e a
nota escrita ao rejeitar uma chamada de ferramenta. Sem ela, uma chave colada é armazenada e enviada
como foi digitada. Uma etapa de aprovação de fluxo de trabalho não tem barreira de proteção própria: sua nota e
versão aprovada são mantidas como escritas, e uma etapa de agente depois dela as lê por
sua própria borda de entrada. Uma credencial de que um agente precisa pertence ao
[cofre](../secrets.md) ou a uma conexão.

A transcrição humana permanece o registro de auditoria original, menos suas credenciais quando
`redact_secrets_in` está ativada. Uma cópia examinada separada, incluindo qualquer resumo de anexo, é armazenada para reprodução ao modelo e citações. Turnos posteriores mantêm essa cópia mesmo se o mascaramento de entrada for desativada depois. A reprodução legada é examinada antes do gerenciamento de contexto da execução; turnos bloqueados ainda usam o marcador de recusa.

**A borda de entrada examina um anexo antes de ele ser escrito.** Um arquivo anexado
chega ao prompt como seu nome, seu caminho e suas primeiras 20 linhas (no máximo 2.000
caracteres), e a borda de entrada os lê com a mensagem da pessoa. Um agente com
um workspace tem esse texto examinado antes de o arquivo ser copiado para `uploads/`, de modo que um
turno que a borda bloqueia não escreve nada, e um turno posterior em um workspace com escopo `conversation`,
`user` ou `agent` não tem arquivo recusado para abrir. A borda lê apenas aquelas
linhas iniciais, então um termo bloqueado mais abaixo no arquivo não é detectado aqui; examine
resultados de ferramenta para isso. Uma imagem enviada inline não é texto, então a borda não a lê:
em um prompt com uma imagem, a borda examina apenas as palavras, nunca os
bytes da imagem, e um mascaramento reescreve aquelas palavras e mantém a imagem. Um prompt construído em
código também pode carregar um arquivo de texto inline, que é
examinado como o texto UTF-8 enviado a um modelo; um arquivo que declara outro
conjunto de caracteres ou não é válido naquele que declara bloqueia o turno. Tal prompt
também pode carregar um link, que também é examinado: um mascaramento não pode ser escrita
em um link sem quebrá-lo, então uma correspondência ali bloqueia. Como os bytes
não decidem mais, a verificação antes da escrita prevê um turno com uma imagem como
faz com qualquer outro.

**A triagem de resultado de ferramenta mascara e bloqueia; ela não detecta instruções.** Ela
remove segredos e dados pessoais do que uma ferramenta retornou e bloqueia em palavras listadas.
Ela não reconhece uma instrução plantada em uma página buscada, um arquivo ou a resposta de um servidor
MCP. O que impede tal instrução de agir é o
[trava de aprovação](../governance.md) em ferramentas que mudam algo. O que chega ao
modelo de fora — uma passagem de documento, um resultado de busca na web, a resposta de um servidor MCP externo,
um arquivo anexado — é delimitado e rotulado como dados, não instruções.

Uma coisa está deliberadamente fora de escopo: o veredito `approve` de ferramenta do harness não é portado: as [aprovações](../governance.md) já pausam uma execução por
ferramenta para uma decisão humana, e um segundo caminho, orientado por regras, para o mesmo mecanismo é
o que uma única porta evita.

## Consulta a canal de chat { #chat-channel-lookup }

`get_channel_info` — *Descreva o canal em que esta conversa está acontecendo.*
`list_channel_members` — *Liste as pessoas neste canal.*
`search_channels` — *Encontre outros canais por nome ou finalidade, sem lê-los.*
`read_channel_history` — *Leia as mensagens mais recentes neste canal, as mais novas por último.*
`send_channel_file` — *Envie um arquivo do workspace solicitado.*

Use uma mensagem direta contendo `link` simples (sem barra) para conectar uma conta. Abra o link privado de conexão enquanto estiver conectado ao AgenticOS, depois retorne ao canal. Quando arquivos de thread anteriores exigirem vinculação, o bot explica isso sem baixá-los e tenta novamente após a conexão. Imagens de canal usam o dobro da resolução CSS; fluxogramas Mermaid horizontais muito largos recebem um layout vertical apenas para o PNG.

A única capacidade que a spec de um agente não pode vincular. Ela é concedida **por vínculo**,
no Builder, em *Where this agent is available* (Onde este agente está disponível), porque uma organização pode
vincular um agente a dois servidores Mattermost e três workspaces do Slack — e "ele pode
ler o que foi dito neste canal" tem uma resposta diferente no interno e no
do cliente. Um campo na spec teria uma resposta para todos os cinco, então a
validação de publicação recusa `channel_tools` em uma spec e a execução monta o
vínculo a partir da linha que admitiu a mensagem, exatamente como ela acrescenta o
prompt daquela linha às instruções.

Ela ainda é uma capacidade comum do registro, que é o ponto de fazê-la assim
em vez de injetar um conjunto de ferramentas: suas ferramentas podem ser controladas por `tool_approval` e
renomeadas por `tool_overrides`, ambos os quais leem a spec.

| Configuração | Padrão | Faixa |
|---|---|---|
| `tools` | `[]` | qualquer um dos quatro ids |
| `default_limit` | 20 | 1–200 |

Nada é concedido por padrão, e o que uma plataforma não pode responder não é oferecido:
o Telegram não dá a um bot nenhum diretório de chats para buscar e nenhuma forma de ler mensagens
que não lhe foram enviadas. `docs/channels.md` tem a tabela por plataforma e o raciocínio.

Três propriedades valem em todas as plataformas:

- **A participação do bot é toda a fronteira de permissão.** Toda chamada usa o
  próprio token do bot, então o agente vê exatamente o que o bot vê.
- **O modelo nunca referencia um canal.** As ferramentas são vinculadas no lado do servidor àquele
  em que a mensagem chegou — em uma thread, ao canal que a contém.
- **Fora de um canal, ela não contribui com nada.** Uma execução a partir do painel, da API
  ou de um agendamento não tem diretório, então a capacidade não é anexada de forma alguma — o
  mesmo motivo pelo qual `knowledge` sem coleções não é.

## Perguntar ao usuário { #ask-the-user }

Quando um agente precisa de uma decisão que só a pessoa pode tomar, ele pergunta em vez de
adivinhar: `ask_user_question` recebe de uma a dez perguntas de múltipla escolha, cada uma
com um cabeçalho curto, de duas a seis opções com o que cada uma significa, e se
várias podem ser escolhidas. O console as mostra como um card, uma pergunta de cada vez,
com espaço para uma resposta digitada e um resumo antes de enviar; o agente recebe as
escolhas indexadas pelo cabeçalho, ou é informado de que a pessoa recusou e segue em frente.

A ferramenta e seu esquema vêm de `AskUser` no pydantic-ai-harness. Ela vem ativada por
padrão em todo agente novo e todo modelo, e um autor pode desativá-la.
Uma execução de agente autônoma sem um canal de perguntas — a partir de um agendamento, um webhook
ou a API — é informada de que a pessoa recusou.

No chat do console, a execução salva suas perguntas e pausa antes de mostrar o card
- **Waiting for an answer** (Aguardando uma resposta) no histórico de execuções. Trocar de chat, recarregar ou abrir
a conversa em outro dispositivo restaura o card não respondido. O console
responde por sua conexão de chat ao vivo, então um delegado pode fazer perguntas de acompanhamento
durante a continuação. Um card desconectado aguarda a reconexão.

As respostas são salvas no momento em que são aceitas, e turnos posteriores da
conversa as carregam — em um projeto, uma conversa compartilhada ou de canal também -
para que o agente leia as respostas já dadas em vez de perguntar de novo, mesmo quando
a continuação falhou ou atingiu seu limite de etapas.

Somente a pessoa perguntada pode responder. Clientes de API podem usar
`POST /runs/{run_id}/answers`; `GET /runs/{run_id}/questions` lê o card de volta.
Após um dia
(`QUESTION_EXPIRY_HOURS`, 24) a execução termina como cancelada e a etapa registra que
a pessoa não respondeu a tempo.

Dentro de uma etapa de agente de fluxo de trabalho, a mesma ferramenta salva a conversa e pausa o fluxo de trabalho com **Waiting for user** (Aguardando o usuário). Responda na visualização da execução do fluxo de trabalho ou no chat de origem. A resposta é salva e o worker do fluxo de trabalho retoma a mesma execução do agente, com seu orçamento e resultados de ferramentas anteriores intactos. Clientes de fluxo de trabalho leem `GET /workflow-runs/{run_id}/questions` e enviam `POST /workflow-runs/{run_id}/nodes/{node_run_id}/answers` com o objeto `responses` habitual. Cada entrada referencia o `workflow_run_id` proprietário; use esse id ao responder a uma pergunta de um fluxo de trabalho chamado sincronicamente.

Cards de pergunta aparecem apenas enquanto você mantém a permissão para executar o fluxo de trabalho proprietário. Uma concessão **use** por fluxo de trabalho também permite que você responda; outro leitor não pode responder em seu nome.

## Rascunhos { #drafts }

`write_draft` — *Mostre um rascunho que a pessoa enviará ou colará em outro lugar, como um card
do qual ela copia.*

Quando alguém pede um e-mail, uma resposta no Slack, uma publicação ou uma descrição de
issue, o agente coloca o texto em um card próprio em vez de misturá-lo
à resposta, para que nada precise ser selecionado manualmente ou limpo onde
chegar.

O card tem um título e um tipo (Email, Slack message, Post). Um rascunho
com partes que são coladas em lugares diferentes — o assunto e o corpo de um e-mail -
tem um segmento por parte, e cada segmento tem seu próprio ícone de copiar no canto.
Um segmento mostra seu nome apenas onde isso diferencia as partes, e uma pequena
dica de tipo em seu canto inferior: `text` por padrão, `markdown` quando a pessoa
pediu, ou uma linguagem para um trecho que o rascunho carrega.

Copiar coloca **texto simples** na área de transferência: exatamente o texto do segmento, sem
seu nome, aparado de linhas em branco em qualquer extremidade. Nunca HTML ou texto rico, então ele
cola na própria fonte e cores do destino. Um campo é mostrado como digitado, e `<b>` nunca é
interpretado. Uma parte `markdown` tem um botão Pré-visualizar que a mostra renderizada, com
links que funcionam e imagens mostradas como links, não carregadas; Source (Fonte) retorna ao texto.
Copiar sempre dá a fonte.

Onde a pessoa precisa fornecer um detalhe que o agente não conhece, ele escreve um curto
marcador de posição entre colchetes, como `[Your Name]` ou `[date]`, em vez de inventar
um. O card mostra em vermelho qualquer texto entre colchetes que tenha uma letra, exceto
links, notas de rodapé, linhas citadas e código, para que nada seja enviado sem preenchimento, exceto na
pré-visualização de uma parte markdown. Copiar mantém os colchetes.

De duas a cinco versões do mesmo rascunho ("me dê duas versões") vão em uma chamada como
**versões**, mostradas como abas nomeadas por uma palavra ou duas ("Short", "With details").
Os limites: um título de até 120 caracteres, até 10 campos por versão, até
20.000 caracteres em um campo, e nenhum campo, título ou tipo vazio. Uma chamada que quebra um deles é
recusada com uma mensagem informando o que corrigir, para que o modelo tente novamente e nenhum
card vazio seja desenhado.

As [barreiras de proteção de saída](#guardrails) de um agente verificam um rascunho como verificam sua resposta:
um segredo ou dado pessoal que ela mascara é mascarado no card, e uma palavra-chave bloqueada
interrompe a execução. Rascunhos armazenados antes de o agente ter a barreira de proteção não são reescritos.

O card é reconstruído a partir dos argumentos da chamada armazenada, então reabrir uma
conversa mostra o mesmo card. Uma conversa compartilhada por link carrega seus
rascunhos também (até os 50 mais novos, e 500.000 caracteres de texto entre eles,
já que qualquer pessoa com o link pode carregá-la). Uma chamada que foi recusada, ou cujos
argumentos não são mais analisáveis, não mostra card algum.

Ele é oferecido **apenas no chat web**, porque essa é a única superfície que
desenha o card. Os aplicativos de desktop e telefone carregam o mesmo console, então eles também o
recebem, incluindo a pergunta rápida. Em todas as outras superfícies — páginas hospedadas e o
widget de incorporação, canais de chat, a API, agendamentos, fluxos de trabalho, tópicos em segundo plano, voz — e para um subagente,
cuja saída vai para o modelo pai e não para a pessoa, o agente não
vê a ferramenta e escreve o rascunho em sua resposta como antes.

Ele vem ativado por padrão em todo agente novo, todo modelo e os agentes que o
Architect cria, e um autor pode desativá-lo. Agentes existentes ficam
inalterados até seu autor ativá-lo e publicar uma nova versão.

Na própria conversa da pessoa, cada parte de texto ou markdown tem um botão **Editar**. A versão dela substitui a do agente no card e no que Copiar entrega,
enquanto a página estiver aberta; o rascunho armazenado não muda. Onde o
agente mantém [memória pessoal](#memory-claims) e a manutenção de memória está ativada, a edição também é
lida uma vez para saber como ela gosta que tais rascunhos sejam escritos, e o agente
[se lembra disso](#memory-claims). Transcrições compartilhadas e partes de código não têm Editar.

!!! note "Limite: uma ferramenta renomeada"
    O console encontra o card pelo nome da ferramenta, como faz para `draw` e
    `create_chart`. Um vínculo que renomeia `write_draft` perde o card: a
    chamada aparece como uma etapa comum. Acompanhado em
    [#2740](https://github.com/vstorm-co/agenticos/issues/2740).

## Acompanhamentos { #follow-ups }

No Teams, Slack, WhatsApp, Telegram e Feishu / Lark, **Follow-ups** (Acompanhamentos) também dá ao agente principal `offer_buttons` para ações explícitas em uma resposta de canal concluída. Nenhum modelo de sugestão é necessário. Peça até três botões. Um link abre um endereço HTTPS. Uma resposta envia seu rótulo visível como a próxima mensagem e substitui as sugestões automáticas daquele turno. Uma resposta não concede nenhuma aprovação.

Botões são suportados no chat do console e nos canais de mensagens acima.
Widgets públicos, páginas hospedadas e sockets de incorporação brutos não consomem cards de
sugestão, então não iniciam uma execução de acompanhamento paga. Escritores de canal verificam novamente a
identidade do remetente registrada, o vínculo do bot, a política de acesso atual e a participação na sala
antes da geração e da entrega; um remetente de sala admitido não vinculado permanece distinto
do publicador usado para contabilização.

Botões de próximos passos são escritos apenas por um modelo separado selecionado em **Model for
next steps** (Modelo para próximos passos) (`model_profile_id`). Uma seleção vazia desativa as sugestões.
Após atualizar, selecione um perfil na capacidade Follow-ups para continuar usando
botões. O modelo principal nunca recebe `suggest_next_steps` e não espera
por sugestões antes de terminar sua resposta ou aceitar o próximo prompt.

Após a mensagem do assistente ser confirmada, a tarefa opcional em segundo plano lê a
pergunta e a resposta salva daquela execução. Ela retorna até três passos curtos no
idioma da pessoa, ou nenhum. O console recebe um evento tardio referenciando a
conversa e a mensagem do assistente exatas; um turno mais novo é deixado intacto. Botões armazenados
sobrevivem à reabertura da conversa. Slack, Teams, Telegram e Mattermost iniciam
esse trabalho após publicar a resposta principal, e enviam os botões separadamente.

O auxiliar não tem ferramentas nem instruções do agente principal. Sua própria execução verifica os
orçamentos do agente, do departamento e da organização, herda a privacidade de rastreamento, e contabiliza
seu custo de forma independente, incluindo falhas. O custo da resposta principal fica inalterado.
Cada processo permite quatro auxiliares de uma vez; trabalho em excesso é pulado. O trabalho do modelo
é limitado a 15 segundos, no máximo duas requisições e 512 tokens de saída. Não há
tentativa automática novamente. Sugestões podem ser perdidas no desligamento ou na perda de conexão;
elas nunca substituem a resposta por um erro.

A Atividade rotula a execução auxiliar como **Follow-ups**. Ela mantém as permissões de leitura da
conversa de origem e contribui para o custo total daquela conversa, sem marcá-la como ocupada ou substituir sua execução em primeiro plano mais recente.

`suggest_next_steps` permanece a identidade registrada dos botões gerados, para
histórico e overrides existentes na spec; ela não é uma ferramenta chamável do modelo principal.

`propose_setup` propõe até três coisas para configurar, desenhadas como cards sob a
resposta: um agente próprio da pessoa, uma rotina, ou um serviço para conectar. Um card
age em um clique — uma rotina abre o diálogo de rotina preenchido, no agente
que a propôs; um agente é uma pergunta ao Architect.

Uma conexão que referencia seu servidor por chave de catálogo é o card daquele serviço — seu logotipo e seu
Connect (Conectar), que vai direto para o login do provedor e volta para a
conversa — e uma que não referencia abre a página de servidores MCP em seu botão de
adicionar. O agente AgenticOS termina sua entrevista de boas-vindas com eles, e oferece um
card de conexão sempre que uma solicitação precisa de um serviço que a pessoa não
conectou. Os cards são do console; um aplicativo de chat não os desenha.

Ele vem ativado no agente inicial e no Architect, e um autor pode desativá-lo.
Uma chamada de voz o deixa de fora.

Uma proposta de configuração `watch` abre o formulário de vigia pessoal com seu título e tarefa preenchidos. A pessoa seleciona uma conta conectada real e revisa a cadência e as fontes de agente aprovadas antes de criá-la. Propor uma vigia não cria nem ativa uma.

## O que um vínculo pode mudar { #what-a-binding-may-change }

O catálogo é a resposta da implantação a "o que existe". Uma entrada `capabilities[]` de uma spec é a resposta de um agente a "como eu uso isso", e ela pode
mudar quatro coisas:

| Campo | Efeito |
|---|---|
| `config` | Validado contra o esquema daquela capacidade **na publicação**, não em tempo de execução |
| `approval` | `default` \| `required` \| `never` para cada ferramenta que a capacidade contribui |
| `tool_approval` | O mesmo, por ferramenta, substituindo `approval` |
| `tool_overrides` | Por ferramenta: o `name` e a `description` que o modelo vê, e `ui_visibility`, quem vê suas chamadas |
| `secret_id` | Qual segredo da organização satisfaz um requisito de chave declarado |
| `enabled` | Desativado sem perder a configuração |

A aprovação é o motivo pelo qual uma capacidade declara suas ferramentas. "Este agente pode escrever
arquivos" e "ele pode lê-los" são duas decisões, mesmo que uma capacidade responda a
ambas, então habilitar permanece por capacidade, enquanto aprovar acontece por ferramenta. `default`
não pergunta a ninguém; `side_effecting` apenas diz ao Builder quais ferramentas agem no mundo.

!!! tip "A descrição de uma ferramenta é o prompt de maior alavancagem no produto"

    É o que o modelo lê antes de decidir chamar, e seu nome orienta com a mesma
    força: `search_refund_policy` não é `search_documents`. Um agente que
    precisa de comportamento diferente da mesma ferramenta geralmente precisa que eles sejam reformulados,
    não que uma segunda capacidade seja escrita.

!!! danger "Indexado pelo id estável da ferramenta, nunca pelo nome que o modelo vê"

    É isso que mantém uma trava de aprovação presa a uma ferramenta renomeada. Indexá-la pelo
    nome visível significaria que uma renomeação remove silenciosamente a trava, e uma
    chamada com efeitos colaterais então segue sem supervisão, sem nada relatá-la. Um id que nenhuma capacidade assim expõe
é recusado na publicação, e também um nome que nenhum modelo poderia chamar, ou um que outra ferramenta do agente já tem — de outra capacidade, ou uma que a própria plataforma adiciona, como `request_capability`. Tampouco uma renomeação pode começar com `agenticos_`, que referencia as próprias ferramentas da plataforma. Quem pode aprovar uma chamada nunca depende de seu nome: o vínculo da plataforma marca suas próprias ferramentas, e uma chamada registra essa marca quando aguarda aprovação.

`ui_visibility` decide o que as pessoas veem das chamadas de uma ferramenta; o modelo sempre lê o resultado inteiro. `public`, o padrão, mostra tudo. `redacted` mostra o nome e os argumentos da chamada e substitui seu resultado por `[REDACTED]`. `private` deixa a chamada de fora. Qualquer pessoa que possa visualizar a configuração do agente ainda vê cada chamada, marcada com um selo. [Chamadas de ferramenta ocultas](../governance.md#hidden-tool-calls) lista cada superfície a que a configuração tem acesso.

## Escopos { #scopes }

Uma capacidade pode declarar escopos que a organização precisa ter concedido, verificados quando
o agente é montado:

| Escopo | Declarado por |
|---|---|
| `knowledge:read` | `knowledge`, `skills` |
| `conversations:read` | `conversation_search` |
| `web:read` | `web_research` |
| `web:fetch` | `web_fetch` |
| `web:browse` | `browser_use` |
| `code:execute` | `code_execution` |
| `sandbox:execute` | `sandbox` |
| `agents:delegate` | `subagents` |
| `tables:read` | cada [nó de fluxo de trabalho de tabela](workflow-nodes.md#virtual-tables) |
| `tables:write` | os nós de fluxo de trabalho de tabela que escrevem |
| `workflows:run` | `workflows` |
| `computer:use` | `computer_use` |

!!! note "Todos os doze são concedidos por padrão hoje"

    `DEFAULT_GRANTED_SCOPES` em `app/services/agent_registry.py`.
    O gerenciamento de escopos por organização é trabalho de [roadmap](https://github.com/vstorm-co/agenticos/blob/main/docs/ROADMAP.md); a verificação
    está ativa e honesta enquanto isso, em vez de desativada e esquecida.

!!! warning "`agents:delegate` não é a trava sobre *a quem* se pode delegar"

    Isso é `agents:run`, verificado no publicador contra a linha de cada delegado.
    Este escopo responde a uma pergunta que nenhuma permissão pode: se esta **implantação**
    permite que agentes chamem agentes de forma alguma. Remova-o daquele conjunto e a delegação
    fica desativada em todo lugar com uma edição.

Um operador que não quer execuções aninhadas ou cobrança por fan-out o remove, e
toda spec que delega então diz isso na publicação, em vez de às 3h da manhã.
`conversations:read` é o mesmo tipo de alavanca para a busca em conversas: uma edição
impede cada agente de ler conversas passadas, para uma implantação que considera uma
transcrição sensível demais para ser pesquisável, por mais estreito que seja o escopo do corpus.

## O que uma ferramenta diz ao modelo { #what-a-tool-tells-the-model }

Uma definição de ferramenta é um prompt. O modelo escolhe uma ferramenta, e preenche seus
argumentos, a partir de nada além do texto anexado a ela — então cada ferramenta aqui carrega
quatro coisas, e a quarta é a que geralmente é deixada de fora:

1. **O que ela faz**, em uma frase. Isso também é o que o Builder mostra ao lado da
   caixa de seleção de aprovação, então é escrito uma vez e lido por ambos.
2. **Quando usá-la, e quando usar outra coisa.** `create_chart` diz que é
   para números que você já tem e `generate_image` para algo a ser desenhado;
   `glob` diz que busca recursivamente onde `ls` não busca.
3. **O que cada argumento significa**, incluindo seu padrão e seu teto.
4. **O que volta** — a forma da resposta, como uma falha se parece, e
   onde o resultado é uma fatia truncada em vez do conjunto inteiro. Um modelo que
   não sabe que `grep` responde em três formas diferentes dependendo de
   `output_mode`, ou que `glob` para em 100 caminhos, raciocina a partir de uma fatia como
   se fosse tudo.

Todas as quatro chegam ao modelo em uma forma, e é a própria do pydantic-ai: a prosa dentro de
`<summary>`, a descrição do retorno dentro de `<returns>`.

Uma ferramenta escrita aqui ganha isso de graça — o framework a constrói a partir da
seção `Returns:` da docstring.

Uma ferramenta que vem de uma biblioteca é registrada com uma descrição explícita, o que
remove esse caminho. Então seu texto passa por `ToolText` em
`app/agents/capabilities/_tool_text.py`, que renderiza o que o framework teria
renderizado.

Duas convenções em uma lista de ferramentas são mais uma coisa para o modelo reconciliar, e
`tests/test_tool_text_shape.py` é o que mantém que haja uma: ele fixa `ToolText`
contra uma ferramenta que o próprio pydantic-ai constrói, e verifica que as ferramentas de cada capacidade
carregam uma forma de retorno.

Isso cobre as ferramentas que esta implantação não escreveu, também: `planning` e as
ferramentas de delegação recebem o texto deste repositório, `web_fetch` e
`search_tools` são redescritas onde são construídas, e `read_tool_result` e
`read_skill_resource` são redescritas no lugar, no próprio conjunto de ferramentas da biblioteca.
Uma delas valeu o trabalho além da consistência — a frase da biblioteca
para `read_tool_result` não dizia nada sobre com o que um handle responde, que é
a única coisa de que um modelo segurando um handle precisa.

Uma ferramenta de uma biblioteca para a qual este repositório não tem texto mantém o da biblioteca,
que é o padrão correto: `run_skill_script` é excluída em vez de descrita,
e se ela algum dia chegar, chega dizendo o que quer que seu autor tenha escrito.

### Um erro, um resultado e uma recusa { #a-mistake-a-result-and-a-refusal }

Como uma ferramenta relata problemas decide o que o modelo faz em seguida, e os três não são
intercambiáveis.

| A falha | O que a ferramenta faz | Por quê |
|---|---|---|
| Os próprios argumentos do modelo — uma série de gráfico com o número errado de valores, um arquivo de contexto que não existe, um `NameError` em Python que ele escreveu | Prompt de nova tentativa | Chamar novamente de forma diferente é uma correção plausível, e a mensagem diz como uma chamada correta se parece |
| Uma falha transitória do que está atrás da ferramenta — um provedor de busca fora do ar, uma base de conhecimento expirando | Prompt de nova tentativa | Um erro na forma de um resultado lê-se como "nada encontrado", e o modelo então responde de memória, confiantemente, sem dizer que teve de fazer isso |
| Um resultado que é simplesmente má notícia — um comando que saiu com código diferente de zero, uma busca sem resultados, um canal que este bot não pode ver | Retornado como texto | É a resposta. O modelo raciocina sobre ela e segue em frente |
| Uma recusa — uma regra de permissão, uma capacidade que a implantação não oferece | Retornado como texto | Um prompt de nova tentativa convida o modelo a procurar uma forma de contorná-la |

Novas tentativas têm orçamento: uma chamada de ferramenta recebe uma tentativa de se corrigir, e uma
nova tentativa levantada *além* daquele orçamento encerra a execução inteira em vez da chamada. Então a
última tentativa retorna sua mensagem em vez de levantar — orientada enquanto há
orçamento para isso, e nunca pior do que a resposta que ela teria dado de qualquer forma. O
único auxiliar que decide isso é `app/agents/capabilities/_failures.py`;
`pydantic-ai-backend` mantém a mesma regra para as ferramentas de workspace.

## Adicionando a esta lista { #adding-to-this-list }

Capacidades são código — nada que um operador digite traz uma nova à existência,
que é o que torna o conjunto de coisas que um agente pode fazer revisável. Veja
[Adicionar uma capacidade](../howto/add-capability.md) para uma nova, ou
[Adicionar uma ferramenta a uma capacidade](../howto/add-capability.md#adding-a-tool-to-an-existing-capability)
quando a capacidade já existe.

Para ferramentas que ninguém aqui precisa escrever, veja [MCP](../mcp.md).


### Episódios de decisão e Improve { #decision-episodes-and-improve }

Uma afirmação de decisão pode carregar evidência estruturada: a situação, a escolha, as alternativas, o resultado esperado, o resultado observado e a correção. O agente usa `remember` com `kind: decision` e um `episode`; a manutenção de memória pode capturar a mesma evidência de uma conversa admitida. Resultados desconhecidos ficam vazios. Um episódio permanece no escopo pessoa-agente ou sala do caso. O compartilhamento ainda exige a aprovação explícita de público existente.

Em **Configurações → Memória**, leia a evidência e registre um resultado observado com **Correct** (Corrigir). Uma correção acrescenta uma nova afirmação; o episódio anterior e sua proveniência permanecem no histórico. A consolidação determinística não dobra episódios em regras gerais. O apagamento remove sua carga junto com as afirmações; a exportação de dados pessoais a inclui.

**Add as an Improve case** (Adicionar como um caso do Improve) abre uma entrada editável e uma resposta esperada e pergunta a qual conjunto de dados adicioná-las; ele é oferecido a um membro que pode editar conjuntos de dados. Revise o texto, remova qualquer coisa que precise permanecer privada, e aprove explicitamente adicioná-lo. O caso é marcado como `decision-episode`, registra você como a pessoa que o pediu e vincula a execução e a conversa de onde o episódio veio enquanto elas existirem, para que apagar você o anonimize como qualquer caso tirado de suas conversas. Avalie-o e aceite ou publique mudanças no Improve. Adicioná-lo não executa um otimizador nem publica instruções automaticamente.

Escolhas locais de acesso pertencem ao agente selecionado, não a um padrão global herdado por outros agentes. Revogar uma pasta também remove suas escolhas lembradas e consentimentos de codificação para pastas dentro dela. Aplicativos de desktop mais antigos mantêm o consentimento para o computador inteiro dentro de uma conversa; atualize o aplicativo para lembrá-lo entre as conversas de um agente.

Enquanto sessões locais de codificação executam, `[session:api] Use the EU numbers` redireciona a sessão chamada `api`. Com uma sessão ativa, uma correção não endereçada chega a ela; com várias, ela fica com o agente pai para evitar mudar uma tarefa não relacionada. O pai registra a correção uma vez quando continua.

 Tarefas de codificação em sandbox no mesmo conjunto de ferramentas entram em fila para que seus snapshots de workspace não se sobreponham; sessões locais independentes ainda executam em paralelo.


Conexões integradas do Google, Microsoft, Slack e IMAP também funcionam aqui. Veja [integrações integradas](../integrations.md) para configuração, seleção de conta, capacidades, operações de fluxo de trabalho, sincronização de conhecimento e feeds de mudança duráveis.

### Áreas de negócio do Odoo { #odoo-business-areas }

`odoo_contacts`, `odoo_crm`, `odoo_sales`, `odoo_accounting`, `odoo_inventory` e `odoo_projects` usam as mesmas configurações de conta que as outras integrações integradas. Ferramentas de busca/leitura e inspeção de campos são somente leitura; ferramentas de criar/atualizar sempre exigem aprovação. Níveis de estoque são somente leitura. O transporte JSON-2, os requisitos de módulos instalados, os limites de feed de mudança e a sincronização de conhecimento de campos selecionados são descritos em [Odoo](../integrations.md#odoo). Vincular uma conta da organização exige acesso àquela conexão; a execução verifica novamente a autoridade atual do autor da versão publicada.

## Aplicativos de chat conectados (`channel_actions`) { #connected-chat-apps-channel_actions }

Concessões explícitas de bot para encontrar canais, buscar mensagens e entregar relatórios solicitados a partir de qualquer execução.

| Ferramenta | Ação |
| --- | --- |
| `list_chat_connections` | IDs de bot, ações concedidas, destino atual |
| `find_chat_channels` | Metadados de canais dos quais participa e paginação |
| `read_chat_messages` | Histórico de mensagens limitado e filtrado |
| `send_chat_message` | Mensagem ou relatório solicitado, nova publicação ou thread existente |

O serviço verifica novamente o vínculo com a organização, o acesso do agente, o vínculo ativo e o bot, depois a participação no destino e a propriedade da thread em cada operação. Ele nunca entra em canais nem toma emprestado o bot de outro agente. Busca e histórico são páginas limitadas; siga seus cursores e trate correspondências vazias como uma página examinada. Falhas do provedor são recusas, não resultados vazios. O envio segue a política de aprovação; um envio não confirmado precisa ser verificado no destino antes de tentar novamente. Outras plataformas mantêm suas ferramentas de conversa existentes; ações entre canais são oferecidas apenas onde o adaptador verifica a participação.

## Agente ACP externo { #external-acp }

`external_acp` expõe `run_acp_agent` para delegar tarefas completas a um programa
ACP v1 instalado no computador da pessoa que inicia. Isso usa o ciclo de vida existente de
tarefas do Desktop; não cria um endpoint A2A, um trabalho em segundo plano ou um
runtime de conversa principal.

Em **Configurações → Desktop app → External ACP agents** (também disponível em contas de
codificação do perfil), registre um ID estável, nome de exibição, caminho absoluto do executável
e array JSON de argumentos, como `["acp"]`. Faça login com o próprio
comando do programa primeiro. Não coloque credenciais em argumentos. A confirmação nativa revisa
o comando. No Builder, habilite **External ACP agent** (Agente ACP externo) e insira o mesmo ID.
A spec publicada armazena o ID, um timeout de 1–60 minutos (padrão 15), escolhas opcionais de autenticação/modelo, uma referência opcional de provedor/chave Pi e a flag de encaminhamento. Executáveis, argumentos de comando e credenciais brutas ficam fora da spec.

Comece o trabalho de chat neste computador com uma pasta de acesso total aprovada. O lançamento precisa de
consentimento nativo para esta conexão, pasta e registro. O programa executa como
sua conta local sem uma sandbox do sistema operacional e é dono de suas ferramentas, modelo e login;
confinamento somente leitura não é prometido. A aprovação humana pode exigir uma
confirmação separada antes de cada tarefa delegada. Ferramentas da plataforma vêm desativadas por padrão. Habilite a [ponte com escopo de execução](../desktop.md#runtime-platform-tools) explicitamente.

Tarefas fazem streaming de suas etapas e resposta pelo painel de delegação existente. Sessões nomeadas
retomam apenas se o programa anunciar `loadSession`; caso contrário, comece uma
sessão nova explicitamente. Parar, timeout e revogação de pasta encerram o
processo. Remover ou registrar novamente o ID interrompe suas tarefas em execução e descarta
permissões e IDs de sessão salvos. Registre novamente após mudar a
conta do programa. Trocar a conexão Desktop também limpa os registros.

A integração registra o uso como sem preço; elegibilidade de assinatura, cota e
cobranças de API dependem da conta do programa. Programas ausentes, login necessário,
versões de protocolo não suportadas e retomada não suportada falham explicitamente. Este
registro não certifica o direito de assinatura de um fornecedor.

`inspect_acp_agent` lê escolhas de modelo e pensamento de conta/sessão sem um prompt de inferência. `auth_method` vem por padrão como `configured`; `oauth-personal` solicita explicitamente o login pessoal Google do Antigravity. Um registro Antigravity no Desktop impõe esse modo. O `model_id` opcional seleciona um ID de runtime anunciado exato. Veja [configuração do Antigravity](../desktop.md#antigravity-acp) para limites de cobrança e verificação de conta pendente.

Registros do OpenCode atualizam atualizações atrasadas do catálogo de sessões. O modelo Go separado filtra a descoberta e restringe o modelo principal a `opencode-go/`; modelos auxiliares e Extra Usage permanecem configurações de CLI/conta. Veja [configuração do OpenCode e Go](../desktop.md#opencode-acp).

O modelo do Cursor usa login de conta CLI com `cursor_login`, remove overrides herdados de credencial de API e cancela solicitações humanas não respondidas. O registro por chave de API permanece pendente de verificação de isolamento. Veja [configuração do Cursor](../desktop.md#cursor-acp).

O Cline tem modelos separados de conta e de chave de API herdada, ambos travados no provedor Cline e no `--acp` em primeiro plano. Veja [configuração do Cline](../desktop.md#cline-acp) para limites de credencial, crédito e aceitação.

O Mistral Vibe usa sua própria configuração de navegador/chave, com status sanitizado da fonte de credencial em relatórios de descoberta e tarefa. Veja [configuração do Vibe](../desktop.md#mistral-vibe-acp) para cobrança e verificação de conta.

O Mistral Vibe relata `configuration_policy=cli`: mantenha o ID do modelo externo vazio e escolha o modelo pelo próprio Vibe. O AgenticOS recusa overrides de modelo antes da configuração do protocolo porque o runtime pode persisti-las como padrões do usuário.
