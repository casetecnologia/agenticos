---
source_sha: "939711648d5b"
---

# O aplicativo de telefone { #the-phone-app }

Sobreposições nativas de privacidade ocultam o conteúdo da conta antes que iOS e Android capturem prévias do alternador de aplicativos, inclusive quando o bloqueio biométrico está desligado. Voltar ao aplicativo ainda segue sua política biométrica. Notificações e outros links que não são de autenticação não cancelam um login OAuth já esperando no navegador do sistema.

O OAuth nativo usa PKCE S256. O aplicativo mantém um verificador privado; o callback carrega apenas seu desafio público. O verificador é enviado no corpo da requisição de troca, nunca em uma URL. Sair limpa as prévias nativas de notificações do telefone.

O console funciona no navegador de um telefone e pode ser adicionado a uma tela inicial como um aplicativo. O aplicativo de telefone do AgenticOS, para iOS e Android, acrescenta o que apenas um aplicativo pode fazer: a tela de bloqueio, a Dynamic Island, widgets, a folha Share, push enquanto está fechado e um bloqueio próprio. Como o [aplicativo desktop](desktop.md), é uma casca em torno do próprio console da implantação, portanto o login, as permissões e as verificações de tenant são do console.

> **Captura de tela pendente — o aplicativo de telefone, uma atividade ao vivo e os widgets.**

É um aplicativo [Tauri](https://tauri.app) em `mobile/`, com as metades nativas — Swift para iOS, Kotlin para Android — sob `mobile/src-tauri/`.

## Disponibilidade e autoinstalação { #availability-and-self-installation }

!!! info "iPhone na App Store, Android para desenvolvimento"

    O aplicativo iPhone está na [App Store](https://apps.apple.com/app/agenticos-by-vstorm/id6841941462). Ele conecta a uma implantação do AgenticOS operada por você ou sua organização; nós não fornecemos um servidor AgenticOS hospedado. O Android não está no Google Play e não tem download de versão suportado: compile e instale você mesmo, como descrito abaixo.

O fluxo de trabalho **Apps** compila um APK Android de depuração e um aplicativo simulador iOS não assinado. Essas são verificações de desenvolvimento, não versões de loja. Uma compilação de simulador iOS não pode ser instalada em um iPhone físico. Executar em um dispositivo real exige sua própria assinatura e provisionamento para o aplicativo e suas extensões.

De um clone, instale Rust e a cadeia de ferramentas da plataforma: Xcode no macOS para iOS, ou Android SDK, NDK e JDK para Android. Depois:

```bash
cd mobile
bun install --frozen-lockfile
bun run ios        # iOS development on macOS
# or
bun run android    # Android development
```

Insira o endereço da sua implantação quando o aplicativo iniciar. Ele deve ser acessível a partir do telefone; `localhost` em um telefone refere-se ao telefone, não ao seu computador de desenvolvimento. A [versão de navegador/tela inicial](#installing-the-console-instead) permanece uma opção sem compilar o aplicativo nativo.

A tela de boas-vindas oferece **Scan a code** e **Enter the address** e, abaixo delas, **I don't have a server**. Essa tela explica que o AgenticOS executa em um servidor ao qual o telefone conecta, que uma empresa já pode executar um e que o aplicativo desktop executa o AgenticOS em um computador. **Get the desktop app** abre a [versão no GitHub](https://github.com/vstorm-co/agenticos/releases/latest) no navegador do sistema. Um workspace local de um aplicativo desktop responde apenas no loopback daquele computador, portanto a tela diz claramente que o telefone precisa de um servidor a que ele possa ter acesso; o telefone não pode conectar ao workspace local.

O fluxo de trabalho de release opta por cada plataforma separadamente. O Android usa `AGENTICOS_MOBILE_RELEASES_ENABLED=true`. O iOS usa `AGENTICOS_TESTFLIGHT_ENABLED=true` e a configuração de assinatura em [versões de aplicativos](desktop.md#installers-and-updates). Com `AGENTICOS_APP_STORE_SUBMISSION_ENABLED=true`, uma release que mudou o aplicativo também vai para revisão da App Store. Compilações regulares de CI permanecem habilitadas.

## Entrando { #signing-in }

Escanear mostra primeiro o nome e o e-mail da conta de destino. Confirme a conta para entrar; cancelar deixa a sessão atual inalterada. Mostrar prévia nunca consome o código nem estende seu tempo de vida de um minuto.

**Configurações → Mobile app** no console mostra um código QR; escaneá-lo com o aplicativo permite confirmar entrar como você. Mostrar um pede que você confirme que é você se entrou há algum tempo. Um código funciona uma vez, por um minuto, enquanto a sessão do console que o mostrou ainda está conectada, e a sessão do telefone só é aberta após a confirmação, sob o próprio nome do telefone. Digitar o endereço do servidor e entrar também funciona. A sessão sobrevive a reinicializações, e o aplicativo bloqueia atrás de Face ID, Touch ID ou impressão digital após cinco minutos ausente.

**Active sessions**, em Configurações → Account & security, lista todos os dispositivos conectados: "AgenticOS for iOS 0.2.0" para o aplicativo, o navegador caso contrário, e quais deles recebem push. Revogar um ali desconecta aquele aplicativo de imediato.

Para apagar uma conta regular, abra **Configurações → Account & security → Delete account**. Confirme que é você se entrou há algum tempo.

Se uma conexão inicial ou retorno de login não terminou de carregar após 30 segundos, o aplicativo retorna ao formulário do servidor com o endereço salvo e uma mensagem de conexão. Tente novamente ou insira outro endereço. Uma página offline em cache que carrega com sucesso permanece aberta.

## Prontidão da conexão e servidores salvos { #connection-readiness-and-saved-servers }

Do login ou registro, toque em **Switch server** para abrir conexões salvas.

Depois de entrar, **Finish setting up this phone** verifica a conta, um agente publicado disponível, bloqueio do aplicativo e notificações. Contas existentes recebem a mesma revisão quando configurações ainda estão ausentes. Continue adia a configuração opcional; revisite-a em **Configurações → Mobile app**. Um conjunto alterado de configurações ausentes é revisado novamente. O acesso à câmera é solicitado ao escanear, o acesso ao microfone ao iniciar voz, nunca por verificações de prontidão. Notificações iOS negadas oferecem um botão de configurações do sistema; voltar ao aplicativo verifica novamente a permissão.

**Configurações → Mobile app → Switch server** abre conexões salvas. Dê um nome a um servidor, escaneie outro código de pareamento ou insira outro endereço. Até 20 servidores são mantidos. Instalações existentes migram seu endereço atual automaticamente. Voltar a um servidor salvo abre seu chat e usa sua sessão persistente. Cookies e armazenamento offline não são copiados entre origens; sair ou trocar de conta continua limpando o cache de dispositivo daquela conta. Servidores salvos diferentes devem usar nomes de host diferentes: cookies não são isolados por porta. Remover uma entrada salva não apaga seu armazenamento do navegador; saia primeiro antes de compartilhar o telefone.

Trocar cancela o registro de push do servidor anterior antes de abrir o seletor; conectividade com aquele servidor é exigida se ele tiver um registro de push. Habilite push no próximo servidor explicitamente. O aplicativo não mantém push em segundo plano de vários servidores habilitado junto. Políticas de servidor e bloqueio gerenciadas pela organização têm precedência; desabilitar o bloqueio do aplicativo exige autenticação do dispositivo.

Trocar também limpa Live Activities antigas, ações pendentes e fixações de widget. Toques em notificações nativas estão vinculados ao login que registrou push, de modo que uma notificação atrasada não pode abrir a conversa de um servidor diferente.

Mudar a conta vinculada limpa notificações Android já exibidas. Trocar de servidor também remove agentes fixados das ações rápidas do ícone do aplicativo iOS.

## Privacidade de notificações { #notification-privacy }

Live Activities de aprovação mostram a ação e o agente que a solicita. Abra a aprovação para ver seus argumentos e decidir.

Preferências de notificação do telefone pertencem ao login atual. **Configurações → Notificações** pode ocultar texto de notificação; configurações do chat podem silenciar uma conversa. Ambas são aplicadas no servidor antes que um payload APNs ou Web Push seja enviado, portanto funcionam com o aplicativo fechado. Um chat visível e focado renova um arrendamento de supressão de 90 segundos a cada 30 segundos. Sair do chat ou colocar o aplicativo em segundo plano limpa o foco; um processo morto sem limpeza deixa no máximo o tempo de vida do arrendamento. Essas escolhas afetam push, não a caixa de entrada no aplicativo nem Live Activities em andamento.

O teste relata aceitação pelo serviço de push, não exibição confirmada em um telefone específico. Verifique a tela de bloqueio ou a central de notificações. O Android usa UnifiedPush e oferece um guia de instalação do ntfy quando nenhum distribuidor está instalado; o iOS relata uma configuração APNs da organização ausente separadamente de permissão negada do sistema operacional. Nenhuma dependência do Firebase é acrescentada.

## Push { #push }

| Onde | Por meio de | Ligado em |
|---|---|---|
| iPhone | Serviço de push da Apple, com a própria chave APNs da organização (Admin → Configurações) | Configurações → Notifications do aplicativo |
| Android | ntfy (ntfy.sh ou servidor próprio de uma empresa), não o do Google | Configurações → Notifications do aplicativo, com o aplicativo ntfy instalado |
| Um navegador, ou o console adicionado a uma tela inicial | Web Push, com a própria chave da implantação | Configurações → Notifications |

As notificações de cada evento — e-mail, push — são escolhidas por evento em Configurações → Notifications, onde o cabeçalho de coluna de um canal também o liga ou desliga para todos os eventos de uma vez. Uma notificação abre sua página pelo bloqueio do aplicativo.

Uma mensagem em uma sala ou uma mensagem direta chega aos telefones e navegadores das outras pessoas nela, a menos que a tenham lido em poucos segundos. Uma resposta em uma thread alcança as pessoas que escreveram naquela thread. Uma sala mostra uma notificação por vez, a mais nova. Nada é enviado sobre uma sala que você silenciou ou de alguém que você bloqueou, e durante **Focus** ela chega sem som. Uma mensagem que menciona você é contada como menção em vez disso. A resposta de um agente em seu próprio chat alcança você quando você saiu dele.

Push registrado por um login para quando aquela sessão é revogada ou expira. Um token vinculado só recebe entrega quando sua sessão pertence ao mesmo usuário. Assinaturas mais antigas sem sessão registrada mantêm sua permissão permanente; remova-as e registre-as novamente para vinculá-las ao dispositivo atual.

Prévias APNs são encurtadas para caber no payload completo de 4 KiB; uma URL de roteamento grande demais abre o painel em vez disso. Uma divergência de tópico ou ambiente APNs mantém o registro do dispositivo para que um administrador possa reparar a configuração. Se pelo menos um dispositivo aceitou um push antes do prazo de entrega, a varredura
 marca como enviado em vez de tentar novamente dispositivos já notificados.

## Fora do aplicativo { #outside-the-app }

**Atividades ao vivo** — a tela de bloqueio e a Dynamic Island no iOS, uma notificação contínua no Android — mostram o que está ao vivo para você:

- suas execuções em andamento, com um relógio;
- uma aprovação esperando por você, com Review approval;
- uma pergunta que um agente está esperando você responder, que abre sua conversa;
- uma chamada de voz em andamento, com seu relógio, dizendo quando o agente pergunta algo.

Depois que você desbloqueia o aplicativo, **Review approval** abre aquela requisição na fila. O aplicativo verifica se ela ainda está pendente e mostra seus argumentos. Escolha Approve ou Reject no aplicativo. Se a solicitação não estiver mais disponível, feche o aviso para voltar à lista. Links mais antigos abrem a fila sem tomar uma decisão.

**Widgets.** O widget de relance conta as aprovações esperando por você e suas execuções em andamento, com o horário em que foram contadas, e a parcela do orçamento mensal da organização restante quando ele tem um teto. O widget de agentes fixados abre um novo chat com um agente que você fixou em sua página; no Android, a fixação também coloca um atalho de iniciador vestindo o rosto do agente. As contagens são do próprio console, atualizadas sempre que ele as lê.

No iPhone, o widget de chat rápido abre um novo chat, Inbox ou Agents. Seus botões de voz iniciam ditado ou uma chamada. O widget de chats recentes tem links para até duas de suas conversas. Ele mostra o nome do agente e o horário, sem o título do chat nem o texto da mensagem. Ele pula chats silenciados e arquivados. Ocultar prévias de notificação também oculta a lista. Abra o aplicativo para atualizá-la.

**Atalhos.** O menu de pressão longa do ícone do aplicativo, Shortcuts e Siri, o Action Button e o Control Center no iOS, e um bloco Quick Settings no Android iniciam uma chamada de voz, ditado, um novo chat ou as aprovações.

**Share to AgenticOS.** A folha Share de qualquer aplicativo oferece AgenticOS: texto, links, fotos e arquivos (até 20 MB cada) caem em uma nova mensagem. Nada é anexado enquanto o aplicativo está bloqueado.

## No aplicativo { #in-the-app }

- **Quem responde.** O agente selecionado aparece no centro superior do chat. Toque no nome para escolher um agente ou fluxo de trabalho para a próxima mensagem. Toque em `+` para mudar o modelo ou o modo de aprovação, ou para anexar um arquivo. Em uma lista longa, procure por nome ou descrição. Use a estrela para definir o agente padrão para novos chats.
- **Painéis e listas.** Puxe para baixo na alça ou no título de um painel para fechá-lo. Solte após uma puxada curta e lenta para manter o painel aberto. Quando você volta direto de uma página de detalhe, a lista destaca a linha que você abriu se ela ainda estiver disponível.
- **Intervalo de datas.** Em **Visão geral** ou **Atividade**, toque no período e escolha **Custom range**. Toque em duas datas em qualquer ordem. Você pode trocar de mês entre toques. Toque em **Voltar** para voltar às predefinições sem aplicar um intervalo.
- **Inbox.** Abra a conversa de um achado a partir da linha ou inicie uma discussão com um agente. O menu contém as ações restantes.
- **Chat em um telefone.** Use `+` para escolher Camera, Photos ou Files. No iPhone e no Android, o seletor selecionado abre diretamente. Se ele falhar, tente novamente a partir do compositor sem perder seu rascunho. Toque em um anexo para ver sua prévia antes de enviar. O microfone dita no rascunho. Quando chamadas de voz estão disponíveis, Call é a ação primária em um rascunho vazio e vira Send depois que você acrescenta texto ou um anexo. Deslize lateralmente pela Inbox um item por vez. Toque no editor para dobrar Inbox e prompts sugeridos. Enviar uma mensagem dispensa o teclado.
- **Ditado no iPhone.** Se o agente usa ditado do servidor, seu provedor transcreve o áudio. Caso contrário, permita reconhecimento de fala quando o iOS pedir. Você pode ditar por até um minuto por vez, ou menos se sua organização definir um limite mais curto.
- **Controles de toque.** Em uma tela estreita de fluxo de trabalho, abra o menu de zoom para arrumar o grafo. Os botões de mão, seleção e ajuste e as ações de caso do conjunto de dados têm alvos de toque separados.
- **Gestos.** Deslize uma aprovação em espera para a direita para aprová-la ou para a esquerda para rejeitá-la, e puxe uma página para baixo para lê-la novamente, com um toque háptico quando soltar agiria.
- **Páginas se movem como as do próprio telefone.** Uma página aberta desliza da borda final e uma para a qual se volta, da borda inicial. Movimento reduzido desliga isso.
- **A interface nativa do próprio telefone.** No iPhone, a barra de status, o teclado e as folhas do sistema seguem o tema do console em vez de apenas o do telefone. Toque na barra de status para rolar de volta ao topo. O teclado abre sem a barra anterior, próximo e Done do navegador; arraste a página para guardá-lo.
- **Um título que permanece à vista.** Assim que o título de uma página rola para cima sob a barra superior, a barra o mostra. Um toggle faz clique sob o dedo conforme vira.
- **Menu do telefone.** Botões flutuantes abrem navegação e configurações do chat. Toque em **Responder** abaixo da resposta mais recente ou mantenha o espaço ao lado de qualquer mensagem para abrir suas ações. Mantenha o próprio texto para selecioná-lo. No menu da conta, abrir Language fecha Appearance e vice-versa. No aplicativo e em um navegador de telefone, **Chat** mantém busca, o alternador de organização, New chat, Inbox e notificações ao alcance. Em um chat, o menu lista suas conversas. Configuração guiada e sua conta ficam embaixo. Selecione **Developer** para todas as páginas disponíveis para você. Cada navegador ou aplicativo lembra sua própria escolha. Deslize para a direita para voltar em Configurações, Admin e visualizações de detalhe. Em páginas de nível superior, deslize para a direita para abrir o menu. Deslize para a esquerda para fechar o menu. Deslize por um cartão da Inbox para navegar pelos outros itens.
- **Editar documentos.** Toque no lápis na prévia do aplicativo para editar um rascunho. Ferramentas de formatação ficam acima do teclado. Deslize pela barra de ferramentas para mais ferramentas. Abra **⋯** para fonte, histórico, dados vinculados e compartilhamento.
- **Anexos no iPhone.** Photos e Files abrem em meia altura. Arraste a alça para cima para ver mais ou deslize para baixo para cancelar.
- **Consentimento antes da primeira mensagem.** O aplicativo de telefone pergunta uma vez por conta antes que qualquer coisa seja enviada a um modelo. A requisição referencia os provedores de IA e modelos configurados em sua organização. O compositor abre depois que você concorda, e o acordo é armazenado com a conta, de modo que uma reinstalação ou um segundo telefone não pergunta novamente. Veja [proteção de dados](data-protection.md#what-leaves-the-deployment).
- **Relatar e bloquear.** A bandeira sob uma mensagem [relata-a](governance.md#reported-messages) e pode bloquear um colega de equipe.
- **Botões redondos e folhas.** Os botões da barra superior são redondos e flutuam sobre a página, e sua borda só aparece quando a página passa sob ela. Uma folha tem seu botão de fechar à direita e seu título centralizado. Toque na linha acima de uma resposta, como "Worked for 12s · 3 steps", para abrir suas etapas em uma folha, em uma linha do tempo.

O formulário de login e o chat cabem na área visível acima do teclado, incluindo a barra de status e o indicador home. Controles de toque mantêm um alvo completo de toque mesmo quando seu ícone é pequeno; ações como copiar e dispensar dicas permanecem visíveis sem passar o mouse. O login nativo não é coberto pelo banner de cookies do navegador.

## Sem rede { #without-a-network }

O aplicativo de telefone, o aplicativo desktop e o console adicionado a uma tela inicial mantêm uma cópia no dispositivo por sete dias: a lista de conversas, as vinte conversas abertas por último com seus arquivos mais novos, a fila de aprovações e o gasto, as falhas e as conversas para retomar do painel. A cópia é selada com uma chave que nenhum script pode ler e excluída ao sair ou trocar de organização; uma aba simples de navegador não mantém nada.

Offline, o console mostra a cópia salva e quando ela foi salva. Mensagens em fila sobrevivem ao fechamento do aplicativo. O chat aberto envia mensagens em espera quando a conexão retorna. Toque em **View queue** para ver contagens por chat e abra cada outro chat para enviar suas mensagens. Retome mensagens pausadas no chat. Uma mensagem que o servidor recusou permanece marcada “Not sent” com o motivo até você tentar novamente ou removê-la.

## Instalar o console em vez disso { #installing-the-console-instead }

Em um navegador que pode instalá-lo, uma faixa sob o cabeçalho do console oferece isso: sua própria janela, push e um ícone de tela inicial, sem os extras nativos acima. Em um iPhone, ela diz como — Share, depois Add to Home Screen. Dispensada uma vez, ela não volta naquele navegador.

## Gerenciamento de dispositivo { #device-management }

Uma organização pode definir o servidor ao qual o aplicativo conecta, bloqueá-lo para que a pessoa não possa apontar o aplicativo para outro lugar e forçar o bloqueio biométrico ligado ou desligado — chaves `serverUrl`, `serverLocked` e `biometricLock` (`person` | `on` | `off`) nas configurações gerenciadas do Android e na configuração gerenciada de aplicativo do iOS (AppConfig). Uma política que não pode ser lida é ignorada em vez de bloquear alguém para fora.

## Onde ele fica na árvore { #where-it-sits-in-the-tree }

- `mobile/src-tauri/src/` — os plugins Rust que o console chama: atividades ao vivo (`live.rs`), widgets (`widget.rs`), fixações, compartilhamento, push e configuração gerenciada.
- `mobile/src-tauri/ios/Sources/AgenticOSNative/` — os plugins iOS e os tipos que a extensão de widget compartilha com o aplicativo.
- `mobile/src-tauri/gen/apple/Widgets/` — os widgets, controles e atividade ao vivo.
- `mobile/src-tauri/gen/android/` — o projeto Android: os plugins, os widgets e seus layouts.
- `frontend/src/components/mobile/` — a metade do console: o que está ao vivo, as contagens do widget, as ações que o aplicativo devolve.

## Recapitulação { #recap }

- **O console fica no servidor.** O aplicativo o abre e acrescenta as próprias superfícies do telefone.
- **Ao vivo fora do aplicativo**: execuções, aprovações, perguntas e chamadas na tela de bloqueio; contagens, orçamento e agentes fixados em widgets.
- **Push sem Google** no Android, com a própria chave da organização no iPhone.
- **Uma cópia no dispositivo**, selada, para quando não há rede.
