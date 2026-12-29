---
source_sha: "40b5934ed4c8"
---

# Login por diretório e grupos { #directory-sign-in-and-groups }

Uma empresa que executa Active Directory, OpenLDAP ou FreeIPA já sabe quem
trabalha lá e a quais equipes pertence. Esta página cobre as três maneiras
pelas quais o AgenticOS pode usar esse conhecimento. As pessoas podem entrar com sua conta
de diretório. Um navegador ingressado no domínio pode conectá-las com seu
ticket Kerberos. E
grupos de diretório podem decidir a quais organizações as pessoas entram, com
qual papel,
e em quais grupos estão.

Três peças compõem isso, e elas funcionam independentemente:

| Peça | O que ela faz | Configurada por |
|---|---|---|
| [Grupos](#groups) | Conjuntos nomeados de membros de uma organização com os quais um recurso pode ser compartilhado | Membros com `members:manage`, no console |
| [Mapeamentos de grupo de diretório](#directory-group-mappings) | "Todos neste grupo de diretório entram como este papel, neste grupo" | Membros com `members:manage` e `roles:manage` |
| [Login por diretório](#signing-in-with-a-directory-account) | Login por senha LDAP, e login Kerberos (SPNEGO) | O operador, em `backend/.env` |

Os mapeamentos também se aplicam a pessoas que entram por
[OIDC](configuration.md#single-sign-on-generic-oidc), quando o provedor de
identidade
reporta seus grupos. Se sua empresa já executa Keycloak ou Entra ID na frente
do seu diretório, você pode não precisar do login LDAP nativo de forma alguma.
Veja
[Por um provedor de identidade em vez disso](#through-an-identity-provider-instead).

## Grupos { #groups }

Um grupo é um conjunto nomeado de membros dentro de uma organização: *Finance*,
*Support team*, *Platform admins*. Você compartilha um agente, uma skill, uma
coleção, um
arquivo de contexto, um segredo do cofre ou um app com um grupo do mesmo jeito
que compartilha
com uma pessoa, a partir do painel **Compartilhamento** do recurso. Uma
concessão então dá acesso a
todos no grupo.

Uma concessão a grupo dá acesso a quem quer que esteja no grupo **quando o acesso
é verificado**. Alguém
que entra no grupo no mês que vem tem acesso ao recurso; alguém que sai para de
acessá-lo. Não há nada para revogar por pessoa.

Um grupo não carrega papel. O que um membro pode fazer na organização ainda é o
papel do seu vínculo, e um grupo só adiciona as concessões feitas a ele. O
acesso efetivo
permanece a regra descrita em [Permissões](permissions.md#how-the-layers-combine):

```
effective access to one row = max(role scope, the person's grant, their groups' grants)
```

Quando uma pessoa tem acesso a uma linha por várias concessões, o nível mais alto
vence. Ler
pela própria concessão e editar pela do seu grupo é editar.

| Ação | Quem pode |
|---|---|
| Listar grupos e ver quem está neles | Qualquer membro da organização |
| Criar, renomear ou excluir um grupo; adicionar ou remover pessoas | `members:manage` |
| Compartilhar um recurso com um grupo | Quem quer que possa editar esse recurso |

Grupos ficam em **Organizações → Membros → Grupos**. Só membros da
organização podem ser adicionados, e remover alguém da organização o remove
de todos os seus grupos. Excluir um grupo exclui toda concessão feita a ele e
todo mapeamento de diretório que o referencia, então leva a autoridade que excluir
esses
mapeamentos leva: um Admin não pode excluir um grupo para o qual um mapeamento
em nível Admin aponta.

## Mapeamentos de grupo de diretório { #directory-group-mappings }

Um mapeamento diz o que um grupo de diretório significa dentro de uma
organização:

> Todos em `CN=Finance,OU=Groups,DC=corp,DC=example,DC=com` são **member**
> aqui, e estão no grupo **Finance**.

Mapeamentos ficam em **Organizações → Membros → Diretório**. Lê-los leva
`members:manage`. Criar ou excluir um leva `members:manage` e
`roles:manage`, porque um mapeamento tanto admite pessoas quanto lhes dá um
papel.

O papel é limitado do mesmo jeito que o de um convite é. Você só pode mapear um
grupo de diretório para um papel que seu próprio papel supera estritamente.
Ninguém pode mapear um grupo
para `owner`, e um Admin não pode mapear um grupo para Admin. Excluir um
mapeamento leva a
mesma autoridade, porque rebaixa todos que ele colocou.

### O que acontece no login { #what-happens-at-sign-in }

Toda vez que alguém entra com LDAP, com Kerberos, ou por OIDC com
[`OIDC_GROUPS_CLAIM`](#the-groups-claim-over-oidc) definido, seus grupos de
diretório
são lidos contra os mapeamentos de toda organização:

1. **Uma organização com um mapeamento correspondente** passa a ser integrada se eles ainda
   não forem membros, com o papel mapeado. O vínculo é marcado **diretório**.
2. **Um vínculo de diretório** tem seu papel atualizado com os mapeamentos.
3. **Eles entram nos grupos mapeados**, e saem dos vínculos de grupo feitos
   pelo diretório que nenhum mapeamento referencia mais.
4. **Um vínculo de diretório sem nenhum mapeamento correspondente restante** é
   removido, junto com os vínculos de grupo da pessoa naquela organização.

Grupos são comparados sem consideração por caixa ou espaços ao redor, porque
todo
diretório os compara desse jeito.

Um mapeamento Admin sempre vence. Caso contrário, o mapeamento com a maior
**prioridade** vence. Entre mapeamentos de igual prioridade, o papel é o
primeiro destes
que qualquer um deles referencia, e um [papel personalizado](permissions.md#custom-roles)
vem
depois de todos eles:

**admin → builder → operator → member → viewer**

Papéis não são ordenados por uma linha de autoridade. Um builder e um operator
cada um
detêm algo que o outro não detém, e um papel personalizado pode ser qualquer
coisa, então a ordem
é declarada aqui em vez de calculada. Todo mapeamento começa na prioridade 0;
dê a um
mapeamento para um papel personalizado uma maior quando ele deva vencer.

### O que a sincronização nunca toca { #what-the-sync-never-touches }

A reconciliação automática de vínculos respeita estas quatro regras:

- **Um vínculo que um administrador fez mantém seu papel.** Alguém convidado à
  mão
  mantém o papel que lhe foi dado, mesmo se um mapeamento corresponder a ele.
  Ele ainda entra
  nos grupos mapeados.
- **Mudar o papel de um membro de diretório à mão assume o vínculo.** Ele
  se torna um vínculo manual, e logins posteriores mantêm seu papel intacto.
- **Um vínculo de grupo adicionado à mão permanece** quando o diretório
  tiraria a
  pessoa daquele grupo.
- **Um proprietário nunca é rebaixado ou removido**, e nenhum mapeamento pode
  fazer um.
  A propriedade só é transferida por **Transferir propriedade**.

Uma organização pessoal nunca passa a ser integrada por um mapeamento, e um mapeamento não
pode
ser criado para uma.

Quando tanto um mapeamento de diretório quanto um [mapeamento de papel do Discord](channels.md#discord-roles)
admitem alguém, o diretório tem prioridade no login: ele assume um
vínculo gerenciado pelo Discord com o papel do diretório. Perder o papel do
Discord
então não pode remover essa pessoa. Quando a concessão do diretório termina, o
login verifica
se uma conta Discord vinculada ainda concede vínculo antes de removê-lo.
Uma concessão restante transfere a mesma linha para **Discord**, preservando
chaves de API,
consentimento de app conectado e vínculos de grupo não relacionados.

Nenhuma concessão restante remove
o vínculo normalmente. Um mapeamento de admissão Discord ilegível, incluindo o
orçamento de rede de dez segundos expirando, entrega o vínculo retido ao Discord para que a varredura periódica tente de novo sem outro login. Seu papel é limitado à autoridade justificada tanto pelo papel anterior quanto por uma possível concessão não lida. Todas as organizações verificadas durante um login compartilham esse prazo de rede.

Vínculos manuais e proprietários nunca são assumidos. As entregas são
auditadas como `directory.member_taken_over` e `directory.member_handed_to_discord`.
Vínculos de grupo mantêm sua própria origem e regras de reconciliação.

!!! warning "Excluir um mapeamento remove as pessoas que ele colocou"

    A remoção acontece no **próximo login** de cada pessoa, não de uma vez.
    Para manter
    alguém depois de excluir o mapeamento que o trouxe, mude seu papel
    à mão primeiro. Isso assume o vínculo.

### Mapeamentos admitem contas novas { #mappings-admit-new-accounts }

Um mapeamento conta como um convite. Em uma implantação `invite_only`, ou uma
com uma
lista de domínios permitidos, um primeiro login cujos grupos correspondem ao
mapeamento de qualquer organização cria a conta. Alguém que detém tanto
`members:manage` quanto
`roles:manage` decidiu que todos naquele grupo pertencem. Uma implantação
`closed`
ainda o recusa. Veja [Quem pode se registrar](deployment.md#who-may-register).

## Entrando com uma conta de diretório { #signing-in-with-a-directory-account }

Defina `LDAP_URL` e a página de login oferece um formulário de diretório. As
pessoas digitam o
nome de usuário que usam em todo outro lugar e sua senha de diretório. O
AgenticOS verifica
a senha com o bind padrão de dois passos:

1. Ele busca `LDAP_USER_BASE_DN` com `LDAP_USER_FILTER`, usando a conta de
   serviço
   (`LDAP_BIND_DN`), por exatamente uma conta correspondente ao nome de usuário.
2. Ele faz bind **como aquela conta** com a senha digitada. Só o diretório
   verifica
   a senha. Ela não é armazenada, hasheada nem registrada aqui.

A conta é associada ao próprio identificador estável do diretório:
`LDAP_ID_ATTRIBUTE`,
`objectGUID` no Active Directory e `entryUUID` no OpenLDAP e FreeIPA. Ela não
é
associada ao endereço, então uma pessoa renomeada mantém seu histórico. No seu
primeiro
login, a conta é criada sob a [política de
cadastro](deployment.md#who-may-register), e uma conta existente com o mesmo
endereço é vinculada a ela uma vez que esse endereço tenha sido confirmado.
Uma conta cujo
endereço ninguém confirmou é recusada, e um link de login é enviado por e-mail
ao endereço:
abri-lo confirma o endereço, e o próximo login por diretório vincula.

```bash
# backend/.env - Active Directory over LDAPS
LDAP_URL=ldaps://dc01.corp.example.com
LDAP_CA_CERT_FILE=/etc/ssl/certs/corp-ca.pem
LDAP_BIND_DN=CN=agenticos,OU=Service Accounts,DC=corp,DC=example,DC=com
LDAP_BIND_PASSWORD=...
LDAP_USER_BASE_DN=OU=Staff,DC=corp,DC=example,DC=com
LDAP_ID_ATTRIBUTE=objectGUID
```

```bash
# frontend - show the form on the sign-in page
OAUTH_PROVIDERS=ldap
LDAP_DISPLAY_NAME=Active Directory
```

Toda configuração e seu padrão estão em [Configuração](configuration.md#directory-sign-in-ldap).

### O que o login recusa { #what-the-sign-in-refuses }

| Recusado | Por quê |
|---|---|
| Uma senha vazia | Um bind LDAP com um nome e sem senha é um bind *não autenticado*, que muitos servidores aceitam (RFC 4513). Ele nunca chega ao diretório |
| Duas contas correspondendo a um nome de usuário | Fazer bind como a que quer que voltasse primeiro poderia conectar uma pessoa como outra |
| Um nome de usuário carregando sintaxe de filtro | Ele é escapado (RFC 4515), então `*` não encontra ninguém em vez de todos |
| Uma conta sem endereço ou sem identificador | A conta, o convite e a política de cadastro são todos associados a eles |
| `ldap://` sem StartTLS | Ele envia toda senha em claro. O processo se recusa a iniciar a menos que `LDAP_ALLOW_PLAINTEXT=true` diga isso de propósito |

Um nome de usuário errado e uma senha errada recebem a mesma resposta. Um
diretório que está
fora do ar, uma conta de serviço recusada e uma busca que o diretório não pôde
responder
(um DN base errado, digamos) são reportados como o diretório estar
indisponível. Eles
não são reportados como uma senha errada, o que mandaria toda pessoa na
empresa
redefinir a sua.

O certificado é verificado contra o armazenamento de confiança do sistema, ou
contra
`LDAP_CA_CERT_FILE` para uma CA da empresa, e também o nome do host. O login é
limitado por taxa por endereço e por nome de usuário, como o login por senha.

### Grupos do diretório { #groups-from-the-directory }

Por padrão, os grupos de uma pessoa são os DNs no seu atributo `memberOf`. Um
diretório
sem `memberOf` pode ser buscado em vez disso: defina `LDAP_GROUP_BASE_DN`, e
`LDAP_GROUP_FILTER` com `{dn}` ou `{username}` nele. Para os grupos
aninhados do Active Directory, busque com a regra de correspondência que segue
a cadeia:

```bash
LDAP_GROUP_BASE_DN=OU=Groups,DC=corp,DC=example,DC=com
LDAP_GROUP_FILTER=(member:1.2.840.113556.1.4.1941:={dn})
```

Para deixar só um grupo entrar de forma alguma, coloque-o em `LDAP_USER_FILTER`:
`(&(objectClass=user)(sAMAccountName={username})(memberOf=CN=AgenticOS Users,OU=Groups,DC=corp,DC=example,DC=com))`.

## Login integrado do Windows (Kerberos) { #integrated-windows-sign-in-kerberos }

Em uma máquina ingressada no domínio, um navegador apontado para um host em que
sua política confia responde
`WWW-Authenticate: Negotiate` com um ticket Kerberos. Com
`KERBEROS_ENABLED=true`,
a página de login oferece um botão que conecta a pessoa com esse ticket, e
ninguém digita uma senha.

O ticket referencia um principal, `jane@CORP.EXAMPLE.COM`. O AgenticOS o resolve
por meio do diretório acima, com `LDAP_KERBEROS_FILTER`
(`(userPrincipalName={principal})` por padrão), para a **mesma conta** que o
login por senha LDAP acessa. Então o Kerberos também precisa de `LDAP_URL`, e
o diretório
decide o endereço e os grupos do mesmo jeito para ambos.

O que é preciso:

1. **Uma imagem compilada com o extra `kerberos`.** `gssapi` compila contra as
   bibliotecas Kerberos do sistema, então não está na imagem padrão:
   `docker build --build-arg EXTRAS="--extra kerberos" -f backend/Dockerfile .`
2. **Um principal de serviço e seu keytab.** No Active Directory, crie uma
   conta de serviço,
   dê a ela o SPN `HTTP/agenticos.corp.example.com`, e exporte um keytab
   com `ktpass`. Monte-o no contêiner do backend.
3. **As configurações do backend.**

    ```bash
    KERBEROS_ENABLED=true
    KERBEROS_KEYTAB=/etc/agenticos/http.keytab
    KERBEROS_SERVICE_PRINCIPAL=HTTP/agenticos.corp.example.com@CORP.EXAMPLE.COM
    ```

4. **O botão**, com `kerberos` no `OAUTH_PROVIDERS` do frontend e
   `KERBEROS_DISPLAY_NAME=Windows sign-in` se você quiser que ele se chame assim.
5. **Política do navegador** que deixe o navegador negociar com o host da API.
   Isso
   significa a zona de intranet local no Windows, ou `AuthServerAllowlist` para
   Chrome
   e Edge, ou `network.negotiate-auth.trusted-uris` para Firefox.

O principal de serviço precisa indicar o host no qual o navegador tem acesso à
**API**. Isso
é `PUBLIC_API_URL`, porque a negociação acontece lá, não no host do
console.

Um navegador que não pode responder ao desafio é mandado direto de volta à
página de login com uma frase dizendo isso. Isso cobre qualquer máquina fora do
domínio, e
qualquer navegador cuja política não lista o host. Só um ticket aceito em um
passo é aceito de forma alguma. NTLM não é oferecido.

## Por um provedor de identidade em vez disso { #through-an-identity-provider-instead }

Se sua empresa já coloca um provedor de identidade na frente do seu diretório,
aponte o AgenticOS para ele em vez disso, por [OIDC](configuration.md#single-sign-on-generic-oidc).
Use sua claim de grupos para os mapeamentos. O login LDAP e Kerberos nativos
então não são necessários. Esta também é a resposta para autenticação
multifator, que
o login nativo não faz.

**Keycloak** federa ambos. Em **User federation**, adicione um provedor **LDAP**
para seu diretório, e ligue **Allow Kerberos authentication** lá se você
quiser login integrado. Seu **group-ldap-mapper** traz os grupos do diretório
para cá. Depois dê ao cliente AgenticOS um mapeador **Group Membership** cuja
claim de token
é `groups`, e defina:

```bash
OIDC_ISSUER=https://id.corp.example.com/realms/staff
OIDC_GROUPS_CLAIM=groups
```

O grupo de diretório do mapeamento é então o que o Keycloak coloca na claim: o
caminho do grupo, como `/Finance`, ou o nome simples se **Full group path**
estiver desligado.

**Microsoft Entra ID**, com grupos sincronizados do Active Directory, coloca uma
claim `groups` no token uma vez que o registro do app tenha uma em **Token
configuration**. Por padrão, ela carrega o id de objeto de cada grupo, e esse
id é
o que você mapeia.

### A claim de grupos sobre OIDC { #the-groups-claim-over-oidc }

`OIDC_GROUPS_CLAIM` referencia a claim que lista os grupos de uma pessoa. Com ela
não definida,
logins OIDC mantêm os vínculos intactos. Com ela definida, cada login do
próprio provedor da implantação aplica os mapeamentos exatamente como um login
por diretório
faz. O login Google nunca faz, porque só no próprio provedor da implantação se
confia para dizer em quais dos seus grupos alguém está.

A claim é lida do token ID, ou do endpoint UserInfo quando o token
não a carrega. Uma claim configurada que está ausente conta como **nenhum
grupo**.
Keycloak e Okta omitem uma lista vazia em vez de enviar uma, e alguém
removido do seu último grupo precisa perder o que ele lhe deu. Se o token não
tiver
a claim e o UserInfo não puder ser acessado, o login é recusado em vez disso:
isso
não diz nada sobre os grupos da pessoa, e lê-lo como nenhum os retiraria.

`OIDC_GROUPS_CLAIM` e `LDAP_URL` não podem ser definidos juntos. Cada um
reporta grupos em
seus próprios identificadores, e cada login tiraria os vínculos que o outro
fez, então o processo se recusa a iniciar com ambos.

!!! warning "Excesso de grupos do Entra ID é recusado"

    Passados 200 grupos, o Entra ID envia um ponteiro para o Microsoft Graph
    em vez dos
    grupos (`_claim_names`). Tal token não diz em quais grupos a pessoa
    está, então o login é recusado com uma frase pedindo a correção. Lê-lo
    como "nenhum grupo" retiraria todo vínculo que o diretório lhes deu, e
    ignorá-lo manteria os que ele pode ter tirado. Configure o registro do app
    para enviar **grupos atribuídos à aplicação**.

## O que isso ainda não faz { #what-this-does-not-do-yet }

- **Nada verifica novamente o diretório entre logins.** Desabilitar uma conta no
  diretório para seu próximo login, e o próximo login é quando mapeamentos são
  relidos. Uma sessão já aberta dura até seu token de atualização expirar, que é
  `REFRESH_TOKEN_EXPIRE_MINUTES` e sete dias por padrão. Para encerrar uma mais
  cedo,
  desative a conta em **Admin → Usuários**, o que a recusa em todo lugar de uma
  vez. Não há SCIM e nenhuma sincronização agendada de diretório.
- **Uma conta de diretório ainda pode usar a redefinição de senha e o link
  mágico.** Eles
  vão para o endereço da conta, como os de toda outra conta. Se o diretório
  deve ser o único caminho de entrada, mantenha esses endereços sob o próprio
  controle da empresa, como você faria para contas OIDC.
- **Sem SAML.** Um provedor de identidade só SAML pode ter acesso ao AgenticOS por
  meio do Keycloak,
  que fala SAML com ele e OIDC com o AgenticOS.
