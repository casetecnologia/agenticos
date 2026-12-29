---
source_sha: "51712be94fdc"
---

# Implantar no Kubernetes { #deploy-on-kubernetes }

`charts/agenticos` instala a API, o worker e o console a partir de imagens de
versão. Ele exige PostgreSQL externo com pgvector, Redis/Valkey e um bucket S3
existente. Ele não instala bancos de dados nem provisiona os backups deles. O
`appVersion` do chart é a versão de imagem padrão; fixe outra versão com
`image.tag`, ou use `image.backendDigest` e `image.frontendDigest` para imagens
imutáveis.

Imagens de backend anteriores à 1.63.0 esperam arquivos temporários de
ingestão compartilhados e não são suportadas por este chart.


## Kubernetes e OpenShift { #kubernetes-and-openshift }

O Kubernetes agenda e gerencia contêineres. O Red Hat OpenShift é uma
plataforma Kubernetes com componentes e políticas adicionais, incluindo
Security Context Constraints (SCC), integração SELinux e Routes. O mesmo chart
é o ponto de partida para ambos; um teste bem-sucedido no Kubernetes não
valida esses componentes do OpenShift nem a integração de identidade e
armazenamento de um provedor de nuvem.

| Caminho de implantação | Evidência e verificações restantes |
| --- | --- |
| Kubernetes com Helm | Smoke reproduzível com kind descrito abaixo; ingress público e imposição de NetworkPolicy ainda precisam dos testes do seu cluster |
| OpenShift com Helm | OpenShift Local 5.0.0 passou em restricted-v2, ciclo de vida do Helm, Routes HTTPS, WSS e NetworkPolicies com imposição; valide seu cluster e armazenamento separadamente |
| Argo CD em OpenShift local | Argo CD Core 3.6.1 passou em instalação por sincronização completa, recusa de migração, atualização de configuração e reversão Git compatível no mesmo schema de banco de dados |
| Sandbox e OIDC | Integrações opcionais com configuração e testes de aceitação separados abaixo |

## Compatibilidade e limites { #compatibility-and-limits }

O teste reproduzível usa kind 0.33.0, Kubernetes 1.37.0 e Helm 4.3.1. Ele
verifica admissão restrita de Pod Security, sistemas de arquivos raiz somente
leitura, UIDs numéricos arbitrários, migrações, login, uma resposta de agente
publicado, upload S3, ingestão e uma execução durável em segundo plano. O
modelo é um cenário de teste determinístico de protocolo; o teste não faz nenhuma
afirmação sobre a disponibilidade ou qualidade de resposta de um provedor pago.

**O OpenShift Local foi testado** com CRC 2.65.0, OpenShift 5.0.0
(Kubernetes 1.36.5), Helm 4.3.1 e imagens da aplicação 1.80.0. API, worker e
console foram admitidos sob `restricted-v2`, com UIDs atribuídos pelo
namespace, raízes somente leitura e nenhum `anyuid`, SCC privilegiado ou
concessões de socket de nó. `values-openshift.yaml` deixa a atribuição de UID e
`fsGroup` para o SCC. Essa evidência não cobre outras versões do OpenShift,
integração com Azure ou drivers de armazenamento.

O chart base não tem daemon de sandbox, socket do Docker, serviço de browser
nem renderizador de artefatos. Execução em contêiner, uso de
computador/browser e renderização que exigem esses serviços permanecem
indisponíveis até você configurar um serviço externo apropriado. Para conexões
de sandbox, use a [configuração de sandbox](sandbox.md) do produto e o cofre;
não monte o `/var/run/docker.sock` de um nó em pods da aplicação.

## Prepare os serviços externos { #prepare-external-services }

Crie o banco de dados e o usuário `agenticos` em um servidor PostgreSQL com
pgvector habilitado. Permita que a identidade de migração crie a extensão
vector, ou peça ao administrador do banco de dados para instalá-la primeiro.
Dê à aplicação acesso ao próprio banco de dados, banco Redis e bucket. Veja
[serviços externos e contagens de conexão](scaling.md).

Crie o bucket antes da inicialização: avatares de agentes iniciais também usam
armazenamento de arquivos. Defina a criptografia do bucket conforme seu
provedor. `sse-s3` é o padrão; `storage.encryption: sse-kms` também precisa de
`storage.kmsKeyId`. Um MinIO de teste sem KMS usa `none`; isso não é uma
instrução para desabilitar a criptografia em produção.

Use seu gerenciador de segredos para criar um Secret no namespace da aplicação
**antes de o Helm executar**. Ele precisa conter valores independentes de
`SECRET_KEY`, `API_KEY`, `VAULT_MASTER_KEY` gerados com `openssl rand -hex 32`,
e `POSTGRES_PASSWORD`. Preserve essas chaves entre atualizações. A chave do
cofre é necessária para descriptografar credenciais de tenant armazenadas;
mudá-la é uma [rotação de chave](secrets.md), não uma reinstalação. Adicione
`REDIS_PASSWORD` quando exigido e o par `FILE_STORAGE_S3_ACCESS_KEY` /
`FILE_STORAGE_S3_SECRET_KEY` para credenciais S3 estáticas. Omita ambas as
chaves S3 ao usar a cadeia de credenciais de identidade de carga de trabalho do
seu provedor.

O chart referencia uma conta de serviço existente com montagem automática de
token da API desabilitada. Para identidade de carga de trabalho, forneça o
nome dela com `serviceAccountName` e configure o token de identidade
projetado/anotações do provedor nessa conta. Hooks de migração também a usam.
Chaves de provedor de modelo permanecem segredos da organização no cofre do
produto.

Para `postgres.sslMode: verify-full` (o padrão) ou `verify-ca`, crie o Secret
`trust.existingSecret` com uma chave `postgres-ca.crt` contendo o certificado
CA do banco de dados. O chart o monta somente leitura na migração, API e worker
e define `PGSSLROOTCERT`. `trust.postgresCaKey` seleciona outro nome de
arquivo. Para uma CA Redis privada, inclua também um pacote CA
público/privado combinado e nomeie sua chave com `trust.sslCaKey`; isso define
`SSL_CERT_FILE`. Mantenha raízes públicas nesse pacote se provedores de modelo
usarem certificados públicos. Outras configurações de CA de SDK, como
`AWS_CA_BUNDLE`, podem referenciar a mesma montagem por meio de `extraEnv`.

## Instalar { #install }

Use o chart da tag do repositório para a versão que você implanta. Crie um
`cluster-values.yaml` de propriedade do operador contendo configuração, não
credenciais:

```yaml
existingSecret: agenticos-runtime
public:
  siteUrl: https://app.example.com
  apiUrl: https://api.example.com
  websocketUrl: wss://api.example.com
postgres:
  host: postgres.internal
  database: agenticos
  user: agenticos
  sslMode: verify-full
trust:
  existingSecret: agenticos-trust
  postgresCaKey: postgres-ca.crt
redis:
  host: valkey.internal
  ssl: true
storage:
  bucket: agenticos-files
  region: eu-central-1
  # endpoint: https://s3.example.com
  # pathStyle: true
image:
  tag: "1.80.0"
trustedProxy:
  enabled: true
  namespaceLabels:
    kubernetes.io/metadata.name: ingress-system
  podLabels:
    app.kubernetes.io/name: your-ingress-controller
ingress:
  enabled: true
  className: your-ingress-class
  siteHost: app.example.com
  apiHost: api.example.com
  tls:
    - secretName: agenticos-tls
      hosts: [app.example.com, api.example.com]
```

```bash
helm lint charts/agenticos --strict -f cluster-values.yaml
helm upgrade --install agenticos charts/agenticos \
  --namespace agenticos --create-namespace -f cluster-values.yaml \
  --wait --timeout 15m
kubectl -n agenticos exec deployment/agenticos-agenticos-api -- agenticos cmd bootstrap
```

Leia [Instalar](install.md) para credenciais de inicialização e configuração
de provedor. Se o namespace ainda não existir, crie-o antes de criar o Secret
de runtime. Defina `imagePullSecrets` para registros que exigem autenticação.
Não use `kubectl apply` na saída renderizada do chart: isso contorna a
ordenação de migração do Helm.

Use dois nomes de host públicos, como na [implantação com Compose](deploy.md#why-two-hostnames).
O controlador de ingress precisa suportar upgrades de WebSocket, timeouts de
ociosidade e de requisição suficientemente longos, e os tamanhos de upload que
você permite. Configure-os com as anotações próprias do seu controlador; o
chart preserva `ingress.annotations`. Encerre o TLS com seu Secret de
certificado existente ou controlador de certificados. Operadores OpenShift
podem deixar o ingress desabilitado e fornecer suas próprias duas Routes.

Restrinja o tráfego de rede com as políticas do seu cluster: o console acessa
a API; API e worker têm acesso a Postgres, Redis, S3 e provedores ou serviços
externos explicitamente configurados. Não exponha portas de banco de dados ou
worker publicamente.

Ingress público exige `trustedProxy.enabled: true` e seletores de rótulo de
namespace/pod não vazios para o controlador de ingress. Substitua os seletores
de exemplo pelo namespace e pods reais do seu controlador protegido. Isso
habilita `RATE_LIMIT_TRUST_FORWARDED_FOR` junto com NetworkPolicies: só esse
controlador pode entrar no console; a API também aceita os pods do console da
versão. Use um CNI que imponha NetworkPolicy, e não exponha nenhum dos serviços
diretamente. Mantenha esses namespaces protegidos contra criação de pods não
confiáveis. Sem imposição de política, não habilite o encaminhamento confiável.

Configure exatamente um proxy confiável para acrescentar o cliente real ao
`X-Forwarded-For`. O limitador lê seu endereço mais à direita, e o console
preserva esse cabeçalho ao fazer proxy de autenticação. Se um CDN/balanceador
de carga adicionar outro salto, normalize o endereço verificado do cliente na
sua borda. O smoke ClusterIP não valida seu controlador de ingress ou CNI
escolhido; verifique o isolamento e o encaminhamento deles antes de expor
tráfego de produção. Routes/proxies externos precisam das mesmas configurações
de proxy confiável.

## Credenciais S3 e solução de problemas de inicialização { #s3-credentials-and-bootstrap-troubleshooting }

S3 é o protocolo de armazenamento, não uma exigência de usar a AWS. Para um
serviço compatível como o MinIO, defina `storage.endpoint`, `storage.bucket`,
`storage.region` e os requisitos de `storage.pathStyle` e criptografia do
provedor. A API nativa do Azure Blob Storage não é um endpoint S3; use um
serviço compatível com S3 para este chart.

Coloque credenciais estáticas no Secret nomeado por `existingSecret`, usando as
chaves exatas `FILE_STORAGE_S3_ACCESS_KEY` e `FILE_STORAGE_S3_SECRET_KEY`. Os
pods de API, worker e migração carregam esse Secret por meio de `envFrom`. Não
coloque chaves sob `storage` ou `extraEnv`, no Git, ou em um comentário público
de solução de problemas. Uma identidade de carga de trabalho precisa fornecer
uma cadeia de credenciais entendida pelo cliente S3; uma identidade de cluster
Azure sozinha não fornece credenciais S3.

`botocore.exceptions.NoCredentialsError` durante `agenticos cmd bootstrap`
significa que o cliente S3 não encontrou credenciais ao salvar um avatar
inicial. A transação do banco de dados é revertida; a linha anterior “Created
owner” não prova que ela foi confirmada. Corrija o Secret, reinicie API e
worker para recarregar as variáveis de ambiente, espere a prontidão e execute a
inicialização de novo. Confira existência do bucket, acessibilidade do
endpoint, confiança TLS e permissões de escrita separadamente. Nunca imprima
valores do Secret para diagnosticar isso.

## Instalação no OpenShift e diretórios graváveis { #openshift-installation-and-writable-directories }

Crie primeiro o projeto, o Secret de runtime e a conta de serviço. Mantenha o
nome da versão `agenticos` para os comandos abaixo. Aplique o perfil candidato
antes dos seus valores específicos de cluster, e mantenha suas configurações
de UID e grupo não definidas:

```bash
oc new-project agenticos
helm upgrade --install agenticos charts/agenticos --namespace agenticos \
  -f charts/agenticos/values-openshift.yaml -f cluster-values.yaml \
  --wait --timeout 15m
oc -n agenticos get pods
oc -n agenticos get pods -o 'custom-columns=NAME:.metadata.name,SCC:.metadata.annotations.openshift\.io/scc'
```

Verifique se o SCC admitido é a política restrita pretendida. Não resolva
falhas de permissão concedendo `anyuid`, SCCs privilegiados ou um sistema de
arquivos raiz gravável. O frontend monta volumes `emptyDir` graváveis em
`/tmp`, `/app/.next/cache` e `/app/.next/server/route-cache`, onde o Next.js
copia cada página pré-renderizada na primeira vez que a serve (chart `0.1.2`;
um chart mais antigo falha nessa escrita em uma raiz somente leitura). As
montagens graváveis do backend são declaradas em `templates/_helpers.tpl`. Não
monte sobre todo `/app/.next` ou `/app/.next/server`, o que esconde o app
compilado.

Com `ingress.enabled: false`, forneça duas Routes HTTPS para os Services de API
e frontend do chart, ambas usando a porta nomeada `http`. Defina
`public.siteUrl`, `public.apiUrl` e `public.websocketUrl` para os endereços
externos delas. Configure timeouts do roteador, WebSockets e limites de
upload, além dos seletores protegidos do roteador sob `trustedProxy` e uma
implementação de NetworkPolicy com imposição. O encerramento TLS sozinho não
estabelece o tratamento correto do cliente encaminhado.

## Ordenação de migração do Argo CD { #argo-cd-migration-ordering }

O Argo CD renderiza modelos Helm; ele não executa `helm upgrade`. Seu
[mapeamento de hooks do Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/#helm-hooks)
transforma o Job de migração `pre-install` e `pre-upgrade` deste chart em
`PreSync`; `before-hook-creation` permite outra tentativa na próxima
sincronização. Provisione o namespace, os Secrets e a conta de serviço
**antes** dessa fase, fora desta Application ou em uma operação de
inicialização anterior e concluída.

Use uma sincronização completa da Application e confirme que o Job de migração
tem sucesso antes de qualquer mudança de Deployment. A sincronização seletiva
pula hooks. Adicionar anotações de hook do Argo CD muda o tratamento de hooks
do Helm; não misture esquemas de ciclo de vida sem testar o resultado. Mantenha
o nome da Application igual ao nome da versão do Helm, a menos que você
configure deliberadamente o rastreamento de recursos do Argo CD para preservar
os seletores de instância deste chart.

Reverter o Git não é um rollback do banco de dados. O Argo CD não implementa o
hook `pre-rollback` do Helm; uma sincronização completa do chart mais antigo
segue seu próprio caminho PreSync. Prove a recusa por migração falha, uma
atualização bem-sucedida e uma reversão compatível usando sua versão real do
Argo CD antes de habilitar a sincronização automática. Não execute Helm e Argo CD
como proprietários concorrentes da mesma versão.

Para OpenShift, carregue o perfil como um **arquivo de valores** Helm do Argo
CD:

```yaml
helm:
  releaseName: agenticos
  valueFiles:
    - values-openshift.yaml
```

Essa é a configuração `spec.source.helm` para o caminho de origem
`charts/agenticos`; adicione suas configurações de cluster não secretas e
referências a Secrets existentes como acima. Não confie em nulos inline de
`valuesObject` para remover UIDs ou `fsGroup` padrão. No teste local, eles não
chegaram ao Helm como pretendido; carregar o arquivo de perfil corrigiu a
recusa do SCC ao UID/grupo 1000 sem ampliar permissões.

O Argo CD Core 3.6.1 local passou na sincronização completa inicial, recusa do
PreSync falho com specs de Deployment inalteradas, uma atualização de
configuração do console e uma reversão de revisão Git compatível no mesmo
schema de banco de dados. Seu controlador tinha autoridade de escrita só no
namespace de validação e usou [`resource.respectRBAC: strict`](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/). Ele não recebeu `anyuid` nem uso de SCC privilegiado. Isso não valida o operador Red Hat OpenShift GitOps nem um downgrade do banco de dados.

## Configuração de OIDC e sandbox { #oidc-and-sandbox-configuration }

A configuração OIDC local preserva as tags e digests de imagem Helm instalados tanto do backend quanto do console; configurar o login não seleciona outra imagem da aplicação.

Configure as configurações OIDC não secretas do backend sob `extraEnv` de
nível superior, coloque `OIDC_CLIENT_SECRET` em `existingSecret`, e habilite o
botão de login separadamente:

```yaml
extraEnv:
  OIDC_ISSUER: https://identity.example.com/realms/company
  OIDC_CLIENT_ID: agenticos
  OIDC_REDIRECT_URI: https://api.example.com/api/v1/oauth/oidc/callback
frontend:
  extraEnv:
    OAUTH_PROVIDERS: oidc
    OIDC_DISPLAY_NAME: Company SSO
```

`frontend.extraEnv` está disponível a partir da versão `0.1.1` do chart;
charts mais antigos o ignoram. Ele contém configurações públicas do console,
nunca o segredo do cliente. URLs de backend e públicas gerenciadas pelo chart
têm precedência sobre chaves duplicadas de ambiente do frontend. Registre o
callback exato no provedor de identidade. Verifique o botão, redirecionamento,
callback, claim de e-mail verificado, acesso à organização, logout e as
restrições de registro da implantação. Veja [OIDC genérico](configuration.md#single-sign-on-generic-oidc)
para claims e configurações específicas de provedor. Um smoke de login por
senha que passa não testa SSO.

Para ferramentas de sandbox, opere um servidor OpenSandbox separado e registre
sua URL, imagem e chave do cofre em **Configurações → Sandboxes → Conexões**. O
chart base não o instala. A validação local no OpenShift usou
server/controller/execd/gateway 1.2.1, o provedor Kubernetes BatchSandbox e
Secure Access. Uma ferramenta real escreveu um arquivo e o turno seguinte se
reconectou e o leu; o teste de conexão utilizou um shell POSIX. Isso testa a
autenticação do endpoint e a carga de trabalho restrita, não gVisor,
isolamento por VM, política de saída, uso de browser ou renderização.

O chart de servidor 1.2.1 do fornecedor expõe a porta de contêiner 80. Para
este teste restrito, `configToml` usou `server.port = 8080` e
`scripts/kubernetes/opensandbox_ports.py` mudou a porta nomeada de contêiner
HTTP para 8080, preservando referências de Service/verificação. Use esse
pós-renderizador executável com Helm 3 (testado 3.22.1); o Helm 4 exige um
plugin pós-renderizador. O modelo de carga de trabalho montou volumes
`emptyDir` privados em `/workspace` e `/tmp` e deixou a atribuição de
UID/grupo para o SCC. O Secure Access usou o gateway privado e um Secret de
chaveiro separado. Essas são configurações do provedor, não valores do chart
do AgenticOS.

**A limpeza precisa da correção de exclusão de conversa nesta mudança.** A
1.80.0 lançada removia referências do workspace antes de enfileirar a
destruição remota. O manipulador candidato foi testado nessa imagem: excluir a
conversa removeu a sandbox e o pod do provedor. Não infira essa correção só da
tag da imagem. Navegação/download de arquivos do OpenSandbox pela API de
arquivo do workspace do console não está implementado; ferramentas de arquivo
do agente são um caminho separado. Veja [configuração de sandbox](sandbox.md).

A exclusão autoriza o acesso, trava a conversa e confere o acesso de novo antes de remover linhas do workspace. Isso mantém a exclusão de conta e a limpeza do workspace na mesma ordem de trava pai primeiro. A destruição pendente e sua entrega pós-confirmação mantêm sua proteção de rollback.

## Saúde, armazenamento e capacidade { #health-storage-and-capacity }

A API testa `/api/v1/health/live` para inicialização/vida e
`/api/v1/health/ready` para prontidão de banco de dados/Redis. Verificações do worker
conferem seu arquivo de heartbeat do banco de dados; inicialização/prontidão do
console usam `/login`, enquanto a vida confere seu socket de escuta. Um
provedor lento não falha a vida do processo. Cada carga de trabalho tem 60
segundos para parar; o worker para de reivindicar trabalhos e drena/recoloca
trabalho na fila.

Recursos são configurados separadamente sob `api.resources`,
`worker.resources`, `frontend.resources` e `migration.resources`. Dimensione o
worker para todos os filhos de ingestão configurados: a cota de memória deles é
adicional ao processo pai. Ajuste `extraEnv.WORKER_INGEST_CHILDREN` e `extraEnv.WORKER_INGEST_MEMORY_MB` junto com o limite
do pod. Escale com `api.replicas`, `worker.replicas` e `frontend.replicas`;
leve em conta o pool de banco de dados de cada processo antes de adicionar
réplicas.

Arquivos persistem no S3; o worker baixa cada ingestão para sua própria cópia
temporária. Nenhum sistema de arquivos compartilhado ou reivindicação RWX é
exigido. Diretórios de cache/preparação são volumes `emptyDir` limitados.
Perdê-los é esperado; eles não são backups. Um processo de ingestão morto pode
deixar um arquivo temporário até seu pod ser substituído; conclusão comum,
falhas de analisador e cancelamento removem a cópia do worker. Fontes de
sincronização de diretório local precisam ser acessíveis a partir do worker
executor; este chart não monta diretórios do operador em pods.

## Atualização e rollback { #upgrade-and-rollback }

Faça backup do Postgres, S3 e chaves de runtime antes de atualizar. Revise as
notas de versão e a compatibilidade da migração tanto com a aplicação antiga
quanto com a nova. Um Job pré-instalação ou pré-atualização executa
`agenticos db upgrade`; a falha dele impede o Helm de mudar as implantações.
Jobs falhos permanecem para diagnóstico:

```bash
kubectl -n agenticos logs job/agenticos-agenticos-migrate
helm history agenticos -n agenticos
```

Capture logs antes de tentar de novo: o próximo hook exclui o Job do hook
anterior. Não execute atualizações simultâneas de uma versão, use `--no-hooks`, ou
inicie manualmente novos pods após uma migração falha. Uma migração aplicada
parcialmente ainda precisa de avaliação do operador; o Helm não pode reverter
efeitos colaterais no banco de dados.

Atualizações contínuas exigem compatibilidade de schema e de trabalhos
enfileirados enquanto processos antigos permanecem vivos. Para uma mudança
incompatível, pare o tráfego de entrada, drene o trabalho ativo, escale as três
implantações para zero, faça backup, e então atualize em uma janela de
manutenção. Verifique a prontidão e uma execução real de agente antes de
reabrir o tráfego.

Para a primeira atualização para 1.63.0 em uma implantação S3 existente, drene a
ingestão e substitua os workers antes de atualizar a API, ou use uma janela de
manutenção. Novos processos da API não escrevem mais as cópias temporárias
compartilhadas esperadas por workers antigos. O armazenamento local de arquivos
mantém seu contrato de diretório compartilhado.

`helm rollback agenticos REVISION -n agenticos --wait --timeout 15m` restaura
uma aplicação mais antiga só quando seu hook de migração aceita o banco de
dados atual. Ele **não** faz downgrade do banco de dados. Se a imagem antiga
não reconhecer uma nova revisão, seu hook pré-rollback recusa o rollback antes
de substituir pods. Restaure um backup de banco de dados correspondente e
objetos/chaves compatíveis como uma operação deliberada de recuperação quando
as notas de versão exigirem. `helm uninstall` remove a aplicação; bancos de
dados externos, bucket e Secret de runtime permanecem de propriedade do
operador.

## Validação local e aceitação { #local-validation-and-acceptance }

Você pode testar ambas as plataformas localmente, mas elas precisam de
clusters separados. Use kind para Kubernetes e [OpenShift Local (CRC)](https://crc.dev/docs/getting-started/)
para OpenShift de verdade. Instalar `oc` em um cluster kind não adiciona SCC
nem Routes. O CRC suporta Apple silicon para seu preset OpenShift; seu preset
OKD não. Os [requisitos mínimos atuais](https://crc.dev/docs/installing/) para
OpenShift são quatro núcleos físicos de CPU, 10,5 GB de memória livre e 35 GB
de disco, antes de capacidade extra da aplicação. Não execute os dois clusters
juntos em um notebook restrito.

O smoke do Kubernetes cria cenários de teste descartáveis de pgvector, Valkey, MinIO e
protocolo de modelo; ele não precisa de conta AWS nem chave de modelo pago.
Fixe a versão sob teste com `SMOKE_IMAGE_TAG`, que seleciona ambas as imagens.
`SMOKE_BACKEND_IMAGE` e `SMOKE_FRONTEND_TAG` sobrescrevem sua respectiva imagem
ao testar builds a partir do código-fonte.

```bash
python3 scripts/kubernetes/test_chart.py
SMOKE_IMAGE_TAG=1.80.0 scripts/kubernetes/run-smoke.sh
```

A verificação automatizada do console confirma só a configuração de exibição
OIDC; ela não contata um provedor de identidade. O cenário de teste de modelo testa o
protocolo de execução, não a qualidade real do modelo. O smoke usa
encaminhamento de porta ClusterIP, então não valida TLS público, WebSockets
por um roteador, imposição de CNI nem Argo CD.

Para OpenShift Local, instale o CRC da Red Hat, obtenha seu próprio pull
secret, depois prepare e inicie o preset OpenShift no host:

```bash
crc config set preset openshift
crc setup
crc start --cpus 6 --memory 13312 --disk-size 45 \
  --pull-secret-file /path/to/pull-secret
```

`crc setup` configura rede/virtualização do host e pode exigir acesso de
administrador. Siga as instruções de login do CRC com um kubeconfig separado.
Verifique o cluster selecionado antes de mudá-lo. Prepare serviços de dados
externos acessíveis, Secrets e a conta de serviço como acima, depois instale
com o perfil OpenShift. Não aplique os cenários de teste de dependência do kind ao
OpenShift como substituto para testar dependências compatíveis com restrito.
Pare o cluster local com `crc stop` quando terminar.

Registre os digests de imagem, revisão do chart, versões do cluster e do Argo
CD, SCC admitido, comandos, resultados e logs de falha mascarados. Antes de
afirmar que este caminho de implantação funciona, confira:

- A migração completa antes de as cargas de trabalho mudarem; uma migração
  intencionalmente falha impede uma implantação. Uma atualização e reversão
  compatíveis preservam os dados.
- API, worker e console permanecem prontos sob a política restrita pretendida;
  navegação do frontend e uploads do backend não produzem erros de sistema de
  arquivos somente leitura.
- Inicialização, login, uma resposta de agente, upload, ingestão e um trabalho
  durável funcionam.
- Ambos os endereços HTTPS públicos, WebSockets, limites de upload,
  encaminhamento e isolamento de rede funcionam pelo ingress ou Routes reais.
- O OIDC completa contra o provedor de identidade escolhido com as claims e
  restrições de registro exigidas; arquivos da sandbox sobrevivem a turnos e a
  limpeza tem sucesso.
- Se usar Argo CD, repita instalação, migração falha, atualização e reversão
  por sincronizações completas, em vez de tratar uma execução do Helm como
  validação GitOps.

Uma passagem local no OpenShift é evidência para aquela versão e configuração.
Identidade Azure, rede Azure, drivers de armazenamento e a configuração Argo
CD do usuário ainda precisam de validação naquele ambiente. Reporte linhas
incompletas como não testadas, não aprovadas.

### Validação local medida no OpenShift { #measured-local-openshift-validation }

A execução base passou em inicialização, login, execução determinística de
agente, upload S3, ingestão pelo worker via pgvector e um trabalho durável em
segundo plano. O Helm recusou uma migração falha sem mudar specs de Deployment;
atualização e rollback compatível de mesmo schema passaram. Routes HTTPS
verificadas passaram em login BFF do console, cookies Secure/HttpOnly,
renderização de página no servidor e upgrade/ping WSS autenticado. Um namespace
não confiável não conseguiu conectar diretamente a nenhum dos serviços
protegidos. Isso não mede cadeias de encaminhamento de cliente real nem
tamanhos máximos de upload.

O Keycloak 26.8.2 completou descoberta, PKCE, validação de token assinado,
troca de código de console de uso único, acesso à organização e revogação de
logout/refresh pelas Routes TLS. E-mail não verificado, domínio não permitido e
registro só por convite foram recusados. Isso é evidência de OIDC genérico, não
uma validação Microsoft Entra ou Azure. Verificações de página renderizada no
servidor não substituem navegação interativa por toda tela.

A execução base precisou de **6 CPUs, 13 GiB de memória de VM e um disco
virtual de 45 GB**. O mínimo de 10,5 GB do CRC deixou pods de migração não
agendáveis com esses cenários de teste. Integrações avançadas foram executadas em etapas: o
SDK da sandbox pede 2 GiB por workspace. Planeje capacidade extra e folga para
atualização contínua; 13 GiB é evidência para este cenário de teste base, não uma
recomendação de dimensionamento de produção.

Depois que o CRC iniciar, use Python com PyYAML, `oc`, `helm` e kubeconfig
separado:

```bash
export KUBECONFIG="$HOME/.crc/machines/crc/kubeconfig"
scripts/kubernetes/run-openshift-smoke.sh
python3 scripts/kubernetes/local_integrations.py --kubeconfig "$KUBECONFIG" routes
python3 scripts/kubernetes/local_integrations.py --kubeconfig "$KUBECONFIG" oidc
```

O executor base recusa namespaces de validação existentes; o auxiliar de
integração exige seus rótulos de propriedade e recusa uma API que não seja CRC.
Ele mantém namespaces descartáveis e artefatos temporários privados para
inspeção. `sandbox_probe.py` exige uma stack de provedor preparada
independentemente, combinando com a configuração acima; ela não é instalada
pelo executor base. Após a inspeção, remova só os namespaces e recursos de
provedor que você criou, exclua o diretório temporário de certificados
reportado, depois pare o CRC. Mantenha seu pull secret privado.

## Reproduza o teste { #reproduce-the-test }

Instale Docker, kubectl 1.37.0, kind 0.33.0, Helm 4.3.1 e Python com PyYAML. Da
raiz do repositório, execute `python3 scripts/kubernetes/test_chart.py`, depois
`scripts/kubernetes/run-smoke.sh`. Este último cria e exclui seu próprio
cluster kind, usa um kubeconfig separado, e se recusa a substituir um cluster
existente. Ele nunca usa seu contexto Kubernetes atual. Ele precisa das portas
18000/13000 livres.

Antes da primeira versão da aplicação contendo esta mudança, compile o backend
a partir do código-fonte e defina `SMOKE_BACKEND_IMAGE=agenticos-smoke-backend:ci` e
`SMOKE_FRONTEND_TAG=1.62.8`, como o workflow do Kubernetes faz. O script também
testa uma migração falha, atualização bem-sucedida, rollback de mesmo schema e
uma implantação com UID arbitrário. Seus bancos de dados do cenário de teste e bucket S3
são serviços de teste descartáveis de nó único, não manifestos de banco de
dados de produção. O CI registra versões de ferramentas e IDs de imagem no log
da execução. `SMOKE_KEEP_CLUSTER=true` retém um cluster de teste falho para
inspeção; remova-o explicitamente depois com `kind delete cluster --name
agenticos-smoke`.
