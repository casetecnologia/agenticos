---
source_sha: "3e2a9620fb45"
---

# Sobre o AgenticOS { #about-agenticos }

O AgenticOS é o sistema operacional para os agentes de IA de uma empresa: auto-hospedado, de código
aberto, multiorganização (multi-tenant).

Ele existe por causa de uma observação. A maioria dos frameworks de agentes lhe dá uma biblioteca —
você escreve Python e o implanta, e toda alteração no comportamento de um agente é um
pull request, uma revisão e uma release. Isso é exatamente certo para uma funcionalidade de produto
e exatamente errado para os quarenta pequenos agentes que uma empresa realmente quer, porque
a pessoa que sabe o que o agente deve dizer não é a pessoa com acesso de commit.

Aqui, **o código define e a configuração compõe**. Uma equipe de negócio monta
agentes em um navegador — instruções, um modelo, um conjunto de capacidades, um orçamento —
e engenheiros estendem o que há para montar, em Python tipado. A configuração
só pode ter acesso ao que o código registrou, que é o que torna um Builder (construtor) sem código
seguro para entregar a alguém que não é engenheiro.

A spec (especificação) é um documento, então ela versiona na publicação e exporta como YAML para seu
próprio repositório git. O teto não é esse documento: é tudo o que seus
engenheiros colocarem no registro.

## O que torna algo um sistema operacional para agentes { #what-makes-something-an-operating-system-for-agents }

A palavra é usada de forma vaga nesta categoria, e a crítica procede. Vale deixar
claro o que ela precisa significar, porque um sistema operacional não é um estado de espírito: são sete
funções, e um produto ou as cumpre ou não cumpre.

Use isto como um teste. Execute-o no AgenticOS, e execute-o em qualquer coisa contra a qual você o esteja
comparando.

| Um sistema operacional… | …e para agentes isso é |
|---|---|
| **Executa e isola processos** | Uma execução (run) é o processo. Ela começa, pode ser interrompida, é isolada de outros tenants, e deixa um registro do que fez |
| **Impõe limites de recurso** — cota, cgroups | Um orçamento, verificado *antes* de o trabalho ser permitido em vez de contabilizado depois, em uma unidade pela qual alguém é responsável |
| **Controla acesso** — usuários, permissões, `sudo` | Permissões verificadas no local da chamada, não nomes de papel; e um caminho de escalonamento para qualquer coisa que aja no mundo externo |
| **Acessa hardware por meio de drivers** | Uma interface para muitos provedores de modelo e muitos servidores de ferramenta, então trocar qualquer um não reescreve a coisa que o usa |
| **Mantém um sistema de arquivos** | Algum lugar durável para o próprio conhecimento da organização, com as regras de acesso vinculadas a ele |
| **Dá a muitas interfaces um shell** | O mesmo agente respondendo em todas as superfícies por um único caminho de execução, em vez de cada superfície implementar o seu |
| **Escreve um registro de auditoria** | Quem executou o quê, quando, quanto custou, quem aprovou — escrito tenha a execução sido bem-sucedida ou não |

### Como o AgenticOS responde a cada um { #how-agenticos-answers-each-one }

| | |
|---|---|
| Processos | Execuções são de primeira classe: histórico, custo, status e isolamento de tenant imposto por restrições de banco de dados em vez de por código de serviço |
| Limites de recurso | [Orçamentos mensais](../governance.md) por agente, verificados antes de cada requisição de modelo. Uma execução que falha ainda registra o que gastou, porque um orçamento que ignora falhas não é um orçamento |
| Controle de acesso | Um [catálogo de permissões](../permissions.md) em código, papéis compostos a partir dele, concessões por recurso que ampliam e nunca estreitam. `approval: required` é o `sudo` — a execução pausa e aguarda uma pessoa |
| Drivers | [28 provedores de modelo](../models.md) atrás de um perfil de modelo, e [qualquer servidor MCP por URL](../mcp.md). Altere o perfil e todo agente que o usa é atualizado, sem que nenhum precise ser republicado |
| Sistema de arquivos | [Coleções, skills e contexto](../file-processing.md) em seu próprio Postgres, embeddings indexados por organização |
| Shell | Um executor atrás de [chat web, a API, Slack, Microsoft Teams, Telegram, e-mail, SMS, uma linha telefônica, um widget, uma página hospedada e um agendamento](../channels.md) |
| Registro de auditoria | Toda execução, toda decisão de aprovação, toda rotação de segredo — com os valores alterados, nunca linhas inteiras do banco, e nunca uma chave em texto puro |

!!! info "Por que o teste é escrito para ser aplicado a nós também"

    Uma lista de verificação que só produz uma resposta é marketing. Esta é
    genuinamente utilizável contra qualquer produto na categoria, e é como gostaríamos
    de ser julgados — inclusive na linha abaixo, onde a resposta ainda não é
    boa o bastante.

### Onde o AgenticOS ainda não está completo { #where-this-one-is-not-finished }

O monitoramento é a mais fraca das sete funções. Toda execução registra um
`logfire_trace_id` e ainda não há nada que o leia, então o que você recebe hoje é histórico de execução,
custo e status em vez de uma tendência acionável. Ele está no
[roteiro](https://github.com/vstorm-co/agenticos/blob/main/docs/ROADMAP.md) como R11.

Mais duas lacunas que vale conhecer antes de comparar: ainda não há SAML ou SCIM —
a entrada é login único (SSO) via OIDC, LDAP, Kerberos, Google e e-mail, e um provedor de identidade
apenas SAML passa por um intermediário como Keycloak — e os papéis são os seis
embutidos, sem papéis personalizados. Testar um agente antes de publicá-lo é
coberto por [execuções de avaliação](../evals.md) contra conjuntos de dados versionados.

## Para quem ele é { #who-it-is-for }

Uma empresa que quer mais de três agentes, e os quer governados.

- **A pessoa que constrói o agente** não escreve Python. Ela escreve
  instruções, liga capacidades, aponta para uma coleção de conhecimento e define um
  orçamento.
- **A pessoa responsável pela conta** recebe orçamentos que param uma execução, aprovações
  nas ferramentas que ela escolhe, e uma trilha de auditoria.
- **O engenheiro** recebe uma spec que exporta como YAML para seu próprio repositório git,
  uma API HTTP, e uma plataforma cujo código-fonte ele pode ler.

## O que ele deliberadamente não é { #what-it-deliberately-is-not }

**Ele não é um framework para escrever um agente.**
[Pydantic AI](https://ai.pydantic.dev) é o runtime por baixo, e se o que
você quer é um único agente em Python como parte de um produto, use-o diretamente.

Isso não é o mesmo que dizer que isto é fechado para código. Estendê-lo *é* Python
— uma [capacidade](../howto/add-capability.md) é código tipado e testado neste
repositório, e um conector, um canal ou uma estratégia de ingestão é o mesmo
padrão. A diferença é que você escreve a ferramenta uma vez e todo mundo compõe
com ela depois.

**Ele não é um serviço hospedado.** Seus prompts, conversas e documentos
permanecem em sua própria implantação, em seu banco de dados e armazenamento. As únicas requisições
de saída são as que seus agentes fazem e as de que um analisador de coleção ou
provedor de embedding precisa, mais [diagnósticos de implantação](../configuration.md#diagnostics), que estão
ligados por padrão e podem ser desligados. Preços de modelo vêm de um snapshot empacotado
com a release. Um sistema operacional se instala em sua própria máquina; ninguém aluga
um kernel por assento.

**Ele não é um lugar para escrever integrações.** Uma integração com um produto SaaS
é uma [conexão MCP](../mcp.md), não um módulo Python que alguém neste
repositório mantém contra a API desse produto. É por isso que o catálogo de capacidades
é curto e permanece curto.

## A parte que realmente é o produto { #the-part-that-is-actually-the-product }

A maior parte do valor aqui está no que a plataforma **recusa**: uma leitura entre tenants,
um escopo não concedido, uma violação de orçamento, uma segunda decisão em uma aprovação decidida, uma
spec que falha na validação na publicação.

O caminho feliz — uma chamada de modelo com algumas ferramentas acopladas — é a metade fácil, e uma
dúzia de bibliotecas o faz bem. As recusas são a metade que decide se você
pode entregar um agente a alguém que não é você.

## Quando usar outra coisa { #when-to-use-something-else }

Quatro das sete funções são coisas que uma biblioteca nunca fará por você, e três
delas são coisas que uma plataforma hospedada fará sem lhe dar a máquina. Nenhuma
das duas é uma crítica; são produtos diferentes.

[Qual escolher, e quando →](comparison.md)

## De onde ele veio { #where-it-came-from }

Gerado a partir do
[Full-Stack AI Agent Template](https://github.com/vstorm-co/full-stack-ai-agent-template),
que é por isso que "a camada de plataforma" e "herdado do template" são distinções que
aparecem nos documentos para contribuidores. A camada de plataforma — tudo que o AgenticOS adiciona
por cima — é mantida em 100% de cobertura de testes no CI. Os subsistemas herdados são
relatados, mas não barram a compilação, porque submeter código que não projetamos ao
mesmo critério só rende um número de cobertura, não confiança.

As seis decisões por trás da forma dele — por que um agente é um arquivo, por que o formato de spec
só avança, por que a validação acontece na publicação — são escritas para
contribuidores em
[`docs/about/design.md`](https://github.com/vstorm-co/agenticos/blob/main/docs/about/design.md).

## Quem o constrói { #who-builds-it }

[Vstorm](https://vstorm.co), e qualquer pessoa que envie um pull request.

## Resumo { #recap }

- **O código define, a configuração compõe** — uma equipe de negócio monta agentes,
  engenheiros estendem o que há para montar, e nenhum espera pelo outro.
- "Sistema operacional" é uma **especificação aqui, não um rótulo** — sete funções, cada uma
  com um mecanismo por trás dela.
- O teste deve ser **aplicado a outros produtos também**, e a este:
  monitoramento é a linha onde a resposta honesta é "ainda não".
- O produto é principalmente as **recusas**, não o caminho feliz.
- Ele roda em **sua máquina**, porque é isso que um sistema operacional faz.

[Quando usar outra coisa →](comparison.md) · [Instale-o →](../install.md)
