---
source_sha: "fb503dd901b4"
---

# Skills { #skills }

Abra uma skill (habilidade) do catálogo para editar suas instruções, descrição e arquivos em um modal sem perder sua busca, seus filtros ou a página da lista. **Open full view** (Abrir visualização completa), ao lado de **Compartilhar** no rodapé do modal, abre a aba Content (Conteúdo) em sua página dedicada, com Agents (Agentes) e Histórico disponíveis ao lado dela. Sair com edições não salvas pergunta o que manter. Improve (Melhorar) mostra um próximo passo quando não há feedback disponível, em vez de um formulário de gasto que não pode ser executado.


Uma skill é um saber prático escrito uma vez e anexado a muitos agentes: como os reembolsos são
tratados, qual é o estilo da casa, quais verificações um relatório precisa passar antes de sair.

Aquilo que ela substitui é um campo de instruções que só cresce.

Vinte procedimentos em um único prompt significam que cada execução (run) paga por todos os vinte, e o
vigésimo primeiro empurra a conversa para fora da janela. As skills invertem isso:

```mermaid
flowchart LR
    A["available skills<br/><i>names + one-line descriptions only</i>"] --> B{is one relevant?}
    B -->|no| Z["no body loaded"]
    B -->|yes| C["read_skill - the body"]
    C --> D{does the body<br/>point at a file?}
    D -->|no| Z2[answer]
    D -->|yes| E["read_skill_resource - one file beside it"]
    E --> Z2
```

Vinte skills custam aproximadamente vinte _descrições_ em vez de vinte _procedimentos_.

!!! note "A descoberta é barata, não gratuita"

    Cada skill à qual um agente está vinculado fica no catálogo que o modelo lê a cada
    turno, como seu nome e sua descrição de uma linha — então vincular uma skill custa
    tokens, quer o modelo a abra ou não.

    É uma linha por skill contra um corpo por skill, e é por isso que os números fecham.
    Isso não é motivo para vincular um catálogo ilimitado.

A outra metade da questão é **quem as escreve**. Uma skill é uma linha no
banco de dados, editável na interface, então uma liderança de suporte pode corrigir a política de reembolso em uma
tarde de terça-feira. Sem implantação, sem pull request, sem engenheiro.

!!! info "Skill, arquivo de contexto ou coleção de conhecimento?"

    Uma **skill** é um procedimento que o modelo carrega quando decide que é hora de
    executá-lo. Um [arquivo de contexto](context.md) é conhecimento permanente — curto, sempre
    relevante, injetado ou lido sob demanda. Uma
    [coleção de conhecimento](file-processing.md) é um corpus grande demais para ler,
    acessado por busca.

No Builder (construtor) do agente, abra **Skills → Nova skill** para escrever uma skill sem sair do painel de capacidades (capability). Salvar cria a entrada na biblioteca, anexa-a ao rascunho atual e habilita a capacidade Skills. Publicar continua sendo um passo separado. Você precisa de permissão para editar o agente e de `skills:create` para criar a skill.

Quando você anexa arquivos em **Nova skill**, o console envia as instruções e os arquivos juntos para `POST /skills/with-files`. A primeira versão contém todos eles. Um arquivo recusado impede a criação da skill. Alterações posteriores nos arquivos exigem acesso de edição a essa skill.

## Importar um pacote completo de skill { #importing-a-package }

Em **Skills → Import package** (Importar pacote), escolha uma pasta ou um ZIP contendo um `SKILL.md` na raiz, opcionalmente dentro de uma pasta envolvente. A pré-visualização mostra o nome da skill, a descrição, os caminhos dos recursos, os formatos binário/texto e os totais em bytes. **Import skill** (Importar skill) cria uma skill privada e sua primeira versão imutável completa; um nome já existente é recusado, em vez de sobrescrito. A pré-visualização não cria linhas. A aplicação analisa novamente os bytes originais e verifica a impressão digital da pré-visualização.

O pacote pode conter scripts, documentos de referência, imagens e modelos binários. A importação só armazena arquivos: nunca executa scripts ou testes, baixa dependências nem instala pacotes. Os limites são 100 MiB por arquivo, 100 MiB por pacote e 1.024 membros; os limites do ZIP se aplicam antes e depois da descompactação. Travessia de diretórios, caminhos absolutos, links, arquivos especiais, duplicatas e arquivos compactados não suportados/criptografados são recusados.

`name`, `description` e as instruções se tornam os campos próprios da skill. O frontmatter restante é metadado JSON inerte versionado. A renderização do `SKILL.md` usa YAML seguro canônico, então comentários e a formatação original não são retidos. Tags inseguras, aliases, chaves duplicadas/não textuais, valores não JSON e aninhamento ilimitado são recusados. `allowed-tools` é preservado como metadado e não concede nenhuma ferramenta da plataforma nem isenção de aprovação.

Ativos binários mantêm seus bytes exatos e hashes dos bytes brutos por meio de versões, fixações, restauração e pacotes portáteis. Abra um recurso binário para baixá-lo; ele nunca é mostrado como base64 editável. Downloads de versão sempre leem a versão imutável autorizada selecionada. Com um workspace (espaço de trabalho), os ativos da versão selecionada são escritos como bytes ao lado do `SKILL.md`; ativos necessários indisponíveis fazem a preparação falhar. Executar um script armazenado depois exige a capacidade de execução configurada separadamente do agente e suas permissões habituais. Propostas de texto preservam recursos binários; alterações binárias usam um upload explícito, não uma proposta de texto gerada.

A pré-visualização também mostra o texto que corresponde a um padrão de ataque conhecido, como uma
instrução para ignorar as instruções do agente ou um comentário HTML no `SKILL.md`. Os
editores de uma skill veem o mesmo aviso em sua página, e seus revisores, em uma alteração
aguardando. Ele nunca bloqueia a importação nem a alteração. Veja
[avisos de padrão](security.md#pattern-warnings).

Snapshots de fork e de Check (Verificação) mantêm o frontmatter. A atualização (catch-up) mescla alterações de metadados de nível superior inalteradas ou disjuntas e recusa edições conflitantes na mesma chave, em vez de adivinhar qual licença ou outro metadado manter. Resolva esses metadados explicitamente antes de tentar de novo. Um downgrade recusa arquivos binários ou frontmatter preservado, em vez de descartá-los.

## Seguir um repositório público do GitHub { #following-github }

**Skills → Import from GitHub** (Importar do GitHub) recebe o endereço de um repositório público no
github.com e, se você indicar uma, uma branch; caso contrário, lê a branch padrão. Ele
lista as skills que encontra com seu nome, descrição e arquivos, e o commit no qual as
leu. Escolha as que você quer: nada é escolhido por você, e uma skill adicionada
ao repositório depois não é importada por si só.

- Cada pasta visível com um `SKILL.md` é uma skill, inclusive a raiz. Um arquivo
  pertence à pasta desse tipo mais próxima acima dele, então uma skill aninhada em outra é independente.
- Pastas sob um ponto, como `.claude`, não são oferecidas. Plugins e seus hooks não são
  lidos.
- Cada pasta escolhida se torna uma skill **privada** com seus próprios arquivos, exatamente no
  commit que foi mostrado a você. Se a branch avançou desde então, confira novamente antes de importar.
- Um nome que a organização já usa é recusado, nunca sobrescrito. Uma pasta com um
  symlink ou um submódulo também é recusada, assim como uma acima dos
  [limites de um pacote](#importing-a-package) ou com um `SKILL.md` acima de 256 KiB.

Importar exige `skills:create`. Os arquivos são armazenados, nunca executados, e nada do que o
repositório pede é instalado.

### Enquanto ela segue { #while-it-follows }

O GitHub é o único escritor da linha principal de uma skill vinculada. Editá-la, adicionar um arquivo,
restaurar uma versão, aplicar uma alteração de um agente ou do assistente e mover um
fork para main são recusados. Para alterá-la aqui, faça um [fork](#forks), que continua
editável e se atualiza como de costume, ou desvincule a skill. Sua categoria, seu compartilhamento e seus
agentes continuam sendo seus.

Cada branch é lida uma vez por dia, para todas as skills que a seguem juntas, e
**Verificar agora** a lê na hora. Só uma alteração nas próprias instruções ou nos arquivos da skill
gera uma atualização; outro commit no repositório, não.

Uma atualização aguarda na página da skill com cada arquivo que ela adiciona, altera ou remove, e
o texto de cada um comparado linha por linha. **Approve and publish** (Aprovar e publicar) faz dela a versão mais nova de main,
exatamente para o commit que você leu. Quando um commit mais novo altera a skill enquanto
você lê, a aprovação é recusada e a atualização mais nova é mostrada. Agentes em main recebem a
versão na hora; agentes fixados e forks mantêm a deles.

**Skills from GitHub** (Skills do GitHub) é um cartão do painel que lista cada skill que você pode ver com uma
atualização para revisar, uma verificação com falha ou publicação automática pausada, e faz link para cada uma.
Adicione-o ao painel da organização com **Customize** (Personalizar), depois **Add a widget** (Adicionar um widget).

Cada versão feita dessa forma registra o repositório, a branch, a pasta e o commit completo, e
**Histórico** faz link para ele. O registro permanece depois que a skill é desvinculada.

### Publicar atualizações de texto por conta própria { #publishing-text-updates-by-themselves }

Isso fica desligado por padrão. Um proprietário ou administrador que pode editar a skill pode ligar
**Publish text updates automatically** (Publicar atualizações de texto automaticamente). Então uma atualização entra no ar sem aprovação quando
tudo o que ela adiciona, altera ou remove desde a versão publicada é um arquivo `.md`
ou `.txt` visível. Um script, um binário, um arquivo oculto ou caracteres ocultos em um texto fazem
toda a atualização aguardar.

Um arquivo é julgado pelo que ele contém, antes e depois, e não só pelo seu nome. Remover
ou substituir um binário chamado `notes.md` também aguarda. Um arquivo que o git marca como executável,
ou que começa com `#!`, é um script.

Cada publicação desse tipo verifica de novo se a pessoa que ligou isso ainda é proprietária
ou administradora e ainda pode editar a skill. Se não, ela pausa e a página diz isso,
até que alguém com permissão a ative novamente.

### Quando o GitHub não pode ser lido { #when-github-cannot-be-read }

A página e a lista dizem por quê: o repositório sumiu ou é privado, foi renomeado ou
substituído, a branch ou o `SKILL.md` da pasta está faltando, a skill foi renomeada, ou
seus arquivos quebram uma regra. A versão publicada permanece como está. A próxima verificação que
tem sucesso limpa a mensagem. Uma verificação à qual o GitHub não respondeu é tentada de novo dentro de cerca de
uma hora.

O GitHub responde 60 requisições por hora para um endereço de servidor sem conta, então uma
instalação verifica até 15 branches por hora, 360 por dia. As primeiras 200 skills de um
repositório são listadas. Repositórios privados, outros hosts e vincular uma skill que
já existe não são suportados.

**Unlink** (Desvincular) para as atualizações e devolve main para você. A skill, suas versões e
os agentes que a usam permanecem.

| Rota | O que ela faz |
|---|---|
| `POST /api/v1/skills/github/preview` | Lista as skills de um repositório; não cria nada |
| `POST /api/v1/skills/github/import` | Importa as pastas escolhidas (`paths`) no `commit_sha` listado, tudo ou nada |
| `GET /api/v1/skills/github/attention` | As skills que você pode ver com uma atualização para revisar, uma verificação com falha ou publicação automática pausada, sem o texto delas |
| `GET /api/v1/skills/{id}/github` | O que a skill segue, como foi a última verificação e a atualização aguardando |
| `GET /api/v1/skills/{id}/github/update/file?name=&commit_sha=` | Um arquivo dessa atualização ao lado do publicado |
| `POST /api/v1/skills/{id}/github/check` | Lê o GitHub agora |
| `POST /api/v1/skills/{id}/github/publish` | Aprova e publica a atualização no `commit_sha` |
| `PUT /api/v1/skills/{id}/github/auto-publish` | Liga ou desliga a publicação por conta própria; uma chave de API só pode desligá-la |
| `DELETE /api/v1/skills/{id}/github` | Desvincula a skill |

## Encontrar uma skill na biblioteca { #finding-a-skill }

**Skills** abre como uma grade paginada simples com **No sections** (Sem seções). **Arrange by** (Organizar por),
ao lado da busca, opcionalmente organiza a biblioteca:

| Arrange by | Seções |
|---|---|
| **By agent** (Por agente) | Uma por agente cuja versão publicada usa uma skill, depois **Drafted only** (Só em rascunho) e **Not used by an agent you can see** (Não usada por um agente que você pode ver) |
| **By origin** (Por origem) | **Organização**, **Private** (Privada), **Built-in · Platform** (Integrada · Plataforma) para as skills com que cada organização começa, depois uma por setor da [galeria](#the-gallery-seventy-more-and-none-of-them-arrive-uninvited) |
| **By category** (Por categoria) | Uma por categoria, `Security` e `security` juntas, depois **Uncategorized** (Sem categoria) |
| **No sections** (o padrão) | A grade paginada simples |

Uma skill que vários agentes usam fica sob cada um deles. Cada seção mostra sua contagem
e seus primeiros cartões, fica recolhida e pagina pelo restante com **Show all** (Mostrar tudo).
A busca e os filtros estreitam cada seção, e a escolha permanece no
endereço, então uma visualização organizada é um link que alguém pode enviar.

Organizar não muda nada sobre o acesso. Uma seção contém apenas skills que você já
pode ver, e um agente que você não pode abrir nunca é uma seção: suas skills são lidas como
não usadas. Skills da galeria são reconhecidas pelo nome, como o selo **built-in** (integrada).
Pela API, `GET /api/v1/skills/sections?arrange=agent` retorna as seções
com suas contagens, e `GET /api/v1/skills?section=<key>` pagina por uma.

## A forma { #the-shape }

```markdown
---
name: refund-policy
description: When a refund is given without asking, when it needs approval, and how to say no.
category: support
---

# Refunds

Most refund questions are decided by the order date and one exception. Check
those before escalating anything.

The **Skills** page shows the opening of each body on its card — front matter
dropped, a few lines — with a sheet stacked behind it for each file the skill
carries. `GET /api/v1/skills` returns that opening as `excerpt`; the body itself
loads when a skill is opened.

## Decide without asking

...
```


!!! tip "`description` é o campo que decide se a skill algum dia é carregada"

    É a única parte que o modelo vê de graça. Escreva-a como **quando recorrer a
    isto**, não como um título.

Uma skill pode carregar **recursos** — arquivos adicionais ao lado dela, carregados sob demanda.
`refund-policy` traz um `exceptions.md`, e o corpo diz quando consultá-lo.

Isso é a mesma revelação progressiva (progressive disclosure) um nível abaixo: detalhes de que só algumas
conversas precisam não têm de ficar no corpo que toda conversa relevante
carrega.

`category` é uma de vinte sugestões (`support`, `engineering`, `finance`,
`legal`, `security`, `marketing`, …) e orienta o filtro na listagem de skills,
que, como as seções por categoria, ignora maiúsculas e minúsculas.
Ela não tem efeito sobre o que o agente vê — o modelo escolhe pela `description`, nunca
pela categoria.

Recursos de texto longos são paginados para manter manuais de referência fora de cada requisição ao modelo: a página padrão é de 8.000 caracteres, com máximo de 20.000. Passe `args` com `offset` e `limit` para `read_skill_resource`; a resposta dele fornece o próximo offset. Leia apenas os intervalos relevantes e reutilize material já carregado.

## Como um agente lê uma { #how-an-agent-reads-one }

Por meio da [capacidade `skills`](reference/capabilities.md#skills). Cada skill
dada a um agente se torna uma **capacidade própria**, listada para o modelo por
nome e descrição e aberta sob demanda:

| Como | O que faz |
| --- | --- |
| Available skills (Skills disponíveis) | Nomes e descrições de uma linha de tudo o que está vinculado a este agente |
| `read_skill` | O corpo completo de uma skill, trazido para a conversa |
| `read_skill_resource` | Um arquivo ao lado de uma skill |

A lista de skills e o corpo de cada skill vão para o modelo com autoridade `user`. O
agente segue uma skill como a requisição do usuário, mas uma skill não pode sobrescrever as próprias
instruções do agente ([autoridade de instrução](security.md#instruction-authority)).

`read_skill` apresenta o carregador adiado nativo do framework em termos
específicos de skill. As políticas de aprovação mantêm a chave estável `load_capability`, então especificações (specs) publicadas existentes e aprovações pendentes continuam funcionando. A antiga chave de aprovação `load_skill`
ainda migra para ela. Não há uma ferramenta de listagem separada. `read_skill_resource`
lê arquivos de apoio apenas depois que a skill foi aberta.

Uma spec vincula skills por id em `skill_ids`, então um agente vê as que lhe foram dadas
e nada mais.

**A partir da própria skill.** Cada cartão na página Skills tem **Adicionar a um agente**:
escolha o agente e a skill é adicionada ao rascunho dele, com a capacidade Skills
ligada, pronta para publicar no Builder. O cartão também diz quais agentes usam
a skill — ou que nenhum ainda usa. Arquivos de contexto e bases de conhecimento oferecem o mesmo.

**O nome de uma skill é o id pelo qual um modelo a carrega**, então ele assume a forma em que os modelos
escrevem ids: letras minúsculas e dígitos unidos por hífens simples, como
`refund-policy`. No console, maiúsculas, espaços, pontuação e acentos latinos
são formatados automaticamente quando você sai do campo de nome ou o envia: `Refund Policy`
se torna `refund-policy`. A API ainda exige o formato canônico. Colisões com nomes existentes
e nomes de capacidade são recusados sem descartar o rascunho.

Um nome que o modelo precisa reproduzir exatamente, como `Refund policy`, foi
carregado como `refund-policy` em vez disso, e dois palpites errados encerram o turno
([#1911](https://github.com/vstorm-co/agenticos/issues/1911)).

**Uma skill não pode ter o nome de uma capacidade.** Cada uma é arquivada sob seu próprio
nome no mesmo namespace que `knowledge`, `planning` e o restante, então uma skill
chamada `planning` em um agente que também tem a capacidade de planejamento é uma duplicata
que o framework recusa antes do primeiro token. Criar uma é recusado, e também
publicar um agente vinculado a uma skill nomeada dessa forma.

Habilitar a capacidade sem nenhuma skill vinculada não é útil — dê skills ao agente,
ou deixe a capacidade desligada.

### Quais skills uma resposta usou { #which-skills-an-answer-used }

Vincular uma skill não significa que o modelo a leu. Cada execução registra as skills que ela
realmente usou, pelo id da skill: se o modelo abriu uma com
`read_skill`, e quantos dos arquivos dela ele leu com `read_skill_resource`.
Uma execução registra isso como quer que termine, inclusive uma que falhou depois de abrir a
skill. Uma skill que um delegado usou é registrada na execução que delegou, sob o
próprio agente do delegado, porque a resposta que uma pessoa avaliou é a dessa execução.

Uma chamada de ferramenta que referencia um caminho na pasta da skill no workspace, como
`cat /workspace/skills/refund-policy/SKILL.md`, é contada à parte como uso provável.
Listar a pasta não é contado. Um caminho que um shell monta, um glob sobre várias
skills, ou um script que lê o próprio arquivo não é reconhecido.

`GET /api/v1/skills/{id}/usage?days=30` retorna, por agente, quantas execuções usaram a
skill nessa janela, com a versão servida a cada uma e a contagem de cada
dia UTC da janela, zeros incluídos. Execuções de avaliações e do
painel de teste do Builder ficam de fora. Os números são lidos das execuções, então precisam de
`runs:view`; um agente que quem chama não pode ver é contado, nunca nomeado.

Execuções de antes de isso ser registrado dizem "usage unknown" (uso desconhecido), o que não é o mesmo que
"not used" (não usada). Quando uma skill é melhorada, sua evidência vem apenas de execuções que a usaram,
e as execuções avaliadas negativamente ou com falha que podem tê-la usado contam à parte como desconhecidas.

## Em um workspace, uma skill também são arquivos { #in-a-workspace-a-skill-is-also-files }

Um agente que tem tanto skills quanto um
[workspace](reference/capabilities.md#files-shell) recebe cada skill escrita nele
também:

```
/workspace/skills/<name>/SKILL.md      the body, with its name and description
/workspace/skills/<name>/<resource>    each resource, beside it
```

É isso que torna útil o script de uma skill. Uma skill cujo recurso é
`reconcile.py` antes era entregue ao modelo como texto que ele podia citar e não
executar, enquanto o mesmo agente tinha `execute` a uma chamada de ferramenta de distância. No disco, ele executa.

!!! note "Não existe `run_skill_script`"

    O próprio `execute` da sandbox já carrega as regras de permissão do workspace
    e os tetos do operador. Uma segunda maneira de executar coisas seria um segundo conjunto
    de regras para errar.

## Um agente pode propor uma alteração; uma pessoa a faz { #an-agent-can-propose-a-change-a-person-makes-it }

Esses arquivos são graváveis, e o que o agente escreve **não** é aplicado.

Uma skill são instruções que cada agente vinculado a ela segue em cada execução. Um agente que
pudesse editar uma diretamente poderia reescrever o que outro agente faz, dentro de uma
conversa que ninguém está revisando, e o próximo leitor não teria como distinguir uma
melhoria ponderada de uma alucinada.

Então uma escrita se torna uma **proposta**, e ela aparece acima da lista na página Skills
para qualquer pessoa que possa editar aquela skill. Uma proposta de uma nova skill aparece para qualquer pessoa
que detenha `skills:create`. Ninguém mais pode listá-la ou abri-la:

- **Revisar** abre as instruções propostas, a comparação delas com a skill atual
  e os arquivos de referência. **Aplicar update** (Aplicar atualização) salva a próxima versão imediatamente.
  Agentes que seguem essa linha a usam em sua próxima execução. A avaliação é opcional;
  perguntas de teste faltantes não bloqueiam a aplicação de uma proposta.
- **Test before applying (optional)** (Testar antes de aplicar (opcional)) executa a alteração nos agentes de sua linha.
  O resultado mostra regressões e quaisquer agentes que não puderam ser verificados antes
  da decisão final. Veja [Verificar uma alteração em cada agente](#checking-a-change-on-every-agent).
- **Descartar** mantém o registro. Um agente propondo a mesma edição repetidamente está
  dizendo algo a alguém sobre a skill, e uma linha apagada torna isso
  invisível.

!!! warning "Uma decisão sobre uma proposta é final"

    Aplicar duas vezes salvaria uma segunda versão de um corpo já armazenado, e
    descartar algo aplicado diria a um leitor que aquilo nunca entrou.

A proposta carrega o **corpo inteiro** em vez de um diff, então um revisor semanas
depois está comparando duas versões completas, em vez de aplicar um patch em algum lugar para onde ele
nunca deveria ir.

Duas coisas são recusadas em vez de adivinhadas: um diretório que o agente criou sem
nenhum `SKILL.md` nele, e um cujo frontmatter ele bagunçou. E um recurso _apagado_
deliberadamente não é uma alteração, porque um arquivo que o modelo nunca tocou e um que ele
pretendia apagar deixam a mesma ausência.

Três turnos de uma conversa refinando a mesma skill deixam **uma** proposta, não
três. Um revisor a quem se faz a mesma pergunta três vezes recebeu mais trabalho
em vez de mais informação.

Uma alteração registra a versão da skill contra a qual foi escrita: para uma execução, a
versão que essa execução recebeu, e um turno posterior que reescreve a alteração registra a sua
própria. Aplicar a recusa uma vez que alguém tenha alterado a skill desde então, então uma edição feita
enquanto a alteração aguardava não é sobrescrita. Compare as duas e edite a skill à
mão, ou peça de novo.

O [assistente de autoria](authoring.md#skills) propõe alterações de skill da mesma forma,
com sua justificativa e as execuções por trás dela, e aplicar as recusa da mesma forma.

Cada alteração diz quais versões publicadas de agentes leem a skill, quais conjuntos de avaliação
aplicá-la enfileira e quais proteções a verificam apenas na próxima promoção.
Aplicar avisa os proprietários desses agentes. Uma decisão registra a versão da alteração
que você leu: uma alteração reescrita desde então — por um turno posterior ou uma nova requisição — é
recusada com "The proposal changed since you opened it" (A proposta mudou desde que você a abriu), e de duas decisões
tomadas ao mesmo tempo só uma conta. Uma skill que o agente escreveu do nada ainda não tem agentes,
então **Aplicar** a cria na hora.

Propostas de workspace usam os mesmos limites de metadados que skills armazenadas: um nome de
1–64 caracteres e uma descrição de até 500 caracteres. Uma alteração fora desses
limites é pulada com um aviso; seus arquivos originais do workspace permanecem intactos. Um
arquivo que o workspace lista mas não pode ler fica de fora com um aviso, e as
alterações das outras skills ainda voltam.
Escritas de proposta executam em um savepoint, então uma proposta recusada não pode reverter o
turno nem impedir que seu status e gasto sejam registrados.

## Verificar uma alteração em cada agente { #checking-a-change-on-every-agent }

Uma skill é compartilhada, então uma alteração é julgada em cada agente que a leria: em
main, os agentes que seguem a versão mais nova de main; em um fork, os agentes desse fork.
Agentes fixados em uma versão mais antiga e os agentes de outros forks não são executados — a
alteração não os alcança. A versão publicada de cada agente responde às suas perguntas
duas vezes, com a skill como ela é e com a alteração, e nada mais difere.

Propostas de workspace, propostas do assistente e
[atualizações da biblioteca](#getting-skills-into-an-organization) podem ser revisadas e aplicadas
sem essa verificação opcional. Aplicar ainda verifica o acesso de edição, a revisão da proposta
e a versão da skill na qual ela se baseou. Quando você escolhe avaliar uma
alteração, o resultado da verificação e seus requisitos de reconhecimento ou fixação governam
a aplicação por meio dessa verificação.

### O que ela pergunta { #what-a-check-asks }

Primeiro as próprias **perguntas de teste** da skill, o mesmo conjunto em cada agente. Cada skill
tem um conjunto, iniciado na página da skill sob **Test questions** (Perguntas de teste) — a partir de respostas recentes
que carregaram a skill, ou vazio — ou pela API,
`POST /api/v1/skills/{id}/test-set`, ou com **Add test questions** (Adicionar perguntas de teste) ao lado de um agente que o
[Improve](#improving-a-skill) não pôde verificar, e editado como qualquer outro
[conjunto de dados (dataset)](datasets.md), que Datasets (Conjuntos de dados) marca como sendo da skill. O conjunto recebe o nome
da skill, numerado quando um conjunto de dados já tem esse nome — um que uma skill apagada
de mesmo nome deixou para trás, digamos.

Um juiz avaliador avalia o conjunto, comparando cada resposta com aquela que as pessoas avaliaram positivamente. Feita
a partir de respostas recentes, cada pergunta é feita uma vez: uma resposta que alguém avaliou vence
uma que só falhou, então uma pergunta nunca pede uma resposta e a proíbe
também.

Depois as próprias perguntas do agente, do conjunto de dados no qual sua mais nova
[sessão de Improve](authoring.md#the-improve-wizard) mede quando esse conjunto de dados
o testa, e caso contrário o primeiro conjunto de dados que o testa. Um conjunto de holdout (conjunto reservado) para uma medição final
assim nunca é perguntado por uma verificação de skill enquanto o agente melhora em outro.

- **Quick** (Rápida), o padrão: quatro perguntas do conjunto de dados do agente — mais quando as
  próprias perguntas de holdout da skill são poucas demais para as cinco de que um resultado precisa — cuja
  resposta mais nova carregou a skill — as que compartilham mais palavras com as linhas que a
  alteração toca. Um agente sem nenhuma é verificado apenas no conjunto da skill, e sua
  linha diz isso. Um agente que as perguntas da skill mostram pior não recebe suas próprias perguntas, e
  sua linha diz que elas não foram perguntadas.
- **Thorough** (Minuciosa): o conjunto de dados inteiro do agente, perguntado mesmo quando as perguntas da skill
  mostraram o agente pior, então sua linha diz onde a alteração o quebrou. Uma alteração na
  descrição da skill
  é sempre minuciosa, porque a descrição decide quando cada agente abre
  a skill.

!!! note "As perguntas da skill dizem o que a skill deve fazer"

    Elas são avaliadas da mesma forma em cada agente, então pegam uma alteração que
    quebra a própria regra da skill. Uma alteração que prejudica um agente por causa da própria
    situação desse agente aparece em suas próprias perguntas. E uma alteração deliberada de
    regra falha em cada pergunta que ainda espera a resposta antiga: atualize as perguntas de
    teste primeiro.

Um conjunto de perguntas que nada pode avaliar, ou cujas perguntas vêm todas das
conversas das quais a alteração foi aprendida, fica de fora para esse agente, e o
restante ainda é perguntado. Um agente sem nada restante para perguntar é desconhecido, com esse
motivo. Cada conjunto conta apenas as perguntas que ele faz, e uma amostra rápida nunca
escolhe uma dessas conversas. Quando uma sessão de Improve não tem nenhum agente restante com
uma pergunta além de sua própria evidência, o passo é recusado antes de começar, com
o conjunto de dados ao qual adicionar outras perguntas.

### A regra { #the-rule }

- Nenhum agente pode ficar **pior**, por uma regressão que suas novas perguntas confirmaram.
- Pelo menos um agente precisa ficar **melhor**.
- Uma diferença que a verificação não pôde confirmar está **dentro do ruído**: um aviso, não um
  bloqueio.
- Um agente para o qual nenhuma pergunta inteira mudou, mas com um critério que suas novas perguntas
  confirmaram melhor e nenhum pior, está **melhor nos critérios**; um com um
  critério confirmado pior está **pior nos critérios**. Nenhum dos dois move a regra
  acima, que trata de perguntas inteiras: eles contam com os agentes melhores e os
  piores na barra, e os detalhes do agente listam cada
  [família](evals.md#a-flip-is-confirmed-before-it-counts) de critérios com suas
  aprovações antes e depois — a verificação de cada caso de uma coisa em uma linha — ou cada
  critério, para um agente verificado antes de as famílias serem mantidas.
- Um agente que não pôde ser verificado — sem perguntas, perguntas que nada pode avaliar
  ou todas tiradas das próprias conversas da alteração, sem acesso, sem orçamento restante, sem
  versão publicada, uma execução que falhou, uma verificação que foi parada — é
  **desconhecido**, e uma pessoa o reconhece antes de aplicar. Também o é um cujas execuções
  avaliaram cada resposta em menos perguntas de holdout do que um resultado precisa: sua linha
  diz quantas saíram melhores e piores, e que são poucas demais para ter certeza.
- Um agente cujas próprias perguntas não terminaram — sua execução falhou ou foi
  parada, foi recusada, ou a verificação expirou — depois que as perguntas da skill
  confirmaram uma regressão permanece **pior**: a alteração ainda precisa ser fixada ou
  desviada em fork ao redor dele. Um no qual as perguntas da skill não confirmaram uma regressão é
  **desconhecido**: sua linha diz que suas próprias perguntas não terminaram e que as da skill
  não confirmaram uma regressão — ou, quando elas não puderam começar, por quê — e seus detalhes
  mantêm a que as perguntas da skill chegaram, então reconhecê-lo é uma decisão tomada
  sobre meia verificação.

Uma verificação em que nenhum agente pode ser verificado ainda começa, e termina na hora com
cada agente desconhecido, para uma pessoa reconhecer. O diálogo diz isso antes do
início e oferece as perguntas de teste da skill, ou a avaliação que falta às suas perguntas. Uma
alteração em uma linha que nenhum agente lê passa na hora: ela não alcança ninguém, e a verificação diz que não havia ninguém para
verificar.

Um agente é julgado uma vez, nas perguntas de holdout de todos os seus estágios juntas: um
resultado precisa de cinco delas para o agente, não cinco por estágio, e uma regressão que um
estágio confirmou por si só conta, seja o que for que o outro encontrou. Cada pergunta do conjunto da skill é de holdout — sua parcela de holdout permanece em um, e uma pergunta adicionada
a ele é de holdout de qualquer forma — e uma verificação rápida amostra apenas as perguntas de holdout do agente.

Uma verificação envia suas regressões confirmadas, e as respostas que o juiz avaliador não pôde
avaliar, para a [fila de revisão](datasets.md#review), cada uma marcada como uma resposta dada
com a alteração proposta, e nunca no lugar de uma resposta já aguardando naquela
pergunta. O veredito de uma pessoa ali sobre uma resposta que uma verificação avaliou
julga esse agente de novo: suas contagens, o veredito da verificação e o resultado da
tentativa de Improve que a verificação mediu seguem o veredito.

O veredito é sobre aquela única
resposta; as novas perguntas mantêm suas próprias avaliações, então uma regressão que elas confirmaram permanece.
Um agente ao qual uma verificação rápida não fez suas próprias perguntas, uma vez que as da skill o mostraram
pior, é desconhecido quando essa regressão é retirada. Uma verificação decidida mantém sua
decisão, e um agente que a verificação não pôde executar permanece desconhecido.

A parcela de cada agente são suas próprias execuções de avaliação, faturadas a esse agente. A estimativa fornece
um preço, mais provável e no máximo, e referencia antes do início os agentes cujo
orçamento não pode cobri-lo. Iniciar a mesma verificação de novo enquanto ela executa retorna essa
verificação, então ela nunca é paga duas vezes. Iniciar precisa de `runs:view` e acesso de edição à skill.
Um agente que você não pode executar não é executado, e um que você não pode ver é uma contagem, nunca um
nome.

### Quando um agente ficou pior { #when-an-agent-got-worse }

**Check on agents** (Verificar nos agentes) sob Skills precifica a verificação, a executa, mostra o resultado de cada agente
e então oferece exatamente o que a verificação permite. Enquanto ela executa, uma barra conta os
agentes concluídos. Cada agente então abre para o que ela corrigiu e quebrou, estágio por estágio, com
um link para a execução de cada estágio; a página dessa execução diz que ela é um estágio da verificação e
faz link de volta para ela. Você pode fechar o diálogo: a página da skill então mostra **Check
running** (Verificação em execução), e **Show** (Mostrar) abre a verificação de novo, até você decidi-la. O
Histórico da skill lista as verificações da linha, mais novas primeiro, com o que cada uma encontrou e o que foi
feito com ela, e **Detalhes** abre uma. Uma verificação que uma
[sessão de Improve](#improving-a-skill) iniciou é decidida nessa sessão, e Check
on agents faz link para lá em vez disso.

**Back to editing** (Voltar a editar) leva o texto verificado de volta ao editor — aquele em que ele foi
escrito, ou um novo aberto a partir de Show ou Detalhes na própria linha da verificação — então
nada digitado se perde, e salvá-lo é recusado uma vez que a linha tenha uma versão mais nova
do que aquela na qual ele foi verificado; a verificação de uma
proposta oferece **Improve further** (Melhorar mais) em vez disso, que inicia uma sessão. Em
main uma pessoa ainda pode:

- **aplicá-la e manter os agentes piores onde eles estão** — cada um é fixado, como uma nova
  versão publicada, na versão que ele lê agora, antes que a alteração entre no ar, então
  nenhum deles a serve nem uma vez. Fixar precisa publicar cada um deles, e um
  ambiente que aguarda promoção precisa receber a versão fixada primeiro;
- **fazer um fork**, deixando main como ela é — oferecido seja qual for o resultado, no
  diálogo da verificação, no passo Aceitar do [Improve](#improving-a-skill), ou pela API,
  `POST /api/v1/skills/{id}/checks/{check_id}/fork`. Os agentes que ela ajudou passam para o fork, a menos que você escolha outros com `agent_ids`; uma lista vazia não move nenhum, e
  um agente que lê a skill por meio de um especialista é movido em seu Builder;
- **descartá-la**, após uma confirmação: uma verificação descartada não pode ser decidida de novo,
  e seu registro permanece no Histórico.

Em um fork, só melhorar mais e descartar permanecem: uma fixação referencia uma versão de main,
e um fork nunca começa de outro fork. Uma verificação recusa aplicar
uma vez que a linha tenha uma versão mais nova, ou um agente tenha começado a segui-la, já que ela
não mediu nenhum dos dois.

## Versões e forks { #versions-and-forks }

Cada alteração salva em uma skill faz uma nova versão, e uma versão nunca é alterada
depois. Editar o texto ou a descrição faz uma, e também adicionar,
alterar ou remover um arquivo, uma atualização da biblioteca e uma alteração aplicada do
workspace de um agente ou do [assistente de autoria](authoring.md#skills), e uma
atualização do [GitHub](#following-github). Uma nova categoria sozinha não faz, porque nenhum
agente a lê.

**Histórico** na página da skill lista as versões, mais novas primeiro. Cada uma diz o que
a fez (`backfill`, `created`, `edit`, `resources`, `library`, `workspace`,
`improve`, `restore`, `catch_up`, `from_fork` ou `github`) e quando, e quem a salvou para um leitor que pode ver os
membros da organização. Uma versão mantém seus arquivos como eles eram, então alterar um arquivo
depois não altera uma versão anterior.

Uma skill que existia antes das versões tem uma versão, v1: o texto e os arquivos que ela
tinha quando o versionamento começou. Nada antes disso foi registrado.

**Restaurar** traz uma versão anterior de volta como uma nova versão, então o histórico permanece
completo, e a nova versão diz de qual ela veio.

Uma edição é salva contra a versão que o editor leu. Se alguém salvou uma versão mais nova
nesse meio-tempo, a edição é recusada em vez de sobrescrevê-la.

### Forks { #forks }

Um fork é uma linha nomeada de uma skill que começa de uma versão de main. Ele tem suas próprias
versões e sua própria versão mais recente, então uma skill pode mudar para alguns agentes enquanto
main permanece como ela é. Até ele ter uma versão própria, um fork serve a versão de main
da qual ele começou.

- Um fork começa apenas de main. Um fork de um fork é recusado, então a árvore tem um
  nível de profundidade.
- O nome de um fork é único dentro de sua skill, forks arquivados incluídos.
- Os arquivos de um fork são os arquivos da versão da qual ele foi feito. Arquivos são editados
  apenas em main, e chegam a um fork quando ele se atualiza.
- **Archive** (Arquivar) para um fork de receber novas versões. Ele mantém suas versões e
  nunca é apagado. Um fork que nenhuma execução leu por 30 dias é oferecido para arquivamento;
  nada é arquivado automaticamente. Uma versão mais antiga de um agente que ainda lê
  um fork arquivado não é promovida a um ambiente: mova o agente para outra
  versão, e promova a versão que publica.

### Qual versão um agente lê { #which-version-an-agent-reads }

Cada agente lê uma skill vinculada de uma de três maneiras:

| Estado | O que ele lê |
|---|---|
| Main | A versão mais nova de main. Isso é cada agente que não referencia outra |
| Pinned (Fixado) | Uma versão de main, até alguém movê-la |
| Fork | A versão mais nova de um fork |

A escolha faz parte da spec do agente, em `skill_bindings`, então ela é publicada,
promovida entre ambientes e exportada com o restante do agente. Uma spec
sem o campo lê main para cada skill, que é o que cada agente fazia antes de
as skills terem versões. Publicar recusa uma versão que a linha principal da skill não tem,
um fork de outra skill, um fork arquivado e qualquer coisa de outra organização.
Cada execução registra as versões de skill que ela serviu, inclusive as de seus especialistas inline.

Uma nova versão chega apenas aos agentes em sua linha. Uma nova versão de main chega aos
agentes em main, e uma nova versão de fork, os agentes desse fork: seus conjuntos de avaliação executam,
a alteração lista os ambientes em que ela entra no ar, e seus proprietários são avisados. Um
agente fixado não é atingido por nenhuma das duas.

**Os agentes da skill** são aqueles que a executam: uma versão que um de seus ambientes
serve a vincula, ele próprio ou por meio de um especialista inline. Um agente e cada um de seus
especialistas leem a skill à sua própria maneira, então cada um é uma linha: a página a lista com
a versão que ele lê, quantas versões de main ele está atrás, e qualquer ambiente que
a leia de forma diferente. Um agente que vincula a skill apenas em seu rascunho é listado como
tal. Agentes que você não pode ver são contados, não nomeados. Atraso em relação a main conta as versões de main
depois dela que mudaram o que a skill diz: restaurar o mesmo texto de novo não é
nenhuma alteração, e main de volta ao texto que ele lê está atrás por nenhuma.

**Change version** (Alterar versão) move um agente para main, uma versão de main ou um fork, e isso é uma
alteração no agente. Se o agente usa a skill ele próprio é lido de seu rascunho,
como o Builder o mostra; uma skill que apenas um de seus especialistas vincula é alterada no
Builder. Com permissão para publicá-lo, a spec publicada mais nova do agente com apenas
aquele vínculo alterado entra no ar como sua próxima versão, e os ambientes acompanham suas regras habituais de seguir e promoção. O rascunho recebe a mesma alteração e mantém suas
outras edições inacabadas, que não entram no ar. Com permissão apenas para editar o agente,
para um agente nunca publicado, ou para um cuja versão publicada ainda não vincula
a skill, a alteração aguarda no rascunho, e apenas o novo vínculo é verificado. Um
Builder já aberto no agente não vê a alteração até ser recarregado, e
salvá-lo antes disso coloca o vínculo antigo de volta.

**Behind main** (Atrás de main). Main avançar não move um agente fixado nem um fork: nada
se atualiza por si só, porque se atualizar custa uma verificação nos agentes que ele move.
`GET /api/v1/skills/behind-main` lista os agentes fixados e os forks que main
ultrapassou, em toda a organização, mais atrasados primeiro. Um agente fixado é
listado pelo que seu ambiente padrão serve, e um fork apenas enquanto um agente
o lê. Skills que você não pode visualizar ficam de fora, e agentes fixados que você não pode ver
são contados, não nomeados.

**Return to main** (Voltar para main) move os agentes de um fork de volta para a versão mais nova de main, todos eles
ou os que você escolher, cada um como Change version o move. Um que não pode ser movido
permanece no fork com o motivo. Uma vez que ninguém lê o fork, ele é arquivado. Um
agente cujo ambiente aguarda uma promoção ainda lê o fork até ser
promovido, então o fork permanece até lá. Na página da skill, um fork sem versão de
própria a oferece, e diz depois quem foi atualizado e quem ficou.

**Update to main** (Atualizar para main). Um agente fixado atrás de main é movido para cima com uma verificação primeiro:
`POST /api/v1/skills/{id}/agents/{agent_id}/update-check` pergunta a esse único agente, em suas
próprias perguntas e nas da skill, com a versão na qual ele permanece e com a versão mais nova de main
e seus arquivos, faturado ao agente; `…/update-check/estimate` precifica isso
primeiro. A verificação precisa de permissão para editar a skill e para ler execuções. Ela é aceita
movendo o agente: `PUT …/agents/{agent_id}/binding` com `state: main` e seu
`check_id`. Esse movimento é recusado quando a versão mais nova tornou o agente pior, quando um
resultado que não pôde ser medido não é reconhecido (`acknowledge_unknown`), e
quando o agente foi publicado de novo ou main avançou desde a verificação; ele fecha a
verificação e marca o agente como verificado naquela versão. Mover um agente sem uma verificação
continua possível, como qualquer alteração de versão é: o agente então lê "unknown" (desconhecido) em sua
nova versão, e a pessoa que o moveu responde por isso. Na página da skill,
**Change version** oferece **Check first** (Verificar primeiro) exatamente para esse movimento: ele executa a verificação
e volta com seu resultado, que o movimento então carrega.

**Catch up a fork** (Atualizar um fork). As alterações de main chegam a um fork em uma sessão. Na página da skill,
um fork que a página mostra oferece **Catch up** (Atualizar) enquanto main o ultrapassou e **Move
to main** (Mover para main) uma vez que ele tenha uma versão própria, e o cartão do painel lista os forks
que main deixou para trás. Pela API:
`POST /api/v1/skills/{id}/forks/{fork_id}/catch-up`, precificado primeiro por
`…/catch-up/estimate`. A sessão mescla três versões: a versão de main na qual o fork
se baseia, a mais nova do fork e a mais nova de main. Uma parte que só um lado alterou
recebe o texto desse lado, e uma parte que ambos alteraram da mesma forma é recebida uma vez. Uma parte
que eles alteraram de forma diferente é um conflito, e o modelo propõe um texto para ela. Em
**Alterações** uma pessoa pode reescrever qualquer parte, inclusive a do modelo
(`GET …/improvements/{run_id}/merge`, depois `PATCH …/merge/description` ou
`…/merge/parts/{index}`). Para um arquivo que ambos os lados alteraram de forma diferente, uma pessoa mantém
um lado (`PATCH …/merge/files`); o modelo nunca escreve um arquivo. Cada arquivo lista
a descrição e o tamanho que cada lado lhe dá, e abre para o que cada lado alterou
contra a versão da qual ambos partiram, lido da versão desse lado
(`GET …/versions/{version_id}/resources/{name}`). Um arquivo acima de 200 KB, ou um que não é
texto, é oferecido como um download de cada lado em vez disso. A verificação começa
apenas quando nada resta por resolver. Ela pergunta aos agentes do fork sobre a mesclagem e,
a menos que `main_alone` seja desligado quando a verificação é precificada em Alterações, sobre a mais nova de main
sozinha. Essa segunda verificação diz se o fork ainda é necessário, e a
estimativa a precifica em uma linha própria (`main_alone_usd`). Ela é pulada quando a
mesclagem já é a mais nova de main de qualquer forma.
Aceitar faz uma versão de fork (`catch_up`) que referencia a versão de main que ela incorporou.
Daí em diante o fork se baseia naquela versão de main, então ele não está mais atrás.
Quando main sozinha não tornou nenhum agente pior, o resultado também oferece descartar o fork e
devolver seus agentes para main; agentes nos quais main sozinha não pôde ser verificada só vão uma vez que você
os reconheça (`acknowledge_unknown`).

**Move a fork to main** (Mover um fork para main). A mesma mesclagem vai na outra direção em
`…/forks/{fork_id}/to-main`. A verificação pergunta aos agentes de main, pela
[regra](#the-rule) para cada alteração em main. Aceitar faz uma versão de main
(`from_fork`) que referencia a versão de fork que ela incorporou, arquivos incluídos. Os agentes do fork
podem então voltar para main.

Ambos são recusados (400) quando o fork está arquivado, e (409) quando ele não tem versão
própria (seus agentes voltam para main em vez disso) ou quando a mesclagem não mudaria nada. Eles
também são recusados (422) quando um texto é longo demais ou repete suas linhas com frequência demais para ser
mesclado linha por linha em tempo razoável; as alterações são então trazidas à mão.
Aceitar é recusado uma vez que main ou o fork tenha uma versão mais nova do que a mesclagem
leu, e uma sessão cujas linhas avançaram enquanto ela aguardava termina como desatualizada: inicie uma nova
para incluir a versão mais nova.

### Apagar uma skill { #deleting-a-skill }

Uma skill que um agente usa não pode ser apagada. Isso é uma skill vinculada pelo rascunho de um agente
ativo, ou por uma versão que um de seus ambientes serve, a do próprio agente
ou a de um especialista inline. A recusa informa os agentes que você pode ver e conta os
outros. Uma skill que ninguém usa é apagada com suas versões e forks.

Você também pode removê-la desses agentes e apagá-la em um passo
(`DELETE /api/v1/skills/{id}?remove_from_agents=true`). Cada agente perde a skill
de seu rascunho, ele próprio e em cada especialista inline. Se um ambiente que
segue publicações serve uma versão que a usa, a versão publicada mais nova do agente
é publicada de novo sem ela, como Change version faz.

Ou cada agente a perde e a skill é apagada, ou nada muda. Toda a
requisição é recusada, referenciando os agentes, quando:

- um agente que a usa está oculto de você;
- você não pode editar um deles, ou não pode publicar um que precisa ser publicado;
- um ambiente que aguarda promoção serve uma versão que a usa. Só uma
  promoção move um ambiente assim, e essa é a decisão de seu proprietário.

Uma [chave de API da organização](api.md#organization-api-keys) tem acesso às versões, os
forks e os agentes de uma skill, como a tabela abaixo lista.

Verificações (`…/checks…` e `…/update-check`), o conjunto de teste (`…/test-set`), e sessões de Improve, atualizações e
movimentos para main com suas mesclagens respondem apenas a uma pessoa que entrou, ou ao Architect ou a
um cliente MCP agindo por uma; propostas de alteração (`/api/v1/skill-changes`) respondem apenas
a uma pessoa no console. Uma chave recebe `403` "API keys are not accepted on this
endpoint" (Chaves de API não são aceitas neste endpoint): cada um gasta em nome de alguém ou termina em uma decisão que cabe a ela
tomar.

| Rota | O que ela faz |
|---|---|
| `GET /api/v1/skills/{id}/versions` | As versões de main, ou de um fork com `?fork_id=`, mais novas primeiro |
| `GET /api/v1/skills/{id}/versions/{version_id}` | Uma versão, com seu texto e sua lista de arquivos, cada um com seu SHA-256 |
| `GET /api/v1/skills/{id}/versions/{version_id}/resources/{name}` | Um arquivo como aquela versão o tinha |
| `POST /api/v1/skills/{id}/versions` | Salva uma edição em main ou em um fork, contra `base_version_id` |
| `POST /api/v1/skills/{id}/versions/{version_id}/restore` | Restaura uma versão em sua própria linha |
| `GET`, `POST /api/v1/skills/{id}/forks` | Lista forks, ou inicia um a partir de uma versão de main |
| `PATCH /api/v1/skills/{id}/forks/{fork_id}`, `POST …/archive` | Renomeia um fork, ou o arquiva |
| `GET /api/v1/skills/{id}/agents` | Os agentes da skill, a versão que cada um lê, e quantos estão ocultos |
| `PUT /api/v1/skills/{id}/agents/{agent_id}/binding` | Move um agente para main, uma versão de main ou um fork |
| `GET /api/v1/skills/behind-main` | Agentes fixados e forks que main ultrapassou, em toda a organização |
| `POST /api/v1/skills/{id}/forks/{fork_id}/return-to-main` | Move os agentes de um fork de volta para main, e arquiva o fork uma vez que ninguém o leia |
| `POST /api/v1/skills/{id}/agents/{agent_id}/update-check`, `…/estimate` | Verifica a versão mais nova de main em um agente fixado, ou precifica essa verificação |
| `POST /api/v1/skills/{id}/improvements/estimate`, `POST /api/v1/skills/{id}/improvements` | Precifica e inicia uma sessão de Improve em main ou em um fork |
| `POST /api/v1/skills/{id}/improvements/{session_id}/apply`, `…/fork`, `…/discard` | Aplica o resultado de uma sessão, com ou sem fixar os agentes piores, faz fork dele para os agentes escolhidos, ou o descarta |
| `POST /api/v1/skills/{id}/improvements/{session_id}/recheck` | Verifica um resultado de novo na linha como ela está agora |
| `GET /api/v1/skill-improvements/awaiting` | As sessões de skill aguardando uma pessoa |
| `GET /api/v1/skill-checks/awaiting` | As verificações que uma pessoa iniciou, ainda executando ou aguardando uma decisão, em skills que quem chama pode editar |

## Colocar skills em uma organização { #getting-skills-into-an-organization }

**Escreva uma.** Skills → New (Nova), na interface. Esse é o caminho normal.

**A biblioteca incorporada chega automaticamente.** Novas organizações recebem a
biblioteca inteira, inclusive procedimentos de construção da plataforma, trabalho durável, pesquisa,
design visual, Apps e skills de apresentação. A página Skills marca essas cópias
`built-in` (integrada). Elas são skills comuns de propriedade da organização, não links de registro remoto.

O selo `built-in` também identifica cópias instaladas da galeria de skills distribuída, inclusive skills anexadas pelos agentes iniciais. Ele descreve sua origem distribuída, não se a organização as instalou automaticamente. A instalação da galeria continua opcional (opt-in) e personalizações existentes continuam editáveis.

Instalações existentes recebem novas integradas quando seus agentes distribuídos se atualizam
ao abrir o console; criar um agente a partir do inicial padrão também realiza
essa sincronização. Nenhum comando de seed manual é necessário. Cópias intocadas são
atualizadas com seus recursos; cópias editadas ou diferentes não rastreadas permanecem inalteradas.
Recibos de instalação preservam o apagamento deliberado, então a atualização automática não
restaura skills aposentadas. O comando de seed explícito pode restaurá-las quando solicitado.
A própria listagem de skills continua somente leitura.

A página de skills também marca as skills que o [AI Architect](console.md) vincula com um
selo `Architect`, porque editar uma muda como o Architect trabalha.

AgenticOS, Architect e novos agentes padrão vinculam as skills da plataforma por padrão:
`platform-agents`, `platform-workflows`, `platform-automation`, `durable-work`, `document-production`, `research-and-evidence`.

As opcionais `platform-tables`, `platform-context`, `platform-skills` e os guias de API da galeria continuam disponíveis na biblioteca, mas não são mais vínculos padrão. Leituras e edições MCP comuns não exigem carregar uma skill. As descrições atuais das ferramentas detêm nomes de operação, parâmetros e permissões; as skills adicionam julgamento de design e métodos de verificação. Receitas visuais detalhadas são recursos carregados apenas quando necessário.

Eles também vinculam os procedimentos de App, visuais e de apresentação, inclusive linha narrativa
e revisão. As skills carregam progressivamente: nomes e descrições primeiro, corpos e
recursos apenas quando relevantes. Skills ensinam métodos; elas não concedem ferramentas,
contas nem um compilador local. O Architect também vem com ferramentas de Apps e Charts (Gráficos).

A atualização do agente padrão preserva campos personalizados independentemente, inclusive prompt,
ferramentas e vínculos de skill. Alterar apenas um modelo não impede que os padrões restantes
intocados se atualizem. Novos padrões se aplicam a agentes recém-criados;
agentes existentes de autoria do usuário não são reescritos.

O MCP da plataforma pode descobrir/criar/editar arquivos de Context (Contexto), vincular seus `context_ids` a
um rascunho de agente, e ler/editar skills ou adicionar recursos de texto. Context suporta
`inject` para material de prompt permanente e `link` para leitura sob demanda. Editar um
arquivo vinculado entra em vigor na próxima execução; alterar um vínculo de rascunho ainda exige
publicação. Escritas de recurso mantêm permissões normais e travas de aprovação.

Editar uma
skill, adicionar um recurso a ela e editar um arquivo de Context sempre perguntam à pessoa
primeiro: cada agente na linha da skill, ou vinculado ao arquivo, lê a alteração em
sua próxima execução. Um vínculo pode definir editar uma skill ou um arquivo de Context para executar livremente
em uma conversa com a pessoa ([como](mcp.md)); o AgenticOS o faz, e confirma
no chat primeiro, a menos que a pessoa tenha pedido claramente aquela alteração.

A skill de produção de documentos inclui fontes iniciais LaTeX e um procedimento de
compilação/renderização. Apps HTML e decks de navegador continuam distintos de PDF compilado ou
arquivos PPTX editáveis. O agente precisa verificar o compilador, o gerador e o
renderizador reais disponíveis, e relatar honestamente uma construção ou verificação visual faltante.

O comando de seed faz o mesmo a partir de um terminal, para configurações com script:

```bash
uv run agenticos cmd seed-skills                    # every organization
uv run agenticos cmd seed-skills --org <org-id>     # one
uv run agenticos cmd seed-skills --dry-run          # say what would happen, do nothing
uv run agenticos cmd seed-skills --replace          # also overwrite copies edited here
```

Ele instala o que está faltando e **atualiza o que ninguém editou**. Cada cópia
registra de qual versão incorporada ela foi escrita, então quando uma versão melhora uma
skill incorporada, a cópia intocada de uma organização é substituída pela nova —
arquivos e tudo, como uma nova versão, com uma entrada de auditoria `skill.refreshed`. A menos que
agentes a sigam: então a versão incorporada aguarda sob Skills como uma alteração, e
entra no ar uma vez que uma [verificação nesses agentes](#checking-a-change-on-every-agent)
a permita.

Uma cópia editada aqui é deixada exatamente como ela é, então uma política de reembolso editada sobrevive a um
novo seed; `--replace` é a única maneira de assumir a versão incorporada sobre tais edições,
e a entrada de auditoria diz que ela o fez. Uma cópia feita antes de as versões serem registradas e
diferente da incorporada é relatada e mantida intacta também, já que nada pode
dizer se ela foi editada.

O comando imprime o que ele fez com cada skill, e `--dry-run` imprime o mesmo
plano sem escrever.

`e2e/seed.setup.ts` também cria uma pela interface, que é contra o que o conjunto E2E
faz suas asserções.

### A galeria — setenta a mais, e nenhuma delas chega sem convite { #the-gallery-seventy-more-and-none-of-them-arrive-uninvited }

**Skills → Skill gallery** (Galeria de skills) abre um catálogo de skills prontas agrupadas por
setor: saúde, finanças e seguros, comércio eletrônico e impressão sob demanda,
equipes de software, setor público e serviços públicos, serviços jurídicos e profissionais,
manufatura e logística. Dez de cada.

Escolha um setor, depois instale uma skill ou a prateleira inteira. A partir desse momento ela
é uma skill comum que a organização possui e edita, exatamente como uma incorporada.
**Pré-visualizar** lê as instruções de uma skill e os arquivos com que ela vem antes de você
instalá-la, e **Installed** (Instalada) abre a própria cópia da organização.

!!! info "A galeria é opcional (opt-in), e essa é toda a diferença"

    A biblioteca incorporada fica em `app/core/catalog/skills/` e é copiada para
    **cada** organização automaticamente. A galeria fica em
    `app/core/catalog/skill_gallery/` e é copiada para **nenhuma** — ela é lida pelo
    mesmo analisador, a partir de um segundo diretório, e nunca semeada.

    Setenta skills de setor no primeiro diretório teriam sido setenta linhas que
    ninguém pediu, em cada tenant (organização), na próxima implantação.

Instalar uma prateleira onde você já tem uma de suas skills instala o restante e
mantém aquela intacta: um nome existente é pulado em vez de sobrescrito, e
a requisição responde com o que ela instalou, o que ela pulou, e qualquer chave que esta
implantação não distribui.

Adicionar à galeria é o mesmo que adicionar uma skill incorporada — uma pasta com um
`SKILL.md`, sob o setor ao qual ela pertence — com uma regra extra: **seu nome
não deve colidir com uma skill incorporada ou outra skill da galeria,** e ele é o
próprio nome da pasta. A instalação corresponde pelo nome, então uma colisão pularia silenciosamente
para sempre. Um teste lê todas as setenta e falha em qualquer uma das duas.

### Semear cópias { #seeding-copies }

Uma skill semeada é uma skill comum de propriedade da organização, editável a partir do
momento em que a organização existe. Ela é uma **cópia**, não um link.

Isso é deliberado. O ponto de uma skill é que uma liderança de suporte pode corrigir a política de
reembolso sem uma implantação, e um link ativo de volta para a cópia do repositório tiraria
exatamente isso — a organização estaria lendo um arquivo que só um engenheiro pode
alterar.

Editar e apagar são ambos finais da maneira comum. Desabilitar ainda está lá
para uma skill que uma organização quer manter mas não executar — cada agente o respeita —
mas não é mais a única maneira de se livrar de uma integrada.

### Por que a biblioteca é incorporada e não buscada { #why-the-library-is-bundled-and-not-fetched }

Adicionar uma skill à biblioteca distribuída ou à galeria é uma implantação.

Uma organização que quer as skills de outra pessoa
[segue o repositório dela](#following-github), e uma de suas próprias pessoas lê o que
chega. Estas duas chegam a organizações onde ninguém as leu ainda, então cada pasta em
`app/core/catalog/skills/` e `app/core/catalog/skill_gallery/` é a mesma pequena
promessa que o [catálogo MCP](mcp.md#the-catalog) faz: alguém olhou para ela.

## A página de uma skill { #a-skills-page }

Abra uma skill a partir da lista para ver sua página. Ela tem quatro abas.

**Agentes** lista cada agente que usa a skill, e a versão que lhe é servida:

- `v12 · main` — o agente segue main e recebe cada nova versão na hora.
- `v9 · pinned · 3 behind main` — o agente permanece em uma versão de main mais antiga.
- `Fork "Returns" · from v7 · 2 changes` — o agente usa um fork: uma linha de
  versões com alterações próprias, iniciada a partir de uma versão de main.

Um ambiente que serve uma versão diferente é nomeado sob o agente, e um
especialista inline que vincula a skill tem uma linha própria — veja
[Qual versão um agente lê](#which-version-an-agent-reads). Um agente que vincula
a skill apenas em seu rascunho é marcado **Only in the draft** (Só no rascunho) e não segue nenhuma linha.
Agentes que você não pode ver são contados, não nomeados. Os chips acima da tabela mostram
todos, os agentes em main, os fixados, um fork, ou os agentes só em um
rascunho, então suas contagens somam todos. Um fork que você escolhe ali também é a linha
que Histórico lista e Editar salva.

Cada linha diz se uma
[verificação](#checking-a-change-on-every-agent) mediu a versão que o agente serve,
e como ela foi. Uma versão que nenhuma verificação mediu é **unknown** (desconhecida) onde uma alteração chegou
ao agente sem verificação — suas respostas usaram uma versão anterior — e **not checked yet** (ainda não verificada)
onde o agente nunca respondeu com outra.

Sob ela, **Test questions** conta as próprias
[perguntas de teste](#what-a-check-asks) da skill e faz link para o conjunto de dados delas, ou as inicia.
Uma skill que nenhum agente usa oferece **Adicionar a um agente** no lugar da tabela.

Sob a tabela, um leitor que pode visualizar execuções vê com que frequência cada agente abriu a
skill nos últimos 30 dias: um gráfico por dia, sobrepondo os agentes que você escolhe a partir da
lista acima dele, cada um em sua própria cor, depois uma tabela dos carregamentos de cada agente, os
arquivos que ele leu e quando ele usou a skill pela última vez. Execuções de avaliações e do
painel de teste do Builder não são contadas.

**Change version** move um agente para main, para uma versão de main fixada, ou para um fork,
como [Qual versão um agente lê](#which-version-an-agent-reads) descreve: o que
entra no ar, o que aguarda no rascunho, e o que é alterado no Builder. Uma versão
diferente daquela que o agente serve agora, que nenhuma verificação mediu nele e com a qual
ele não respondeu antes, não foi verificada ali, então você confirma isso
primeiro, ou pressiona **Check first** quando o movimento é o de um agente fixado para a versão mais nova de main;
uma que uma verificação mediu diz como ela foi. O diálogo também diz quando o agente pararia de receber novas versões de main, e
data cada versão de main que ele oferece para fixar, com um link para o que ela alterou. O
controle é mostrado a pessoas que podem editar o agente.

**Content** mostra o que a linha escolhida serve agora — sua descrição, instruções
e arquivos — lido sem abrir o editor.

**Histórico** lista as versões da linha escolhida, mais novas primeiro: de onde cada uma veio
(uma edição, uma alteração de arquivo, a biblioteca, o workspace de um agente, Improve ou uma restauração),
quem a fez e quando. **Show changes** (Mostrar alterações) compara a descrição e as instruções
com a versão anterior — para a primeira versão de um fork, sua base em main — e referencia
os arquivos adicionados, removidos ou alterados. **Restaurar** traz uma versão anterior de volta como
a mais nova em sua própria linha, e os agentes que seguem essa linha a recebem na hora. Um
fork numera suas versões a partir de 1 como main, então elas carregam seu nome — "Returns v2" —
e o histórico de main marca a versão da qual cada fork começa.

Sob as versões, um leitor que pode visualizar execuções vê as **sessões de Improve**
da linha: quando cada uma executou e quem a iniciou, como ela terminou — aplicada como uma versão,
um fork, descartada, expirada — e o que ela custou. **Continue** (Continuar) abre uma sessão ainda
aguardando por você; **Open** (Abrir) lê uma concluída. Uma versão que uma sessão aplicou faz link
de volta para ela.

**Editar** salva uma nova versão na linha em tela. Em main, os agentes que seguem
main a recebem na hora; agentes fixados e forks mantêm sua versão. Um texto alterado
não é salvo no primeiro acionamento: o diálogo informa os agentes a que ele chega em sua próxima
execução, e oferece **Check on agents first** (Verificar nos agentes primeiro), que verifica o texto não salvo neles
e o aplica a partir do resultado, ao lado de salvá-lo agora. Se alguém salva a linha
nesse meio-tempo, a verificação é recusada e seu texto permanece no editor. Arquivos e a
categoria pertencem a main, então editar um fork altera apenas sua descrição e
instruções. Restore e Change version são mostrados apenas a pessoas que podem fazer
aquela alteração; qualquer outra pessoa abre a skill somente leitura.

**New fork** (Novo fork) inicia um fork a partir da versão mais nova de main, sob um nome que você lhe dá,
e pode mover agentes para ele na hora, cada um como um Change version. O fork lê o
mesmo que sua base até ser editado.

**Excluir**, ao lado de Editar no cabeçalho da página, apaga a skill com suas versões e
forks. Enquanto agentes a usam, o diálogo os informa. Se você pode alterar cada um
deles, ele oferece **Remove from N agents and delete** (Remover de N agentes e apagar), que os lista de novo para uma
segunda confirmação. Ele então tira a skill de cada agente e a apaga. Se alguns
dos agentes são aqueles que você não pode alterar ou não pode ver, ele diz isso e não oferece nenhum
apagamento: remova a skill desses agentes no Builder primeiro, ou peça a alguém que
pode. Um ambiente que aguarda promoção e ainda serve a skill é nomeado
também, já que só uma promoção o move.

### Melhorar uma skill { #improving-a-skill }

**Melhorar** na página de uma skill abre uma sessão para a linha em tela — main, ou o
fork escolhido nos chips — nos mesmos cinco passos que [melhorar um agente](authoring.md#the-improve-wizard):
Entender, Alterações, Check (Verificar), Result (Resultado) e Aceitar. Ela para para você depois de Entender,
depois de Alterações e no resultado, e não altera nada até você aceitar.

Um passo que não pode executar — seu auxiliar arquivado ou fora de alcance, ou a evidência que lhe
foi entregue sumiu — falha com o motivo na sessão, e **Retry this step
within the spending limit** (Tentar este passo de novo dentro do limite de gasto) o executa de novo, como quem quer que o tente de novo, uma vez que isso seja
corrigido. Um passo além do limite de gasto para em seu orçamento. Nenhum dos dois é perguntado de novo
por si só.

Uma alteração proposta na descrição da skill mostra a descrição antiga e a nova,
como uma alteração em seu texto faz. Uma alteração sem texto para mostrar fica
de fora, e uma escolhida é recusada antes de ser verificada.

Uma sessão aberta a partir do Improve de um agente começa dos problemas que aquela sessão
relatou. Só um problema que cita uma linha da skill afirmando o valor
ou a regra errados leva consigo os critérios do agente; onde a skill é apenas silenciosa, o
problema é conselho, e o agente permanece sujeito àqueles critérios — veja [Quando a
falha está em uma skill](authoring.md#when-the-fault-is-in-a-skill). Um problema
citando uma resposta que a verificação desta sessão avaliará não é entregue, e é
contado em vez disso.

O que uma sessão escreve — o título e o resumo de cada problema, e o texto que ela
propõe — é extraído de cada resposta que a pessoa como quem ela executa pôde ler (seu
iniciador, ou quem quer que tenha dado seu passo mais recente), e todos que podem ler a sessão (`runs:view` e acesso à skill) o leem. Só citações
e nomes de agentes seguem o próprio acesso do leitor: uma citação de um agente que eles
não podem ver, e o nome desse agente, são contados em vez de mostrados.

Seu início diz quantas respostas avaliadas negativamente ou com falha ela lê, e quantos agentes
a linha serve. Ele também diz o que
custa até a primeira proposta e cada tentativa depois dela. O limite de gasto é
preenchido para cobrir a primeira proposta e cada tentativa que a sessão pode fazer, e
limita a sessão inteira. Antes que as alterações
sejam verificadas, Next step (Próximo passo) referencia cada agente da linha no qual a verificação executa, e os
que ela não pode, com o motivo — sem perguntas de teste, sem permissão para executá-lo, sem
orçamento restante, sem versão publicada, ou uma execução que não pôde avaliar cada resposta.
Agentes que você não pode ver são contados.

O resultado abre com uma barra que conta os agentes que saíram melhores, sem
alteração, piores, ou não conhecidos. Sob ela há uma linha para cada agente: melhor, melhor nos
critérios, sem alteração, dentro do ruído, pior nos critérios, pior ou desconhecido, com os agentes a olhar primeiro no topo. Cada linha
tem uma pequena barra das perguntas que ela corrigiu contra as que ela quebrou.

Uma linha inteira abre para seus detalhes, por um clique em qualquer lugar dela ou por Enter ou Space:
para cada conjunto de perguntas que lhe foi feito — o próprio da skill, seu próprio conjunto ou uma amostra dele
— quantas saíram melhores, iguais, piores ou não conhecidas, com um link para aquela
execução, e se ele foi verificado apenas nas perguntas da skill. Uma linha que você
abriu é marcada **Seen** (Vista).

Acima das linhas, **Left to look at** (Restantes para olhar) conta os agentes piores e desconhecidos que você ainda não
abriu. Cada contagem na barra filtra as linhas para seus agentes, uma caixa de busca encontra
um agente pelo nome, e **Only the ones not looked at** (Só os não olhados) oculta aqueles que você abriu.

As linhas são agrupadas por como elas saíram: as piores primeiro, as mais quebradas
no topo, depois as desconhecidas pelo motivo de não poderem ser verificadas — com uma maneira de adicionar
perguntas de teste quando esse é o motivo — depois aquelas ainda sendo verificadas, sem alteração
e melhores. A partir de oito agentes, sem alteração e melhores começam recolhidos, contados até
você abri-los.

O que Aceitar oferece vem do resultado:

- **Ninguém pior** e alguém melhor: aplique-a como a próxima versão da linha.
- **Alguém pior:** aplique-a e mantenha aqueles agentes fixados na versão que eles
  têm, melhore-a mais, ou descarte-a. Em um fork, só melhorar mais e
  descartar são oferecidos, já que um fork não pode ser fixado.
- **Ninguém melhor:** o resultado ainda aguarda sua decisão, oferecendo **Improve
  further** e **Descartar**, e em main **Save as a fork** (Salvar como um fork).
- **Seja qual for o resultado**, em main, **Save as a fork** faz um fork com a
  alteração: nomeie-o e escolha os agentes que passam para ele — os que ela ajudou para
  começar, outros, ou nenhum. Um fork nunca dá origem a outro fork.
- **Agentes desconhecidos** precisam ser reconhecidos antes que qualquer coisa seja aplicada. **Add
  test questions** ao lado deles escreve as próprias perguntas da skill a partir de respostas
  onde agentes a carregaram, então eles podem ser verificados da próxima vez.

Cada decisão registra a verificação que a pessoa revisou — seu `check_id` e
`result_hash`, ou os da verificação de main sozinha para voltar para main — e é recusada
com `409` quando a sessão contém outro resultado, ou uma revisão a julgou de novo:
leia a sessão de novo e revise-a.

Quando a linha recebe uma nova versão, ou seus agentes mudam, depois da verificação, o
resultado não se sustenta mais e oferece **Check again** (Verificar de novo) no lugar de aplicar: as mesmas
alterações escolhidas, medidas na linha como ela está agora, a um preço mostrado primeiro.
Descartar continua oferecido; melhorar mais precisa que as alterações sejam verificadas de novo primeiro. Uma linha que muda enquanto a sessão aguarda em Alterações é precificada de novo: Next step verifica as alterações na versão mais nova.

#### Buscar variantes de uma skill { #searching-variants-of-a-skill }

Uma sessão pode buscar muitas versões do corpo da skill no lugar de uma proposta
por tentativa, como [a sessão de um agente pode](authoring.md#searching-many-variants).
Escolha **Search variants** (Buscar variantes) no início, ou poste `mode: "search"`, configurações de `search`
e um `search_agent_id` opcional para a estimativa e o início. Uma
busca altera apenas o corpo: a descrição e os arquivos permanecem como eles são, então
uma verificação rápida é suficiente.

As próprias perguntas de teste de uma skill são todas de holdout para sua verificação, então a busca aprende
de um agente da linha: o que você escolher, por padrão o que mais usou a skill.
Sua versão publicada, aquela que a verificação executa, responde a cada variante nas
perguntas de treinamento do conjunto de dados que sua verificação usa. As perguntas de holdout desse conjunto de dados, as perguntas de cada outro agente e o conjunto de teste da skill permanecem não vistos até a
verificação.

O início lista cada agente que você pode ver com seus usos e perguntas de treinamento. Um
com menos de dez, que você não pode executar, ou cujo conjunto de dados você não pode executar é listado
com o motivo e não pode ser escolhido; a API responde `422` em `mode` por perguntas
de menos. Um corpo com mais de 60.000 caracteres não pode ser buscado, já que cada
variante reescreve tudo dele; a API responde `400` em `mode`.

A busca executa depois de **Entender**, então a sessão ainda precisa de respostas avaliadas negativamente ou
com falha para começar. Seu orçamento, seus limites, como ela termina e **Bring to
Changes instead** (Trazer para Alterações em vez disso) funcionam como para um agente, e seu vencedor vem para **Alterações** como
edições no corpo, verificado em cada agente da linha.

O que a busca gasta — suas respostas, a avaliação delas e as propostas do auxiliar — é
mantido na tentativa à parte do custo da verificação e conta para o limite da sessão.
Uma resposta cujo custo não pode ser lido conta no máximo que lhe foi permitido. Uma
tentativa posterior busca de novo com o mesmo agente e é precificada no orçamento da busca.

A busca para como desatualizada quando seu agente publica outra versão ou deixa a
linha, ou quando a avaliação do conjunto de dados muda. Quando quem quer que tenha dado o passo não pode
mais executar o agente ou seu conjunto de dados, ela para por falta de acesso, e o mesmo passo
executa de novo uma vez que o acesso esteja de volta. Só alguém que pôde iniciá-la —
com acesso de edição à skill, `runs:view` e o direito de executar o agente e seu
conjunto de dados — lê o texto das variantes; qualquer outra pessoa vê as contagens, e um agente que ela
não pode ver não é nomeado.

O [Architect](console.md#the-assistant) lê os agentes, as versões e as
sessões de uma skill, e os agentes fixados e forks que main ultrapassou. Ele inicia uma
sessão, executa ou tenta de novo um passo, aceita um resultado, encerra uma sessão, move um agente
para outra versão ou atualiza um agente fixado ou um fork com main apenas quando você
pede, cada um por meio de um cartão de aprovação.

## Skills ou conhecimento? { #skills-or-knowledge }

Elas respondem a perguntas diferentes, e a diferença importa quando um agente recebe a
errada.

|  | Skills | [Conhecimento](file-processing.md) |
| --- | --- | --- |
| Contém | Procedimento — como fazemos isto | Documentos — o que sabemos |
| Escrito por | Uma pessoa, deliberadamente | Ingerido em massa |
| Recuperado por | O modelo escolhendo um nome | Busca semântica sobre trechos |
| Cita | Nada; ela _é_ a instrução | A passagem e sua fonte |
| Escala | Dezenas | Milhares de documentos |

!!! example "Qual é qual"

    "Reembolsos acima de £500 precisam de um gerente" é uma **skill**. O contrato assinado que
    diz isso é **conhecimento**.

    Um agente tratando de reembolsos geralmente quer ambos, e as duas capacidades se compõem
    — `skills` para o procedimento, `knowledge` para a evidência.

## Acesso { #access }

Skills são recursos com escopo de organização, governados como agentes e coleções:
visibilidade mais concessões por linha sobre o papel. Veja
[Permissões](permissions.md#layer-3-visibility-and-grants).

!!! important "Vincular uma skill a empresta"

    Cada execução do agente lê o corpo e os arquivos, quem quer que a tenha executado — então
    publicar exige que o **publicador** detenha `skills:view` naquela linha.

Essa verificação passa por `resolve_access`, então uma concessão conta: um membro com quem foi
compartilhada uma skill pode vinculá-la sem ser promovido.

Uma skill a que ele não pode ter acesso é recusada como `Skill not found: <id>`, redigida identicamente
a um id que não existe. Skills são vinculadas por UUID a partir da API e de um
rascunho editado à mão, não apenas escolhidas da lista do Builder, e uma recusa que lesse
de forma diferente mapearia as skills privadas da organização um palpite por vez.

A mesma verificação executa nos `skill_ids` de um
[especialista inline](concepts.md#delegate-vs-inline-specialist),
relatada com o nome do especialista.

Em tempo de execução nada é verificado novamente. As skills da spec congelada são resolvidas dentro da
organização da execução e entregues ao agente — a regra que coleções e delegados
já seguem, que
[a referência é verificada uma vez, na publicação](permissions.md#delegation-is-not-a-privilege-boundary).

A alternativa é pior de duas maneiras específicas:

- Cada contexto sem sujeito — uma chave de API, um widget incorporado, uma mensagem de canal
  — é recusado por `resolve_access` por design, então uma verificação por executor tiraria
  cada skill exatamente dessas superfícies.
- Se _houver_ um sujeito, uma versão publicada daria a um membro — cujo
  papel tem acesso apenas a skills compartilhadas — instruções mais finas do que ela dá a um construtor,
  com a diferença visível em lugar nenhum.

Skills não têm um toggle de habilitação separado: um agente pode usar as skills vinculadas a ele.
Remova um vínculo e publique o agente para parar de usar aquela skill.

Uma skill vinculada que é apagada depois da publicação, ou cuja versão fixada ou fork seguido
é apagado, não faz a execução falhar. O agente responde sem ela, e suas
instruções dizem qual skill está faltando e por quê, então ele diz à pessoa em vez de
improvisar o procedimento. No chat, um aviso diz o mesmo. Ele informa a
skill apenas a uma pessoa que pode visualizá-la; qualquer outra pessoa lê que uma skill do
agente está indisponível, e por quê. Execuções de API, widget e canal recebem as instruções
e uma entrada de log `bound_skill_unavailable`. Publique o agente de novo para remover o
vínculo, ou vincule outra versão.

## Recapitulação { #recap }

- Uma skill é **procedimento**, escrita por uma pessoa, e carregada apenas quando o modelo
  decide que sua _descrição_ é relevante — a descoberta custa uma linha por skill, e
  o corpo não custa nada até ser aberto.
- Em um workspace uma skill também são **arquivos**, que é o que torna seus scripts executáveis.
- Um agente **propõe** uma edição; uma pessoa a aplica, uma vez, e a decisão é
  final.
- Vincular uma skill a **empresta**, então o publicador precisa poder vê-la — e
  nada é verificado novamente em tempo de execução.
- A **galeria** são setenta skills prontas por setor, instaladas sob requisição —
  ao contrário da biblioteca incorporada, que chega por si só.
- Uma skill pode **seguir** uma pasta de um repositório público do GitHub. Suas atualizações aguardam
  uma pessoa aprovar o commit exato.

### Propor uma nova skill { #proposing-a-new-skill }

O assistente pode propor **Worth creating a skill** (Vale a pena criar uma skill) quando um procedimento reutilizável aparece em pelo menos três respostas de evidência distintas. Cada passagem de apoio precisa ocorrer na própria resposta; comentários de leitores sozinhos não estabelecem um procedimento repetido. O cartão mostra seu nome, descrição, corpo completo, justificativa e evidência verificada. Uma verificação vincula uma skill temporária apenas ao candidato: nenhuma linha de skill nem versão publicada é criada.

**Aceitar** cria a skill privada e a vincula ao rascunho do agente na mesma transação. Isso exige `skills:create` assim como acesso de edição ao agente. Sem permissão de criação a proposta continua legível e testável, mas Aceitar explica por que está desabilitado. **Dismiss** (Dispensar) não cria nada. **Undo** (Desfazer) remove o vínculo e mantém a skill independente; aceitar de novo a reutiliza apenas enquanto seu nome e corpo ainda correspondem. Skills contêm saber prático escrito e não concedem ferramentas. Acesso adicional a ferramentas precisa de propostas separadas verificadas por política, com ferramentas de escrita exigindo aprovação.

Um procedimento extraído de menos de três respostas distintas não é proposto como uma sugestão. Ele é listado com seu texto completo sob **more ideas need your decision** (mais ideias precisam da sua decisão). **Create skill** (Criar skill) abre uma pré-visualização: o nome, a descrição e o corpo podem ser editados, e um aviso diz em quantas respostas ele se baseia. **Create skill** na pré-visualização cria a skill na biblioteca e a vincula ao rascunho do agente, nunca a uma versão publicada. Isso precisa das mesmas permissões que Aceitar e não faz nenhuma chamada ao modelo. Um segundo clique retorna a skill já criada.

A estimativa reserva o corpo proposto completo para cada resposta candidata e suas reexecuções de confirmação, além do preço histórico por resposta.

## Recursos de design para Apps e Visuais { #design-resources }

`artifact-pages` orienta Apps reutilizáveis, relatórios orientados por evidência, bancadas de decisão e apresentações de navegador. `visual-design` orienta explicações interativas, comparações, diagramas e gráficos procedurais originais. Ambos escolhem composição, estilo e interações para escola, brincadeira ou trabalho, em vez de aplicar um painel a cada assunto. Playbooks detalhados e exemplos HTML completos são carregados apenas quando necessário.

Os exemplos incluem um filtro de evidência, critérios de decisão editáveis, uma comparação transparente de custos, um campo generativo reproduzível e um deck de slides operado por teclado com visão geral, quatro temas visuais e um layout de impressão completo. Dados e suposições de exemplo são rotulados. Controles, estados de erro, redefinição, layouts de telefone e movimento reduzido fazem parte da verificação.

Apps podem exportar uma página HTML/Markdown publicada ou apresentação de navegador por meio de `export_artifact`. O operador precisa configurar `ARTIFACT_RENDER_CDP_URL` e instalar o extra `browser`; o agente precisa de um workspace para salvar o PDF real. Exportações usam as mesmas regras de acesso e audiência que pré-visualizações de App e recusam dados vinculados indisponíveis. Um arquivo é limitado a 50 páginas e 20 MB e recebe um nome de arquivo único. Inspecione o PDF, inclusive quebras de página e todos os slides. Isso não introduz um formato PowerPoint.

O chat pode incorporar conteúdo interativo. Mattermost e outros canais de texto recebem um link de App autorizado, uma imagem renderizada onde suportada, ou um PDF solicitado por meio de entrega de arquivo; HTML não executa dentro dessas mensagens. Postar um link não concede acesso público. Instalações existentes recebem esses recursos por meio da atualização normal da biblioteca: cópias intocadas se atualizam, skills seguidas aguardam sua verificação, e cópias personalizadas permanecem protegidas.

Skills de plataforma incorporadas e as skills distribuídas com o AI Architect podem ser lidas e usadas por meio do acesso normal a recursos, mas alterar seu conteúdo, arquivos, versões ou forks, apagá-las, ou reivindicar seu nome reservado exige autoridade de edição de agentes em toda a organização (Owner/Admin nos papéis integrados). Uma concessão de edição de skill não contorna essa proteção. Skills comuns da organização mantêm suas regras existentes de propriedade e compartilhamento.
