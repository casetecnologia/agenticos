---
source_sha: "a83ebca2217b"
---

# Proteção de dados { #data-protection }

Onde os dados pessoais ficam em uma implantação, o que sai dela e sob qual
configuração, quais controles existem no código com um teste por trás deles, e
quais ainda são questões abertas. Escrito para a pessoa que responde a uma revisão
de proteção de dados de uma implantação — um DPO, um oficial de segurança, um
operador — e mantido honesto sobre a diferença entre o que o software pode fazer e
o que uma implantação realmente decidiu.

!!! warning "Uma página não é conformidade"

    Nada aqui é evidência de que uma implantação cumpre o GDPR. A base de código é
    implantável dentro de um ambiente em conformidade; se uma *está* em conformidade
    depende dos provedores configurados, da retenção decidida, dos acordos assinados
    e do operador que a executa. Cada condição desse tipo é nomeada abaixo como algo
    a obter e verificar, nunca presumido.

O inventário de capacidades também inclui o override selecionável por conversa do agente de codificação de desktop, mesmo quando a especificação (spec) publicada não tem vínculo de agente de codificação ou usa uma sandbox. Essa linha descreve uma rota possível, não evidência de que ela foi usada.

Sua exportação de dados pessoais inclui as mensagens que você escreveu em salas. Ela omite mensagens de outras pessoas e agentes naquelas salas. Depois que a retenção remove uma sala, um revisor ainda pode ver horários e configuração de execuções. A conversa registrada da sala permanece oculta.

Exportações de dados pessoais incluem nomes de arquivos e patches de tarefas de codificação das conversas na exportação; seu payload JSON conta para o limite de tamanho da pré-verificação. Encerrar o vínculo à organização remove as conexões de codificação daquela pessoa na mesma transação. Entrar de novo exige uma nova conexão e consentimento novo; não pode reviver a concessão anterior.

Exportações de dados pessoais também incluem quadros privados de tarefas, seus valores de registro, histórico de mudanças retido e esquemas de colunas, além das revisões de acesso das suas rotinas, com a configuração de cada ferramenta. Esses payloads JSON contam para o limite de tamanho da pré-verificação da exportação. Tabelas de tarefas compartilhadas de projeto, grupo e organização não são incluídas apenas porque a pessoa criou uma tarefa nelas.

Exportações de dados pessoais mostram chamadas de ferramenta como uma pessoa fora da configuração do agente as vê no chat: uma chamada que seu agente oculta é deixada de fora, e uma chamada mascarada mantém seu nome e argumentos sem seu resultado. A organização ainda pode ter acesso à chamada inteira por meio do manifesto da execução quando responde a uma solicitação de acesso. Veja [Chamadas de ferramenta ocultas](governance.md#hidden-tool-calls).

## O que sai por padrão { #nothing-leaves-by-default }

Uma implantação nova mantém tudo em seu próprio PostgreSQL e em seu próprio disco
ou no armazenamento de objetos com o qual é configurada. Ela não envia prompts,
conversas ou documentos para lugar nenhum. Cada salto externo é uma linha ou uma
configuração que alguém adiciona depois: um perfil de modelo referenciando um provedor,
uma coleção escolhendo um analisador ou um provedor remoto de embedding (que então
recebe os trechos do documento), um método de busca em uma especificação, um token
do Logfire, um servidor MCP, um bot de canal. Remova a linha e o salto não existe mais.

Um relatório está ligado por padrão e não carrega conteúdo: [diagnósticos da
implantação](#deployment-diagnostics) enviam saúde da instalação, contagens
grosseiras de uso, contagens de execuções, trabalhos e ingestões com falha por
categoria fechada, e um sinal pseudônimo de atividade para um coletor. Uma
implantação que quer **nenhum contato de saída** define `DIAGNOSTICS_ENABLED=false`.

Por isso uma implantação que quer **nenhum terceiro na cadeia** se configura dessa
forma e o software coopera:

| Preocupação | A resposta local |
| --- | --- |
| O modelo de chat | Um perfil `ollama` ou `litellm` — sem chave, apontado para um endpoint que você hospeda. Qualquer um dos 28 provedores com um `base_url` também aceita um gateway seu |
| Análise de documentos | `pymupdf`, o padrão, executa no worker. O OCR do LiteParse executa no worker também, ou em um servidor OCR que você registra como uma conexão de serviço. LlamaParse é uma escolha por coleção que precisa de uma chave do cofre; sem uma, nada é analisado fora do local. Docling é uma escolha por coleção que envia documentos para um Docling Serve que você registrou como uma conexão de serviço, em sua própria rede |
| Embeddings | Um Ollama que você hospeda, ou um gateway compatível com OpenAI que você escolhe, registrado como uma conexão de serviço sob Knowledge → Integrations e escolhido por coleção como o provedor `ollama` ou `openai_compatible`. Um Ollama não tem chave e é o único provedor que uma coleção com escopo de aplicativo pode usar; um gateway pode ficar fora da implantação |
| Rastros | Deixe `LOGFIRE_TOKEN` não definido e não vincule nenhum token `observability` a uma especificação ou a um ambiente. Execuções ainda registram um id de rastro localmente |
| Busca, navegação, memória, ferramentas | Não vincule nenhum segredo `search`, nenhuma capacidade `web_fetch` ou `browser_use`, nenhuma conexão MCP. O navegador web pode ficar quando cada site que ele pode abrir está em `allowed_domains` e seus passos vão para um modelo que você hospeda |
| E-mail | Seu próprio relé SMTP |
| Fala, imagens e vídeo | Para fala para texto, um Whisper que você hospeda, registrado como uma conexão de serviço `speech` e nomeado pelo padrão de fala para texto da organização ([um servidor auto-hospedado](ml-services.md#a-self-hosted-server)): agentes e bots de canal que não nomeiam um par próprio o herdam, enquanto um que nomeia o par de um fornecedor ainda envia para lá. Sem um, mantenha o ditado em `off` ou `browser` e bots de canal desligados. Para geração de fala e vídeo, nenhuma capacidade `text_to_speech` ou `video_generation`. Para imagens, um perfil em um provedor que você hospeda, ou nenhum perfil desse tipo |

Com ditado do dispositivo no [aplicativo iPhone](mobile.md), o iOS reconhece a fala no telefone quando suportado. Caso contrário, o iOS pode enviar áudio para a Apple com sua permissão. A implantação recebe o texto quando você envia a mensagem.

Embeddings incluídos: o catálogo informa OpenRouter e OpenAI, que uma coleção
acessa com uma chave do cofre, e `ollama`, que uma coleção acessa em uma conexão
de serviço — uma linha informando um servidor que a organização ou a implantação
executa. Uma coleção em `ollama` envia seus trechos e consultas para nenhum lugar
além daquele host, e não paga ninguém. Uma implantação que deve manter documentos
em seu próprio hardware cria cada coleção ali.

O provedor personalizado `openai_compatible` também acessa um gateway por meio de uma conexão, e esse gateway pode estar fora da implantação: cada trecho e consulta vai para onde seu endereço aponta, com uma chave do cofre da organização se a conexão tiver uma. O [relatório de proteção de dados](#verifying-one-deployment) lista as conexões como **Service connections (Conexões de serviço)**, com uma coluna **Vault key (Chave do Vault)** que diz se cada uma envia uma credencial.

## Quem é responsável pelo quê { #who-is-responsible-for-what }

| Parte | Papel | O que isso significa aqui |
| --- | --- | --- |
| A organização que o implanta (uma cidade, uma empresa) | **Controlador** | Decide finalidades, retenção, a quais provedores um agente pode ter acesso, e assina os acordos com eles |
| Vstorm, como autora do software | **Nenhum dos dois**, para uma implantação auto-hospedada | O código executa em sua infraestrutura. A Vstorm nunca vê seus prompts, conversas ou documentos. Enquanto o coletor padrão estiver em uso, que a Vstorm opera, ele recebe [diagnósticos da implantação](#deployment-diagnostics); com `DIAGNOSTICS_ENABLED=false` ou seu próprio coletor ele não recebe nenhum |
| Vstorm, se ela opera a implantação para você | **Operador** | Um acordo de processamento de dados é um contrato entre nós, não uma configuração. Ele tem de existir antes que o primeiro agente seja publicado |
| Um provedor de modelo, embedding, análise, busca ou observabilidade | **Suboperador**, escolhido por configuração | A plataforma registra _qual_ provedor e _qual_ endpoint cada agente usa. Sua localização, retenção e termos de treinamento são deles, e são verificados por implantação |

A plataforma não treina nem ajusta nada. Ela envia prompts, documentos e resultados
de ferramentas para os provedores que uma implantação configura e armazena o que
volta. Se um provedor usa tráfego de API para treinamento é uma propriedade da
conta e dos termos do provedor, e a lista de verificação no final pede a declaração
em vez de presumir isso.

## Onde os dados pessoais vivem { #where-personal-data-lives }

Tudo abaixo está no próprio PostgreSQL da implantação, em seu próprio disco, ou em
um serviço que a implantação escolheu. Cada tabela de propriedade da organização
carrega um `organization_id`; uma linha filha — uma mensagem, um anexo, uma
avaliação — é delimitada por meio da conversa ou do usuário do qual ela pende, e
lê-la passa pela verificação do pai.

### O banco de dados { #the-database }

O teto agregado é verificado dentro do savepoint da mutação, sob um bloqueio da organização, antes da confirmação. Uma escrita acima do limite desfaz seu registro e cada cópia retida, inclusive uma linha de lote; linhas restantes do lote são relatadas como recusadas. Reprodução de recibo, escritas inalteradas, leituras e exclusão permanecem disponíveis após um limite ser reduzido. A retenção libera os bytes que remove. O limite contabiliza os bytes de payload JSONB armazenados no PostgreSQL por organização em registros, histórico, recibos e outbox; a sobrecarga física de tabela/índice é separada.

O progresso de integração armazena apenas um identificador de passo permitido e data/hora de atualização em `organization_members`, ao lado da conclusão registrada. Ele não contém rascunhos de formulário nem campos pessoais adicionais. Pessoas já autorizadas a listar os membros de uma organização podem ler seu progresso de vínculo naquela lista. O progresso não é inferido a partir de conteúdos existentes do perfil.

| Armazenamento | Detém | Dados pessoais nele | Finalidade |
| --- | --- | --- | --- |
| `users`, `sessions`, `organization_members` | Contas e logins | E-mail, nome, avatar, senha com hash ou o id da conta Google, hash do token de atualização, endereço IP e agente de usuário por sessão; o que a pessoa contou aos agentes sobre si mesma — idioma do console, fuso horário, papel, no que trabalha, horário de trabalho — e as primeiras mensagens escritas para seu chat vazio | Autenticação e autorização; o que é contado a cada agente sobre a pessoa; o papel e o fuso horário, mostrado como a hora local da pessoa, no cartão que outros membros de sua organização abrem (`GET /people/{user_id}`) |
| `oidc_usernames` | Os nomes de usuário do provedor de identidade, registrados enquanto `MATRIX_OIDC_HOMESERVERS` está definido e mantidos depois que é limpo | Cada `preferred_username` que um login OIDC carregou, exatamente como enviado, e a conta que ele referencia. Um nome que duas contas apresentaram, ou que seu detentor parou de usar, mantém sua linha sem conta; excluir a conta deixa o nome da mesma forma, para que ele nunca vincule a conta Matrix de outra pessoa. A exportação de dados pessoais inclui o nome que a conta detém | Vincular um remetente Matrix à sua conta sem `link` ([Matrix](channels.md#matrix)) |
| `browser_sign_ins` | Os logins mantidos de uma pessoa em sites, para o navegador web | O site, a organização, quando foi usado pela última vez, e a própria sessão (cookies e o `localStorage` do site) selada por meio do cofre sob o próprio escopo da pessoa | Iniciar uma navegação posterior que atua por ela já com login feito. A exportação de dados pessoais lista os sites, nunca a sessão |
| `user_statuses` | O Focus ou Away que uma pessoa definiu no console | Por pessoa e organização: o estado, quando ele termina e a linha de texto que ela escreveu com ele, até 100 caracteres. Colegas naquela organização o veem até ele terminar. Um status encerrado permanece até o próximo substituí-lo, ou a conta ou a organização ser excluída | Contar aos colegas quando não interromper |
| `coding_accounts` | Conexões pessoais Claude Code/Codex | Organização, proprietário, rótulo da conta, geração de consentimento e chave de API selada para o usuário ou par de tokens do ChatGPT | Exportação de metadados apenas para o proprietário; um contêiner descartável por tarefa; desconectar remove a concessão da plataforma, não a concessão do provedor |
| `conversations`, `messages`, `tool_calls` | Cada chat em cada superfície | O texto que as pessoas escreveram, as respostas e o raciocínio do modelo, argumentos e resultados de ferramentas, um resumo contínuo de fios longos | A função central do produto; histórico ao qual a pessoa volta |
| `content_reports`, `member_blocks` | [Mensagens relatadas](governance.md#reported-messages) e os bloqueios que membros definem | O relator, o autor ou agente relatado, o motivo, a nota do relator, os primeiros 500 caracteres da mensagem (mantidos depois que ela é removida), quem decidiu e quando; para um bloqueio, quem bloqueou quem. Excluir qualquer conta exclui o bloqueio. Excluir o relator exclui seus relatos | Moderação do que membros e agentes escrevem |
| `coding_task_changes` | Uma tarefa de agente de codificação em `edit` em uma conversa | Arquivos alterados, patch de exibição e uma cópia base64 sem perdas do patch limitado (até 256 KiB antes da codificação), impressões digitais de arquivos, referência original do workspace, isolamento de captura, reserva de trabalho de reversão, hora da tentativa, caminhos de falha e data/hora de sucesso | O diff da tarefa e reversão segura; ler com acesso à conversa, reverter com acesso atual de edição |
| `voice_calls` | Cada conexão de uma [chamada de voz](voice.md) | O id de usuário de quem chama (nenhum para um visitante), o agente, execução, conversa e embed ao qual ela pertenceu, o provedor e modelo, o id de chamada do provedor, o id da chave do cofre com a qual ela foi mantida, o worker que a detém, seu heartbeat, horas de início, fim e desligamento, seu custo, segundos e contagem de acertos de barreira de proteção. **Não há áudio nem transcrição** — as palavras da chamada são linhas comuns em `messages`, cada uma marcada com um `turn_id` e, quando quem chama falou por cima dela, `interrupted` | Desligar uma chamada cujo processo morreu, e contar os minutos mensais de chamada da organização |
| `chat_files` | Anexos a uma mensagem | Nome de arquivo, tipo, tamanho, o texto extraído (`parsed_content`) e o caminho dos bytes no disco | Responder sobre um arquivo |
| `generated_media` | Uma linha por imagem, clipe de fala ou vídeo que um agente gerou | A organização, a conversa em que foi feito onde a execução tinha uma, o nome do arquivo, caminho de armazenamento e tamanho — **não seu conteúdo**, que é um arquivo sob `MEDIA_DIR` | Contar a mídia gerada de cada organização contra sua cota, e excluí-la com sua conversa ou após seu período de retenção |
| `context_files` | Conhecimento permanente que um construtor escreveu para agentes | O que quer que o autor colocou ali — e ele chega ao prompt literalmente. Veja [Arquivos de contexto](context.md) | Instruções e fatos que um agente deve sempre saber |
| `datasets`, `dataset_cases` | Casos de teste para avaliações | Perguntas e respostas copiadas de conversas quando alguém escolheu "Add to dataset", o comentário de uma resposta avaliada negativamente como a nota do caso, e o que quer que um arquivo importado detivesse. Credenciais são mascaradas antes que um caso seja armazenado. Cada caso também registra de quem são as palavras que ele detém — quem perguntou, quem escreveu cada turno anterior, de quem é o comentário que é sua nota — o que nunca é mostrado nem exportado e vive mais que a conversa. Apagar a pessoa que perguntou anonimiza o caso em cada versão que o detém; apagar qualquer outra pessoa cujo turno ou comentário ele manteve substitui aquele turno e a resposta do agente a ele, e limpa aquela nota. Veja [Conjuntos de dados](datasets.md#personal-data) | Testar se um agente melhorou |
| `spec_proposal_hunks`, `skill_proposals`, `context_proposals`, `authoring_requests` | As mudanças propostas do assistente de autoria e seus relatórios | Citações, até 600 caracteres cada, das execuções que ele leu: o que as pessoas perguntaram, o que o agente respondeu, e os comentários deixados com uma avaliação. Apagar uma pessoa remove as citações de suas execuções, e as citações de seus comentários nas execuções de outras pessoas. Veja [Assistente de autoria](authoring.md#every-quote-is-checked) | Mostrar por que o assistente propôs uma mudança |
| `skill_improvement_runs` | Uma sessão melhorando uma skill compartilhada | Quando o Improve do próprio agente entregou a skill, o que ele encontrou: os problemas e citações das execuções que leu. Apagar uma pessoa remove todas as citações entregues de uma sessão quando elas citam uma das execuções daquela pessoa | Iniciar o Improve de uma skill a partir do que o Improve de um agente encontrou |
| `improvement_search_variants` | Variantes das instruções de um agente ou do corpo de uma skill que uma busca Improve tentou | As instruções de cada variante e o motivo para ela, escritas por um modelo a partir das perguntas de treinamento e respostas de referência do conjunto de dados, para que possam repetir o que um caso detém, e sua pontuação. Apagar uma pessoa cujas palavras estão naquele conjunto de dados esvazia o texto de cada variante de cada sessão nele e mantém as pontuações. Também esvazia as edições que o vencedor de uma busca trouxe para **Alterações** e o texto que sua verificação executou, mantendo o lugar de cada edição e as pontuações e veredito da verificação, e uma sessão ainda aberta naquela busca fica desatualizada. Para a busca de um agente, texto gerado também sai das cópias Undo de edições aceitas, e um lote aberto de Alterações é fechado para que edições apagadas não possam ser aceitas nem desfeitas. Texto que uma pessoa já levou para o rascunho de um agente, uma skill ou uma versão é seu próprio e permanece | Escolher o texto que uma busca Improve traz para **Alterações** |
| `improvement_iterations` | Uma tentativa de uma sessão Improve | O que a pessoa que pediu a tentativa contou ao seu auxiliar (`note`). Apagar uma pessoa limpa as notas das sessões que ela iniciou ou continuou por último | Contar ao auxiliar o que tentar em seguida |
| `rag_model_calls` | Requisições e respostas do modelo RAG, até 16 MiB por troca | Texto de documento, imagens, consultas, prompts, vetores, resultados e uso do modelo. O período de retenção de Execuções se aplica. Excluir uma execução ou documento de origem vinculado remove suas chamadas. | Inspecionar atividade e falhas do modelo. A lista omite o payload. Abri-lo verifica organização, `runs:view` e acesso à base de conhecimento associada. |
| `knowledge_searches`, `knowledge_gap_topics`, `knowledge_gap_members` | Cada busca de conhecimento que um agente fez em uma execução, e as falhas agrupadas em tópicos | A consulta que o agente formulou a partir da pergunta de alguém, as bases de conhecimento buscadas e quão perto estava a passagem mais próxima. Uma busca é mantida, acerto ou falha, enquanto sua execução existir, para que a classe de execuções da [retenção](governance.md#retention) a alcance. Um tópico não copia nenhuma pergunta: ele detém uma média vetorial de suas perguntas e lê todo o resto das buscas. Seu único texto é o rascunho que um modelo ou uma pessoa escreveu para ele, verificado quanto a dados pessoais e quanto a números repetidos das perguntas antes que possa ser adicionado à base de conhecimento, e ele registra quem o adicionou, com qual documento. Um documento adicionado a partir de um tópico permanece na base de conhecimento quando uma pessoa cuja pergunta o moldou é apagada, porque uma pessoa confirmou o que ele diz. Veja [Lacunas de conhecimento](knowledge-gaps.md#personal-data) | Mostrar quais perguntas a base de conhecimento não conseguiu responder |
| `knowledge_gap_classifications` | Cada resposta que um modelo leu para lacunas de conhecimento, com seu veredito | Qual resposta, para qual base de conhecimento, o veredito, o motivo de uma frase do classificador e sua execução. Ele vai com a conversa da resposta; o motivo é limpo quando a pessoa que perguntou é apagada, a menos que a execução da resposta tenha sumido. Uma pergunta lida de uma resposta como uma lacuna é uma linha de `knowledge_searches` detendo a pergunta da pessoa. Veja [Lacunas de conhecimento](knowledge-gaps.md#answers-and-comments) | Não pagar duas vezes para ler a mesma resposta |
| `knowledge_gap_eval_classifications` | Cada resposta de avaliação com falha que uma sessão de melhoria fez um modelo ler para lacunas de conhecimento, com seu veredito | Qual execução de resposta, para qual base de conhecimento, o veredito, o motivo de uma frase do classificador e sua execução. Ele vai com a execução da resposta, e quando as cópias do caso em resultados de avaliação são apagadas. Uma pergunta lida de tal resposta como uma lacuna é uma linha de `knowledge_searches` detendo a pergunta do caso, que vai com eles. Veja [Lacunas de conhecimento](knowledge-gaps.md#answers-and-comments) | Não pagar duas vezes para ler a mesma resposta |
| `run_skill_uses` | Quais skills cada execução usou, e por qual agente | Não há texto: os ids da execução, do agente, da skill e da versão da skill, e como a skill foi usada (aberta, arquivos lidos, um caminho em sua pasta de workspace nomeado). Ele vai com sua execução, para que a classe de execuções da [retenção](governance.md#retention) o alcance. Veja [Skills](skills.md#which-skills-an-answer-used) | Mostrar quais agentes usam uma skill, e ler a evidência de uma skill |
| `case_scores` | O que a classificação encontrou sobre a resposta de uma execução a um caso | Uma cópia da resposta que ela classificou, até 8.000 caracteres; os motivos do juiz avaliador e as citações que ele não conseguiu encontrar na resposta; a decisão de revisão e nota de uma pessoa, e quem a deu. As decisões que uma pessoa deu, e as respostas mantidas de suas execuções, voltam em sua exportação (`GET /me/data/export`); apagar a pessoa limpa aquelas respostas, com os motivos e citações que podem repeti-las. A resposta de um visitante em uma superfície que a pessoa publicou não é dela, e não é exportada para ela nem apagada com ela. Credenciais são mascaradas antes que uma pontuação seja armazenada, e a resposta é mostrada apenas a um leitor que pode ver o agente que a deu. Veja [Conjuntos de dados](datasets.md#personal-data) | Decidir se a resposta de um agente passou |
| `eval_runs`, `eval_run_arms`, `eval_run_cases` | O que um agente respondeu a cada caso de uma execução de avaliação | A resposta e os argumentos de cada chamada que ele fez — portanto o que quer que o caso perguntou, e, para um caso respondido a partir de uma gravação, o que a conversa da qual ele foi tirado retornou; a especificação em rascunho que uma execução congelou. Excluído com sua execução, e uma execução com seu agente ou conjunto de dados. Apagar a pessoa da qual um caso foi tirado, ou cujo turno ele detinha, limpa as respostas e chamadas registradas para ele, corta os manifestos das execuções do agente e do juiz avaliador para o que a especificação decidiu, e limpa os argumentos das chamadas que aquelas execuções retiveram; as próprias execuções permanecem. Veja [Execuções de avaliação](evals.md#what-a-run-keeps) | Comparar as versões de um agente |
| `case_generations`, `case_proposals` | Rascunhos do gerador de casos, esperando uma decisão | Paráfrases de perguntas que pessoas fizeram a um agente, passagens de seus documentos, e os links de volta para eles. Credenciais são mascaradas antes que um rascunho seja armazenado. Uma decisão exclui o rascunho. Veja [Conjuntos de dados](datasets.md#generating-cases) | Propor casos de teste que uma pessoa aceita ou dispensa |
| `case_key_drafts` | Chaves que o extrator de chaves listou da resposta de referência de um caso, esperando uma pessoa | Rótulos e valores copiados da resposta de referência, e a execução que os listou. Excluído uma vez usado ou dispensado, substituído pelo próximo rascunho para o caso, excluído com seu conjunto de dados, e excluído quando seu caso é anonimizado. Um rascunho sobre o qual ninguém age é excluído pelo trabalho diário `expire-case-key-drafts` 7 dias após ter sido solicitado. Como quer que seu rascunho vá, a execução do extrator esquece a resposta de referência e mantém apenas seu custo. Veja [Conjuntos de dados](datasets.md#checks) | Preencher a verificação de chaves de um caso |
| `key_coverage_reports` | Quais das chaves de um conjunto de dados nenhuma das fontes de um agente detém, um relatório por agente e conjunto de dados | Rótulos de chaves, um veredito para cada um, os nomes das fontes que o detêm, uma frase sobre o porquê que pode citar uma fonte, e a execução que o julgou. Nunca o valor de uma chave. Substituído pelo próximo relatório para o par, e excluído com o agente, sua versão ou o conjunto de dados. Veja [Conjuntos de dados](datasets.md#key-coverage) | Mostrar quais fatos um agente não consegue encontrar |
| `artifacts`, `artifact_versions` e seus arquivos | Páginas que agentes publicaram — relatórios, painéis | O que quer que a página mostre, que a execução construiu a partir do que podia ler; o proprietário, a execução que escreveu cada versão e, quando um está ligado, a chave do link público, suas configurações (uma senha como um hash bcrypt) e com que frequência ele foi aberto — uma contagem e um horário, nada sobre o visitante. Veja [Apps](artifacts.md) | Compartilhar um resultado sob um link estável |
| `virtual_table_records`, `virtual_table_record_history`, `virtual_table_receipts`, `virtual_table_outbox` | As linhas de uma [Virtual Table](virtual-tables.md) e a trilha de cada mudança nelas | O que quer que a organização colocou em suas células, que pode ser dado pessoal. Os valores atuais (registros); o registro inteiro em uma criação e uma exclusão e apenas as células que mudaram em uma atualização (histórico); o registro inteiro como uma escrita com chave o retornou, ou um resultado de lote incluindo detalhes de recusa (recibos); os ids e id externo de cada registro criado (outbox, nenhum valor). Uma exclusão de registro remove apenas a linha atual: histórico e recibos mantêm os valores até a varredura diária de retenção removê-los, recibos após 24 horas, linhas de outbox despachadas após 3 dias e histórico após 365 dias, todas configurações da implantação. Excluir uma conta remove seus recibos e remove sua referência como ator no histórico; remover um grupo, um projeto ou uma conta expurga a tabela do quadro de tarefas dele com seus recibos de registro e lote. A atualização apaga resultados de lote mais antigos sem uma associação de tabela recuperável, retendo chaves até a expiração para impedir escritas repetidas (veja [Novas tentativas seguras](virtual-tables.md#safe-retries)); excluir a organização remove todas as quatro tabelas | Registros tipados para agentes e fluxos de trabalho, novas tentativas seguras de uma escrita, e a entrega de um registro criado |
| `record_comments` | Comentários em um [registro de tabela](virtual-tables.md#comments) e suas respostas | O Markdown que seu escritor digitou, que pode deter dado pessoal; o membro como o qual ele foi escrito e quem ou o que o escreveu, pelo nome; os nomes dos membros que ele mencionou. Legível por qualquer um que pode ver a tabela. Comentários são excluídos junto com seu registro, sua tabela e sua organização. Excluir uma conta mantém o que ela escreveu, mas referencia um ex-membro como o escritor, aqui como em registros e seu histórico, e a retira das menções dos comentários; um nome digitado no texto de um comentário permanece | Discutir um registro onde seus leitores trabalham |
| `virtual_table_triggers`, `virtual_table_trigger_revisions`, `table_trigger_admissions` | Os [gatilhos](virtual-tables.md#triggers) de uma tabela, cada configuração que cada um já teve, e o que cada um decidiu sobre um registro criado | O membro como o qual um gatilho executa; seus valores de filtro e chaves de mapeamento, que podem deter dado pessoal se um construtor digitou algum (um filtro em um endereço de e-mail). Uma decisão detém um status, um motivo grosseiro e a execução que ela iniciou, nunca os valores do registro. Nenhuma classe de retenção os varre: eles são excluídos junto com sua tabela e gatilho, e excluir uma conta a remove do campo de membro, após o que o gatilho não inicia nada | Executar um fluxo de trabalho quando um registro é adicionado |
| `artifacts`, `artifact_versions` e seus arquivos | Páginas que agentes publicaram — relatórios, painéis | O que quer que a página mostre, que a execução construiu a partir do que podia ler — ou, para uma página vinculada a dados de tabela, suas consultas de página (tabela, filtros, ordenação, limite e colunas, cada um resolvido para ids) com os próprios registros lidos no momento da visualização com o acesso do proprietário da página e nunca armazenados na página; por versão, quem a publicou e o consentimento do proprietário para compartilhar seus dados (uma impressão digital das consultas, o vínculo do proprietário e quando) e o consentimento de dados públicos da página (quem o confirmou, o vínculo do proprietário, quando); a linha da organização detém o toggle `public_live_data`; o proprietário, a execução que escreveu cada versão e, quando um está ligado, a chave do link público, suas configurações (uma senha como um hash bcrypt) e com que frequência ele foi aberto — uma contagem e um horário, nada sobre o visitante. Veja [Apps](artifacts.md) | Compartilhar um resultado sob um link estável |
| `agent_memory_files` | Notas que um agente escreveu sobre uma pessoa ou um chat em grupo | O que quer que o agente decidiu que valia a pena lembrar, com chave para `person:<user_id>` ou uma sala de chat | Continuidade entre conversas |
| `memory_claims`, `memory_scope_state` | Fatos, preferências e decisões que um agente registrou, e a contabilidade de cada escopo de memória | A afirmação e seu assunto, quem a disse, a execução e conversa de onde ela veio e, para uma decisão, a situação, a escolha e seus resultados — com chave para `person:<user_id>`, uma sala de chat, um projeto ou a organização. `memory_scope_state` detém apenas a revisão de um escopo e quando ele foi consolidado pela última vez | Continuidade entre conversas |
| `memory_objects`, `memory_claim_revisions`, `memory_claim_evidence`, `shared_memory_notes` | Identidades de negócio, memória datada e notas explicitamente publicadas | Nomes e identidades de objetos, status de afirmação e mudanças de validade, até 300 caracteres de uma mensagem verificada de usuário por entrada de evidência, e cópias revisadas de notas. A evidência segue a exclusão de sua mensagem ou afirmação e uma nota compartilhada segue a exclusão de sua fonte pessoal | Memória pessoal, de grupo e de organização auditável |
| `memory_mail_sources`, `memory_mail_events` | Evidência verificada de fluxo de trabalho | Referência de entrega, autoridade da fonte, trecho aceito e data/hora. Novas observações do Gmail exigem autorização atual da caixa de correio. Trechos e fatos armazenados seguem regras de acesso, retenção e exclusão de memória. Remover a exposição do fluxo de trabalho remove evidência dependente e deixa afirmações publicadas independentemente. | Histórico de prazos e mudanças da Inbox |
| `personal_context_cache` | Checkpoints privados e reconstruíveis de índice de trabalho por vínculo | Citações vinculadas à fonte, resumos limitados, marcadores de exclusão e uma impressão digital de leitura; verifica de novo o acesso à fonte antes de reutilização e exportação. Apagamento de memória remove essas linhas; exclusão de vínculo cascateia. Manifestos de chamada ao modelo seguem os contratos existentes de apagamento e retenção | Assistência pessoal incremental sem reler histórico inalterado |
| `rag_documents`, `knowledge_bases` e uma tabela de vetores por coleção | Documentos enviados e sincronizados, seus trechos e embeddings | O texto do documento e seus vetores, o caminho original do arquivo na fonte | Recuperação (busca) |
| `rag_image_descriptions` | O que o modelo de descrição de imagem disse sobre cada imagem de um documento, mantido à medida que cada resposta chega | O texto da descrição, o SHA-256 da imagem, o modelo e um hash do prompt e configurações; nenhum byte de imagem. Excluído com seu documento, base de conhecimento ou organização | Uma nova tentativa ou reindexação do mesmo documento não paga pelas mesmas imagens de novo |
| `rag_document_pictures` e seus arquivos | As imagens cujas descrições foram indexadas, armazenadas para que um agente possa abri-las | Os bytes da imagem como encontrados no documento, seu SHA-256, tipo de mídia e página. Excluído com seu documento, base de conhecimento ou organização | A ferramenta `view_picture` de um agente mostra ao modelo e ao chat a imagem que um resultado de busca descreve; a cópia que ela mostra é mantida com a mídia gerada daquela conversa e excluída com a conversa, não com o documento |
| `agent_runs`, `tool_approvals`, `run_manifests` | O que cada execução custou e fez | O prompt do sistema e a última requisição entregue ao modelo, argumentos de ferramenta esperando aprovação, a pessoa que decide e sua nota. Ao lado dos argumentos, `tool_approvals.context` detém os nomes que os ids de uma chamada em espera representam — o nome de uma visualização e de uma tabela, nunca o conteúdo de um registro — resolvidos como a pessoa da execução quando a chamada entrou em espera. Ele é mantido com a linha de aprovação, depois que a visualização ou tabela é renomeada ou sumiu, e lido por quem quer que possa decidir aprovações, qualquer que seja seu próprio acesso àquela tabela. O manifesto de uma execução de manutenção de memória também detém até 8.000 caracteres da conversa que ela leu e os fatos que ela tirou dela, e o de um briefing diário as notas e solicitações da pessoa que ele leu; apagar a memória da pessoa corta ambos para o que a especificação decidiu | Orçamentos, aprovações, histórico de execuções |
| `routine_deliveries` | [Transferências de rotina retomadas](governance.md#resumed-routine-answers) duráveis | Texto da resposta final, proprietário, organização, execução de origem e rotina, destino e status de entrega. Incluído na exportação limitada de dados pessoais do proprietário; excluído com o proprietário ou execução de origem e, portanto, sujeito à retenção de execuções | Tentar de novo a entrega no console sem outra chamada ao modelo ou mensagem duplicada |
| `routine_device_waits` | Ativações locais pendentes de rotina | IDs de proprietário, organização, rotina e dispositivo, impressão digital da tarefa, contexto de evento não consumido, status e contagem limitada de falhas de despacho. Exportação limitada com escopo do proprietário; contexto iniciado/cancelado limpo imediatamente; linhas concluídas seguem a retenção de histórico de execuções; exclusão de usuário, organização e rotina cascateia | Esperar pelo computador aprovado exato sem chamadas ao modelo ou reproduzir trabalho iniciado |
| `workflow_runs`, `node_runs`, `node_attempts`, `workflow_events`, `dispatch_outbox`, `resource_refs` | Cada execução de um fluxo de trabalho, as tentativas de cada nó e o fluxo de eventos da execução | A conta como a qual a execução atua, e para uma execução iniciada a partir da [ação de uma página](artifacts.md#actions) a página e seu número de versão; o resultado de cada tentativa, que detém o que quer que o nó produziu a partir dos dados que lhe foram dados; o código e mensagem de uma falha; as referências de arquivo e tabela que um grafo vinculou. Enquanto um passo Python with actions espera, sua execução de nó armazena um checkpoint do interpretador que inclui variáveis do script e pode conter dado pessoal. Uma linha de [log rápido](workflows.md#quick-log) de um passo em `workflow_log_entries` pode deter sua saída e entrada: um novo log rápido escreve a saída por padrão. Histórico, linhas de log e arquivos de fluxo de trabalho seguem `run_retention_days`. A varredura mantém fontes ativas de nova tentativa, execuções chamadas ainda necessárias por um chamador ao vivo, e produtores de arquivo referenciados por consumidores retidos. Para fluxos de trabalho com Python with actions, a varredura também mantém a execução original, suas saídas e arquivos enquanto uma nova tentativa não bem-sucedida é retida, para que uma nova tentativa possa verificar resultados anteriores de ações antes de repetir uma escrita. Outra nova tentativa pode estender aquela retenção. Excluir um fluxo de trabalho explicitamente ainda pode remover seu histórico. | Executar um fluxo de trabalho até a conclusão através de reinicializações, e mostrar seu histórico |
| `workflow_approvals` | As solicitações que as etapas [`human.approval`](reference/workflow-nodes.md#human-approval) de um fluxo de trabalho levantaram | O título e detalhes da etapa, a proposta vinculada a ele e o texto final aprovado (conteúdo, em claro), os ids dos aprovadores nomeados, a pessoa que decide e sua nota, e quanto da proposta o aprovador mudou (`edit_ratio`, um número entre 0 e 1, nunca texto). Excluído com a execução | Permitir que uma pessoa aprove, rejeite ou edite o que um fluxo de trabalho está prestes a fazer |
| `workflow_files` | Os arquivos que as etapas de uma execução de fluxo de trabalho armazenaram — downloads, arquivos escritos, páginas renderizadas, imagens transformadas, a saída de um script, e os anexos de uma mensagem Gmail ou Outlook que iniciou a execução | O que quer que o arquivo detenha, que pode ser dado pessoal, e seu nome. Os bytes vivem sob `MEDIA_DIR` ou o armazenamento de objetos. Histórico e arquivos de fluxo de trabalho seguem `run_retention_days`. A varredura mantém fontes ativas de nova tentativa, execuções chamadas ainda necessárias por um chamador ao vivo, e produtores de arquivo referenciados por consumidores retidos. Excluir um fluxo de trabalho explicitamente ainda pode remover seu histórico. | Entregar arquivos de um passo para o próximo, e baixá-los da execução |
| `app_tasks`, `app_task_events` | [Tarefas de App](artifacts.md#app-tasks): um pedaço de trabalho por meio de um App, e seu histórico | O título da tarefa, as respostas que sua página salvou, quem a criou, e cada evento: quem adicionou ou removeu qual arquivo, quais execuções foram enviadas, o que foi entregue ou por que não. Mantido até a tarefa ser excluída; excluir seu Projeto ou seu App a exclui. | Continuar trabalho por meio de um App entre visitas, e mostrar quem fez o quê |
| `app_task_files` | As próprias cópias de uma tarefa dos arquivos que lhe foram dados e, para uma tarefa pessoal, os arquivos que suas execuções entregaram | O que quer que o arquivo detenha, e seu nome. Os bytes vivem sob `MEDIA_DIR` ou o armazenamento de objetos, sob `app-tasks/`. Tudo isso permanece até a tarefa ser excluída, a menos que um operador defina `APP_TASK_SCRATCH_DAYS`: então as cópias de entrada de uma tarefa que ninguém tocou por aquele número de dias são removidas. Os resultados de uma tarefa de Projeto são os arquivos do Projeto. | Entregar os arquivos de uma tarefa às suas execuções, e abrir o que elas entregaram |
| `workflow_exposures`, `workflow_webhook_deliveries` | Os webhooks e agendamentos de um fluxo de trabalho, e cada entrega de webhook que ele admitiu | O membro como o qual cada um executa, a entrada de um agendamento, o segredo de assinatura de um webhook selado no cofre, e o id de cada entrega ao lado da execução que ela iniciou. Eles são excluídos junto com seu fluxo de trabalho e organização, e o membro é limpo quando a conta é excluída | Executar um fluxo de trabalho de fora do console exatamente uma vez por entrega |
| `agent_triggers` | Execuções agendadas e acionadas por eventos | O prompt e a configuração e filtro da fonte de eventos | Executar um agente sem uma pessoa |
| `app_admin_audit_logs` | Quem mudou acesso ou gastou dinheiro — a trilha da organização e a do administrador da implantação compartilham uma tabela | Ator, quem personifica, endereço IP, a ação e um mapa `details`. O mapa na maior parte referencia campos, mas algumas entradas detêm valores: o e-mail da conta personificada, o e-mail de uma conta que um administrador excluiu, uma nota de publicação. Uma entrada de login detém o endereço de onde ela veio: a pessoa lê as entradas de sua própria conta, e os Owners de uma organização leem as de seus membros sem endereços nem detalhes | Responsabilidade. Veja [Governança](governance.md#audit) |
| `notifications`, `notification_deliveries` | Cada notificação endereçada a alguém, e sua entrega por e-mail. Uma linha é escrita mesmo quando o destinatário desligou cada canal para aquele evento — é o que impede a mesma ocorrência de ser escrita duas vezes — e simplesmente nunca é mostrada nem enviada; apenas a linha de entrega é condicional | O destinatário, um resumo pré-renderizado (nunca um comentário bruto ou valor de segredo) e as variáveis tipadas a partir das quais um e-mail renderiza de novo; uma linha de entrega adiciona seu canal, status, tentativas e um motivo de falha sanitizado — nunca o próprio texto de erro do provedor. Uma solicitação de aprovação também mantém, para suas primeiras três chamadas em espera, o que cada uma faz, sua ferramenta, a conta como a qual ela atua, o delegado que perguntou, e trechos curtos dos argumentos que seu e-mail cita, ao lado do nome ou e-mail da pessoa cuja execução é. Uma aprovação pedida por uma conta de chat não vinculada mantém aquele nome de exibição ou identificador no resumo e nas variáveis. Ambos permanecem até a varredura de retenção de notificações remover a linha — excluir a identidade não a alcança | Alertas que uma pessoa lê uma vez, sem supervisão. Veja [Governança](governance.md#alerts) |
| `notification_preferences`, `announcements` | Toggles de canal por evento, e as próprias transmissões de um administrador do aplicativo | Um id de usuário por toggle; o remetente de uma transmissão, seu corpo e as organizações e papel para os quais ela foi endereçada — nunca a lista resolvida de destinatários, que é reconstruível a partir de `notifications` apenas até aquela linha envelhecer sob [a varredura de retenção de notificações](governance.md#alerts) — após o que a entrada de auditoria por trás dela mantém uma contagem, nunca os destinatários | Desativação, e o próprio registro do compositor |
| `notification_routes` | Seu chat privado explicitamente selecionado para uma plataforma em uma organização | IDs de usuário, organização, sessão privada e geração de autorização; nenhuma credencial nem corpo de mensagem | Notificações de canal com adesão. Substituição revoga rotas enfileiradas. Incluído em sua exportação; exclusão da pessoa, sessão ou organização a remove |
| `embed_visitors`, `channel_identities`, `channel_sessions` | Estranhos em uma página hospedada e pessoas no Slack, Teams, Telegram, Mattermost, Discord, WhatsApp, Zalo ou Feishu / Lark | Uma chave aleatória de visitante; um id de usuário da plataforma, nome de usuário e nome de exibição; o id do chat. Para um remetente WhatsApp, o id de usuário com escopo de negócio, o nome de perfil que ele escolheu e, como seu rótulo, o nome de usuário WhatsApp quando ele tem um, caso contrário seu número de telefone mascarado como `•••• 1234`. Para um remetente Feishu ou Lark, o open ID com escopo de aplicativo dentro de sua edição, aplicativo e tenant, e nenhum nome | Retomar o fio certo. Para um perguntador não vinculado, o nome de exibição ou identificador também é mostrado na fila de aprovações, sua exportação CSV e o e-mail de aprovação, para as pessoas que decidem |
| `whatsapp_customers`, `whatsapp_held_runs` | Clientes WhatsApp que escreveram para um bot, e as execuções cujas respostas esperam por eles | O id de usuário com escopo de negócio, quando eles escreveram pela última vez (hora da Meta), quando a Meta recusou pela última vez uma mensagem como fora da janela de 24 horas, quando lhes foi dito pela última vez que uma resposta está a caminho, e o que espera por eles: os ids das execuções e das respostas salvas, e a chave de um aviso fixo (ponteiros e chaves, nunca o texto). O número de telefone é armazenado apenas para um remetente que o bot admitiu como um estranho em uma [linha pública](channels.md#whatsapp-public-line), como dígitos, e é limpo quando aquele remetente vincula uma conta; um remetente vinculado a um membro não tem nenhum. Não há texto de mensagem. Eles são excluídos junto com seu bot, organização ou execução, ou quando alguém usa [Esquecer este cliente](#whatsapp-customers) | Saber se a [janela de 24 horas](channels.md#whatsapp-late-answers) do WhatsApp está aberta, e o que ainda é devido |
| Trabalhos de entrega WhatsApp em `background_jobs` | Lotes verificados de webhook e status de janela fechada | Texto de mensagem, metadados do remetente, identificadores de mídia e os identificadores de bot/organização/cliente necessários ao worker; nenhum byte de mídia baixado nem credenciais de provedor. Retido localmente sob retenção de trabalhos; apagamento do cliente exclui cópias não em execução | Entrega de entrada segura em reinicialização, distinta da ponte OAuth |
| `message_ratings` | Avaliações e comentários em respostas | O avaliador e seu comentário | Revisão de qualidade |
| `suggestions` | O que o [trabalho proativo](governance.md#proactive-work) propôs a uma pessoa, e se ela o aceitou | A pessoa, um título e uma linha de detalhe tirada de suas solicitações recentes, o prompt ou perfil de rotina que ele definiria, e uma chave que impede uma proposta dispensada de ser feita de novo | Propostas sobre as quais a pessoa decide |
| `watches` | O que uma pessoa pediu ao [trabalho proativo](governance.md#proactive-work) para vigiar em suas próprias conexões | A pessoa, qual de suas conexões, o que procurar e deixar de fora em suas próprias palavras, com que frequência e quando ele olhou pela última vez | Vigias que a pessoa configura |
| `ml_service_calls` | Cada chamada aos [serviços de ML](ml-services.md), e cada transcrição: ditado, uma mensagem de voz de canal, a API, o ditado de um visitante em uma página hospedada ou um widget | A organização, quem pediu, qual serviço, contagens de bytes e unidades, a duração e como ela terminou; para uma transcrição também o provedor e modelo, o id da chave do cofre com a qual ela foi enviada ou da conexão de serviço para a qual ela foi enviada, onde ela chegou, o agente e bot de canal para o qual ela era e o comprimento da gravação. A linha de uma mensagem de voz de canal informa a pessoa à qual a conta do remetente está vinculada, e ninguém para um remetente não vinculado. A linha de um visitante não referencia ninguém — não o visitante, que não tem conta, e não quem publicou a página. Excluir a pessoa, o agente, o bot, a chave ou a conexão limpa o vínculo e mantém a linha — **nada do que foi enviado e nada do que voltou** | Relatório de uso, e a visão de um operador de uma integração que está falhando |
| `agent_workspaces`, `sandbox_operations` | Arquivos nos quais um agente trabalhou e o log do que ele executou | Para o backend `state` os próprios arquivos, como JSON, e um resumo SHA-256 de cada um; para um contêiner o id da sessão e cada comando, alvo e resumo de resultado | A sandbox. Veja [A sandbox](sandbox.md#what-was-done-in-one-and-where-that-record-lives) |
| `organization_secrets`, `model_profiles`, `mcp_connections`, `channel_bots` | Credenciais e para onde elas apontam | Apenas texto cifrado selado, com uma dica; o provedor, modelo e `base_url` em claro | Ter acesso a provedores. Veja [Segredos](secrets.md) |

Excluir uma conversa também exclui seus conjuntos armazenados de mudanças de tarefa de codificação (`coding_task_changes`).

Um caso copiado de uma conversa mantém seu texto visível apenas para leitores com `runs:view` ou acesso àquela conversa de origem. Outros leitores veem metadados e um marcador mascarado, nas versões mais recente e históricas e em exportações CSV/JSONL. Uma origem ausente permanece mascarada. Um leitor não pode editar texto mascarado; edições de metadados não o revelam. Avaliações ainda executam a revisão armazenada completa.

Respostas de revisão, notas de revisor e evidência de classificação precisam de `runs:view` e acesso ao agente que responde. Sem qualquer um deles, o resultado e o status permanecem visíveis, mas texto de resposta, motivos, regras e citações são removidos. Antes que Add to dataset copie a conversa privada de outra pessoa, o diálogo informa seu proprietário e avisa que leitores do conjunto de dados que podem ler execuções verão seu texto.
`workflow_node_spend` retém taxas diretas de decisão e embedding depois que o histórico de execução é excluído: organização, UUID da tentativa, custo, sinalizador de custo parcial e datas/horas. Ele não detém prompts, resultados, arquivos nem identidade de membro. Taxas de agente permanecem em `agent_runs` e não são contadas duas vezes. Uso histórico que nunca foi registrado não pode ser reconstruído.

`messages.search_vector` é um índice de texto completo sobre o mesmo conteúdo, e
`conversations.summary_messages` é uma compressão dele escrita por modelo. Ambos
são cópias do chat e são excluídas junto com ele.

### Mídia gerada { #generated-media }

Uma imagem, um clipe de fala ou um vídeo que um agente gera é um arquivo sob
`generated_<org>/` e uma linha `generated_media` informando-o. A linha registra a
organização, a conversa onde a execução tinha uma, e o tamanho — para que o total
da organização seja limitado por `GENERATED_MEDIA_QUOTA_MB` (5120), verificado
antes de cada chamada paga de geração. Cada arquivo conta, inclusive um feito sem
conversa: uma prévia ou uma execução de teste, um aparte `/btw` de canal, uma
execução de API que não referencia conversa, ou um arquivo cuja conversa foi excluída
por um caminho que o deixou para trás.

O arquivo é excluído com sua
conversa, com a conta cuja conversa era, pelo trabalho diário
`sweep-generated-media` uma vez que ele é mais antigo que
`GENERATED_MEDIA_RETENTION_DAYS` (90) mesmo enquanto sua conversa ainda está
ali, e por prefixo com sua organização. 0 desliga qualquer limite. Um arquivo
sem conversa não é nada que um membro poderia excluir para liberar o espaço, por isso o
mesmo trabalho o exclui após 7 dias, qualquer que seja `GENERATED_MEDIA_RETENTION_DAYS`,
0 incluído. Um link para ele — em uma resposta de canal ou uma resposta de API — para de
funcionar então.

Excluir uma conversa, uma conta ou uma organização remove as linhas em sua
própria transação e enfileira o desvinculamento dos bytes como um trabalho em segundo plano naquela
mesma transação, para que os bytes vão apenas se as linhas forem, e uma reinicialização após a
confirmação não perca o desvinculamento. Aquele trabalho tenta de novo um prefixo que o armazenamento não
removerá inteiro — o de uma organização — e um único arquivo de uma conversa ou conta excluída que o armazenamento recusa, porque nada mais poderia encontrar aqueles bytes
de novo. Um arquivo que o armazenamento ainda recusa após a última tentativa do trabalho permanece sob
`generated_<org>/` sem linha até sua organização ir, e o relatório
abaixo o conta.

A varredura exclui um
arquivo primeiro e sua linha apenas uma vez que o arquivo foi excluído; um arquivo que o armazenamento recusa
mantém sua linha, e a próxima varredura o tenta de novo.

Arquivos gerados antes que a tabela existisse não têm linha. Eles ainda são servidos, mas
não são contados contra a cota e a varredura não consegue vê-los: eles vão
com sua organização, ou à mão, e o relatório de proteção de dados os conta
entre os arquivos sem linha.

### Fora do banco de dados { #outside-the-database }

| Armazenamento | Detém | Excluído quando |
| --- | --- | --- |
| `MEDIA_DIR` no host da API (volume `media_data`) | Anexos de chat sob `<user_id>/`, avatares, logotipos de embed, as imagens, fala e vídeo que agentes geraram sob `generated_<org>/`, e uma cópia temporária de cada documento sob `_rag_tmp` enquanto ele é analisado | Um documento é excluído por meio do produto. Sua cópia de análise sob `_rag_tmp` vai quando seu trabalho de ingestão termina — indexado, recusado, seu documento sumido, ou com falha em sua última tentativa — e quando o documento é excluído; o trabalho horário `sweep-rag-scratch` remove uma cujo documento sumiu ou não está mais processando, e é o que limpa as cópias que versões anteriores nunca removeram. Os bytes de um anexo de chat são desvinculados após a confirmação que exclui sua conversa ou seu proprietário. Um arquivo gerado vai com a conversa em que foi feito, após `GENERATED_MEDIA_RETENTION_DAYS` (90) aconteça o que acontecer com a conversa — após 7 dias quando ele não tem conversa — e com sua organização; veja [Mídia gerada](#generated-media). Veja [O que a exclusão alcança](#what-deletion-reaches) |
| `SANDBOXD_WORKSPACE_ROOT` no host sandbox | Os arquivos de cada workspace apoiado em contêiner | A conversa é excluída, ou `SANDBOXD_WORKSPACE_TTL` os varre; não definido, eles são mantidos indefinidamente. Veja [Quanto tempo qualquer coisa sobrevive](sandbox.md#how-long-anything-survives) |
| Volume `subscription_accounts` no serviço `subscription-gateway` | Os logins de [conta de assinatura](models.md#subscription-accounts) de cada pessoa — os tokens do provedor, o e-mail da conta — e as chaves de processo daquela pessoa, um diretório por pessoa por organização | A pessoa desconecta a conta. Um trabalho em segundo plano remove o diretório quando a pessoa sai da organização, quando sua conta é excluída e quando a organização é excluída |
| Redis | Contadores de limite de taxa indexados por quem chama — para uma superfície pública isso é o **endereço IP simples**, na chave, pelo TTL da janela; chaves de deduplicação de gatilho e canal; estado de troca OAuth; convites preparados; a visualização ao vivo de uma navegação — sua captura de tela mais recente, seus passos, e o que a pessoa que a detém clicou e digitou até a navegação ler isso; os passos reproduzíveis de navegação de uma pessoa — os endereços e rótulos do que suas navegações concluídas pressionaram, nunca o que ela digitou; quem tem o console aberto em cada organização — o id de um membro e a hora de seu último heartbeat, para que colegas o vejam como disponível; quem tem cada tabela aberta — o id de um membro, um id aleatório para sua aba do navegador, o registro e coluna em que ele está e a hora em que ele disse isso pela última vez; quando a reunião que o calendário conectado de um membro diz que ele está termina — apenas aquela hora, nunca seu título, lugar ou participantes | Na expiração: uma visualização ao vivo uma hora após o último quadro da navegação, passos reproduzíveis quinze dias após a tarefa ter sido feita pela última vez, um convite preparado 30 minutos após ter sido lido pela última vez — as páginas de login o leem enquanto abertas, por no máximo o tempo de vida do cookie (um dia) — presença no console cinco minutos após o último console aberto da pessoa fechar, os visualizadores de uma tabela três minutos após o último deles dizer que estava ali, o fim de uma reunião quando a reunião termina ou 15 minutos após o calendário ter sido lido pela última vez, o que vier primeiro, todo o resto dentro de minutos |
| [Fontes de eventos reutilizáveis](triggers.md#reusable-event-sources) | O corpo JSON autenticado completo, ID de entrega e metadados de roteamento no PostgreSQL, mesmo quando nenhum assinante está ativo. Um membro com acesso de uso da fonte pode inspecionar dados retidos de requisição ou capturar uma amostra no Redis. | A amostra expira após dez minutos. A varredura de retenção limpa corpos e cabeçalhos de roteamento após `BACKGROUND_JOB_RETENTION_DAYS` uma vez que nenhum despacho está pendente; IDs de entrega e registros de despacho permanecem até a exclusão da fonte |
| `background_jobs` no PostgreSQL | O payload de cada trabalho em segundo plano, seu último erro — o tipo da exceção e onde ela foi levantada, com uma mensagem apenas quando a plataforma a escreveu — e a resposta de uma execução assíncrona de API | A varredura de retenção remove um trabalho concluído após `BACKGROUND_JOB_RETENTION_DAYS` (14). Payloads são ids e caminhos, com três exceções: uma **tarefa `retire-Dropbox-grant`** detém o token de atualização do Dropbox substituído ou excluído, selado pelo cofre, até o trabalho terminar, e então o apaga, o **`event_context` de um disparo acionado por evento** — o remetente, assunto e corpo de uma mensagem Gmail ou Outlook com seus ids de mensagem e fio, uma issue do GitHub, um payload de webhook — e o **prompt e resposta de uma execução assíncrona de API** viajam no trabalho até então. Os logs do worker passam pelo mesmo filtro de mascaramento que os da API |
| Logfire, quando configurado | Rastros de cada execução | A retenção do provedor. Hoje um rastro carrega o prompt completo, saída e argumentos de ferramenta — veja [Rastros](#traces) |
| Seu relé SMTP | Convites, links mágicos, solicitações de aprovação, alertas de orçamento, relatórios de uso, e o próprio e-mail da [caixa de entrada de notificações](governance.md#alerts) — uma execução terminando ou falhando sem supervisão, a ingestão de um documento concluindo ou falhando, um evento de segurança ou mudança de configuração, a própria transmissão de um administrador — e o assunto e texto do passo [`email.send`](reference/workflow-nodes.md#email-send) de um fluxo de trabalho, para quaisquer endereços que lhe foram dados | O que quer que o relé mantenha. E-mail de aprovação referencia o agente e, para até três chamadas em espera, o que cada uma faz, sua ferramenta e a conta como a qual ela atua. Para um destinatário que pode decidi-la — `approvals:decide`, ou a própria pessoa da execução para sua própria chamada de plataforma — ele adiciona um link, de quem é a execução, e trechos dos argumentos: para onde a chamada vai e aquele que diz sobre o que ela é, cada um cortado em 140 caracteres, com credenciais que o redator encontra substituídas e nada citado de um argumento nomeado como uma credencial, um campo que a capacidade marca como privado ou um id simples. Qualquer outra pessoa não recebe argumentos nem nome. Para uma chamada pedida por uma conta de chat não vinculada ele também referencia o nome de exibição ou identificador daquela conta e o bot |
| Backups | Um `pg_dump` é o banco de dados inteiro; o volume de mídia são os arquivos | A expiração do seu backup. Apagamento nunca alcança um backup já feito — veja [Backups](deploy.md#backups) |

## O que sai da implantação { #what-leaves-the-deployment }

Nada sai a menos que uma linha ou uma configuração indique um destino, com uma
exceção: [diagnósticos da implantação](#deployment-diagnostics) estão ligados por
padrão. Esta é a lista completa de destinos, com a configuração que decide cada um.

O aplicativo de telefone também pede a cada pessoa que concorde antes que suas
mensagens vão para o modelo de chat. O prompt referencia os provedores e modelos que a
organização configurou, e a hora do acordo é armazenada na conta
(`users.ai_processing_consented_at`). O console web e o aplicativo de desktop não
perguntam: os próprios termos da implantação com seus membros os cobrem.

| Destino | O que é enviado | Decidido por | Localização e termos |
| --- | --- | --- | --- |
| O coletor de diagnósticos | Saúde da instalação, contagens grosseiras de uso, contagens de execuções, trabalhos e ingestões com falha por categoria fechada, e um sinal pseudônimo de atividade enviado por cada navegador ou aplicativo; nenhum prompt, conversa, nome de arquivo, nome de conta, endereço de e-mail ou chave de provedor | `DIAGNOSTICS_ENABLED` (padrão `true`) e `DIAGNOSTICS_COLLECTOR_URL` | `https://analytics-agenticos.testapp.ovh` por padrão; [o que é enviado](configuration.md#diagnostics) |
| O modelo de chat | A conversa até aqui, anexos colados ou descritos — uma credencial digitada ou colada em qualquer um é enviada como digitada a menos que a barreira de proteção do agente limpe segredos da pergunta ([barreiras de proteção](reference/capabilities.md#guardrails)) -, trechos recuperados, resultados de ferramentas; uma vez por noite, para o [trabalho proativo](governance.md#proactive-work), as solicitações recentes de uma pessoa (apenas os prompts que passaram pela barreira de proteção de entrada do agente; um prompt que ela mascarou é lido sem mascaramento, [#2655](https://github.com/vstorm-co/agenticos/issues/2655)), seu perfil e o que seu agente anotou sobre ela | Um [perfil de modelo](models.md#a-model-profile): `provider`, `model`, `base_url` e uma chave selada. Vinte e sete provedores; `ollama` e `litellm` não têm chave e são acessados em um endpoint que você hospeda, e `openai`, `anthropic`, `google`, `huggingface` e outros aceitam um `base_url`, para que um endpoint da UE ou um gateway seja um campo, não um fork. Um perfil `openai` ou `azure` na Responses API envia `store: false`, para que o provedor não mantenha nenhuma resposta armazenada e recuperável a menos que o perfil defina `openai_store`; a retenção de monitoramento de abuso da OpenAI ainda se aplica a menos que a conta tenha retenção zero de dados | Do provedor. Verifique por perfil |
| O modelo do gerador de casos | As instruções do agente testado, trechos de skill e descrições de ferramentas; passagens de seus documentos de base de conhecimento; as perguntas que as pessoas lhe fizeram, com o comentário deixado em uma resposta avaliada negativamente. Credenciais são mascaradas das passagens e perguntas antes que elas sejam enviadas | O modelo de geração configurado no conjunto de dados, apenas quando uma pessoa com `datasets:edit` inicia uma geração. Fontes de conversa exigem adicionalmente `runs:view`. | Do provedor. Verifique por perfil |
| O modelo do extrator de chaves | A resposta de referência salva inteira de um caso, que pode ter sido copiada da conversa de uma pessoa | O modelo de geração configurado no conjunto de dados, apenas quando uma pessoa com `datasets:edit` que pode ler o texto do caso pede suas chaves | Do provedor. Verifique por perfil |
| O modelo do agente de cobertura de fontes | Os rótulos das chaves de um conjunto de dados — nunca seus valores — e, de cada uma das fontes do agente que a pessoa que pediu pode ver, passagens de base de conhecimento encontradas para cada rótulo, as passagens de arquivos de contexto e skills que referenciam um rótulo, e os nomes e descrições de ferramentas MCP | O modelo de geração configurado no conjunto de dados, apenas quando uma pessoa que pode editar e executar o agente pede um relatório de cobertura | Do provedor. Verifique por perfil |
| O modelo de embedding | Cada trecho de cada documento em uma coleção, cada consulta de recuperação, e de novo as consultas que não encontraram nada, quando [lacunas de conhecimento](knowledge-gaps.md#topics) as agrupam | Por coleção, e apenas ali: `embedding_provider` (`openrouter`, `openai`, `ollama` ou `openai_compatible`, do catálogo) e, para os dois primeiros, a chave do cofre `embedding_secret_id` que paga. Não há chave de embedding de toda a implantação; uma coleção com chave sem uma se recusa a indexar ou buscar. `ollama` não tem chave e é acessado na conexão de serviço que a coleção referencia (`embedding_endpoint_id`), um host que você executa; `openai_compatible` é acessado em uma conexão também, um endpoint que você registra, com a própria chave opcional do cofre da conexão | Do provedor, ou seu próprio host. [Uma escolha permanente](choosing-models.md#embeddings-are-a-separate-permanent-choice) |
| LlamaCloud | O documento inteiro | Uma coleção cujo `pdf_parser` é `llamaparse`; ela deve indicar uma chave do cofre (`llamaparse_secret_id`), não há chave da implantação. Um `.docx` vai para lá também, já que o analisador escolhido lê cada formato que ele reivindica. O padrão `pymupdf` analisa no worker | Do LlamaCloud, se usado |
| Um Docling Serve | O documento inteiro | Uma coleção cujo `pdf_parser` é `docling`; ela deve indicar uma conexão de serviço do tipo *Document parser*. Sua chave, se ela tiver uma, é um segredo do cofre enviado como `X-Api-Key` | O host que a organização registrou — normalmente seu próprio; a plataforma não restringe uma conexão a endereços privados, por isso verifique cada uma |
| Um servidor OCR | Páginas renderizadas de um documento | Uma coleção cujo `pdf_parser` é `liteparse` **e** cujo `ocr_endpoint_id` referencia uma conexão de serviço; sem nenhuma, OCR executa no worker | O host que a organização registrou — normalmente seu próprio; a plataforma não restringe uma conexão a endereços privados, por isso verifique cada uma |
| Um modelo de descrição de imagem | Imagens dentro de documentos | O `image_description_model` de uma coleção | Daquele provedor de modelo |
| Pesquisa web | A consulta de busca do agente e, para Keenable, o objetivo opcional de pesquisa | `web_research.method` na especificação: `duckduckgo` (sem chave), `tavily`, `brave`, `exa` ou `keenable` (um segredo `search` cada), ou `native`, onde o provedor do modelo de chat busca | Do fornecedor de busca, ou do provedor de modelo |
| GitHub, para skills que [seguem um repositório público](skills.md#following-github) | Os nomes do repositório, branch e arquivos, pedidos a partir do endereço do servidor; nada sobre a organização ou suas pessoas | Uma pessoa com `skills:create` que importa uma skill do GitHub, e então uma vez por dia até ela ser desvinculada | `api.github.com` e `raw.githubusercontent.com`, do GitHub |
| Busca web e o navegador web | A URL; para o navegador, o que ele digita nos sites que abre | A capacidade na especificação; o navegador também precisa de um endpoint CDP em `BROWSER_CDP_ALLOWED_HOSTS`, vazio por padrão | O site buscado; o host do navegador e os sites que ele abre |
| O proxy de navegador ou navegador hospedado de um agente | Tudo que o navegador carrega e envia, da forma como o navegador na implantação faria de outra forma — páginas, conteúdo de formulários, cookies, logins — além do próprio registro do proxy ou do serviço disso | `browser_use.connection` na especificação (#2130); `built_in` por padrão | O proxy, ou o serviço de navegador hospedado (Browserbase, Steel ou outro), sob o próprio contrato da organização com ele |
| Os passos do navegador web | Cada passo de uma navegação vai para o próprio modelo do agente: a URL da página, seu título, os rótulos dos elementos em vista e até 4.000 caracteres de seu texto visível, além de uma captura de tela quando `vision` está ligado — que pode ser o conteúdo de um sistema interno. O que um campo detém não é repetido: a tabela de elementos diz apenas que um campo está preenchido | A capacidade `browser_use` na especificação | O provedor de modelo do agente, como para a conversa |
| Uso de computador | Cada captura de tela da área de trabalho vai para o próprio modelo do agente, e pode mostrar qualquer coisa aberta nela; nenhuma é armazenada com a execução. As ações, inclusive o texto que o modelo digita, vão para a área de trabalho | A capacidade `computer_use` na especificação, com uma conexão sandbox para uma área de trabalho na sandbox; uma área de trabalho daemon precisa de seu host em `COMPUTER_DAEMON_ALLOWED_HOSTS`, vazio por padrão, e o token da organização para ele no cofre | O provedor de modelo do agente; a conexão sandbox do agente, ou o host `computerd` que o operador executa |
| Agentes locais de codificação | A tarefa e o código que Claude Code ou Codex lê no computador da pessoa | `coding_agent.runs_on: this_computer`, uma concessão de pasta de acesso total e confirmação nativa de lançamento. O agente local controla seu próprio modelo, endpoint e login; a implantação não os seleciona | Diretamente daquele computador para o provedor ou gateway configurado no agente local. O relatório de proteção de dados distingue esse caminho da execução sandbox |
| A sandbox, saída | **Qualquer coisa no workspace, para qualquer host** — o runtime `workbench` tem uma rede, um shell e `curl` | A capacidade `sandbox` e um runtime com `needs_network`; aprovação de comando controla o que executa, não para onde ele se conecta | Para onde quer que o comando foi. Controle de saída é o firewall do host sandbox, não uma configuração aqui |
| O modelo do redator de lacunas de conhecimento | As perguntas mais novas de uma lacuna de conhecimento (até 20): o que cada pessoa perguntou, o que a busca retornou, a resposta que ela recebeu e comentários de leitores, com endereços de e-mail, telefone, números de cartão e conta e números parecidos com pedido retirados primeiro — nomes não são; e os arquivos de contexto dos agentes do tópico que a pessoa que redige pode ler | Apenas quando uma pessoa solicita explicitamente essa operação com acesso à base de conhecimento, um modelo executável e orçamento. | Daquele provedor de modelo |
| O modelo do classificador de lacunas de conhecimento | As respostas recentes de uma base de conhecimento (até 100 por verificação), ou as respostas ruins de uma sessão de melhoria: o que cada pessoa perguntou, a resposta que ela recebeu e comentários de avaliação negativa, com as instruções e os arquivos de contexto do agente que respondeu que a pessoa que verifica pode ler | Apenas quando uma pessoa solicita explicitamente essa operação com acesso à base de conhecimento, um modelo executável e orçamento. | Daquele provedor de modelo |
| Um servidor MCP | Argumentos e resultados de ferramentas, os de um agente ou da etapa [`mcp.call`](reference/workflow-nodes.md#mcp-call) de um fluxo de trabalho | `mcp_connections.url`, por organização ou por pessoa | O operador do servidor |
| Google Workspace e Microsoft 365, por meio de um servidor que você executa | O que a etapa `mcp.call` de um agente ou de um fluxo de trabalho pede — termos de busca, ids de mensagem e fio, texto de resposta, detalhes de evento — enviado para as APIs do Google ou da Microsoft pelo seu próprio servidor, que também detém os tokens com login feito | Uma conexão da organização ou pessoal feita a partir da entrada de catálogo `google-workspace` ou `ms-365` | Seu servidor, depois Google ou Microsoft |
| Microsoft Work IQ | O que uma chamada de ferramenta pede, e a resposta, no serviço hospedado da Microsoft; ele cobra em Copilot Credits | Uma conexão feita a partir da entrada de catálogo `work-iq` | Da Microsoft |
| Um host em sua própria rede | O que quer que uma etapa HTTP de fluxo de trabalho, um conector, uma chamada A2A ou uma conexão MCP envie para lá | `OUTBOUND_PRIVATE_ALLOWLIST`, vazio por padrão; `MCP_ALLOWED_HOSTS` apenas para MCP | O host que você lista. Cada conta de cada organização pode ter acesso a cada porta nele |
| Os serviços de um terminal virtual | Os comandos que o agente executa contra cada pasta montada, e o que ele escreve ali; o que ele lê volta para o modelo do agente | As pastas da capacidade `mirage` na especificação: um serviço, suas opções e um segredo do cofre ou uma [conta conectada](secrets.md#connected-accounts). Um host digitado deve estar em `MIRAGE_ALLOWED_HOSTS` | De cada serviço montado — Google, GitHub, Notion, seu próprio banco de dados ou servidor |
| Logfire | Spans para cada requisição e execução | `LOGFIRE_TOKEN` de toda a implantação; um token `observability` em uma especificação, ou `logfire_token_secret_id` em um ambiente, redireciona aquelas execuções para outro projeto. `LOGFIRE_BASE_URL` escolhe a implantação dos EUA ou da UE. Não definido em nenhum lugar, nada é enviado | Da Pydantic, EUA ou UE |
| Fala para texto, geração de imagem | Uma nota de voz de canal, uma gravação ditada em `/chat`, ou a gravação de um visitante anônimo em uma página hospedada ou um widget; o prompt | O provedor para o qual uma gravação é resolvida — o próprio par do bot, o override do agente, ou o padrão da organização, que um bot herda a menos que desligado — enviado com a chave do cofre nomeada ao lado daquele par — uma chave de API para `groq`, `mistral` ou `openai`, visível para a organização na organização e em um bot — ou, para `openai_compatible`, a conexão de serviço `speech` que o padrão da organização nomeia, com a chave dessa conexão se ela tiver uma, e nos [serviços de ML](ml-services.md#a-self-hosted-server) também aquela que uma transcrição nomeia com `service_id` — a própria da organização ou uma de toda a implantação, quer o padrão a nomeie ou não; para ditado em `/chat`, também o mecanismo da organização definido como `server`, e para uma página ou um widget seu próprio `dictation: server`. Um perfil para `google` ou `openai` para imagens. O áudio de um ditado não é armazenado aqui. Com `browser` em uma página ou um widget, o navegador do visitante envia o áudio para seu fornecedor e nada disso passa por esta implantação | Do provedor, ou seu próprio servidor para uma conexão `speech` e seu próprio host para imagens; para `browser`, do fornecedor do navegador |
| Um provedor de voz em tempo real | Durante uma [chamada de voz](voice.md): o áudio de quem chama, as instruções e definições de ferramentas do agente, resultados de ferramentas, e os turnos anteriores da conversa como texto quando uma chamada começa ou reconecta | A seção Voice do agente: `provider`, `model` (ou uma implantação Azure) e a chave do cofre `secret_id`, publicada; sem seção Voice o agente não recebe chamadas. Por WebRTC (OpenAI) o áudio flui entre o navegador e o provedor diretamente; pelo relé (Azure, Gemini, xAI) ele passa por esta implantação sem ser armazenado. Nenhum áudio é mantido aqui, e a sessão mantém apenas transcrições | Do provedor |
| Texto para fala | O texto a ser falado, e qualquer direção sobre como falá-lo | O `provider` da capacidade `text_to_speech`: `openai`, `elevenlabs` ou `google`, com a chave do vínculo | Do provedor |
| Geração de vídeo | O prompt, e qualquer imagem inicial | O `provider` da capacidade `video_generation`: `google`, `byteplus`, `xai`, `alibaba` ou `giky`, com a chave do vínculo. `google` armazena a interação (`store: true`), porque o Gemini entrega um clipe por endereço apenas a partir de uma armazenada; os outros quatro não são pedidos para isso. `giky` envia uma imagem inicial para o armazenamento temporário da Giky, que a mantém por 24 horas por padrão, porque uma tarefa aceita uma imagem apenas por endereço | Do provedor |
| Slack, Teams, Telegram, Mattermost, Discord, WhatsApp (`graph.facebook.com`; mídia é buscada de `lookaside.fbsbx.com`), Zalo (`bot-api.zaloplatforms.com`), Feishu / Lark (`open.feishu.cn` ou `open.larksuite.com`, pela edição do bot) | As respostas e arquivos do agente; o endereço de e-mail de um novo membro, para encontrá-lo para uma [boas-vindas](channels.md#a-welcome-for-a-new-member) no Slack, Mattermost ou Teams | Uma linha `channel_bots` com seu token no cofre | O fornecedor de mensagens já detém o chat |
| Login Google | Nada de saída; o Google retorna o e-mail, nome, imagem e id da conta | `GOOGLE_CLIENT_ID` | Do Google |
| Seu relé SMTP | O e-mail acima, e o texto [`email.send`](reference/workflow-nodes.md#email-send) de um fluxo de trabalho, para os endereços que seu construtor escolheu | `SMTP_HOST`, `SMTP_TLS` | Seu, depois de cada destinatário |

Conectores de sincronização executam na outra direção: uma fonte Google Drive ou S3 puxa documentos
**para dentro**, autenticada por um segredo `connector`, e a partir de então os documentos
são a cópia da implantação e seguem as regras acima. As pessoas que podem ler
o que uma fonte ingeriu é
[uma decisão que a linha da fonte toma](file-processing.md#who-ends-up-able-to-read-what-a-source-ingested).

## Dados de tabela mostrados em uma página { #table-data-on-a-page }

Uma [página](artifacts.md#live-data) publicada pode mostrar registros de uma tabela, e aqueles
registros podem ser dados pessoais. Este é **um fluxo dentro da implantação, do
proprietário da página para todos que podem abrir a página** — não um destino fora dela — mas ele
contorna o próprio controle de acesso da tabela, por isso ele é listado aqui.

- **O que flui.** Apenas as colunas que uma consulta de página informa, e as linhas que seus filtros
  selecionam, até 1.000 por vínculo. Um filtro pode usar uma coluna que a página não mostra, e
  o proprietário é informado de qual. Fórmulas, consultas, rollups e rótulos de link carregam dados de
  tabelas vinculadas também, e o consentimento referencia aquelas tabelas.
- **Sob a autoridade de quem.** Do proprietário da página. Cada visualizador recebe os mesmos registros,
  qualquer que seja seu próprio acesso à tabela. Os dados saem da tabela apenas uma vez que o proprietário os
  confirmou, depois de ler as consultas em palavras e quem pode abrir a página agora
  e depois (os papéis que abrem cada página, a visibilidade, pessoas e grupos). Os
  dados são lidos de novo em cada carregamento e nunca armazenados na página. Leituras para membros
  não são armazenadas em cache; leituras para uma página pública são, como descrito abaixo.
- **O que é armazenado sobre isso.** Por versão de página: quem a publicou, uma impressão digital de suas
  consultas, se o proprietário consentiu, quando e sob qual vínculo. Solicitações de compartilhamento mantêm
  o solicitante, o tipo, uma nota opcional, a decisão e quem a tomou. A trilha de auditoria
  registra consentimento, retirada, consentimento automático, concessões `edit_data`, mudanças de propriedade e
  solicitações, com o texto que uma pessoa confirmou.
- **O que nunca é registrado.** Valores de registro, valores de filtro e o endereço de conteúdo de uma
  página servida com seus dados. As entradas de auditoria e notificações registram a página e as
  pessoas, nunca uma linha.
- **O que não a alcança.** O consentimento de um membro excluído caduca com seu vínculo,
  e uma página cujo proprietário saiu não serve dados até outro proprietário confirmá-la.

### Para pessoas sem conta { #table-data-on-a-public-page }

Este é o único fluxo aqui que **sai do círculo de pessoas que têm uma conta**. O
[link público e seus embeds](artifacts.md#live-data-on-a-public-link) de uma página podem escrever os
mesmos registros na página para qualquer um que abre o endereço, e para cada site que
a incorpora, sem login. Duas decisões o abrem, e uma implantação que não quer o
fluxo deixa a primeira desligada.

- **Desligado por padrão, para toda a organização.** `public_live_data` é um toggle que apenas um Owner ou
  Admin muda, como si mesmo. Desligado, nenhuma página mostra dados em um link ou em um embed, o que quer que
  seu proprietário tenha confirmado.
- **Depois por página.** O proprietário da página, ou um Owner ou Admin por ele, confirma isso depois de uma
  tela que referencia as tabelas e colunas e diz quem pode lê-las — qualquer um com o
  link, sua senha e expiração, cada site que incorpora. O consentimento é vinculado às
  consultas da página e àquela audiência. Adicionar um site, remover a senha, desligar o link,
  arquivar a página, um novo proprietário e um consentimento de membro retirado o limpam.
- **O que é armazenado.** Na página: a impressão digital das consultas para as quais ele foi dado, quem o
  confirmou, o vínculo do proprietário e quando. A linha da organização detém o toggle.
  A trilha de auditoria registra `organization.public_live_data_changed`,
  `artifact.public_data_consented`, `artifact.public_data_withdrawn` e
  `artifact.public_data_voided` com nomes de tabela e coluna, os sites que incorporam, se uma
  senha está definida, o motivo — nunca uma linha, um valor ou um visitante.
- **O cache.** Os registros de um vínculo são mantidos por 30 segundos na memória do processo da API,
  para que uma página movimentada não leia sua tabela uma vez por visitante. Eles **nunca são
  escritos no Redis**, no banco de dados ou em um arquivo, a memória é limitada em bytes
  (`ARTIFACT_PUBLIC_DATA_CACHE_BYTES`) e sumida quando o processo para. Cada trava de acesso executa
  antes que o cache seja lido, por isso desligar o toggle ou rotacionar o link encerra o fluxo
  no próximo carregamento; o que um visitante já carregou permanece em seu navegador.
- **O que nunca é registrado.** Valores de registro, valores de filtro, a chave do link e o endereço de conteúdo
  de uma página carregada com seus dados são mantidos fora de logs, rastros e entradas de auditoria.
  Nenhum visitante é registrado: o link conta aberturas, não pessoas. Apenas a chave de limite de taxa detém o IP do visitante, no Redis, por minutos.
- **Ninguém é informado do porquê.** Um visitante cujo carregamento falha em uma trava vê a página sem seus
  dados e nenhum motivo, para que a página não diga o que uma tabela detém ou por que ela está oculta.
- **O que um site que incorpora a página vê.** O site que incorpora emoldura a página; a página
  executa em uma origem opaca sem rede, para que o site não possa ler os registros para fora do
  quadro, mas quem quer que abra o site os lê.

Registros mostrados para qualquer um com um link podem ser copiados por qualquer um que os vê. Vincule uma página pública
apenas a colunas que são destinadas a ser públicas.

Uma implantação que deve manter as linhas de uma tabela longe de alguns de seus membros não deve vincular
uma página a ela que aqueles membros podem abrir; a confirmação informa quem eles são.

## Controles, e onde cada um é provado { #controls-and-where-each-is-proved }

Cada linha informa o mecanismo no código e o teste ou página que o fixa, ou
a questão que o fará. Uma linha cuja última coluna é uma questão é uma lacuna, afirmada como
uma.

| Controle | Mecanismo | Provado por |
| --- | --- | --- |
| Isolamento de tenant | `organization_id` em cada tabela de propriedade da organização, resolvido de `X-Organization-Id` para um vínculo em cada requisição; linhas filhas acessadas apenas por meio da verificação de seu pai | `tests/integration/test_conversation_tenant_isolation.py` e seus irmãos; [Permissões](permissions.md) |
| Acesso a uma linha | Três camadas: administrador da implantação, papel da organização, concessão por recurso por meio de `resolve_access`. Um controle que quem chama não pode usar não é renderizado | Testes de recusa em `tests/api/`; [Permissões](permissions.md#how-the-layers-combine) |
| Ler o chat de outra pessoa | Proprietário, um compartilhamento explícito, ou o administrador do aplicativo da implantação — nunca um papel da organização. O chat de um projeto é lido apenas por meio do projeto: quem quer que possa ver o projeto, seu iniciador incluído, e ninguém uma vez que não possa. Um chat detendo mensagens de uma sala, como uma tarefa feita a partir de uma, é lido apenas por aqueles de seus leitores que estão naquela sala, e não tem link público. Conversas têm sua própria verificação, `ConversationService._may_read`, em vez da fórmula de concessão | `admin_conversations.py` exige `is_app_admin`; `tests/integration/test_conversation_tenant_isolation.py` |
| Credenciais em repouso | Criptografia de envelope por organização, chaves mestras versionadas, rotação com uma simulação | [Segredos](secrets.md#what-never-happens), quatro garantias fixadas por testes |
| Conteúdo em repouso | **Não criptografado pelo aplicativo.** Dados do Postgres, `media_data` e a raiz do workspace sandbox dependem de criptografia de disco ou volume que você fornece. Arquivos enviados e de chat são a exceção quando `FILE_STORAGE_BACKEND=s3` e `FILE_STORAGE_S3_ENCRYPTION` é `sse-s3` (o padrão) ou `sse-kms` sob uma chave que você detém: cada escrita então pede ao armazenamento que os criptografe. Seu terceiro modo, `none`, não envia nenhum cabeçalho de criptografia e existe para um armazenamento compatível com S3 sem KMS | Controle do operador. [Configuração](configuration.md#uploaded-files-at-rest); `agenticos cmd doctor` imprime em qual backend uma implantação em execução está |
| Em trânsito, entrada | HTTPS em seu proxy; `Strict-Transport-Security` quando `ENVIRONMENT=production`; cookies de sessão `httpOnly`, e `secure` a partir do esquema da requisição no login e atualização. A rota de mudança de senha define `secure` apenas em uma compilação de produção | [Implantar](deploy.md#choose-a-reverse-proxy); `frontend/src/app/api/auth/login/route.ts` |
| Em trânsito, para os armazenamentos | `POSTGRES_SSLMODE` e `REDIS_SSL`; `agenticos cmd doctor` relata se a conexão que ele fez foi criptografada | [Conexões criptografadas](configuration.md#encrypted-connections-tls); `tests/integration/test_store_tls.py` |
| Em trânsito, para provedores | HTTPS para cada endpoint catalogado. Um `base_url` personalizado é recusado sem um host ou com credenciais nele, mas **`http://` é aceito**, para um Ollama ou um gateway na própria rede da implantação; um perfil HTTP simples apontando para fora daquela rede envia prompts e a chave em claro. O item 4 da lista de verificação lista cada perfil desse tipo | `refused_field("base_url", ...)` no serviço de perfil de modelo; controle do operador para o esquema |
| Segredos em respostas, logs, auditoria, exportações | Nenhum endpoint retorna um texto em claro; `SecretStr` em todos os lugares; especificações referenciam segredos por id | [Segredos](secrets.md#what-never-happens) |
| Dados pessoais em logs | `app/core/logging.py` mascara endereços de e-mail, JWTs, chaves de API, tokens bearer, tokens de interação do Discord, consultas assinadas de anexo do Discord e URL de mídia do WhatsApp, o id de mídia em um caminho de consulta Graph do WhatsApp, pares `password=` e o segmento secreto de um endereço — a chave de link ou token de conteúdo de um artefato, o de uma conversa compartilhada, o de um formulário de fluxo de trabalho, o de um teste de webhook, o token de um link de canal ou de um convite, ou o token de retomada de uma execução de fluxo de trabalho — e o valor de um parâmetro de consulta de credencial — o `visitor` e `token` do soquete do widget do agente, o `code`, `state` e `invitation_handle` de um login, e o `token` de um link enviado por e-mail — de cada registro de log, API e worker igualmente, log de acesso do uvicorn e linhas WebSocket incluídos. Uma instrução de banco de dados com falha é registrada com seu SQL, mas não seus valores: cada mecanismo oculta os parâmetros de uma instrução, e o filtro mascara a linha `DETAIL:` que o Postgres adiciona e o valor citado em um erro sobre um valor ruim. A linha `DETAIL:` inteira vai, para que diagnósticos nela que não são pessoais, como os ids de processo de um deadlock, também sejam ocultados. Os mesmos segmentos e valores são mascarados em spans do Logfire e nos argumentos de endpoint que eles carregam, antes que um span seja copiado ou impresso. Uma chamada do Discord autenticada por um token de interação, que vai em sua URL, não é rastreada. As configurações incluídas do Traefik e Nginx deixam o caminho, a string de consulta e `Referer` fora do log de acesso do proxy | `tests/test_logging.py`, `tests/test_discord_adapter.py` (rastreamento de interação), `tests/test_logfire_redaction.py`; o worker o instala em `app/worker/__main__.py`, e cada filho de ingestão em `app/worker/child.py` (#440); [Implantar](deploy.md#choose-a-reverse-proxy) |
| Dados pessoais chegando ao modelo | A capacidade `guardrails` mascara IBANs, números de cartão, números de segurança social dos EUA, números de telefone e endereços de e-mail de prompts, respostas, resultados de ferramentas e argumentos de ferramentas quando configurada | [Capacidades](reference/capabilities.md); seus testes sob `tests/` |
| Dados pessoais em uma coluna de falha | `rag_documents.error_message` e amigos registram o estágio e a classe, nunca o texto do cliente | `app/services/rag/failures.py` (#423) |
| Responsabilidade | Entradas de auditoria compartilham a transação atuante e falham fechadas; personificação referencia ambas as pessoas; exportações em massa são registradas | [Governança](governance.md#audit) |
| Exportação de auditoria | `GET /audit/export`, CSV ou JSONL sobre uma janela, protegido por `audit:read` e registrado na própria trilha | [Governança](governance.md#audit) (#1422) |
| Evidência de adulteração na trilha | Cada entrada se junta a uma cadeia de hash por organização, e cada cadeia carrega um checkpoint em sua marca de nível alto, para que uma entrada reescrita, uma cauda descartada e uma cadeia excluída sejam todas detectáveis. `agenticos cmd audit-verify` as percorre e sai com código diferente de zero em uma quebra | [Governança](governance.md#audit) (#1622, #1648). Detecção, não prevenção: quem quer que detenha as próprias credenciais do banco de dados pode reforjar uma cadeia ou descartar o gatilho do checkpoint |
| Rastros | `observability.content` por agente: `full` registra tudo, `none` registra apenas horário, tokens, custo e nomes de ferramentas, e um especialista daquele agente o herda | [Ambientes](environments.md) (#1413); um meio-termo `redacted` foi decidido contra, [#1616](https://github.com/vstorm-co/agenticos/issues/1616) |
| Retenção por agendamento | Por organização e por classe — conversas com seus arquivos e a mídia descarregada de seu histórico, execuções e manifestos, workspaces, memória de agente, documentos enviados e auditoria — dentro de um padrão, teto e piso de auditoria de toda a implantação. Uma varredura diária exclui definitivamente e registra contagens, nunca conteúdo. Recibos, linhas de outbox despachadas e histórico das Virtual Tables são removidos na mesma execução, em períodos de toda a implantação em vez de por organização. Backups e qualquer coisa já enviada para um coletor externo estão fora dela. `notifications` não é uma daquelas classes: ela varre em seu próprio agendamento fixo em vez disso, uma linha _lida_ após 90 dias e qualquer linha após um ano independentemente — os próprios `announcements` são excluídos, para que o que foi enviado permaneça respondível a partir da trilha de auditoria depois que suas entregas envelhecem A mídia gerada também é separada, sob `GENERATED_MEDIA_RETENTION_DAYS`. | [Retenção](governance.md#retention); `test_retention.py`, `tests/integration/test_retention_sweep.py`; a varredura de notificações é `tests/integration/test_notification_retention.py` (#1598, Decision 8); `test_generated_media.py`, `tests/integration/test_generated_media.py` |
| Apagamento de uma pessoa | Exclusão de conta reconcilia o que a bloquearia, desvincula os bytes de anexo após a confirmação, e expurga o que nenhuma cascata alcança — as notas que agentes escreveram sobre ela, suas identidades de plataforma, seus workspaces com escopo de usuário. Apagamento de memória também é uma chamada própria | [O que a exclusão alcança](#what-deletion-reaches) para o que é deliberadamente retido; `test_personal_data.py` |
| Acesso aos próprios dados | Uma pessoa lê o que cada agente aqui anotou sobre ela em Configurações → Memory, e pode suprimir uma nota, restaurá-la ou excluí-la. Ler o armazenamento de _outra_ pessoa é apenas do administrador da implantação — não um papel da organização — e é auditado com o ator, o tenant, o titular e um motivo, nunca o conteúdo | [Lendo isso, e apagando isso](reference/capabilities.md#reading-it-and-erasing-it); `test_memory_self_service.py`. Todo o resto detido sobre ela volta de `GET /me/data/export`, limitado e auditado (#1421) |
| Identidade empresarial | Login Google, senhas, OIDC genérico contra o provedor que você já executa — configurado por descoberta apenas a partir de `OIDC_ISSUER` — e seu próprio diretório por LDAP ou Kerberos. O endereço, nome de exibição e identificador estável do diretório são mantidos na conta; seus grupos são lidos em cada login e não armazenados, apenas os vínculos que os mapeamentos das organizações fazem deles. Não há SAML nem SCIM | [Login e grupos de diretório](directory.md); `OIDC_ISSUER`, `LDAP_URL` |
| A matriz de controles que uma revisão de segurança lê | [Segurança](security.md#controls-matrix) mapeia cada controle para seu mecanismo e o teste que o detém, enquadrado contra HIPAA §164.312 e SOC 2 CC6–CC8; esta página e [Implantando isso](rollout.md#what-your-security-review-will-ask) são o resto | [Segurança](security.md) (#1412) |
| Superfícies públicas | A chave de visitante de uma página hospedada é aleatória, nunca derivada da pessoa; admissão e envios são limitados em taxa por endereço, o endereço detido em uma chave Redis pela janela e em nenhum outro lugar | [Canais](channels.md#a-hosted-page) |
| Avisos legais | As próprias URLs de Termos e Privacidade da implantação substituem as páginas integradas | [A implantação](deployment.md#identity) |

### Rastros { #traces }

Spans de agente carregam o nome do agente. Em rastros completos, `user.id` identifica o membro por trás de uma execução por UUID, inclusive em chamadas delegadas. Execuções anônimas, execuções atuando como o agente e execuções com `content: none` omitem aquele atributo. O AgenticOS ignora contexto de rastro de entrada e mantém baggage fora de cabeçalhos HTTP de saída.

`instrument_pydantic_ai()` executa com o padrão da biblioteca, para que um span detenha a
mensagem do usuário, a resposta do modelo e cada argumento e resultado de ferramenta. Com
`LOGFIRE_TOKEN` não definido, nenhum token `observability` em nenhuma especificação e nenhum
`logfire_token_secret_id` em nenhum ambiente, nada é enviado e o id de rastro
ainda é registrado localmente. Uma implantação que precisa de rastros sem o conteúdo define o
`observability.content` do agente como `none`, que registra horário, tokens, custo e
nomes de ferramentas e nenhum texto de mensagem, e que um especialista daquele agente herda, tenha
seu autor o escrito em linha ou o modelo da execução o inventado.

Não há terceiro modo entre os dois. Uma exportação limpa por um filtro de PII é uma
garantia que ninguém pode auditar — um identificador que o filtro perde já saiu, e o
operador acredita que não — por isso a escolha é deliberadamente o conteúdo inteiro ou
nada dele ([#1616](https://github.com/vstorm-co/agenticos/issues/1616)).

### O que a exclusão alcança { #what-deletion-reaches }

Excluir é o que o produto faz hoje quando alguém pede; retenção agendada
é o [#1420](https://github.com/vstorm-co/agenticos/issues/1420).

| Ação | Remove | Deixa |
| --- | --- | --- |
| `DELETE /conversations/{id}` (o proprietário) | A conversa, suas mensagens, chamadas de ferramenta, avaliações, compartilhamentos, linhas `chat_files` e as buscas de conhecimento feitas nela, por cascata — a transcrição de uma chamada de voz entre elas, já que seus turnos são mensagens; os bytes dos anexos sob `MEDIA_DIR`, coletados antes da exclusão e desvinculados depois que ela confirma; os objetos de mídia descarregados do fio por prefixo; um workspace contêiner por meio de `purge_for_conversation`; os rascunhos gerados de conjunto de dados tirados dela que ainda esperam uma decisão. Imagens, fala e vídeo gerados nestas conversas são excluídos com suas linhas; um trabalho enfileirado na mesma transação remove seus arquivos. | Linhas de execução e manifestos que nomearam a conversa mantêm sua cópia de prompt; uma linha `voice_calls` mantém seus horários e custo com o vínculo de conversa limpo. Casos de conjunto de dados copiados dela mantêm seu texto, com cada link de volta para a conversa, sua execução e suas mensagens limpo — o texto pode ainda deter dado pessoal que alguém escreveu, e vai quando aquela pessoa é apagada. Resultados de avaliação já produzidos a partir daqueles casos mantêm as respostas e chamadas que eles registraram. Bifurcações feitas a partir dela mantêm suas mensagens e chamadas de ferramenta copiadas, com o link para ela limpo, e imagens geradas nelas param de carregar; o período de retenção de uma bifurcação executa a partir de quando ela foi feita |
| `DELETE /projects/{id}` (`projects:edit`) | O contêiner do projeto e cada arquivo nele; os chats cuja conta do iniciador sumiu, a que apenas o projeto ainda tinha acesso, com o que excluir uma conversa remove; os rascunhos gerados de conjunto de dados tirados daqueles chats que ainda esperam uma decisão | Seus outros chats, mantidos como chats comuns fora de qualquer projeto. Casos de conjunto de dados copiados de um chat que ele removeu mantêm seu texto, com cada link de volta para o chat, sua execução e suas mensagens limpo |
| `DELETE /memory/person/{user_id}` (a pessoa, ou `members:manage`) | Cada linha `agent_memory_files` com chave para a pessoa em todos os agentes da organização, cada afirmação registrada no escopo da pessoa, e as cópias compartilhadas a partir daquelas afirmações; o texto de conversa, fatos, notas e solicitações nos manifestos das execuções de manutenção de memória e briefing diário feitas para a pessoa. Uma execução que começou antes do apagamento, uma esperando uma aprovação incluída, ou enquanto ele ainda estava confirmando, não escreve nada mais na memória da pessoa, e um briefing diário posterior lê apenas as solicitações feitas depois dele. Proteção de ordem de confirmação também funciona sem acesso a dados de controle do PostgreSQL. Após uma reinicialização ou restauração do banco de dados, inicie uma nova execução antes de escrever memória; snapshots mais antigos não podem autorizar escritas. Execuções anteriores ao registro de snapshot são bloqueadas após qualquer apagamento relevante. Ele também remove as primeiras mensagens e as propostas que os briefings diários escreveram para a pessoa na organização; os achados de uma vigia permanecem | Notas com chave para um chat em grupo no qual a pessoa falou |
| `DELETE /users/me` (sua conta após login recente)<br>`DELETE /users/{id}` (administrador) | A conta, suas sessões, sua organização pessoal e coleções pessoais com suas tabelas de vetores e arquivos, por desmontagem explícita; conversas fora de qualquer projeto e arquivos de chat por cascata; seus bytes, desvinculados após a confirmação; e o que nenhuma cascata alcança — as notas e afirmações que agentes registraram sobre ela (`owner_key` é uma string, não uma chave estrangeira) e o texto de conversa, fatos, notas e solicitações nos manifestos das execuções de manutenção de memória e briefing diário feitas para ela, suas identidades de plataforma, seus workspaces com escopo de usuário, as buscas de conhecimento de cada execução que ela iniciou, a de um chat de projeto incluída, a cópia de uma resposta que uma pontuação de avaliação manteve de uma de suas execuções, os rascunhos gerados de conjunto de dados tirados das perguntas que ela digitou, suas conversas ou suas execuções que ainda esperam uma decisão; o texto dos casos de conjunto de dados cuja pergunta ela fez, em cada versão, encontrado mesmo depois que a conversa sumiu, com as respostas e chamadas que execuções de avaliação registraram para aqueles casos, as mensagens nos manifestos das execuções do agente e do juiz avaliador que os responderam e os argumentos das chamadas que aquelas execuções retiveram; seus turnos no histórico anterior de casos de outras pessoas, com as respostas do agente a eles; seus comentários mantidos como a nota de um caso; as citações do assistente de autoria dela; e os rascunhos dos tópicos de lacuna de conhecimento detendo suas buscas Imagens, fala e vídeo gerados nestas conversas são excluídos com suas linhas; um trabalho enfileirado na mesma transação remove seus arquivos. | Entradas de auditoria registrando o id do ator e, para algumas ações, o e-mail — retidas deliberadamente, porque uma entrada com seu ator removido é pior que uma referenciando uma conta excluída. O nome de usuário do provedor de identidade que a conta detinha, em `oidc_usernames` sem conta, para que ele nunca vincule a conta Matrix de outra pessoa. Mensagens em conversas que outra pessoa possui ou em salas, e os chats de projeto que ela iniciou, mantidos para a equipe sem iniciador; seus turnos ali são exibidos como os de um ex-membro. Casos de conjunto de dados copiados de suas conversas ou execuções, mantidos com uma marca "anonymised after erasure" e cada link de volta para eles limpo, para que seu curador possa reescrevê-los ou removê-los; uma execução de avaliação os deixa de fora até então. Um caso escrito antes que casos registrassem quem perguntou, cuja conversa foi excluída antes disso, mantém seu texto. Um caso da execução de outra pessoa que ela apenas avaliou mantém sua pergunta e resposta Mídia gerada sem conversa não é vinculada à pessoa e expira após sete dias. |
| Excluir um documento ou uma coleção | As linhas, a tabela de vetores (ou apenas os trechos da coleção, enquanto outra coleção ou trechos que nenhuma coleção possui mantêm a tabela) e o arquivo armazenado, por meio de um fluxo durável após a confirmação; a cópia de análise sob `_rag_tmp`, quando o documento é excluído ou seu trabalho de ingestão executa em seguida, e caso contrário pela varredura horária uma vez que a cópia tem uma hora de idade — dentro de cerca de duas horas do envio. Uma cópia é mantida enquanto seu documento ainda está processando | Nada, uma vez que o fluxo executou, exceto trechos legados sem coleção registrada neles, que podem permanecer até a tabela ser descartada enquanto outra coleção ou o conteúdo de um operador a mantém; contagens `sync_logs` permanecem |
| Excluir uma organização | Tudo com escopo para ela, com a mesma desmontagem adiada — sua mídia gerada por prefixo, inclusive arquivos escritos antes que eles fossem registrados | Coleções pessoais que apenas carregavam o id |

Uma sala não pode ser excluída; seu proprietário a arquiva. Suas mensagens, marcadores de leitura e o que agentes lembram dela (memória com chave `room:web:<room id>`) permanecem, arquivada ou não, até a [retenção](governance.md#retention) da organização removê-los por idade, como ela remove outras conversas e memória de agente, ou a organização ser excluída.

Excluir uma conta tira a pessoa de cada sala primeiro: uma sala que ela possuía vai para quem quer que tenha entrado nela primeiro depois dela, ou é arquivada quando ninguém resta. O que ela escreveu em uma sala permanece, exibido como o de um ex-membro.

Mensagens de canal armazenam apenas o texto do remetente. Rótulos de autor são resolvidos a partir de identidades de canal imediatamente antes do despacho ao modelo, fora das instruções do sistema. O console e ações de copiar, fixar e atalho recebem o corpo simples. Históricos persistidos e execuções pausadas mantêm referências opacas de identidade, e manifestos omitem as partes injetadas de referência de canal. Excluir uma conta remove suas identidades de canal, para que solicitações futuras não possam resolver os rótulos de plataforma daquela pessoa; corpos compartilhados de mensagens permanecem.

Exclusão de conta mantém registros compartilhados da organização. Credenciais privadas do cofre
que a pessoa deixa em uma organização compartilhada se tornam disponíveis sob as
permissões do cofre daquela organização. Para manter uma credencial privada, remova-a do
Vault antes de excluir a conta.

Nenhum destes alcança um backup. Uma restauração traz de volta o que foi apagado, por isso a
expiração do backup é parte da política de retenção e é anotada com ela.

### Clientes WhatsApp { #whatsapp-customers }

Uma [linha pública](channels.md#whatsapp-public-line) responde a pessoas que ninguém vinculou
a uma conta, por isso ela detém dados pessoais sobre pessoas que não são membros.

- **O número de telefone** (`whatsapp_customers.phone`) é escrito quando um remetente não vinculado
  é admitido como um estranho e limpo quando ele vincula. Detentores de
  `channels:manage` o veem inteiro na visualização do cliente e podem buscar por ele. A
  busca envia o número no corpo da requisição, e um rastro de requisição mascara qualquer campo de corpo
  nomeado `phone`, para que o número não chegue a um rastro.
- **Não há retenção automática.** Uma linha de cliente permanece até alguém esquecer
  o cliente ou o bot, organização ou execução ao qual ela pertence ser excluído.
- **Arquivos de estranho** são de propriedade do membro que criou o vínculo, e seguem
  a exclusão de conta daquele membro.

**Forget this customer (Esquecer este cliente)** (ou `channel-forget-customer`) apaga um cliente em todos os
bots WhatsApp da organização. Ele cancela suas execuções em espera, exclui notificações pendentes de
aprovação, e mascara os argumentos, contexto e nota de cada
aprovação em suas execuções. Ele exclui os manifestos das execuções, o que a exclusão de conta
não faz, e os trabalhos de devolução que não estão executando. Seus sandboxes são removidos
após a confirmação. As aprovações são marcadas como expiradas sem uma entrada de auditoria cada; a
única entrada de auditoria para o apagamento registra apenas contagens.

O que ele não alcança:

- **A cadeia de auditoria** mantém as entradas escritas quando aprovações foram pedidas ou decididas.
- **Linhas de tabela que um agente escreveu** para o cliente: uma linha não tem link de volta para o
  cliente, por isso nenhuma pode ser encontrada.
- **As execuções anteriores de um membro** de um período em que a conta de chat estava vinculada.
- **Um turno em andamento** no momento do apagamento. Ele termina ou falha contra a
  conversa excluída, e a próxima mensagem do cliente começa nova.
- **Um trabalho de entrega em execução**, que sobrevive até a varredura de retenção de trabalhos.
- **Redis**, onde uma chave de deduplicação vive por 15 minutos.
- **Logfire e Meta**, que mantêm o que receberam por sua própria retenção, e
  **backups**.

## O que uma implantação tem de decidir e obter { #what-a-deployment-has-to-decide-and-obtain }

O software não pode fornecer nenhum destes. Cada um é evidência que a revisão
pedirá, distinta da capacidade técnica que o torna possível.

- **Um acordo de processamento com cada suboperador configurado** — cada
  provedor que uma linha `model_profiles` ou `organization_secrets` informa, o
  provedor de embedding, LlamaCloud se uma coleção o usa, o fornecedor de busca que o
  `method` de um agente referencia, Logfire, o relé SMTP e o Google se
  o login está habilitado.
- **Uma declaração de localização de dados por provedor**, correspondida ao `base_url` que cada
  perfil realmente usa. Um provedor com um endpoint da UE está apenas na UE se
  o perfil diz isso.
- **Uma exclusão de treinamento por provedor**: a configuração da conta ou termo de contrato
  sob o qual dados de API não são usados para treinamento. A própria posição da plataforma
  é uma frase — ela não treina nada — e o resto é deles.
- **Um acordo de processamento com a Vstorm**, apenas se a Vstorm opera a
  implantação.
- **Um cronograma de retenção** para conversas, arquivos, memória, documentos, execuções
  e auditoria, e a expiração do backup ao lado dele. Até
  o [#1420](https://github.com/vstorm-co/agenticos/issues/1420) impor um,
  retenção é uma exclusão manual.
- **Criptografia de disco ou volume** no host do banco de dados, o volume de mídia e o
  host sandbox, já que o aplicativo não criptografa conteúdo ele mesmo — e uma
  regra de saída no host sandbox se agentes podem executar comandos.
- **As páginas legais** para as quais a implantação faz link, e quem responde a uma solicitação de acesso ou
  apagamento. Os mecanismos estão aqui — `GET /me/data/export` e exclusão de conta
  - mas quem recebe a solicitação e dentro de qual prazo é do
  controlador declarar.

## Verificando uma implantação { #verifying-one-deployment }

Verificações reproduzíveis, a partir do host, contra a implantação em execução. Cada uma imprime
fatos que a revisão pode anexar; nenhuma imprime uma credencial ou os dados de uma pessoa. A partir de
um checkout de origem, execute estes comandos a partir de `backend/` com a configuração da implantação:

```bash
# 1. Can it run, and are the store connections encrypted? `postgres` reports
#    the TLS state of the connection the doctor itself made.
uv run agenticos cmd doctor

# 2. Every sealed credential still opens under the configured master keys.
uv run agenticos cmd vault-rotate --dry-run

# 3. The audit trail's hash chains and their checkpoints, recomputed. Exits
#    non-zero if any chain has been altered.
uv run agenticos cmd audit-verify

# 4. Everything this deployment actually configured: the settings that decide
#    what leaves, every provider and endpoint an agent can reach, the
#    credentials held by purpose, the collections and who embeds them, the
#    servers on your own network, the MCP servers, trigger portals, sync sources
#    and channel bots, the capabilities that reach an address of their own,
#    where runs are traced and how much content a span carries, how much of each
#    store a retention period would reach, and the files under `MEDIA_DIR` no row
#    points at any more.
uv run agenticos cmd data-protection-report --older-than 365
```

Para uma implantação Compose, use a CLI instalada diretamente; a imagem de runtime
não inclui `uv`. Execute a partir do diretório da implantação com os mesmos arquivos Compose,
arquivo de ambiente e opções de projeto que a pilha em execução:

```bash
docker compose exec app agenticos cmd doctor
docker compose exec app agenticos cmd vault-rotate --dry-run
docker compose exec app agenticos cmd audit-verify
docker compose exec app agenticos cmd data-protection-report --older-than 365
```

O item 4 é o que anexar. Ele imprime configuração e contagens e nunca
conteúdo: nenhum texto de mensagem, nenhum documento, nenhum valor de segredo e nenhuma dica de um, e
uma configuração detendo uma credencial é relatada como definida ou não definida em vez de impressa.

`--older-than` é o período de retenção sob consideração, em dias, e a
última coluna de sua tabela de retenção conta as linhas criadas antes dele. O trabalho diário
`apply-retention` já varre cada organização por seus próprios
períodos de [retenção](governance.md#retention), medindo algumas classes a partir de sua
última atividade em vez de sua criação, e nenhuma varredura alcança `embed_visitors`
ou `app_admin_audit_logs`. Por isso uma linha contada ali não é necessariamente uma que um
período removeria; a nota da tabela diz quais armazenamentos a varredura alcança.

Sua última seção conta os bytes que nenhuma linha informa mais. Excluir uma conversa
ou uma conta agora desvincula seus anexos após a confirmação, por isso aquele caminho
não adiciona mais a ele; o que ele ainda encontra é o que antecede aquelas exclusões, além de um
desvinculamento que uma varredura de melhor esforço não concluiu.

O diretório temporário de análise é
excluído, não tendo linha por design; o trabalho horário `sweep-rag-scratch` remove uma
cópia cujo documento sumiu ou não está mais processando.

Mídia gerada é contada desde que
`generated_media` registra cada arquivo, por isso o que aparece sob um diretório `generated_<org>`
é na maior parte um arquivo gerado antes que aquela tabela existisse, que vai apenas
com sua organização. Ele também pode ser um arquivo cujo desvinculamento falhou depois que sua linha
foi excluída, ou um ainda sendo salvo, antes que sua linha seja escrita. Todo o resto contado ali é bytes que o produto
não consegue mais encontrar e não consegue excluir. Ele relata um diretório e uma contagem em vez de um
nome de arquivo, porque um caminho armazenado mantém o nome sob o qual o arquivo foi enviado.

Duas seções são lidas do que executa em vez de uma tabela. **Destinos de
capacidade** lista as capacidades às quais um agente está vinculado que têm acesso a um endereço
próprio — `web_research` busca por meio do DuckDuckGo sem credencial e
portanto nenhuma linha em nenhum outro lugar no relatório — e **Rastreamento** é lido de cada
versão executável: a padrão, e aquela que cada
[ambiente](environments.md) nomeado fixa, porque uma execução por meio daquele ambiente usa
a observabilidade daquela versão em vez da padrão.

O que nenhum comando pode produzir é a outra metade desta página: os acordos,
localizações e exclusões de treinamento da seção anterior. Anexe aqueles ao lado da
saída.

## Condições abertas para uma primeira implantação { #open-conditions-for-a-first-rollout }

Afirmadas para a implantação contra a qual esta página foi escrita, e verdadeiras de qualquer
implantação até cada uma fechar.

**No código, e permanentes:**

- Rastros carregam conteúdo completo a menos que um agente defina `observability.content` como
  `none`. Não há meio-termo filtrado e não haverá um: uma
  exportação parcialmente limpa é uma garantia que ninguém pode auditar
  ([#1616](https://github.com/vstorm-co/agenticos/issues/1616)).
- **Conteúdo em repouso é do operador.** Corpos de mensagens, documentos e seus
  vetores, e workspaces sandbox são colunas e arquivos em claro; o cofre
  sela credenciais, não conteúdo. Arquivos enviados podem ir para um armazenamento compatível com S3
  que os criptografa no lado do servidor, mas o banco de dados e o volume de mídia
  são protegidos por criptografia de disco ou volume ou não são protegidos.
- **Uma sala não pode ser excluída.** Arquivar a oculta, mas não apaga nada: suas
  mensagens e o que agentes lembram dela permanecem até o período de retenção da organização
  removê-los ou a organização ser excluída
  ([#3902](https://github.com/vstorm-co/agenticos/issues/3902)).

**Fechadas, e respondidas acima em vez de aqui:** a evidência de adulteração da trilha de auditoria (#1622, #1648), o modo de conteúdo de rastro por agente e sua herança por
especialistas (#1413, #1699), rastreamento no processo que executa um agente disparado
(#1700), a matriz de controles HIPAA e SOC 2 em [Segurança](security.md#controls-matrix)
(#1412), apagamento e exportação dos dados de uma pessoa (#1421), o backend S3 com
criptografia no lado do servidor (#1423), e login OIDC genérico (#1419).
Rastros não têm meio-termo filtrado e não ganharão um
([#1616](https://github.com/vstorm-co/agenticos/issues/1616)); `none` é a
resposta para uma implantação que não pode exportar conteúdo.

**Na implantação, decidido por seu operador:** os acordos, localizações,
exclusões de treinamento, cronograma de retenção, expiração de backup, criptografia de disco, saída sandbox
e páginas legais da seção anterior. Cada um é o tipo de evidência que
`data-protection-report` deliberadamente não consegue produzir.

Uma revisão que encontra cada linha acima fechada ou aceita por escrito tem
o que esta página pode lhe dar. O resto é da implantação.

## Diagnósticos da implantação { #deployment-diagnostics }

O coletor recebe saúde da instalação, faixas amplas de uso, contagens agrupadas de falhas
(um componente, um código de erro fechado e uma contagem, nunca texto de exceção) e
presença pseudônima em primeiro plano, que cada navegador ou aplicativo com login envia para ele
diretamente. O relatório está habilitado por padrão, inclusive atualizações com
arquivos `.env` mais antigos, e o coletor padrão é um endereço remoto,
`https://analytics-agenticos.testapp.ovh`. Veja [configuração de diagnósticos](configuration.md#diagnostics)
para os campos exatos, retenção, como apontá-lo para seu próprio coletor, e como
desligá-lo com `DIAGNOSTICS_ENABLED=false`.

## Dados da ponte iMessage { #imessage-bridge-data }

O canal opcional iMessage envia texto de mensagem e arquivos explicitamente anexados por meio do Mac BlueBubbles configurado da organização e do Apple Messages. O Mac e sua conta Apple são lugares adicionais onde cópias podem permanecer. O AgenticOS armazena endereços vinculados, conversas de canal, execuções e envios sob as regras existentes de retenção e apagamento de canal; excluí-los aqui não exclui cópias no Mac ou no Messages. Notificações privadas exigem uma rota explícita; conversas em grupo nunca herdam memória privada de perfil.

A senha do servidor e uma credencial separada de retorno são seladas no cofre. O cliente HTTP mantém sua senha fora de URLs de requisição visíveis ao cliente; a própria ponte ainda recebe sua credencial de consulta exigida, por isso seu operador deve proteger seus próprios logs e rede.

## OAuth do Copilot { #copilot-oauth-storage }

Tokens de acesso OAuth pessoais do Copilot usam o armazenamento existente de credenciais de modelo selado para o usuário; nenhum recurso alternativo de chave da organização ocorre. O estado de autorização de dispositivo é vinculado a proprietário/tenant/agente e expira no Redis; tokens nunca chegam a respostas de API ou detalhes de auditoria. Novos logins, substituição de chave e desconexão avançam uma geração no banco de dados na mesma transação. Esses metadados sobrevivem à exclusão da chave para recusar concessões pendentes mais antigas, são incluídos na exportação de dados pessoais do proprietário sem o valor da geração, e são removidos com a exclusão do vínculo ou do usuário. Desconectar remove a credencial local; revogue o aplicativo OAuth separadamente no GitHub.
