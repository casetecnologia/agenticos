---
source_sha: "f3dba1d7839c"
---

# Escolhendo um modelo { #choosing-a-model }

[Modelos](models.md) explica a maquinaria — o que é um perfil, como uma alternativa de contingência (fallback) dispara, como uma execução (run) é custeada. Esta página responde à pergunta que as pessoas realmente fazem primeiro: **qual modelo este agente deve usar?**

A resposta curta é que não é uma decisão só. É uma decisão *por agente*, e você deve mudar de ideia depois — é para isso que serve um
[perfil de modelo](models.md#a-model-profile).

## Três perguntas decidem { #three-questions-decide-it }

Faça-as nesta ordem. A primeira que der uma resposta firme vence.

| | Pergunte | Se a resposta for… |
|---|---|---|
| 1 | **Para onde estes dados podem ir?** | "Para lugar nenhum" — você está escolhendo entre modelos que pode executar você mesmo. Pare aqui; nada abaixo prevalece sobre isso |
| 2 | **Quão difícil é o raciocínio?** | Extração e reescrita rotineiras são um orçamento diferente do raciocínio em várias etapas sobre um corpus confuso |
| 3 | **Com que frequência ele será executado?** | Cem conversas por mês e cem mil são produtos diferentes, mesmo com as mesmas instruções |

A maioria dos agentes em uma empresa é a pergunta 3 com uma resposta fácil para a pergunta 2 — uma
resposta de suporte, um resumo de documento, um formulário preenchido a partir de um e-mail. Esses não
precisam de um modelo de fronteira, e pagar por um é a maneira mais comum de um orçamento de agente
desaparecer.

## O que escolher, conforme o que o agente faz { #what-to-pick-by-what-the-agent-does }

| O agente… | Recorra a | Por quê |
|---|---|---|
| Responde a partir dos seus documentos e os cita | Um modelo **de nível intermediário** com uma grande janela de contexto | A recuperação (busca) faz a parte difícil. O trabalho do modelo é ler o que lhe foi entregue e não enfeitar |
| Classifica, extrai, roteia, reescreve | O modelo **mais barato** que passe no seu próprio teste | A tarefa tem uma resposta certa, de modo que a qualidade é mensurável e o piso é mais baixo do que parece |
| Planeja ao longo de muitas etapas e ferramentas | Um modelo **de fronteira** | Decidir *qual* ferramenta chamar em seguida é onde os modelos baratos falham, e eles falham entrando em laço |
| Escreve algo que um cliente lê | Um modelo **de fronteira ou intermediário forte** | Tom e comportamento de recusa são onde a diferença aparece, e ambos são visíveis para a pessoa que você menos quer irritar |
| Lida com dados que não podem sair da empresa | Um modelo **de pesos abertos** que você hospeda | Veja abaixo — esta é a pergunta 1, e não é uma troca de qualidade com a qual você possa argumentar |

!!! tip "Comece um nível acima, depois desça"

    Construa o agente em um modelo forte até ele se comportar como você quer, depois
    mude o perfil para um mais barato e veja se alguém percebe. Fazer o contrário
    significa depurar as suas instruções e o modelo ao mesmo
    tempo, e você culpará o errado.

O próprio relato de um modelo sobre o quão seguro ele está, como `ai.classify` pode pedir com
`min_confidence` definido, classifica as respostas das mais para as menos certas; não é uma
probabilidade. Modelos menores de pesos abertos relatam isso de forma menos confiável. Escolha o
limite a partir das suas próprias avaliações, não tomando o número pelo seu valor nominal.

## Modelos fechados ou pesos abertos { #closed-models-or-open-weights }

Ambos são de primeira classe aqui. Os 28 provedores incluem os laboratórios fechados de fronteira,
os provedores que hospedam pesos abertos e duas entradas sem chave — [Ollama](models.md) e um
proxy LiteLLM — para modelos executados em hardware seu.

| | Modelos fechados (API) | Pesos abertos (hospedado) | Pesos abertos (seu hardware) |
|---|---|---|---|
| Exemplos no seletor | Anthropic, OpenAI, Google, xAI | Groq, Together, Fireworks, Nebius, DeepSeek | Ollama, um proxy LiteLLM |
| Melhor qualidade disponível | Sim, na fronteira | Perto, e se aproximando | Limitada pela sua GPU |
| Os dados saem da sua rede | Sim, para aquele fornecedor | Sim, para quem hospeda | **Não** |
| Forma do custo | Por token, sem piso | Por token, geralmente mais barato | Fixo — você comprou o hardware |
| Quem corrige uma regressão | O fornecedor, no cronograma dele | Quem hospeda | Você, e só se tiver atualizado |
| Boa razão para escolhê-lo | O trabalho é genuinamente difícil | Alto volume, trabalho comum | Residência dos dados, ou volume que torna o hardware insignificante |

O resumo honesto: **os modelos fechados ainda estão à frente no raciocínio mais difícil,
e a diferença não importa para a maior parte do que uma empresa automatiza.** Um agente
que lê um documento de política e responde a uma pergunta sobre ele não é uma tarefa de fronteira,
e executá-lo em pesos abertos que você hospeda é muitas vezes a melhor decisão de engenharia,
além de a mais barata.

!!! warning "Auto-hospedar um modelo é um compromisso real"

    Uma GPU ociosa continua sendo cobrada, alguém tem de manter o ambiente de execução atualizado,
    e um modelo que você hospeda não tem fornecedor a quem recorrer. Escolha-o quando a residência dos dados
    o exigir ou quando o seu volume genuinamente tornar o hardware insignificante —
    não para economizar dinheiro em quarenta conversas por dia.

**Chamadas de ferramenta quebradas são reparadas, e contadas.** Modelos de pesos abertos enviam uma
chamada de ferramenta com JSON malformado — uma vírgula final, aspas simples, um objeto cortado
- com muito mais frequência do que os de fronteira. Todo agente repara a sintaxe antes de
os argumentos serem validados, de modo que uma chamada quebrada chega à sua ferramenta na primeira
tentativa em vez de custar uma nova tentativa; um campo faltante ou um tipo errado ainda falha na
validação, e uma chamada reparada ainda passa por aprovação e barreiras de proteção (guardrail). Cada
execução conta os seus reparos, mostrados na execução e por modelo no cartão de modelo do dashboard — um modelo que precisa de muitos é um a reconsiderar.

## Colocando um gateway na frente { #putting-a-gateway-in-front }

Três dos 28 não são fornecedores de modelos, mas roteadores: **OpenRouter**, **Vercel AI
Gateway** e um **proxy LiteLLM** que você executa. Cada um fornece uma chave e um endpoint na
frente de muitos modelos.

Isso vale a pena quando você quer controle central de gasto entre equipes também fora do
AgenticOS, ou quando ainda está decidindo e quer experimentar vários modelos
sem um ciclo de aquisição por fornecedor. Isso lhe custa um salto, um segundo lugar onde uma
requisição pode falhar e — para um roteador hospedado — uma segunda empresa vendo o
tráfego.

## O que realmente impulsiona a conta { #what-actually-drives-the-bill }

Não o nome do modelo. **O contexto.**

O custo de uma execução é dominado por quantos tokens entram, e o que entra são as suas
instruções, os documentos recuperados, a conversa até aqui e cada resultado de ferramenta. Um agente com um prompt de sistema de 4.000 palavras e oito trechos recuperados por
turno é caro em qualquer modelo.

Então, antes de mudar o modelo, verifique três coisas:

- **`default_top_k` na capacidade de conhecimento.** Retornar oito trechos onde três
  bastariam é o gasto desnecessário silencioso mais comum.
- **Instruções que se repetem.** Elas são lidas em cada turno.
- **[Conversas longas](reference/capabilities.md)**, que mantém uma conversa longa
  dentro da janela em vez de reenviar tudo.

[Orçamentos](governance.md#budgets) são a rede de segurança, não o plano: um orçamento para uma
execução antes da requisição ao modelo, de modo que uma escolha de modelo mal avaliada aparece como um agente que
parou de responder, e não como uma fatura no fim do mês.

## Mudando de ideia depois { #changing-your-mind-later }

Um perfil de modelo referencia o modelo; os agentes apontam para o perfil. **Mude o
perfil e todo agente que o usa acompanha a mudança, sem que nenhum deles seja republicado.**

Essa é toda a razão pela qual a indireção existe, e é o que torna seguro seguir o conselho
desta página: escolha algo razoável agora, meça o que o seu próprio trabalho
realmente precisa e mova-se.

As alternativas de contingência vivem no mesmo perfil. Coloque um segundo provedor atrás do primeiro e
uma interrupção se torna uma resposta mais lenta, e não um incidente — vale fazer em qualquer
agente a que um cliente possa ter acesso.

## Embeddings são uma escolha separada e permanente { #embeddings-are-a-separate-permanent-choice }

A recuperação usa um modelo de embedding, e ele é **fixado quando uma coleção é
criada**. Dois modelos de igual largura escrevem em espaços vetoriais diferentes, e a
busca continuaria comparando-os como se fossem o mesmo — de modo que mudá-lo
significa gerar os embeddings da coleção novamente.

Escolha-o uma vez, por coleção, e veja [Processamento de arquivos](file-processing.md)
antes de fazê-lo.

## Recapitulação { #recap }

- A escolha é **por agente**, não por empresa, e um perfil de modelo existe para que
  você possa mudá-la depois sem republicar nada.
- **Para onde os dados podem ir** supera qualquer outra consideração.
- A maioria dos agentes em uma empresa **não** precisa de um modelo de fronteira; construa em um, depois
  desça e veja se alguém percebe.
- **O contexto impulsiona a conta**, não o nome do modelo — verifique `default_top_k` e
  as suas instruções antes de mudar de provedor.
- O **modelo de embedding é permanente por coleção**. Escolha esse com cuidado.

[A mecânica: perfis, provedores, alternativas de contingência e custo →](models.md)
