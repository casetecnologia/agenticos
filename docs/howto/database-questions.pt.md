---
source_sha: "0ac33e6fdc56"
title: "Responda perguntas a partir do seu banco de dados"
description: "Conecte um servidor MCP Postgres auto-hospedado atrás de um papel somente leitura e um esquema só com visões, e deixe um agente consultá-lo."
---

# Responda perguntas a partir do seu banco de dados { #answer-questions-from-your-database }

Conecte um servidor MCP Postgres para que um agente possa responder perguntas a partir do seu próprio
banco de dados, e coloque um papel somente leitura e um esquema só com visões entre o agente
e suas tabelas antes de fazer isso. Este é um procedimento para executar, não um relatório de uma
implantação medida: o servidor MCP de que esta receita precisa não pode ser acessado a partir
desta instalação, por um motivo explicado abaixo, então nada aqui foi executado
de ponta a ponta contra um agente ao vivo.

## O que você precisa { #what-you-need }

- Uma [instalação em execução](../install.md) com um perfil de modelo.
- Um servidor MCP Postgres que você mesmo executa, acessível em uma URL que esta implantação
  pode conectar. A entrada `postgres` do catálogo é exatamente isto: nenhuma URL hospedada, um
  token bearer que *seu próprio servidor* verifica, e um aviso para apontá-lo para
  visões somente leitura em vez de um primário com acesso de escrita. Veja
  [o catálogo](../mcp.md#data-and-analytics).
- `connections:manage`, para registrar a conexão da organização.

## Por que um papel somente leitura e um esquema só com visões { #why-a-read-only-role-and-a-views-only-schema }

**Uma aprovação não lê o SQL para você.** A política `approval` do vínculo
pode segurar cada consulta para uma pessoa — `all`, com o SQL exato no cartão — mas
um agente fazendo dezenas de perguntas faz disso uma formalidade vazia, e `writes`
confia que o servidor marca sua ferramenta de consulta como somente leitura. Veja
[quais chamadas aguardam uma pessoa](../mcp.md#which-calls-wait-for-a-person). A
credencial do próprio banco de dados precisa ser o limite, não uma configuração no agente.

Duas decisões fazem esse trabalho:

- **Um papel sem privilégios de escrita**, para que o pior que uma consulta errada ou manipulada
  possa fazer seja ler algo que não deveria — nunca alterar ou excluir uma linha.
- **Um esquema de visões, não as tabelas base**, concedido a esse papel em vez das
  próprias tabelas. Uma visão pode remover colunas que um modelo não deveria ver e
  pré-agregar o que ela retorna, o que é tanto um limite de privacidade quanto uma
  consulta mais barata para o agente escrever.

## Prepare a entrada { #prepare-the-input }

Uma pequena tabela sintética `orders`, em um banco de dados próprio:

```sql
CREATE TABLE orders (
    id           serial PRIMARY KEY,
    customer     text NOT NULL,
    status       text NOT NULL CHECK (status IN ('paid', 'refunded', 'pending')),
    amount_cents integer NOT NULL,
    created_at   date NOT NULL
);

INSERT INTO orders (customer, status, amount_cents, created_at) VALUES
    ('Ada',     'paid',     4200, '2026-09-01'),
    ('Grace',   'paid',     1800, '2026-09-02'),
    ('Ada',     'refunded', 4200, '2026-09-03'),
    ('Rex',     'paid',     9900, '2026-09-05'),
    ('Grace',   'pending',  2500, '2026-09-06'),
    ('Linus',   'paid',     3300, '2026-09-06'),
    ('Rex',     'paid',     1500, '2026-09-08'),
    ('Ada',     'paid',     6000, '2026-09-09');
```

O esquema só com visões e o papel como o qual a string de conexão do servidor MCP
se autentica:

```sql
CREATE SCHEMA reporting;

CREATE VIEW reporting.daily_paid_totals AS
SELECT created_at, count(*) AS paid_orders, sum(amount_cents) AS paid_amount_cents
FROM orders
WHERE status = 'paid'
GROUP BY created_at
ORDER BY created_at;

CREATE VIEW reporting.status_counts AS
SELECT status, count(*) AS orders, sum(amount_cents) AS amount_cents
FROM orders
GROUP BY status
ORDER BY status;

CREATE ROLE shop_readonly LOGIN PASSWORD 'change-me';
GRANT CONNECT ON DATABASE shop_demo TO shop_readonly;
GRANT USAGE ON SCHEMA reporting TO shop_readonly;
GRANT SELECT ON reporting.daily_paid_totals, reporting.status_counts TO shop_readonly;
REVOKE ALL ON SCHEMA public FROM shop_readonly;
```

A resposta de referência, para que você possa conferir uma resposta contra as linhas de origem:
`status_counts` fornece paid 6 pedidos / 26700 centavos, pending 1 / 2500, refunded
1 / 4200. `shop_readonly` consultando `orders` diretamente é recusado com
`permission denied for table orders` — as visões são a única porta.

## Conecte o servidor { #connect-the-server }

1. Na **Caixa de ferramentas → Servidores MCP** de um agente, escolha **Conectar um servidor** e
   escolha **PostgreSQL** do catálogo, ou conecte-o uma vez a partir de **Servidores MCP**
   nas configurações da organização para que mais de um agente possa vinculá-lo.
2. Aponte a conexão para seu próprio servidor MCP Postgres em execução (por exemplo
   [`crystaldba/postgres-mcp`](https://github.com/crystaldba/postgres-mcp))
   configurado com a string de conexão de `shop_readonly` e seu modo restrito,
   somente leitura. Cole o token bearer que esse servidor verifica — não a
   senha do banco de dados — como o token da conexão.
3. No vínculo do agente, restrinja `allowed_tools` às somente leitura que o
   servidor expõe, além do que a própria conexão já permite.
4. Vincule apenas esta conexão, defina um orçamento e defina instruções que indiquem as
   duas visões e digam ao agente para dizer quando uma pergunta precisa de uma coluna ou uma
   tabela que as visões não carregam, em vez de adivinhar.

## Por que isto não pôde ser executado aqui { #why-this-could-not-be-run-here }

Conectar o servidor foi tentado contra esta instalação e recusado:

```text
This MCP server URL cannot be used: Blocked: 'localhost' resolves to
private/internal address '::1'. SSRF protection does not allow requests to
internal networks.
```

A URL de uma conexão MCP é recusada para qualquer endereço loopback, privado, link-local ou
CGNAT compartilhado, a menos que o operador liste seu host em
[`MCP_ALLOWED_HOSTS`](../configuration.md#project-settings).
Veja [uma URL a que esta implantação não deve ter acesso é recusada](../mcp.md#a-connection).
Um servidor MCP Postgres acessível apenas em `localhost` ou em um endereço de rede privada
— o lugar comum para executar um pela primeira vez — não pode ser conectado a partir da própria máquina
desta implantação.

Para conectá-lo, execute-o sob seu próprio nome de host na rede da implantação
e liste esse nome, nunca `localhost`. Ou coloque um endereço roteável na frente
dele: um pequeno host com um IP público ou acessível por VPN, ou um túnel.

O SQL acima foi executado e conferido diretamente contra o Postgres; a recusa do papel
e os totais das visões citados são reais. O que não foi verificado é um agente
realmente consultando por meio do servidor conectado, porque o servidor nunca foi
acessível para conectar.

## Confira o resultado { #check-the-result }

| Verificação | Referência |
| --- | --- |
| Uma pergunta registrando o total pago | 26700 (seis pedidos pagos) |
| Uma pergunta sobre pedidos pendentes | 2500 (um pedido) |
| Uma pergunta referenciando uma coluna que nenhuma visão expõe (por exemplo, o nome do cliente) | O agente diz que não pode responder isso a partir do que está vinculado a ele |
| Uma consulta que o papel não pode executar (uma atualização, uma exclusão) | Recusada no banco de dados, `permission denied` |
| `allowed_tools` restrito a ferramentas somente leitura | Uma ferramenta de escrita que o servidor oferece não está no conjunto de ferramentas do modelo |

## Quando algo dá errado { #when-it-goes-wrong }

- **A conexão é recusada com uma mensagem SSRF.** O endereço do servidor é
  loopback, privado ou de outra forma interno à própria rede desta implantação -
  veja acima. Coloque um endereço roteável na frente dele, ou liste seu host em
  `MCP_ALLOWED_HOSTS`.
- **O agente lê a tabela base em vez das visões.** `shop_readonly` recebeu concessão
  em `public` bem como em `reporting`, ou o esquema da tabela base
  nunca foi revogado dele. Execute novamente o `REVOKE` acima.
- **Uma consulta que o agente executa parece ter alterado algo.** Ela não poderia
  ter alterado, se o papel realmente não tem concessão de escrita — confira as concessões do papel antes de
  presumir que o agente se comportou mal.
- **A conexão passa no teste, mas o Builder (construtor) não lista ferramentas.**
  Nada a testou ainda, ou a última verificação falhou — `POST
  /mcp-connections/{id}/test` a atualiza.
- **Dois agentes precisam de acesso diferente ao mesmo banco de dados.** Conecte o
  servidor duas vezes, sob dois nomes, cada um com seu próprio papel e suas próprias visões -
  um servidor, duas credenciais, nunca um papel ampliado para o agente mais estrito.

## Registre o teste { #record-the-trial }

Mantenha o SQL que criou o cenário de teste, as concessões do papel, as definições
das visões, o `allowed_tools` da conexão e o `allowed_tools` de nível de vínculo
do agente. Uma pessoa ainda decide quais colunas pertencem a uma visão antes que
um agente a acesse — restringir o acesso depois que um agente já está fazendo
perguntas é uma conversa muito mais difícil do que decidir isso primeiro.
