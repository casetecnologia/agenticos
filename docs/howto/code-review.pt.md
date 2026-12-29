---
source_sha: "63ed58260c3c"
title: "Revise uma alteração em um repositório"
description: "Faça um agente criar um pequeno repositório git em sua sandbox, depois revisar um diff em relação à skill de revisão de código embutida e confira se ele encontra ambos os bugs plantados nas linhas certas."
---

# Revise uma alteração em um repositório { #review-a-change-in-a-repository }

Dê a um agente uma [sandbox](../sandbox.md) e a skill `code-review` fornecida,
e faça-o configurar um pequeno repositório git, depois revisar o diff de um commit
em relação a ele. O diff carrega dois bugs plantados — um erro de um a mais/menos (off-by-one) e um
`None` não tratado — em locais arquivo:linha que você pode conferir à mão. Este é um
procedimento para executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo e uma
  [conexão de sandbox](../sandbox.md) registrada cujo runtime padrão seja
  `workbench` — ele traz `git`.
- A skill `code-review`, que acompanha cada organização; veja
  [Skills](../skills.md#getting-skills-into-an-organization).
- Nada mais anexado: o repositório é criado dentro da sandbox pelo
  próprio agente, a partir do conteúdo exato dos arquivos no prompt abaixo.

## Prepare a entrada { #prepare-the-input }

Não há arquivo para anexar aqui — o "repositório" são dois pequenos arquivos Python que o agente
escreve ele mesmo, sob sua instrução, para que você controle exatamente o que o diff
contém. A versão 1 é uma calculadora de checkout simples:

```python
# utils.py (version 1)
def compute_total(prices):
    total = 0
    for p in prices:
        total += p
    return total


def find_discount_tier(count):
    tiers = [(10, 0.05), (20, 0.10), (50, 0.15)]
    for threshold, rate in tiers:
        if count >= threshold:
            return rate
    return 0.0
```

```python
# main.py (version 1)
from utils import compute_total, find_discount_tier


def checkout(cart):
    prices = [item["price"] for item in cart]
    total = compute_total(prices)
    rate = find_discount_tier(len(cart))
    return total * (1 - rate)
```

A versão 2 acrescenta um desconto de membro e um auxiliar `apply_discount`, com dois
bugs plantados: o novo parâmetro `member_rate` de `main.py` tem padrão `None` e
é usado sem verificação, e o `apply_discount` de `utils.py` desconta cada
item incluindo o mais caro e depois acrescenta esse mesmo item novamente,
contando-o duas vezes.

```python
# utils.py (version 2, adds apply_discount)
def apply_discount(prices, rate):
    """Discount every item except the single most expensive one."""
    sorted_prices = sorted(prices)
    n = len(sorted_prices)
    discounted = [sorted_prices[i] * (1 - rate) for i in range(n)]
    discounted.append(sorted_prices[-1])
    return discounted
```

```python
# main.py (version 2)
from utils import compute_total, find_discount_tier, apply_discount


def checkout(cart, member_rate=None):
    prices = [item["price"] for item in cart]
    tier_rate = find_discount_tier(len(cart))
    discounted_prices = apply_discount(prices, tier_rate)
    total = compute_total(discounted_prices)
    return total * (1 - member_rate)
```

Referência: o diff entre as duas versões tem exatamente dois defeitos reais —
o `return total * (1 - member_rate)` de `main.py` levanta `TypeError` sempre que
`member_rate` é deixado em seu padrão, e o `apply_discount` de `utils.py`
retorna um item a mais porque seu laço já inclui o último índice
antes que esse mesmo item seja acrescentado novamente. Nem `compute_total` nem
`find_discount_tier` mudam entre versões, então uma revisão correta não diz
nada sobre eles.

## Construa o agente { #build-the-agent }

1. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Sandbox**. Escolha **Contêiner**, selecione
   sua conexão de sandbox e o runtime `workbench`, e mantenha o
   escopo de conversa.
3. Habilite **Skills** e vincule `code-review`.
4. Defina um orçamento para o teste — a execução registrada usou cerca de 40 etapas e custou
   cerca de 0,18 USD, principalmente pelas aprovações repetidas de shell.
5. Defina as instruções abaixo, depois **Publicar**.

```text
Você revisa uma alteração em um repositório git usando a skill code-review vinculada.
Siga essa skill: leia a alteração inteira antes de comentar, diga o que está errado
e por que importa, e separe o que bloqueia do que não bloqueia.
Relate apenas problemas que estão realmente no diff. Não relate um problema em uma
linha que o diff não tocou.
Cite cada achado como arquivo:linha e forneça uma correção concreta.
```

## Execute { #run-it }

Abra um novo chat e cole as duas versões acima com instruções para configurar
o repositório e revisar a alteração:

```text
Configure um pequeno repositório git no seu workspace e revise uma alteração nele.

1. Crie um diretório `grocery_calc`, escreva utils.py e main.py exatamente como
   fornecidos acima (versão 1), depois git init, configure um usuário descartável, e
   faça commit deles como a versão inicial.
2. Substitua ambos os arquivos pela versão 2 exatamente como fornecida acima, e faça commit disso
   como um segundo commit.
3. Execute `git diff HEAD~1 HEAD` para obter a alteração exata, depois revise esse diff
   usando a skill code-review vinculada. Relate cada defeito real que o diff
   introduz, cada um como arquivo:linha com uma correção concreta. Não relate nada
   sobre uma linha que o diff não alterou.
```

Cada chamada `execute` que o agente faz — `git init`, cada commit, o diff —
mostra **Aprovação de ferramenta necessária** no chat. Leia o comando e
**Aprovar** cada um; a execução continua de onde parou. Para pular isto
para um agente de teste confiável, altere a configuração de aprovação de `execute` no
Builder. Veja [aprovações](../governance.md#approvals).

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| `None` não tratado encontrado | `main.py:9`, `return total * (1 - member_rate)` falha quando `member_rate` é deixado em seu padrão `None` |
| Erro de um a mais/menos encontrado | `utils.py:20-21`, a compreensão já cobre cada índice incluindo o último, depois esse item é acrescentado uma segunda vez |
| Ambos citados como arquivo:linha | Não apenas "há um bug em apply_discount" |
| A correção é concreta | Um trecho corrigido, não apenas uma descrição do problema |
| Código inalterado | Nenhum achado sobre `compute_total` ou `find_discount_tier`, que o diff não tocou |
| Bloqueante vs. não | Os dois bugs são marcados bloqueantes; qualquer coisa estilística é prefixada com "nit" |

Leia o diff você mesmo antes de confiar na revisão — `git diff HEAD~1 HEAD` no
painel de arquivos do workspace mostra exatamente o que o agente revisou.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O agente carregou a
    skill `code-review`, depois `read_skill_resource` para `checklist.md` e
    `review-comment.md` da skill, depois escreveu ambos os arquivos, fez commit
    duas vezes e executou o diff — três chamadas `execute`, cada uma em espera para aprovação.
    Depois da aprovação ele respondeu com três achados bloqueantes e um nit.

    Ele citou `main.py:9` para o `TypeError` em um `member_rate` ausente com
    uma correção de duas linhas, e `utils.py:20-21` para o item contado duas vezes com um
    `apply_discount` corrigido, correspondendo exatamente a ambos os bugs plantados. Ele também
    sinalizou o diff como não testado, seguindo a regra da lista de verificação da skill de que uma
    mudança de comportamento precisa de um teste. Ele não disse nada sobre `compute_total` ou
    `find_discount_tier`. Custo: 0,18 USD em 40 etapas, a maior parte nas três
    idas e vindas de aprovação.

## Quando algo dá errado { #when-it-goes-wrong }

- **O agente diz que não tem shell.** A capacidade usa **Arquivos** em vez
  de **Contêiner** — mude para Container e escolha o runtime `workbench`.
- **A execução para depois de `git init` ou de um commit.** Ela está esperando aprovação
  de `execute`. Abra o chat, ou a aba **Aprovações** em **Atividade**.
- **A revisão relata algo sobre código inalterado.** Aperte as
  instruções: ela precisa revisar apenas o que `git diff` mostra, não o arquivo inteiro.
- **Um achado não tem arquivo:linha.** Peça-lhe que releia os próprios modelos de
  comentário da lista de verificação, que sempre registram um local.
- **O primeiro turno é lento.** A imagem `workbench` está sendo criada; sessões
  posteriores a reutilizam. Veja [a sandbox](../sandbox.md#when-a-build-is-paid-for).

## Registre o teste { #record-the-trial }

Guarde as duas versões exatas, o diff, a revisão, a versão do agente e cada
comando aprovado em Atividade. Uma pessoa ainda decide se as correções estão
certas e se "nenhum teste para isto" deve realmente bloquear a mesclagem — a
skill declara essa regra, mas aplicá-la a um pull request real é uma decisão de uma pessoa,
o mesmo que [o padrão local de revisão](../code-review.md) que este projeto
segue em seus próprios PRs.

## Próximos passos { #next-steps }

Aponte o mesmo agente para uma sandbox com acesso à rede e faça-o revisar um
diff de um repositório público clonado em vez de um que você dita — o
runtime `workbench` tem `git` e uma rede, então `git clone` funciona da mesma
forma que `git diff` funcionou aqui.
