---
source_sha: "99083acac729"
---

# Adicionar uma capacidade { #add-a-capability }

Uma **capability (capacidade)** é a unidade a partir da qual um agente é montado. É o que o Builder (construtor)
mostra como um toggle e o que uma spec (especificação) referencia por id.

Ela deliberadamente não é "uma ferramenta". Uma ferramenta é um detalhe de implementação — "busca de
conhecimento" é uma decisão para a pessoa que configura um agente, e se ela
expõe uma função hoje e três amanhã não é problema dela. Uma capacidade
também cobre coisas que não são ferramentas de forma alguma: uma proteção de orçamento, uma trava de aprovação,
uma estratégia de compactação. Um conceito cobre toda a montagem em vez de dois que
se sobrepõem desajeitadamente.

!!! abstract "O código define o que existe; a configuração apenas o compõe"

    Nada que um operador digita pode trazer uma nova capacidade à existência, que é
    o que torna o conjunto de coisas que um agente pode fazer revisável.

## A forma { #the-shape }

Uma pasta por capacidade sob `backend/app/agents/capabilities/`:

```
weather/
  __init__.py       registration — the id, the name the picker shows, the builder
  _capability.py    the AbstractCapability subclass
  _toolset.py       the tools, and the text the model reads before calling them
  README.md         why this exists and what it deliberately does not do
```

!!! warning "O layout é imposto, e uma regra dele é uma falha silenciosa"

    `@register` aparece em `__init__.py` e em nenhum outro lugar. Um registro em um
    submódulo só dispara se algo importar esse módulo — que é como uma
    capacidade desaparece do Builder com todo teste ainda verde.
    `tests/test_capability_layout.py` é o que falha em vez disso.

Este layout não é uma sugestão — `tests/test_capability_layout.py` o impõe.
Todo pacote tem um `_capability.py` e todo pacote que oferece ferramentas próprias
tem um `_toolset.py`. Uma capacidade sem ferramentas — `clock`, `thinking` — é listada nesse
teste com a razão do porquê, em vez de carregar um módulo vazio.

As ferramentas vivem separadas da classe da capacidade porque o **nome e a
descrição de uma ferramenta são prompt**: o modelo os lê antes de decidir chamar, e um
autor de agente pode reescrever ambos por agente. Enterrados em uma closure `get_toolset`, eles
só são encontráveis por quem escreveu a classe.

Leia `clock/` para o menor exemplo completo e `knowledge/` para um com um
esquema de configuração, recursos e um escopo.

## 1. A capacidade { #1-the-capability }

`_capability.py` — uma dataclass estendendo `AbstractCapability`, construindo seu
conjunto de ferramentas sob demanda:

```python
"""Current weather for a place."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pydantic_ai.capabilities import AbstractCapability
from pydantic_ai.tools import AgentDepsT
from pydantic_ai.toolsets import AbstractToolset, FunctionToolset


def _build_toolset(units: str) -> FunctionToolset[Any]:
    async def current_weather(city: str) -> dict[str, str]:
        """Get the current weather for a city.

        Use this when an answer depends on today's conditions rather than a
        seasonal average.
        """
        ...

    toolset: FunctionToolset[Any] = FunctionToolset()
    toolset.add_function(current_weather, takes_ctx=False)
    return toolset


@dataclass
class Weather(AbstractCapability[AgentDepsT]):
    """Gives an agent current conditions instead of a guess."""

    units: str = "metric"
    _toolset: AbstractToolset[Any] | None = field(
        default=None, init=False, repr=False, compare=False
    )

    def get_toolset(self) -> AbstractToolset[Any]:
        if self._toolset is None:
            self._toolset = _build_toolset(self.units)
        return self._toolset
```

A docstring da ferramenta é o prompt. É o que o modelo lê ao decidir
se chamá-la, então ela diz *quando usar isto*, não o que a função faz —
veja `~/.claude/standards/prompting.md`.

## 2. Registre-a { #2-register-it }

`__init__.py`:

```python
"""Weather capability — current conditions."""

from pydantic import BaseModel, Field

from app.agents.capabilities._registry import (
    CapabilityBuildContext,
    CapabilityToolInfo,
    register,
)
from app.agents.capabilities.weather._capability import Weather

__all__ = ["Weather"]


class WeatherConfig(BaseModel):
    units: str = Field(
        default="metric",
        pattern="^(metric|imperial)$",
        title="Units",
        description="metric for °C and km/h, imperial for °F and mph.",
    )


@register(
    id="weather",
    name="Weather",
    category="data",
    description="Read current conditions for a place instead of assuming them.",
    tools=(
        CapabilityToolInfo(
            id="current_weather",
            description="Get the current weather for a city.",
        ),
    ),
    config_schema=WeatherConfig,
    scopes=("weather:read",),
)
def _build(ctx: CapabilityBuildContext) -> Weather | None:
    """Build the capability from its validated config."""
    config = ctx.config if isinstance(ctx.config, WeatherConfig) else WeatherConfig()
    return Weather(units=config.units)
```

- **`id`** vai para toda spec publicada e é a única coisa que nunca deve
  mudar. Renomeie livremente; re-identifique nunca.
- **`tools`** não tem padrão, de propósito. Omitir o argumento é um
  `TypeError`; uma capacidade genuinamente sem ferramentas diz `tools=()`. O `id` de cada entrada
  é aquilo em que `tool_approval` e `tool_overrides` de uma spec se baseiam, e sua
  `description` deve ser o próprio resumo da docstring da ferramenta — a pessoa que escolhe
  o que precisa de aprovação e o modelo que escolhe quando agir devem ler o mesmo texto,
  não duas paráfrases que divergem.
Chamadas de ferramenta registradas mantêm este `id` estável como `tool_id`, ao lado do nome real que o modelo chamou. Renderizadores de chat e desenhos compartilhados usam essa identidade, então uma renomeação por agente mantém sua visão depois de recarregar. Chamadas mais antigas sem um id recorrem ao seu nome registrado; chamadas MCP externas recém-registradas carregam uma apresentação genérica explícita e não podem reivindicar uma visão embutida pelo nome.

- **`config_schema`** gera o formulário do Builder e é validado na publicação,
  então um valor ruim falha enquanto alguém está olhando para um formulário em vez de no meio de uma execução.
  Dê a todo campo um `title` e uma `description` escritos para a pessoa que o preenche,
  e os mesmos dois sob `capabilityConfig.<id>.<field>` em
  `frontend/messages/en.json`, `pl.json` e `de.json`. Sem um título o formulário
  mostra o nome do campo, em inglês, em todo idioma;
  `tests/test_capability_registry.py` falha em um campo sem título ou sem
  entrada de catálogo, e em uma entrada em inglês que difere do esquema.
- **`scopes`** são recusados no momento da compilação quando a organização não os concedeu.
- **`side_effecting=True`** marca as ferramentas da capacidade como agindo no mundo,
  e o Builder diz isso ao lado da escolha de aprovação. Isso não barra nada: nenhuma ferramenta
  espera por uma pessoa até um autor pedir.
- **Retornar `None`** significa "não contribui nada para *este* agente" e a
  capacidade não é anexada de forma alguma. `knowledge` faz isso quando nenhuma coleção
  está vinculada: uma ferramenta de busca que sempre retorna vazio é pior do que nenhuma, porque
  o modelo continua tentando usá-la.
- **`ctx.resources`** carrega o que foi resolvido do banco de dados para esta execução —
  nomes de coleção, skills (habilidades). Uma capacidade nunca consulta por eles ela mesma; o
  modelo pergunta *o que* buscar, nunca *onde*.

!!! danger "Uma ferramenta não declarada executa sem barreira, e nada diz isso"

    `tools=` é aquilo para o que o Builder oferece aprovação por ferramenta e aquilo em que a
    trava de aprovação corresponde. A metade perigosa da falha é silenciosa: um
    autor adiciona uma segunda ferramenta, com efeito colateral, esquece de declará-la, e ela executa
    sem supervisão para sempre. `tests/test_capability_registry.py` compara a lista declarada
    contra as ferramentas realmente oferecidas ao modelo — que é a única
    coisa que captura isso.

**O construtor pode retornar uma capacidade que não escrevemos.** Sua assinatura é
`CapabilityBuildContext -> AbstractCapability[Any] | None`, então qualquer coisa que o Pydantic
AI envie é um retorno válido — `thinking/` registra `pydantic_ai.capabilities.Thinking`
e não tem `_capability.py` de forma alguma. Envolver uma delas para torná-la "nossa" apenas
adiciona um segundo lugar para o mesmo valor ser definido. O registro carimba a
instância retornada com o id do registro, que é aquilo em que a trava de aprovação corresponde,
então uma capacidade estrangeira chega com a mesma identidade que uma local.

O estreitamento `isinstance` em vez de um cast é como todo builtin faz isso:
`ctx.config` é tipado como o modelo base porque o registro não sabe qual
esquema esta capacidade declarou, e uma capacidade vinculada sem configuração alguma
recebe seus padrões em vez de um travamento.

!!! important "Depois adicione o módulo a `load_builtins()` em `_registry.py`"

    Um módulo que ninguém importa não existe no que diz respeito ao Builder.
    Esse acoplamento é pretendido — registro é uma importação, não uma varredura.

## 3. Escreva o README { #3-write-the-readme }

Toda pasta de capacidade tem um. Diga por que ela existe, o que ela deliberadamente
não faz, e qualquer decisão que um leitor futuro de outra forma desfaria. É aqui que o
raciocínio vive, não na mensagem de commit.

## 4. Teste-a { #4-test-it }

!!! danger "`app/agents/**` está em 100% de cobertura, imposto no CI"

    Uma nova capacidade com um ramo não testado reprova a compilação. Você **não** precisa
    alargar a barreira para ela: ambas as listas em `backend/pyproject.toml` já carregam
    o glob `app/agents/**`, e
    `test_every_file_in_a_platform_package_is_gated` existe para manter isso verdadeiro.
    Editar essas listas é para um novo *pacote* de plataforma, fora dos já
    globados. Veja `## Testing` em
`AGENTS.md`, e `tests/test_capability_registry.py` para o estilo.

Vale cobrir especificamente:

- o esquema de configuração recusando um valor ruim, já que essa é a barreira do momento da publicação
- o construtor retornando `None` quando deveria não contribuir nada
- a recusa de escopo, se a capacidade declarar um
- a própria ferramenta, incluindo o que ela faz quando a coisa que ela chama está indisponível

## Onde ela aparece { #where-it-shows-up }

Nada mais precisa mudar. `GET /api/v1/agents/capabilities` serve o
registro, o seletor do Builder renderiza a partir dele, e `schema-form.tsx` gera
o formulário de configuração a partir de `config_json_schema()`. Uma capacidade adicionada aqui está
no produto na próxima reinicialização.

Duas coisas que o formulário gerado lê e que vale conhecer ao escrever o
esquema:

- **O padrão de um campo é exibido como seu valor**, não como cinza de placeholder. Nada
  é armazenado até alguém editá-lo, então o campo continua acompanhando um padrão que
  depois muda no código — mas o que uma pessoa vê é o que acontecerá se ela
  não mexer nele. Dê a todo campo opcional um padrão sensato e o formulário estará
  preenchido na chegada.
- **Um `Literal` renderiza seus valores brutos** a menos que o esquema diga o contrário, e
  valores brutos são formato de spec: `clear_tool_results` em um dropdown é uma escolha
  que alguém faz adivinhando. Diga o que cada um faz com
  `json_schema_extra={"x-enum-labels": {value: "what it does"}}` no campo —
  uma palavra-chave de extensão, porque o JSON Schema não tem nenhuma, mantida ao lado da definição
  pela mesma razão que `description` é.
- **Uma string é uma caixa de uma linha** a menos que o esquema diga o contrário, e um prompt em
  uma é um campo em que ninguém pode ler o que está editando.
  `json_schema_extra={"x-multiline": True}` lhe dá o editor Markdown que as
  próprias instruções do agente recebem — fonte ou prévia, e uma recusa ligada ao
  campo. Mesma forma de extensão, mesma razão.

## Adicionando uma ferramenta a uma capacidade existente { #adding-a-tool-to-an-existing-capability }

Geralmente o movimento certo quando o novo comportamento pertence a uma decisão que alguém já
tomou — uma segunda forma de ler a base de conhecimento ainda é "busca de conhecimento".
Três passos, e o segundo é o que é esquecido:

1. **Escreva a função** em `_toolset.py` e adicione-a ao conjunto de ferramentas. Sua docstring
   é o prompt; diga *quando recorrer a isto*, não o que a função faz.
2. **Declare-a** na tupla `tools=` em `__init__.py`. Uma ferramenta sobre a qual o registro
   não sabe não pode ser aprovada, não pode ser renomeada por agente, e não
   aparece no Builder — ela simplesmente executa.
3. **Verifique o teste de divergência.** `tests/test_capability_registry.py` constrói toda
   capacidade registrada e compara a lista declarada contra as ferramentas realmente oferecidas ao modelo.
   É o que captura o passo 2 sendo pulado, e o que relata
   o dia em que um pacote upstream renomeia uma das ferramentas que reexportamos — as três da capacidade `skills`
   vêm de `pydantic-ai-skills`, então seus nomes são de outra pessoa
   para mudar.

!!! tip "Uma ferramenta com efeito colateral ao lado de ferramentas somente leitura é um sinal"

    `side_effecting` é por capacidade, então a capacidade agora são duas decisões
    usando um nome. Prefira uma segunda capacidade; `approval` por ferramenta em uma spec
    permite que um *autor de agente* seja mais rigoroso do que o padrão, e não é um substituto
    para declarar a verdade.

## Adicionando uma ferramenta que ninguém aqui precisa escrever { #adding-a-tool-nobody-here-has-to-write }

Se a ferramenta é uma chamada a uma API de terceiros que já publica um servidor MCP,
considere se ela pertence ao código de forma alguma. Uma capacidade é certa para algo que a
plataforma precisa garantir; um servidor que o fornecedor mantém é certo para o resto. Veja
[MCP](../mcp.md) e
[Adicionar um servidor ao catálogo MCP](add-mcp-server.md).
