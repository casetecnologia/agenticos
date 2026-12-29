---
source_sha: "540f6186415d"
---

<div class="agenticos-hero" markdown>

![AgenticOS](assets/logo-light.svg#only-light){ .agenticos-hero__mark }
![AgenticOS](assets/logo-dark.svg#only-dark){ .agenticos-hero__mark }

<p class="agenticos-hero__tagline">
Plataforma de agentes de IA de código aberto, auto-hospedada, para os colegas de IA da sua empresa. Construa, execute e governe agentes nos seus próprios servidores e modelos: chat compartilhado, RAG, skills, um navegador de verdade, MCP, orçamentos, aprovações e uma trilha de auditoria.
</p>

<p class="agenticos-hero__badges">
<a href="https://github.com/vstorm-co/agenticos/actions"><img src="https://img.shields.io/github/actions/workflow/status/vstorm-co/agenticos/ci.yml?branch=main&label=tests" alt="Testes"></a>
<a href="https://github.com/vstorm-co/agenticos/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue" alt="Licença"></a>
<a href="https://github.com/vstorm-co/agenticos"><img src="https://img.shields.io/github/stars/vstorm-co/agenticos?style=flat" alt="Estrelas"></a>
<img src="https://img.shields.io/badge/python-3.15-blue" alt="Python 3.15">
</p>

<p class="agenticos-hero__links" markdown>
**[Site](https://vstorm-co.github.io/vstormos-landing/)** · **Documentação**: <a href="https://vstorm-co.github.io/agenticos/">vstorm-co.github.io/agenticos</a><br>
**Código-fonte**: <a href="https://github.com/vstorm-co/agenticos">github.com/vstorm-co/agenticos</a>
</p>

</div>

**[Construa seu primeiro agente de documentos](howto/first-document-agent.md)** · [Escolha uma tarefa](use-cases.md) · [Compare plataformas](about/comparison.md) · [Implante e opere](rollout.md) · [Obtenha ajuda](help.md)

Comece com uma resposta de manual que você possa conferir. Depois tente um rascunho de solicitação ou um gráfico de CSV, mantendo a fonte e a saída real juntas.

Sua equipe é dona da operação. Modelos, análise sintática, embeddings, ferramentas e rastreamento podem usar serviços externos, dependendo da configuração.


Use [Workflows](https://vstorm-co.github.io/agenticos/workflows/) para conectar etapas tipadas, chamadas de agente e ferramentas MCP em uma tela visual. Armazene resultados estruturados em [Virtual Tables (tabelas virtuais)](https://vstorm-co.github.io/agenticos/virtual-tables/), inicie trabalhos com [Routines (rotinas)](https://vstorm-co.github.io/agenticos/triggers/) e revise execuções e aprovações. [Chamadas de voz](https://vstorm-co.github.io/agenticos/voice/) e o [aplicativo para desktop](https://vstorm-co.github.io/agenticos/desktop/) oferecem outras maneiras de trabalhar com os mesmos agentes publicados.

Comece com uma tarefa reconhecível: uma [wiki LLM em um Projeto](https://vstorm-co.github.io/agenticos/projects/), um [widget de agente para site](https://vstorm-co.github.io/agenticos/channels/) ou uma equipe trabalhando a partir de arquivos e instruções de projeto compartilhados. Um widget fornece a superfície de conversa; recomendações e ações de carrinho ainda precisam do seu catálogo, da integração de ferramentas e das verificações de permissão.

---

O AgenticOS é uma plataforma auto-hospedada e multiorganização (multi-tenant) para construir, governar e
executar os agentes de IA de uma empresa.

O ponto principal é este:

!!! quote "O código define, a configuração compõe"

    Uma equipe de negócio monta agentes em um navegador — instruções, um modelo, um conjunto
    de capacidades (capabilities), um orçamento — e o resultado funciona da mesma maneira em todo lugar:
    chat web, API HTTP, Slack, Telegram, um widget incorporado. O próprio console
    é um aplicativo web; o [aplicativo para desktop](desktop.md) é o mesmo console em uma janela
    própria, um complemento para quem quer tê-lo no dock.

    Engenheiros estendem o que há para compor, em Python tipado. A configuração
    só tem acesso ao que o código registrou, e é isso que torna um Builder (construtor) sem código
    seguro para entregar a alguém que não é engenheiro.

Todo o restante deste site decorre dessa única frase. O teto não é
um arquivo de configuração — é o que seus engenheiros colocarem no registro, e o
código-fonte é seu.

## Comece onde você está { #start-where-you-are }

<div class="grid cards" markdown>

- :material-rocket-launch:{ .lg .middle } **Quero experimentar**

    [Instalar](install.md) leva quatro comandos, e então
    [seu primeiro agente](first-agent.md) está funcionando em cerca de dez minutos.

- :material-account-tie:{ .lg .middle } **Estou decidindo se adotamos**

    [Implantando na empresa](rollout.md) — quem faz o quê, quanto custa e as
    perguntas que sua revisão de segurança fará. Sem terminal.

- :material-code-braces:{ .lg .middle } **Quero integrar com ele**

    [A API HTTP](api.md) para chamá-lo, [MCP](mcp.md) para dar suas
    ferramentas aos agentes e [o código do console](frontend.md) se você estiver alterando a interface.

- :material-cog:{ .lg .middle } **Já executo e algo está errado**

    [O console](console.md) mapeia cada tela, e o *Resumo* de cada página é a
    versão curta. [Configuração](configuration.md) reúne todas as configurações.

</div>

## Por que ele é chamado de sistema operacional { #why-it-is-called-an-operating-system }

Porque o termo não é decorativo. Um sistema operacional executa e isola processos,
impõe limites de recursos, controla o acesso, acessa o hardware por meio de drivers,
mantém um sistema de arquivos, oferece muitas interfaces em um único shell e escreve um registro de auditoria.

O AgenticOS faz cada uma dessas coisas para agentes: execuções, orçamentos verificados antes da
requisição ao modelo, um catálogo de permissões com aprovações como seu `sudo`, MCP e perfis de modelo
como seus drivers, coleções no seu próprio Postgres, um único executor por trás de
cada superfície e uma trilha de auditoria escrita mesmo quando uma execução falha.

[Os sete, um por um, com o que verificar em qualquer outro produto →](about/index.md#what-makes-something-an-operating-system-for-agents)

## Por que ele existe { #why-it-exists }

A maioria dos frameworks de agentes oferece uma biblioteca. Você escreve Python, implanta, e
cada alteração no comportamento de um agente é um pull request, uma revisão e uma release.

Esse é o formato certo para um recurso de produto. É o formato errado para os
quarenta agentes pequenos que uma empresa realmente quer, porque **a pessoa que sabe o que
o agente deve dizer não é a pessoa com acesso de commit.**

Então, em vez disso, o AgenticOS tira o agente do código e adiciona uma camada de governança ao redor dele.

<div class="grid cards" markdown>

- :material-shield-check:{ .lg .middle } **Orçamentos que param uma execução**

    Verificados *antes* de cada requisição ao modelo, não depois. Uma execução que falha ainda
    registra o que gastou, porque um orçamento que ignora falhas não é um
    orçamento.

- :material-hand-back-right:{ .lg .middle } **A aprovação é configurável para ferramentas compatíveis**

    Uma barreira configurada pausa a execução e aguarda uma pessoa autorizada. A cobertura depende da capacidade, da ferramenta e da política.

- :material-account-key:{ .lg .middle } **Permissões no código, papéis compostos a partir delas**

    Os pontos de chamada verificam permissões, nunca nomes de papéis. Uma concessão (grant) amplia o que uma
    pessoa pode fazer com um único registro; ela nunca restringe isso.

- :material-database-lock:{ .lg .middle } **Isolamento de tenant no esquema**

    Não apenas na camada de serviço. Um texto cifrado de uma organização não pode ser
    descriptografado por outra.

</div>

## Requisitos { #requirements }

Implantações com Podman usam o [caminho manual do provedor Docker Compose](deploy.md#podman-support),
com um override adicional para as permissões do socket da sandbox e do workspace (espaço de trabalho). O
início rápido é compatível com Docker; o `podman-compose` 1.6.0 não é compatível.

Docker e Docker Compose. Essa é a lista inteira — Postgres (com pgvector),
Redis, a API, o worker e o console sobem todos juntos.

Executando os serviços manualmente? Python 3.15, Node com
[bun](https://bun.sh), PostgreSQL 16 com
[pgvector](https://github.com/pgvector/pgvector) e Redis.

## Instalação { #installation }

```bash
git clone https://github.com/vstorm-co/agenticos.git
cd agenticos
make dev
```

Isso sobe o Postgres, o Redis, a API, o worker e o frontend.

Depois crie uma organização, um proprietário, um modelo e um primeiro agente:

```bash
make platform-bootstrap BOOTSTRAP_API_KEY=sk-...
```

E abra o console:

```bash
open http://localhost:3000
```

Entre com `admin@example.com` / `admin123`.

!!! tip

    Não tem certeza de que a implantação realmente consegue executar um agente? Pergunte a ela.

    ```bash
    uv run agenticos cmd doctor
    ```

## Do que um agente é feito { #what-an-agent-is-made-of }

Seis decisões, e nenhuma delas é código. Alguém que sabe o que o agente
deve dizer toma todas as seis em um navegador; publicar congela a combinação como uma
versão, e é essa versão que responde.

| | O que ela decide |
|---|---|
| **Instruções** | O que o agente faz, em linguagem simples — e o que ele deve se recusar a fazer |
| **Um perfil de modelo** | Qual modelo responde, com quais parâmetros, e para o que ele recorre como alternativa de contingência (fallback) durante uma indisponibilidade |
| **Capacidades** | O que ele pode fazer: pesquisar seu conhecimento, ler uma página, executar Python, desenhar um gráfico |
| **Conhecimento** | Quais coleções ele pode pesquisar, e nada fora delas |
| **Aprovação** | Quais dessas ações aguardam uma pessoa antes de tocar o mundo externo |
| **Um orçamento** | Quanto ele pode gastar em um mês, verificado *antes* de cada solicitação, em vez de contabilizado depois |

Altere qualquer uma delas e nada é lançado até você publicar. A versão que estava
no ar continua legível, então *como era este agente em março* tem uma resposta.

=== "O que alguém edita"

    > **Captura de tela pendente — Agentes.** Novas capturas claras e escuras substituirão as imagens anteriores da interface.

=== "No que isso se torna"

    Uma versão congelada e um arquivo que você pode exportar para seu próprio repositório git,
    revisar em um pull request e restaurar a partir dele:

    ```yaml
    name: Support Copilot
    instructions: |
      Answer from the product wiki and cite the document you used.
      If the wiki does not cover it, say so rather than guessing.
    model_profile_id: 8f1c...
    capabilities:
      - id: knowledge
        config: { default_top_k: 8 }
      - id: web_research
        approval: required
    collection_ids: [b2a9...]
    budget:
      monthly_usd: 50
    ```

## Confira { #check-it }

Publique-o e ele funciona da mesma maneira em cada superfície: o chat do console, uma
página hospedada, um widget incorporado, a API HTTP, Slack, Teams, Telegram, Mattermost, Discord, Matrix, WhatsApp.

```bash
curl -X POST http://localhost:8000/api/v1/agents/$AGENT_ID/run \
    -H "Authorization: Bearer $TOKEN" \
    -H "X-Organization-Id: $ORG_ID" \
    -H "Content-Type: application/json" \
    -d '{"prompt": "How do I rotate a provider key?"}'
```

Um único executor por trás de todas elas, então uma resposta não depende de onde a pergunta
veio.

## O que você recebe { #what-you-get }

| | |
|---|---|
| **Agentes** | Construídos em uma interface, versionados ao publicar, exportáveis como YAML para seu próprio repositório git |
| **[Capacidades](reference/capabilities.md)** | Recuperação (busca), pesquisa e busca na web, um navegador de verdade, Python, uma sandbox com arquivos e um shell, gráficos, imagens, delegação, planejamento, barreiras de proteção (guardrails) — ativadas por agente |
| **[Integrações](mcp.md)** | Servidores MCP compatíveis, com 59 servidores comuns no seletor — GitHub, Linear, Notion, Slack, Stripe, Postgres |
| **[Modelos](models.md)** | 28 provedores, chaves por organização, fallbacks e Ollama auto-hospedado ou um proxy LiteLLM |
| **[Conhecimento](file-processing.md)** | Recuperação em seus documentos com três analisadores de PDF, sua própria divisão em trechos, OCR e descrição de imagens — por coleção, com opção de substituir a cada upload. Sincronização com Google Drive e S3 |
| **[Skills](skills.md)** | Conhecimento prático escrito que o agente carrega apenas quando decide que é relevante |
| **[Governança](governance.md)** | Orçamentos mensais, aprovação humana, uma trilha de auditoria, alertas por agente |
| **[Superfícies](channels.md)** | Chat web, uma página hospedada sem login, um widget incorporável, a API HTTP, um WebSocket bruto para seu próprio frontend, Slack, Teams, Telegram, Mattermost, Discord, Matrix, WhatsApp — um único executor por trás de todas elas |
| **[Segredos](secrets.md)** | Selados por organização. Nenhuma resposta, linha de log ou entrada de auditoria jamais carrega uma chave em texto simples |

[A lista completa de recursos →](features.md)

## Resumo { #recap }

- Um agente é **um arquivo**, não um módulo. Instruções, um modelo, capacidades, um
  orçamento.
- Ele é **publicado como uma versão**, e é essa versão que é executada.
- Ele é **exportável como YAML** para seu repositório, revisável em um pull
  request.
- Ele é **governado**: orçamentos que param uma execução, aprovações que aguardam uma pessoa,
  permissões verificadas em cada ponto de chamada.
- Ele é **seu**: seu Postgres, seu hardware.

## Próximo { #next }

<div class="grid cards" markdown>

- :material-school:{ .lg .middle } **[Aprenda](learn/index.md)**

    O caminho recomendado, em ordem: instalar, primeiro agente, conceitos e depois
    as peças.

- :material-star-four-points:{ .lg .middle } **[Recursos](features.md)**

    Tudo o que a plataforma faz, em uma página.

- :material-book-open-variant:{ .lg .middle } **[Referência](configuration.md)**

    Configurações, comandos da CLI, a especificação (spec) do agente, os catálogos de capacidades e permissões.

- :material-account-group:{ .lg .middle } **[Implantando na empresa](rollout.md)**

    Para quem é dono da decisão, e não da instalação: quem faz o quê, quanto
    custa e o que sua revisão de segurança perguntará.

- :material-information-outline:{ .lg .middle } **[Sobre](about/index.md)**

    Por que ele existe, o que ele deliberadamente não é e as seis decisões que o moldam.

</div>

## Pilha { #stack }

FastAPI e Pydantic v2 sobre PostgreSQL, [Pydantic AI](https://ai.pydantic.dev) para
o ambiente de execução do agente, pgvector para recuperação, uma fila de tarefas no mesmo PostgreSQL para
trabalho em segundo plano e Next.js 15 para o console.

Destinos externos dependem da configuração de modelo, analisador, embedding, ferramenta, canal, sandbox e rastreamento. Revise a [declaração de fluxo de dados](security.md).

## Licença { #licence }

Apache-2.0. Veja
[`LICENSE`](https://github.com/vstorm-co/agenticos/blob/main/LICENSE).
