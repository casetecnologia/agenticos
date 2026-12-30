---
source_sha: "1bf391713855"
---

# O aplicativo desktop { #the-desktop-app }

O OAuth nativo usa PKCE S256. O aplicativo mantém um verificador privado; o callback carrega apenas seu desafio público. O verificador é enviado no corpo da requisição de troca, nunca em uma URL. Sair limpa as prévias nativas de notificações do telefone.

Desvincular, sair ou trocar de servidor limpa pastas aprovadas, serviços locais, consentimentos de computador inteiro e de tela. O pareamento mostra uma prévia da conta antes de consumir o código de uso único. As permissões de pasta de rotinas compartilhadas sobrevivem à expiração da sessão e ao novo pareamento com a mesma conta e o mesmo servidor verificados. Elas permanecem inativas até que essa identidade seja verificada novamente; a desvinculação explícita, a saída ou a troca de servidor/conta as remove.

Um delegado publicado que precisa deste computador pode pedir pelo mesmo chat, mesmo quando seu agente principal executa na nuvem. O consentimento pertence ao agente principal que inicia a execução (run). Delegados de codificação locais solicitam acesso total; delegados aninhados usam esse workspace (espaço de trabalho) do dispositivo aprovado sem compartilhá-lo com delegados de nuvem não relacionados. Cancelar um comando ou deixar seu tempo esgotar encerra também seus processos descendentes.

O AgenticOS executa em um navegador, e é assim que a maioria das pessoas o usa. O aplicativo desktop é para quem quer mais dele no próprio computador: o console em uma janela própria, uma pergunta rápida de qualquer lugar, o Blobby no desktop e — a parte que um navegador não consegue fazer — os próprios agentes da pessoa trabalhando em uma pasta neste computador e em sua tela. Nada na plataforma precisa dele.

> **Captura de tela pendente — o aplicativo desktop, o Blobby e a pergunta rápida.**

O aplicativo dentro da janela é o mesmo console Next.js que o servidor já serve, carregado a partir do servidor, portanto carrega o mesmo login, as mesmas permissões e as mesmas verificações de tenant (organização) que uma aba do navegador teria. É uma casca [Tauri](https://tauri.app) em `desktop/`.

!!! note "É uma casca, não uma compilação do frontend"

    `frontend/` é um aplicativo Next.js com uma metade de servidor — manipuladores de rota fazendo proxy para o backend, cookies de sessão que eles definem, middleware escolhendo o idioma e páginas renderizadas no servidor. Nada disso executa dentro de um binário desktop, então a casca nem tenta: ela abre a URL da implantação (deployment) como um navegador faria. Uma implantação é o que você instala; o aplicativo é como você a abre.

Sem uma preferência salva, o desktop começa com o tema **Sistema** e o visual **Glass**. Um tema ou visual salvo explicitamente tem precedência.

Em **Controles do chat → Computer use**, selecione **Local computer** para dar a esta conversa ferramentas de captura de tela, mouse e teclado mesmo quando o agente não tem vínculo de Computer use. A escolha é independente de Browser e Work on: ela não concede uma pasta nem acesso a comandos, e o agente publicado permanece inalterado. A pessoa que inicia deve ter seu próprio dispositivo pareado conectado; o consentimento nativo de tela e as permissões do sistema operacional continuam se aplicando.

Voltar de System Settings atualiza a prontidão mesmo quando a webview permanece visível. Se Screen Recording estiver habilitado, mas o acesso ainda for negado, encerre e reabra a cópia em execução e depois atualize. As permissões podem diferir entre uma compilação instalada e uma cópia de teste ad-hoc.

As tarefas ACP locais param após 16.384 eventos de entrada ou 8 MiB de atualizações serializadas cumulativas, incluindo a repetição da sessão. O erro é explícito e o adaptador é fechado.

Um pin de certificado de editor confirmado exige o material de assinatura correspondente: com a assinatura Developer ID ligada, uma credencial da Apple ausente interrompe a release, e na alternativa de contingência (fallback) autoassinada, um MACOS_SELF_SIGNED_P12 ausente faz isso. A assinatura de release ad-hoc está disponível apenas com uma distribuição sem pin.

## Instalando o aplicativo { #installing-the-app }

Baixe o pacote para o seu computador da [versão no GitHub](https://github.com/vstorm-co/agenticos/releases/latest). Você não precisa de Rust nem de ferramentas de desenvolvimento para instalar uma versão.

- **macOS:** escolha Apple silicon ou Intel, abra o `.dmg` e arraste o AgenticOS para **Applications** seguindo a seta. Inicie-o a partir de Applications e ejete a imagem de disco.
- **macOS pela linha de comando:** `curl -fsSL https://raw.githubusercontent.com/vstorm-co/agenticos/main/scripts/install_macos.sh | bash` baixa a versão, confere seu SHA-256 com o publicado junto dela, copia o aplicativo para Applications e limpa a marca de download somente daquele aplicativo. `brew install --cask vstorm-co/agenticos/agenticos` faz o mesmo pelo [tap do projeto](https://github.com/vstorm-co/homebrew-agenticos). O script também recusa um aplicativo não assinado pelo certificado que o projeto fixa em `scripts/macos_signing_identity.txt`.
- **Windows:** abra o instalador `setup.exe`. Ele segue o idioma do seu sistema e instala para o seu usuário sem exigir direitos de administrador. Abra o AgenticOS pelo menu Iniciar. Um pacote `.msi` também está disponível para implantações gerenciadas.
- **Linux:** abra o pacote `.deb` ou `.rpm` no instalador de software da sua distribuição. Para uma instalação portátil, marque o `.AppImage` como executável em suas propriedades de arquivo e abra-o.

A primeira inicialização guia você pela conexão a um servidor ou pela criação de uma instância local. O Docker só é necessário para uma instância local; o assistente o detecta e oferece um download quando ele está ausente. A instalação não concede acesso à tela nem ao microfone.

[Se o macOS ainda mostrar um aviso](howto/macos-warning.md).

### Widgets de desktop no macOS { #desktop-widgets-on-macos }

No macOS 14 ou posterior, inicie o aplicativo instalado uma vez, depois clique com o botão direito no desktop, escolha **Edit Widgets** e procure por **AgenticOS**. O widget pequeno abre o Quick Ask; o widget médio também abre Chat, Inbox e Activity. Os widgets seguem a aparência do sistema e contêm apenas atalhos, sem dados da conta. Um clique em widget nunca inicia gravação nem uma chamada.

O CI de release compila pacotes nativos para Mac (Apple silicon e Intel), Windows e Linux. Os pacotes do macOS são assinados com o certificado Developer ID Application da VSTORM SP Z O O e notarizados pela Apple, portanto um DMG baixado em um navegador abre sem o diálogo **Apple could not verify**. Os downloads do atualizador ainda exigem uma assinatura válida da chave do atualizador da versão.

Após uma atualização ad-hoc, o macOS pode pedir novamente acesso ao microfone, Screen Recording, Accessibility ou Keychain. Se o pareamento do dispositivo for perdido, reconecte o dispositivo. As assinaturas do atualizador verificam o pacote, mas não fornecem uma identidade de assinatura estável da Apple.

O macOS mantém as concessões de Screen Recording e Microphone entre atualizações porque elas estão vinculadas à identidade de assinatura. A primeira atualização de uma versão autoassinada (1.117.0 e anteriores) para uma notarizada muda essa identidade, então o macOS pede essas permissões mais uma vez. Atualizações posteriores as mantêm.

## Pacote nativo do Arch Linux { #native-arch-linux-package }

Baixe `agenticos-VERSION-1-x86_64.pkg.tar.zst` da versão no GitHub e instale-o com `sudo pacman -U ./agenticos-VERSION-1-x86_64.pkg.tar.zst`. Substitua `VERSION` pelo número da versão. O Pacman resolve as dependências de sistema declaradas, incluindo WebKitGTK 4.1. Este pacote não inclui o WebKitGTK nem a biblioteca cliente Wayland.

Baixe `SHA256SUMS.arch` ao lado do pacote e verifique-o com `sha256sum -c SHA256SUMS.arch` antes da instalação. Esses pacotes de versão não são assinados pelo chaveiro do Arch Linux.

Atualize baixando o pacote mais novo e executando o mesmo comando `pacman -U`. Remova-o com `sudo pacman -R agenticos`; as configurações pessoais permanecem em seu diretório home. **Check for Updates…** explica essa política do gerenciador de pacotes em vez de baixar um AppImage. Não há repositório pacman automático nem publicação oficial no AUR.

A receita mantida é `packaging/arch/PKGBUILD.in`. `scripts/build_arch_package.sh OUTPUT_DIRECTORY` gera uma receita versionada e um arquivo com checksum a partir do commit atual do Git e depois executa o makepkg como um usuário comum. Compile dentro de um ambiente Arch x86_64 atualizado, com as dependências de compilação e de execução da receita instaladas. O fluxo de trabalho de release repete essa compilação para cada versão de plataforma; as dependências contínuas do sistema são resolvidas no momento da compilação.

O job nativo de CI do Arch instala o pacote, atualiza sua revisão de pacote, confere propriedade e remoção e executa a verificação isolada de renderização WebKit do executável instalado sob Xvfb/X11 e Weston/Wayland headless. Seu artefato `arch-native` registra caminhos de bibliotecas, versões de pacotes e logs de renderização. Essas verificações renderizadas por software não estabelecem compatibilidade com toda GPU física, versão do Mesa, compositor ou instalação do CachyOS.

## Executando-o { #running-it }

O assistente de primeira execução começa com uma escolha de idioma e se deve criar um workspace local ou conectar ao servidor da sua organização. Screen Recording, Accessibility e Microphone são recursos opcionais oferecidos pela prontidão do aplicativo ou quando usados, em vez de uma etapa obrigatória antes de escolher uma conexão.

Ao conectar o aplicativo desktop, você pode colar o link original do convite em vez de apenas um endereço de servidor. O aplicativo conecta ao servidor daquele link e abre o convite, preservando seu destino durante o login. Ele não aceita o convite automaticamente nem armazena seu token nas configurações nativas. A revisão opcional da conexão aguarda até que o convite seja concluído.

A tela inicial nativa suporta inglês, polonês, alemão, turco, holandês, português brasileiro, ucraniano, vietnamita, chinês simplificado, chinês tradicional, búlgaro, italiano e romeno. O console também suporta francês. Sua escolha nativa é levada ao console; o idioma salvo de uma conta existente ainda tem precedência. A configuração local pede um nome de workspace; um nome de organização separado é uma opção avançada. Após a revisão da conexão, **Get started** abre o fluxo comum de primeira tarefa. Um workspace local ainda pode enviar material para um provedor de IA remoto; a instalação local por si só não significa IA offline.

Rust do [rustup](https://rustup.rs) e a webview da plataforma — WebKit no macOS, WebView2 no Windows, WebKitGTK no Linux — são os pré-requisitos; a própria [página de pré-requisitos](https://v2.tauri.app/start/prerequisites/) do Tauri tem a lista por plataforma. A CLI do Tauri está fixada em `desktop/package.json`, e `make install` a busca junto com todo o resto.

```bash
make desktop-dev     # opens the shell
make desktop-build   # a .app / .dmg, .msi or .deb/.AppImage for this machine
make desktop-check   # rustfmt, clippy with warnings denied, and the tests
```

A primeira inicialização pergunta onde o AgenticOS está:

- **Neste computador.** O aplicativo verifica se há Docker, configura as imagens publicadas com o console e a API apenas em loopback, cria sua organização e seu proprietário e, a partir daí, inicia, para e atualiza essa pilha pela barra de menus. A escolha diz "Runs on this computer" e referencia o custo antes de você escolhê-la: cerca de 4 GB de espaço em disco e 5–15 minutos para configurar, a maior parte baixando cerca de 1 GB. O Docker só é nomeado em mensagens de solução de problemas.
- **No servidor da sua organização.** Digite seu endereço; um host simples (`agenticos.acme.com`) é aberto via HTTPS. Você entra pelo seu próprio navegador (veja [Entrando](#signing-in)).

!!! warning "O `http://` simples é apenas para esta máquina"

    `localhost`, `127.0.0.1` e `::1` podem ser acessados sem criptografia; qualquer outro host é recusado até ser `https://`. O console envia a senha e recebe o token de volta nessa conexão, e uma LAN é exatamente onde outra pessoa pode lê-lo.

Um endereço no qual nada responde também é recusado: a casca abre uma conexão TCP antes de apontar a webview para qualquer lugar, porque o WebKit exibe uma conexão recusada como uma janela branca em branco.

As configurações ficam em `server.json` no diretório de configuração da plataforma para o aplicativo — `~/Library/Application Support/co.vstorm.agenticos/` no macOS, `%APPDATA%\\co.vstorm.agenticos\\` no Windows, `~/.config/co.vstorm.agenticos/` no Linux. Um arquivo que não pode mais ser analisado é posto de lado como `server.json.invalid` e um novo é escrito. O servidor é alterado em **Settings…** (`⌘,`), pelo menu da bandeja ou iniciando com `--server <address>`.

**Change server…** está no menu suspenso da conta no rodapé da barra lateral do console. Abra seu nome de conta ou o avatar em uma barra lateral recolhida e escolha-o para abrir o formulário de conexão. Ele permanece disponível quando o Blobby está oculto.

### Docker e várias instâncias locais { #docker-and-multiple-local-instances }

Criar uma instância abre uma etapa dedicada com campos agrupados de workspace, proprietário e provedor. **Cancelar** retorna à lista de instâncias. O Blobby permanece oculto durante a configuração e retorna com o console, seguindo sua configuração de visibilidade salva.

Escolha **Set up this computer** para preparar o runtime local. O AgenticOS baixa o Docker Desktop 4.97.0 para o seu processador e verifica seu checksum SHA-256 fixado. O macOS confere o instalador com o Gatekeeper, verifica a identidade de assinatura da Docker Inc e solicita autorização do sistema. O Windows executa o instalador assinado; recursos do WSL ausentes são preparados com autorização do sistema. Reinicie o Windows quando solicitado e reabra o AgenticOS para continuar. Ubuntu, Debian e Fedora x86-64 usam o instalador de pacotes do sistema. Conclua os termos de primeira execução do próprio Docker.

No Linux, a configuração adiciona a fonte de pacotes assinada do Docker quando ausente e solicita autorização de administrador para pacotes e acesso ao KVM. Reinicie quando solicitado. Uma verificação de status sozinha nunca instala software.

Antes da instalação, o AgenticOS verifica se há 4 GB de armazenamento livre; a pilha local também exige pelo menos 3 GB de memória visível para seu engine. Essas são verificações de inicialização, não garantias de dimensionamento da carga de trabalho. Os downloads de imagens mostram progresso e têm limite de 30 minutos. **Tentar novamente** continua a mesma instância com suas chaves existentes. Git, Python, uv e Node.js não são necessários no host para o uso comum do aplicativo.

As estimativas das telas de configuração vêm das imagens publicadas. A pilha local baixa quatro: o backend (cerca de 580 MB compactado), o frontend, o PostgreSQL com pgvector e o Valkey (cerca de 320 MB juntos), portanto cerca de 1 GB para baixar e cerca de 3,9 GB em disco no armazenamento de imagens containerd do Docker. Os 5–15 minutos são esse download em uma conexão de 10–100 Mbit/s, mais a descompactação e a primeira inicialização.

Quando o runtime está ausente, seu instalador fixado acrescenta 460–600 MB para baixar, dependendo da plataforma, e um Docker Desktop instalado ocupa cerca de 2,5 GB (2,4 GB medidos para o Docker Desktop 4.61 no macOS). Atualize os números quando a lista de imagens ou o runtime fixado mudar.

Novas instâncias fixam a versão da plataforma entregue com o aplicativo. Atualizar o aplicativo desktop não substitui silenciosamente a versão de uma instância em execução. **Update local workspace** baixa as imagens correspondentes da plataforma, pausa os gravadores e faz backup do banco de dados, da mídia e das chaves da implantação no diretório privado `backups/` da instância antes de aplicar a atualização. Um backup que falha bloqueia a atualização. Os backups contêm dados pessoais e devem ser protegidos. Uma migração que falha é relatada; downgrades do banco de dados não são automáticos.

Abrir o AgenticOS reinicia automaticamente seu workspace local gerenciado salvo quando ele está parado, incluindo seu runtime desktop instalado em sistemas suportados. Servidores externos e pilhas de desenvolvimento não gerenciadas não são iniciados. O aplicativo passa os diretórios da CLI e do auxiliar de credenciais do Docker para processos filhos, incluindo inicializações pelo Finder; você não precisa editar a configuração de credenciais do Docker nem o perfil do shell.

As imagens públicas do produto usam uma configuração privada e anônima de registro, evitando solicitações do auxiliar de credenciais e do chaveiro. Sua configuração existente do Docker permanece inalterada. A instalação local recusa contextos que apontam para um engine remoto.

Escolha **New instance**, nomeie-a e insira sua organização e seu proprietário. O aplicativo atribui portas loopback livres e cria um projeto Compose separado, com seu próprio banco de dados, volume de mídia, rede, diretório de workspace e chaves de implantação. Os cookies de sessão locais têm um namespace de instância, de modo que trocar de instalação não substitui o login de outra. As imagens do frontend devem incluir esse suporte; a configuração recusa uma imagem mais antiga antes de criar o proprietário ou abrir uma sessão.

A tela local lista instâncias salvas, seus endereços e se estão em execução. **Start and connect** inicia a instância selecionada; **Concluir configuração** tenta novamente uma instalação interrompida usando seus arquivos e chaves existentes. Start e Stop da barra de menus atuam na instância gerenciada conectada. **Update local workspace…** abre o seletor de instâncias locais. Conectar-se a uma pilha de desenvolvimento iniciada externamente não a torna gerenciada pelo aplicativo.

Uma instância local executa a API, o worker, o console, o banco de dados e o Redis, e nenhum serviço de sandbox, serviço de navegador ou armazenamento de objetos. Os agentes recebem o workspace somente de arquivos. Em **Controles do chat → Tools & files**, escolha **Work on → This computer** para acesso a pastas e **Browser → Local browser** para navegar. **Computer use** concede acesso à tela, ao mouse e ao teclado separadamente.

Os metadados ficam em `local-instances.json` no diretório de configuração; os arquivos de novas instâncias ficam em `local-stacks/<id>/` no diretório de dados do aplicativo. Instalações existentes em `local-stack/` mantêm seu projeto Compose e dados originais. Senhas e chaves de provedor são passadas à inicialização sem armazená-las nesses arquivos nem colocá-las na linha de comando do Docker. As chaves de implantação ficam no `.env` privado da instância; as chaves de provedor são armazenadas pelo cofre (vault) do servidor. Os controles nativos de configuração usam um indicador neutro de foco de teclado e não focam botões de escolha automaticamente.

O aplicativo desktop e o workspace são atualizados separadamente. No menu principal do macOS, escolha **AgenticOS → Update local workspace…**; no Windows e no Linux, use o menu da bandeja. A mesma ação está disponível ao lado de cada instância instalada em **Change server… → On this computer**. O seletor mostra a versão do aplicativo desktop, a versão configurada de cada workspace e o destino de atualização incluído no aplicativo. Um workspace mais antigo sem versão fixada mostra sua versão como indisponível; o atualizador ainda o verifica antes de mudar qualquer coisa. Um workspace mais novo não pode sofrer downgrade. Um workspace atual oferece **Reapply workspace update** para se recuperar de uma reinicialização ou migração interrompida.

Escolha **Update local workspace** e confirme o aviso nativo de backup e reinicialização. O seletor relata o progresso do download de imagens, do backup e da reinicialização e depois permite conectar novamente. Em caso de falha, mostra o erro e permite tentar de novo; cancelar deixa o workspace inalterado. **Check for Updates…** atualiza apenas o aplicativo desktop e aponta para a ação separada do workspace, inclusive quando o aplicativo já está atual. Esse caminho funciona mesmo quando o console conectado é mais antigo.

## Configuração da conexão e prontidão do aplicativo { #connection-setup-and-app-readiness }

O menu da conta também abre **App readiness** diretamente, inclusive a partir das configurações do Desktop. A lista de verificação substitui o contador flutuante de configuração, de modo que nunca cobre controles da página.

A revisão da conexão é centralizada sobre o material de vidro nativo, mesmo quando o console usa um visual salvo opaco. Suas linhas de status permanecem montadas durante a verificação. Connecting e Continue mostram progresso imediatamente; o painel é pré-buscado enquanto você revisa a configuração. O movimento de entrada respeita Reduce Motion.

Conectar-se a um servidor abre **App readiness**, inclusive para uma conta existente. Ele verifica o login, a conexão do computador, um agente publicado disponível, o modelo assistente, atalhos e permissões do macOS. As permissões só são solicitadas quando você escolhe **Enable**. Você pode continuar com itens opcionais inacabados e retornar por **Configurações → Desktop app** ou pelo menu nativo **Activity & Access**. O console lembra uma revisão dispensada por conta, organização e servidor; uma nova conexão explícita oferece uma revisão nova. Erros de status permanecem visíveis e podem ser repetidos. Voltar de System Settings atualiza as verificações de permissão.

Falhas de captura de tela e de controle de tela apontam para Screen Recording ou Accessibility; falhas de microfone no Quick Ask têm link para a mesma tela de prontidão. Depois de conceder Screen Recording, o reparo de captura de tela oferece novamente o seletor interativo de região. O macOS pode exigir reiniciar o aplicativo antes que uma concessão alterada tenha efeito.

**Configurações → Desktop app → Notificações** controla execuções concluídas, falhas, aprovações, perguntas e outras atualizações. As prévias ficam ocultas por padrão; notificações privadas de aprovação abrem o aplicativo para revisar a solicitação em vez de oferecer uma aprovação às cegas. As configurações do chat podem silenciar notificações daquela conversa. Uma notificação é suprimida enquanto sua conversa está focada no console ou no Quick Ask. As permissões de notificação do sistema operacional e as configurações de Focus ainda controlam a entrega.

**Activity & Access** lista trabalhos ativos e solicitações que precisam de atenção. Abra uma entrada para continuar no console; **Stop** está disponível quando este aplicativo detém a conexão originadora da conversa. Outras execuções do servidor permanecem acessíveis por **Open**. O menu também revoga concessões individuais de pasta ou de computador inteiro e devolve o controle da tela a você.

O cabeçalho oferece **Novo chat** (`⌘N` ou `Ctrl+N`), **Continue in the console** e **Fechar**. New chat limpa a seleção anterior de conversa e o contexto do rascunho; o compositor permanece abaixo da transcrição, com um botão de enviar visível.

O Quick Ask suporta `@mention` com os mesmos recursos disponíveis que o compositor do chat. Use as teclas de seta e Enter ou Tab para selecionar; Escape dispensa primeiro as sugestões. Excluir uma menção remove seu vínculo de recurso da próxima mensagem.

## Um aplicativo, não uma aba { #an-application-not-a-tab }

No macOS, links que solicitam uma nova janela, incluindo **Open in a New Window**, abrem no navegador padrão. Apenas endereços HTTP(S) sem credenciais incorporadas são encaminhados; janelas popup incorporadas não são criadas. O navegador tem sua própria sessão de login, portanto um link privado do console pode pedir que você entre novamente.

No macOS, a barra lateral do console contém os botões de controle da janela e arrasta a janela, a janela lembra seu tamanho e lugar, e fechá-la mantém o aplicativo na barra de menus. A barra de menus tem File, Edit, View (Toggle Sidebar `⌃⌘S`, e Actual Size, Zoom In e Zoom Out em `⌘0`, `⌘=` e `⌘-`), Go (`⌘1`-`⌘5`, `⌘[` e `⌘]`) e Window; um menu de bandeja faz o mesmo no Windows e no Linux.

As notificações nativas trazem Approve e Reject para uma aprovação em espera, e o Dock ou a barra de tarefas mostra quantas estão esperando. No macOS, ambas as ações exigem desbloquear o computador quando ele está bloqueado. **Configurações → Desktop app** abre o aplicativo no login, mantém-no em execução com a janela fechada e liga ou desliga o distintivo.

O topo do conteúdo tem uma linha reservada de arrastar a janela fora de sua área de rolagem, de modo que as ações da página e os botões de fechar painéis permanecem clicáveis. O iniciador web do Architect permanece recolhido na borda direita do console desktop e desliza para fora ao passar o mouse, deixando o canto livre para ações de cartões e para o Blobby nativo.

O chat preenche a área de conteúdo a partir do topo, sem a linha reservada de arrastar nem o espaçamento da página. Arraste a janela pelo cabeçalho da lista de chats; seus botões permanecem clicáveis.

No menu da conta, abra **Appearance → Shades**. **Soft** é o padrão nos modos claro e escuro. Escolha **Classic** para as cores originais. O aplicativo lembra sua escolha neste dispositivo. Os estilos disponíveis são Standard, Glass, Graphite, Midnight e Paper, com prévias. O gatilho referencia o estilo atual. Essas são as mesmas escolhas de **Configurações → Perfil → Appearance**; trocar um estilo mantém o modo de cor e sobrevive à reinicialização do aplicativo.

**Agentes fixados**: a página de um agente oferece Pin to Dock (Pin to taskbar em outros lugares). Um agente fixado fica no menu do Dock e no menu da bandeja, a um clique de um novo chat com ele. Um arquivo solto no ícone do Dock, ou no Blobby, inicia um chat com esse arquivo anexado.

## Blobby { #blobby }

Uma criatura no estilo de avatar dos agentes que fica no desktop enquanto o console está aberto, minimizado ou fechado: um de um elenco de seis, o rosto de um dos seus agentes ou um rosto seu. Ele diz quando uma aprovação está esperando, algo novo está em sua caixa de entrada ou suas execuções estão em andamento, e abre isso com um clique. Arraste-o para qualquer lugar; faça pinça nele, role sobre ele com `⌘` pressionado ou use o controle deslizante em Settings para redimensioná-lo. Sua própria aba em Settings escolhe o personagem, o quanto ele é falante e se mostra atividade.

Sua janela é transparente, o que no macOS precisa de `macOSPrivateApi` em `tauri.conf.json` — e isso exclui a Mac App Store, um lugar para onde um console auto-hospedado não iria.

## Pergunta rápida e voz { #quick-ask-and-voice }

**Open AgenticOS** (`⌘⇧O` no macOS, `Ctrl+Shift+O` em outros lugares) traz o console para a frente a partir de qualquer aplicativo. Altere ou limpe isso em **Configurações → Shortcuts**. Os menus da barra de menus, da bandeja e do Blobby mostram os atalhos ativos para abrir o AgenticOS, o Quick Ask e Screenshot to New Chat, e atualizam quando um vínculo muda. Um atalho que não pôde ser registrado não é anunciado no menu.

**Quick ask** (`⌥Space`, reconfigurável) abre um painel flutuante para perguntar a qualquer agente de qualquer lugar, sem trazer o console para a frente. No macOS, ele pode carregar o que você estava olhando: o texto selecionado em outro aplicativo, a área de transferência ou os arquivos selecionados no Finder, cada um mostrado antes de ser enviado e somente depois que você permitiu ao AgenticOS ler a seleção.

Mantenha `⌥⇧Space` pressionado para ditar no quick ask; uma chamada de voz com o agente padrão tem um atalho próprio. **Configurações → Shortcuts** reconfigura todos eles: uma combinação precisa de pelo menos um modificador, uma que outro aplicativo já detém é recusada mantendo o vínculo antigo. Uma combinação registrada aguarda na barra de salvar até você salvá-la; **Clear** desliga um atalho de imediato.

**Screenshot to a new chat** (`⌘⇧A`) mostra a mira do sistema; a região que você escolhe cai em um chat novo, já anexada. Na primeira vez que você pressiona o atalho, o macOS solicita permissão de Gravação de Tela (Screen Recording), o que tem efeito após uma reinicialização.

O Quick Ask mantém a transcrição completa: suas perguntas, respostas anteriores, atividade de ferramentas transmitida e resultados usam o renderizador de mensagens do console. Solicitações de aprovação, perguntas de acompanhamento e solicitações de conexão podem ser tratadas no painel. Texto offline em fila permanece visível e o botão de parar para a execução. Anexos e fontes citadas abrem no painel; rolar para cima pausa o acompanhamento automático até você voltar ao fim.

Use o clipe de papel para selecionar arquivos, cole uma imagem da área de transferência ou solte arquivos no Quick Ask. Os anexos aparecem antes do envio e podem ser removidos individualmente. O limite de upload do chat da implantação também se aplica aqui. Enviar e iniciar um novo chat aguardam os uploads terminarem; um upload que falha mantém seu rascunho. Você pode enviar um arquivo sem acrescentar texto.

O botão de fixar mantém o Quick Ask acima de outros aplicativos quando você clica em outro lugar. Desafixe-o para restaurar a dispensa automática ao perder o foco. O botão de fechar, Escape no compositor e o atalho do Quick Ask ainda podem ocultar um painel fixado. A fixação dura a sessão desktop atual, incluindo recarregamentos de página.

## Trabalhar neste computador { #work-on-this-computer }

As operações locais de arquivo permanecem relativas a um identificador aberto para o diretório aprovado. Substituir um diretório ou arquivo por um link simbólico não pode redirecionar uma escrita para fora dele. A própria concessão e seus diretórios pai são abertos sem seguir links simbólicos; prévias e listas de arquivos usam o mesmo limite.

A única coisa que um navegador não consegue fazer: um chat desktop pode trabalhar em uma pasta no computador em que o aplicativo executa, em vez de na nuvem. As ferramentas de arquivo e shell do agente — listar, ler, escrever, editar, executar — têm acesso a essa pasta pelo aplicativo.

**Vincule o computador uma vez.** Nas configurações do chat, escolha **Work on → This computer** para vinculá-lo diretamente. Confirme no diálogo nativo e depois escolha uma pasta e seu modo de acesso no mesmo painel. **Configurações → Desktop app → This computer → Link this computer** oferece a mesma ação de vinculação. O aplicativo obtém sua própria sessão para este computador e mantém seu token de atualização no chaveiro do sistema. Ele mantém um WebSocket de saída para o hub de dispositivos do servidor (`/api/v1/ws/device`); nada escuta no computador. **Unlink** encerra essa sessão; ele pergunta antes e lista o que limpa.

**Escolha por chat.** No aplicativo desktop, as configurações do chat oferecem **Work on: Cloud / This computer**. Escolher este computador pede uma pasta no seletor nativo e até onde o agente pode ir nela:

Este computador só se torna selecionado depois que você aprova uma pasta. O seletor de acesso mostra o modo aprovado daquela pasta; alterá-lo abre novamente o seletor nativo de pasta para confirmar a nova permissão. Cancelar mantém a escolha anterior. A pasta e o modo permanecem selecionados quando as configurações fecham e quando um novo chat recebe seu ID.

| Modo | O que o agente pode fazer | Como ele é mantido nisso |
| --- | --- | --- |
| Somente leitura | Ler arquivos; nada é escrito e nenhum comando executa | O aplicativo recusa escritas e comandos |
| Escrever na pasta | Ler, escrever dentro da pasta, executar comandos | Os comandos executam sob Seatbelt no macOS e bubblewrap no Linux, graváveis apenas na pasta e nos diretórios temporários |
| Acesso total | Os comandos executam como você, sem sandbox | Cada comando é mostrado em um diálogo nativo para permitir primeiro |

Os comandos de pasta podem ler a pasta aprovada e arquivos de runtime do sistema, mas não arquivos não relacionados do diretório home nem credenciais herdadas do aplicativo. Ferramentas que precisam desses arquivos exigem consentimento separado de computador inteiro. Leituras e escritas diretas de arquivos locais são limitadas a 10 MiB, de modo que transferências grandes demais não podem desconectar o dispositivo. Escritas maiores são recusadas antes de codificar ou enviar qualquer byte de arquivo.

O Windows oferece somente leitura e acesso total. O Linux oferece escrita na pasta apenas quando `bwrap` com suporte a `--bind-fd` está instalado. O aplicativo mantém um identificador de diretório sem seguir links durante a inicialização da sandbox, de modo que renomear uma pasta ou substituí-la por um link simbólico não pode mudar o diretório aprovado. No Linux, as variáveis de ambiente da tarefa são aplicadas dentro da sandbox, em vez de em seu iniciador; seus valores são passados por um descritor privado.

As raízes de pasta de rotinas não devem conter links simbólicos nem junções. Escolha a pasta real no seletor; a admissão em segundo plano nunca resolve links no caminho da raiz.

**O computador decide, não o servidor.** As pastas que você escolheu, com seus modos, são mantidas nas configurações do aplicativo, e cada operação referencia uma pasta e um modo que o aplicativo confere com elas: uma pasta que você nunca escolheu, um modo mais amplo do que você permitiu ou um caminho que tenta sair da pasta é recusado no computador, seja o que for que o servidor tenha pedido. A escolha é lembrada por conversa. Novos chats herdam a última pasta e as preferências de ferramentas para esta conta e organização; as configurações do projeto têm precedência. O consentimento de computador inteiro dado em um chat nunca é herdado; o consentimento dado a um agente vale para aquele agente (veja **Whole computer**).

**Apenas suas próprias execuções.** Um chat tem acesso a seu computador apenas quando é seu — nunca uma chave de API, um visitante de widget ou o chat de outra pessoa — e um [gatilho](triggers.md) apenas quando age como seu criador, que o aponta para uma pasta de seu computador em **Work on** do gatilho.

**Quando o computador está ausente.** Uma execução interativa de chat que pediu este computador e encontra o aplicativo não conectado aguarda até dez minutos por ele, e o chat diz isso. Uma operação que encontra o aplicativo ausente no meio da execução — uma tampa fechada, uma rede alterada — aguarda até cinco minutos para ele voltar na mesma sessão e depois continua. Enquanto uma operação de uma execução está em andamento, a bandeja diz que um agente está trabalhando neste computador.

O servidor confere o login antes de encaminhar cada operação local. Sessões revogadas ou expiradas recusam trabalho novo; o heartbeat também fecha conexões ociosas. Operações já em andamento são canceladas quando o socket desktop fecha.

No Builder (construtor), **Sandbox → Computer** armazena `backend: local` sem caminho nem consentimento nativo. Cada pessoa aprova seu próprio destino no chat desktop. Tal agente não tem workspace na nuvem, portanto **Work on** não oferece Cloud para ele.

Você pode escrever para ele antes de conceder qualquer coisa: ele responde o que não precisa de arquivos e, somente quando uma solicitação precisa de seus arquivos, pergunta onde pode trabalhar — **Whole computer** ou uma pasta. A execução aguarda sua escolha e depois o chat continua com os arquivos por conta própria. A resposta é lembrada para aquele agente neste computador, de modo que seus chats posteriores começam ali sem perguntar. No console web, onde não há computador para conceder, ele diz que não consegue ter acesso a seus arquivos. Ao criar um projeto, **Project sandbox → Computer · your files** abre o seletor pessoal de pasta; outros membros mantêm o workspace compartilhado do projeto.

**Whole computer.** O chat desktop também oferece **Whole computer** sem um seletor de pasta. Um aviso nativo concede acesso: para um agente cujo workspace é **Computer**, o aviso informa o agente e o consentimento vale para ele em todas as conversas; caso contrário, é para esta conversa. As ferramentas de arquivo podem ter acesso a caminhos absolutos em qualquer lugar que sua conta pode acessar e os comandos executam como você, sem solicitações nativas individuais. As permissões do sistema operacional e as regras de aprovação do agente continuam se aplicando. **Revoke whole-computer access** ou escolher **Cloud** bloqueia novas operações; comandos já em execução não são interrompidos. O consentimento sobrevive a reinicializações do aplicativo e tem escopo para este servidor e para o agente ou a conversa; um rascunho vincula o consentimento de uma conversa em sua primeira operação. Um novo chat com outro agente precisa de seu próprio consentimento. Este modo não rastreia o diretório home nem coleta arquivos automaticamente como anexos.

As ferramentas locais de navegador e arquivo estão disponíveis no chat desktop mesmo quando o agente não tem vínculo de Browser ou Sandbox. A seleção acrescenta o vínculo apenas a esta execução, mantém restrições de domínio e regras de aprovação existentes e não muda o agente publicado. Instantâneos internos de anexos usam listagens de arquivos em vez de executar um shell.

## A tela { #the-screen }

[Computer use](reference/capabilities.md) pode conduzir a própria tela deste computador. Em um chat trabalhando neste computador, seu desktop `auto` — o padrão — é esta tela; `local` não pede nada mais.

- **Pergunta primeiro.** A primeira captura de tela de uma sessão pergunta, em um diálogo nativo, se o agente pode ver e controlar esta tela, por uma hora.
- **Emoldurada enquanto age.** Um contorno emoldura a tela enquanto o agente a detém.
- **Parável de imediato.** `⌘⌥Esc` (`Ctrl+Alt+Esc` em outros lugares) retoma a tela; a próxima ação é recusada até você permitir novamente.
- **O sistema operacional também pergunta.** O macOS precisa do AgenticOS em Privacy & Security tanto em Screen Recording quanto em Accessibility; uma recusa os informa.

Cada desktop em que uma execução trabalha, incluindo este, é mostrado ao vivo no chat e na visualização ao vivo da execução, onde **Take over** o entrega a você entre as etapas do agente e **Give back** o devolve. A visualização ao vivo da tela deste computador é só sua, seja quem mais possa assistir às execuções.

## Entrando { #signing-in }

A janela principal do desktop reserva sua faixa de arrastar separadamente de uma margem compacta de conteúdo de 16px. No macOS, os controles da janela têm uma linha reservada de 32px, mantendo a marca da barra lateral e o título da página alinhados sem o espaço superior extra do layout do navegador.

O console, o Blobby e o Quick Ask compartilham um perfil nomeado e persistente de WebView; abas privadas do navegador do agente permanecem isoladas. Mudar de um perfil mais antigo pode exigir um login. Em Glass, a faixa de arrastar usa o fundo do conteúdo. A área de rolagem do painel suaviza a navegação por teclado e os passos discretos da roda do mouse, deixando a entrada fina do trackpad nativa; movimento reduzido desabilita a suavização.

O console mantém sua sessão em cookies HttpOnly persistentes, incluindo um cookie de atualização renovado conforme a sessão é usada. Reabrir o aplicativo restaura essa sessão enquanto ela permanece válida. Uma falha temporária do servidor ou limite de taxa mantém a conta desktop e tenta novamente sua verificação de sessão quando a conexão retorna ou a janela recupera o foco. Um token rejeitado ou revogado ainda exige login. Se nenhuma conta estiver disponível localmente, um servidor indisponível mostra uma nova tentativa em vez de enviar você para entrar.

A única navegação que a janela do console recusa. Todo o resto carrega na janela; um clique em **Continue with Google** abre em seu próprio navegador, e o resultado volta ao aplicativo (#1532).

O que acontece, em ordem:

1. O próprio `/api/oauth/<provider>/login` do console executa **na janela**, onde pode ler o cookie httpOnly que contém um convite preparado e anexá-lo.
2. A janela então vê uma navegação para o `/api/v1/oauth/<provider>/login` da _implantação_, entrega-a ao navegador do sistema com `client=desktop` e um `desktop_nonce` recém-criado acrescentado, e não a segue. O aplicativo desktop descobre a origem pública da API da implantação a partir do console quando a API e o console usam origens separadas.
3. Você entra ali, em um navegador real com suas próprias senhas, suas próprias extensões e qualquer segundo fator que use.
4. O callback da implantação vê que esta tentativa foi desktop — registrado na sessão no _início_ sob o `state` OAuth daquela tentativa, nunca lido do retorno — e redireciona para `agenticos://auth/callback?code=…` com um código de uso único que expira em um minuto, mais o nonce que lhe foi dado.
5. O sistema operacional entrega esse link ao aplicativo. A casca envia a janela do console para `<your server>/auth/callback?code=…`, que troca o código pelo par de tokens de servidor para servidor; os próprios cookies da janela são definidos.

**Um deep link é algo que qualquer processo em sua máquina pode disparar**, portanto o que um deles pode fazer aqui é estreito: enviar o console para um caminho, no servidor que _você_ configurou, carregando um código que é resgatado exatamente uma vez — e apenas um que carregue o nonce que este aplicativo criou para esta tentativa. No Windows e no Linux, um bloqueio de instância única entrega os argumentos de uma segunda inicialização à primeira. A implantação precisa concordar sobre o esquema — `DESKTOP_DEEP_LINK_SCHEME`, `agenticos` a menos que alguém o tenha mudado — e sobre seu próprio endereço público.

## O que ele deliberadamente não faz { #what-it-deliberately-does-not-do }

- **Não há guarda de navegação.** Um link que sai da origem do servidor abre dentro da janela, porque alguns fluxos OAuth — conectar uma conta para um terminal — precisam voltar à mesma webview para o cookie ser gravado. O título da janela informa qualquer outro host que ela mostre. Conectar um servidor MCP não é um deles: seu consentimento abre em seu próprio navegador, onde estão seus logins e passkeys, porque o callback é autenticado apenas por seu `state`. Conclua ali e volte; o servidor aparece no aplicativo assim que for autorizado.

- **Não há acesso permanente.** Vincular o computador não concede nada por si só: uma execução tem acesso apenas a pastas aprovadas ou uma conversa de computador inteiro aprovada separadamente, e a tela apenas depois que você permite.

## Onde ele fica na árvore { #where-it-sits-in-the-tree }

- `desktop/ui/` — as páginas de primeira execução e o contorno da tela, arquivos estáticos.
- `desktop/core/` — as partes com que ambos os lados precisam concordar, livres do runtime: os quadros do dispositivo, os endpoints e o back-off, testados por conta própria.
- `desktop/src-tauri/` — a casca: janelas, menus, Blobby, quick ask, o vínculo do dispositivo (`device.rs`), o executor local (`local_work.rs`) e a tela (`screen.rs`).
- `backend/app/services/device_hub/` — a metade do servidor: presença no Redis, de modo que qualquer host de API ou worker tem acesso a um computador, e `DeviceWorkspace`, o workspace de sandbox executado pelo aplicativo.

## Agentes de codificação neste computador { #coding-agents-on-this-computer }

**Configurações → Desktop app → Coding agents on this computer** mostra versões e status de login. **Set up** prepara Node.js 24.19.0 privado e os adaptadores de codificação fixados a partir de um lockfile, com verificações de integridade do download. Você não precisa instalar ferramentas de desenvolvedor separadamente. **Sign in** inicia o próprio fluxo OAuth de navegador do agente; o AgenticOS não lê nem copia credenciais. **Refresh status** verifica o login explicitamente. Devolver o foco ao aplicativo não verifica repetidamente o armazenamento de credenciais; login e configuração bem-sucedidos atualizam o status automaticamente.

No desktop, em **Controles do chat → Tools & files → Coding agent**, escolha **Claude Code** ou **Codex**, mesmo quando a capacidade publicada está desabilitada ou ausente. O aplicativo prepara ferramentas locais de arquivo e abre o seletor nativo de pasta, a menos que a pasta atual já tenha uma concessão de acesso total. Cancelar deixa as configurações anteriores inalteradas. **Use agent setting** restaura a configuração publicada.

A escolha pertence a este chat. Regras existentes de somente leitura e aprovação continuam se aplicando, e a aprovação nativa de inicialização pode ser lembrada para este agente e pasta. Trocar para Cloud limpa a escolha local de codificação da conversa. Chat controls abre acima do compositor. Suas abas são **Model**, **Tools & files** (Coding agent, Work on, Browser, Computer use e skills) e **Preferences** (aprovações e notificações).

Defina a capacidade **Coding agent** como **On this computer**, escolha uma pasta em **Work on** e conceda-lhe acesso total. A aprovação nativa é lembrada para este agente, pasta, versão do adaptador e conexão. Remover ou resselecionar a pasta limpa sua aprovação e para seus agentes em execução; mudanças de conta e servidor também limpam aprovações. O adaptador executa como sua conta do sistema operacional: a pasta seleciona seu diretório de trabalho, não uma sandbox do sistema operacional. O acesso de computador inteiro também inicia um agente de codificação, em sua pasta home ou em uma pasta dentro dela. A aprovação da tarefa e as permissões do sistema operacional continuam se aplicando.

A aprovação da capacidade se aplica uma vez por tarefa. Dentro dela, `edit` permite operações solicitadas e `read_only` recusa mudanças. O Claude somente leitura desabilita bypass permissions e expõe apenas ferramentas de leitura. O Codex somente leitura seleciona seu modo nativo de sandbox somente leitura. Agentes locais usam suas próprias configurações de modelo; o uso por assinatura não tem preço, portanto o custo relatado da execução é um piso.

Tarefas posteriores retomam a sessão nomeada (`main` quando uma tarefa não referencia nenhuma) para esta conversa, agente, harness (ambiente de execução), pasta, conta e política de acesso; várias sessões executam ao mesmo tempo, até oito em um computador, cada uma na pasta do chat ou em uma pasta dentro dela. `fresh_session` recomeça explicitamente. Identificadores de retomada ficam nas configurações desktop, fora de seu repositório, e são limpos quando você desvincula ou troca de conta. Se uma sessão salva não puder carregar, a tarefa falha explicitamente; comece do zero quando apropriado. Os processos param ao desconectar, mas seu histórico salvo do harness pode ser retomado.

Uma correção enviada enquanto uma tarefa local está executando interrompe seu turno ACP atual. Depois que o adaptador confirma a parada, a mesma sessão continua com a correção. A transcrição registra a correção aplicada; uma mensagem que chega após a conclusão permanece disponível ao agente pai.

Depois de escolher o harness e uma pasta aprovada, **Coding model** e **Reasoning level** listam escolhas relatadas por aquele harness instalado. Elas pertencem a esta conversa e são aplicadas antes que uma tarefa nova ou retomada comece. Deixe qualquer uma sem definir para manter a própria configuração do harness. Trocar de harness limpa overrides incompatíveis. Atualize as escolhas explicitamente depois de mudar login ou configuração; abrir outra janela não verifica a conta novamente. Uma escolha removida ou não suportada é mostrada e recusada, em vez de substituída silenciosamente. Ler escolhas não inicia nenhum turno de modelo e não concede nenhuma permissão de ferramenta.

## Suas próprias skills e instruções { #your-own-skills-and-instructions }

**Controles do chat → Work on → My skills and instructions** seleciona quais fontes uma conversa pode usar: `~/.agents/skills`, `~/.claude/skills` e `~/.codex/skills`. Todo novo chat começa com essas fontes desligadas. Os arquivos são lidos diretamente de onde estão, sem copiar nem sincronizar credenciais ou configuração.

Entre fontes habilitadas, um conflito de nome vai para `.agents`, depois `.claude`, depois `.codex`. As contagens refletem a seleção atual. Links para a mesma pasta de skill são deduplicados pelo leitor desktop. As instruções globais usam o arquivo habilitado mais novo entre `~/.codex/AGENTS.md`, `~/.claude/AGENTS.md` ou `~/.claude/CLAUDE.md`, incluindo links simbólicos Markdown.

O `AGENTS.md` e o `CLAUDE.md` da pasta de trabalho aprovada seguem as instruções globais. Antes de entrar em uma subpasta, o agente pode chamar `load_local_instructions` para ler a hierarquia da raiz aprovada até aquele diretório. Arquivos mais específicos seguem arquivos pai. Este leitor nunca atravessa acima da pasta aprovada nem segue links simbólicos do projeto. Arquivos de instrução não podem ampliar as permissões da execução.

O texto carregado de skill e instrução passa pelo seu servidor até o modelo configurado do agente. O toggle de fonte controla este contexto do AgenticOS; agentes de codificação executando localmente mantêm sua própria configuração e descoberta de instruções.

## Diagnósticos { #diagnostics }

**Help → Export Diagnostics…** escreve um arquivo JSON em um lugar que você escolhe, para anexar a um relatório de bug. Ele contém a versão, o sistema operacional, o que o macOS permitiu, se Claude Code e Codex estão instalados e conectados, o endereço do servidor (apenas esquema, host e porta) e as últimas falhas. Ele não contém credenciais, tokens, conversas nem caminhos sob sua pasta home, e nada é enviado para lugar algum. Uma falha é escrita em `crash.log` na pasta de dados do aplicativo conforme acontece.

Se o desktop 1.38.1 permanecer em **Linked — reconnecting…** e chats locais disserem **Waiting for your computer**, verifique os locais de falha exportados em busca de `rustls` / `crypto/mod.rs`. Esse defeito de inicialização TLS do desktop está corrigido em uma versão desktop mais nova. Instale essa versão e reabra o aplicativo; atualizar apenas o servidor não substitui o cliente desktop. O pareamento existente e as concessões de pasta não precisam ser redefinidos para essa correção.

## Navegador local, modelos e MCP { #local-browser-models-and-mcp }

Depois de parear o aplicativo desktop, selecione **Browser → Local browser** para substituir o navegador do agente nesta conversa. Essa escolha é independente de **Work on**: ela não precisa de concessão de pasta nem de capacidade de Sandbox e mantém a sandbox na nuvem do agente. Modelos locais e serviços MCP exigem uma pasta aprovada ou um destino de computador inteiro; a execução recebe seu próprio vínculo de Sandbox. Aplicativos de telefone não invocam comandos desktop.

Adicione serviços em **Configurações → Desktop app → Local services**. Um diálogo nativo confirma cada concessão. Modelos usam um endpoint HTTP Ollama ou compatível com OpenAI (por exemplo, `http://127.0.0.1:11434/v1`) e um ID de modelo instalado. MCP usa um servidor Streamable HTTP já em execução (por exemplo, `http://127.0.0.1:8000/mcp`).

Apenas endpoints loopback são aceitos; redirecionamentos e credenciais incorporadas são recusados. O desktop armazena o endereço e a API envia um ID de concessão opaco. Requisições e respostas são limitadas a 8 MiB, com prazo de serviço de dois minutos. Servidores MCP devem aceitar requisições sem token e retornar respostas HTTP finitas; assinaturas SSE autônomas e iniciar processos stdio não são suportados. Remova uma concessão para recusar chamadas subsequentes. O perfil da organização é mantido para atribuição sem abrir sua credencial na nuvem. A inferência local não tem fallback na nuvem; outras capacidades configuradas com modelos separados mantêm suas próprias configurações.

**Local browser** usa uma página nativa dentro do painel de navegador do console após consentimento no computador pareado. Clicar, rolar e digitar acontecem localmente; a página não viaja como capturas de tela. Sua sessão privada não importa abas pessoais do navegador nem senhas. O texto da página ainda chega ao modelo do agente. A entrada manual assume o controle do agente; **Return to agent** o devolve.

Em um chat largo, o navegador abre ao lado da conversa, tanto para navegação local quanto remota. Arraste o divisor ou use suas teclas de seta para mudar a largura. Use **Open beside the chat** no menu do cartão do navegador para mover o navegador para o painel lateral. O cartão então diz que a página está aberta no painel do navegador; clicar nele fecha o painel e traz o navegador de volta para baixo da mensagem. Áreas estreitas de chat e telefones usam a tela inteira automaticamente.

Uma aba nativa pertence a este computador, organização, pessoa, agente e conversa. Ela permanece aberta entre execuções; `browser_read` a retoma. Apenas uma execução pode arrendá-la por vez. A execução renova seu arrendamento automaticamente; se seu backend parar, o arrendamento fica disponível novamente após dois minutos. **Close tab** a destrói; fechar o painel apenas a oculta. Desconectar o dispositivo pareado fecha todas as suas abas. No máximo oito abas são mantidas, e abas ociosas por duas horas podem ser despejadas quando outra é aberta.

O consentimento de navegação nativa é compartilhado pelas abas desta conversa para a conexão atual do dispositivo. Novas abas e abas reabertas pelo agente não solicitam novamente sob a mesma política de domínio. Fechar você mesmo a última aba revoga o consentimento; ocultar o painel não. Desconectar o dispositivo o limpa. Uma pessoa, agente, conversa ou política de domínio diferente exige seu próprio consentimento.

As configurações de Computer use e Web browser usam cartões de ambiente com descrições curtas. Novos vínculos de Computer use selecionam explicitamente Docker / Sandbox. Automatic não é mais oferecido no seletor; configurações automáticas existentes permanecem legíveis e inalteradas até uma pessoa escolher um ambiente. O Docker Compose inclui sandboxd e seu runtime desktop. Um operador pode registrar outra URL e chave de host de sandbox em Connections → Sandboxes e depois selecioná-lo e o runtime desktop nas configurações de Sandbox do agente.

Desabilite **Use the native local browser** na capacidade de navegador para escolher compatibilidade com Chromium. Tarefas que usam visão ou overrides de idioma/fuso horário também usam a janela isolada existente do Chromium. Instale Chrome, Chromium, Edge ou Brave para esse caminho; seu perfil temporário fecha com a execução. Ações nativas de DOM usam entrada roteirizada, que alguns sites distinguem da entrada CDP confiável do Chromium. Páginas nativas não expõem comandos de console nem de arquivo: sua única permissão de shell é uma notificação unidirecional de que a pessoa assumiu o controle. Um vínculo com `connection: local` ainda exige a seleção de navegador local.

## Instaladores e atualizações { #installers-and-updates }

O fluxo de trabalho Apps também compila instaladores de desenvolvimento e testa a instalação sem automação de UI: copiar o aplicativo Mac de seu DMG, instalação e remoção silenciosas no Windows, instalação e remoção no Debian e extração portátil de AppImage. Ele verifica o widget macOS incorporado e as assinaturas, o isolamento persistente de sessão e a rejeição de downloads adulterados do atualizador. Essas verificações usam compilações ad-hoc ou não assinadas e não estabelecem notarização pública nem aprovação de loja.

O CI do instalador e as compilações de release Linux também inspecionam o AppImage extraído e rejeitam uma biblioteca cliente Wayland incluída (`libwayland-client.so*`), que pode conflitar com o driver Mesa do host e derrubar o WebKitGTK. A validação da versão executa antes que instaladores e assinaturas do atualizador sejam enviados. Essa verificação de biblioteca não estabelece compatibilidade de renderização em todo compositor Wayland ou GPU.

Ao despachar manualmente uma tag mais antiga sem `scripts/build_linux_desktop_release.sh`, o job Linux compila diretamente com Tauri e registra um aviso de que a validação de AppImage pré-envio está indisponível. Tags que contêm o wrapper mantêm essa validação; uma falha de compilação ou validação ainda impede a publicação do atualizador.

O fluxo de trabalho **Apps** do GitHub Actions verifica crates nativos no macOS, Windows e Linux e compila APKs Android de depuração e um aplicativo simulador iOS. Verificações nativas completas executam no CI. O `make desktop-check` local permanece disponível para uma mudança focada. O fluxo de trabalho **App release** anexa instaladores, artefatos assinados do atualizador, um APK Android e um cask do Homebrew a uma versão estável publicada existente `v1.MINOR.PATCH` cujo commit está em `main`. Ele não cria uma versão da plataforma. O cask também é publicado no tap do Homebrew quando uma chave de implantação ou token está configurado. O **Check for Updates…** do menu desktop exige uma compilação com a chave pública do atualizador e verifica a assinatura baixada antes da instalação.

As compilações de release desktop executam em paralelo. Cada uma envia seus próprios pacotes assinados; um job final valida todos os quatro destinos nativos e publica `latest.json`. O CI nativo armazena em cache saídas de compilação por sistema operacional, arquitetura, compilador, destino e perfil de compilação. Releases apenas restauram downloads compartilhados de dependências. Uma compilação de plataforma que falha impede a publicação do atualizador.

Releases Android assinados exigem a variável de repositório `AGENTICOS_MOBILE_RELEASES_ENABLED=true`. O TestFlight usa sua própria flag e configuração de assinatura abaixo. Para enviar apenas iOS, execute **App release** manualmente para uma tag estável publicada com `ios_only` habilitado. Compilações regulares de CI executam independentemente de qualquer flag.

Com `AGENTICOS_APP_STORE_SUBMISSION_ENABLED=true`, a release também envia a compilação iOS para revisão da App Store. O job `app-store` aguarda a Apple processar a compilação, cria a versão da App Store ou reutiliza a que ainda está sendo preparada, anexa a compilação, escreve as notas de versão em todos os idiomas da listagem e a envia. Uma versão aprovada entra no ar sem outro clique.

Apenas uma release que mudou `mobile/` ou `desktop/core/` desde a versão na App Store é enviado. Enquanto uma versão está em revisão, ou após uma rejeição, uma release permanece no TestFlight. Para enviar mesmo assim, por exemplo depois de responder à App Review, execute **App release** manualmente com `app_store` habilitado; `whats_new` substitui as notas padrão, "Bug fixes and improvements." A chave do App Store Connect precisa do papel App Manager ou Admin.

Configure o ambiente GitHub `apps-release` antes de executar uma release:

- Fallback autoassinado do macOS: segredos `MACOS_SELF_SIGNED_P12`, `MACOS_SELF_SIGNED_P12_PASSWORD` e variável `MACOS_SELF_SIGNED_IDENTITY`, usados apenas enquanto a assinatura Developer ID está desligada.
- Homebrew: segredo `HOMEBREW_TAP_DEPLOY_KEY`, uma chave de implantação de escrita restrita ao repositório do tap. `HOMEBREW_TAP_TOKEN` permanece uma alternativa. Arquivos temporários de chave são removidos no sucesso e na falha.
- Variável `AGENTICOS_UPDATER_PUBLIC_KEY`; segredos `TAURI_SIGNING_PRIVATE_KEY` e `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` (um par persistente de chaves do atualizador).
- Assinatura Developer ID do macOS: a variável de repositório `AGENTICOS_MACOS_SIGNING_ENABLED=true` e os segredos de `apps-release` `APPLE_CERTIFICATE` (P12 em base64), `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_ID`, `APPLE_PASSWORD` (específica do aplicativo) e `APPLE_TEAM_ID` assinam e notarizam os pacotes Mac. A impressão digital SHA-1 do certificado está fixada em `scripts/macos_signing_identity.txt`. Quando habilitado, credenciais ausentes param a compilação; não há fallback para assinatura ad-hoc. Com a flag não definida ou falsa, o macOS usa o certificado autoassinado estável acima, ou assinatura ad-hoc quando nenhum está configurado. Nenhum dos dois é notarizado, e o pin deve então indicar o certificado autoassinado.
- Authenticode opcional do Windows: `WINDOWS_CERTIFICATE_BASE64` (PFX) e `WINDOWS_CERTIFICATE_PASSWORD`. Sem eles, o instalador não é assinado.
- Android: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS` e `ANDROID_KEY_PASSWORD`. Mantenha o mesmo keystore para atualizações.
- TestFlight: variável de repositório `AGENTICOS_TESTFLIGHT_ENABLED=true`; segredos `IOS_CERTIFICATE_BASE64`, `IOS_CERTIFICATE_PASSWORD`, `IOS_PROFILES_GZIP_BASE64` (um gzip codificado em base64 de um array JSON com perfis em base64 para o aplicativo, widgets e extensão de compartilhamento) ou `IOS_PROFILES_BASE64_JSON` para o JSON não compactado, `APP_STORE_CONNECT_KEY_P8`, `APP_STORE_CONNECT_KEY_ID`, `APP_STORE_CONNECT_ISSUER_ID` e `APPLE_TEAM_ID`. Crie primeiro os identificadores do aplicativo, o App Group compartilhado e o aplicativo no App Store Connect. Credenciais existentes de implantação APNs ainda são exigidas para notificações push.

Credenciais de loja ficam no CI; jobs de release excluem arquivos temporários de assinatura. O envio ao TestFlight permanece desabilitado até ser explicitamente habilitado. Aprovação de loja, provisionamento e entrega assinada ao dispositivo exigem as contas do operador e não podem ser verificados por uma compilação local não assinada.

## Recapitulação { #recap }

- **O console fica no servidor.** A casca o abre; nada é incluído.
- **Nativo onde importa.** Menus, notificações, agentes fixados, Blobby, pergunta rápida e voz de qualquer lugar.
- **Seus agentes podem trabalhar neste computador** — em pastas que você escolhe, em modos que você escolhe, em sandbox pelo sistema operacional, e apenas para suas próprias execuções.
- **E em sua tela**, perguntando primeiro, emoldurada enquanto age e parada com um atalho.

O Quick Ask suporta até oito abas independentes em cada janela. A barra de abas mantém rascunhos, anexos, agentes selecionados e respostas em execução separados. Conversas recentes abre uma lista pesquisável e reutiliza uma aba já aberta; chats salvos restauram mensagens e oferecem histórico anterior. Abas inativas não capturam quedas de arquivos, atalhos de ditado nem foco. Conversas recentes mostra avatares de agentes em uma seção compacta expansível. Ela usa apenas o espaço de que seu conteúdo precisa, sem reservar altura de janela em branco. New chat é a única ação para abrir uma aba nova.

Em um navegador, um ícone de desktop ao lado do sino na barra lateral oferece o download; **Remind me in 14 days** pausa a oferta para aquela conta naquele navegador.

O Quick Ask tem um botão de microfone para ditado clique-para-iniciar, bem como manter-para-falar, e os mesmos controles de chamada de voz ao vivo que o chat. As chamadas usam o transporte configurado do agente selecionado, mostram legendas, aprovações e perguntas e salvam turnos falados na conversa. O envio de texto e o ditado aguardam enquanto uma chamada está ativa. Sair da aba ou trocar seu agente encerra a chamada e libera o microfone.

## Rotinas locais { #local-routines }

Uma recusa de um computador substituto não prova que o computador aprovado perdeu sua permissão: ele pode simplesmente estar offline. O proprietário recebe um aviso deduplicado para reconectar ou revisar o acesso, enquanto a rotina e seus payloads de evento continuam esperando. Uma recusa da sessão ativa originalmente selecionada ainda para a rotina para revisão.

No Linux, o aplicativo verifica se o bubblewrap instalado anuncia `--bind-fd` antes de oferecer escritas em pasta ou iniciar um comando em sandbox. Compilações ausentes, não suportadas ou sem resposta são recusadas; atualize o bubblewrap para habilitar esse modo.

O JSON de permissão de rotina é verificado contra sua impressão digital SHA-256 atual no chaveiro do sistema operacional. Editá-lo ou restaurar uma cópia feita antes da revogação não pode conceder acesso. Um chaveiro indisponível ou uma divergência bloqueia o acesso da rotina. **Atualização:** concessões de rotina mais antigas não têm impressão digital e exigem aprovação nova: desvincule explicitamente o computador, vincule-o novamente e revise suas rotinas. A mesma redefinição recupera uma escrita de permissão interrompida; o aplicativo nunca confia automaticamente em um armazenamento não verificado.

Crie uma rotina local com **Run as me**, escolha sua pasta e selecione acesso de leitura, escrita e comando separadamente. Comandos exigem acesso de escrita. Salvar primeiro cria uma rotina pausada. Na primeira vez, o aplicativo desktop pede uma vez, nativamente, para deixar **todas as suas rotinas** nesta organização trabalharem naquela pasta e nas pastas dentro dela, com aquelas operações; escolha sua pasta home para o computador inteiro.

Cada rotina posterior naquela pasta, agora ou depois, é salva sem perguntar, e a permissão vale depois que o aplicativo atualiza e depois que você entra novamente. Cancelar mantém a mesma rotina pausada; tentar novamente conclui sua configuração sem criar outra rotina. Uma concessão geral de pasta de chat nunca autoriza uma rotina.

**Configurações → Desktop → Routine permissions** lista as concessões da conta e organização atuais neste computador. Revogue uma ali para parar operações futuras. Trocar de servidor ou conta as limpa; uma permissão para uma rotina, concedida por um aplicativo mais antigo, também termina com sua sessão. Mudar uma pasta ou aumentar operações precisa de confirmação nativa nova. Navegador, tela, modelos locais, serviços MCP locais e acesso de computador inteiro estão fora de uma concessão de pasta de rotina. O agente publicado já deve habilitar Sandbox; escolher um destino local não habilita capacidades.

Quando o computador aprovado exato está offline antes da execução, uma ativação durável aguarda no PostgreSQL. A linha da rotina mostra a contagem pendente. Ocorrências agendadas/manuais se fundem enquanto esperam; eventos de entrada distintos mantêm seu próprio contexto e ID de ativação. O worker de minuto existente verifica a reconexão. Verificações de prontidão offline não fazem chamada de modelo e não consomem tentativas de falha de despacho. A admissão de início é confirmada com a execução antes de sua primeira chamada de modelo. Uma ativação iniciada nunca é repetida automaticamente após uma falha do worker; uma operação incerta de arquivo ou shell nunca é transformada em uma nova execução.

Pausar, mudar a tarefa ou a autoridade nativa, excluir a rotina ou alcançar seu fim cancela o trabalho antigo em espera em vez de movê-lo para outra pasta. Uma sessão de dispositivo revogada exige revisão. Três despachos mortos ou ausentes pré-admissão param a rotina e criam um incidente do proprietário; o contexto do evento que falhou permanece disponível na exportação de dados do proprietário. Contextos concluídos/cancelados são limpos imediatamente. Metadados de espera concluídos e contexto que falhou seguem a retenção de histórico de execuções da organização; esperas offline ao vivo permanecem até admissão, cancelamento ou exclusão.

Implante API, workers e desktop juntos e drene workers antigos antes de habilitar esse contrato. Desktops mais antigos não podem confirmar concessões de rotina; rotinas locais legadas precisam de revisão explícita. A migração `0272_routine_device_waits.py` acrescenta as esperas sem mudar a identidade da rotina. Antes de fazer downgrade, pause rotinas locais e drene seus jobs: o downgrade remove contexto de espera pendente e não o executa novamente. Execuções locais em espera existentes sem o snapshot de destino nativo exigem uma nova execução.

As escolhas de acesso local pertencem ao agente selecionado, não a um padrão global herdado por outros agentes. Revogar uma pasta também remove suas escolhas lembradas e consentimentos de codificação para pastas dentro dela. Aplicativos desktop mais antigos mantêm o consentimento de computador inteiro dentro de uma conversa; atualize o aplicativo para lembrá-lo entre conversas de um agente.

Enquanto sessões locais de codificação executam, `[session:api] Use the EU numbers` redireciona a sessão nomeada `api`. Com uma sessão ativa, uma correção não endereçada chega a ela; com várias, ela fica com o agente pai para evitar mudar uma tarefa não relacionada. O pai registra a correção uma vez quando continua.

Tarefas de codificação em sandbox no mesmo conjunto de ferramentas entram em fila para que seus snapshots de workspace não se sobreponham; sessões locais independentes ainda executam em paralelo.

Programas ACP personalizados instalados podem ser registrados em **External ACP agents**. Veja [Agente ACP externo](reference/capabilities.md#external-acp) para registro, permissões, identidade de sessão e limites de cobrança.

## Codex como runtime da conversa { #codex-conversation }

No chat Desktop, escolha uma pasta aprovada de **Full access** e depois **Conversation runtime → Codex · this computer**. O Codex agora faz a resposta da conversa; nenhum modelo hospedado delega o prompt a ele. Entre pelos controles nativos existentes de conta de codificação. Sua CLI detém a conta, a configuração de modelo e as cobranças; nenhuma concessão OAuth do cofre nem chave de perfil na nuvem é importada. Um ID exato opcional de modelo nativo deve ser reconhecido antes do prompt. O perfil normal de modelo permanece atribuição, não um segundo provedor de inferência.

**Runtime tool access** tem padrão somente leitura. Escritas e comandos nativos são recusados; ferramentas da plataforma são oferecidas apenas quando o classificador canônico estabelece comportamento somente leitura. Editar mantém as barreiras de permissão, aprovação e orçamento do agente. A CLI ainda executa com o acesso do sistema operacional da conta local, não uma sandbox do sistema operacional. Atividade nativa e respostas transmitidas entram no chat existente; chamadas encaminhadas da plataforma são limitadas pelo teto de etapas/chamadas de ferramenta da execução. Requisições internas nativas, tokens e cobranças de assinatura/API permanecem sem preço e sem medição.

Turnos concluídos registram um recibo de sessão nativa com escopo. Turnos e reinicializações subsequentes devem corresponder àquela sessão e ao histórico visível armazenado antes de enviar novo contexto. Mudar runtime, modelo ou política cria outro escopo. **Reset native session** mantém o chat e inicia um contexto nativo novo. Um recibo ausente ou com falha nunca retoma silenciosamente nem envia outra tarefa. Após Stop, desconexão ou entrega desconhecida, verifique efeitos antes de redefinir ou continuar; não há nova tentativa nem reversão automática.

Este modo suporta apenas o chat web de texto privado e não compartilhado do membro iniciador. Saída estruturada, prompts multimodais, overrides de configuração de modelo, Code Mode, revisores e compactação da plataforma devem estar desabilitados; a CLI nativa gerencia seu próprio contexto. Chamadas auxiliares de modelo precisam de um provedor suportado separado, não acesso recursivo à sessão primária. API, voz, agendamentos e outros chamadores não podem tomar emprestada a conta Desktop. Perfis de modelo Codex existentes e tarefas delegadas de codificação permanecem escolhas separadas. Login de conta real, direito, efeitos de ferramentas, cotas e reinicialização/retomada exigem testes de aceitação.

## Encaminhar ferramentas da plataforma { #runtime-platform-tools }

**External ACP agent → Forward platform tools** está desligado por padrão. Habilite-o para deixar o runtime registrado chamar as ferramentas já admitidas nesta execução do AgenticOS. Ele exige a conversa privada e não compartilhada do membro iniciador e computador aprovado. O Desktop pede consentimento nativo separado; o consentimento existente de pasta sozinho não habilita a ponte. As seções de provedor abaixo descrevem padrões, a menos que essa opção esteja habilitada.

Um endpoint MCP loopback detido pelo processo carrega requisições pelo gerenciador preparado de ferramentas do Pydantic AI. O Pi usa uma extensão detida pelo aplicativo; o Muse usa a configuração MCP por sessão de seu SDK. Validação, permissões de recursos, verificações de orçamento, política de aprovação e triagem de resultados continuam se aplicando. Ferramentas de delegação de runtime são excluídas e chamadas encaminhadas executam sequencialmente. Um runtime que não descobre o catálogo com escopo é recusado antes de um prompt ACP. Nenhum token bearer da plataforma é dado ao programa.

Ações que precisam de aprovação mostram seus argumentos completos no chat ao vivo. A aprovação é confirmada antes que a ação execute e a autoridade é verificada novamente quando a resposta chega. Autoridade ausente, cartões grandes demais, rejeição, expiração ou desconexão nunca inventam consentimento nem colocam o RPC ao vivo em espera. Cancelamento, entrega incerta e resultados grandes demais ou não suportados são falhas explícitas; ações nunca são repetidas automaticamente. As credenciais da ponte local expiram com seu processo. Ferramentas nativas do fornecedor mantêm seus privilégios existentes e cobrança da conta.

## Antigravity por ACP { #antigravity-acp }

Instale a CLI Antigravity do Google. Em **External ACP agents**, escolha um de dois modelos de configuração e insira o caminho absoluto relatado por `which agy`. Ambos permitem apenas o argumento `acp`, e nenhum copia arquivos de token.

| Modelo | Login | Cobrança |
| --- | --- | --- |
| **Antigravity** | Login pessoal do Google (`oauth-personal`). Execute `agy acp --login` primeiro. Chaves de API Gemini herdadas e seletores API/Vertex são removidos. | Seu plano Google AI |
| **Antigravity · Gemini API key** | `gemini-api-key`, usando uma chave Gemini escolhida do cofre (finalidade Google Gemini ou Custom) para a execução, caso contrário a `GEMINI_API_KEY` que o Desktop herdou. Uma chave do cofre precisa de seu próprio acesso de visualização a ela e tem acesso apenas a seu chat privado em seu próprio computador. Uma chave ausente recusa o lançamento; o login salvo do Google nunca é usado em seu lugar. | Preços e termos da API Gemini |

Usar o primeiro modelo carrega um risco para sua conta Google. A Seção 6 dos [Termos Adicionais do Antigravity](https://antigravity.google/terms) restringe o login de consumidor por ferramentas de terceiros, e um mantenedor do Google [escreveu no rastreador de issues da CLI](https://github.com/google-antigravity/antigravity-cli/issues/1493) que ela não deve sustentar um harness de agente de terceiros, com aplicação por abuso e suspensão da conta como consequência. Outros clientes, como o T3 Code, oferecem o mesmo login. O console pede que você aceite esse risco antes de registrar o modelo; a decisão e suas consequências são suas. O modelo de chave de API Gemini o evita.

Habilite **External ACP agent** no Builder com o ID registrado. O Desktop exige o método de autenticação ACP do modelo antes que uma sessão comece, mesmo quando o vínculo usa o modo de configuração do programa. Um login recusado ou não suportado falha sem tentar outra conta ou modo de cobrança.

Peça ao agente para usar `inspect_acp_agent` para ler as escolhas de modelo e pensamento da sessão atual. O catálogo não envia prompt de inferência e não é armazenado em cache entre contas. Um seletor ausente difere de uma lista vazia. Defina **External model ID** como um ID exato retornado para escolher um modelo de runtime; deixá-lo vazio mantém a configuração da CLI. Uma configuração de modelo não suportada falha explicitamente.

Isso executa tarefas delegadas usando as ferramentas nativas do Antigravity. É separado dos perfis de modelo da API Gemini e não encaminha ferramentas da plataforma AgenticOS por padrão. O uso não tem preço no AgenticOS. O Google restringe alguns modelos de terceiros a clientes nomeados; o AgenticOS se identifica como AgenticOS e não promete acesso além de seu próprio catálogo anunciado.

### Agentes registrados como runtime da conversa { #external-runtime }

O Antigravity com uma chave Gemini do cofre usa o campo opcional de ID de modelo nativo em vez de verificar a chave herdada pelo Desktop. Deixe-o vazio para manter o padrão da CLI; um ID explícito é verificado contra a sessão em execução antes que um prompt seja enviado.

Qualquer agente registrado em **External ACP agents** também pode responder à própria conversa, em vez do perfil de modelo do agente, sob o [mesmo contrato](#codex-conversation) que Codex e Claude Agent: Antigravity em qualquer modo, Cursor, Cline, Grok, Kimi, Qwen, Devin, Mistral Vibe, OpenCode e Go, Hermes, Muse e programas ACP personalizados. Modelos Pi falam RPC em vez de ACP e aceitam apenas tarefas delegadas.

Escolha **This computer** com acesso total e depois **Conversation runtime → External agent · this computer**, e escolha o registro quando houver mais de um. O Desktop lê os modelos daquele registro com seu próprio login e nenhum turno de modelo e os lista em **Model**; **Agent default** mantém a seleção da CLI. Mistral Vibe, Kimi, Qwen, Devin, Hermes e Muse escolhem seu modelo em suas próprias configurações, portanto nenhuma lista é lida. Uma leitura que falha mostra a recusa da CLI e **Read models again**. Um modelo listado não é prova de direito nem de cota restante.

O runtime está disponível a menos que o operador defina `EXTERNAL_NATIVE_CONVERSATION_ENABLED=false`. CLIs registradas não prometem confinamento somente leitura, portanto o runtime sempre executa com seu próprio acesso a ferramentas, e as ferramentas da plataforma AgenticOS mantêm a política de aprovação do agente. O Hermes recebe o mesmo home privado por conversa que para tarefas delegadas. Um registro que não fala ACP é recusado antes que qualquer prompt seja enviado, e mudar o registro ou o modelo inicia uma nova sessão nativa. Com um login pessoal do Antigravity, o seletor repete o risco de conta que você aceitou ao registrá-lo.

Login de conta real, direito, cota, revogação e retomada após reinicialização ainda exigem testes de aceitação. Veja o [guia oficial ACP](https://antigravity.google/docs/ide/extensions/acp) para métodos de autenticação suportados e restrições de cliente.

## OpenCode e Go por ACP { #opencode-acp }

Instale o OpenCode, execute `opencode auth login` em um terminal e depois registre seu caminho absoluto de executável com o modelo **OpenCode** em **External ACP agents**. O modelo inicia `opencode acp`. Credenciais de provedor, endpoints personalizados e configurações do projeto ficam no OpenCode; o AgenticOS não copia chaves nem reescreve sua configuração. Isso delega tarefas nativas e não encaminha ferramentas do AgenticOS por padrão nem substitui o runtime principal da conversa.

Use `inspect_acp_agent` para um snapshot de sessão das escolhas de modelo configuradas. Ele aguarda brevemente atualizações atrasadas do catálogo ACP; `refresh_pending` significa que nenhuma escolha de modelo chegou dentro daquela janela. Inspecione novamente depois de concluir a configuração da CLI. O catálogo descreve configuração, não direito verificado nem cota restante. Defina **External model ID** como um ID exato retornado ou mantenha o padrão da CLI.

Para o **OpenCode Go**, conecte a chave Go em **OpenCode Go** usando `/connect` no próprio OpenCode. Registre o modelo separado **OpenCode Go** e escolha um modelo `opencode-go/…`. Uma tarefa exige esse namespace tanto antes da seleção quanto nas configurações de sessão reconhecidas; seleções ausentes ou diferentes falham antes de um prompt de inferência. A descoberta filtra outros provedores deste registro. Não há fallback automático para outro provedor primário após uma recusa.

O Go é para trabalho de codificação. A restrição de namespace cobre o modelo primário; os modelos auxiliares do OpenCode e as configurações de **Extra Usage** do Go podem incorrer em cobranças adicionais. O AgenticOS relata gasto externo como sem preço. Login de conta, cota Go, revogação e reinicialização/retomada precisam de testes de aceitação com conta real. Veja o [guia ACP](https://opencode.ai/docs/cli/acp/) e a [configuração de conta Go](https://opencode.ai/docs/console/go/).

## Cursor por ACP { #cursor-acp }

Instale a CLI Cursor, execute `agent login` e verifique `agent status`. Registre o caminho absoluto do executável usando o modelo **Cursor**. Ele inicia `agent acp`, exige o método anunciado `cursor_login` e remove overrides herdados `CURSOR_API_KEY` e `CURSOR_AUTH_TOKEN`. O login fica com o Cursor; o AgenticOS não lê arquivos de token, não muda configurações do Cursor nem instala sua CLI. Este modelo suporta a conta CLI, não um registro por chave de API. O modelo separado **Cursor API key** é descrito [abaixo](#native-account-controls-and-launch-models).

Use `inspect_acp_agent` para escolhas de modelo da sessão e **External model ID** para um ID exato retornado. Um seletor ausente não implica elegibilidade da conta. O uso não tem preço; as configurações da conta Cursor decidem assinatura, sob demanda e outras cobranças. Saia usando `agent logout` e depois remova ou registre novamente a entrada Desktop para parar sessões detidas e limpar a continuação lembrada. Registre novamente após uma troca de conta; mudar apenas credenciais da CLI não revoga um processo em execução.

Perguntas nativas e revisões completas de plano aparecem no chat ao vivo; apenas sua resposta explícita é retornada. Veja [perguntas de runtime](#runtime-questions). Permissões padrão de ferramentas ACP usam a política de delegação existente. Esta integração exige acesso local total e não encaminha ferramentas do AgenticOS por padrão. Login de conta real, elegibilidade de modelo, recusa por cota e reinicialização/retomada permanecem acompanhamentos de aceitação. Veja [Cursor ACP](https://cursor.com/docs/cli/acp) e [autenticação da CLI](https://cursor.com/docs/cli/reference/authentication).

## Cline por ACP { #cline-acp }

Instale uma versão da CLI Cline com suporte direto a ACP e registre seu caminho absoluto de executável usando **Cline** ou **Cline API key**. Ambos iniciam `cline --acp` sem flags de aprovação automática, fixam `CLINE_PROVIDER=cline` e usam o ciclo de vida existente de processo/sessão detido. Eles não conectam a um hub compartilhado em segundo plano.

Para **Cline**, conclua `cline auth` primeiro. O filho nativo remove `CLINE_API_KEY` herdada e autentica com o método de conta anunciado `cline`. Para **Cline API key**, inicie o Desktop com `CLINE_API_KEY` em seu ambiente de processo; nenhuma chave é aceita na especificação (spec), nos argumentos de registro ou nas mensagens do servidor. Uma chave ausente ou vazia recusa o lançamento antes que uma sessão comece. A CLI recebe essa chave diretamente; o AgenticOS não faz fallback para login armazenado. Nenhuma credencial é persistida por esta integração.

`inspect_acp_agent` lê o catálogo da sessão sem inferência. Defina **External model ID** como um ID exato que ele retorna ou mantenha a seleção da CLI. Créditos de conta, ofertas gratuitas e cobranças dependem do Cline; esta integração não promete nem modelo gratuito nem direito de assinatura. O uso permanece sem preço. Registre novamente ou remova a entrada depois de mudar credenciais para parar seus processos e limpar a continuação. Acesso local total é exigido; ferramentas da plataforma não são encaminhadas por padrão.

Login de conta/chave, recusa por crédito, modelos disponíveis e reinicialização/retomada ainda precisam de aceitação com conta real. Veja [Cline ACP](https://github.com/cline/cline/blob/main/docs/usage/acp.mdx).

## Mistral Vibe por ACP { #mistral-vibe-acp }

Instale o Mistral Vibe, conclua `vibe --setup` e depois registre o caminho absoluto do executável `vibe-acp` com o modelo **Mistral Vibe** e sem argumentos. O modelo exige ACP `browser-auth`, desabilita telemetria para este filho e habilita o catálogo experimental de modelos do Vibe. Ele deixa arquivos de configuração e credencial com o Vibe. O login pelo navegador pode provisionar ou reutilizar uma chave de API; não é prova de direito de assinatura Le Chat.

`inspect_acp_agent` aguarda brevemente atualizações do catálogo da sessão e inclui `credentials` higienizadas: `kind=api_key`, sua fonte (`os_keyring`, `cli_file` ou `environment`) e se o Vibe relata a saída nativa como disponível. Relatórios de tarefa carregam os mesmos fatos. Nenhuma identidade de conta, chave, domínio ou erro de configuração é copiado para esses resultados. Um contrato de status desconhecido ou credencial indisponível falha antes de um prompt de inferência. O status descreve armazenamento de credencial, não crédito restante nem o plano da conta.

Mantenha cobranças de API e assinatura sob os próprios controles da conta; o uso externo não tem preço. Chaves herdadas permanecem com a CLI e não podem ser revogadas removendo um registro. Use os próprios controles de configuração/conta do Vibe e depois remova ou registre novamente a entrada Desktop para parar processos detidos e limpar a continuação. Isso suporta autenticação local pelo navegador, não login delegado pelo navegador em um host remoto. Acesso local total é exigido; o encaminhamento de ferramentas da plataforma é uma opção explícita descrita [acima](#runtime-platform-tools). Login de conta real, limites de crédito, saída e reinicialização/retomada precisam de testes de aceitação. Veja a [configuração ACP do Vibe](https://docs.mistral.ai/vibe/code/use-vibe-in-other-ides).

O Mistral Vibe relata `configuration_policy=launch`: escolha um External model ID anunciado. O Desktop define `VIBE_ACTIVE_MODEL` apenas neste filho; ele nunca invoca a operação de modelo do Vibe que escreve configurações.

## Grok Build por ACP { #grok-acp }

Instale o Grok Build, conclua `grok login` (ou `grok login --device-auth`) e registre o caminho absoluto de `grok` com o modelo **Grok**. Ele inicia `--no-auto-update agent stdio`, remove `XAI_API_KEY` e `GROK_CODE_XAI_API_KEY` herdadas e define `GROK_DISABLE_API_KEY_AUTH=true` apenas para este filho.

O AgenticOS exige o método anunciado `cached_token`, rejeita um runtime que ainda anuncia `xai.api_key` e solicita autenticação headless. Ele não importa arquivos de token nem faz fallback para uma chave ou outro login. Inspecione modelos por `inspect_acp_agent`; configurações de conta, gateway e plano determinam disponibilidade e cobrança. Este modelo não promete que todo plano Grok inclua Build. Perguntas humanas usam o cartão do chat ao vivo; uma resposta final vazia é uma falha explícita.

Registre novamente depois de trocar de conta. O modelo separado **Grok API key** isola essa credencial de contas CLI salvas; veja [controles nativos de conta](#native-account-controls-and-launch-models). Login de conta real, cotas, cancelamento e acesso a modelos permanecem verificações de aceitação. Veja a [referência da CLI Grok](https://docs.x.ai/build/cli/reference).

## Kimi Code por ACP { #kimi-acp }

Instale a CLI Kimi Code, conclua `kimi login` e registre o caminho absoluto de `kimi` usando **Kimi Code**. O modelo inicia `acp` e exige autenticação anunciada `login`. Esta operação verifica a prontidão de login da CLI; o AgenticOS não abre um terminal de login nem importa arquivos de token. Credenciais ausentes ou expiradas param a tarefa sem tentar outro método.

Escolha um ID exato de modelo Kimi de `inspect_acp_agent`. O host de lançamento verificado pela fonte muda apenas sua configuração em memória; o Kimi mantém credenciais, atualização e cobrança. Perguntas humanas ainda usam o cartão do chat ao vivo.

Registre novamente depois de trocar de conta. Direito de conta real, cota, reconexão, cancelamento e modelos disponíveis permanecem verificações de aceitação. Esta é execução local delegada; ela não encaminha ferramentas da plataforma AgenticOS por padrão. Veja [Kimi ACP](https://www.kimi.com/code/docs/en/kimi-code-cli/reference/kimi-acp).

## Assinatura Qwen por ACP { #qwen-subscription-acp }

Instale uma CLI Qwen Code atual, execute `qwen` e use `/auth` para escolher **Qwen Account with Subscription**. Registre o caminho absoluto de `qwen` com **Qwen subscription**. O filho inicia `--acp --auth-type=qwen-subscription` e remove `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` e `DASHSCOPE_API_KEY` herdadas. Versões não suportadas da CLI devem ser atualizadas em vez de substituídas por um fallback de chave de API.

Este modelo não chama ACP `authenticate`, que pode mudar a escolha de autenticação salva. O Qwen usa seu próprio login de assinatura. Um ID opcional de modelo anunciado é passado por `--model` no lançamento e deve ser confirmado antes da inferência.

O acesso por assinatura Qwen Plus/Pro é distinto das chaves de API do Alibaba Model Studio e dos endpoints Coding/Token Plan. A cota OAuth gratuita legada descontinuada não é oferecida. Planos e cotas exigem aceitação com conta real, junto com expiração/revogação, cancelamento, reconexão e modelos disponíveis. Registre novamente depois de trocar de conta. O encaminhamento de ferramentas da plataforma é uma opção explícita descrita [acima](#runtime-platform-tools). Veja [autenticação Qwen](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/auth/).

## CLI Devin por ACP { #devin-acp }

Instale a CLI Devin, conclua `devin auth login` e verifique `devin auth status`. Registre seu caminho absoluto de `devin` com **Devin**. O modelo inicia `--permission-mode normal acp`, exige o método anunciado `devin-browser` e rejeita flags extras de nuvem ou de bypass de permissão. As credenciais permanecem na CLI; o AgenticOS não as importa.

Isso delega à CLI local, não à API de tarefas do Devin Cloud. Um modelo opcional anunciado é passado por `--model` no lançamento e deve ser confirmado antes da inferência. Políticas da conta determinam acesso e cobrança.

Registre novamente depois de trocar de conta. Login/expiração/revogação, cotas, modelos, retomada multiturno, cancelamento e substituição de conta exigem aceitação com conta real. A UI nativa de entrada humana permanece não verificada. O encaminhamento com escopo de ferramentas da plataforma é uma opção explícita descrita [acima](#runtime-platform-tools). Veja [Devin ACP](https://docs.devin.ai/cli/acp/zed) e [comandos](https://docs.devin.ai/cli/reference/commands).

## Pi por RPC nativo { #pi-rpc }

Registre **Pi** em Configurações → Desktop app com o caminho absoluto de `pi`. O modelo inicia exatamente `--mode rpc`, usando provedor, modelo, contas e extensões próprios do Pi. Conclua o login e selecione o modelo no Pi primeiro; mantenha External model ID vazio. Esta é execução delegada em uma pasta de acesso total explicitamente aprovada, sem sandbox do sistema operacional. Ferramentas da plataforma estão desligadas por padrão; este modelo nunca exporta chaves do cofre. As ferramentas e extensões locais do Pi mantêm seus próprios privilégios. A cobrança por assinatura ou API segue sua conta selecionada e permanece sem preço.

Use `inspect_acp_agent` para descobrir IDs de modelo qualificados por provedor do catálogo Pi configurado. O nome da ferramenta é mantido por compatibilidade; o transporte é Pi RPC, não ACP. Uma listagem não estabelece autenticação, direito nem créditos. Tarefas nomeadas lembram o arquivo de sessão nativa sob o escopo existente de revisão tenant/pessoa/chat/pasta/registro. Registre novamente depois de trocar de conta. Retomada que falha é recusada em vez de iniciar silenciosamente uma sessão diferente.

A conclusão aguarda `agent_settled`, incluindo novas tentativas automáticas e compactação após `agent_end`. Um prompt que falhou, foi abortado, enfileirado ou tratado por extensão nunca é relatado como concluído. Stop limpa trabalho enfileirado, aborta o turno ativo e fecha a árvore de processos detida. Diálogos de extensão suportados usam o cartão do chat ao vivo; nenhuma resposta humana é inventada. Transmissão de conta real, reinicialização/retomada, cota, cancelamento e compatibilidade de extensões permanecem verificações de aceitação. Veja [Pi RPC](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/rpc.md).

## Muse pelo SDK oficial { #muse-sdk }

Escolha **Muse** ou **Muse API key** em Configurações → Desktop app, com o caminho absoluto para a CLI Muse **1.4.23**. O AgenticOS inclui o `@muse-code/sdk` correspondente licenciado sob MIT em seu runtime Node gerenciado. O SDK nativo detém negociação MSP, reconstrução de eventos, repetição e resultados de turno; um adaptador do AgenticOS o conecta ao transporte de tarefa existente. Ele inicia seu próprio processo `muse serve` em primeiro plano. Ele não se anexa a um daemon nem trata uma conta Meta como um token genérico de modelo.

Conclua a configuração de primeira execução em `muse`. O Muse dá precedência a chaves de ambiente sobre chaves armazenadas, depois ao login pelo navegador. Inspecione o runtime para ver a fonte efetiva de chave de API ou OAuth, sem copiar tokens nem rótulos de conta para o relatório. O modo de chave de API exige `META_API_KEY` no Desktop e confirmação da faixa de chave de ambiente; uma chave salva ou sessão de navegador não pode substituí-la silenciosamente. O login pelo navegador não estabelece direito nem cobrança. Contas Meta gerenciadas podem exigir chaves de API. O uso permanece sem preço.

Tarefas exigem consentimento explícito de pasta de acesso total. O Muse mantém suas ferramentas nativas e extensões configuradas; ferramentas da plataforma não são encaminhadas por padrão e execução sem ferramentas não é oferecida. Descubra o catálogo atual de modelos qualificados por provedor com `inspect_acp_agent`; mudanças de modelo exigem correspondência no catálogo e reconhecimento do servidor. Sessões duráveis usam o histórico de retomada com escopo existente; persistência não suportada ou divergência SDK/CLI recusa a execução. O cancelamento chega ao turno do SDK e fecha a árvore de processos detida. Resultados finais de falha ou desconhecidos nunca são tratados como conclusão. Direito de conta real, cota, reinicialização/retomada, parada e compatibilidade de extensões instaladas permanecem testes de aceitação. Veja [Muse SDK](https://github.com/meta-models/muse-code-sdk) e [autenticação](https://www.musemuse.dev/docs/muse-code/auth).

## Perguntas de runtime { #runtime-questions }

Perguntas do Cursor e revisões completas de plano, perguntas do Grok, o fallback de permissão de pergunta do Kimi, diálogos select/confirm/input/editor do Pi e entradas de usuário do SDK Muse aparecem no cartão existente do chat ao vivo. Limites de múltipla escolha, identidades oferecidas e prévias nativas são preservados. Editores Pi mantêm indentação, quebras de linha e uma substituição vazia explícita. Solicitações de senha ficam no próprio login do fornecedor.

Respostas exigem o socket ao vivo e autorizado da pessoa iniciadora e a identidade atual da pergunta. Stop, desconexão, expiração nativa ou liquidação terminal fecha o cartão pendente; uma resposta tardia não pode responder a uma solicitação posterior. Sem uma superfície de pergunta ao vivo, solicitações suportadas são explicitamente canceladas. Esses diálogos não concedem permissões de ferramenta nem enfraquecem a política de delegação configurada. Perguntas e respostas aceitas entram na linha do tempo existente da conversa.

### Gerenciar a conta Muse no Desktop { #muse-account }

Cada registro Muse oferece **Check account**, **Sign in to Muse** e **Sign out of Muse**. O login por dispositivo usa o SDK fixado e o próprio fluxo de código de dispositivo do Muse. Confirme a solicitação nativa, abra o endereço HTTPS exibido e insira seu código. Mantenha Settings aberto até a conclusão. Cancel, fechar o controle, um registro/servidor alterado ou dez minutos sem conclusão encerra o processo de login detido. Nenhum rótulo de conta, chave ou código de dispositivo é enviado ao backend ou ao modelo.

O login exige uma conta Muse desconectada, sem chave de API que a substitua. O modelo exigido de chave de ambiente oferece status e saída, sem login pelo navegador. Sair remove a conta/chave armazenada do Muse, enquanto uma `META_API_KEY` herdada permanece ativa e é relatada como tal. Mudar a conta para todas as tarefas Muse e limpa suas continuações porque suas credenciais locais da CLI são compartilhadas. Novas tarefas Muse aguardam até o gerenciamento da conta terminar. Aceitação de plano do fornecedor e login/logout por dispositivo com conta real permanecem testes de fumaça.

## Pi com uma chave de API selecionada do cofre { #pi-vault-key }

Registre **Pi · Inception**, **Pi · DeepSeek** ou **Pi · OpenRouter** com o caminho absoluto para a CLI Pi **1.5.2**. Na configuração do agente ACP externo, escolha o mesmo **Vault-key provider**, selecione sua chave de API do cofre e defina um **External model ID** qualificado por provedor, como `deepseek/<model-id>`. Essas são faixas de chave de API, separadas das próprias contas salvas do Pi e dos provedores diretos existentes do Pydantic AI.

Apenas o computador privado e de acesso total aprovado do membro iniciador pode receber a chave. O acesso de execução do agente sozinho é insuficiente: o vínculo atual na organização e a visibilidade independente desta chave exata do cofre são verificados antes de cada lançamento ou inspeção. Execuções anônimas, de sala compartilhada e personificadas não podem exportá-la. O registro nativo deve reconhecer o mesmo provedor antes que um prompt possa ser enviado. A rotação da chave muda o escopo de continuação.

O Pi usa uma configuração privada temporária sem login salvo nem extensões, skills, modelos de prompt ou servidores MCP descobertos. Uma extensão sem chave recebe a chave em seu ambiente filho, remove as variáveis de inicialização e substitui a autenticação do provedor, incluindo ambos os dialetos de cabeçalho do OpenRouter. A chave nunca entra em argumentos de comando, arquivos gerados, parâmetros de ferramentas do modelo nem relatórios. Ferramentas nativas mantêm acesso local total; isto não é uma sandbox do sistema operacional. Trechos de texto são retidos até que uma resposta completa possa ser mascarada; a atividade de ferramentas permanece visível.

IDs de modelo de chat da Inception, limites de contexto/saída e preços vêm de seu catálogo de chat autenticado atual. DeepSeek e OpenRouter usam o catálogo e transporte Pi fixados. Mudanças exatas de modelo exigem um reconhecimento nativo correspondente. A inspeção retorna no máximo 128 escolhas, mantém o modelo atual primeiro e relata truncamento; uma listagem de modelos não prova nem direito da conta nem crédito restante. Cobranças permanecem sem preço no AgenticOS. Chaves inválidas, recusa por crédito e modelos não suportados falham sem outra conta salva ou fallback de cobrança.

Arquivos privados de sessão nativa permanecem com escopo para o chamador, agente, chat, pasta, registro e revisão da chave selecionada. A configuração temporária é removida com o processo detido. Remova ou registre novamente a entrada nativa para revogar suas continuações. Testes de fumaça de conta/chave cobrem trabalho transmitido, 401/402, cotas, reinicialização/retomada e Stop. O encaminhamento de ferramentas da plataforma é uma opção explícita descrita [acima](#runtime-platform-tools). Veja [extensões de provedor Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/custom-provider.md) e [modelos Inception](https://www.inceptionlabs.ai/models).

Codex e Claude Agent estão disponíveis a menos que o operador defina `CODEX_NATIVE_CONVERSATION_ENABLED=false` ou `CLAUDE_NATIVE_CONVERSATION_ENABLED=false`. Cada pessoa usa sua própria conta CLI e responde por seus termos. A OpenAI não permite autenticação App Server para serviços comerciais ou hospedados sem aprovação, e a Anthropic exige aprovação prévia para oferecer login claude.ai ou limites de taxa de consumidor em um produto SDK de terceiros; o seletor diz que o provedor pode limitar ou suspender uma conta. Os toggles não estabelecem nem direito nem aprovação. Mudar o login pelo Desktop para os processos ativos daquele runtime e limpa suas continuações salvas; redefina a sessão nativa antes de continuar. Mudanças manuais de conta fora do Desktop também exigem uma redefinição explícita.

O Claude Agent usa o adaptador ACP existente e fixado do Claude Code como runtime primário da conversa, com o mesmo contrato de sessão privada, transmissão, política de ferramentas e recuperação que o Codex. O binário do fornecedor e seus métodos de autenticação permanecem inalterados. A interface usa o nome permitido “Claude Agent”.

## Runtime Hermes em primeiro plano { #hermes-runtime }

Registre o **executável Python** de um ambiente Hermes preparado, com o modelo Hermes e sem argumentos. Esta integração usa a revisão de fonte do Hermes `91cb42b51bddc6841c4e50183c41c96d59e48516`. Prepare esse checkout usando as instruções de dependências upstream e depois selecione seu ambiente Python. O Desktop verifica os três arquivos de limite do adaptador antes da inferência. Uma revisão de fonte diferente é recusada até que seu contrato seja revisado.

O Desktop executa `HermesACPAgent(session_manager=SessionManager())` em seu próprio processo. Chamar `hermes acp` normalmente seleciona o visualizador de gateway compartilhado. O gerenciador de sessão explícito mantém esta integração em primeiro plano: Stop fecha sua árvore de processos detida e nunca para nem toma emprestado um gateway pessoal. Descoberta de modelos, transmissão multiturno, permissões nativas e ferramentas opcionais da plataforma com escopo usam o limite ACP existente.

A conversa privada de cada membro iniciador recebe um home Hermes separado, também vinculado ao agente, pasta nativa, conexão e revisão de registro. Execuções compartilhadas ou personificadas são recusadas. O primeiro lançamento mostra o home exato e instruções locais de configuração. Defina `HERMES_HOME` para aquele diretório em seu terminal e execute o Python selecionado com `-m hermes_cli.main --profile default setup`; para Nous Portal, use `-m hermes_cli.main --profile default auth add nous --type oauth`. Configure o modelo/provedor ali. Nenhum home, memória, skills ou arquivos de token existentes são importados.

O Hermes detém credenciais, atualização, cobrança configurada de API/assinatura e ferramentas nativas. Login e um catálogo de modelos não estabelecem direito de plano. O uso não tem preço. Pare a execução antes de mudanças de conta e registre novamente para invalidar continuações e selecionar um perfil novo. Remover um registro não exclui arquivos de perfil do fornecedor; aposente aquele home separadamente quando sua conta não for mais necessária. Ferramentas nativas mantêm o acesso local total explicitamente aprovado. Verificações com conta real são registradas separadamente no PR.

## Controles nativos de conta e modelos de lançamento { #native-account-controls-and-launch-models }

Em **Configurações → Desktop app**, registros Cursor, Grok, Kimi, Devin e Vibe oferecem status de conta, login, reconexão, saída e cancelamento. Reconectar sai primeiro. Uma confirmação nativa referencia o executável antes da mutação; todos os registros daquela CLI param, continuações salvas e consentimento são limpos, e novos lançamentos aguardam o processo de conta parar. O login permanece detido pelo fornecedor; códigos e detalhes de credencial nunca chegam ao backend. O Vibe relata chaves de ambiente herdadas explicitamente e recusa removê-las.

**Cursor API key** exige a `CURSOR_API_KEY` do Desktop e remove `CURSOR_AUTH_TOKEN`. **Grok API key** exige `XAI_API_KEY`, usa um `GROK_HOME` privado sem contas ou configurações copiadas e autentica apenas como `xai.api_key`. Dados de sessão com escopo sobrevivem a reinicializações de processo; o `auth.json` detido pela CLI é removido na saída e antes da reutilização após uma falha. Chaves ausentes ou autenticação recusada nunca selecionam um login salvo. A descoberta de modelos usa o mesmo caminho isolado de credencial.

Escolhas de modelo Vibe, Kimi, Qwen e Devin se aplicam ao processo lançado (`configuration_policy=launch`), nunca a padrões do usuário. O runtime deve reconhecer o modelo solicitado antes de qualquer prompt; divergências e overrides separados de raciocínio são recusadas. Deixe o modelo vazio para manter o padrão da CLI. Seleções Kimi exigem a revisão de fonte instalada por Python `9ab1286b8fe4e6bcd116949a27ce5e0ac3389c82`; registre seu iniciador `kimi` cujo shebang referencia o Python daquele ambiente. O host detido verifica impressões digitais da fonte antes de carregá-lo. Uma CLI congelada ou incompatível é recusada para overrides de modelo.

Atualize API e Desktop juntos. Esses controles e testes de protocolo não verificam acesso a plano com conta real, cota nem cobrança; esses testes de aceitação permanecem adiados.
