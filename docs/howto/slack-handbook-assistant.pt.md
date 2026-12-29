---
source_sha: "d1599ab21791"
title: "Responda uma pergunta do manual no Slack"
description: "Coloque o agente de documentos em um canal de teste do Slack, faça as mesmas perguntas e confira a quem cada execução pertencia."
---

# Responda uma pergunta do manual no Slack { #answer-a-handbook-question-in-slack }

Coloque o [agente de documentos](first-document-agent.md) em um canal de teste do Slack e faça a ele as perguntas que você já conferiu no console. O resultado a procurar é a mesma resposta conferida em um tópico do Slack, e uma execução (run) em Atividade registrada na superfície `slack`. Este é um procedimento para executar, não um relatório de uma implantação medida.

## Antes de começar { #before-you-start }

- **O agente de documentos passa em suas três verificações no console.** Mantenha seu manual, modelo e versão publicada fixos enquanto você adiciona o Slack. Se o modelo, os documentos e o canal mudarem todos de uma vez, uma resposta diferente não lhe diz nada sobre qual alteração a causou.
- **Um workspace (espaço de trabalho) do Slack onde você pode instalar aplicativos.** Use um workspace de teste ou um canal de teste. O manual é sintético, então nada privado está em jogo enquanto você aprende o caminho.
- **A permissão `channels:manage`** para registrar o bot, e `agents:publish` no agente, do seu papel ou de uma concessão (grant), para vinculá-lo.

O Socket Mode é o transporte usado abaixo. O bot abre a conexão com o Slack, então nada precisa ser acessível a partir da internet. Isso o torna a escolha certa em um laptop. [Canais](../channels.md#slack) descreve a alternativa da Events API.

## Crie o aplicativo do Slack { #create-the-slack-app }

1. Em **api.slack.com/apps → Create New App → From an app manifest**, escolha o workspace de teste e cole o manifesto da [seção Slack de Canais](../channels.md#slack). Altere `name` e `display_name` para como o bot deve ser chamado. Revise os escopos antes de instalar: a [tabela de escopos](../channels.md#scopes-and-events) diz qual chamada precisa de cada um.
2. Em **Basic Information → App-Level Tokens → Generate**, adicione o escopo `connections:write` e copie o token `xapp-`.
3. Em **Install App → Install to Workspace → Allow**, instale-o e copie o **Bot User OAuth Token** (`xoxb-`).

!!! warning "Deixe a rotação de token desativada"

    Com a rotação de token ativada, o token `xoxb-` expira e o bot para de responder. A plataforma armazena um token de bot estático e não o atualiza.

Mantenha ambos os tokens fora de capturas de tela, gravações e solicitações de ajuda.

## Registre o bot e vincule o agente { #register-the-bot-and-bind-the-agent }

1. Em **Canais → Adicionar canal**, escolha Slack. Cole o token do bot em **Token do bot** e o token `xapp-` em **Token de nível de aplicativo**. Ambos são selados no [cofre (vault)](../secrets.md) e nunca mostrados novamente.
2. A nova linha diz *Nenhum agente vinculado — este bot não responde a nada*. Isso é esperado até a próxima etapa.
3. Abra o agente de documentos no Builder (construtor), vá para **Disponibilidade** e escolha o bot em **Onde este agente está disponível**. O agente precisa ter uma versão publicada.
4. Deixe as consultas de canal desativadas. Uma pergunta do manual não precisa que o agente leia o histórico do canal ou sua lista de membros, e cada consulta é uma [decisão separada](../reference/capabilities.md#chat-channel-lookup).
5. No Slack, crie um canal de teste e convide o bot com `/invite @your-bot`.

## Faça as perguntas { #ask-the-questions }

Faça cada pergunta no Slack e compare a resposta com a fonte.

| Onde e o quê | Verificação de referência |
| --- | --- |
| No canal: `@your-bot Who handles an equipment request?` | Referencia o gerente do escritório e diz que usou o manual |
| Resposta nesse tópico: `@your-bot Which details should I include?` | Item, motivo e local de entrega, respondido no mesmo tópico |
| Uma nova mensagem no canal: `@your-bot How much can I spend?` | Diz que o manual não declara uma margem |
| Uma mensagem de canal que não menciona o bot | Nenhuma resposta |
| Uma mensagem direta ao bot, antes de você vincular sua conta | Pede que você conecte sua conta e envia um link |

Um tópico é uma conversa. A resposta no tópico mantém a primeira resposta em contexto. Em um canal, mencione o bot em cada resposta: uma mensagem de tópico que não o informa não é endereçada a ele, mesmo em um tópico que o bot abriu. Uma nova mensagem no canal inicia uma nova conversa sem memória da última. Veja [uma conversa por tópico](../channels.md#one-conversation-per-thread).

A menção precisa ser uma que o Slack resolveu, escolhida do preenchimento automático. Um identificador digitado como texto simples não é uma menção, e o bot fica em silêncio.

## Confira a quem cada execução pertencia { #check-who-each-run-belonged-to }

Abra **Atividade** e encontre as execuções. Cada uma registra a superfície `slack`, a versão do agente que respondeu e a conta do Slack que escreveu a mensagem. Abra uma execução e confira se ela chamou `search_documents` e se a passagem recuperada é aquela em que a resposta se apoia.

Um remetente que não vinculou uma conta do Slack a um membro ainda recebe uma resposta em um canal. Essa execução assume o papel da pessoa que vinculou o agente ao bot. Então qualquer pessoa que pode publicar no canal pode gastar o orçamento da organização e ler o que as coleções vinculadas contêm, por meio do agente.

!!! info "Os membros do canal são o público do documento"

    O agente pesquisa as coleções que sua especificação (spec) vincula, quem quer que pergunte. As próprias permissões de um usuário do Slack no AgenticOS não reduzem isso. Escolha o canal e a coleção juntos, e nunca teste regras de acesso com um documento privado.

Para vincular sua própria conta, envie ao bot uma mensagem direta. Ele responde com um link. Abra-o no navegador onde você está conectado ao console e confirme **Conectar esta conta**. Daí em diante, suas mensagens são executadas como você, com suas permissões e seu nome na trilha de auditoria. Os orçamentos continuam sendo do agente e da organização: vincular não lhe dá um limite de gasto próprio. O link dura quinze minutos e funciona uma vez. Contas vinculadas são listadas em **Configurações → Perfil → Contas de chat**.

Para recusar também remetentes não vinculados em canais, defina `require_link` na política de acesso do bot. O console não tem controle para isso: envie toda a política para `PATCH /api/v1/channels/bots/{bot_id}` como `{"access_policy": {"require_link": true}}`, com `channels:manage`. A requisição substitui a política armazenada, então repita qualquer campo que você alterou antes, como `mode` ou `rate_limit_rpm`. As regras e o limite de taxa por conta estão em [vinculação, e onde ela é exigida](../channels.md#what-every-channel-shares).

## Quando ele não responde { #when-it-does-not-answer }

Percorra o caminho nesta ordem:

1. A linha do bot em **Canais** mostra **Não conectado**. O selo carrega o motivo, frequentemente um token `xapp-` errado ou ausente.
2. A linha ainda diz que nenhum agente está vinculado, ou o agente não tem versão publicada.
3. Um escopo ou um evento está ausente. Adicionar um significa reinstalar o aplicativo, o que emite um novo token `xoxb-`. Cole o novo token nas configurações do bot, ou o bot mantém o acesso que tinha.
4. O bot não está no canal, ou a mensagem não foi uma menção resolvida.
5. Uma mensagem direta de uma conta não vinculada é recusada até você vinculá-la.

Se o bot responde, mas a resposta está errada, o caminho do Slack funciona. Confira a recuperação em Atividade e os documentos da coleção antes de alterar qualquer coisa no Slack. [Canais](../channels.md#slack) lista o que é e o que não é relatado para um bot silencioso.

## Registre o teste { #record-the-trial }

Mantenha estes juntos, para que outra pessoa possa repetir o teste e comparar:

- a versão do AgenticOS, a versão do agente, o perfil de modelo e a coleção com o status de seu documento;
- o manifesto do Slack que você colou, sem tokens, e o transporte;
- cada pergunta, a resposta como publicada no Slack e a execução correspondente em Atividade;
- cada falha, incluindo um bot silencioso, e o que a corrigiu;
- quem instalou o aplicativo, quem vinculou o agente e quem julgou as respostas.

Uma pessoa faz três coisas aqui que nenhuma configuração substitui: instala o aplicativo, decide qual canal pode ter acesso a quais documentos e julga cada resposta contra a fonte. Uma captura de tela da página Canais explica a configuração. Apenas o tópico com a pergunta e a resposta lado a lado mostra o resultado.

## Próximos passos { #next-steps }

Antes de substituir o manual sintético por um real, decida quem deve ter acesso a esse documento e escolha o canal para corresponder. Indique quem atualiza o documento, quem altera o agente e quem acompanha perguntas que o manual não pode responder. [Implantação](../rollout.md) cobre esses papéis.
