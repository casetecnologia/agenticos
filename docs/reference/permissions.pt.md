---
source_sha: "744de5f597a3"
---

# O catálogo de permissões { #the-permission-catalog }

Tudo o que um membro pode ter permissão para fazer, até onde vai o acesso de cada permissão, e
como os papéis integrados são compostos a partir delas.

Veja [Permissões](../permissions.md) para a explicação e para como as quatro
camadas se combinam; esta página é a referência gerada.

::: app.core.permissions
    options:
      signature_crossrefs: false

## Resolvendo o acesso a uma linha { #resolving-access-to-one-row }

Não gerado. `app/services/` é um pacote de namespace implícito — ele não tem
`__init__.py` — então o coletor estático não pode atravessar para dentro dele, e uma página de referência
que omitisse silenciosamente metade de seus símbolos seria pior do que uma que indica
onde procurar.

A fórmula e cada recusa que ela faz são documentadas em
[Permissões](../permissions.md#how-the-layers-combine). O código-fonte é
[`app/services/access.py`](https://github.com/vstorm-co/agenticos/blob/main/backend/app/services/access.py),
que carrega o raciocínio em suas docstrings.
