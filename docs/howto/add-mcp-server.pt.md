---
source_sha: "6829acd99f72"
---

# Adicionar um servidor ao catálogo MCP { #add-a-server-to-the-mcp-catalog }

O [catálogo](../mcp.md#the-catalog) é o que torna o seletor de conexão útil
em vez de um campo de URL em branco. Adicionar uma entrada é definida por dados, não por código: um objeto em
`backend/app/core/catalog/mcp_servers.json`.

!!! tip "Você não precisa fazer isso para usar um servidor"

    Qualquer servidor MCP acessível por URL se conecta pela entrada *Servidor personalizado*,
    e suas ferramentas são introspectadas na conexão. O catálogo poupa alguém de buscar uma URL
    e de ter que adivinhar a configuração; ele não é uma barreira.

## A entrada { #the-entry }

```json
{
  "key": "acme",
  "name": "Acme",
  "description": "Read and update work orders.",
  "category": "operations",
  "auth": "token",
  "url": "https://mcp.acme.com/mcp",
  "docs_url": "https://docs.acme.com/mcp",
  "token_hint": "A read-only service token from Settings → API, scoped to work orders.",
  "icon": "acme"
}
```

| Campo | |
|---|---|
| `key` | Id estável. Conexões o registram, então trate-o da forma como ids de capacidade são tratados: renomeie livremente, nunca troque a chave |
| `name` | O que o seletor mostra |
| `description` | Uma frase, no imperativo, sobre o que as *ferramentas* fazem |
| `category` | Agrupa o seletor. Reutilize uma existente a menos que o servidor genuinamente não se encaixe em nenhuma |
| `auth` | `none`, `token` ou `oauth` |
| `url` | Vazia quando o cliente hospeda o servidor ou o fornecedor emite um endpoint por conta — o formulário então pergunta por ela |
| `docs_url` | Onde o fornecedor documenta seu servidor |
| `token_hint` | Apenas para `token`. Veja abaixo |
| `icon` | Um nome `BrandIcon`, ou vazio |

!!! note "Validado no momento da importação"

    O arquivo é verificado contra `CatalogEntry` quando o módulo carrega, então uma
    entrada malformada se recusa a iniciar o app em vez de desaparecer silenciosamente do
    seletor.

## Escreva a dica de token { #write-the-token-hint }

!!! important "Este é o campo que justifica a entrada"

    Instruções genéricas são a principal razão pela qual a configuração de token falha, e "um token de API"
    não diz a ninguém onde clicar.

Diga de onde o token vem e o que ele precisa ser capaz de fazer:

> Um token de acesso pessoal de escopo fino com acesso de leitura aos repositórios que o
> agente deve ver.

Deixe-o vazio para `oauth` e `none` — não há nada para colar.

## Ícones { #icons }

`icon` referencia uma marca. Se nenhum conjunto de ícones compilado a carregar, coloque um SVG em
`backend/app/core/catalog/icons/<name>.svg` e ele é servido por
`GET /catalog/icons` e desenhado para qualquer entrada de catálogo ou provedor cujo id corresponda.

As próprias cores do arquivo são **ignoradas** — ele é renderizado como uma silhueta
`currentColor`, então o registro monocromático do console se mantém por construção. Veja
`icons/README.md` para o contrato.

Um `icon` vazio recorre a um monograma. Isso é um visual deliberado em vez de um
faltante: todo conjunto de ícones é finito e este catálogo não é.

## Antes de commitá-lo { #before-you-commit-it }

!!! warning "Uma entrada é uma promessa"

    Que alguém olhou para o servidor, que o fluxo de autenticação funciona, que a
    descrição é honesta. É toda a razão pela qual esta é uma lista mantida à mão
    em vez de um espelho do registro público — então torne a promessa verdadeira:

1. Conecte-o em uma implantação em execução.
2. Execute `POST /api/v1/mcp-connections/{id}/test` (o botão **Test**) e leia a
   lista de ferramentas com a qual ele volta. Se as ferramentas não corresponderem à sua `description`,
   corrija a descrição.
3. Para `oauth`, complete o fluxo de ponta a ponta. Descoberta, registro dinâmico e
   a troca de token falham cada um de forma diferente, e um servidor que trava no passo dois
   parece idêntico na UI a um que é meramente lento.
4. Verifique se o nome não colide com o
   [prefixo de ferramenta](../mcp.md#name-collisions) de uma entrada existente.
5. Execute `uv run agenticos cmd mcp-catalog-check --source catalog` e confirme que a
   entrada está marcada como verificada no relatório, depois atualize o snapshot empacotado com
   uma execução completa e `--snapshot` — veja [como o catálogo é mantido](../mcp.md#how-the-catalog-is-kept).

## O que não precisa mudar { #what-does-not-need-changing }

Nada mais. O seletor renderiza a partir do catálogo, e o serviço de conexão,
a verificação, a lista de permissões e a prefixação são todos genéricos. Uma entrada adicionada aqui está no
produto na próxima reinicialização.
