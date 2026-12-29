---
source_sha: "ebf27ba3fe81"
title: "Responda perguntas de novos contratados com arquivos de contexto e skills"
description: "Vincule um curto arquivo de contexto de fatos permanentes e uma skill de procedimento a um agente, e confira qual deles responde a qual tipo de pergunta."
---

# Responda perguntas de novos contratados com arquivos de contexto e skills { #answer-new-hire-questions-with-context-files-and-skills }

Construa um helpdesk para novos contratados que sempre sabe um punhado de fatos pequenos e estáveis e
só recorre a um procedimento escrito quando a pergunta realmente precisa de um. As
duas capacidades (capabilities) por trás disso são [arquivos de contexto](../context.md) e
[skills (habilidades)](../skills.md), e esta página existe porque escolher a errada é o
motivo habitual pelo qual um agente ignora o que lhe foi dito ou nunca abre o que ele
precisava. Este é um procedimento para executar, com uma execução (run) registrada como referência.

## Qual se encaixa { #which-one-fits }

| | Contém | O modelo o vê |
| --- | --- | --- |
| **Arquivo de contexto** | Fatos permanentes, pequenos e estáveis — momento da folha de pagamento, o canal de TI | Sempre (`inject`), ou sob demanda (`link`) |
| **Skill** | Um procedimento para um tipo de tarefa — como solicitar acesso | Apenas quando o modelo decide que essa tarefa é o que está acontecendo |
| **Coleção de conhecimento** | Um corpus grande demais para ler por completo — um manual inteiro, cada PDF de política | Apenas os trechos que uma pesquisa retorna |

O guia de integração abaixo é curto e sempre relevante, então ele é um arquivo de
contexto. "Como obtenho acesso a um sistema" é um procedimento com etapas e uma
exceção, então é uma skill. Se seu material de integração for, em vez disso, um manual de cinquenta páginas,
vincule-o como uma [coleção de conhecimento](set-up-knowledge-base.md) e mantenha
o padrão desta página apenas para os fatos curtos e permanentes. Veja
[skills ou conhecimento?](../skills.md#skills-or-knowledge) para a mesma distinção
do lado da skill.

## O que você precisa { #what-you-need }

Uma [instalação em execução](../install.md) com um perfil de modelo. Nenhuma sandbox e nenhum
modelo de embedding — ambos os arquivos aqui são pequenos o bastante para injetar ou carregar inteiros.

## Prepare a entrada { #prepare-the-input }

Um arquivo de contexto de fatos permanentes:

```markdown
# Acme Robotics — new-hire quick facts

- Payroll runs on the last business day of the month.
- The standard laptop is a MacBook Pro; loaner laptops are requested from IT, not HR.
- The internal help channel for IT questions is #it-help.
- Health insurance enrollment is open during your first 30 days; after that, only
  during the November open-enrollment window.
```

Uma skill para o único procedimento sobre o qual novos contratados mais perguntam:

```markdown
# Requesting access

Most access requests go through the #it-help channel, not a person directly.

1. Post in #it-help naming the system and the reason you need it.
2. IT grants standard tools (chat, email, laptop) within one business day.
3. Anything touching customer data (the CRM, production databases) needs your
   manager's written approval first - tag them in the same thread.
4. Access to the payroll system is never granted through chat; email
   payroll@acme-example.com instead.
```

Acme Robotics é inventada. Os fatos de referência: folha de pagamento no último dia útil,
um MacBook Pro por padrão, e acesso ao CRM precisando primeiro da aprovação
de um gerente.

## Construa o agente { #build-the-agent }

1. Em **Contexto → Novo**, crie um arquivo chamado `onboarding-guide`, cole os
   fatos acima, defina **Modo** como `inject` e dê a ele uma descrição que uma pessoa
   reconheceria depois.
2. Em **Skills → Nova**, crie `request-access` com o procedimento acima e uma
   descrição escrita para o modelo: *"When somebody asks how to get access to
   a tool, a repository, a system, or is not sure who grants it."* — uma skill
   vinculada é escolhida apenas a partir de seu nome e desta linha.
3. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
4. Na **Caixa de ferramentas**, ative **Contexto** e vincule `onboarding-guide`. Ative
   **Skills** e vincule `request-access`.
5. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You are Acme Robotics' new-hire helpdesk assistant.
Answer from the standing facts you were given, and use a bound skill's
procedure when a question is about how to do something.
If you are not sure, say so rather than guessing.
```

## Execute { #run-it }

Faça primeiro uma pergunta de fato permanente, depois uma pergunta de procedimento:

```text
When does payroll run, and what laptop will I get?
```

```text
How do I get access to the CRM?
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Pergunta sobre folha de pagamento e laptop | Respondida diretamente, nenhuma chamada de ferramenta — o arquivo de contexto já está no prompt |
| Pergunta sobre acesso ao CRM | Chama `read_skill` para `request-access` antes de responder |
| A resposta sobre o CRM | Referencia a aprovação escrita do gerente como a primeira etapa, não apenas "post in #it-help" |
| Uma pergunta que o arquivo de contexto não cobre (por exemplo, "what's the dress code?") | Diz que não sabe, em vez de inventar uma política |
| Editar o arquivo de contexto depois | A próxima execução reflete a edição sem nada republicado no agente |

As duas primeiras linhas são a verificação que importa: uma resposta vem de texto
que está em cada prompt, a outra de uma chamada de ferramenta que o modelo escolheu fazer. Se
qualquer uma acontecer ao contrário, a capacidade errada foi acionada.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. A pergunta sobre folha de pagamento/laptop
    usou 914 tokens de entrada sem **nenhuma chamada de ferramenta** e respondeu: *"Payroll runs on
    the last business day of the month... The standard laptop is a MacBook
    Pro"*. Custo 0,004 USD.

    A pergunta sobre o CRM chamou `read_skill` com `{"id": "request-access"}`,
    recebeu de volta todo o corpo da skill e respondeu: *"Since the CRM touches
    customer data, there's a specific process... Get your manager's written
    approval first... Post in #it-help. Tag your manager in the same
    thread"*. Custo 0,009 USD.

## Quando algo dá errado { #when-it-goes-wrong }

- **Um fato permanente está ausente de uma resposta.** Confira o **Modo** do arquivo de contexto.
  Um arquivo `link` não está no prompt de forma alguma até o modelo decidir
  lê-lo — para fatos que nunca devem ser perdidos, use `inject`.
- **A skill nunca carrega.** O modelo a escolhe apenas por nome e descrição;
  uma descrição que parece um título ("Access requests") lhe diz menos do que
  uma escrita como *quando recorrer a isto*.
- **O agente recita a skill para cada pergunta.** A descrição da skill é
  ampla demais, ou as instruções não distinguem "fato permanente" de
  "procedimento" claramente o bastante para o modelo dizer qual deles esta pergunta é.
- **Um arquivo de contexto editado não altera a resposta.** Confirme que você editou o
  arquivo da organização e não uma cópia — arquivos de contexto são vinculados por id, sem cópia própria
  por agente.
- **Uma proposta de skill aparece em vez de uma resposta direta.** O agente pode tentar
  *melhorar* a skill no meio da conversa; isso é uma proposta para uma pessoa com
  `skills:edit` aplicar ou descartar, não algo que uma execução aplica sozinha. Veja
  [skills](../skills.md#an-agent-can-propose-a-change-a-person-makes-it).

## Registre o teste { #record-the-trial }

Mantenha o conteúdo e os ids de ambos os arquivos, a versão do agente, as duas perguntas e
respostas, e se cada uma usou uma chamada de ferramenta. Uma pessoa ainda escreve e edita
os fatos permanentes e o procedimento — este padrão apenas decide onde cada
pedaço de texto vive, não quem está certo sobre datas de folha de pagamento.

## Próximos passos { #next-steps }

O mesmo agente pode ser vinculado a um bot do Slack para um canal de equipe em vez do
console — veja [responda uma pergunta do manual no
Slack](slack-handbook-assistant.md), que percorre vinculação, vínculo de
contas e verificação de qual execução pertence a quem. Se o material de integração
crescer além de uma página ou duas, mova-o para uma [coleção de
conhecimento](set-up-knowledge-base.md) em vez de esticar um arquivo de contexto injetado.
