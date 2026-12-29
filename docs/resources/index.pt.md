---
source_sha: "322ecdc03ee2"
---

# Recursos { #resources }

Tudo ao redor do produto, em vez de nele: como obter ajuda, como
contribuir, e como estender a plataforma.

## Ajudar o AgenticOS { #help-agenticos }

O projeto é jovem e a forma mais rápida de ajudá-lo é usá-lo e dizer o que
quebrou.

<div class="grid cards" markdown>

- :material-bug:{ .lg .middle } **[Relatar um bug](https://github.com/vstorm-co/agenticos/issues/new)**

    O que quebra, a sequência que o aciona, e como você saberia que ele foi
    corrigido. Aquela terceira é a parte que falta na maioria das issues.

- :material-lightbulb-on:{ .lg .middle } **[Sugerir algo](https://github.com/vstorm-co/agenticos/issues)**

    Verifique [o mapa de issues](https://github.com/vstorm-co/agenticos/issues/168)
    primeiro — ele diz o que já está planejado e o que ainda não tem escopo.

- :material-star:{ .lg .middle } **[Dar estrela ao repositório](https://github.com/vstorm-co/agenticos)**

    É o sinal mais barato de que vale a pena continuar isto.

</div>

## Desenvolvimento — contribuindo { #development-contributing }

Leia a página que corresponde ao que você está tocando. Elas são as próprias notas de
engenharia do repositório, publicadas em vez de reescritas, então o que você lê é o que
contribuidores leem.

| Trabalhando em | Leia |
|---|---|
| Qualquer coisa, primeiro | [Arquitetura](../architecture.md) · [O código do console](../frontend.md) — rotas → serviços → repositórios, e a transação da requisição |
| Uma estrutura que você já viu antes | [Padrões](../patterns.md) |
| Um recurso, de ponta a ponta | [Adicionando recursos](../adding_features.md) |
| Um teste, ou uma trava de cobertura vermelha | [Testes](../testing.md) |
| Um pull request | [Revisão de código](../code-review.md) e [Ramificação](../branching.md) |

!!! warning "Três coisas que vão pegar você de surpresa"

    Um repositório confirma com `db.flush()`, nunca `db.commit()`. Trabalho em segundo plano
    que lê uma linha que a requisição acabou de escrever é entregue com
    `spawn_after_commit`, nunca `spawn`. E a camada de plataforma é mantida em 100% de
    cobertura, imposta no CI. Todas as três estão em
    [Arquitetura](../architecture.md) e [Testes](../testing.md), e todas as
    três já foram feitas erradas aqui pelo menos uma vez.

## Estendendo a plataforma { #extending-the-platform }

Adicionando ao que o próprio AgenticOS pode fazer, em Python. Estas são receitas de contribuidor
— você precisa do repositório clonado.

- [Adicionar uma capacidade](../howto/add-capability.md) — uma nova ferramenta que o modelo pode chamar
- [Adicionar um servidor ao catálogo MCP](../howto/add-mcp-server.md)
- [Adicionar um endpoint de API](../howto/add-api-endpoint.md)
- [Adicionar uma tarefa em segundo plano](../howto/add-background-task.md)
- [Adicionar um conector de sincronização](../howto/add-sync-connector.md)

!!! tip "Antes de você escrever uma capacidade"

    Pergunte se ela é realmente uma [conexão MCP](../mcp.md). Uma capacidade que
    seria um cliente de API para um produto SaaS é um servidor que alguém já
    escreveu, e trazê-la para este repositório significa mantê-la contra
    a API daquele produto para sempre.

## Construído sobre { #built-on }

O AgenticOS é gerado a partir do
[Full-Stack AI Agent Template](https://github.com/vstorm-co/full-stack-ai-agent-template),
e ele se apoia em:

- [Pydantic AI](https://ai.pydantic.dev) — o runtime do agente
- [FastAPI](https://fastapi.tiangolo.com) e [Pydantic](https://docs.pydantic.dev) — o backend
- [pgvector](https://github.com/pgvector/pgvector) — recuperação (busca)
- [Next.js](https://nextjs.org) — o console
- [Model Context Protocol](https://modelcontextprotocol.io) — cada integração

## Licença { #licence }

Apache 2.0. Veja
[`LICENSE`](https://github.com/vstorm-co/agenticos/blob/main/LICENSE).
