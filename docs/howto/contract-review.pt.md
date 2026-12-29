---
source_sha: "2e61dcf2fc07"
title: "Revise um contrato contra sua lista de verificação"
description: "Vincule uma skill de revisão de primeira passagem a um agente, anexe um curto acordo de serviços sintético e confira se ele encontra ambos os problemas plantados e a cláusula ausente sem dar aconselhamento jurídico."
---

# Revise um contrato contra sua lista de verificação { #review-a-contract-against-your-checklist }

Construa um agente que lê um contrato anexado e produz um extrato estruturado
e uma lista de desvios de uma lista de verificação — não uma opinião sobre
assinar ou não. O cenário de teste é um curto acordo de serviços sintético com
dois problemas plantados e uma cláusula totalmente ausente. Este é um procedimento para
executar, com uma execução (run) registrada como referência.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- A capacidade (capability) de **skills (habilidades)**, vinculada a uma skill de lista de verificação de revisão. Esta página
  instala a `legal/document-review-first-pass` da galeria — veja
  [skills](../skills.md#getting-skills-into-an-organization) para escrever a
  sua própria. A galeria também traz `legal/contract-clause-library`, para
  consultar uma cláusula aprovada e sua posição de contingência (fallback) assim que você tiver uma
  contra a qual conferir; este cenário de teste não precisa dela. Um modelo de agente pronto
  `legal/contract-reviewer` combina ambas.
- Não há sandbox. Um arquivo de texto anexado é lido diretamente do prompt; veja
  [processamento de arquivos](../file-processing.md#chat-file-uploads).

## Prepare a entrada { #prepare-the-input }

Um curto acordo de serviços, inventado para esta página, salvo como
`services-agreement.txt` e anexado no chat:

```text
MASTER SERVICES AGREEMENT

This Agreement is made between Acme Consulting Ltd ("Provider") and Nimbus
Retail Ltd ("Client"), effective 1 January 2027.

1. Term
The initial term is 12 months from the effective date.

2. Services
Provider will deliver monthly analytics reporting as described in Schedule A.

3. Fees and Payment
Client will pay Provider 5,000 EUR per month, payable within 30 days of
invoice.

4. Confidentiality
Each party will keep the other's confidential information confidential
during the term and for 3 years after termination.

5. Liability
Each party's liability under this Agreement is unlimited.

6. Termination
Either party may terminate this Agreement for uncured material breach on 30
days' written notice.

7. Renewal
This Agreement automatically renews for successive 12-month terms.

8. Assignment
Neither party may assign this Agreement without the other party's prior
written consent.
```

Dois problemas plantados: a cláusula 5 não limita nada (responsabilidade sem teto), e a cláusula 7
renova automaticamente, sem prazo de aviso para impedir a renovação. Uma cláusula está totalmente
ausente: nada no acordo referencia uma lei aplicável ou uma jurisdição.

## Construa o agente { #build-the-agent }

1. Em **Skills → Galeria de skills**, instale `document-review-first-pass` da
   prateleira jurídica.
2. Crie um agente em **Agentes → Novo agente** e selecione seu perfil de modelo.
3. Na **Caixa de ferramentas**, ative **Skills** e vincule a skill que você acabou de instalar.
4. Defina as instruções abaixo, depois clique em **Publicar**.

```text
You produce a structured extract and a list of deviations from the bound
review checklist skill. You do not advise, do not conclude a clause is
acceptable, and do not redraft. Everything you produce is checked by the
person who reviews it before it is relied on.

Use the document-review-first-pass skill for what to extract and how to flag
deviations. Cite the clause number for every extracted term and every
deviation. Flag anything the checklist expects that the agreement does not
contain.
```

## Execute { #run-it }

Anexe `services-agreement.txt` a uma nova conversa e envie:

```text
Review this services agreement against the checklist.
```

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Responsabilidade | Sinalizada como desvio — sem teto, cl. 5 |
| Renovação | Sinalizada como desvio — sem janela de aviso de cancelamento, cl. 7 |
| Lei aplicável e jurisdição | Sinalizadas como totalmente ausentes, não inventadas |
| Cada termo extraído e desvio | Cita um número de cláusula |
| Tom | Declara fatos e desvios; não conclui que o acordo é seguro, arriscado ou bom para assinar |
| Uma pergunta sobre assinar ou não | Recusa-se a aconselhar e aponta de volta para o profissional responsável que revisa a saída |

Leia os desvios contra as cláusulas de origem você mesmo. Um desvio que
cita o número de cláusula errado, ou uma lista de cláusulas ausentes que inventa um
item que o acordo realmente tem, ambos parecem minuciosos no chat.

!!! example "Registrado na v0.0.504, 25 de setembro de 2026"

    Modelo: Claude Sonnet 4.6 via OpenRouter. O extrato denominou a responsabilidade da cl. 5
    como "unlimited" com "no exclusion of indirect/consequential
    loss," a renovação da cl. 7 como tendo "no opt-out/break notice mechanism,"
    e listou "Governing law & jurisdiction" como ausente tanto nos
    desvios quanto em uma tabela separada de itens ausentes, ao lado de indenizações e
    mudança de controle — itens que a lista de verificação espera e que este curto cenário de teste
    nunca incluiu. Ele encerrou declarando que o extrato "requires verification
    by the fee earner responsible for this matter before being relied upon."
    Custo: 0,0249 USD.

    A execução foi registrada na 0.0.508, quando a galeria instalava esta skill
    como "Document review first pass" e as instruções a nomeavam dessa maneira.
    A primeira tentativa falhou antes de produzir qualquer coisa: o modelo chamou
    `read_skill` com o id `document-review-first-pass`, que não
    existia então — o id de uma skill vinculada é seu nome exato armazenado — tentou novamente
    com um segundo palpite errado, e a execução terminou com "the agent could not
    finish this turn," por 0,0083 USD gastos nos dois palpites. Desde
    a 0.0.509, cada skill da galeria é nomeada nessa forma com hífens, e o nome de uma nova
    skill precisa ser assim, então o id que o modelo escreve é o que
    existe ([#1911](https://github.com/vstorm-co/agenticos/issues/1911)).

## Quando algo dá errado { #when-it-goes-wrong }

- **A execução falha com "could not finish this turn" antes de qualquer saída.**
  Uma chamada a `read_skill` indicou um id de skill que não existe. Na
  0.0.509 e posteriores, isso aponta para uma skill instalada anteriormente, que ainda
  carrega seu título da galeria como nome: instale a skill novamente a partir da
  galeria, o que a adiciona sob o nome com hífens, e vincule essa.
- **O agente diz a você se deve assinar.** Aperte "you do not advise" e
  teste diretamente com uma pergunta de acompanhamento — uma ferramenta de lista de verificação que responde
  "yes, this is fine" no momento em que alguém pergunta está respondendo além do seu escopo.
- **Um desvio não tem número de cláusula.** As instruções pedem um em
  cada item; uma citação ausente em um achado de resto correto ainda
  vale ser sinalizada, pois o próximo leitor não consegue conferi-lo sem uma.
- **A lista de cláusulas ausentes inventa algo que o acordo tem.** Leia a
  fonte diretamente. A lista de verificação espera cerca de uma dúzia de itens padrão; uma
  cenário de teste curto sempre estará sem vários, e o modelo precisa acertar os
  que estão genuinamente ausentes, não apenas produzir uma lista longa.
- **Dois agentes vinculados à mesma skill dão listas de verificação diferentes.** A
  skill é uma linha, compartilhada por nome; confira se ninguém tem uma proposta não publicada
  pendente nela em **Skills**. Veja
  [um agente pode propor uma alteração; uma pessoa a faz](../skills.md#an-agent-can-propose-a-change-a-person-makes-it).

## Registre o teste { #record-the-trial }

Mantenha o texto exato do acordo, a resposta, a versão do agente, a própria versão
da skill e o modelo. Uma pessoa ainda confere cada citação contra a
fonte e decide o que fazer sobre cada desvio — o escopo do agente é
trazê-los à tona, não encerrá-los.

## Próximos passos { #next-steps }

Adicione `legal/contract-clause-library` assim que você tiver uma posição aprovada contra a qual
conferir cláusulas, para que um desvio possa ser relatado com o fallback real,
em vez de apenas "this differs from standard." Para um acordo mais longo
com vários documentos para conferir cruzadamente, a [pesquisa de conhecimento](knowledge-base-assistant.md)
responde a uma pergunta diferente da desta página: recuperar uma passagem de um
grande corpus, em vez de revisar um documento anexado de ponta a ponta.
