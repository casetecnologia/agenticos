---
source_sha: "d315648a5edf"
---

# Departamentos e grupos { #departments-and-groups }

Empresas são organizadas em departamentos: vendas, financeiro, RH, suporte. No
AgenticOS, um departamento é um [grupo](directory.md#groups), e um grupo decide
quem pode usar o quê. O financeiro pode ter seus próprios agentes, skills,
arquivos de contexto,
bases de conhecimento e servidores MCP que vendas nunca vê, enquanto as coisas
de que todos
precisam ficam abertas para toda a organização.

## Adicionando seus departamentos { #adding-your-departments }

**Grupos** na navegação principal lista os grupos da organização. Um membro
com `members:manage` os adiciona um de cada vez com **Novo grupo**, ou vários de
uma vez com **Adicionar departamentos**, que oferece Vendas, Financeiro, RH,
Suporte,
Engenharia, Marketing, Jurídico e Operações, cada um com um ícone e uma curta
descrição. Renomeie-os, mude seus ícones ou exclua-os depois como qualquer
outro grupo.

Navegue pelos departamentos como cards com seu ícone, descrição e contagem de
membros, ou
busque por nome ou descrição. Em **Novo grupo**, escolha o ícone ao lado do
nome;
o teto mensal opcional fica em **Limite de orçamento**.

Pessoas são adicionadas a um grupo a partir da página dele, à mão, ou por um
[mapeamento de grupo de diretório](directory.md#directory-group-mappings)
quando sua
empresa já mantém suas equipes em um diretório.

### O líder de um grupo { #a-groups-lead }

Um administrador pode tornar um membro o **líder** do grupo — a coroa ao lado
dele
na lista de membros. Um líder adiciona pessoas ao seu grupo e as tira
sem administrar a organização, então um chefe de departamento pode trazer um
novo
contratado sem pedir à TI. Só alguém com `members:manage` referencia ou remove um
líder, já que um líder distribui acesso a tudo compartilhado com o grupo.

## Quem pode usar uma coisa nova { #who-can-use-a-new-thing }

Criar um agente, uma skill, uma base de conhecimento, um arquivo de contexto ou
um servidor MCP compartilhado
faz uma pergunta: **quem pode usá-lo**.

| Escolha | Quem o acessa | Armazenado como |
|---|---|---|
| **Todos** — o padrão | Todo membro da organização | Visibilidade `org` |
| **Só eu** | Você, e quem quer que você compartilhe com ele depois | Visibilidade `private` (uma base de conhecimento se torna pessoal) |
| **Algumas pessoas** | Os membros dos grupos que você escolhe, e as pessoas que você referencia | Visibilidade `private`, compartilhado com cada um em `use` |

Grupos são oferecidos assim que você escolhe a terceira opção; pessoas são
encontradas
digitando um nome ou um endereço de e-mail. Cada um escolhido permanece como
um chip até você
removê-lo.

Os membros de um grupo encontram o que foi compartilhado com ele, usam-no e o
anexam aos seus
próprios agentes. Pessoas fora do grupo não o veem em listas, na busca, nos
seletores do Builder, pela API ou pelo Architect, que atua com
as permissões de quem quer que peça. Membros cujo papel tem acesso a todo recurso -
um proprietário, um administrador, um builder por padrão — ainda veem tudo;
veja
[Permissões](permissions.md).

Apps são publicados por agentes e começam privados para a pessoa para quem a
execução foi;
compartilhe um com um grupo a partir do seu painel **Compartilhar**. O painel
**Compartilhamento** de todo recurso
também adiciona ou remove grupos depois da criação.

## Os servidores MCP de um departamento { #a-departments-mcp-servers }

Um servidor MCP de uma organização — uma conta compartilhada, conectada uma vez
- pode ser
restringido do mesmo jeito, então o servidor de livro-razão do financeiro é do
financeiro. Membros que
gerenciam servidores MCP veem os servidores da organização, os que eles
conectaram, e
os compartilhados com seus grupos ou com eles; proprietários e administradores
veem todos eles.
Um builder fora do financeiro não encontra seu servidor na lista, não pode
abri-lo
pelo seu id, e não pode publicar um agente vinculado a ele. Veja
[MCP](mcp.md#personal-or-organization-wide).

Um agente já vinculado a um continua funcionando para todos que podem executar o
agente.
A escolha decide quem pode escolher o servidor, não quem é respondido por meio
dele — veja
[de onde vem o conhecimento de um agente](#where-an-agents-knowledge-comes-from).

## A página de um grupo { #a-groups-page }

Abrir um grupo mostra suas pessoas e tudo compartilhado com ele, agrupado por
tipo — agentes, bases de conhecimento, skills, contexto, apps e servidores MCP
- com o
nível em que cada um foi compartilhado.

Recursos compartilhados aparecem antes dos painéis de uso e qualidade de
resposta. Em telefones, abra as
ações extras da página para editar o grupo. Enquanto uma mudança de vínculo ou
compartilhamento
salva, seus controles e descarte estão travados; uma recusa mantém suas
seleções
para que você possa tentar de novo.

**Adicionar a este grupo** compartilha várias coisas de uma vez: ele lista tudo
que o
leitor pode editar que o grupo ainda não tem, com uma busca, uma marca para
cada um e
o nível em que compartilhar. Cada um é a mesma concessão que o painel
Compartilhar escreve, então
precisa do mesmo direito de editar.

Membros são avisados quando algo é compartilhado com seu grupo — na caixa de
entrada e,
se quiserem, por e-mail; *Compartilhado com você ou seu grupo* nas
configurações de notificação
desliga isso. Cards por todo o console dizem para quem cada coisa é: *Todos*,
seus departamentos por nome, ambos quando é para todos e pertence a um
departamento, ou *Privado*. Um leitor vê só os itens que poderia abrir de
qualquer forma, então um
membro de vendas lendo a página do financeiro não descobre o que o financeiro
guarda.

## Agrupando uma lista por departamento { #grouping-a-list-by-department }

As páginas Apps, Skills, Contexto e Bases de conhecimento cada uma têm um
filtro de **grupo**. Escolher Financeiro estreita a lista para o que é
compartilhado com o financeiro, e a
escolha permanece no endereço, então a visão é um link que alguém pode enviar.
Um grupo é
o único agrupamento que há — não há pastas — porque um grupo já
decide quem um recurso alcança, e uma segunda hierarquia seria uma segunda
resposta
à mesma pergunta. A página Skills também pode ser
[organizada por agente, origem ou categoria](skills.md#finding-a-skill); isso
ordena
o que um leitor já vê e não concede nada.

O filtro nunca amplia uma lista: o que o leitor não pode
abrir não é mostrado. Os seletores do Builder referenciam os departamentos de cada
recurso ao lado
dele, e os quatro endpoints de lista aceitam `group_id` para o mesmo
estreitamento pela
API.

Conjuntos de dados não são agrupados por departamento. A lista Conjuntos de
dados não tem filtro de grupo
e nenhum selo de departamento, e um conjunto de dados não tem ação Adicionar a
um agente nem
lista `used_by`: o conjunto de teste de um agente é acessado a partir do
agente — sua aba Evals
e Melhorar — ou das Configurações do conjunto de dados. Um conjunto de dados
ainda é compartilhado como qualquer outro
recurso, então um departamento o acessa por meio de uma concessão no próprio
conjunto de dados; veja
[Conjuntos de dados](datasets.md#access).

O agrupamento por departamento não é usado para selecionar o juiz de um
conjunto de dados. Configure a avaliação
nas **Configurações** do conjunto de dados. Um juiz específico de conjunto de
dados é um agente do tipo
`judge`; caso contrário, o juiz avaliador de avaliação padrão da plataforma se
aplica. Criar um
juiz específico de conjunto de dados também exige `agents:edit`. Veja [O juiz](datasets.md#judge).

## O orçamento de um departamento { #a-departments-budget }

Um administrador pode dar a um departamento um **orçamento mensal** ao criá-lo
ou
editá-lo. Ele mede o que os membros do departamento executam — todo agente, este
mês civil — e para a execução de um membro uma vez que o departamento o tenha
alcançado,
com uma recusa que referencia o departamento. Uma pessoa em dois departamentos está
sob
ambos os tetos. Veja [os níveis de orçamento](governance.md#budgets).

Quando um departamento passa de 80% do seu mês, seu líder e os administradores
são
avisados uma vez — na caixa de entrada, e por e-mail a menos que desliguem
*Orçamento do departamento em
80%*. Quando o teto para uma execução, as mesmas pessoas ouvem.

A página do grupo mostra o mês contra o teto e o exporta como CSV, uma linha
por membro e agente. O card **Gasto por departamento** do painel lista o mês
de todo
departamento. Ambos precisam de `runs:view`; o líder de um departamento também
pode baixar
seu CSV de `GET /orgs/{org_id}/groups/{group_id}/spend.csv`.

## Como as pessoas do departamento são respondidas { #how-well-its-people-are-answered }

Ao lado do orçamento, a página do grupo mostra como as pessoas do departamento
avaliaram
respostas nos últimos 30 dias: a parcela útil, os agentes que executaram mais e
as últimas respostas que avaliaram como não úteis, cada uma com seu comentário
e um link para
sua execução. Uma avaliação conta para o departamento de quem quer que a deu, e
para todo
departamento em que essa pessoa está. O card **Qualidade de resposta por
departamento** do painel
classifica os departamentos, menos útil primeiro, no período do painel.

O card da página é para qualquer um com `runs:view` e para o líder do
departamento;
um membro comum, ou um membro de outro departamento, não vê nada disso. O
card do painel precisa de `runs:view`. API: `GET /orgs/{org_id}/groups/quality`
e
`GET /orgs/{org_id}/groups/{group_id}/quality`, ambos aceitando `from` e `to`.

## De onde vem o conhecimento de um agente { #where-an-agents-knowledge-comes-from }

Um agente pode ser vinculado a uma base de conhecimento, skill, arquivo de
contexto ou servidor MCP que
é compartilhado mais estreitamente que o próprio agente, e nada o recusa.
Todos que o agente
alcança são então respondidos a partir dessa fonte, incluindo pessoas que não
poderiam abri-la
elas mesmas.

`GET /agents/{agent_id}/knowledge-reach` responde de onde vem o conhecimento
do agente: quem o agente alcança, e para cada fonte, se é de toda a
organização ou a quais grupos ela pertence, com as fontes compartilhadas mais
estreitamente que o agente sinalizadas. Estreite o agente para os mesmos
grupos, ou amplie
a fonte, se isso não era o que você queria dizer.

## Os grupos da pessoa nas instruções { #the-persons-groups-in-instructions }

Instruções podem indicar os grupos da pessoa com quem o agente está falando com
`{{groups}}` — por exemplo, *"Você está ajudando alguém de {{groups}}."* Isso
se torna os nomes dos seus grupos, separados por vírgulas, ou nada para um
visitante. Veja
[Variáveis](reference/spec.md#variables).

## O que ainda não é coberto { #what-is-not-covered-yet }

Uma execução que ninguém na organização iniciou — um agendamento, um visitante
em um canal -
conta para o orçamento de nenhum departamento, já que o mês de um departamento
é o que seus
membros executaram.
