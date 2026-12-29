---
source_sha: "70fb0a5db561"
---

# Configurando um gatilho de evento { #setting-up-an-event-trigger }

Um **gatilho de evento** dispara um agente quando algo acontece em outro lugar.

Há duas formas de isso chegar até nós, e qual uma fonte usa é assunto da própria fonte
em vez de seu:

- **Empurrado.** Um provedor faz POST de um payload autenticado: **GitHub**, **HubSpot**,
  **Zendesk**, **Linear**, ou qualquer coisa que possa enviar JSON autenticado (a fonte **API**).
- **Consultado.** A plataforma lê uma conta conectada em um agendamento: as caixas de correio
  (**Gmail**, **Outlook**), os arquivos (**Google Drive**, **OneDrive & SharePoint**)
  e os calendários (**Google Calendar**, **Outlook Calendar**). Nada é postado
  para nós, de modo que não há URL para configurar e nenhum segredo para manter. Você conecta a
  conta e essa é toda a configuração.

[Conceitos](concepts.md#trigger) cobre o que um gatilho *é* e como uma execução disparada
se comporta; [Governança](governance.md) cobre o que ele gasta e como uma recusa é
tratada.

Esta página é o que você faz a seguir: como apontar um provedor real para o webhook, o que
a entrega tem que conter e como testar tudo a partir de um laptop.

!!! tip "Se você só precisa do relógio, você quer um agendamento"

    Sem webhook, sem segredo, sem provedor para configurar.

    Qualquer um dos tipos pode começar a partir de um **modelo** semeado (`GET /trigger-templates`). Um
    modelo de agendamento — "resuma meus pull requests abertos toda manhã de dia útil" —
    pré-preenche o prompt e uma cadência sensata. Um modelo de evento — "faça triagem da nova
    issue", "rascunhe uma resposta ao e-mail" — pré-preenche o prompt na etapa de mensagem da própria fonte.
    Nenhum dos dois começa a partir de uma caixa em branco.

## O fuso horário de um agendamento { #a-schedules-time-zone }

Um agendamento definido para ser executado em uma hora do dia — diariamente às 09:00, dias úteis às 08:30 — é
lido em um **fuso horário**, um nome IANA como `Europe/Warsaw`. Um novo toma
o seu, do fuso horário em sua conta, a menos que o formulário ou a API indique
outro (`time_zone`). Ele mantém sua hora durante o horário de verão: "diariamente às
09:00" em Varsóvia é 08:00 UTC no inverno e 07:00 UTC no verão, e a execução acompanha o horário. Um agendamento salvo antes de os agendamentos terem fusos é lido em UTC, como
sempre foi, até que alguém escolha um fuso para ele. Um agendamento de intervalo não tem hora
do dia e nenhum fuso.

## Expressões cron brutas { #raw-cron-expressions }

Agendamentos novos e explicitamente editados usam a semântica de cinco campos do croniter 7. Um passo
começando no máximo de um campo seleciona apenas aquele valor: `59/15 * * * *` significa minuto
59, enquanto `*/15 * * * *` significa a cada 15 minutos. Use o último para um passo repetitivo.

A migração `0376_croniter7_schedules.py` reescreve agendamentos existentes de passo máximo para
sua cadência anterior, incluindo rotinas, exposições de fluxo de trabalho, grafos salvos de fluxo de trabalho
e conjuntos de avaliações. Ela preserva fusos horários e instantes de próximo disparo na fila.
Pare a API e os workers antigos antes de migrar. Um agendamento executável não representável
recusa a transação e identifica sua linha; corrija-o antes de tentar novamente.
Configurações de rascunho inacabadas permanecem editáveis. O rebaixamento preserva novos agendamentos somente máximo
como valores únicos explícitos. Horários dentro de lacunas de horário de verão são pulados.

## Um agendamento cuja última execução ainda está em andamento { #a-schedule-whose-last-run-is-still-going }

Um agendamento pode vencer enquanto a execução que ele disparou da última vez ainda está em andamento — uma
sincronização noturna que leva mais que uma noite, ou uma em espera em uma aprovação
que ninguém decidiu. **Se a execução anterior ainda estiver em andamento** no formulário do
agendamento, `overlap` na API, decide o que acontece:

| Opção | `overlap` | O que ela faz |
|---|---|---|
| Pular esta execução | `skip` (o padrão) | A ocorrência passa, e o agendamento espera por seu próximo horário. Um agente lento é executado tão frequentemente quanto consegue terminar |
| Executar quando terminar | `queue` | Ele dispara assim que a execução anterior termina, quantas ocorrências tenham passado |
| Executar mesmo assim | `allow` | Ele dispara no horário, para o mesmo registro de execuções, de modo que duas execuções se sobrepõem e ambas são pagas |

Um gatilho de evento não tem tal configuração: cada entrega é seu próprio disparo.

Tudo abaixo é para o caso de evento.

## Para onde vai a resposta, e quando uma rotina termina { #answers-and-ends }

Cada disparo é registrado no registro de execuções do gatilho. `answer_to` diz para onde a resposta também é entregue
à pessoa que o fez (#2575): `primary`, o padrão, é a própria conversa dela com o agente, de modo que
tudo o que ele lhe diz está em um lugar; `conversation` é um de seus outros chats
(`delivery_conversation_id`), para uma rotina feita naquele chat, ou uma [sala](console.md#room-work) na qual ela está; `run_log` não posta em nenhum outro lugar.

Uma rotina feita em um chat privado em um aplicativo de chat que abre um novo chat para cada execução
(`chat_mode=per_run`) também faz o bot postar cada resposta naquele chat (veja
[Respostas de rotina em um chat privado](channels.md#routine-answers-in-a-private-chat)); o status lê
`pending` até ser enviada.

Somente um
disparo concluído com uma resposta é entregue, e uma entrega que não pode chegar — o chat foi excluído -
deixa o disparo no registro em vez de fazê-lo falhar. Um chat que não é do próprio chamador é um 404, e
mudar para onde uma resposta vai encerra o agir do gatilho como seu criador quando outra pessoa fez a
mudança, já que isso decide quem lê o que as conexões do criador retornaram.

`ends_at` para uma rotina por si só, para "fique de olho nisso até sexta-feira". O primeiro disparo vencido depois
dele pausa o gatilho em vez de executá-lo e registra `ended` na trilha de auditoria; um fim que já está
no passado é recusado. Retomá-lo precisa de um `ends_at` posterior ou nenhum.

`monthly_budget_usd` dá a uma rotina um limite próprio: quanto as execuções que ela iniciou podem custar em um mês de
calendário. Uma vez que isso é gasto, seus disparos são pulados antes que uma execução seja aberta, a rotina aparece como pausada por
seu orçamento, e ela começa novamente no primeiro, sem nada para retomar manualmente. Ele só restringe os limites do agente
e da organização. Um disparo já em execução quando o limite é cruzado termina, porque o
limite é sobre o que foi gasto, não sobre uma previsão.

Um disparo em espera em uma aprovação não iniciou sua continuação: aprovado uma vez que o mês da rotina está
gasto, ele termina `budget_exceeded` sem chamar o modelo.

## Onde eles vivem no produto, e como chamá-los { #where-they-live-in-the-product-and-what-to-call-them }

**Rotinas** é o guarda-chuva — a navegação, a página, o próprio painel do agente, a barra lateral do chat
e o cartão do painel usam aquela única palavra, de modo que uma pessoa encontra o mesmo
substantivo onde quer que chegue. As duas famílias sob ele permanecem distintas porque se
comportam diferentemente: um **agendamento** dispara no relógio, um **gatilho** dispara em uma
chegada. O que não foi permitido diferir foi o guarda-chuva, que é como a navegação
veio a dizer "Routines" sobre um painel intitulado "Schedules & triggers" (#594).

Quatro superfícies, uma lista:

| Onde | Para que serve |
|---|---|
| **Rotinas** (`/routines`) | Cada rotina na organização, e as duas formas de iniciar uma |
| A aba **Disponibilidade** de um agente | Somente as daquele agente, ao lado de onde sua exposição é configurada |
| A seção Routines da barra lateral do **chat** | O que o agente com quem você está falando faz por conta própria |
| O cartão **Rotinas** do painel | Mais cedo primeiro, com como o último disparo foi — uma rotina falhando a cada hora é invisível em qualquer outro lugar naquela página |

O cartão do painel pode ser adicionado a partir de `Customize` e está no arranjo padrão
sob **Precisa de atenção**. Ele lê a mesma lista de toda a organização, de modo que um leitor que pode
ver os agentes vê suas rotinas; o resultado e o custo em cada linha precisam de
`runs:view` e estão simplesmente ausentes sem ele.

## Fontes de eventos reutilizáveis { #reusable-event-sources }

Abra **Fontes de eventos** sob **Construir e gerenciar** na barra lateral. A página de gerenciamento em `/event-sources` também está vinculada a partir de seletores de fonte de rotina e fluxo de trabalho.

Adicione o widget **Fontes de eventos** ao seu painel para ver quantas de suas fontes visíveis estão ativas ou pausadas.

Abra **Fontes de eventos** para criar uma fonte, ou escolha **Selecionar existente / Criar nova** no editor de webhook de uma rotina ou fluxo de trabalho. Cada fonte é proprietária de suas credenciais, configuração de provedor e uma URL de entrega: `{PUBLIC_BASE_URL}{API_V1_STR}/webhooks/{source_id}`, onde `source_id` é o UUID da fonte. Copie esta URL do console. Ela não depende do provedor ou de quais fluxos de trabalho assinam.

`API_V1_STR` assume `/api/v1` por padrão. Uma implantação configurada com `/custom/v2` expõe a fonte em `/custom/v2/webhooks/{source_id}`. Uma barra no final em `PUBLIC_BASE_URL` é removida antes que o prefixo seja anexado.

Remetentes postam para a fonte, não para fluxos de trabalho individuais ou gatilhos diretos de rotina. Várias rotinas e entradas publicadas de fluxo de trabalho podem assinar, cada uma mantendo seus próprios filtros, identidade de execução, permissões, consentimento e orçamentos.

Use a API de gerenciamento autenticada separada em `{API_V1_STR}/event-sources` para configurar fontes, não para enviar entregas.

!!! warning "Atualize URLs existentes de remetentes"

    A URL anterior, `{API_V1_STR}/webhooks/sources/{source_id}`, é removida sem um alias ou redirecionamento. Atualize remetentes para `{API_V1_STR}/webhooks/{source_id}` e ajuste regras de ingresso baseadas em caminho no mesmo corte. IDs de fonte e assinaturas existentes permanecem inalterados. Envie um evento assinado novo por meio do ingresso público e verifique `202 Accepted` (`200 OK` para Linear) e uma execução de fluxo de trabalho assinado.

As fontes assumem **Privada** por padrão. Escolha **Organização** para compartilhar uma fonte de acordo com as permissões da organização. **Ver** mostra sua configuração. **Usar** permite que você escute payloads que chegam antes que filtros de assinantes sejam aplicados, mesmo sem uma rotina ou fluxo de trabalho. Somente o membro que iniciou um ouvinte pode ler sua amostra, e ele ainda deve ter acesso Usar. Anexar a fonte também requer acesso de edição e execução ao alvo. Os workers verificam novamente o acesso antes de executar trabalho na fila.

Escolha GitHub, Linear, HubSpot ou Zendesk para verificação de provedor, ou **Webhook personalizado** para um destes métodos. O registro do provedor permanece manual: copie a URL da fonte na configuração do provedor.

| Autenticação personalizada | Configuração |
| --- | --- |
| HMAC personalizado | SHA-256, um nome de cabeçalho, um prefixo de assinatura opcional e codificação hex, base64 ou base64url; assinatura legada com timestamp também está disponível |
| Basic Auth | Nome de usuário e senha |
| Chave de API | Nome de cabeçalho, chave secreta e prefixo opcional |
| Standard Webhooks | Assinaturas simétricas `v1` sobre ID, timestamp e corpo; listas de assinaturas, uma tolerância de timestamp de cinco minutos e chaves codificadas em base64 de 24–64 bytes |

No formulário da fonte, selecione uma chave Vault visível à organização ou crie uma ali mesmo, sem sair do formulário. A fonte armazena `credentials.vault_secret_id`, não uma cópia de seu valor. Autenticação HMAC, de chave de API e de provedor usa `api_key`; Basic Auth de entrada usa `webhook_credentials` com um nome de usuário e senha. Não combine `vault_secret_id` com `secret`, `username` ou `password` em linha. Vincular uma chave requer `secrets:view`; segredos pessoais, entre organizações e incompatíveis são recusados.

Cada webhook que chega resolve o valor atual do Vault novamente. Rotacione a chave no Vault sem salvar novamente cada fonte que a referencia. Uma chave excluída ou visibilidade de organização retirada impede a autenticação; a fonte não recorre a uma credencial copiada mais antiga. Credenciais de API em linha existentes e credenciais de fonte geradas automaticamente permanecem compatíveis.

Envie um POST contendo um objeto JSON; lotes HubSpot mantêm sua adaptação existente. A fonte verifica assinaturas contra o corpo bruto da requisição antes de analisar JSON. As credenciais são somente escrita e armazenadas no cofre (vault) da organização. Mantenha-as no Vault ou na fonte, nunca em uma definição ou amostra de fluxo de trabalho. IDs de entrega do provedor, ou um cabeçalho configurado de ID de entrega, identificam novas tentativas. Credenciais Basic Auth e de chave de API não são IDs de evento. Se o remetente não fornecer nenhum ID de evento, novas tentativas podem iniciar execuções adicionais.

Uma entrega autenticada e seu trabalho de despacho são confirmados juntos antes que a fonte reconheça o recebimento. Falhas de assinantes são independentes. O worker tenta novamente limites temporários de taxa ou capacidade de assinantes. Um evento na fila pode usar apenas a aprovação de fonte de rotina em vigor no recebimento. Trocar fontes pausa a rotina. Seu proprietário deve revisar a nova fonte antes de retomá-la.

Uma URL compartilhada reconhece recebimento durável assincronamente com `202 Accepted` (`200 OK` para Linear); ela não pode retornar a resposta personalizada de um fluxo de trabalho. Um fluxo de trabalho de fonte compartilhada não deve alcançar **Responder ao webhook**. Endpoints dedicados de fluxo de trabalho mantêm seu comportamento de resposta síncrona.

**Pausar fonte** para de iniciar assinantes para novas entregas. Uma fonte pausada ainda verifica e armazena cada entrega, e um ouvinte aberto ainda a captura. Pausar uma rotina ou fluxo de trabalho para aquele assinante. Payloads de entrega terminal seguem a política de retenção de trabalhos em segundo plano.

Escolha **Assinantes** em uma fonte para ver quais rotinas e fluxos de trabalho a usam. Selecione um assinante nomeado para abrir aquela rotina ou fluxo de trabalho diretamente. Assinantes que você não pode ver são listados como privados, sem um nome ou link. Para excluir uma fonte, desanexe seus assinantes primeiro.

Na linha de uma fonte, escolha **Entregas recentes** para ver até 20 entregas aceitas, mais recentes primeiro. Cada entrada mostra o horário de recebimento, um ID interno de recebimento e contagens de despachos que estão pendentes, entregues, pulados ou falhos. **Entregue** significa que um assinante aceitou o evento, não que sua execução teve sucesso. Requisições rejeitadas não são registradas, e requisições duplicadas não adicionam outro recibo.

Se você pode usar a fonte, escolha **Inspecionar** ao lado de um recibo. **Requisição** mostra o método `POST` e o cabeçalho `X-GitHub-Event` para entregas GitHub enquanto retido. O corpo é o JSON normalizado, não os bytes originais da solicitação. Cabeçalhos de autenticação e IDs de deduplicação fornecidos pelo remetente não são mostrados. Após a limpeza de retenção, o recibo permanece, mas você não pode mais ler o corpo ou o cabeçalho de evento.

**Resposta** mostra o reconhecimento do endpoint: `202 Accepted` (`200 OK` para Linear), com `content-length: 0` e um corpo vazio. Ela não mostra cabeçalhos de proxy ou o resultado da rotina ou fluxo de trabalho. **Resultados de despacho** mostra o status de cada despacho de assinante e qualquer código de erro e horário de conclusão registrados, sem identificar o assinante. Você não pode reentregar um evento a partir do inspetor.

### Escute na URL ao vivo { #listen-on-the-live-url }

Na fonte ou no editor de webhook, escolha **Escutar evento**, depois envie um evento autenticado para a URL ao vivo exibida da fonte dentro de dois minutos. O ouvinte recebe o próximo evento sem interromper o despacho: **assinantes ativos ainda executam**. A captura não inicia uma execução adicional. Uma amostra é retida por dez minutos e limitada pelo limite existente de fixação de 64 KB; falha de captura, tamanho excessivo ou expiração não muda o processamento ao vivo.

Em um editor de fluxo de trabalho, você pode colar JSON de exemplo em vez disso. Nem uma amostra ao vivo nem uma colada é necessária para salvar uma rotina ou publicar um fluxo de trabalho. Uma amostra de fluxo de trabalho usa sua forma de saída existente `{body, delivery_id}`, fixação, vínculos e testes de etapa. Escolha a entrada Webhook pretendida quando um fluxo de trabalho tem vários gatilhos; nenhuma transformação de payload é adicionada. Veja [Fluxos de trabalho](workflows.md#reusable-webhook-sources).

## O mecanismo, uma vez { #the-mechanism-once }

Um gatilho de evento dedicado usa uma **URL de webhook** e um **segredo de assinatura**. Um
provedor faz POST de seu payload para a URL e assina a requisição; a plataforma recalcula
a assinatura e dispara o agente apenas se as duas corresponderem.

```mermaid
flowchart TD
    P[A provider, or your own script] -->|POST + signature header| W["/api/v1/webhooks/triggers/{source}/{id}"]
    W --> V{signature verifies?}
    V -->|no| R403["403 - refused before the runner"]
    V -->|yes| J{a JSON object?}
    J -->|no| R400["400"]
    J -->|yes| F{trigger active,<br/>filter matches?}
    F -->|no| R202["202, or 200 for Linear - nothing to do"]
    F -->|yes| SUB["queue a fire-trigger job"]
    SUB --> R202b["202, or 200 for Linear - accepted, not finished"]
    SUB -.->|later, in the worker| RUN[the agent runs, spending the org's budget]
```

- **A URL** é construída no único endereço público da implantação (`PUBLIC_BASE_URL`), não
  na origem do painel — o webhook é servido pelo host da API, que geralmente é uma
  origem diferente da UI. Sua forma é:

  ```
  {PUBLIC_BASE_URL}/api/v1/webhooks/triggers/{source}/{trigger_id}
  ```

  `source` é um de `github`, `hubspot`, `zendesk`, `linear` ou `webhook` (o nome no formato de transmissão (wire name) da fonte **API**); `trigger_id` é um UUID inadivinhável. A caixa de diálogo preenche isso para você -
  copie-o, não o construa manualmente. **Uma fonte consultada não tem URL**: ela não tem
  porta de entrada, e um POST referenciando uma é respondido como qualquer entrega sem nada a
  fazer.

- **A assinatura** é um `HMAC-SHA256` calculado com o segredo de assinatura como chave, no esquema próprio de cada
  provedor:

  | Fonte | Cabeçalho | O que é assinado |
  |---|---|---|
  | `github` | `X-Hub-Signature-256` | O corpo bruto, `sha256=<hex>` |
  | `webhook` | `X-Signature-256` | O corpo bruto, `sha256=<hex>` — ou a hora e o corpo, veja [abaixo](#signing-a-delivery-yourself) |
  | `hubspot` | `X-HubSpot-Signature-v3` | O método, a URL, o corpo e `X-HubSpot-Request-Timestamp`, base64 |
  | `linear` | `Linear-Signature` | O corpo bruto, HMAC-SHA256 hex |
  | `zendesk` | `X-Zendesk-Webhook-Signature` | `X-Zendesk-Webhook-Signature-Timestamp` e o corpo, base64 |

  GitHub, HubSpot, Zendesk e Linear assinam suas próprias entregas, de modo que você fornece ao provedor
  o segredo ou usa aquele que ele emitiu, e ele faz a
  assinatura. Por padrão, a fonte **API** reutiliza o esquema do GitHub sob `X-Signature-256`, que
  o que quer que você aponte para a URL tem que definir ele mesmo. Uma fonte **consultada** não assina
  nada e não detém nenhum segredo: ela não foi endereçada, ela foi lida, e a própria
  concessão OAuth da conta é o que autorizou lê-la.

O `webhook` genérico assume a assinatura acima por padrão. No console, escolha o esquema de assinatura e o cabeçalho para um gatilho **API** ao criá-lo ou editá-lo. Por meio da API, defina `event_config` para `{"signature_scheme":"hmac-sha256-base64","signature_header":"X-Shopify-Hmac-Sha256"}` para Shopify, ou use `X-Hookdeck-Signature` para a assinatura padrão do Hookdeck. Use `hmac-sha256-hex` para um resumo hex sem prefixo. Ambos assinam o corpo bruto exato e requerem o segredo do provedor como `event_secret`; nomes de cabeçalho são insensíveis a maiúsculas e minúsculas.

Esses modos não autenticam um timestamp, de modo que requisições capturadas podem ser reproduzidas. O cabeçalho genérico de ID de entrega não é assinado e não impede que um atacante altere o valor desse cabeçalho. Configure filtragem do lado do provedor e use uma integração dedicada quando seu contrato requer verificações de timestamp, uma resposta de sucesso diferente ou outro esquema de assinatura. Em particular, essas opções sozinhas não implementam o contrato de webhook do Linear.

Shopify e Hookdeck normalmente não enviam `X-Delivery-ID`, de modo que novas tentativas podem disparar novamente. Seus IDs de entrega de provedor não são verificados por este gatilho. Assinaturas de corpo não vinculam a URL de destino ou cabeçalhos do provedor: use um segredo separado para cada limite de confiança, e não confie em cabeçalhos não assinados de loja ou tópico para autorizar uma entrega. O segredo de aplicativo do Shopify pode ser compartilhado entre lojas, de modo que não use este modo quando uma assinatura deve provar qual loja ou assinatura enviou o evento.

Rotacionar gera um novo segredo AgenticOS; ele não pode instalar um substituto emitido por um provedor. Para um segredo controlado pelo provedor, crie um novo gatilho e atualize a URL do provedor após mudar o segredo. A segunda assinatura do Hookdeck durante rotação atrasada não é verificada.

!!! danger "A assinatura não é decoração"

    Sem ela, a URL é a única coisa entre um estranho e o
    orçamento de modelo de sua organização — e URLs vazam: para registros, para o
    histórico de entregas de um provedor, para uma captura de tela em um ticket de suporte. Qualquer pessoa que tenha a
    URL poderia disparar o agente à vontade e gastar contra seus tetos. O segredo é
    o que torna uma entrega *autêntica* em vez de meramente *endereçada corretamente*.

Uma requisição cuja assinatura não verifica é recusada com um `403` antes que o executor
seja acessado; o segredo é selado no [cofre](secrets.md) e nunca aparece
em uma leitura, uma listagem ou a URL.

!!! info "Aceitação não significa que a execução terminou"

    Uma entrega correspondida é enfileirada como um trabalho `fire-trigger` na própria
    transação da requisição e o agente é executado no worker, de modo que o provedor obtém sua
    resposta após uma inserção em vez de esperar por um modelo. Não leia um sucesso
    como "o agente respondeu" — leia a execução em Atividade para isso.

Uma entrega verificada que não tem nada a fazer — um gatilho inativo, ou um payload com o qual o
filtro não corresponde — responde com o mesmo status de sucesso que uma disparada, de modo que deter o segredo
não lhe diz nada sobre quais gatilhos existem. Um corpo que não é um objeto JSON é um
`400` (o HubSpot aceita um array); o Linear rejeita um corpo inválido com `403`.

**Um gatilho dispara no máximo 60 vezes por minuto.** Uma entrega verificada além disso é
recusada com `429` e um `Retry-After`. Um provedor pode tentar novamente depois que o minuto
passou, sujeito à sua verificação de frescor de assinatura. Isso é contado apenas depois que a assinatura se mantém, de modo que ninguém sem
o segredo pode usá-lo, e é o que impede um segredo vazado ou um relay preso em
um loop de gastar o orçamento em uma tarde.

**Valores de evento são tratados como dados.** Por padrão, a mensagem da execução
contém seu prompt seguido pelo evento em um bloco `<event_content>`. Uma
issue, um e-mail ou um nome de arquivo vem de quem quer que o tenha enviado. Uma frase nele
que soa como uma ordem é parte do evento.

Abra **Campos de evento** abaixo de **Mensagem** ao criar ou editar uma rotina de
evento. Escolha **Ou cole JSON de exemplo** ou use **Escutar evento** com uma
fonte de webhook reutilizável. Para um evento consultado, use uma amostra dos dados que o
conector entrega à rotina. Coloque o cursor na mensagem ou selecione
texto para substituir, depois escolha um campo. O editor insere uma referência como
`{{ issue.title }}` e habilita **Usar campos de evento em linha**.

Para digitar referências diretamente, habilite **Usar campos de evento em linha**. Use um índice
para um array, como em `{{ items[0].name }}`, e aspas para chaves literais, como em
`{{ issue["short title"] }}`. Uma mensagem pode usar até 20 referências, incluindo
campos repetidos. Limpe **Usar campos de evento em linha** para manter chaves duplas como
escritas.

**Pré-visualizar com amostra** compõe o prompt usando apenas a amostra fornecida.
Uma entrega ao vivo preenche as mesmas referências
com texto, números, booleanos ou nulo, cada um marcado como dados de evento. Campos ausentes,
objetos, arrays e valores que excedem o limite de tamanho aparecem como
indisponíveis. A rotina salva a mensagem e sua configuração em linha. Em uma mudança de fonte,
adicione uma amostra da nova fonte para verificar suas referências. **Executar agora**
usa a mensagem como escrita.

A API de gatilho habilita referências em linha com `event_prompt_template: true`.
Rotinas com esta configuração desativada continuam a usar sua mensagem como escrita.

## Rotacionando o segredo, e editando o filtro { #rotating-the-secret-and-editing-the-filter }

A URL é a **identidade** do gatilho e nunca muda. O segredo é uma
**credencial**, e como cada outra chave neste produto ele pode ser rotacionado — um
resselo e um novo texto puro mostrado exatamente uma vez.

```
POST /agents/{agent_id}/triggers/{trigger_id}/rotate-secret
```

Ele gera um novo segredo, sela-o e retorna o gatilho com `reveal_secret` definido
uma vez — o mesmo campo que a criação usa. Rotacione no momento em que um segredo possa ter vazado;
o antigo para de verificar imediatamente.

Para um hook que a plataforma registrou ela mesma (`auto_webhook`), a rotação
o registra novamente com o novo segredo, de modo que suas entregas continuam verificando e não há
nada para revelar. A menos que a conta não possa mais registrá-lo, caso em que o
gatilho recorre a `manual` e o segredo revelado é o que você cola novamente.

Um agendamento não tem segredo, de modo que rotacionar um é recusado. Segredos Linear não podem ser
rotacionados aqui: crie um novo gatilho com o novo segredo do Linear e atualize sua URL.

**Quais ações de issue disparam é um filtro, não um gatilho diferente**, de modo que é
editável diretamente. Faça `PATCH` do gatilho com um novo `event_config` e ele é
revalidado contra as regras da fonte exatamente como a criação o valida — uma chave desconhecida
é recusada em vez de armazenada para não corresponder a nada.

A fonte e o segredo não são editáveis desta forma. Reapontar um gatilho de evento para
uma fonte diferente é um novo gatilho: exclua este, crie aquele.

## Gmail (~1 minuto, e nenhum segredo em lugar nenhum) { #gmail-1-minute-and-no-secret-anywhere }

Defina **Limite do corpo da mensagem** (`event_config.body_limit`) para enviar 1–20.000 caracteres da mensagem disparadora. Prompts padrão obtêm 2.000 por padrão. Valores maiores usam mais do orçamento da execução. Campos em linha mantêm seus próprios limites de tamanho. Correio vem de um remetente externo, de modo que execuções de evento não podem usar contas pessoais de integração, mesmo quando são executadas como o criador.

O Gmail é consultado, de modo que a configuração é uma tela de consentimento e nada mais.

1. **Conecte a conta.** *Routines → Novo gatilho de evento → Gmail → Conectar conta*.
   Isso precisa de `mcp:manage`, a mesma permissão que cada outra conta conectada precisa.
2. **Escolha o que o dispara**: qualquer nova mensagem, somente caixa de entrada, ou marcada importante. Restrinja
   mais com uma substring de remetente ou assunto, ou um rótulo Gmail. Um filtro de remetente
   dispara apenas em correio que o domínio do remetente assinou — veja
   [Quem o enviou](#who-sent-it-a-sender-filter-is-a-trust-decision).
3. **Escreva o prompt**, ou comece a partir do modelo "rascunhar uma resposta".

Não há URL para colar e nenhum segredo para armazenar, porque nada posta para nós. O que
você deve saber sobre como ele lê:

- **A cada minuto, ou tão frequentemente quanto você escolher.** O heartbeat (verificação periódica) pergunta ao Gmail o que chegou
  desde a última vez que olhou, de modo que a latência do pior caso é o intervalo — um minuto a menos que
  mudado. **Verificar novo correio a cada** (1, 5, 15, 30 ou 60 minutos) é uma configuração da
  caixa de correio, em seu cartão de portal e em uma etapa de gatilho Gmail, e se aplica a
  cada gatilho naquela caixa de correio; mudá-la precisa de `mcp:manage`. A consulta é
  deliberada: a alternativa — `users.watch` para um tópico Google Cloud Pub/Sub — é
  em tempo real e custa um tópico e uma assinatura como pré-requisitos de *implantação*, além de
  um registro que expira a cada sete dias e precisa de algo para renová-lo.
- **Conectar não dispara nada — e não perde nada.** A posição da caixa de correio é tomada
  no momento em que o consentimento é concluído, de modo que conectar não dispara o agente uma vez por mensagem que já estava ali, e correio chegando entre o consentimento e o
  primeiro heartbeat ainda chega depois daquela posição e dispara.
- **Uma rajada é enfileirada.** Um tique lê no máximo 25 mensagens por completo. IDs de mensagem não lidos
  ficam no cursor e são processados mais antigos primeiro em tiques posteriores, incluindo
  quando a próxima leitura de histórico não relata nada novo. Correio enviado e spam não podem
  deslocar permanentemente uma mensagem que chega.
- **Uma mensagem pode disparar vários gatilhos.** Diferente de um webhook, cuja URL referencia
  exatamente um — "qualquer mensagem" e "marcada importante" na mesma caixa de correio ambos disparam.
- **Somente correio que chegou.** O histórico do Gmail relata os próprios envios, rascunhos, spam e lixeira da conta como mensagens adicionadas também. Nenhum deles dispara um gatilho -
  um agente que responde por e-mail de outra forma se dispararia, e spam entregaria
  a qualquer pessoa com um endereço uma execução — a menos que o `label` do gatilho indique um
  (`SENT`, `DRAFT`, `SPAM` ou `TRASH`).
- **Uma semana perdida se repara.** O Google mantém cerca de uma semana de histórico. Um cursor
  mais antigo que isso ressincroniza para agora em vez de deixar a caixa de correio em espera para sempre.
- **O prompt referencia a mensagem e sua thread.** Ao lado do remetente, assunto e
  texto, o agente obtém uma linha `Message-ID:` e uma linha `Thread:`, cada uma apenas quando
  o correio carregava uma. Um valor acima de 998 caracteres é deixado de fora, nunca cortado, e o
  corpo HTML, as referências e os anexos não estão no prompt.
- **Um consentimento retirado para os gatilhos.** Quando o Google recusa a concessão de
  vez — o token de atualização foi revogado, ou a conta removeu o aplicativo — os
  gatilhos da caixa de correio são desligados, o cartão pede que você reconecte, e o registro de auditoria
  registra por quê (`mailbox_access_revoked`). Reconecte, depois ligue-os novamente. Uma
  interrupção do Google não é isso: a consulta é repetida em sua próxima verificação.

A organização precisa de seu próprio cliente OAuth do Google, armazenado no Vault como um
segredo **Cliente OAuth do Google** (`google_oauth_app`), com a API Gmail habilitada em
seu projeto Google. Sem um, o cartão diz isso em vez de oferecer um botão Conectar
que só poderia falhar. Não é o `GOOGLE_CLIENT_ID` da implantação, que
é login.

## Outlook (~1 minuto, e nenhum segredo em lugar nenhum) { #outlook-1-minute-and-no-secret-anywhere }

Uma caixa de correio Outlook — Microsoft 365 ou Exchange Online — é consultada da forma como o Gmail
é, de modo que a configuração é novamente uma tela de consentimento.

1. **Registre um aplicativo** no centro de administração Microsoft Entra: um URI de redirecionamento web de
   `{FRONTEND_URL}/api/me/mcp-connections/oauth/callback`, um segredo de cliente, e
   as permissões delegadas do Microsoft Graph `Mail.Read`, `Mail.Read.Shared`,
   `Mail.ReadWrite`, `Mail.ReadWrite.Shared` e `offline_access`. Nenhuma delas
   precisa do consentimento de um administrador. As duas permissões `ReadWrite` são para a
   etapa de fluxo de trabalho [Marcar uma mensagem](reference/workflow-nodes.md#outlook-message-mark).
   Uma conexão feita antes que elas fossem pedidas continua lendo, e é
   reconectada para permitir escrita.
2. **Armazene-o no Vault** como um segredo **Aplicativo OAuth Microsoft** (`microsoft_oauth_app`): o id ou domínio do tenant, o id do cliente e o valor do segredo.
   Use `organizations` como o tenant apenas para um aplicativo registrado como
   multitenant. Ele deve ser visível à organização, e deve haver exatamente um.
3. **Conecte a conta.** *Routines → Novo gatilho de evento → Outlook → Conectar
   conta*, com `mcp:manage`. A Microsoft pergunta qual conta usar, de modo que um navegador
   conectado a uma conta pessoal não conecta a caixa de correio errada.
4. **Escolha o que o dispara**: qualquer nova mensagem, apenas uma com anexos, ou apenas uma
   marcada de alta importância. Restrinja-a com uma substring de remetente ou assunto.

O que difere do Gmail:

- **O mesmo intervalo de verificação.** **Verificar novo correio a cada** se aplica a uma caixa de correio Outlook
  como se aplica ao Gmail: uma configuração para a caixa de correio conectada, compartilhada por
  cada gatilho nela.
- **Ele lê pastas, não uma caixa de correio.** O Microsoft Graph relata novo correio uma pasta
  de cada vez, de modo que um gatilho referencia a pasta que ele observa — a caixa de entrada a menos que diga
  o contrário — e o consultador lê exatamente as pastas que os gatilhos Outlook da organização
  referenciam. `folder` é um nome bem conhecido (`inbox`, `archive`, `junkemail`) ou
  um caminho de nomes de pasta, como `Inbox/Invoices` para a pasta na qual uma regra de correio arquiva
  faturas. `mailbox` lê uma caixa de correio compartilhada que a conta conectada pode abrir em vez
  da sua própria; indicar uma exige `mcp:manage`, a permissão que conectou
  a conta, porque gasta o alcance daquela conta.
- **O filtro tem os próprios campos do Outlook**: `has_attachments`, `importance` (`low`,
  `normal`, `high`) e `category`, ao lado do `subject_contains` e
  `sender_contains` que o Gmail tem. Defina-os no `event_config` do gatilho; a caixa de diálogo
  oferece as predefinições e as duas substrings.
- **Um novo gatilho vê o que chegou desde que foi feito.** Uma pasta é lida pela primeira vez
  a partir do momento em que seu gatilho mais antigo foi criado, nunca de antes que a caixa de correio
  fosse conectada, de modo que nem conectar nem adicionar um gatilho dispara em correio que já
  estava ali.
- **Uma mudança não é uma chegada.** O Graph relata uma mensagem que alguém marcou como lida tão
  prontamente quanto uma que acabou de chegar; somente correio recebido desde que a pasta foi lida pela última vez
  dispara.
- **A execução lê texto.** O corpo chega como texto puro — o Exchange converte uma mensagem HTML — e o prompt informa os anexos em uma linha `Attachments:`, apenas nomes.
  Somente anexos de arquivo são listados: um e-mail anexado ou um link de nuvem não é.
  Os arquivos eles mesmos não são baixados. Como para o Gmail, o prompt também tem uma
  linha `Message-ID:` e uma `Thread:`, cada uma apenas quando a mensagem carregava uma.
- **Uma pasta que não pode ser lida para seus gatilhos.** Uma pasta excluída e feita
  novamente sob o mesmo caminho é procurada novamente e lida adiante. Uma que foi excluída de
  vez, ou uma caixa de correio compartilhada que não é mais compartilhada, desliga os gatilhos
  observando-a, com `mailbox_folder_unreadable` no registro de auditoria, enquanto o resto da
  caixa de correio é lido como de costume. Um consentimento retirado para todos eles, como para o Gmail.
- **Um estado de sincronização perdido começa novamente a partir da última leitura.** O Graph mantém o rastreamento de mudanças de uma pasta
  por nenhum tempo fixo e responde a um descartado com
  `syncStateNotFound`; a pasta é então lida novamente a partir de logo antes de sua última
  leitura, de modo que nada dispara duas vezes e nada é perdido.
- **Uma rajada é enfileirada.** Um tique lê no máximo 25 mensagens por completo, mais antigas primeiro. O
  resto fica no cursor e é lido em tiques posteriores, de modo que uma pasta movida em massa ou um
  acúmulo de interrupção não perde nada.

IDs de entrega são os IDs imutáveis de mensagem do Outlook, de modo que uma mensagem lida duas vezes — um
tique repetido, uma consulta lenta sobrepondo a próxima — dispara cada gatilho uma vez.

## Quem o enviou: um filtro de remetente é uma decisão de confiança { #who-sent-it-a-sender-filter-is-a-trust-decision }

`sender_contains` lê o cabeçalho `From`, que o remetente escreve: uma mensagem
alegando vir de `ceo@acme.com` não custa nada para enviar. Portanto, um gatilho Gmail ou Outlook
que filtra pelo remetente dispara apenas em correio cuja origem o domínio do remetente
**atestou**: DMARC passou, ou uma assinatura DKIM passou para aquele domínio ou um
pai dele.

O veredito é aquele que seu provedor de correio escreveu quando a mensagem
chegou — o cabeçalho `Authentication-Results` mais alto — de modo que uma cópia que o remetente colou
na mensagem não conta para nada. SPF sozinho não é suficiente: ele verifica o
remetente do envelope, que ninguém vê. No Outlook, correio entre duas caixas de correio de seu
próprio tenant conta como atestado, porque o Exchange o marca interno.

| `authenticated_only` | O que dispara |
|---|---|
| não definido (o padrão) | Somente correio atestado quando o gatilho filtra pelo remetente; qualquer coisa quando não filtra |
| `true` | Somente correio atestado, com ou sem um filtro de remetente |
| `false` | Qualquer coisa que os outros filtros deixem passar |

Um relay seu que não assina nada — um scanner interno, um gateway de correio antigo — é recusado por um filtro de remetente. A recusa é registrada
(`trigger_mail_unauthenticated`, com o domínio do remetente), e definir
`authenticated_only` para `false` no `event_config` do gatilho deixa aquele remetente
passar.

Um filtro de remetente corresponde ao endereço analisado, nunca ao nome de exibição. Um endereço completo
ou um filtro `@domain` é uma correspondência exata; outro texto é uma substring do
endereço. DMARC não autentica o nome de exibição de uma pessoa.

## Linear { #linear }

1. Gere um segredo de assinatura forte e mantenha-o privado. No AgenticOS, crie um
   gatilho de evento com fonte **Linear** e insira aquele segredo. Copie sua URL de webhook.
2. Use a mutação `webhookCreate` da API GraphQL do Linear com aquela URL e o mesmo
   `secret`. Forneça pelo menos uma entrada `resourceTypes` e um `teamId` ou
   `allPublicTeams: true`. Veja [o esquema de webhook do Linear](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql) para os campos.

Alternativamente, crie um webhook Linear desativado com uma URL HTTPS pública temporária,
copie seu segredo gerado para um novo gatilho Linear do AgenticOS, depois use o
`webhookUpdate` do Linear para definir a URL do gatilho e habilitar a entrega. Não use um endpoint temporário
que você não controla. Esses caminhos de configuração não foram testados com entregas Linear ao vivo.

A API também aceita filtros opcionais `event_types` e `actions` em `event_config`.

O AgenticOS verifica `Linear-Signature` contra o corpo exato e verifica se o
`webhookTimestamp` assinado do corpo está dentro de 60 segundos. Ele retorna `200` quando uma
entrega é aceita ou não tem nada a fazer; isso não significa que o agente
terminou. Corpos idênticos repetidos são deduplicados por 15 minutos enquanto o Redis
está disponível.

O Linear tenta novamente entregas falhas após um minuto, uma hora e seis horas. Se uma
nova tentativa mantiver o timestamp original do corpo, a verificação de frescor a rejeita;
a documentação do Linear não estabelece se novas tentativas atualizam aquele timestamp.
Verifique o histórico de entregas se uma nova tentativa não chegar. Para substituir o segredo de assinatura,
crie um novo gatilho com o novo segredo Linear e atualize a URL do webhook.

## HubSpot { #hubspot }

O HubSpot posta webhooks a partir de um aplicativo — um aplicativo privado em sua conta HubSpot é
suficiente — e os assina com o **segredo de cliente** daquele aplicativo.

1. **Crie o gatilho** com fonte **Um webhook HubSpot** e cole o segredo de cliente do aplicativo
   (*Configurações → Integrações → Aplicativos Privados → seu aplicativo → Autenticação*).
   Não há botão Gerar: o HubSpot assina com seu próprio segredo, não um que
   poderíamos fazer.
2. **Assine os webhooks do aplicativo** aos eventos que você quer — `contact.creation`,
   `deal.propertyChange`, `ticket.creation` — com a URL do gatilho como o
   alvo.

O HubSpot envia até cem eventos em uma entrega, e o gatilho dispara uma vez
para ela quando qualquer evento passa pelo filtro: `subscription_types` mantém os tipos de evento nomeados,
`property_names` uma mudança de propriedade para as propriedades nomeadas. À
execução é dito cada evento no lote, até vinte.

Uma entrega é verificada pela assinatura v3 do HubSpot, sobre o método, a URL que o HubSpot
chamou, o corpo e um timestamp que tem que estar dentro de cinco minutos. O HubSpot
ainda assina assinaturas de objetos CRM com seu esquema v1 mais antigo, que não tem hora
nele, e aquelas também são aceitas: um lote é reconhecido por seus eventos, de modo que uma entrega v1
reproduzida posteriormente não dispara nada. A URL na assinatura é aquela que a
caixa de diálogo lhe deu, de modo que uma implantação atrás de um proxy ainda verifica.

## Zendesk { #zendesk }

O Zendesk emite a cada webhook seu próprio **segredo de assinatura**.

1. **Crie um webhook no Zendesk** (*Centro de Administração → Aplicativos e integrações →
   Webhooks*) apontando para a URL de um gatilho — crie o gatilho com fonte **Um
   webhook Zendesk** primeiro e cole qualquer marcador, depois volte.
2. **Revele o segredo do webhook** em sua página e cole-o no gatilho como seu
   segredo de assinatura.
3. **Decida quando ele é chamado.** Um webhook assinado a eventos Zendesk -
   `zen:event-type:ticket.created` e semelhantes — carrega o tipo de seu evento, e
   o `event_types` do gatilho mantém aqueles nomeados. Um webhook que um gatilho ou automação Zendesk
   chama carrega qualquer JSON que seu administrador escreveu e nenhum tipo, de modo que ele
   dispara um gatilho que não referencia nenhum: a regra Zendesk já decidiu quando.

Uma entrega é verificada sobre seu timestamp e seu corpo e tem que estar dentro de cinco
minutos de nosso relógio; o id de invocação do Zendesk reconhece uma repetida.

## Arquivos: Google Drive, OneDrive e SharePoint { #files-google-drive-onedrive-and-sharepoint }

Dois portais consultados, cada um um consentimento separado para que nenhum peça mais do que arquivos:

| | Google Drive | OneDrive & SharePoint |
|---|---|---|
| Segredo do Vault | O cliente OAuth do Google que o Gmail usa, com a API Drive habilitada | O aplicativo OAuth Microsoft que o Outlook usa |
| Permissão | `drive.metadata.readonly` | `Files.Read.All`, `Sites.Read.All`, `User.Read`, `offline_access` (sem consentimento de administrador) |
| Onde ele olha | Cada arquivo que a conta pode ver, drives compartilhados incluídos | O próprio OneDrive da conta, ou a biblioteca de documentos de um site SharePoint por `site_url` |
| Restringe por | `folder_id` (o link ou id da pasta), `name_contains` | `folder_path` (uma pasta e tudo sob ela), `name_contains` |

Ambos disparam em `change`: `created`, `modified`, ou `any` (o padrão); as predefinições
oferecem **Novos arquivos** e **Arquivos novos ou mudados**.

- **Um arquivo sendo editado é uma execução, não uma por minuto.** O Google Docs salva enquanto
  alguém digita e o OneDrive relata cada salvamento, de modo que uma mudança em um arquivo que
  já disparou é retida por meia hora.
- **As próprias edições da conta não disparam nada** a menos que `include_own_changes` esteja definido: um
  agente escrevendo por meio da mesma concessão de outra forma se dispararia.
- **Conectar não dispara nada.** Ambos começam a ler a partir de agora — uma nova biblioteca SharePoint
  é lida a partir do momento em que seu primeiro gatilho é — nunca a partir do histórico do drive. Uma rajada — uma pasta sincronizada em massa — é limitada aos 25 arquivos mudados mais recentemente por tique.
- **À execução é dito qual arquivo, não o que há nele.** Somente metadados são lidos: o
  nome, tipo, link, quem o mudou e onde ele está. Um agente que deve ler o
  arquivo o faz com suas próprias ferramentas.
- **Um site que não pode ser lido para seus gatilhos**, com o motivo no registro de auditoria,
  enquanto os outros lugares da conta são lidos adiante.

Escolher ou mudar um `site_url` SharePoint requer `mcp:manage`, incluindo
por meio da API. O acesso da conta concessora não é a permissão do criador do gatilho
para selecionar um novo site. A seleção de caixa de correio compartilhada segue a mesma regra.
A requisição de identidade usa `User.Read`; o SharePoint não requer um OneDrive pessoal.
Reconecte contas existentes Microsoft Files e Google Calendar para
aprovar seus escopos adicionais de leitura.

No editor de gatilho você pode mudar filtros de arquivo e calendário, incluir suas próprias
mudanças de arquivo e escolher a antecedência de reunião de 5 a 120 minutos. Predefinições GitHub
permitem que você mude a frase de menção e branches separadas por vírgula. Gatilhos consultados
não têm rotação de segredo de assinatura. O debounce de arquivo é por gatilho correspondente: uma
edição própria ignorada não suprime a edição posterior de outra pessoa. Ambos os adaptadores de calendário
seguem todas as páginas de resultado até um limite limitado; excedê-lo relata um
erro de provedor em vez de aceitar um resultado incompleto.

## Reuniões: Google Calendar e Outlook Calendar { #meetings-google-calendar-and-outlook-calendar }

Um gatilho de calendário dispara **antes** de uma reunião em vez de quando algo
mudou: 15 minutos antes por padrão, em qualquer lugar de 5 a 120 (`minutes_before`).
As predefinições são **Antes de cada reunião**, **Antes de reuniões com pessoas de fora** e
**Uma hora antes**; a execução obtém o assunto, a hora, o organizador, quem está
vindo, quem deles é de fora de seu domínio, o link para entrar e a
descrição — o suficiente para preparar um resumo.

| | Google Calendar | Outlook Calendar |
|---|---|---|
| Segredo do Vault | O cliente OAuth do Google, com a API Calendar habilitada | O aplicativo OAuth Microsoft |
| Permissão | `calendar.events.readonly`, `calendar.calendars.readonly` | `Calendars.Read`, `offline_access` |
| Calendário lido | O calendário primário da conta | O calendário padrão da conta |

- **Somente uma reunião.** Uma com ninguém mais nela, uma que você recusou, uma que foi
  cancelada e um evento de dia inteiro nunca disparam. Salas não contam como pessoas.
- **Uma vez por reunião.** Cada reunião é anunciada uma vez para cada antecedência que um gatilho
  observa, e o anúncio é registrado com a posição da conta, de modo que um
  tique lento ou uma reinicialização não a dispara duas vezes. Uma reunião reservada dentro da antecedência — às 10:50 para 11:00, em um gatilho de 15 minutos — dispara de imediato; uma movida para
  outra hora dispara novamente para sua nova hora.
- **`external_only`** mantém as reuniões com alguém de fora do
  próprio domínio da conta; `subject_contains` e `attendee_contains` restringem por
  assunto e pelo endereço de um participante (`@client.com`).

## Duas formas de conectar o GitHub, e como dizer qual você está executando { #two-ways-to-connect-github-and-how-to-tell-which-you-are-running }

Há duas, e uma implantação pode oferecer qualquer uma ou ambas. O seletor mostra
**GitHub** e **GitHub (App)** como fontes separadas, e qual uma um gatilho usa
é decidido quando ele é criado (#1072).

| | GitHub (OAuth App) | GitHub (App) |
|---|---|---|
| O que ele detém | Um token de acesso para a **pessoa** que consentiu | Um id de instalação, além da chave privada do App no cofre |
| Aquilo a que ele pode ter acesso | Cada repositório que aquela conta pode administrar — `repo` mais `admin:repo_hook`, leitura e escrita | Os repositórios nos quais o App foi instalado, com as permissões que o App declara |
| Por quanto tempo dura | Para sempre. Um token clássico de OAuth App não tem atualização e nenhuma expiração, de modo que um vazado é válido até que alguém o revogue manualmente | Uma hora. Gerado sob demanda a partir da chave, que nunca sai do cofre |
| Hooks | Um por repositório, criado quando o gatilho é e excluído quando ele vai embora | Nenhum. O App já está entregando |
| Limite de taxa | Os 5000/hora da pessoa, compartilhados com tudo mais que aquela conta autorizou | O próprio do App |
| Onde ele entrega | `/api/v1/webhooks/triggers/github/<trigger id>` — uma URL por gatilho | `/api/v1/webhooks/github-app` — uma URL para cada instalação |

**Como saber em qual dos dois um gatilho está:** pela fonte dele. Um gatilho criado sob
**GitHub (App)** não tem webhook para encontrar nas configurações do repositório, porque
não há um; um gatilho sob **GitHub** tem exatamente um, adicionado pela
plataforma quando o gatilho foi criado.

### Configurando o App (uma vez por organização) { #setting-up-the-app-once-per-organization }

**Assistente de manifesto (recomendado).** A partir de `backend/`, execute:

```bash
uv run agenticos cmd github-app-setup --base-url https://agents.example.com \
  --org ORGANIZATION_UUID --name "AgenticOS triggers" --github-org YOUR_GITHUB_ORG
```

O comando pede um token de acesso AgenticOS de curta duração com `secrets:view` e `secrets:edit`
(entrada oculta, ou `--access-token-file`), depois cria um formulário temporário de registro.
Abra aquele arquivo no navegador e aprove o aplicativo privado no GitHub.
O callback vinculado ao estado escuta apenas em localhost; credenciais PEM/webhook geradas
vão direto para o Vault da organização selecionada, nunca um arquivo.
Escolha menos eventos com flags `--event` repetidas; todas as permissões são somente leitura.
Instale a URL retornada do aplicativo em repositórios selecionados, depois conecte seu ID de instalação
como nas etapas 4–5 abaixo. Nenhum App é registrado até você aprovar no GitHub.

Execute-o na própria máquina do navegador. Para SSH, use `--callback-port 8765`, encaminhe
aquela porta para o localhost do servidor e copie o arquivo HTML temporário para sua própria
máquina antes de abri-lo. O tempo limite padrão é 15 minutos. Se o registro ou o
armazenamento no Vault não for confirmado, inspecione as configurações do GitHub App e o Vault antes de
começar novamente; uma escrita desconhecida não é automaticamente repetida.

**Alternativa manual:**

1. **Registre o App** em [github.com/settings/apps](https://github.com/settings/apps)
   (ou o equivalente de sua organização).
   - **URL do webhook**: `https://<your deployment>/api/v1/webhooks/github-app`. Uma
     URL para cada instalação, e é por isso que o endereço público da implantação é
     um pré-requisito de configuração aqui em vez de algo lido em tempo de execução.
   - **Segredo do webhook**: gere um. Ele assina cada entrega de cada
     instalação deste App.
   - **Permissões**: `Metadata: Read-only`, além de acesso somente leitura ao que seus
     gatilhos disparam — `Issues` para issues e seus comentários, `Pull requests`,
     `Actions` para execuções de fluxo de trabalho, `Contents` para versões e pushes. Nada
     mais é lido.
   - **Assinar eventos**: aqueles que seus gatilhos usam — `Issues`,
     `Issue comment`, `Pull request`, `Workflow run`, `Release`, `Push`.
2. **Gere uma chave privada** na mesma página e baixe o PEM.
3. **Armazene todos os três no cofre** como um segredo **GitHub App** — o ID do App, a
   chave privada e o segredo do webhook. Um por organização, visível à organização: o
   caminho de entrega o lê por organização e se recusa a adivinhar entre dois.
4. **Instale o App** nos repositórios que você quer, a partir da aba *Install App* do App.
   Isso, e somente isso, é aquilo a que a implantação pode ter acesso.
5. **Conecte-o** — o botão *Conectar* do portal, que pede o
   **id de instalação**. O GitHub o coloca no fim da URL da
   própria página de configurações da instalação
   (`…/settings/installations/<installation id>`). Não é um segredo: ele viaja
   em cada entrega, e é o que diz à plataforma a qual concessão uma entrega
   pertence.

A etapa 5 é aquela sem equivalente no caminho OAuth, porque um App não tem
fluxo de consentimento para executar. Conectar gera um token de instalação de imediato — não
para manter, mas para provar que o ID do App, a chave privada e o id de instalação concordam.
Um id digitado errado, ou um PEM que perdeu suas quebras de linha no caminho para o formulário, é
recusado ali em vez de descoberto depois como entregas que silenciosamente não correspondem a
nada. É também o único momento em que a chave pode ser verificada de todo: o cofre
nunca mostra um segredo armazenado novamente.

Criar um gatilho então escolhe um repositório da instalação e não registra
nada.

!!! tip "Desligando-o"

    Desativar a conexão para que entregas sejam correspondidas de todo — concessões que
    estão desligadas não são candidatas. Esse é o toggle de desligamento para toda a
    instalação, sem tocar no GitHub.

### Quando uma entrega chega { #when-a-delivery-arrives }

Uma URL, de modo que o caminho não referencia nada. O id de instalação no payload seleciona
as concessões às quais ele poderia pertencer, o segredo de webhook do App para aquela organização
verifica a assinatura, e o repositório e evento escolhem os gatilhos — **todos
eles**, não um. Dois gatilhos no mesmo repositório ambos disparam, que é o que
as predefinições convidam e o que uma URL por gatilho não pode fazer.

Uma entrega que não corresponde a nada responde `202` exatamente como uma que disparou
tudo. Uma assinatura que não verifica contra nenhum candidato é um `403`, de modo que
**Entregas Recentes** do GitHub mostra a quem quer que tenha configurado mal o App o que está errado.

### Qual escolher { #which-to-choose }

O App, a menos que você não possa registrar um. O caminho OAuth App é a alternativa de contingência para uma
implantação cuja organização GitHub não permitirá que alguém crie um App, e ele
não vai a lugar nenhum — mas um token que pode fazer push para cada repositório que um
administrador pode acessar, e nunca expira, é uma credencial grande para deter pelo
bem de ler issues.

## Uma receita GitHub (~5 minutos) { #a-github-recipe-5-minutes }

O caminho **GitHub (OAuth App)**, onde a plataforma adiciona um hook por repositório.
No caminho App não há nada para ligar: pule para
[Configurando o App](#setting-up-the-app-once-per-organization).

O GitHub assina suas próprias entregas, de modo que esta é a fonte mais rápida para ligar manualmente.
Uma predefinição registra o hook ela mesma; manualmente, crie o gatilho com fonte
**GitHub** primeiro, copie sua URL de webhook e segredo de assinatura, depois:

1. No repositório que você quer observar, vá para **Configurações → Webhooks → Adicionar webhook**.
2. **URL do payload** — cole a URL de webhook da caixa de diálogo do gatilho.
3. **Tipo de conteúdo** — escolha `application/json`. Não `application/x-www-form-urlencoded`:
   a assinatura cobre os bytes exatos que o GitHub envia, e a codificação de formulário os muda,
   de modo que uma entrega codificada em formulário não verifica contra nada e volta `403`.
4. **Segredo** — cole o segredo de assinatura.
5. **Quais eventos?** — escolha *Deixe-me selecionar eventos individuais* e marque aquele que o
   `event` do gatilho referencia; uma entrega de qualquer outro evento (lido do
   cabeçalho `X-GitHub-Event`) é descartada. Restrinja *quais* ações disparam com o
   filtro do gatilho.
6. **Adicionar webhook.** O GitHub envia um `ping`, que não é evento de nenhum gatilho, de modo que ele não
   disparará o agente — isso é esperado.

**Em que um gatilho GitHub pode disparar**, seu `event`, com o que dispara por padrão:

| `event` | Dispara em, a menos que `actions` diga o contrário | Também restringe por |
|---|---|---|
| `issues` (o padrão) | Uma nova issue (`opened`) | |
| `pull_request` | `opened`, `ready_for_review`, `review_requested` | `branches` (a base) |
| `issue_comment` | Um novo comentário (`created`) | `mention`, uma frase que ele deve conter como `@agent` |
| `workflow_run` | Uma execução terminada (`completed`) que falhou | `conclusions`, `branches` |
| `release` | Uma versão publicada | |
| `push` | Um push para uma branch | `branches` |

**De quem as issues o disparam.** Em um repositório público qualquer pessoa pode abrir uma issue, e
cada uma seria uma execução e uma página de texto de um estranho no prompt. Portanto, uma
issue, um pull request ou um comentário dispara apenas quando o GitHub chama seu autor de
`OWNER`, `MEMBER` ou `COLLABORATOR` do repositório — defina `authors` para `anyone` para
deixar todo mundo passar. Um bot nunca dispara um, e nem a conta com a qual o
gatilho foi conectado, de modo que um agente comentando por meio dela não pode se disparar.

Quando uma entrega é recusada, diagnostique-a na aba **Entregas Recentes** do GitHub no
webhook: ela mostra a requisição exata e a resposta. Um `403` ali é uma incompatibilidade de assinatura — quase sempre o segredo está errado ou o tipo de conteúdo não é
`application/json`.

## O contrato de payload para fontes entregues por relay { #the-payload-contract-for-relay-delivered-sources }

O GitHub é proprietário da forma de seu payload, e a de uma fonte consultada é lida pelo adaptador que
a lê — os filtros de um gatilho Gmail ou Outlook são correspondidos contra a própria mensagem,
de modo que não há contrato para você satisfazer.

Aquela que é sua é a fonte abrangente `webhook` — **API** nas caixas de diálogo.
Ela não tem **nenhum filtro**: uma entrega verificada dispara, e todo o corpo JSON é anexado
ao prompt. Use-a para qualquer coisa que nenhum portal cubra — observar um feed para o qual nenhum provedor
expõe uma API (uma página do LinkedIn, uma listagem de marketplace), ou qualquer ferramenta que possa
fazer POST — com qualquer relay que você escreva fazendo a observação.

Costumava haver uma fonte `email` aqui, e era esta vestindo um nome diferente:
ela renomeava dois campos de filtro e pedia que você executasse um relay — uma etapa de código Zapier ou Make,
um pequeno script — que assinava e postava JSON para nós, porque nada neste
produto podia receber correio. Ela foi removida pelo mesmo motivo que `linkedin` foi:
uma entrada de menu suspenso cujo nome promete uma integração que não existe. O Gmail
a substituiu como uma conta conectada real (acima), e uma caixa de correio alimentada por relay é a fonte **API**
com um exemplo documentado.

**Um e-mail alimentado por relay, como fonte do tipo API:**

```json
{ "from": "billing@acme.com", "subject": "Invoice #4021", "body": "…" }
```

Nada filtra naqueles nomes mais, de modo que todo o corpo chega ao prompt e
o agente o lê. Se você quer a *filtragem*, conecte a caixa de correio em vez disso.

## Assinando uma entrega você mesmo { #signing-a-delivery-yourself }

Para a fonte genérica `webhook` (e para testar a do GitHub manualmente), você assina a
requisição você mesmo. Duas armadilhas decidem se a assinatura verifica, porque ambas
mudam os bytes:

- **Assine os bytes que você envia, e somente aqueles.** `echo` anexa uma nova linha no final que
  é assinada mas pode não ser enviada, ou enviada mas não assinada; use `printf '%s'` e passe o
  corpo com `curl --data-raw` para que nada seja adicionado ou interpretado.
- **Não resserialize.** Assinar um dict e depois deixar seu cliente HTTP recodificá-lo
  produz bytes diferentes (chaves reordenadas, espaçamento diferente). Assine uma string e envie
  aquela *mesma* string.

=== "curl"

    ```bash
    SECRET='your-signing-secret'
    URL='https://api.example.com/api/v1/webhooks/triggers/webhook/<trigger_id>'
    BODY='{"hello":"world"}'

    SIG="sha256=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | sed 's/^.* //')"

    curl -sS -X POST "$URL" \
      -H 'Content-Type: application/json' \
      -H "X-Signature-256: $SIG" \
      --data-raw "$BODY"
    ```

=== "Python (httpx)"

    ```python
    import hashlib
    import hmac

    import httpx

    secret = b"your-signing-secret"
    url = "https://api.example.com/api/v1/webhooks/triggers/webhook/<trigger_id>"
    body = b'{"hello":"world"}'

    signature = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()

    # content=body sends these exact bytes. json=... would re-serialize and sign nothing.
    httpx.post(
        url,
        content=body,
        headers={"Content-Type": "application/json", "X-Signature-256": signature},
    )
    ```

Para a fonte `github`, o algoritmo é idêntico; apenas o nome do cabeçalho muda para
`X-Hub-Signature-256`.

**Assine a hora também, contra reproduções.** Uma assinatura somente do corpo não carrega hora, de modo que uma
entrega capturada poderia ser enviada novamente para sempre. Envie `X-Signature-Timestamp` (segundos Unix)
e assine `{timestamp}.{body}` em vez disso: uma entrega a mais de cinco minutos
de nosso relógio é recusada, e descartar o cabeçalho para reproduzi-la também falha, já que
a assinatura não cobre mais o corpo puro. Um remetente que não envia timestamp é
verificado como antes.

```bash
TS="$(date +%s)"
SIG="sha256=$(printf '%s.%s' "$TS" "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | sed 's/^.* //')"
curl -sS -X POST "$URL" -H 'Content-Type: application/json' \
  -H "X-Signature-Timestamp: $TS" -H "X-Signature-256: $SIG" --data-raw "$BODY"
```

## Zapier e Make não podem fazer isso sem uma etapa de código { #zapier-and-make-cannot-do-this-without-a-code-step }

!!! warning "Nenhum dos dois tem uma ação HMAC"

    Suas etapas padrão "POST para um webhook" enviam o corpo mas não podem assiná-lo, de modo que
    cada entrega chega não assinada e é recusada `403`. Reserve uma hora com uma
    etapa de código, não cinco minutos de cliques.

É tentador recorrer a uma ação de webhook sem código no Zapier ou Make. Você tem
que adicionar sua **etapa de código** (*Code by Zapier* do Zapier, módulo *Custom JS / functions* do Make), calcular o
HMAC `sha256=<hex>` sobre o corpo exato que você está prestes a enviar, e definir o
cabeçalho `X-Signature-256` a partir dele.

Isso funciona, mas seja honesto sobre o custo: é aproximadamente uma hora com uma etapa de código, não
cinco minutos de cliques. Se você está apenas provando o gatilho de ponta a ponta, assine uma requisição
manualmente com o trecho acima primeiro.

## Testando localmente { #testing-locally }

!!! tip "Experimente *Executar agora* antes de configurar um provedor"

    Ele dispara qualquer um dos tipos de gatilho uma vez, sob demanda, sem assinatura e nenhum
    webhook envolvido — a forma mais rápida de confirmar que o agente, seu prompt e seu
    orçamento se comportam.

Em um laptop, `PUBLIC_BASE_URL` assume `http://localhost:8000` por padrão, de modo que a URL que a caixa de diálogo
lhe entrega é inacessível a partir do GitHub ou de qualquer relay hospedado — eles não podem ver sua máquina.
Duas formas de passar por isso:

- **Apenas use Executar agora.** *Executar agora* dispara qualquer um dos tipos de gatilho uma vez sob demanda — um
  agendamento dispara uma vez extra com sua cadência intocada, e um **gatilho de evento dispara
  também**, como um disparo de teste manual: o agente executa seu prompt base com **nenhum contexto de entrega,
  nenhuma assinatura e nenhum webhook envolvido**. É a forma mais rápida de confirmar que o agente, seu
  prompt e seu orçamento se comportam sem nenhum provedor configurado de todo. Um gatilho inativo (pausado)
  é respeitado — *Executar agora* não faz nada a um. Sua única lacuna é que ele não testa o caminho de assinatura ou um payload real, de modo que não pegará um segredo errado ou um
  campo mal nomeado.

- **Exponha a porta com um túnel** quando você quer testar o caminho real do webhook. Aponte
  um túnel para a API, defina `PUBLIC_BASE_URL` para o endereço público do túnel, e **crie
  o gatilho depois disso** — a URL é construída a partir de `PUBLIC_BASE_URL` no momento da leitura, de modo que um
  gatilho criado antes da mudança ainda entregaria uma URL `localhost`.

  ```bash
  cloudflared tunnel --url http://localhost:8000
  # then set PUBLIC_BASE_URL to the printed https URL, restart the API,
  # and create the trigger
  ```

  Aponte o provedor (ou seu script de assinatura) para a URL do túnel e a entrega chega a
  sua máquina como qualquer uma hospedada.

## Resumo { #recap }

- Um gatilho de evento usa uma **URL** e um **segredo de assinatura**. A URL é sua identidade;
  o segredo é uma credencial. A substituição de segredo Linear requer um novo gatilho.
- A assinatura é um `HMAC-SHA256` sobre os **bytes brutos exatos**, no esquema de cada provedor,
  e é o que torna uma entrega autêntica em vez de meramente endereçada
  corretamente. Use o mesmo segredo de assinatura no provedor e no AgenticOS.
- Uma resposta de sucesso (`202`, ou `200` para Linear) significa **aceita**, não terminada. Leia a execução em Atividade.
- **As caixas de correio, arquivos e calendários são consultados**, de modo que não têm URL e nenhum
  segredo de todo — conecte a conta e essa é a configuração.
- Um filtro de remetente dispara apenas em correio que o domínio do remetente assinou.
- A hora do dia de um agendamento é lida em seu fuso horário, o seu por padrão.
- Em um laptop, recorra a **Executar agora** antes de recorrer a um túnel.


Conexões integradas Google, Microsoft, Slack e IMAP também funcionam aqui. Veja [integrações integradas](integrations.md) para configuração, seleção de conta, capacidades, operações de fluxo de trabalho, sincronização de conhecimento e feeds duráveis de mudanças.
