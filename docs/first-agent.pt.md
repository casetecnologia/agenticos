---
source_sha: "129fde0fdc5b"
---

# Seu primeiro agente { #your-first-agent }

Esta página percorre todo o caminho uma vez: uma chave de provedor, um modelo, um agente que responde, uma
versão publicada e uma execução (run) com um custo associado a ela.

Quinze minutos e cerca de um centavo de tokens.

Você precisa primeiro de uma stack em execução — veja [Instalar](install.md).

!!! tip "O produto também vai guiar você nisto"

    Na primeira vez em que alguém entra, um tutorial guiado se abre no painel e,
    ao concluí-lo, ele se oferece para construir o primeiro agente *com* você, operando as caixas de diálogo
    reais.

    Ainda assim, vale a pena ler o caminho manual uma vez, e é isso que esta página é. O
    caminho guiado está descrito [no final](#the-guided-walkthrough).

## 1. Guarde uma chave de provedor { #1-store-a-provider-key }

**Configurações → Cofre → Adicionar credencial.**

Escolha um provedor, cole a chave e dê um rótulo a ela. O valor é selado imediatamente,
e não há endpoint que o devolva — o que volta é um rótulo e os últimos
quatro caracteres.

!!! info "Por que um cofre (vault), e não um arquivo de configuração"

    Uma chave no ambiente pertence à implantação. Uma chave no cofre
    pertence a uma **organização**, e é isso que permite a uma implantação atender
    vários tenants sem que nenhum consiga gastar o orçamento do outro.

    O texto cifrado é vinculado à organização que o guardou e não pode ser
    decifrado para outra.

## 2. Adicione um modelo { #2-add-a-model }

**Agentes → qualquer agente → Construir → Modelo.**

Escolha um provedor, depois um modelo e, em seguida, qual chave guardada paga por ele.

A lista de modelos vem do provedor, quando ele publica uma, e de uma lista curta
incluída no produto, quando ele não publica. Ela é uma sugestão, nunca uma restrição — um provedor
lança um modelo na manhã seguinte ao aquecimento de qualquer catálogo, então qualquer coisa que você digite é
aceita.

O que você acabou de criar é um **perfil de modelo**: um modelo nomeado, baseado em uma chave nomeada.

Dar um nome a ele é o objetivo. Isso permite trocar a chave ou redirecionar todos os agentes para um
novo modelo sem tocar em um único agente.

## 3. Construa o agente { #3-build-the-agent }

**Agentes → Novo agente.**

!!! tip "Ou comece a partir de um modelo de agente"

    **Agentes → Modelos de agente** traz vinte e nove agentes prontos: vinte e oito
    agrupados por setor e o **AgenticOS** em *Propósito geral* — um agente para
    qualquer tarefa, que trabalha em um workspace (espaço de trabalho), planeja, delega a especialistas e
    pesquisa na web. Cada um chega com suas instruções escritas, suas
    capacidades ligadas e as skills (habilidades) de que precisa instaladas junto com ele.

    Ele chega como **rascunho**, e não publicado, e isso é deliberado: um
    modelo de agente não pode escolher o seu modelo e nunca viu a sua coleção de
    conhecimento. O restante desta página é o que você faz em seguida, de qualquer forma.

O nome se torna o identificador pelo qual ele é chamado a partir do Slack e da API, e fica
congelado na criação — `Support Copilot` se torna `@support-copilot`.

A aba **Construir** reúne instruções e um modelo, e as instruções são todo
o comportamento do agente:

```markdown
You are Support Copilot.

Answer from the product wiki and cite the document you used.
If the wiki does not cover it, say so rather than guessing.
Never quote a price - route those to sales.
```

Escreva-as em Markdown. O modelo lê a estrutura, e títulos e listas são
o que torna um prompt longo fácil de seguir.

!!! note "Não há botão Salvar"

    O rascunho é salvo automaticamente enquanto você digita. Um Builder (construtor) com um botão Salvar é um Builder
    em que a aba foi fechada sobre vinte minutos de instruções.

## 4. Dê capacidades a ele { #4-give-it-capabilities }

**Caixa de ferramentas (Toolbox).**

Cada capacidade (capability) mostra exatamente o que ela contribui — cada ferramenta, sua descrição
e os argumentos que o modelo precisa preencher — *antes* de você ligá-la. Ler uma
capacidade não é concedê-la.

Duas coisas vale a pena saber aqui:

- **O nome e a descrição de uma ferramenta são prompt.** `search_refund_policy` é
  acionada para perguntas diante das quais `search_documents` é ignorada. Ambos são
  editáveis por agente.
- Nada pede aprovação até você dizer que deve pedir. Defina **Sempre perguntar** em uma capacidade, ou em uma ferramenta, que uma pessoa deva ver antes de ela ser executada.

## 5. Dê algo para ele ler { #5-give-it-something-to-read }

**Conhecimento → Coleções** para documentos. **Skills** para conhecimento prático escrito.

A diferença importa:

| | |
|---|---|
| Uma **coleção** é *pesquisada* | O modelo escolhe o que procurar e nunca pode ampliar onde procura |
| Uma **skill** é *lida* | O agente a carrega apenas quando decide que a skill é relevante, então vinte skills custam quase nada em contexto |

Cada coleção informa quantos documentos contém, porque anexar uma vazia
produz um agente que pesquisa, não encontra nada e diz isso — o que soa como um
agente quebrado, e não como uma coleção vazia.

## 6. Defina um limite e diga quem é avisado { #6-set-a-limit-and-say-who-is-told }

**Limites.** Um teto mensal em dólares, um limite de passos e quem fica sabendo disso.

O limite de passos é o que as pessoas esquecem. Ele pega o outro tipo de descontrole: um
loop de ferramenta que é barato por chamada e nunca termina. Um orçamento apenas cobra por
esse loop; um limite de passos o interrompe.

Em **Alertas**, decida quem é avisado quando este agente para ao atingir seu teto ou fica aguardando
uma aprovação. Por padrão, os administradores e o proprietário do agente ficam sabendo sobre o orçamento,
e quem iniciou a execução mais os administradores ficam sabendo sobre aprovações — de modo que uma execução iniciada por um
agendamento não fique aguardando sem ninguém olhando.

[Governança](governance.md) mostra como orçamentos, aprovações e alertas se encaixam.

## 7. Publique { #7-publish }

**Publicar** valida o rascunho primeiro, então é aqui também que você descobre que a
especificação (spec) faz referência a uma coleção que alguém excluiu.

!!! success "Uma spec que faz referência a algo ausente é recusada aqui, nunca em tempo de execução"

    E essa é toda a razão de a validação acontecer na publicação: alguém está olhando para um
    formulário e pode corrigir o problema, em vez de descobri-lo três semanas depois em uma execução iniciada por um
    agendamento.

Publicar congela uma **versão**. As execuções registram qual versão foi executada, de modo que o que um
agente fez na terça-feira passada continua podendo ser respondido depois de uma dúzia de edições.

## 8. Execute-o { #8-run-it }

**Testar**, no cabeçalho, abre um chat contra o agente publicado. Pergunte algo
a ele.

Depois olhe em **Atividade**: a execução, a versão que ela executou, o modelo que ela
resolveu, os tokens e quanto custou. Se uma ferramenta precisou de aprovação, ela está na
fila ali.

## 9. Coloque-o em algum lugar { #9-put-it-somewhere }

**Disponibilidade** é onde um agente deixa de ser uma coisa em um Builder:

| | |
|---|---|
| **Exposições** | Quem pode executá-lo e como — chaves de API, links públicos |
| **Bots de canal** | Slack e Telegram. `@support-copilot` em um canal é executado como o *remetente*, nunca como o bot |
| **Embeds** | Um widget para as suas próprias páginas |
| **Ambientes** | Ponteiros nomeados para versões, de modo que homologação e produção possam diferir |

## Exporte-o { #export-it }

**Baixar** entrega a spec a você como YAML.

Ela referencia referências — um perfil de modelo, uma coleção, um segredo — e nunca valores,
e é isso que torna seguro incluí-la no seu próprio repositório e revisá-la como código.

```yaml
name: Support Copilot
instructions: |
  You are Support Copilot.
  Answer from the product wiki and cite the document you used.
model_profile_id: 8f1c...
capabilities:
  - id: knowledge
    config: { default_top_k: 8 }
collection_ids: [b2a9...]
budget:
  monthly_usd: 50
```

## Recapitulação { #recap }

Nove passos, e o formato deles é o formato da plataforma:

1. Selou uma **chave** no cofre, por organização.
2. Indicou um **perfil de modelo**, de modo que a chave e o modelo possam mudar sem que o
   agente mude.
3. Escreveu **instruções**.
4. Ligou **capacidades** e escolheu quais delas pedem aprovação.
5. Anexou **conhecimento** para pesquisar e **skills** para ler.
6. Definiu um **orçamento** e um **limite de passos** e disse quem é avisado.
7. **Publicou**, o que congelou uma versão e validou a spec.
8. **Executou-o** e viu quanto custou.
9. Tornou-o **acessível** a partir de algum lugar que não seja o Builder.

Tudo o que vem depois disto é mais dos passos 4, 5 e 9.

## O tutorial guiado { #the-guided-walkthrough }

O produto ensina a si mesmo, e vale a pena saber como — porque o tutorial guiado
também é a forma como qualquer pessoa a quem você entregar isto vai aprender.

**Ele aparece uma vez, e o ? o reproduz.** Concluí-lo, pulá-lo ou fechá-lo fica
registrado na conta, e não no navegador, de modo que ele não retorna no
próximo dispositivo. O **?** no cabeçalho de qualquer página percorrida reproduz as dicas daquela página
sempre que elas forem desejadas.

Ele é oferecido apenas onde há algo para reproduzir. Uma seção sem paradas —
as páginas de administração da implantação — **não tem ?** algum, em vez de ter um que abre um
percurso vazio. Sair do tutorial guiado diz exatamente isso, de modo que ninguém descubra o
**?** por acidente — ou nunca o descubra.

**Concluí-lo oferece construir o primeiro agente junto.** Esse é um fluxo interativo,
não um destaque: ele aponta para os controles reais, você opera as caixas de diálogo reais
e ele avança no momento em que a coisa é realmente criada.

Enquanto ele é executado, a página fica **congelada** — tudo fica atenuado, exceto o único controle de que o
passo trata, de modo que você não possa se afastar no meio do fluxo e deixar um passo guiado preso na
página errada. O congelamento sai de cena por conta própria sempre que uma caixa de diálogo ou um seletor se abre,
de modo que o controle para o qual o passo aponta esteja sempre utilizável.

Ele é adaptativo. Ele percorre o caminho acima, verifica o que a organização já tem
e só para onde algo está faltando — ensinando um workspace sem modelo a
adicionar um, ou dizendo a um construtor que não tem a permissão para adicionar um que é esse o caso, em vez
de conduzi-lo em silêncio até uma publicação que recusará um agente sem modelo.

**Conhecimento, skills e MCP são onde ele faz mais.** Com um deles já existente, o
fluxo apenas aponta para onde ele se anexa. Sem nenhum, ele atravessa primeiro até a própria tela daquela seção
e *pergunta ali* — "ainda não há base de conhecimento, criar uma?" — de modo que a
pergunta chegue onde a resposta acontece.

Um sim guia a criação no local, e não apenas até o botão: o percurso
segue você até dentro da própria caixa de diálogo, enquadrando cada campo por vez com o que colocar
nele — o nome de uma skill pelo qual o modelo a chama, a descrição que decide quando ela é
lida, a alternância para Fonte, onde o conhecimento prático é escrito — e avança quando a
coisa é realmente criada.

Depois, ele conduz você de volta *apontando*: para **Agentes** na barra lateral, para o lápis de edição
no próprio agente que você acabou de construir, para a aba Conhecimento, onde a nova base
se anexa. O trecho de retorno aguarda o seu clique, em vez de navegar por você, de modo que
ele ensina o caminho pelo aplicativo em vez de executá-lo. Um pulo retorna ao
construtor por conta própria.

O MCP se ramifica da mesma forma, mas permanece no construtor. Um servidor se conecta com uma caixa de diálogo
embutida bem ali na Caixa de ferramentas, então um sim aponta para esse botão e o fluxo
retoma no momento em que a conexão é estabelecida — sem ida a outra página, e sem volta.

**Ele não termina em Publicar.** Depois que Publicar é concluído, o fluxo conduz você até o
chat, faz você escolher o agente que acabou de construir e só fecha quando você tiver enviado a ele
uma primeira mensagem. Um primeiro agente que ninguém executou é um passeio que parou um passo antes
do objetivo.

**Cada outra seção tem o seu.** Recusar não guia ninguém, e a oferta
retorna ao final do percurso do **?** de Agentes. O **?** de cada outra seção termina da mesma
forma, oferecendo criar o recurso daquela seção — uma skill, uma base de conhecimento,
uma conexão MCP, uma organização, uma rotina.

Dois deles têm formato diferente de propósito:

- **Rotinas** termina *além* da sua própria criação. Um agendamento que fica esperando o
  relógio não ensina nada, então a última parada do percurso é o próprio **Executar
  agora** da linha recém-criada, e o primeiro disparo chega ao registro de execuções enquanto você assiste.
- **Chat** oferece um percurso guiado pela própria superfície do chat: iniciar uma
  conversa, trocar qual agente responde, mudar o modelo ou o esforço de raciocínio
  para um único chat. O Chat só pode falar com um agente *publicado*, então, sem
  nenhum, ele abre oferecendo construir um primeiro, passando direto para o fluxo do agente. Depois disso, ele não cria nada, então avança com Avançar.

!!! tip "Reproduza o ? do painel uma vez"

    Sua parada de personalização explica todo o editor: adicionar cards a partir do catálogo
    (o mesmo card mais de uma vez, se você o quiser por agente), arrastá-los
    entre seções, redimensionar, ocultar, renomear e colorir as próprias seções,
    layouts nomeados e a redefinição.

    Cada arranjo é por pessoa, então experimentar não move a página de mais ninguém.

## O que você já pode fazer { #what-you-can-already-do }

Quatro coisas que as pessoas procuram e não encontram sozinhas:

- **Colocá-lo em um site, uma página hospedada, um WebSocket ou a API pública** — a
  aba **Disponibilidade** do agente. O Builder aponta para lá depois da primeira publicação.
- **Conectar uma ferramenta com a sua própria conta** — cada pessoa com seu próprio GitHub, Gmail
  ou Notion — a partir do card do servidor em **Servidores MCP**. Veja
  [MCP](mcp.md#personal-or-organization-wide).
- **Encontrar os arquivos que um agente salvou** — o que as pessoas anexaram e o que os agentes escreveram
  está em **Documentos**.
- **Compartilhá-lo como um documento** — **Compartilhar** no cabeçalho do Builder adiciona uma pessoa
  ou um grupo e define quem mais o encontra. Veja [Permissões](permissions.md).

O **AgenticOS**, em **Chat**, responde às mesmas perguntas e faz link para o
controle.

## Próximos passos { #next }

<div class="grid cards" markdown>

- :material-lightbulb:{ .lg .middle } **[Conceitos](concepts.md)**

    Spec, versão, exposição, gatilho, execução — os cinco substantivos que você acabou de usar.

- :material-shield-check:{ .lg .middle } **[Governança](governance.md)**

    Orçamentos, aprovações, alertas, auditoria.

- :material-account-key:{ .lg .middle } **[Permissões](permissions.md)**

    Quem pode fazer o quê, e em quais linhas.

</div>
