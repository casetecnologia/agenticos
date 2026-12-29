---
source_sha: "c57f1845adb8"
---

# Configurar uma base de conhecimento { #set-up-a-knowledge-base }

Fazer um agente responder a partir dos seus próprios documentos, de ponta a ponta. Cerca de vinte
minutos, nenhum terminal, e uma decisão no caminho que não pode ser desfeita.

[Processamento de arquivos](../file-processing.md) explica o pipeline; esta é a
receita.

## 1. Crie a coleção { #1-create-the-collection }

**Conhecimento → New**. Dê a ela um nome que uma pessoa reconheceria — é o que
alguém escolhe de uma lista depois — e um escopo, que decide se ela é
sua ou da organização. Você pode renomeá-la ou mudar a sua descrição depois
na sua página: **Mais ações → Edit details**. Uma renomeação não muda nada que está
indexado.

!!! danger "O modelo de embedding está congelado na criação"

    É a única escolha nesta página que você não pode mudar depois. A coluna de
    vetor é criada na largura desse modelo, e dois modelos de largura igual ainda
    escrevem em espaços *diferentes* — então a busca continuaria comparando vetores que
    não significam a mesma coisa.

    Mudar de ideia depois significa criar uma nova coleção e reingerir
    tudo. O formulário oferece os modelos que o provedor escolhido serve e
    pré-seleciona o primeiro; pegue-o a menos que você tenha um motivo para não, e se você
    tiver um, veja [Escolhendo um modelo](../choosing-models.md#embeddings-are-a-separate-permanent-choice).

Sob **Embeddings**, escolha o provedor que serve o modelo e a chave do cofre
que paga por ele. Ambos são exigidos: não há chave de embedding de toda a implantação,
então uma coleção sem uma é recusada aqui em vez de criada e deixada
incapaz de indexar o seu primeiro documento. A chave tem de ser uma para o provedor
escolhido; se a organização ainda não tem nenhuma, o formulário ao lado do seletor armazena
uma. O provedor e a chave podem ser mudados depois, o modelo não — veja
[Processamento de arquivos](../file-processing.md#embeddings-the-model-whose-endpoint-answers-and-whose-key-pays).

**Ollama** também está na lista de provedores. Ele não toma nenhuma chave: escolha-o, um dos seus
modelos, e o **servidor** no qual ele responde — uma conexão de serviço registrada sob
Knowledge → Integrations, a própria da organização ou uma que o administrador da implantação
registrou para todos — e os documentos da coleção nunca
saem da própria rede da implantação. A mesma aba guarda servidores OCR para
LiteParse, escolhidos sob as configurações de parsing. Para fazer embedding por meio de um gateway compatível com OpenAI em vez disso, adicione
ele ali como uma conexão com estilo de API *OpenAI-compatible* e, se ele quiser uma chave, uma chave do cofre da organização; depois escolha **Custom (OpenAI-compatible)**, digite o modelo e pressione **Test** antes de criar
a coleção. Uma mudança para outro endpoint depois é testada contra os trechos armazenados da mesma forma.

Uma base de conhecimento criada contra um nome de coleção que já existe adota
o provedor e a chave dessa coleção em vez disso — uma faltante incluída, porque
cada linha em uma coleção tem de fazer embedding da mesma forma. Dê a tal coleção
uma chave na sua própria página depois.

## 2. Decida como documentos são lidos { #2-decide-how-documents-are-read }

Cada coleção carrega as suas próprias configurações de ingestão, e cada envio pode
sobrepô-las. Os padrões são sensatos; estas são as três que valem um pensamento.

**Qual analisador lê um PDF.**

| | O que é | Escolha-o quando |
|---|---|---|
| `pymupdf` | Local, rápido, gratuito — e o único que extrai imagens embutidas para descrição | Documentos com texto primeiro. Comece aqui |
| `liteparse` | Local, ciente de layout, mantém tabelas como grades ASCII em vez de achatá-las | Documentos cujo significado está nas suas tabelas |
| `llamaparse` | Um serviço de nuvem, cobrado por página, retorna markdown | Documentos escaneados ou difíceis que os dois locais mutilam — e você aceita as páginas saindo |

**Quando ativar o OCR.** Ligado para escaneamentos e fotografias de documentos, desligado caso contrário. Ele
é mais lento e inventa caracteres em texto limpo.

**Como páginas são cortadas em trechos.** `recursive` divide na estrutura e é o
padrão certo; `markdown` segue títulos, que é melhor quando os seus documentos
genuinamente os têm; `fixed` é uma contagem bruta de caracteres, para quando os outros dois
produzem absurdo.

!!! tip "Mude uma coisa por vez"

    Essas configurações interagem. Se a recuperação for pobre, mude o analisador *ou* a
    divisão em trechos, reingira um documento, e faça a mesma pergunta de novo.

## 3. Coloque documentos dentro { #3-put-documents-in }

Duas formas, e você pode usar ambas em uma coleção.

**Envie** arquivos diretamente — o analisador que você escolheu os lê, os divide em trechos, faz embedding
deles, e o documento mostra como `processing` até isso terminar.

**Sincronize uma fonte** — uma pasta do Google Drive ou um bucket S3, relido em um
agendamento, então a coleção segue a pasta em vez de uma cópia dela. Veja
[Configurar fontes de sincronização](configure-sync-sources.md).

!!! warning "Se a ingestão falhar em uma instalação nova, verifique a imagem do banco de dados"

    O armazenamento executa `CREATE EXTENSION IF NOT EXISTS vector` na primeira vez que uma
    coleção é escrita, e o Postgres padrão responde *extension "vector" is
    not available* — um 500 antes de qualquer linha ser commitada. A imagem deve ser
    `pgvector/pgvector:pg16`.

## 4. Dê-a a um agente { #4-give-it-to-an-agent }

No Builder, no agente:

1. Ligue a capacidade **Knowledge search** (busca em conhecimento).
2. Vincule a coleção — um agente busca as coleções que você referencia e nada
   mais.
3. Defina `default_top_k`, o número de trechos que uma busca retorna.

**Comece em três.** Retornar oito trechos onde três bastariam é o gasto desnecessário
silencioso mais comum neste produto: texto recuperado é lido no turno em que ele chega, em
cada turno em que ele é carregado, e ele geralmente é a maior coisa no prompt.

Depois diga isso nas instruções. A recuperação coloca o texto diante do modelo;
as instruções decidem o que ele faz com ele:

```
Responda a partir da coleção de conhecimento e cite o documento que você usou.
Se a coleção não cobrir isso, diga isso em vez de adivinhar.
```

Essa segunda frase é o que transforma uma invenção confiante em "eu não tenho
isso" — e vale a pena testá-la deliberadamente, perguntando algo que você sabe que
não está nos documentos.

## 5. Teste-a { #5-test-it }

Publique, abra a aba **Test** do agente, e faça três perguntas:

| Pergunte | Você está verificando |
|---|---|
| Algo claramente nos documentos | Que a recuperação sequer funciona, e que a resposta carrega uma citação |
| Algo claramente *não* neles | Que ele recusa em vez de inventar |
| Algo na borda — um detalhe em uma tabela, ou em um escaneamento | Se o analisador realmente leu aquela parte |

A terceira é a que encontra problemas reais, e é por isso que a escolha do analisador
no passo 2 vale a pena revisitar em vez de confiar.

## Quando ela não consegue encontrar algo que definitivamente está lá { #when-it-cannot-find-something-that-is-definitely-there }

Siga esta lista de cima para baixo; ela está, aproximadamente, em ordem de frequência de cada causa.

1. **O documento está `processing` ou falhou?** O erro de um documento que falhou está no
   próprio documento e diz qual estágio desistiu.
2. **A coleção está vinculada a *este* agente?** O vínculo é por agente, e uma
   versão publicada carrega os vínculos que ela tinha quando foi publicada.
3. **O analisador leu aquela parte?** Abra o documento e olhe o texto
   extraído. Uma tabela achatada em prosa ou um escaneamento sem OCR é invisível para a
   busca, por mais claramente que você possa vê-lo.
4. **`default_top_k` é pequeno demais?** Três é certo para um corpus focado e poucos
   demais para um amplo.
5. **A página está realmente vazia, ou a requisição falhou?** Ambos renderizam o mesmo
   "nada aqui". Verifique a aba de rede antes de concluir qualquer coisa.

## Resumo { #recap }

- O **modelo de embedding está congelado na criação**. É a única escolha
  irreversível aqui.
- **`pymupdf` primeiro**, `liteparse` para documentos pesados em tabelas, `llamaparse` quando
  as páginas podem sair e os outros não conseguem lidar.
- **Comece `default_top_k` em três** e eleve-o apenas se respostas estão realmente
  perdendo contexto.
- Instruções têm de dizer **"diga isso em vez de adivinhar"** — a recuperação sozinha
  não para a invenção.
- Teste com algo que **não** está nos documentos, e algo enterrado em
  uma tabela.

[O pipeline em detalhe →](../file-processing.md) ·
[Sincronizando uma pasta →](configure-sync-sources.md)
