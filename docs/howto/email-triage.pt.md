---
source_sha: "aa3007c21550"
title: "Faça a triagem da sua caixa de entrada e rascunhe respostas"
description: "Conecte uma caixa de correio como um gatilho de evento consultado periodicamente e faça um agente rascunhar respostas ou extrair itens de ação — nunca enviar nada."
---

# Faça a triagem da sua caixa de entrada e rascunhe respostas { #triage-your-inbox-and-draft-replies }

Conecte uma caixa de correio do Gmail como um [gatilho de evento](../triggers.md#gmail-1-minute-and-no-secret-anywhere)
e faça um agente ler cada nova mensagem e produzir um rascunho de resposta ou uma lista de
itens de ação. Este é um procedimento para executar, não um relatório de uma implantação medida —
ele precisa de uma conta Gmail real e de um cliente OAuth do Google que a implantação não
tem configurado aqui, então nada nesta página foi disparado contra uma caixa de correio ao vivo.

## O que o agente pode e não pode fazer com e-mail { #what-the-agent-can-and-cannot-do-with-mail }

Leia isto antes de conectar qualquer coisa, porque isso decide se a página abaixo
vale o consentimento OAuth.

**Ele pode ler.** O gatilho do Gmail consulta a caixa de correio conectada a cada minuto, ou com a
frequência que sua configuração **Verificar novos e-mails a cada** disser, e entrega ao agente o assunto, o remetente e o corpo de uma nova
mensagem. A implantação pede ao Google apenas o
escopo `gmail.readonly` — nada mais é solicitado na tela de consentimento, então não há
concessão (grant) mais ampla da qual depender acidentalmente.

**Ele não pode enviar, e não pode criar um rascunho real do Gmail.** O agente construído nesta
página não tem ferramenta que chame a API de envio ou de rascunhos do Gmail. O que os modelos abaixo
chamam de "rascunho" é o texto de resposta do agente, escrito na execução (run) que disparou — ele cai
em **Atividade**, na conversa dessa execução, como uma mensagem que uma pessoa ainda precisa ler
e colar em um e-mail de saída ela mesma. Nada é enviado em seu nome, e
nada é escrito de volta na caixa de correio. Para ter a resposta escrita no
tópico da caixa de correio, como rascunho ou e-mail enviado, depois que uma pessoa a aprovar, use um
fluxo de trabalho (workflow): [responda e-mails com um rascunho aprovado](answer-mail-with-approved-draft.md).

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Um cliente OAuth do Google que o operador da implantação registrou
  (`GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET`, API do Gmail ativada) — este é um
  pré-requisito da *implantação*, não algo que cada organização configura para si.
  Sem ele, o cartão de conexão do Gmail diz isso em vez de um botão que só poderia
  falhar.
- A permissão `mcp:manage`, para conectar a caixa de correio.

## Construa o agente { #build-the-agent }

1. Abra **Routines (rotinas) → Novo gatilho de evento → Gmail → Conectar conta**. O consentimento
   autoriza acesso somente leitura à caixa de correio; conectar não dispara nada e não
   perde nada — a posição da caixa de correio é registrada no momento em que o consentimento
   é concluído.
2. Escolha o que o dispara: qualquer nova mensagem, apenas caixa de entrada ou marcada como importante. Restrinja
   ainda mais com **Assunto contém**, **Remetente contém** ou um rótulo do Gmail —
   todos os três são filtros de substring opcionais, e um não nomeado significa que cada
   mensagem no escopo dispara.
3. Comece a partir de um modelo em vez de um prompt em branco. `GET /trigger-templates`
   lista dois para esta fonte:

   | Modelo | O que ele faz |
   | --- | --- |
   | **Rascunhar uma resposta ao e-mail** | Resume o que o remetente precisa em uma linha, depois rascunha uma resposta para revisão |
   | **Transformar o e-mail em itens de ação** | Extrai cada item de ação, seu responsável e qualquer prazo |

4. Crie um agente para este gatilho disparar, com um perfil de modelo, e publique-o.
   Nenhuma sandbox, nenhuma coleção de conhecimento e nenhuma outra capacidade (capability) é exigida
   para qualquer um dos modelos.
5. Vincule o gatilho ao agente publicado e defina-o como ativo.

O prompt do modelo de rascunho de resposta, literalmente:

```text
An email just arrived - its subject, sender and body are in this message.
Summarise in one line what the sender needs, then draft a reply I can review and
send. Match the sender's tone, answer every question they asked, and keep it
brief.
```

## O que "Executar" significa aqui { #what-run-it-means-here }

Não há entrega assinada para enviar à mão — o Gmail é consultado periodicamente, não empurrado, então
não há URL e nenhum segredo. Duas maneiras de ver o agente trabalhar antes que uma
mensagem real chegue:

- **Executar agora**, no gatilho, dispara o **prompt base do agente sem contexto de entrega**
  — nenhuma mensagem, nenhum remetente, nada para rascunhar uma resposta. Isso prova que o
  agente, seu orçamento e seu estado de publicação estão em ordem, mas não
  exercita a triagem: não há e-mail nessa execução para as instruções do modelo
  agirem sobre ele.
- **Uma mensagem real chegando à caixa de correio conectada** é a única maneira de ver um
  rascunho real. O heartbeat lê o que chegou desde sua última verificação, no
  intervalo de verificação da caixa de correio (um minuto por padrão), até 25 mensagens por verificação — então
  a latência no pior caso é esse intervalo, e uma explosão de lista de e-mails não se transforma
  em centenas de execuções.

## Confira o resultado { #check-the-result }

Depois que uma mensagem real disparar o gatilho, as verificações que se aplicam geralmente:

| Verificação | Referência |
| --- | --- |
| Uma mensagem correspondente ao filtro | Dispara uma vez, e a conversa da execução contém um rascunho de resposta ou uma lista de itens de ação, nunca um e-mail enviado |
| Uma mensagem **não** correspondente a assunto/remetente/rótulo | Não dispara de forma alguma |
| Um e-mail sem pergunta ou tarefa clara | O modelo de itens de ação diz claramente que não há trabalho acionável, em vez de inventar um |
| O próprio status da conexão do Gmail | Mostrado no gatilho; uma consulta com falha é relatada ali, não apenas em um log de container |
| E-mail de antes de a caixa de correio ser conectada | Nunca dispara — o cursor começa no momento em que o consentimento foi concluído |

## Quando algo dá errado { #when-it-goes-wrong }

- **Nada dispara.** Confira o status da conexão do Gmail primeiro — uma consulta quebrada
  é relatada no gatilho. Depois confira o filtro: um **Assunto contém** ou
  **Remetente contém** vazio corresponde a tudo, então um filtro estreito que
  parece certo no papel ainda pode excluir a mensagem que você enviou como teste.
- **Você espera uma resposta enviada e recebe uma mensagem de chat.** Esse é todo o
  projeto aqui, não um bug — veja *O que o agente pode e não pode fazer com e-mail*
  acima. Copie o rascunho para seu cliente de e-mail à mão.
- **Um acúmulo perdido após indisponibilidade.** O Google mantém cerca de uma semana de histórico; um
  cursor mais antigo que isso ressincroniza para agora em vez de reproduzir tudo
  que se acumulou, então uma caixa de correio fora do ar por mais de uma semana tem uma lacuna que nada
  preenche retroativamente.
- **`Executar agora` parece ter funcionado, mas nada útil voltou.** Ele executou o
  agente sem mensagem anexada — esperado, e não uma maneira de testar a própria triagem.
  Aguarde uma entrega real, ou envie a si mesmo um e-mail de teste correspondente.

## Registre o teste { #record-the-trial }

Depois que você puder executar isto contra uma caixa de correio real: mantenha o filtro que você definiu, o
modelo ou prompt usado, algumas execuções disparadas e seus rascunhos, e quem lê
esses rascunhos antes que qualquer coisa seja enviada. Uma pessoa envia cada resposta e arquiva cada
item de ação — este agente apenas prepara o texto.

## Próximos passos { #next-steps }

Para triagem orientada pelo seu próprio aplicativo em vez de uma caixa de correio, veja [faça a triagem de
solicitações de suporte recebidas do seu próprio aplicativo](support-ticket-triage.md), que usa um
webhook assinado que você controla de ponta a ponta e pode ser verificado sem uma conta externa.
