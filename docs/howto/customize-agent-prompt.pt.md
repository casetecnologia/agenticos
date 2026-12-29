---
source_sha: "f3bfbd97d90e"
---

# Escreva as instruções de um agente { #write-an-agents-instructions }

!!! danger "Instruções são dados, não código"

    Não há nenhum `prompts.py` para editar, e nenhuma constante `DEFAULT_SYSTEM_PROMPT` para
    substituir. O comportamento de um agente é o campo `instructions` da sua
    [especificação (spec)](../reference/spec.md) — editado no Builder, versionado na publicação,
    e exportado como YAML para o próprio repositório de um cliente. Editar Python para mudar
    o que um agente diz é a suposição errada mais comum sobre este
    código.

## Onde o texto vive { #where-the-text-lives }

| | Onde | Quem o edita |
|---|---|---|
| As instruções de um agente | `AgentSpec.instructions`, editado no Builder | Quem quer que possa editar o agente |
| As instruções de um especialista inline | `InlineSpecialistSpec.instructions`, na mesma spec | O mesmo |
| O texto inicial que um novo agente recebe | O modelo AgenticOS, `backend/app/core/catalog/agent_templates/general/agenticos/AGENT.md` | Só numa nova implantação — é a ideia que esta implantação tem de um assistente |
| O que é dito ao agente que ele pode e não pode fazer | Montado a partir das suas capacidades em cada execução, sob **Your setup** (Sua configuração) | Ninguém — alternar uma capacidade o muda |
| O que é dito ao agente sobre a pessoa | O idioma, fuso horário, papel e trabalho dela, da sua conta, depois das instruções em cada execução | A pessoa, em **Configurações → Perfil** |
| Um procedimento que muitos agentes compartilham | Uma [skill (habilidade)](../skills.md), uma linha no banco de dados | Um líder de suporte, em uma tarde de terça-feira, sem precisar de nova implantação |

A última linha é aquela que vale alcançar. Vinte procedimentos em um
campo `instructions` significa que cada execução paga por todos os vinte; vinte skills custam
quase nada, porque o modelo vê os nomes e carrega apenas o que ele precisa.

## O que pertence às instruções { #what-belongs-in-instructions }

Leia as instruções do modelo AgenticOS antes de escrever as suas próprias — um novo agente
começa com elas, então elas são o exemplo trabalhado. Elas abrem com o próprio
`{{agent_name}}` do agente, conduzem a pessoa um passo por vez, oferecem um próximo passo depois de uma
tarefa, e não referenciam nenhuma ferramenta que uma capacidade não traz. Duas escolhas decidem a maior parte da
qualidade:

- **Escreva para as recusas.** Os parágrafos que justificam o espaço que ocupam são aqueles
  sobre não inventar fatos, dizer de qual fonte uma resposta veio, e parar
  para perguntar em vez de adivinhar algo destrutivo. "Seja útil" é
  decoração: o modelo já está tentando ser útil, e o que ele precisa é
  onde estão as bordas.
- **Coloque o que é específico para *este* agente no topo.** Quem quer que o abra em seguida
  reescreverá o primeiro parágrafo e manterá o resto.

```text
Você é um agente de suporte ao cliente para a Acme.

Responda perguntas sobre os nossos produtos, ajude pessoas a solucionar problemas, e escale
qualquer coisa envolvendo um reembolso acima de £500 — a skill refund-policy tem a regra.

Nunca cite um preço que você não leu da base de conhecimento. Se uma pergunta
precisar de uma mudança de conta, diga o que você faria e peça que a pessoa confirme.
```

!!! warning "Não liste as ferramentas do agente nas suas instruções"

    Um agente recebe as suas capacidades da sua spec e as ferramentas carregam as suas próprias
    descrições da biblioteca. Um prompt que as enumera está errado no
    momento em que alguém alterna uma — e a falha é um agente confiantemente
    recusando fazer algo que ele agora pode fazer.

!!! tip "Também não reafirme as próprias regras de uma capacidade"

    Uma capacidade que precisa que o modelo se comporte de certa forma contribui isso
    ela mesma. Formato de citação para recuperação, como usar a sandbox, quando perguntar a uma
    pessoa — esses chegam com a capacidade, em cada agente que a habilita.

## Conhecimento, skills e arquivos de contexto { #knowledge-skills-and-context-files }

Três formas de dar a um agente texto que ele não tinha, e elas não são
intercambiáveis:

| | Para | Recuperado por |
|---|---|---|
| `collection_ids` — [conhecimento](../file-processing.md) | Milhares de documentos: o que sabemos | Busca semântica, citada |
| `skill_ids` — [skills](../skills.md) | Dezenas de procedimentos: como fazemos isto | O modelo escolhendo um nome, depois carregando o corpo |
| `context_ids` — arquivos de contexto | Um punhado de arquivos pequenos o bastante para sempre estarem presentes | Injetado nas instruções, nenhuma busca envolvida |

Todos os três são verificados contra o acesso do **publicador** no momento da publicação, não no
momento da execução. Veja [Permissões](../permissions.md).

## Iterando nisso { #iterating-on-it }

- **Um rascunho executa apenas como um teste.** Em todos os lugares onde ele está disponível um agente responde
  com a sua versão publicada; o painel de teste do Builder — e `POST /agents/{id}/run`
  com `"draft": true`, que o `test_agent_draft` do Architect chama — respondem
  como o rascunho não publicado, em uma execução de teste. Publicar é barato por projeto, e um
  rollback é uma promoção em vez de uma restauração. Itere em um [ambiente](../concepts.md#version) `dev`
  que segue cada publicação, e deixe
  `production` esperando para ser promovido.
- **Teste com consultas reais, não ideais.**
- **Mantenha-o tão curto quanto o comportamento precisa.** Um prompt mais longo é pago em
  cada turno de cada execução, e empurra a conversa para fora da janela mais cedo.
- **Publique quando estiver certo.** Publicar congela a versão, então "o que este
  agente fez na terça-feira passada" permanece respondível depois de uma dúzia de edições — e um rollback
  publica uma *nova* versão copiada da antiga em vez de excluir histórico.
- **Temperatura e o resto são `model_settings`**, por agente e por
  especialista, em cima do perfil de modelo. Não uma variável de ambiente.
