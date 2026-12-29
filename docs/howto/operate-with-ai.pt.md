---
source_sha: "ed3e45cb33d7"
---

# Operar o AgenticOS com um cliente de IA { #operate-agenticos-with-an-ai-client }

O [plugin AgenticOS](https://github.com/vstorm-co/agenticos/tree/main/plugins/agenticos)
adiciona procedimentos às ferramentas MCP da plataforma: escolher um caminho de implantação, configurar
dependências, construir soluções e lançar agentes testados. Ele usa a autoridade do membro
conectado em uma organização. A instalação precisa de um terminal ou executor de CI.

## Instalar e conectar { #install-and-connect }

```bash
claude plugin marketplace add vstorm-co/agenticos
claude plugin install agenticos@agenticos
claude mcp add --transport http agenticos https://<api-host>/mcp
```

Termine o OAuth no navegador e selecione a organização e os escopos pretendidos.
Configurações → Clientes MCP lista comandos de conexão específicos do cliente. O plugin
não contém endereço de servidor fixo. Veja [MCP](../mcp.md) para regras de acesso e aprovação.

Além de construir, as ferramentas operam o resto do console: visões de tabela, importações
e arquivamento, comentários de registro, tarefas, arquivos e links de projeto, compartilhamento com pessoas e grupos,
apps, orçamentos de agente, grupos e papéis, a fila de aprovação, o link de entrada de um serviço
e a agenda da pessoa. A [tabela de ferramentas](../mcp.md#agenticos-as-an-mcp-server)
lista cada uma com a permissão de que ela precisa.

A linha de base foi testada em 1.82.2. Novas ferramentas de dependência, qualidade e pacote usam
o contrato MCP 1, anunciado por `get_platform_context`. Um servidor sem ele ainda pode
usar suas ferramentas existentes. O cliente precisa descobrir recursos e escopos;
números de versão sozinhos não concedem acesso. Rotas apenas de assistente exigem OAuth,
enquanto chaves comuns de organização mantêm sua fronteira de API pública.

## Construir e lançar uma solução { #build-and-release-a-solution }

Descreva o resultado, usuários, fontes e efeitos permitidos em suas próprias palavras.
O cliente descobre capacidades, nós de fluxo de trabalho, conexões e recursos existentes
antes de projetar uma solução. Suporte, trabalho de repositório e pacotes de integração
são exemplos, não o limite de casos de uso suportados.

Perfis de modelo podem referenciar ids existentes do cofre (vault). `list_secret_references` expõe
apenas nomes, ids, tipos e propósitos acessíveis; ele omite valores e dicas.
A descoberta de endpoint de embedding identifica conexões de serviço. `get_setup_link` devolve
a entrada de credencial e o consentimento OAuth à própria sessão do console da pessoa.
Nunca cole uma credencial ou callback OAuth na conversa ou em um pacote.

`plan_solution` valida um manifesto e retorna seu hash e permissões exigidas.
`install_solution` precisa desse hash, do manifesto exato e de uma chave de instalação.
Ele cria recursos privados e seu recibo em uma transação de banco de dados, sem
publicar, executar, indexar ou agendar. Novas tentativas correspondentes repetem o recibo;
um manifesto alterado no mesmo chamador/organização/chave é recusado. Outra cópia
precisa de outra chave e nomes de recurso que não conflitem.

Referências lógicas de pacote vinculam agentes ao seu novo Context, skills e conhecimento.
Uma preparação de fluxo de trabalho pode incluir uma tabela e seu placeholder. Referências externas de modelo,
embedding e conexão permanecem ids explícitos específicos da implantação.
Leia os recursos de volta depois da instalação: um recibo é histórico, não prova de que eles
não foram desde então editados ou removidos. Edite recursos instalados por meio de suas operações normais;
a instalação não os sobrescreve como uma atualização de pacote.

Para uma release, crie um conjunto de dados (dataset) com casos pontuados, estime e execute avaliações, inspecione
o resultado, depois publique uma versão e promova um ambiente. Fixe produção
antes de publicar se ela acompanhar a mais recente e você precisar de release em estágios. Conexões de teste
existentes, proteções e restrições de override se aplicam. Faça rollback reapontando um
ambiente para uma versão existente, preservando o histórico. Veja [Ambientes](../environments.md).

## Verificar uma implantação ou fork { #verify-a-deployment-or-fork }

A skill de implantação usa o [procedimento existente de host único](../deploy.md),
comandos de bootstrap e doctor. A skill de desenvolvimento mantém o próprio prefixo de imagem de um fork
e PRs de atualização upstream. O MCP da plataforma não concede autoridade SSH ou de nuvem.

Para uma verificação local descartável da infraestrutura básica a partir de um checkout:

```bash
uv run --directory backend python ../scripts/agenticos_smoke.py --version 1.84.0
# Execute the displayed plan, saving a report outside the disposable stack:
uv run --directory backend python ../scripts/agenticos_smoke.py --version 1.84.0 --run --report /tmp/agenticos-smoke.json
```

A verificação usa imagens publicadas, um projeto Compose isolado, credenciais locais
geradas e um modelo local determinístico. Ela faz bootstrap de uma organização,
verifica o console e a API, e completa uma execução de agente por meio de um cliente MCP real.
Ela remove seus contêineres e volumes depois. Isso verifica a integração básica da plataforma,
não a qualidade do modelo, um provedor pago, DNS externo ou TLS de produção.
