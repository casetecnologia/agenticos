---
source_sha: "bd1a0be5e3c3"
---

# A própria implantação { #the-deployment-itself }

A maior parte deste produto é sobre agentes. Esta página é sobre a coisa dentro da qual eles executam.

**Uma instalação, com um nome, uma marca, uma regra sobre quem pode entrar nela e um toggle que a fecha.** Tudo isso fica em uma única linha de banco de dados e é editado a partir de `/admin/settings` por quem detém `is_app_admin` — sem nova implantação, sem variável de ambiente, sem recompilação.

!!! info "Por que essa autoridade, e não uma permissão"

    Uma permissão tem escopo para uma organização. Esta linha não está em uma.

    É a mesma autoridade que já administra usuários e tenants em toda a instalação.

O console agrupa essas configurações em Identity, Access & accounts, File limits, Announcements & maintenance, Services & costs e Updates & diagnostics. Cada seção tem uma URL compartilhável `?section=`. Seguir outro link de seção preserva edições não salvas. Enquanto qualquer coisa está não salva, uma barra de salvar no rodapé da coluna de configurações oferece **Salvar**, que aplica os campos editados entre seções, e **Descartar**, que restaura seus valores salvos. Uploads de imagem e credenciais de push móvel mantêm suas próprias ações imediatas de salvar; anúncios e manutenção são cartões separados.

A seção Services & costs também contém taxas manuais de moeda e a preferência padrão de moeda da organização. As taxas são unidades de moeda por USD; USD deve permanecer exatamente 1. Limpar o override de moeda restaura `DEFAULT_ORG_CURRENCY` e `CURRENCY_RATES`. Essas configurações não reinterpretam preços armazenados nem limites existentes em USD.

Custos de relatório, estimativas e formulários de limite compartilham uma cotação congelada da organização. Mudar taxas manuais de preços afeta conversões futuras de preços, não aquela cotação. Uma mudança explícita de moeda da organização ou do padrão da implantação registra uma nova cotação de relatório sem reescrever recibos ou limites em USD. Declarações originais de limite permanecem disponíveis; veja [moeda de limite](governance.md#limit-currency).

## Identidade { #identity }

| Campo | Onde aparece |
|---|---|
| Nome | A barra lateral, o cabeçalho de login, a aba do navegador, o cartão OpenGraph e todo e-mail que esta implantação envia |
| Slogan | Ao lado do nome no título da aba e em um link compartilhado |
| Descrição | A descrição da página e prévias de link |
| Logo | Onde quer que o nome apareça — o link da marca, o cabeçalho de login, as páginas legais |
| Favicon | A aba do navegador |
| Texto de rodapé | Sob o formulário de login |
| URL de Termos, URL de Privacidade | Todo link que, caso contrário, oferece as páginas incorporadas `/legal/*` |

!!! note "Uma coluna nula significa *o incorporado*, não *vazio*"

    Um operador que limpa um campo está pedindo o padrão de volta, não um cabeçalho de login sem nome. A API responde *overrides* e cada renderizador resolve um nulo contra seu próprio incorporado.

Um operador que nunca abriu a página não tem linha alguma. O console resolve um nulo contra `APP_NAME` e `SITE` em `frontend/src/lib/`; o backend o resolve contra `settings.PROJECT_NAME` para o e-mail que ele mesmo envia.

O nome também alcança o que o backend referencia a partir do produto. Cada um mantém o próprio nome do produto, `AgenticOS`, até um ser definido:

| Onde | Quando uma renomeação o alcança |
|---|---|
| O agente inicial que cada nova organização recebe e sua entrada no catálogo de modelos. Seu identificador permanece `@agenticos` | Organizações criadas depois. Um agente já instalado mantém seu nome; renomeie-o no Builder |
| A solicitação de aprovação de um canal para uma ferramenta da plataforma ("create routine in …") | A próxima solicitação |
| Uma pergunta que as próprias ferramentas da plataforma fazem por um runtime de codificação | A próxima pergunta |
| O servidor MCP da plataforma, como Claude ou Cursor o lista | A próxima reinicialização da API e do worker |
| `{{platform_name}}` nas instruções de um agente, e o console web como `{{channel}}` o referencia | A próxima execução |

Duas constantes para um nome de produto podem divergir, portanto `backend/tests/test_deployment_settings.py` as fixa iguais. Ele lê o `constants.ts` do frontend e o compara ao padrão de classe de `Settings.PROJECT_NAME` — o mesmo acordo que `TestFrontendToolCatalog` faz com o catálogo de ferramentas.

### As duas imagens { #the-two-images }

Enviadas por `POST /api/v1/admin/settings/{logo,favicon}` e armazenadas como toda outra imagem nesta plataforma: os bytes vão para o armazenamento de arquivos configurado e a chave vai para uma coluna. **A chave nunca é tomada de um corpo de requisição** — um chamador que pudesse nomeá-la poderia apontar o logo público desta implantação para o que quer que o backend de armazenamento contenha — e o nome de arquivo armazenado é criado a partir do tipo de conteúdo validado em vez do próprio nome do upload, porque esses arquivos são servidos da origem em que as próprias páginas do aplicativo executam e `logo.html` ali é um script.

JPEG, PNG, WebP e GIF, até 2MB, que é a única definição de "uma imagem que esta plataforma aceita".

!!! danger "SVG está deliberadamente ausente"

    É um documento que pode carregar script, e esses arquivos são servidos da origem em que as próprias páginas do aplicativo executam. O formato ICO não oferece nenhuma vantagem que um favicon PNG já não ofereça.

A resposta de marca carrega uma **versão**, não uma URL. O endereço é constante (`GET /api/v1/branding/{logo,favicon}`) e os bytes são servidos `immutable` por um ano, portanto o que um cliente precisa da linha é se uma imagem existe e quando ela mudou por último; o `?v=` construído a partir disso é a única razão pela qual uma substituição algum dia aparece. Uma URL também seria uma que todo cliente teria de reescrever, já que em qualquer implantação real a API não está na mesma origem que as páginas.

## Uma implantação dentro de um ambiente em conformidade { #a-deployment-inside-a-compliant-environment }

`deploy/profiles/hipaa/` é uma configuração opinativa para executar isto onde as salvaguardas técnicas da HIPAA se aplicam — uma sobreposição compose que recusa iniciar sem as configurações que ela não pode padronizar, e um arquivo env anotado — mais `agenticos cmd doctor --profile hipaa`, que verifica uma implantação em execução contra ela e sai com código diferente de zero em qualquer controle não atendido.

É evidência, não uma certificação, e responde apenas ao §164.312: as salvaguardas administrativas e físicas são do operador. Veja [O perfil HIPAA](security.md#the-hipaa-profile-and-what-it-does-not-claim) para a folha e para a linha sobre quem é o associado comercial.

## Cabeçalhos de segurança { #security-headers }

Toda página do console carrega uma Content-Security-Policy e os cabeçalhos usuais de endurecimento, definidos em `frontend/src/lib/csp.ts` e `frontend/src/lib/security-headers.ts`, ambos afirmados por testes. A política é `default-src 'self'` com um `connect-src` referenciando exatamente esta origem, `PUBLIC_API_URL` e `PUBLIC_WS_URL`, `img-src` permitindo `data:` para os glifos de marca e avatares, `frame-src` permitindo `'self'` e `blob:` para prévias de documentos mais a rota de conteúdo de artefato (`{ARTIFACT_ORIGIN or PUBLIC_API_URL}/api/v1/artifact-content/`), `object-src 'none'`, `base-uri 'self'` e `frame-ancestors 'none'`. A rota de conteúdo é nomeada por seu caminho, não sua origem, de modo que um quadro pode carregar uma página publicada e nada mais que a API serve; veja [Como a página é isolada](artifacts.md#how-the-page-is-isolated).

`script-src` não carrega `'unsafe-inline'`. O middleware cria um nonce por requisição, escreve `'nonce-…' 'strict-dynamic'` na diretiva, e o Next carimba esse nonce em seus próprios scripts inline — de modo que um script injetado na página não tem nonce e não executa. `'unsafe-eval'` permanece, porque o runtime de desenvolvimento do Next precisa dele.

A política é carimbada por requisição pelo middleware do frontend, porque as duas URLs públicas são lidas do ambiente do servidor em tempo de execução e um cabeçalho definido na compilação só poderia indicar `localhost`. Os outros cabeçalhos são constantes e são definidos pela configuração do Next. Mude as URLs públicas e a política segue na próxima requisição; nada é recompilado.

Ao lado dela ficam `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin` e uma `Permissions-Policy` que nega câmera e geolocalização e permite o microfone apenas nesta origem, para a fala-para-texto do chat.

!!! warning "Um proxy reverso não deve acrescentar suas próprias cópias destes"

    Nginx, Traefik ou um ALB na frente do aplicativo os passa inalterados em vez de definir os seus. Dois cabeçalhos `Content-Security-Policy` em uma resposta são combinados pelo navegador em sua interseção, de modo que um proxy que acrescenta um segundo — mesmo um mais frouxo — apenas torna a política mais restritiva, transformando-a em algo que bloqueia um painel que ninguém pretendia bloquear; e um segundo `X-Frame-Options` deixa o navegador escolher qualquer valor. O `nginx/nginx.conf` incluído define apenas `Strict-Transport-Security`, que pertence a quem quer que termine TLS; uma configuração existente de proxy que acrescenta os outros deve removê-los.

## Login apenas por provedor { #provider-only-sign-in }

Em **Admin → Implantação → Access & accounts**, desligue **Allow local sign-in** depois de configurar um provedor de identidade. Isso desabilita login por senha, registro local, redefinição de senha e links de login por e-mail tanto na página quanto na API. Sessões existentes permanecem válidas; senhas de diretório são verificadas por LDAP e permanecem um método de provedor separado. A criação de conta SSO ainda obedece à política de cadastro e convite da implantação.

A resposta pública de marca referencia apenas provedores configurados. O console filtra esses nomes por `OAUTH_PROVIDERS`; seu padrão permite `google,oidc,ldap,kerberos`. Um botão Google não configurado nunca é mostrado. Se você definir um filtro explícito de exibição, inclua o provedor que pretende usar antes de desabilitar o login local. O console recusa desabilitar seu último método visível; a API exige pelo menos um provedor configurado.

**Recuperação do operador:** defina `AUTH_PASSWORD_SIGN_IN_FORCE_ENABLED=true` no ambiente da API e reinicie toda réplica da API. O login local funciona novamente, enquanto a política salva permanece inalterada e a página de administração mostra o override. Use uma credencial existente de administrador local ou o fluxo normal de redefinição de senha do console depois de habilitar o override. Repare o provedor, remova o override e reinicie as réplicas. A flag não concede conta, papel nem sessão por si só.

## Verificação em duas etapas para contas locais { #local-two-step-verification }

Vá para **Personal settings → Account & security → Two-step verification** e insira sua senha atual. Escaneie o código QR com um autenticador ou insira a chave de configuração manualmente. Insira o primeiro código de seis dígitos e salve os dez códigos de recuperação em algum lugar seguro. Cada código de recuperação funciona uma vez.

Use **Download .txt** para salvá-los como um arquivo de texto simples, ou **Copy all codes** para colocá-los em sua área de transferência. Ambas as ações acontecem localmente em seu navegador sem outra requisição de API. Mantenha o arquivo ou os códigos copiados em algum lugar seguro antes de escolher **Concluído**; eles não podem ser exibidos novamente.

Logins por senha e por link de e-mail ambos exigem a segunda etapa após o cadastro. Para desabilitá-la, forneça sua senha atual e um código de autenticador ou de recuperação. Mudar ou redefinir sua senha preserva o autenticador. Habilitá-la ou desabilitá-la desconecta seus outros dispositivos e invalida códigos de pareamento já emitidos.

Cada conta tem orçamentos duráveis separados de 100 tentativas fracassadas de autenticador e 100 tentativas fracassadas de código de recuperação. Alcançar um orçamento bloqueia aquele método antes que outro código seja verificado. Um novo link de login, uma nova janela de tempo, outro endereço IP ou substituir o autenticador não o redefine. Uma verificação bem-sucedida com o outro método desbloqueado redefine ambos os orçamentos. Senhas incorretas não gastam tentativas de segundo fator.

Se ambos os métodos estiverem bloqueados, um operador da implantação deve verificar o proprietário por um processo apropriado de recuperação e depois executar `uv run agenticos cmd mfa-unlock --user ACCOUNT_UUID --reason "Owner identity verified"` a partir do diretório backend. O motivo da recuperação não deve conter credenciais. O comando registra a recuperação na trilha de auditoria e redefine apenas contadores; ele não remove o autenticador, não substitui códigos de recuperação nem relaxa uma política MFA.

Uma conta com um autenticador local também pode entrar por OIDC genérico quando a implantação verifica um contexto aceito de autenticação MFA. Outros logins por provedor direcionam aquela conta ao login local. Mantenha um código de recuperação para poder entrar se perder o autenticador.

Administradores da implantação podem exigir verificação em duas etapas em **Admin → Implantação → Access & accounts**. Proprietários e administradores da organização podem exigi-la em **Organização → Security**. Entre com um segundo fator verificado antes de mudar qualquer política. A política da implantação se aplica em todo lugar. Uma política de organização restringe apenas aquela organização.

Administração de sessão pessoal e compartilhamento usam a organização que detém o recurso, mesmo quando outra organização está selecionada. Recusar seu próprio convite permanece disponível sob uma política MFA apenas da organização; uma exigência MFA de toda a implantação ainda se aplica. Uma autoexportação contendo qualquer conteúdo protegido de organização exige uma sessão verificada e é recusada como um todo sem ela. Uma exportação contendo apenas metadados de conta, vínculos simples ou conteúdo de organizações sem a exigência permanece disponível.

Uma sessão existente sem MFA verificado ainda pode ter acesso à configuração do autenticador. O acesso retoma após cadastrar um autenticador ou entrar com MFA verificado. Com OIDC, o AgenticOS usa o contexto aceito no token ID. Chaves de API e identidades de serviço existentes mantêm sua autorização existente. Links públicos intencionalmente anônimos permanecem públicos.

A lista de usuários da implantação e a lista de membros da organização para administradores mostram se um autenticador local está habilitado e se MFA OIDC já foi verificado antes. O distintivo OIDC registra a verificação mais recente. Verificações de acesso usam a sessão atual.

A conversa de configuração do administrador e o início de um membro não pedem um autenticador; a lista **Concluir configuração** do painel oferece **Require two-step verification** em vez disso. As etapas de configuração da implantação e da organização mantêm suas etapas de política: administradores da instalação podem definir a política da instalação na etapa de acesso, e administradores da organização, a política da organização na etapa de configurações do workspace. Cada administrador pode cadastrar seu autenticador ali antes de aplicar a política.

## Quem pode se registrar { #who-may-register }

`signup_mode`, aplicado em `app/services/signup_policy.py` — o único lugar, e ele controla **todo** caminho que cria uma conta: o formulário de registro e um login por um provedor de identidade. Nada em um callback OAuth ou OIDC parece um registro, e uma implantação com login único e um formulário de cadastro fechado não estaria fechada se aquele ramo não fosse controlado, portanto `get_or_create_oauth_user` pergunta à mesma política antes de criar a conta. Um login SSO recusado volta para a página de login carregando a própria frase da política, que é a mesma que o formulário de registro mostra.

| Modo | Efeito |
|---|---|
| `open` | Qualquer pessoa pode se registrar. O padrão, e o que toda implantação antes deste recurso era. |
| `invite_only` | Apenas um endereço que alguma organização realmente convidou. |
| `closed` | Ninguém se registra, por qualquer rota — um convite não o substitui. |

A conversa de configuração do administrador do aplicativo muda `open` para `invite_only` quando seu último turno abre enquanto a etapa da implantação ainda está inacabada, de modo que uma implantação configurada assim não aceita estranhos por padrão. **Decide who can join** na lista **Concluir configuração** do painel leva a **Admin → Implantação → Access & accounts**, onde o modo é mudado de volta. Uma implantação cujo administrador concluiu a etapa da implantação antes mantém seu modo.

Sob `closed`, a página de cadastro diz a alguém que detém um convite para entrar, já que apenas uma conta que já existe pode aceitar, e o diálogo de convite avisa o administrador que alguém sem conta não pode entrar até o cadastro ser aberto a pessoas convidadas.

Nos três, um `allowed_email_domains` não vazio estreita quem pode se registrar. **Um convite substitui essa lista** — alguém que detém `members:invite` indicou o endereço de propósito, e uma lista de domínios é política da implantação para estranhos em vez de um veto sobre um ato deliberado. `closed` não é substituído por nada, porque "fechado" que deixa alguns registros passarem não é fechado.

Um **mapeamento de grupo de diretório conta como um convite.** Um primeiro login pelo diretório (LDAP ou Kerberos), ou por OIDC com uma reivindicação de grupos, cujos grupos correspondem ao mapeamento de alguma organização é admitido por `invite_only` e pela lista de domínios: quem escreveu o mapeamento detinha `members:manage` e `roles:manage` e decidiu que todos naquele grupo pertencem. `closed` ainda o recusa. Veja [Mapeamentos de grupo de diretório](directory.md#directory-group-mappings).

Se a implantação [exige endereços confirmados](#confirmed-email-addresses), o registro mantém o ID do convite, nunca seu token bearer, até a confirmação do endereço. A confirmação verifica novamente o convite e a regra atual da implantação; a aceitação ainda verifica o papel atual, expiração, revogação e limite de uso. O ID não concede vínculo por si só. Registros existentes não têm contexto de convite reconstruído após atualizar.

**`closed` significa fechado, e não há caminho em que um administrador crie uma conta.** Deliberadamente: uma conta precisa de uma senha que seu proprietário escolheu, portanto acrescentar alguém significa abrir o registro *para essa pessoa* — que é para o que `invite_only` serve. Um modo que deixasse um administrador criar contas seria um terceiro caminho criando uma, e os dois que já existem são toda a razão pela qual `signup_policy` é um módulo em vez de uma verificação dentro de `register`. Portanto, uma implantação que precisa admitir mais uma pessoa muda para `invite_only` e a convida.

Mais três coisas sobre isso que são fáceis de errar, e foram:

**O primeiro usuário é sempre admitido.** Uma instalação nova não tem contas. A primeira conta confirmada se torna o administrador da implantação (`is_app_admin`), seja criada com senha ou OAuth. Um bloqueio de transação dá essa exceção a apenas um cadastro concorrente. Um cadastro posterior deve satisfazer a política configurada; se o primeiro cadastro sofrer reversão, outro pode reivindicar autoridade de inicialização.

**`invite_only` existe porque fechar o registro quebraria convites caso contrário.** `InvitationService.accept` exige um usuário existente conectado, portanto uma pessoa convidada precisa se registrar primeiro. A política pergunta a `invitation_repo.first_pending_admitting`, que é entre tenants por construção — o registro acontece antes que uma organização seja escolhida. O que mantém isso seguro é para onde a resposta vai: a política a transforma em uma recusa booleana, de modo que um estranho sondando o formulário de cadastro aprende que alguém convidou o endereço e nunca qual organização fez isso.

**Como um convite é reconhecido depende de o registro carregar seu token**, e as duas respostas cobrem formas diferentes:

| Chega com | Reconhecido por | Quais formas ele admite |
|---|---|---|
| Um token (resolvido do convite preparado, nunca no corpo do cadastro) | `invitation_admission.admits` | Qualquer convite ao vivo que admite o endereço — incluindo um link que não restringe **nenhum** endereço, que é a forma que nada mais pode ver |
| Nenhum token | `invitation_repo.first_pending_admitting` | Um convite por e-mail para aquele endereço, ou um link com escopo para seu domínio |

O token é a única prova disponível para um link compartilhável sem endereço nem domínio nele. Uma consulta sobre o endereço enviado não pode reconhecer um, portanto honrá-lo *sem* prova de posse transformaria um único link aberto em qualquer lugar da implantação em registro aberto para toda a internet. Deter o token é essa prova.

Um token que não referencia nada ao vivo cai para a pergunta do endereço em vez de recusar: um link velho em um favorito não deve transformar um registro que, caso contrário, seria permitido em um erro sobre algo que a pessoa não pode corrigir.

**Registrar-se com um token não aceita o convite.** Ele admite a conta e nada mais; entrar na organização ainda é `InvitationService.accept`, que o console chama por conta própria assim que a nova conta tem uma sessão. Um token em um corpo de cadastro não autenticado que também concedesse vínculo seria uma concessão de vínculo em uma rota pública.

O console nunca carrega o token pela viagem de ida e volta do login. Um convidado sem conta abre `/invitations/<token>`; `AuthGuard` troca o token no lado do servidor por um identificador opaco que mantém em um cookie `httpOnly` que o navegador não pode ler e depois o envia para `/login?returnTo=/invitations/pending?flow=…` — um destino sem credencial nele, de modo que o token não está no `returnTo`, no histórico do navegador nem no armazenamento de sessão.

A página de login oferece registro com o mesmo endereço de retorno preparado. Ambos os formulários mostram “Join *organization*” usando a organização, o papel e o endereço convidado da prévia. O formulário de registro pré-preenche o endereço convidado.

Se a troca falhar — o servidor inacessível, um limite de taxa — a proteção permanece no link do convite e oferece tentar novamente em vez de sair sem nada preparado, porque o link é a única credencial que o convidado detém. Um link que o servidor recusa — expirado, retirado ou já usado — não recebe nova tentativa, já que nenhuma poderia ter sucesso: a página diz que o link não pode mais ser usado, pede um novo e oferece login para alguém que já entrou.

Um visitante que já está conectado tem o link preparado da mesma maneira e vê "Join *organization*" com o papel que ele concede. Nada o faz entrar até ele confirmar.

O `flow` é um id aleatório que a troca cria por preparação, e o cookie é nomeado por ele. Não é uma credencial: sem o cookie, ele não referencia nada. Ele está ali porque um nome fixo de cookie é um slot — dois links de convite abertos lado a lado enquanto desconectado sobrescreviam um ao outro, e ambas as abas pendentes então resgatavam o segundo. Cada aba agora resgata exatamente o cookie que seu próprio fluxo referencia.

"Create an account" carrega esse destino sem credencial adiante, e o proxy de registro encaminha o identificador preparado do fluxo nomeado como um cabeçalho, de modo que a admissão ao cadastro ainda tem o token de que precisa sem o token estar em uma URL ou no corpo.

Após login ou cadastro, a página pendente resgata o identificador e aceita de imediato, sem uma segunda confirmação, e depois abre a configuração na organização em que entrou — a mesma forma que a troca de código OAuth, um substituto opaco de uso único e expirável para uma credencial, de modo que a credencial nunca vai em uma URL.

O backend gasta o identificador apenas quando a aceitação tem sucesso, e o console limpa o cookie então. Em uma recusa, ele o limpa apenas onde nada que o identificador referencia pode ser aceito a partir deste navegador: um convite morto (400), um identificador que o servidor não detém mais (404) ou um vínculo que a pessoa já tem (409). Uma conta errada (403), uma organização cheia (402), um limite de taxa (429), uma falha do servidor ou um backend inacessível o deixa, de modo que outra conta pode entrar, um assento pode liberar ou uma nova tentativa pode concluir o mesmo fluxo.

Um identificador preparado vive no Redis por 30 minutos, renovado cada vez que é lido: a prévia, a admissão de um registro, um login por provedor e a aceitação. As páginas de login e cadastro o leem a cada dez minutos enquanto estão abertas, de modo que um registro lento ou uma redefinição de senha não o perde, e o tempo de vida de 24 horas do cookie limita as renovações. Um identificador que expirou pede ao convidado para abrir o link do convite novamente.

Toda recusa de uma aceitação carrega um `code`, porque cada uma tem um caminho diferente adiante:

| Status | `code` | Caminho adiante |
|---|---|---|
| 400 | `INVITATION_EXPIRED`, `INVITATION_REVOKED` (retirado ou recusado), `INVITATION_ALREADY_USED`, `INVITATION_USED_UP` | Peça a quem convidou você um novo link |
| 409 | `INVITATION_ALREADY_MEMBER`, com `organization_id` e `organization_name` | Abra aquela organização; também respondido para um convite gasto reaberto após entrar |
| 403 | `INVITATION_WRONG_ACCOUNT`, com apenas um `invited_email` mascarado (`j***@acme.com`) ou o `email_domain` do link | Saia e continue como a conta convidada |
| 402 | nenhum; `seats_limit` e `current` nos detalhes | Aguarde um administrador liberar ou acrescentar um assento |

A conta errada é um 403, não um 401: a sessão é válida, e um 401 é lido pelo console como uma sessão expirada e desconecta a pessoa.

**Forgot password** mantém a página da qual foi aberto, como um convite pendente, pelo e-mail de redefinição e pelo formulário de redefinição, e entrar depois retorna ali. O e-mail do convite declara o papel e quando o convite expira.

**Um link com um `max_uses` limita contas, não apenas entradas.**

`used_count` conta aceitações, e aceitação precisa de uma sessão — portanto um teto lido apenas dele não limitava nada que um registro fazia. Um link de um uso postado em um canal admitia tantas contas quantas alguém quisesse criar, na implantação que acabara de fechar o cadastro.

Portanto um uso é **reservado** para o endereço que se registra primeiro: `reserved_emails` na linha, e `used_count + reserved_emails` é o que "esgotado" significa. A reserva é um único `UPDATE` condicional, porque dois registros disputando o último uso leriam a mesma contagem caso contrário.

Aceitar move o endereço para fora da lista conforme incrementa a contagem, o que o conserva — alguém que se registrou por um link de um uso ainda pode entrar.

Uma reserva que ninguém aceita permanece consumida (`max_uses` é quantas pessoas um link admite, e uma conta criada com ele foi admitida) e morre com o convite.

**Entrar com um provedor também carrega o convite, como seu identificador.** O login do provedor começa na mesma origem, em `/api/oauth/<provider>/login`, de modo que o identificador `httpOnly` preparado pode ser anexado ao salto entre origens que o navegador então faz — `/oauth/google/login?invitation_handle=…`, que o backend espreita no token que detém na sessão durante a viagem de ida e volta. O token nunca está naquela URL. Sem isso, `invite_only` recusava o botão Google exatamente para os links que precisam de um token — um que não restringe nem endereço nem domínio — enquanto o formulário de senha ao lado dele aceitava a mesma pessoa.

**Entrar com um provedor também é um registro.** `get_or_create_oauth_user` é o segundo caminho que cria uma conta, e nada em um callback do Google parece um cadastro — portanto uma implantação com `closed` e um botão Google estava totalmente aberta até ambos serem controlados. Alguém que *já* tem uma conta não é controlado novamente: fechar o registro fecha o registro, e bloquear um membro para fora de uma implantação à qual ele pertence não é o que a configuração diz.

O formulário de cadastro lê a política do endpoint público de marca e diz a regra **antes** que alguém digite. Um formulário que aceita um endereço e depois relata "that email domain cannot register" é um formulário que mente; o visitante não tem como saber que a regra existe e lê a recusa como o produto estando quebrado. É também por isso que os domínios permitidos são publicados: eles não são um segredo, e a implantação está no próprio host da empresa.

## Endereços de e-mail confirmados { #confirmed-email-addresses }

Uma conta feita com uma senha tem um endereço que alguém digitou. O endereço é **confirmado** (`users.email_verified_at`) quando quem o detém o mostra: um link de login, uma redefinição de senha concluída, uma mudança de endereço concluída, uma conta que um provedor ou o diretório criou, o operador respondendo pela conta que `bootstrap` fez, ou um administrador.

**Por padrão, a confirmação não é exigida.** Uma conta funciona desde seu primeiro login e entra na organização padrão de imediato. Três coisas ainda aguardam um endereço confirmado, porque nenhuma delas é a pessoa usando a implantação:

- **Um provedor ou o diretório não se anexa a uma conta de senha não confirmada.** Entrar com Google, OIDC ou o diretório sob aquele endereço é recusado, e um link de login é enviado por e-mail ao endereço. Abri-lo confirma o endereço; o próximo login por provedor vincula. Sem isso, alguém que registrou o endereço de outra pessoa com uma senha compartilharia a conta com ela após seu primeiro login por provedor.
- **Um link de convite limitado a um domínio precisa de um endereço confirmado.** É a confiança de outra organização no domínio. Um convite por nome não precisa de um.
- **A primeira confirmação encerra o que veio antes dela,** a menos que venha de um navegador que já detém uma sessão da conta conectada com sua senha. Veja [o que uma conta configurou antes de seu endereço ser confirmado](#what-an-account-set-up-before-its-address-was-confirmed).

**Um administrador pode exigi-la:** *Require confirmed email addresses* nas configurações da implantação (`email_confirmation_required`). Com ela ligada, uma conta cujo endereço não está confirmado não pode usar a implantação:

- um login por senha é recusado com `403 EMAIL_CONFIRMATION_REQUIRED`, e um link de login é enviado por e-mail ao endereço; abri-lo confirma o endereço e entra;
- uma atualização, um token de acesso, um socket e uma chave de API que a conta emitiu são recusados da mesma maneira, de modo que uma conta já conectada quando a exigência é ligada para em sua próxima requisição;
- um registro envia o link por e-mail de imediato, e a conta entra na organização padrão quando o endereço é confirmado.

A exigência governa como a conta entra e chama a API. O que ela configurou antes de a exigência ser ligada — rotinas, gatilhos, vigias, contas de chat vinculadas — continua executando como ela. Para parar esses também, um administrador suspende a conta em *Administration → Users*, ou a pessoa confirma o endereço longe de sua senha, o que os pausa (abaixo).

Administradores do aplicativo nunca são submetidos à exigência, de modo que ela não pode bloquear as pessoas que a gerenciam para fora do console. Antes de habilitar a exigência, mantenha o login local habilitado e configure o relay SMTP da implantação. O relay deve aceitar uma mensagem de teste para o administrador atuante antes que a mudança seja salva. Novos links de confirmação são enviados pelo worker em segundo plano, portanto mantenha sua configuração de e-mail em sincronia com a API. A configuração só é lida para uma conta não confirmada.

**Um administrador pode confirmar um endereço manualmente.** Em *Administration → Users*, uma conta não confirmada exibe um distintivo, e sua gaveta tem *Mark address confirmed* (`PUT /admin/users/{id}/email-confirmation`, `{"confirmed": true}`). Isso é o administrador respondendo pelo endereço: nada que a conta tem termina, e ela entra na organização padrão se estava esperando por isso. *Mark address unconfirmed* o limpa novamente, e o próximo link de login da pessoa é uma primeira confirmação, com tudo o que isso faz. Ambos são auditados (`admin.user.email_confirmation`) e todo administrador é informado.

### O que uma conta configurou antes de seu endereço ser confirmado { #what-an-account-set-up-before-its-address-was-confirmed }

Até um endereço ser confirmado, qualquer pessoa poderia tê-lo registrado e definido a senha. Quando a primeira confirmação vem de alguém que não detém aquela senha, a implantação trata o que veio antes como possivelmente de outra pessoa:

- a senha anterior é limpa (a pessoa define uma nova na página de redefinição), toda sessão termina, e chaves de API, aplicativos conectados, contas de chat vinculadas e fontes de eventos que a conta detém são revogadas ou paradas;
- tudo que executa por conta própria como a conta é **pausado**: rotinas e agendamentos que ela criou, gatilhos de fluxo de trabalho e tabela que executam como ela, vigias e suas próprias conexões MCP;
- o endereço é informado.

Uma conta trazida de uma versão anterior com tanto uma senha quanto uma identidade de provedor ou diretório começa não confirmada, porque um provedor costumava se anexar a qualquer conta de senha com o mesmo endereço. Seu próximo login por provedor ou diretório é sua primeira confirmação, com tudo acima, de modo que suas chaves de API precisam ser emitidas novamente.

A pausa cobre a conta inteira, em toda organização, incluindo uma que a pessoa já deixou. Nada informa os administradores daquela organização; eles veem a rotina ou o gatilho como pausado em sua própria página e podem ligá-lo novamente ali.

Nada é excluído. Depois de entrar, a pessoa encontra *Set up before you confirmed this address* em suas configurações de conta (`GET /users/me/pre-confirmation`). Ele lista o que foi configurado antes da confirmação e aquilo a que ela ainda pode ter acesso:

| Listado | Pode ser |
|---|---|
| Rotinas e agendamentos | Ligados novamente ou excluídos |
| Gatilhos de fluxo de trabalho e tabela | Ligados novamente |
| Vigias | Ligadas novamente ou excluídas |
| Suas próprias conexões MCP | Ligadas novamente ou excluídas |
| Agentes | Excluídos ou mantidos |
| Organizações que ela criou e conexões MCP de organização que ela acrescentou | Mostradas, para a pessoa saber que existem |

Cada ação passa pelo mesmo serviço, com a mesma verificação de acesso, como faz na própria página do item. Uma rotina ainda quer suas fontes revisadas antes de executar novamente, e uma vigia, um agente para executá-la. Algo em uma organização que a pessoa deixou, ou que ela não pode mais ver, não é listado. *Done* fecha a revisão; qualquer coisa ainda pausada permanece pausada.

Uma confirmação do navegador que detém a senha, de um administrador ou do operador não retém nada: é a mesma pessoa, ou alguém respondendo por ela.

## Onde uma nova conta começa { #where-a-new-account-starts }

Duas configurações ao lado do modo de cadastro decidem isso, ambas em **New accounts** em `/admin/settings`, e ambas se aplicam a contas criadas depois — uma organização pessoal existente permanece (#2156).

| Configuração | Padrão | Efeito |
|---|---|---|
| `personal_organizations` | ligada | Cada nova conta recebe uma organização própria, com ela mesma como Owner (proprietária). |
| `default_organization_id` | nenhuma | Cada nova conta entra nesta organização, como `default_organization_role`. |
| `default_organization_role` | `member` | Qualquer papel exceto `owner`; uma configuração que fizesse todo recém-chegado proprietário entregaria a todos eles as chaves da empresa. |

Uma implantação aberta a pessoas independentes mantém os padrões. Uma implantação para uma empresa desliga organizações pessoais e referencia a organização da empresa, de modo que um colega começa onde os agentes e o conhecimento da empresa estão, e ninguém executa agentes sob um orçamento, política de aprovação e trilha de auditoria próprios ao lado dos da empresa. Uma organização pessoal não pode ser a padrão, e excluir a organização padrão limpa a configuração.

**Um convite para a organização padrão vence.** Um convite referencia seu próprio papel, e aceitar um para uma organização à qual a pessoa já pertence é recusado — portanto um recém-chegado se registrando com um convite para a organização padrão, ou com um pendente para seu endereço, não entra nela no cadastro. Ele entra quando aceita, com o papel do convite.

**Apenas a própria regra da implantação faz alguém entrar nela.** Uma conta admitida pelo próprio modo de cadastro — uma implantação aberta, um endereço em um domínio permitido — entra na organização padrão. Uma admitida apenas pelo convite ou mapeamento de diretório de outra organização não entra: os gerentes daquela organização responderam pela pessoa para sua própria organização, e entrar na padrão os deixaria acrescentar pessoas a uma organização que eles não podem gerenciar.

**Se a implantação exige endereços confirmados, apenas quando o endereço é confirmado.** Por padrão, uma conta feita com uma senha entra no registro. Com [a exigência](#confirmed-email-addresses) ligada, ela entra quando abre o link de login enviado por e-mail a ela no registro, ou confirma seu endereço de outra maneira: um link de login posterior, uma redefinição de senha, uma mudança de endereço ou um administrador. A regra da implantação é lida novamente então, de modo que uma conta que a regra não admite mais não entra. Uma conta que esperou e entra depois que a exigência é desligada entra então. Uma conta criada por um provedor de login ou pelo diretório entra de imediato, porque o provedor já confirmou o endereço.

**A organização padrão também é onde uma sessão entra.** Uma requisição com um token de sessão e sem `X-Organization-Id` age na organização padrão quando a pessoa pertence a ela, depois em sua pessoal, depois em sua única. Uma pessoa com uma escolha e sem cabeçalho recebe um `400` informando o cabeçalho em vez de um palpite — veja [o cabeçalho de organização](api.md#the-organization-header). O console seleciona a mesma organização quando nada mais está selecionado, e aceitar um convite muda o console para a organização em que entrou.

## Encontrar um tenant entre todos eles { #finding-one-tenant-among-all-of-them }

`GET /admin/organizations` é a única superfície que responde *quais tenants existem*, e é apenas para administrador do aplicativo pela razão pela qual é útil: é entre tenants por construção. Ela responde uma página de organizações com as contagens de membros e agentes de cada uma e seu proprietário mais antigo — a quem perguntar sobre ela. Todo campo de proprietário é nulo junto, para uma organização cujo último proprietário saiu, que é um estado que apenas o administrador da implantação pode corrigir e, portanto, um que precisa ser mostrado a ele.

| Parâmetro | |
|---|---|
| `search` | Nome, slug ou o endereço do proprietário. O termo é texto, não um padrão — `100%` encontra o tenant chamado assim em vez de todos eles |
| `sort_by` | `name`, `slug`, `members`, `agents`, `created_at`. Qualquer outra coisa é um 422 |
| `sort_dir` | `asc` / `desc`, com padrão mais novo primeiro |
| `kind` | `personal`, `team` ou `all`. Toda conta recebe uma organização pessoal no cadastro, a menos que a implantação tenha desligado isso, portanto na maioria das implantações elas são a maior parte da lista |
| `skip`, `limit` | Uma página do servidor, até 100 |

**Tudo isso acontece em SQL, antes de `OFFSET`/`LIMIT`**, e `total` conta o que foi restringido em vez da implantação. Essa é a diferença entre uma ordenação e a aparência de uma: uma página ordenada depois que chega reivindica uma ordem de coleção inteira que cinquenta linhas não podem entregar, que é por que a lista de tenants do administrador não carregava controle algum enquanto a rota não respondia nenhum (#921). A ordem desempata no id, de modo que paginar uma coluna onde linhas compartilham um valor lista cada uma delas uma vez.

Uma coluna fora do conjunto é recusada pelo nome em vez de correspondida contra nada, pelas duas razões pelas quais `GET /runs` recusa uma: uma página vazia é lida como *esta implantação não tem tenants*, e um `ORDER BY` montado a partir de uma string de consulta é uma superfície de injeção.

## Um administrador do aplicativo não pode bloquear a implantação para fora pelo console { #an-app-admin-cannot-lock-the-deployment-out-through-the-console }

!!! warning "O bloqueio autoinfligido que isso impede"

    Na instalação de administrador único que `make platform-bootstrap` produz, um clique perdido em sua própria linha encerrava a administração até alguém ter acesso a um terminal. A recuperação é `agenticos cmd create-app-admin <email>` a partir de um shell — o e-mail é um argumento obrigatório.

Em sua própria linha em `/admin/users`, a gaveta oculta Suspend e Impersonate. A API recusa ambas as ações e explica por que você não pode excluir sua própria conta.

Para outra conta, abra **Account actions** e escolha **Grant deployment admin access** ou **Revoke deployment admin access**. Verifique o endereço de e-mail. Confirme toda mudança com sua própria senha e, se cadastrado, um código de autenticador ou de recuperação não usado. A mudança encerra as sessões da outra conta e registra um evento de auditoria. Você não pode mudar seu próprio acesso nem promover uma conta suspensa.

Um administrador precisa de uma sessão pessoal e login local por senha. Se a implantação exige MFA, um login por provedor sozinho não pode confirmar a mudança. Se prova local nova está indisponível, execute `agenticos cmd create-app-admin EMAIL` no servidor, acrescentando `--revoke` para remover acesso. Verifique primeiro que outro administrador ativo pode entrar. O console bloqueia o conjunto de administradores e verifica o chamador novamente antes de mudá-lo.

Esse argumento é sobre o *conjunto*, e por um tempo o código era sobre uma linha.

Se dois administradores se excluíssem simultaneamente, nenhum dos dois estaria excluindo a si mesmo. Eles bloquearam linhas de destino diferentes, nunca disputaram, e ambos confirmaram — zero administradores do aplicativo, recuperável apenas escrevendo no banco de dados (#1208).

Portanto, uma exclusão de administrador toma `SELECT ... FOR UPDATE` sobre o conjunto de administradores do aplicativo, ordenado por
 id, antes de decidir. A segunda requisição aguarda, relê o conjunto quando a primeira confirmou e é recusada por esvaziá-lo.

Ordenado, porque duas requisições tomando as mesmas linhas em ordens diferentes é um deadlock em vez de uma fila. E tomado em toda exclusão de administrador em vez de apenas na de um administrador: excluir um usuário é uma ação de administrador, não um caminho quente, e uma ordem total vale mais que a contenção que custa.

## Agir como outra conta { #acting-as-another-account }

**Impersonate** em `/admin/users` começa a agir como aquela pessoa a partir de seu próprio navegador. Nada é copiado para lugar algum: o console troca o cookie de acesso da sessão por um que referencia o destino, toda página renderiza como ela a veria, e um banner no topo diz de quem é esta conta e quem está realmente agindo, com o único botão que a encerra.

Uma personificação é uma **sessão**, não uma credencial simples. O token referencia uma linha em `sessions` com `impersonator_user_id` definido, e a API a recusa no momento em que aquela linha é encerrada ou expirou, ou o administrador por trás dela não é mais um administrador ativo do aplicativo — portanto ela para quando você pressiona **End impersonation**, quando a pessoa sai de todo lugar ou muda sua senha, quando a hora acaba, ou quando o administrador é suspenso, rebaixado ou excluído, o que vier primeiro. Ela não pode ser atualizada: a janela é a do próprio token de acesso, e a hora é o teto em vez de um arrendamento renovável.

!!! note "Uma conversa de chat aberta termina com ela"

    Uma conversa de chat executa sobre um WebSocket que autentica uma vez, no handshake. Agora ela reexecuta essa verificação em toda mensagem, de modo que encerrar uma personificação — ou suspender a conta — fecha um chat aberto também, em vez de apenas recusar a próxima requisição HTTP enquanto o socket continua respondendo.

!!! note "A lista de dispositivos da própria pessoa não a mostra"

    Uma personificação é uma linha sob seu id que um administrador detém, não um dispositivo do qual ela entrou — portanto não está em sua lista de dispositivos, não está na contagem de sessões abertas da gaveta e não é seu "last seen". Se ela é informada é a configuração abaixo, e uma linha naquela lista decidiria isso por ela.

**Se a pessoa é informada é uma política, definida nesta linha.** `notify_impersonated_users` está desligada por padrão; ligada, a pessoa recebe e-mail uma vez quando a personificação começa, referenciando o administrador. A trilha de auditoria registra a personificação de qualquer maneira — tanto o início quanto o fim, com a sessão à qual pertencem — que é o que [Governança](governance.md#audit) descreve.

## Avisos e fechar a implantação { #notices-and-closing-the-deployment }

**O anúncio** é uma frase com um de três estilos, mostrada como uma faixa no topo do console, acima da navegação e de toda página, para usuários conectados até eles a dispensarem. É o único campo nesta linha que *não* está no endpoint público: um anúncio é um operador falando com as pessoas que usam a implantação — uma janela de atualização, quem chamar — portanto tem sua própria rota, `GET /api/v1/branding/notice`, atrás de uma sessão.

A dispensa é associada à **própria mensagem**, no armazenamento do próprio navegador. Uma flag tornaria o próximo anúncio invisível para todos que dispensaram o último; a data/hora da linha de configurações desdispensaria um aviso sempre que a implantação fosse renomeada. O texto é o que mudou, portanto o texto é a chave. Armazenamento que recusa ser lido ou escrito — um modo de privacidade, uma webview incorporada — significa "nada dispensado" em vez de uma exceção: lançada durante a renderização, ela derrubaria o painel para todo usuário conectado, e o banner ainda fecha enquanto a página está aberta.

**O modo de manutenção mantém a API fechada**, não apenas o console. `app/core/maintenance.py` é um middleware ASGI puro acima das rotas, de modo que uma página que alguém já tem aberta para de funcionar — que é toda a diferença entre um modo de manutenção e um banner. Sua lista de permissão é curta e é testada entrada por entrada:

- `/health*` — uma verificação de prontidão que falha durante uma janela é um orquestrador reiniciando o contêiner em que o operador está trabalhando.
- `/api/v1/branding` — a página fechada precisa poder dizer como esta implantação se chama e por que está fechada.
- `/api/v1/auth/*` — um administrador precisa poder entrar **enquanto** a janela está aberta.
- `/api/v1/admin/*` — e depois ter acesso ao toggle.
- A documentação e o esquema OpenAPI, que não servem dados.

Todo o resto é um 503 com `Retry-After`. Ele não lê sessão alguma — isso significaria verificar um token acima do grafo de dependências — portanto ampliar o caminho para `/api/v1/admin/*` não amplia a autoridade: `CurrentAppAdmin` recusa um não administrador ali exatamente como sempre fez.

**Ele falha aberto.** Uma barreira que não pode ler seu próprio toggle — uma falha do Redis, uma migração que não executou — deixa o tráfego passar, porque a alternativa transforma uma falha momentânea de infraestrutura em uma interrupção total que ninguém agendou.

O veredito é armazenado em cache no Redis que todo worker já compartilha: escrito **após a confirmação**, de modo que o toggle é imediato e o cache nunca pode anunciar um estado que o banco de dados reverteu — publicado ansiosamente, uma requisição que depois falhou deixava uma janela desabilitada reabrindo a implantação por até o TTL. Ele também carrega um TTL de 30 segundos, de modo que uma escrita que nunca chegou ao Redis se cura em vez de deixar a implantação aberta durante uma janela que alguém agendou.

**E uma página já aberta fica sabendo.** O contexto de marca é resolvido uma vez pelo layout raiz do servidor e nunca muda durante a vida de uma página, de modo que uma janela aberta depois deixava toda aba aberta em um painel cujas requisições tinham começado a responder 503, sem nada na tela dizendo por quê — e fechar uma deixava uma aba na tela de manutenção até alguém recarregar. `GET /api/v1/branding/notice` carrega o veredito de manutenção ao lado do anúncio e é consultado uma vez por minuto, que é uma requisição para ambas as respostas em vez de duas que podem discordar sobre uma linha.

No console, o administrador vê uma faixa em vez da página fechada. Ele é a única pessoa que pode encerrar a janela, e um modo de manutenção que também oculta o toggle é uma interrupção.

## Quanto uma conta pode ocupar { #how-much-one-account-may-take-up }

Em **Implantação → File limits** (`/admin/settings?section=files`), defina o limite comum de arquivo de 1 a 100 MiB. Os totais de projeto, chat e base de conhecimento têm padrão cada um de `3072` MiB (3 GiB). Um chat segue a configuração do projeto até você desvinculá-lo. Cada recurso tem seu próprio contador. Insira `0` para remover um total ou limpe o campo para restaurar seu padrão. O modo de arquivos também tem um limite codificado de banco de dados de 160 MiB por padrão. Espaço em disco, limites de provedor e arquivos criados por comandos ainda dependem do host.

Dois tetos, ambos na mesma linha e ambos **nulos por padrão — e nulo é nenhum limite em vez de "não configurado"**. Uma implantação auto-hospedada para uma empresa não quer nenhum; uma implantação aberta a cadastros quer ambos, porque uma conta pode, caso contrário, criar tenants sem limite.

| Configuração | Conta | Não conta |
|---|---|---|
| Organizações por conta | As organizações que uma conta **detém**, a pessoal incluída | Aquelas para as quais outra pessoa a convidou |
| Agentes por organização | Agentes que a organização detém | Agentes arquivados |

**Toda transição para o estado contado é verificada, não apenas uma criação.** Um teto aplicado apenas a novas linhas é um que é contornado lateralmente: uma organização em seu limite de agentes arquiva um, cria um substituto e restaura o que arquivou, e uma conta em seu limite de organizações recebe a de outra pessoa por `transfer_ownership`. Portanto `unarchive` e `transfer_ownership` fazem a mesma pergunta que `create` faz.

**E a contagem é tomada sob um bloqueio.** Ler `count(...) >= limit` e depois escrever são duas declarações, de modo que duas requisições ambas passam na contagem e ambas inserem — o teto excedido deterministicamente, clicando duas vezes. Nenhuma restrição pode expressar "no máximo N linhas assim", portanto `app/db/locks.py` toma um bloqueio consultivo com escopo de transação no *assunto* do teto: duas requisições sobre uma conta entram em fila, requisições sobre contas diferentes nunca se encontram, e o bloqueio é liberado pela confirmação ou pela reversão. Apenas onde um limite está definido, de modo que uma implantação sem teto não paga nada.

Ambas as exclusões são o ponto do desenho em vez de detalhes dele. Ser convidado para dez organizações é decisão de outra pessoa, e um teto que uma pessoa não pode controlar é um teto que a bloqueia de criar a sua própria. E arquivar é como um agente é aposentado — um teto que um agente aposentado continuasse ocupando tornaria a única maneira de voltar abaixo dele uma exclusão, que leva o histórico de versões e a atribuição de execuções com ela.

A recusa informa o teto e a contagem contra a qual foi medida (`{"limit": 5, "held": 5}`), de modo que "por que não posso" é respondido pela resposta em vez da memória de um administrador. Ela é levantada no serviço que cria a coisa, não na rota, porque a rota não é a única maneira de entrar.

O console não aguarda essa recusa. `GET /agents/ceiling`, aberto a um chamador com `agents:edit`, responde com o limite (`limit`, nulo onde nenhum está definido) e se uma criação o atingiria (`at_limit`), e no limite a página Agents desabilita **Novo agente** e instalações de modelo e diz por quê, antes que alguém preencha um formulário.

Se outra criação preencher o limite durante uma criação guiada de agente, o percurso termina em vez de congelar a página em torno de um botão desabilitado. Uma criação bem-sucedida daquele percurso é registrada antes da atualização do teto, de modo que tomar o último slot não interrompe suas etapas restantes do Builder.

A própria contagem (`held`) vai apenas a um chamador cujo `agents:view` tem acesso a todo agente na organização: ela inclui agentes que um Member (membro) não pode ver, e posta contra sua própria listagem diria quantos estão ocultos dele. **Duplicar** e **Restaurar** ainda são recusados apenas quando tentados. A recusa permanece a garantia: a contagem é uma previsão, lida sem o bloqueio.

Zero é recusado pelo esquema: uma conta que pode não deter organizações é uma conta que não pode ser criada, já que o cadastro dá a cada uma delas uma organização pessoal.

## Como um ditado pode ser enviado { #what-a-dictation-may-be-uploaded-as }

`dictation_compressed_audio`, **desligado por padrão**, decide o formato de todo [ditado](ml-services.md#dictation-in-chat) na implantação — o compositor `/chat`, páginas hospedadas e widgets, em toda organização. Desligado, o servidor aceita um formato: WAV contendo PCM mono de 16 kHz e 16 bits, que todo navegador grava. Seu comprimento é seu tamanho, 32.000 bytes por segundo, de modo que o servidor conta as amostras e o duração máxima de ditado limita exatamente o que uma gravação custa.

Ligado, WebM, Ogg e MP4 também são aceitos, e os uploads têm cerca de um oitavo do tamanho. Seu comprimento é lido do próprio cabeçalho do arquivo, que um arquivo construído manualmente pode subdeclarar: um ditado pode então carregar até cerca de quarenta vezes o duração máxima de ditado dentro do teto de tamanho. Em uma [página pública ou widget](channels.md#what-it-costs-and-what-bounds-it), qualquer pessoa que detém o link pode enviar um, cobrado da conta de provedor da organização e fora de todo orçamento.

Portanto o toggle em `/admin/settings` pergunta primeiro. Ligá-lo abre um diálogo informando esses riscos e habilita seu botão de confirmar apenas quando uma caixa dizendo que eles foram lidos é marcada; desligá-lo não pergunta nada. De qualquer maneira, ele é salvo com o resto do formulário e auditado como qualquer outro campo. Navegadores o seguem na próxima vez que uma página pergunta: o formato em que gravam é o que o servidor anuncia, nunca uma lista mantida no cliente.

## A linha { #the-row }

Uma linha para a instalação inteira, guardada pelo banco de dados em vez de por uma convenção que ninguém pode ver: `singleton` é único e restrito a verdadeiro, de modo que uma segunda identidade é um `IntegrityError` em vez de uma implantação que silenciosamente tem duas e serve a que uma consulta ordenou primeiro. A escrita é um único `INSERT ... ON CONFLICT DO UPDATE`, porque uma leitura-depois-inserção disputa consigo mesma no momento em que dois administradores salvam de duas abas.

**Nada é semeado.** Nenhuma linha significa todo padrão, que é exatamente o estado de uma implantação que ninguém configurou — e importa porque o endpoint público de marca não é autenticado e é acessado em todo carregamento frio de página, de modo que uma leitura que criasse uma linha deixaria um estranho provocar um `INSERT`.

Toda escrita é auditada em `app_admin_audit_logs`, referenciando os **campos** e nunca seus valores: um anúncio e uma lista de domínios são ambos texto do operador, e uma linha de auditoria sobrevive ao corpo da requisição de onde veio.

## Uma recusa desta implantação sempre parece a mesma { #a-refusal-from-this-deployment-always-looks-the-same }

Vale dizer aqui porque fechar uma implantação é o recurso com maior probabilidade de produzir uma que uma pessoa nunca viu. `app/api/exception_handlers.py` coloca **toda** recusa em `{"error": {"code", "message", "details"}}`:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Agent not found",
    "details": { "agent_id": "…" }
  }
}
```

Isso cobre exceções de domínio, validação de esquema e, desde #917, `HTTPException` também, que cobre um 405, um caminho sem correspondência e as vinte e duas rotas que levantam uma diretamente. Duas formas no formato de transmissão (wire format) significam que todo chamador ou trata ambas ou trata mal silenciosamente uma.

Uma requisição de método errado costumava responder **500** em vez de 405, em toda rota. A instrumentação FastAPI do OpenTelemetry deriva um nome de span percorrendo `app.routes`, e seu ramo `Match.PARTIAL` — que é exatamente "o caminho corresponde e o método não" — lê `.path` sem guarda; o FastAPI 0.141 coloca objetos `_IncludedRouter` naquela lista e eles não têm nenhum. `app/core/otel_compat.py` fornece, para aquele ramo, o mesmo fallback que o upstream já usa no ramo que ele guardou. Ainda não corrigido upstream até 0.65b0, e `tests/test_otel_route_details.py` falha quando é corrigido, que é quando o módulo vai embora.

## Jobs em segundo plano { #background-jobs }

**Admin → Sistema → Tarefas em segundo plano** (`/admin/system#jobs`) é a fila como o proprietário da implantação a vê, e apenas um administrador do aplicativo pode abri-la: a fila é da implantação, portanto o próprio proprietário de uma organização é recusado. O cabeçalho conta os jobs em cada estado, informa qualquer tipo que está pausado e por quê, lista os workers vivos e a próxima vez em que cada agendamento dispara. Abaixo dele, os jobs, mais novos primeiro, filtrados por estado e pool, cada um com suas tentativas e o erro em que terminou por último.

Sob as contagens, **Atividade** grafica o que terminou nas últimas 24 horas ou 7 dias, empilhado por como terminou, ao lado da espera mais longa de um job que está devido agora. **By kind** dá o volume de cada tipo, suas mortes, seu tempo de execução na mediana e no percentil 95, e quanto tempo seus jobs esperaram por um worker: uma espera que cresce diz que um pool precisa de mais workers. O painel da implantação carrega o mesmo dia como um cartão.

Três ações, cada uma auditada com quem a tomou:

- **Tentar novamente** dá a um job morto um conjunto novo de tentativas. Uma ingestão morta de documento é recusada: sua cópia de análise foi com ela, portanto tente novamente o documento a partir de sua base de conhecimento, que analisa o arquivo armazenado novamente.
- **Cancelar** retira um job que ninguém começou.
- **Resume** deixa workers reivindicarem um tipo pausado novamente.

Um tipo é pausado pelo disjuntor do worker: seus jobs mataram seu worker `WORKER_BREAKER_DEATHS` vezes seguidas, mais frequentemente um documento que esgota a memória de uma análise. Todo proprietário é informado no aplicativo e por e-mail, e a notificação não pode ser desligada — trabalho daquele tipo se acumula até um deles retomá-lo. Uma pausa referencia a organização cujos jobs a causaram, e o tipo continua executando para todas as outras. Tente novamente os jobs mortos apenas quando a causa estiver corrigida, ou eles morrem da mesma maneira — uma ingestão morta de documento a partir de sua base de conhecimento em vez disso. As configurações estão em [Configuração](configuration.md#background-work).

## Recapitulação { #recap }

- A identidade da implantação é **uma linha**, editada a partir de `/admin/settings`, e uma coluna nula significa *o incorporado* em vez de *vazio*.
- `signup_mode` é aplicado em **um lugar** e controla ambos os caminhos que criam uma conta. Um convite substitui uma lista de domínios; nada substitui `closed`.
- Uma nova conta recebe uma **organização pessoal, a menos que isso esteja desligado**, e entra na **organização padrão** quando uma está definida; uma sessão que não referencia organização também entra ali.
- Um administrador do aplicativo **não pode bloquear a si mesmo para fora** pelo console.
- **Personificação é uma sessão**: iniciada do console sem token na área de transferência, nomeada em um banner, encerrada pelo administrador, pela pessoa saindo de todo lugar, ou pela hora. Se a pessoa é informada é `notify_impersonated_users`, desligado por padrão.
- Ditado é **PCM bruto, a menos que `dictation_compressed_audio` esteja ligado**, que um administrador liga apenas após um diálogo informando o que custa.
- Toda recusa desta implantação parece a mesma, seja qual for a camada que a produziu.
