---
source_sha: "5d995318b619"
title: Avaliação de recuperação
description: Um conjunto de perguntas sobre a documentação do AgenticOS com respostas conhecidas, e o harness (ambiente de execução de testes) que mede a recuperação de conhecimento nele, por categoria, top_k e expansão de consulta.
---

# Avaliação de recuperação { #retrieval-evaluation }

Um agente de conhecimento é apenas tão bom quanto o que a sua busca entrega ao modelo. Uma mudança
na divisão em trechos, em `top_k` ou na expansão de consulta move isso, e uma resposta que
lê bem não diz nada sobre se a página certa foi recuperada. Portanto, há
um conjunto de perguntas com respostas conhecidas sobre esta documentação, e um harness que mede
a recuperação nele, em `evals/retrieval/`. Esta página é o que ele mede, como
executá-lo, e o que uma execução custa.

Ele começou com uma pergunta ([#2482](https://github.com/vstorm-co/agenticos/issues/2482)).
Perguntado *"Does AgenticOS support SAML single sign-on?"*, um agente sobre a documentação
recuperou apenas a página de comparação com o Dify e respondeu que a documentação não
diz. [Entrada por diretório](directory.md) diz claramente que não há SAML, e
como ter acesso ao AgenticOS através do Keycloak em vez disso.

## O conjunto de perguntas { #the-question-set }

`evals/retrieval/docs_questions.yaml` detém 34 perguntas em três categorias:

| Categoria | O que ele testa | Exemplo |
|---|---|---|
| `factual` | Uma configuração, padrão ou nome enunciado | "If I never set a vault master key, what does the platform encrypt credentials with?" |
| `negative` | Uma pergunta "você suporta X" que a documentação responde com um não claro | "Does AgenticOS support SAML single sign-on?" |
| `cross_language` | Uma pergunta em polonês respondida apenas a partir das páginas em inglês, ou uma pergunta em inglês apenas a partir das páginas em polonês | "Czy da się logować do AgenticOS przez SAML?" |

Cada pergunta referencia as suas páginas esperadas e, para a verificação de resposta, os fatos que uma
resposta correta contém. Uma entrada parece assim:

```yaml
- id: saml-single-sign-on
  category: negative
  language: en
  question: Does AgenticOS support SAML single sign-on?
  expected_pages: [directory.md]
  expected_facts:
    - ["no", "not", "nie"]
    - [Keycloak*]
  evidence: "directory.md: **No SAML.** A SAML-only identity provider can reach AgenticOS through Keycloak"
```

Uma página é nomeada sem o seu idioma: `directory.md` também é `directory.pl.md`,
de modo que um trecho de qualquer tradução conta como encontrá-la. Uma pergunta
`cross_language` acrescenta `search_locales`, o único idioma que a sua busca pode ler, que
nunca é o idioma em que ela é feita. O arquivo é versionado, e uma mudança no que um
campo significa aumenta `version`. O carregador recusa uma página esperada que não
existe ou não está publicada, de modo que renomear uma página falha os testes unitários, em vez de
se tornar uma perda numa execução pela qual alguém pagou.

## O que uma execução mede { #what-a-run-measures }

O corpus é o site publicado: toda página Markdown sob `docs/`, exceto o que
`mkdocs.yml` deixa de fora (`plans/`, `design/`, `audits/`, o roteiro), e
exceto esta página, que cita as perguntas e as suas respostas. Cada idioma é
indexado na sua própria coleção, nomeada a partir do modelo de embedding e um resumo das
configurações de embedding e ingestão, de modo que uma execução que muda o tamanho do trecho ou o
modelo indexa novamente. Uma execução posterior reutiliza uma coleção enquanto ela detém toda página
tal como a página está agora, e a constrói novamente quando uma página foi acrescentada, removida, renomeada
ou editada. Uma pergunta normal
busca em todas elas juntas, como um agente vinculado a várias coleções faz.

Cada configuração é uma passagem sobre todas as 34 perguntas. A busca é o próprio caminho da ferramenta de conhecimento:
a consulta é expandida por `query_analysis_mode`, toda consulta é
recuperada, e os resultados são fundidos e cortados para `top_k`. As consultas expandidas de uma pergunta
são geradas uma vez por modo e reutilizadas para todo `top_k`, de modo que dois valores de `top_k`
são comparados nas mesmas reformulações. Por categoria, a execução relata:

| Número | Significado |
|---|---|
| hit@k | A proporção de perguntas com pelo menos um trecho de uma página esperada no `top_k` retornado |
| recall@k | A proporção das páginas esperadas de cada pergunta que foram encontradas, em média |
| MRR | A média de 1/posição do primeiro trecho de uma página esperada, 0 quando nenhum foi retornado |
| Respostas corretas | Com `--answers`: quantas respostas contêm todo fato esperado |

Depois de cada tabela, a execução lista as perguntas que ela perdeu e as páginas que ela obteve
em vez disso, que é onde a informação útil está.

A verificação da resposta faz a correspondência dos fatos como palavras inteiras, sem distinguir maiúsculas de minúsculas. Uma alternativa
que termina em `*` corresponde a um prefixo (`Keycloak*` corresponde a "Keycloaka"). Marcadores de citação
como `[5]` não fornecem fatos numéricos. Trechos da resposta que apenas repetem a pergunta são ignorados depois de
normalizar maiúsculas, pontuação e espaçamento.

Cláusulas reconhecidas de "não sei" em inglês e polonês são excluídas antes da correspondência:
o `not` em "the documentation does not state" não estabelece uma resposta
negativa. Afirmações claras separadas ainda contam. Casos negativos que começam com
"yes" ou "tak" falham, e um "no" simples ainda precisa da alternativa documentada.
Isso permanece um sinal baseado em palavras: alternativas não reconhecidas ou respostas confusas
que usam as palavras esperadas ainda precisam de revisão manual.

Um curinga precisa de um radical não vazio: `*` sozinho é recusado antes da indexação porque
ele corresponderia a toda resposta.

`--json` escreve as páginas recuperadas e a resposta de toda pergunta para quem quer que
deseje lê-las, e as consultas que um modo `multi_query` ou `hyde`
buscou para ela. O arquivo também registra o que produziu a execução: quando ela começou,
um SHA-256 do conjunto de perguntas, o modelo de embedding e a sua dimensão, as
configurações de trecho e analisadores, e o resumo que os nomes de coleção carregam.

`corpus` também registra a contagem de páginas e a impressão digital de fonte de cada locale, capturadas
antes da indexação. `corpus_fingerprint_algorithm` é `sha256-path-content-v1`:
SHA-256 de JSON UTF-8 compacto (`ensure_ascii=False`) que contém pares ordenados
`[relative POSIX path, SHA-256(source bytes)]`. Caminhos absolutos de checkout são
excluídos. Isso distingue páginas-fonte alteradas mesmo quando as perguntas e
configurações de ingestão permanecem as mesmas. Mantenha o checkout inalterado durante uma execução.

## Executando { #running-it }

Uma execução precisa de um banco de dados migrado com pgvector (`make dev` lhe dá um), um
endpoint de embedding e, para `multi_query`, `hyde` e `--answers`, um modelo. Use um
banco de dados de desenvolvimento, não o de uma implantação. O harness derruba e reconstrói as suas próprias
coleções, e recusa iniciar quando uma base de conhecimento já usa um dos
nomes delas.

!!! warning "Toda chamada é uma chamada real, faturada"
    O harness incorpora o corpus e toda consulta com o endpoint que você lhe dá,
    e chama o modelo que você referencia. Nada é armazenado em cache ou falsificado. Leia [Custo](#cost)
    antes da primeira execução.

```bash
export OPENAI_API_KEY=sk-...
make eval-retrieval EVAL_ARGS="--top-k 5 --top-k 10 --mode off --mode multi_query --mode hyde \
    --llm-model openai:gpt-4.1-mini --answers --json /tmp/retrieval.json"
```

As opções:

| Opção | Padrão | |
|---|---|---|
| `--collection-prefix` | `retrieval_eval` | Comece com uma letra minúscula; depois letras minúsculas, dígitos ou sublinhados. Os nomes gerados precisam caber no limite de nome de coleção do armazenamento |
| `--top-k` | `5` | Repetível, 1–50. Trechos por busca, o `default_top_k` da capacidade de conhecimento |
| `--mode` | `off` | Repetível. `off`, `multi_query` ou `hyde`, o `query_analysis_mode` da capacidade |
| `--chunk-size` | `2500` | Caracteres por trecho, como as configurações de ingestão de uma coleção o definem |
| `--chunk-overlap` | `200` | Caracteres que um trecho repete do anterior. Precisa ser menor que `--chunk-size` |
| `--chunking-strategy` | `recursive` | `recursive`, `markdown`, `fixed` ou `structured` |
| `--max-variants` | `3` | Reformulações que `multi_query` pode acrescentar, 1–5 |
| `--locale` | `en`, `pl` | Repetível. Os idiomas indexados; precisa incluir o de toda pergunta `cross_language` |
| `--embedding-model` | `text-embedding-3-small` | Qualquer modelo no catálogo de embeddings, ou outro com `--embedding-dim` |
| `--embedding-dim` | do catálogo de modelos | Dimensão positiva obrigatória para um modelo fora do catálogo; rejeitada para modelos catalogados |
| `--embedding-base-url` | `https://api.openai.com/v1` | Qualquer endpoint `/v1/embeddings` compatível com OpenAI |
| `--embedding-api-key-env` | `OPENAI_API_KEY` | A variável da qual a chave é lida |
| `--keyless` | desligado | O endpoint não recebe chave |
| `--llm-model` | nenhum | Um nome de modelo Pydantic AI. O seu provedor lê a sua própria variável de chave. `openai:` usa a Responses API da OpenAI; veja abaixo para outros endpoints |
| `--answers` | desligado | Também responder a cada pergunta a partir do que foi recuperado, e verificar os fatos |
| `--reingest` | desligado | Derrubar as coleções e indexar o corpus novamente. Uma execução faz isso por si mesma quando uma página ou uma configuração de trecho mudou; passe-o depois de uma mudança no código do analisador |
| `--json` | nenhum | Também escrever os resultados por pergunta neste arquivo |

Agentes obrigatórios de expansão e resposta são preparados antes da indexação, de modo que uma configuração inválida de LLM para antes do trabalho de embedding. Com apenas `--mode off` e sem `--answers`, um `--llm-model` fornecido não é usado e nenhum agente LLM é construído.

Benchmarks simultâneos reservam os seus nomes de coleção com bloqueios consultivos de sessão PostgreSQL, desde a verificação de propriedade através da indexação e medição. Se qualquer nome estiver ocupado, a nova execução para antes de chamadas de embedding ou recuperação. Aguarde a outra execução, ou escolha um `--collection-prefix` diferente. Sucesso, falha e interrupção liberam todas as reservas.

As opções de trecho são verificadas como as configurações de ingestão de uma base de conhecimento são, e
toda outra configuração de ingestão é o padrão desse formulário. O corpus é Markdown,
que o leitor embutido analisa qualquer que seja o analisador de PDF definido, de modo que não há
opção de analisador. O harness não lê variáveis de ambiente para essas configurações.

Um conjunto de perguntas que o carregador recusa para a execução antes que qualquer coisa seja indexada,
com uma mensagem que referencia cada item e o seu problema.

O relatório vai para a saída padrão e o progresso para o erro padrão, de modo que
`> results.md` mantém apenas o relatório. A primeira página que falha a indexação para
a execução imediatamente e derruba a coleção incompleta sem tentar mais
páginas. Uma coleção interrompida também é derrubada: um corpus com lacunas mede
as lacunas.

O destino `--json` é verificado antes da indexação ou chamadas faturadas. O seu diretório
pai precisa já existir e o arquivo precisa ser gravável. A verificação cria
um novo arquivo vazio; um relatório existente permanece intacto se a avaliação falhar. Uma avaliação
bem-sucedida substitui o arquivo pelo relatório JSON completo.

### Sem uma chave paga { #without-a-paid-key }

Um servidor compatível com OpenAI na sua própria máquina funciona para os embeddings. Com
[Ollama](https://ollama.com), depois de `ollama pull bge-m3`:

```bash
make eval-retrieval EVAL_ARGS="--embedding-base-url http://localhost:11434/v1 \
    --embedding-model bge-m3 --keyless"
```

`bge-m3` é multilíngue, o que importa para as perguntas `cross_language`. Os
números descrevem esse modelo, não aquele que as coleções de uma implantação usam, de modo que
compare apenas execuções com o mesmo modelo de embedding.

Um modelo local para `multi_query`, `hyde` e `--answers` precisa do
prefixo `openai-chat:`, porque `openai:` chama a Responses API, que a maioria dos
servidores compatíveis com OpenAI não tem. `OPENAI_BASE_URL` aponta o provedor para
o servidor. Defina-o para o único comando, como abaixo: exportado, ele enviaria toda
chamada `openai:` posterior, e a chave que vai com ela, para o servidor local.
Sem `OPENAI_API_KEY`, o provedor envia uma chave substituta. Depois de
`ollama pull qwen3:8b`:

```bash
OPENAI_BASE_URL=http://localhost:11434/v1 make eval-retrieval EVAL_ARGS="\
    --embedding-base-url http://localhost:11434/v1 --embedding-model bge-m3 --keyless \
    --mode multi_query --llm-model openai-chat:qwen3:8b"
```

O mesmo se aplica a qualquer endpoint que ofereça apenas conclusões de chat.

## Custo { #cost }

O corpus publicado é cerca de 0.6 milhão de tokens em inglês e 1.0 milhão em
polonês, medido com o tokenizador `cl100k_base` que os modelos de embedding da OpenAI
usam. Com a sobreposição de trecho de 200 caracteres, indexar ambos os idiomas é cerca de 1.7
milhão de tokens. Ele é pago uma vez, e novamente para um idioma quando uma das suas páginas
muda ou com `--reingest`.

| Parte | Tokens por execução | A preço de lista |
|---|---|---|
| Indexação, `text-embedding-3-small` | ~1.7M, uma vez | ~$0.03 |
| Indexação, `text-embedding-3-large` | ~1.7M, uma vez | ~$0.22 |
| Incorporar as perguntas | abaixo de 10k por configuração | abaixo de US$ 0,01 |
| `multi_query` ou `hyde`, `gpt-4.1-mini` | ~34 chamadas, ~10k tokens por configuração | abaixo de $0.01 |
| `--answers` em `top_k` 5, `gpt-4.1-mini` | ~34 chamadas, ~150k tokens de entrada e ~5k de saída | ~$0.07 |
| `--answers` em `top_k` 10, `gpt-4.1-mini` | ~300k tokens de entrada e ~5k de saída | ~$0.13 |

Os preços são preços de lista por milhão de tokens no momento da escrita:
`text-embedding-3-small` $0.02, `text-embedding-3-large` $0.13, `gpt-4.1-mini`
US$ 0,40 de entrada e US$ 1,60 de saída. Verifique os preços atuais do seu provedor. Com esses
preços, a matriz completa de dois valores de `top_k`, três modos e respostas custa
abaixo de um dólar. A execução imprime as chamadas de modelo que fez e os seus tokens no
fim.

## Comparação medida { #measured-comparison }

Em 10 de novembro de 2026, uma execução real usou a conexão GPT-6 Luna existente através do
OpenRouter: `openai/gpt-6-luna` para expansão e respostas, e
`openai/text-embedding-3-small` em 1536 dimensões para embeddings. A revisão
`e8e782562` forneceu 128 páginas em inglês (1452 trechos) e 128 páginas em polonês (1553
trechos), com divisão recursiva em trechos, tamanho 2500 e sobreposição 200. Todas as 34 perguntas
executaram em toda configuração, compartilhando consultas geradas entre profundidades de recuperação.

A revisão corrigiu a redação de respostas e acrescentou páginas de resposta documentadas para timeouts,
arquivos de contexto, o analisador padrão e comportamento de ambiente/versão. Três dias
também contam como 72 horas. O pontuador agora normaliza repetições da pergunta e exclui
cláusulas de "não sei" reconhecidas e respostas afirmativas a casos negativos.

A tabela aplica esses oráculos revisados às posições e respostas salvas. Nenhuma
chamada de recuperação, embedding ou modelo foi repetida. Listas expandidas de páginas esperadas
mudam hit@k, recall@k e MRR; as próprias saídas de busca permanecem inalteradas.
Totais originais de verificação de fatos permanecem ao lado dos totais revisados.

| `top_k` | Modo | hit@k revisado | recall@k revisado | MRR revisado | Verificações originais de fatos | Verificações revisadas de fatos |
|---|---|---|---|---|---|---|
| 5 | `off` | 91,2% | 79,4% | 0,676 | 23/34 | 27/34 |
| 5 | `multi_query` | 91,2% | 80,9% | 0,667 | 25/34 | 27/34 |
| 5 | `hyde` | 97,1% | 85,3% | 0,772 | 25/34 | 29/34 |
| 10 | `off` | 97,1% | 89,7% | 0,682 | 28/34 | 29/34 |
| 10 | `multi_query` | 94,1% | 85,3% | 0,709 | 24/34 | 29/34 |
| 10 | `hyde` | 100,0% | 94,1% | 0,775 | 27/34 | 31/34 |

Ambas as perguntas SAML recuperam e citam a página de diretório e respondem que SAML direto
não é suportado, com Keycloak como ponte, em todas as seis configurações.
`10/hyde` alcança uma página esperada para todas as 34 perguntas, inclusive todos os dez
casos entre idiomas, e passa 31/34 verificações de fatos. `10/off` alcança uma página
esperada para 33/34 perguntas e passa 29/34 verificações de fatos sem chamadas de expansão.

Para agentes de documentação neste instantâneo, escolha `default_top_k: 10` com
`query_analysis_mode: hyde` quando a cobertura tem prioridade. Use `off` para evitar
chamadas adicionais de expansão. Retenha os padrões da plataforma de `default_top_k: 5` e
`query_analysis_mode: off`: um corpus e um modelo não justificam um aumento global de
contexto ou custo.

A [execução original](https://github.com/vstorm-co/agenticos/blob/main/evals/retrieval/results/2026-11-10-openrouter-gpt6-luna.json) inalterada detém toda resposta, página recuperada,
consulta, hash de corpus e configuração de ambiente. Ela fez 272 requisições de modelo usando
872.567 tokens de entrada e 41.553 de saída, além de embeddings. A
[primeira repontuação](https://github.com/vstorm-co/agenticos/blob/main/evals/retrieval/results/2026-11-10-openrouter-gpt6-luna-rescored.json) preserva as correções de redação de respostas;
a [segunda repontuação](https://github.com/vstorm-co/agenticos/blob/main/evals/retrieval/results/2026-11-10-openrouter-gpt6-luna-rescored-v2.json) registra as listas revisadas de páginas de resposta
e o pontuador, com hashes de fonte/conjunto de dados/pontuador, pontuações por categoria e os novos
vereditos de recuperação e resposta de cada pergunta. Ambas as passagens de repontuação fizeram zero
requisições a provedores.

A [correção Redis](https://github.com/vstorm-co/agenticos/blob/main/evals/retrieval/results/2026-11-10-openrouter-gpt6-luna-rescored-v3.json) também aceita “managed Redis instance” como a alternativa não cluster. Ela eleva `10/hyde` de 30/34 para 31/34 verificações de fatos; todos os outros vereditos de resposta e métricas de recuperação permanecem inalterados. Esta correção registra hashes de fonte e resultado anterior, o grupo de fatos alterado e veredito, e todo resumo por categoria. Ela faz zero chamadas a provedores e preserva todos os três arquivos anteriores.

Estas são medições de uma única execução. Um acerto referencia uma página esperada; o seu trecho retornado
ainda pode perder a frase que responde. Três respostas `10/hyde` ainda falham
verificações de fatos, e uma correspondência de palavras não é garantia de correção semântica. Leia as
respostas e repita no seu corpus antes de adotar uma configuração amplamente.

Para repetir as configurações de modelo e recuperação com a sua própria chave autorizada:

```bash
OPENAI_BASE_URL=https://openrouter.ai/api/v1 make eval-retrieval EVAL_ARGS="\
    --embedding-base-url https://openrouter.ai/api/v1 \
    --embedding-model openai/text-embedding-3-small --embedding-dim 1536 \
    --llm-model openai-chat:openai/gpt-6-luna \
    --top-k 5 --top-k 10 --mode off --mode multi_query --mode hyde \
    --answers --json /tmp/retrieval.json"
```

## O que ele não decide { #what-it-does-not-decide }

O harness nunca muda as configurações de um agente. A recomendação acima se aplica
ao corpus de documentação medido; avalie o seu próprio corpus antes de mudar
um agente. A suíte também não testa permissões. As suas coleções
não pertencem a nenhuma organização e são buscadas sem escopo, como `rag-search` faz. As
páginas de [processamento de arquivos](file-processing.md) e
[capacidade de conhecimento](reference/capabilities.md#query-analysis-and-expansion)
descrevem a busca com escopo.
