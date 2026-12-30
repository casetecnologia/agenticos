---
source_sha: "863d537d5153"
---

# Glossário { #glossary }

As palavras que o console usa, o que cada uma significa, e o nome que a mesma coisa
tem na API, na especificação (spec) e no YAML que um agente exporta. O console, o
tour de integração, o Architect e estas páginas usam estes nomes; a API e
a spec mantêm os seus, para que um script escrito contra eles nunca quebre por uma
renomeação.

## O que você constrói { #what-you-build }

| No console | O que é | Na API e na spec |
|---|---|---|
| Agente | Um assistente com suas próprias instruções, modelo, conhecimento e ferramentas | `agent` |
| Rascunho | As mudanças não publicadas de um agente; nada fora do Builder as vê | `draft_spec` |
| Publicar | Congelar o rascunho como uma versão numerada que cada superfície executa | `POST /agents/{id}/publish` |
| Versão | Um estado publicado de um agente, mantido e comparável | `agent_version` |
| Painel de teste | O chat ao lado do Builder que responde como o rascunho ou qualquer versão | `is_test` em suas execuções |
| Instruções | O que é dito ao agente antes de cada conversa | `instructions` |
| Variáveis | `{{name}}` nas instruções, preenchido quando uma execução começa | `variables` |
| Primeiras mensagens | O que um chat vazio oferece a quem abre o agente, um clique cada | `starters` |
| Capacidade | Algo que um agente pode fazer, ativado no Builder | `capabilities[]` |
| Skill | Conhecimento prático escrito uma vez e lido por qualquer agente que precise dele | `skill` |
| Versão de skill | Um estado salvo de uma skill, nunca alterado depois; **Restaurar** traz um anterior de volta como uma nova versão | `skill_version` |
| Main | A linha principal de uma skill; um agente em main lê sua versão mais nova | `state: main` |
| Fixado | Um agente que permanece em uma versão main de uma skill até alguém movê-lo | `state: pinned` |
| Fork | Uma linha nomeada de uma skill, iniciada a partir de uma versão main, com versões próprias para alguns agentes | `skill_fork`, `state: fork` |
| Atrás de main | Quantas versões main um agente fixado ou um fork não recebeu | `behind_main` |
| Atualizar-se | Trazer um agente fixado ou um fork para a versão mais nova de main; apenas a pedido, e verificado primeiro | `/skills/behind-main` |
| Arquivo de contexto | Conhecimento permanente que um agente sempre tem, como um glossário ou uma política | `context` |
| Base de conhecimento | Documentos que um agente busca e cita | `collection` |
| Versão (de um documento) | Um de vários arquivos que são o mesmo documento em momentos diferentes. Uma busca lê o atual | `edition`, `document_group` |
| Lacuna de conhecimento | Um tópico de perguntas que uma base de conhecimento não pôde responder, agrupado por significado; o Improve os conta como **Missing from the knowledge base** (Ausente da base de conhecimento) | `knowledge_gap_topic` |
| Aplicativo | Uma página que um agente publica, como um relatório ou um pequeno painel | `artifact` |
| Architect | O assistente opcional no canto de cada página, desativado por padrão, que pode construir agentes com você | `platform-assistant` |
| Agente de sistema | Um agente que a própria plataforma executa, como um juiz avaliador, o redator de lacunas ou o classificador de lacunas; listado à parte sob **System agents** (Agentes de sistema) | `kind` diferente de `agent` |
| Assistente de autoria | Sugere mudanças a um agente, uma skill ou um arquivo de contexto a partir de respostas avaliadas negativamente; uma pessoa decide cada uma | `authoring` |
| Sugestão | Uma mudança proposta a um rascunho, aceita, editada ou descartada por conta própria | `spec_proposal_hunk` |
| Mudança de configuração | Uma sugestão para mudar uma parte da configuração de um agente, como seu modelo ou uma capacidade | trecho `spec_field` |
| Mudança de arquivo de contexto | Um novo corpo que o assistente propôs para um arquivo de contexto, aplicado ou descartado na página Context (Contexto) | `context_proposal` |
| AgenticOS | O agente de propósito geral com o qual uma nova organização abre no Chat, e como um novo agente começa | `general/agenticos` |

## Onde ele executa { #where-it-runs }

| No console | O que é | Na API e na spec |
|---|---|---|
| Chat | A conversa web com um agente | `conversation` |
| Canal | Slack, Telegram, Mattermost, Teams, Discord, Matrix ou WhatsApp, onde as pessoas têm acesso a um agente | `channel_bot` |
| Sala | Uma conversa que as pessoas compartilham por participação, aberta ou privada; um agente responde nela quando alguém o referencia com `@`. Não é um canal: um canal é outro produto onde as pessoas têm acesso a um agente | `conversation` com `kind: room`, `/rooms` |
| Thread | As respostas a uma mensagem em uma sala, lidas em uma coluna ao lado dela | `reply_to_message_id` |
| Rotina | Um agente executando por conta própria, em um agendamento ou um evento | `trigger` |
| Conjunto de avaliações | Um conjunto de dados ao qual um agente é submetido, executado em um agendamento, na publicação ou promoção, ou após uma mudança | `eval_suite` |
| Execução | Uma vez que um agente respondeu, com seu custo e etapas | `agent_run` |
| Ambiente | Um estágio nomeado, como produção, apontando para uma versão | `environment` |
| Proteção | Um conjunto de avaliações que um ambiente exige que passe em uma versão antes de recebê-la | `guard_suite_ids` |
| Override | Uma promoção feita além de proteções que não tinham passado, com um motivo | `override_reason` |
| Servidor MCP | Um servidor de ferramentas externo que agentes chamam, conectado uma vez | `mcp_connection` |
| Agente remoto | O agente de outro fornecedor, acessado por A2A, para o qual agentes delegam | `external_agent` |
| Agent2Agent (A2A) | O protocolo que agentes de outros sistemas usam para enviar tarefas a um agente | `a2a_enabled` |
| Sandbox | Um computador isolado onde um agente escreve arquivos e executa código | `sandbox` |
| Documentos | Os arquivos que agentes mantêm para uma pessoa, anexados ou escritos, em seus sandboxes | `workspace` |

## Quem decide { #who-decides }

| No console | O que é | Na API e na spec |
|---|---|---|
| Organização | A empresa ou equipe à qual tudo pertence | `organization` |
| Administrador da implantação | Uma conta que administra a implantação e tem todas as permissões de organização onde quer que ela detenha vínculo | `users.is_app_admin` |
| Administrador da organização | Um membro com o papel Admin (Administrador) em uma organização específica | `organization_members.role = admin` |
| Grupo | Um departamento ou equipe com o qual agentes, skills e conhecimento são compartilhados | `group` |
| Líder | Um membro de grupo que gerencia quem mais está nele | `is_lead` |
| Aprovação | Uma chamada de ferramenta esperando uma pessoa permiti-la | `approval` |
| Acesso de rotina | Aquilo a que uma rotina pode ter acesso e, por ferramenta, Run freely (Executar livremente), Ask first (Perguntar primeiro) ou Off (Desativado) | `GET`/`PUT /agents/{id}/triggers/{trigger_id}/access` |
| Confiar no agente | Um agendamento que segue as fontes de seu agente sem uma nova revisão | `mode: trust_agent`, `routines_may_trust_agent` |
| Orçamento | Um limite de gasto que interrompe execuções quando ele é atingido | `budget` |
| Barreiras de proteção | Verificações que ocultam ou bloqueiam o que flui por uma execução | `guardrails` |
| Cofre | Onde chaves e tokens são armazenados, selados e nunca mostrados novamente | `secret` |
| Auxiliares de avaliação | Pipelines de classificação, geração e melhoria definidos em código, configurados em um conjunto de dados | `scoring.judge`, `helper_settings` |

## Como ele é testado { #how-it-is-tested }

| No console | O que é | Na API e na spec |
|---|---|---|
| Conjunto de dados | Casos de teste versionados contra os quais as respostas de um agente são verificadas; no Improve, as **Test questions** (Perguntas de teste) | `dataset` |
| Caso | Uma pergunta, e contra o que uma boa resposta é testada; no Improve, uma pergunta de teste | `dataset_case` |
| Classificação | Como as respostas de um conjunto de dados são pontuadas: verificações, a resposta de referência e um juiz avaliador | `scoring` |
| Critério | Uma coisa na qual o juiz avaliador classifica cada resposta, em uma escala ou como sim ou não | `criteria[]` |
| Regra | Uma verificação que uma resposta passa ou falha sem modelo, como uma frase, um padrão ou um comprimento; listada sob **Checks** (Verificações) | `checks[]` |
| Juiz avaliador | Um agente que classifica respostas para avaliações; apenas a plataforma o executa | `kind: judge` |
| Modelo de classificação | O modelo no qual novos juízes avaliadores classificam, escolhido uma vez para a organização | `grading_model_profile_id` |
| Avaliação | Um agente respondendo a cada caso de um conjunto de dados, pontuado e comparado com uma versão anterior a ele | `eval_run` |
| Regressão confirmada | Um caso que passou antes e falha novamente em cada reexecução; o Improve diz **Newly broken** (Recém-quebrado) | `flip: regression`, `confirmed: true` |
| Correção confirmada | Um caso que falhou antes e passa novamente em cada reexecução; o Improve diz **Newly fixed** (Recém-corrigido) | `flip: fixed`, `confirmed: true` |
| Não confirmado | Um caso que mudou uma vez, mas não da mesma forma em uma reexecução, então conta como nenhum dos dois; o Improve o mostra sob **Not confirmed yet** (Ainda não confirmado) | `confirmed: false` |
| Ruído | Respostas classificadas de forma diferente quando perguntadas novamente sem nada mudado; um resultado que ele poderia explicar está dentro do ruído, e **Ask each question twice** (Perguntar cada pergunta duas vezes) o mede | `measurement_noise`, `purpose: stability` |
| Revisão | Pontuações esperando uma pessoa confirmá-las ou anulá-las | `review_state` |
| Gerador de casos | O agente de sistema que redige casos a partir de um agente, seu conhecimento, chats reais e red teaming | `kind: generator` |
| Extrator de chaves | O agente de sistema que lista os fatos da resposta de referência de um caso para sua verificação de chaves | `kind: extractor` |
| Cobertura de fontes | O agente de sistema que diz quais das chaves de um conjunto de dados nenhuma das fontes de um agente contém | `kind: coverage` |
| Caso proposto | Um caso redigido esperando sob **Generated** (Gerado) até uma pessoa aceitá-lo ou descartá-lo | `case_proposal` |
| Red teaming | Casos verificando que um agente recusa o que ele precisa | marca `red-team` |

## Como ele é melhorado { #how-it-is-improved }

| No console | O que é | Na API e na spec |
|---|---|---|
| Improve | Uma sessão que lê o que deu errado com um agente, escreve mudanças e as testa, esperando por uma pessoa entre etapas; ela nunca publica por conta própria | `improvement` |
| Entender | A primeira etapa: classifica as respostas com feedback no que o agente pode corrigir e o que está ausente da base de conhecimento | `stage: analyzing`, `stage: classifying` |
| Alterações | A etapa onde o auxiliar escreve as mudanças de uma tentativa e você escolhe quais testar | `stage: proposing`, `stage: filtering` |
| Check (Verificar) | A etapa onde a versão de hoje e a alterada respondem às mesmas perguntas e ambas são classificadas; **Open the full check** (Abrir a verificação completa) abre sua execução de avaliação | `stage: evaluating`, `stage: judging` |
| Result (Resultado) | A que a sessão chegou: qual tentativa tornou o agente melhor, ou que nenhuma tornou, e o que pode ser feito em seguida | `status: ready`, `status: stopped` |
| Aceitar | A última etapa: **Publish version N** (Publicar versão N) ou **Keep as draft** (Manter como rascunho), qualquer uma das quais encerra a sessão | `POST /{run_id}/finish` |
| Tentativa | Uma tentativa dentro de uma sessão: mudanças escritas, depois verificadas em perguntas próprias; no máximo três por sessão | `improvement_iteration` |
| Auxiliar que escreve as mudanças | O agente que lê o feedback e escreve as mudanças de cada tentativa; o assistente de autoria, a menos que outro seja escolhido | `improver_agent_id` |
| Holdout (conjunto reservado) | Perguntas de teste que uma tentativa mantém longe do auxiliar, para que apenas elas decidam seu resultado | `improvement_partition: holdout` |
| Ajudar a escrever as mudanças | Perguntas de teste que o auxiliar lê enquanto escreve as mudanças de uma tentativa; elas nunca decidem seu resultado | `improvement_partition: train` |
| Tentar novamente | Inicia outra tentativa a partir do resultado, com uma **Note for the helper** (Nota para o auxiliar) opcional; ela escreve novas mudanças e para em **Alterações** | `/{run_id}/continue` com `note` |
| Limite de gasto | O que uma sessão pode gastar no total, análise e cada tentativa incluídas; cada etapa é precificada antes de começar | `budget_usd` |
| Verificação automática | **Check these questions automatically on every change** (Verificar estas perguntas automaticamente em cada mudança): ao aceitar, um conjunto que faz as perguntas da sessão antes de cada publicação e não permite nenhuma regressão confirmada | `automatic_check` |
| Melhorar uma skill | Uma sessão que melhora uma linha de uma skill, main ou um fork, e verifica a mudança em cada agente daquela linha | `/skills/{id}/improvements` |
| Verificação de skill | Uma mudança de skill executada em cada agente de sua linha; melhor quando nenhum agente tem uma regressão confirmada e pelo menos um está melhor | `skill_check` |
| Desconhecido | Um agente que uma verificação de skill não pôde executar, nomeado com o motivo; a pessoa o reconhece antes de aplicar | `state: unknown` |

## Capacidades { #capabilities }

O nome que o Builder mostra, e o id que a spec de um agente vincula. Cada uma é descrita
em [Capacidades](capabilities.md).

| No console | Na spec |
|---|---|
| Aplicativos | `artifacts` |
| Perguntar ao usuário | `ask_user` |
| Rascunhos | `drafts` |
| Navegador web | `browser_use` |
| Word | `word` |
| E-mail IMAP | `imap_mail` |
| Odoo Contacts | `odoo_contacts` |
| Odoo CRM | `odoo_crm` |
| Odoo Sales | `odoo_sales` |
| Odoo Invoicing | `odoo_accounting` |
| Odoo Inventory | `odoo_inventory` |
| Odoo Projects | `odoo_projects` |
| Slack | `slack` |
| Teams | `teams` |
| Excel | `excel` |
| OneDrive / SharePoint | `microsoft_files` |
| Outlook Calendar | `outlook_calendar` |
| E-mail Outlook | `outlook_mail` |
| Google Slides | `google_slides` |
| Google Sheets | `google_sheets` |
| Google Docs | `google_docs` |
| Google Drive | `google_drive` |
| Arquivos HTTP | `http_files` |
| Google Calendar | `google_calendar` |
| Gmail | `gmail` |
| Consulta a canal de chat | `channel_tools` |
| Aplicativos de chat conectados | `channel_actions` |
| Chamadas telefônicas | `phone_calls` |
| Gráficos | `charts` |
| Data e hora | `clock` |
| Cálculos | `code_execution` |
| Agente de codificação | `coding_agent` |
| Agente ACP externo | `external_acp` |
| Conversas longas | `compaction` |
| Prateleira de histórico | `history_shelf` |
| Uso de computador | `computer_use` |
| Contexto | `context` |
| Conversas passadas | `conversation_search` |
| Acompanhamentos | `follow_ups` |
| Barreiras de proteção | `guardrails` |
| Geração de imagens | `image_generation` |
| Busca de conhecimento | `knowledge` |
| Descarregamento de mídia | `media` |
| Memória | `memory_files` |
| Mirage (terminal virtual) | `mirage` |
| Planejamento | `planning` |
| Trabalhar enquanto ferramentas executam | `background_tools` |
| Tópicos em segundo plano | `background_tasks` |
| Observar um comando | `monitor` |
| Sandbox | `sandbox` |
| Skills | `skills` |
| Subagentes | `subagents` |
| Lembretes de instrução | `system_reminders` |
| Texto para fala | `text_to_speech` |
| Pensamento | `thinking` |
| Limites de saída de ferramenta | `tool_output_limits` |
| Limites de execução | `run_limits` |
| Exigir verificação | `require_verification` |
| Verificação de conclusão | `completion_check` |
| Busca de ferramentas | `tool_search` |
| Geração de vídeo | `video_generation` |
| Visuais | `visuals` |
| Ler páginas web | `web_fetch` |
| Busca na web | `web_research` |
| Tabelas | MCP AgenticOS: `list_virtual_tables`, `query_virtual_table` |
| Fluxos de trabalho | `workflows` |
