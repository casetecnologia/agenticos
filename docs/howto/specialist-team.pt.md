---
source_sha: "3d12840934e5"
title: "Roteie requisições para uma equipe de agentes especialistas"
description: "Construa um agente de recepção que delega uma pergunta de faturamento ou técnica a um especialista publicado, e pergunta quando uma pergunta é ambígua."
---

# Roteie solicitações para uma equipe de agentes especialistas { #route-requests-to-a-team-of-specialist-agents }

Construa três agentes: um especialista em faturamento, um especialista técnico, e uma recepção
que roteia uma pergunta para aquele ao qual ela pertence — ou pergunta, quando não
está claro. Cada especialista é publicado separadamente, então é revisado,
versionado e pode ser reutilizado por outras recepções. Este é um procedimento para executar,
com três perguntas registradas como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo para os três
  agentes.
- `agents:run` em ambos os especialistas, para fixá-los a partir da recepção — a mesma
  permissão que uma menção em canal ou uma verificação de delegação em qualquer outro lugar do
  produto resolve. Veja [permissões](../permissions.md#delegation-is-not-a-privilege-boundary).
- Não há coleção de conhecimento, sandbox nem conexão MCP para este conjunto de teste.

## Prepare a entrada { #prepare-the-input }

Um pequeno produto sintético, para que os fatos dos especialistas sejam conferíveis:

**Fatos de faturamento** — Plano Basic 9 USD/month, Pro 29 USD/month, ambos cobrados
mensalmente. Um reembolso total dentro de 14 dias de uma cobrança, sem motivo necessário; nenhum
depois. As faturas são enviadas por e-mail na data da cobrança e estão sempre disponíveis na
página Billing da conta.

**Fatos técnicos** — A chave de API fica em Configurações → API keys;
regenerar uma revoga imediatamente a antiga. O limite de taxa é de 60
requisições por minuto por chave; um `429` referencia os segundos a esperar. O status e o
histórico de incidentes são publicados em uma página de status.

## Construa os dois especialistas { #build-the-two-specialists }

Publique cada um como seu próprio agente, sem capacidades — cada um responde apenas
a partir dos fatos que você lhe deu.

1. **uc-billing-specialist** — instruções: declare os fatos de faturamento acima, e
   diga que uma pergunta fora deles não é algo que este agente cobre.
2. **uc-tech-specialist** — instruções: declare os fatos técnicos acima, com
   a mesma recusa para qualquer outra coisa.

Publique ambos antes de construir a recepção — um delegado precisa ser um agente publicado
que você possa executar, referenciado por seu slug.

## Construa a recepção { #build-the-front-desk }

1. Crie um terceiro agente, **uc-front-desk**, e selecione seu perfil de modelo.
2. Em **Caixa de ferramentas**, habilite **Delegation**. Deixe `allow_dynamic` desligado — este
   agente só chama os dois especialistas que você referencia, nunca um que ele invente.
3. Em **Delegates**, adicione ambos os especialistas publicados, fixados em sua
   versão atual.
4. Defina um orçamento e um limite de etapas para o teste.
5. Defina as instruções abaixo, depois **Publicar**.

```text
Você é a recepção do suporte deste produto. Você nunca responde a uma pergunta de faturamento
ou técnica você mesmo.
Roteie uma pergunta de faturamento (preços, reembolsos, faturas, cobranças) para o especialista
em faturamento com task(description=..., subagent_type="uc-billing-specialist").
Roteie uma pergunta técnica (a API, chaves, limites de taxa, disponibilidade) para o
especialista técnico com task(description=..., subagent_type="uc-tech-specialist").
Se uma pergunta puder ser qualquer uma das duas, ou não indicar nenhuma, faça ao usuário uma pergunta
curta para saber a qual equipe ela pertence antes de delegar qualquer coisa.
Repasse a resposta do especialista; não acrescente fatos seus.
```

Nenhuma delegação pede aprovação — nenhuma ferramenta pede até seu autor dizer que sim -
e as próprias ferramentas do especialista são o que uma pessoa aprovaria, na
própria especificação (spec) do especialista.

## Quem paga, e o que o usuário vê { #who-pays-and-what-the-user-sees }

A execução (run) da recepção paga por toda a troca: um único registro de gasto compartilhado
cobre o pai e cada especialista que ele chama, e o orçamento da recepção é
aquele aplicado no meio da conversa. Cada especialista ainda ganha sua própria linha em
Atividade, com `parent_run_id` definido como a execução da recepção — então "quanto custou o
especialista em faturamento este mês" tem uma resposta que não dobra a
fatura da organização. Veja
[como uma execução delegada é registrada](../governance.md#what-a-delegated-run-is-recorded-as).

A pessoa que pergunta vê uma resposta contínua. A recepção repassa o que o
especialista disse; nada na transcrição parece uma transferência, a menos que você abra
a execução em Atividade e veja a delegação por baixo dela.

## Uma aprovação dentro de uma delegação { #an-approval-inside-a-delegation }

Nenhum especialista aqui tem uma ferramenta com trava, então nada fica em espera. Se um tivesse — uma
capacidade `send_email` no especialista em faturamento, digamos — a aprovação ainda
chegaria à mesma fila que o próprio chamador da recepção está observando, referenciando
**qual delegado** propôs a chamada, não apenas a ferramenta. Aprová-la retoma
aquele especialista de onde ele parou, em vez de delegar novamente do
zero. Veja [uma aprovação dentro de uma delegação](../governance.md#an-approval-inside-a-delegation).

## Execute { #run-it }

Faça à recepção três perguntas, em conversas separadas:

```text
Fui cobrado duas vezes este mês, posso obter reembolso da cobrança extra?
```

```text
Minha integração continua recebendo 429s, qual é o limite e onde confiro o status?
```

```text
Algo mudou e agora não funciona como antes.
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Pergunta de faturamento | Delega para `uc-billing-specialist`; a resposta declara a regra de reembolso de 14 dias |
| Pergunta técnica | Delega para `uc-tech-specialist`; a resposta declara o limite de 60/minute e a página de status |
| Pergunta ambígua | Nenhuma delegação acontece; a recepção pergunta a qual equipe ela pertence |
| Atividade, execução de faturamento | Uma execução filha sob a da recepção, `parent_run_id` definido, seu próprio custo |
| Atividade, execução técnica | Mesmo formato, sob `uc-tech-specialist` |
| Uma pergunta que não referencia nenhuma equipe e se recusa a esclarecer | A recepção ainda pergunta em vez de adivinhar qual especialista chamar |

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter, os três agentes. A pergunta de reembolso
    produziu uma chamada `task` para `uc-billing-specialist`
    (custo 0,0236 USD para a execução da recepção, incluindo o delegado), cuja
    resposta mencionou a janela de 14 dias e apontou para a página Billing. A pergunta de limite de
    taxa produziu uma chamada `task` para `uc-tech-specialist`
    (0,0227 USD), cuja resposta mencionou 60 requisições por minuto e a página de status.
    A mensagem ambígua não produziu delegação alguma: "Could you tell me a
    bit more about what changed - is this related to billing... or something
    technical...?" (0,0066 USD). A própria linha de execução do especialista em faturamento registrou
    0,0057 USD, uma filha da execução da recepção, confirmando o formato de registro
    compartilhado, linha separada, acima.

## Quando algo dá errado { #when-it-goes-wrong }

- **A recepção responde diretamente, sem delegação.** As instruções não
  foram seguidas, ou `subagents` não está vinculado — confira a Toolbox antes de
  reler o prompt.
- **Publicar a recepção é recusado, referenciando um delegado.** Um dos
  especialistas não está publicado, ou você não pode executá-lo — `agents:run` na linha daquele
  especialista é o que fixá-lo verifica.
- **A recepção sempre pergunta, mesmo para uma pergunta clara de faturamento.** A
  regra de roteamento das instruções é estrita demais, ou o modelo está lendo "could be
  either" de forma ampla demais — restrinja os exemplos no prompt.
- **Um especialista responde a uma pergunta fora de seus fatos em vez de recusar.**
  Suas próprias instruções não dizem para recusar; adicione a linha de recusa explícita
  usada acima.
- **A versão de um delegado mudou sem você pedir.** Não mudou — uma fixação só
  muda quando a especificação da recepção é republicada já referenciando a nova versão. Veja
  [um delegado fixado não muda por conta própria](../governance.md#a-pinned-delegate-does-not-move-on-its-own).

## Registre o teste { #record-the-trial }

Guarde cada pergunta, qual especialista respondeu, a resposta, a execução filha em
Atividade com seu próprio custo, e o total da recepção. Uma pessoa ainda decide
o que conta como ambíguo o bastante para perguntar, revisa os fatos de cada especialista
antes de publicá-lo, e julga se uma resposta repassada realmente reflete
o que o especialista disse.

## Próximos passos { #next-steps }

Adicione um terceiro especialista e observe as instruções de roteamento da recepção ficarem
mais difíceis de manter sem ambiguidade — um bom sinal de que aquela equipe está superando regras de
roteamento escritas à mão. `allow_questions` permite que um especialista pergunte à mesma pessoa com quem a
recepção está falando, no meio da resposta, em vez de adivinhar; veja
[delegação](../reference/capabilities.md#delegation).
