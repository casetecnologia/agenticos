---
source_sha: "2079d6ce52a0"
---

# O código do console { #the-consoles-code }

[Arquitetura](architecture.md) é o backend. Esta é a outra metade: a
aplicação Next.js em `frontend/`, para alguém prestes a alterá-la.

**Stack.** Next.js 15 (App Router) · React 19 · TypeScript strict · Tailwind ·
`next-intl` · TanStack Query · Zustand · vitest e Testing Library ·
Playwright. Gerenciador de pacotes e executor: **bun**.

## Onde as coisas vivem { #where-things-live }

| Caminho | |
|---|---|
| `src/app/[locale]/(dashboard)/…` | O produto. As rotas têm **prefixo de locale** |
| `src/app/api/…` | Handlers de rota que fazem proxy para o backend |
| `src/lib/` | Clientes de API tipados, `query-keys.ts` e os registros abaixo |
| `src/hooks/` | Um por recurso — `use-agents`, `use-permissions`, … |
| `src/stores/` | Zustand, um por preocupação |
| `src/components/<domain>/` | UI por domínio; primitivas em `ui/`, estados vazios e de erro em `states/` |

Server Components são o padrão. `"use client"` é para estado, efeitos e
handlers, não por hábito.

## Apresentação do console { #console-presentation }

Use `PageHeader` para títulos e ações compactos. Catálogos em grade usam
`ListCard layout="grid"` para evitar um painel em torno dos cartões; tabelas mantêm o painel.
Botões de ação usam tokens neutros `action`, independentemente da tinta `primary`
usada por controles marcados e selos. Mantenha foco e bordas de campos visíveis. O foco de teclado é um contorno de 2px em `--color-ring`, a cor do texto a 65%, em todo controle e link igualmente; nunca um matiz próprio. O tema escuro define o seu próprio `--shadow-card`, `--shadow-float` e `--shadow-dialog`, já que os do tema claro mal aparecem numa página quase preta.

Controles de formulário vêm de `components/ui`: `Input`, `Textarea`, `SelectTrigger`, `NativeSelect`, `Button`, `Checkbox` e `Switch`. Reutilize `control-styles.ts` para gatilhos personalizados de combobox. Campos preenchidos, bordas suaves de 2px, foco de teclado, estados inválido e desabilitado derivam da aparência ativa; não sobrescreva todos os campos descendentes numa folha de estilos de página. Campos e ações padrão têm 40px de altura no desktop, com variantes compactas/grandes explícitas e alvos de toque de 44px.

Entrar e cadastrar respeitam o tema e a aparência selecionados; os seus campos recebem `AUTH_FIELD` de `components/auth/auth-field.ts`, a própria superfície da página com uma borda clara, já que essas páginas são uma única superfície e um campo com fundo preenchido parecia mais pesado que o formulário. Use a galeria de componentes de desenvolvimento para comparar todas as cinco aparências em claro e escuro.

Pessoas e organizações usam `EntityAvatar`: fotos enviadas são cortadas em
círculos, com iniciais numa cor estável, ou o `colorSlot` escolhido pela pessoa,
como alternativa de contingência (fallback). Agentes usam `AgentAvatar` e o seu rosto gerado;
`alive` faz um rosto seguir o ponteiro e saltar quando clicado, apenas para um único
rosto proeminente. Um `Button` apenas com ícone mostra o seu `tooltip`, `title` ou
`aria-label` numa dica, a menos que um `TooltipTrigger` já o rotule;
`IconTooltip` faz o mesmo para outros controles de ícone. Descrições da galeria reservam duas linhas; abrir um item mostra
a descrição completa.

Ações assíncronas usam `Button loading` para preservar o rótulo e o espaço que ocupa enquanto evitam envios repetidos. Mantenha esse estado ativo até que todo passo, inclusive uploads, termine. Botões baseados em link mantêm um único filho e bloqueiam a ativação enquanto indisponíveis. Controles compartilham o tratamento de foco de teclado e o tamanho compacto de desktop, com alvos de toque de 44px onde o espaço permite. Sobreposições animam a partir da sua âncora; dicas quebram dentro da viewport. Cabeçalhos de calendário seguem o idioma do console, e o progresso expõe o seu valor real e máximo à tecnologia assistiva. O movimento segue a preferência de Movimento da pessoa.

## O navegador nunca chama o backend { #the-browser-never-calls-the-backend }

Toda requisição vai para `/api/*` nesta aplicação, que encaminha para o FastAPI com o
token de acesso retirado de um **cookie HttpOnly**. É isso que mantém o token fora
do JavaScript e a URL do backend fora do pacote do cliente.

Um encaminhador faz isso — `src/lib/platform-proxy.ts` — em vez de um arquivo de rota feito à mão
por endpoint repetindo as mesmas doze linhas.

!!! warning "Uma resposta sem `Cache-Control` não é uma resposta que ninguém armazena em cache"

    O proxy carimba `no-store` em qualquer coisa que o backend deixou sem marca. Toda
    resposta aqui depende de um cookie, um conjunto de permissões e o cabeçalho de organização,
    e uma lista buscada novamente depois de uma escrita precisa chegar ao servidor.

    Um arquivo de rota feito à mão também precisa incluir o mesmo cabeçalho — o proxy é o único lugar
    que o aplica para você.

## Dados, e onde o estado vive { #data-and-where-state-lives }

**Todo acesso à API passa por um cliente em `src/lib/`, consumido via um hook.** Nenhum
`fetch` num componente.

Dados do servidor vivem na camada de consulta; **stores detêm apenas estado de UI e efêmero**.
Registre toda chave de consulta em `query-keys.ts` para que a invalidação depois de uma
escrita permaneça consistente.

## Novas tentativas vinculadas à sessão { #session-bound-retries }

O cliente de API vincula uma nova tentativa após 401 à conta observada e a uma geração local de sessão. Sair, mudar de identidade ou substituir um ID de sessão de token de acesso conhecido invalida trabalho mais antigo; uma atualização de perfil ou renovação de token com o mesmo ID de sessão não invalida. Reivindicações `sid` e `sub` do token são dicas não verificadas para rejeitar trabalho obsoleto, nunca prova de autoridade. Uma leitura inicial de sessão ainda pode atualizar antes que o usuário ou o ID de sessão seja carregado.

Atualizações são compartilhadas apenas dentro desse contexto. Uma mudança de contexto aborta a tentativa local de atualização, e verificações depois do bloqueio de autenticação e da análise da resposta impedem um resultado tardio de instalar um token, desconectar uma conta mais nova ou repetir uma escrita mais antiga. Isso não pode desfazer uma requisição ou cookie já aceito pelo servidor ou navegador, nem detectar uma mudança de cookie em outra aba antes que esta aba a observe.

Todas as chamadas BFF que mudam o cookie de sessão e novas tentativas compartilham o bloqueio HTTP de autenticação. Requisições de substituição ou limpeza invalidam trabalho mais antigo quando admitidas sob esse bloqueio, antes que os seus cookies de resposta possam ser gravados; leituras de sessão e atualizações mantêm a geração atual. Mesmo tentativas de substituição que falham podem, portanto, cancelar trabalho anterior. Sem Web Locks, uma fila na mesma aba preserva a ordenação; a ordenação entre abas exige Web Locks num contexto seguro. O cancelamento por mudança de sessão preserva a conta mais nova durante a saída; falhas comuns de rede e abortos de transporte ainda limpam a sessão atual localmente.

O prazo para entrar inclui aguardar o bloqueio de autenticação. Cancelar uma requisição enfileirada remove o seu ouvinte de aborto e o seu eventual retorno não pode enviar HTTP. Depois de uma verificação de sessão cancelada, a proteção faz uma reverificação autoritativa antes de oferecer Tentar novamente. Conteúdo protegido permanece oculto enquanto essa reverificação está pendente, independentemente do estado persistido de entrada.

Se uma atualização retorna dicas de sessão inconsistentes com a visualização ainda atual, o cliente descarta apenas essa visualização local e o token. Ele não adota o proprietário reivindicado do token nem envia logout ou limpa credenciais nativas compartilhadas. A proteção esconde o conteúdo protegido até que uma leitura autoritativa `/auth/me` estabeleça o proprietário atual.

Uma verificação negativa comum numa visualização anônima totalmente vazia é idempotente e não invalida uma primeira entrada enfileirada. A saída explícita e a perda de qualquer usuário, proprietário, token ou flag de autenticação observado ainda invalidam trabalho pendente.

## Histórico de chat e atualizações transmitidas { #chat-history-and-streamed-updates }

O console abre a página de transcrição mais nova e carrega mensagens anteriores sob demanda.
Chips de projeto leem `/conversations/{id}/metadata`, que aplica as mesmas verificações de leitor e tenant sem carregar mensagens. Leituras de repository omitem o resumo armazenado do modelo, a menos que a reconstrução do histórico do modelo o solicite explicitamente.

Sockets de chat entregam rajadas uma vez por quadro de animação, com uma alternativa de 50 ms para abas ocultas e um limite de fila de 256 quadros. Deltas adjacentes de texto ou raciocínio são combinados; fronteiras de controle, ferramenta e parte mantêm a sua ordem. Mudar a conversa, a conta ou a organização descarta quadros em buffer.

Markdown e saída de ferramenta inalterados são reutilizados. A rolagem segue o crescimento medido do conteúdo. Desenhos concluídos montam perto da viewport e desmontam fora dela, retendo o seu espaço medido; os seus scripts reiniciam quando retornam. Desenhos em streaming permanecem vivos. Abrir um desenho no workspace move o mesmo documento vivo para lá e mantém a sua altura reservada na transcrição.

## Permissões são uma decisão de renderização { #permissions-are-a-rendering-decision }

`use-permissions.ts` fornece o conjunto efetivo de permissões para a organização ativa. **Um controle que quem chama não pode usar não é renderizado** — não
renderizado e depois 403.

Duas armadilhas, ambas já lançadas aqui:

- **Quais papéis um seletor oferece é aritmética, não uma lista.** `assignableRoles`
  espelha a regra do servidor sobre o catálogo de permissões: um papel é oferecido apenas
  quando o próprio de quem chama o supera estritamente. Um "todo papel exceto proprietário" fixo no código
  é o que ofereceu a um Admin (administrador) a opção Admin e deu 403 depois que o e-mail foi digitado.
- **Uma página que referencia uma organização na sua URL *é* essa organização.** O
  cliente de API carimba `X-Organization-Id` a partir da organização *ativa*, de modo que uma página que age
  sobre a organização no seu caminho enquanto lê permissões para a ativa decide
  os membros da Acme pelo seu papel na Globex. A adoção fica em `ActiveOrgGuard`,
  uma vez.

## Toda string voltada ao usuário passa por `next-intl` { #every-user-facing-string-goes-through-next-intl }

`make lint` impõe isso nas duas direções: uma string legível presente num
componente falha, e também uma chave que o catálogo detém e nenhum componente lê.

Três regras que pegam as pessoas:

- **Uma contagem é um `plural` ICU, nunca um ternário.** `{n} file{n === 1 ? "" : "s"}`
  é uma frase que apenas o inglês constrói dessa forma.
- **Um substantivo com o qual a frase concorda não é um parâmetro.** `{matched} of {total}
  {noun}` renderiza `3 of 40 skills` em polonês. O substantivo vai dentro do
  `plural` ou `select`.
- **O catálogo detém texto, e apenas texto.** Um falso positivo recebe um
  `i18n-exempt` com um motivo; ele nunca recebe uma chave. Responder a um movendo uma
  lista de classes Tailwind para `en.json` é como traduzir uma string uma vez tirou todo o estilo de um
  componente.

O inglês é o idioma-fonte e é mesclado sob todo locale, de modo que uma tradução ausente renderiza inglês, em vez da chave.

!!! info "Os próprios substantivos do produto permanecem em inglês em todo locale"

    agent, spec, capability, skill, embed, budget, run, prompt, provider, token,
    vault, workspace, sandbox, MCP. Eles referenciam coisas que um cliente também encontra na
    documentação, na API e em YAML exportado — traduzi-los na UI e
    em nenhum outro lugar cria dois vocabulários para um produto. Flexione-os, não os
    substitua.

## Quatro registros, e nenhuma segunda fonte { #four-registries-and-no-second-source }

Cada um destes é uma tabela que várias partes da UI leem. Acrescentar à
tabela é toda a mudança; acrescentar uma segunda fonte é o bug.

| | Detém | Acrescente por |
|---|---|---|
| `lib/tool-catalog.ts` | Ícone, legenda em execução, nome concluído e renderizador para toda ferramenta que o backend registra | Uma linha com chave no id de ferramenta da capacidade. Um teste de backend compara os dois nas duas direções |
| `lib/brand-glyphs.generated.ts` | Toda marca de serviço, conector e provedor, como dados brutos de caminho | Uma linha em `scripts/gen-brand-icons.ts`, depois `bun run gen:brand-icons`. Nunca uma importação de pacote de ícones |
| `lib/dashboard/registry.ts` | Os widgets do painel e a permissão na qual cada um é protegido | Cinco edições, listadas na página abaixo |
| `lib/dialog-sizes.ts` | Um token de largura e um token de forma por caixa de diálogo | Escolhendo um token, nunca uma altura sob medida |

## Duas coisas que uma nova superfície precisa registrar { #two-things-a-new-surface-owes }

Ambos são registros com o mesmo modo de falha: uma página acrescentada em qualquer outro lugar está
simplesmente ausente, nada falha, e o recurso é lançado invisível.

**Uma parada de passeio guiado.** `lib/onboarding/tour.ts` é o passeio passivo que o "?" de uma página
repete, e `flows.ts` é a criação guiada que ele oferece no fim. Uma página
sem parada renderiza **nenhum "?" de forma alguma** — de modo que uma nova página cujo cabeçalho não tem botão de ajuda
não foi registrada. Proteja o passo com a permissão que o seu controle
carrega, marque-o `optional` quando o controle precisa de dados para existir, e ancore-o
em algo limitado.

**Um widget de painel**, se o recurso produz estado que alguém desejaria num
relance. Cinco edições: o id e a definição em `dashboard/registry.ts`, o
componente em `components/dashboard/widgets/`, uma colocação em `layouts.ts`, o
id espelhado em `backend/app/schemas/dashboard_layout.py` — um teste falha quando
esses dois desviam — e texto em `en.json` e em cada tradução ao lado dele.

## Verificar { #verify }

A partir de `frontend/`. Na raiz do repositório, o vitest não encontra nenhuma configuração, relata cerca de
164 falhas fantasmas e deixa um diretório de cache perdido.

```bash
bunx vitest run src/components/chat/usage-meter.test.tsx   # while writing
```

Uma vez, antes de enviar — a partir da raiz do repositório:

```bash
make lint-frontend && make test-frontend-cov && make build-frontend
```

!!! danger "`test:coverage`, não `test:run`"

    O job que o CI executa mede a cobertura e falha abaixo de 100% de linhas, instruções e
    funções ou 97,5% de ramos. Uma suíte em que todo teste passa ainda pode estar
    vermelha, e já esteve.

Um ramo morto é mais fácil de excluir do que de cobrir: um `?? ""` atrás de uma verificação que
já provou o valor é um que a trava tem razão em notar.

**Uma spec que expira geralmente é a máquina.** `testTimeout` é 15s e
`asyncUtilTimeout` 5s, ambos medidos, e não adivinhados. Nenhum dos dois é motivo para
manter uma spec que monta mais do que as suas afirmações leem.

## Recapitulação { #recap }

- O navegador fala com **`/api/*` nesta aplicação**, nunca com o FastAPI — um
  encaminhador, e ele carimba `no-store`.
- Dados do servidor vivem na **camada de consulta**; stores detêm apenas estado de UI.
- Um controle que quem chama não pode usar **não é renderizado**, e seletores de papel são
  **computados, não listados**.
- Texto passa por **`next-intl`**, contagens são plurais ICU, e o catálogo
  detém texto e apenas texto.
- Uma nova superfície precisa de uma **parada de passeio guiado** e de um widget, se ela tiver estado visível de relance
  — ambos são registros silenciosos.

[O backend →](architecture.md) · [Acrescentando um recurso →](adding_features.md) ·
[Testes →](testing.md)


## Evals no console { #evals-in-the-console }

Evals reutilizam `PageHeader`, `ListCard`, tamanhos de caixa de diálogo, abas e `WizardSteps` do console. Mudanças de dados invalidam as famílias de consulta registradas através de `/ws/events`; um veredito manual também atualiza suítes, sessões de melhoria e proteções de ambiente. Uma falha de leitura tem uma ação de nova tentativa em vez de um estado vazio de sucesso. Layouts estreitos mantêm campos de formulário em 16 px e deixam espaço inferior para o Architect.

Conjuntos de dados (datasets) mantêm o seu próprio compartilhamento e concessões de recurso e podem ser reutilizados entre agentes. Modelo de classificação e instruções pertencem ao conjunto de dados; configurações de geração e melhoria têm a sua própria aba Configurações. Auxiliares definidos em código mantêm identidades internas de execução para atribuição sem aparecer no catálogo de agentes do usuário. Casos e avaliações usam as tabelas compartilhadas do console; detalhes de caso e revisão abrem em painéis laterais.

O Architect não recebe uma nova capacidade de escrita em conjuntos de dados neste marco. Criar perguntas é uma ação explicitamente estimada e verificada por permissão no fluxo de melhoria; o assistente de canto não pode iniciar silenciosamente esse trabalho pago. O seu botão permanece acessível ao lado das visualizações de avaliação.

`e2e/improvement.mobile.spec.ts` cruza a API real e o worker em segundo plano. Ele verifica casos do conjunto de dados, o editor de casos, classificação, revisão, o resultado da avaliação, o assistente de melhoria e publicação confirmada com uma proteção de ambiente. Apenas o modelo externo é um cenário de teste. O GitHub Actions retém capturas de tela claras/escuras em larguras de telefone e desktop para a passagem visual.
