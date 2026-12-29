---
source_sha: "cf4618753e99"
title: "Execute sandboxes em sua própria máquina"
description: "Mova a execução de código dos agentes para um host sandboxd separado, atrás de TLS e de uma lista de permissões de IPs, e registre-o como uma conexão docker ao lado da local."
---

# Execute sandboxes em sua própria máquina { #run-sandboxes-on-their-own-machine }

Os comandos dos agentes são executados em contêineres que o `sandboxd` inicia. Por padrão, ele é executado no
mesmo host que a API, e cada sessão pode usar até 2 GB de memória enquanto
compila. Um host que também executa o banco de dados, a API e outras aplicações só
consegue manter algumas sessões de cada vez.

Você pode mover esse trabalho para uma máquina própria. A API e o banco de dados ficam onde
estão, e a nova máquina só executa código. Você também pode manter a sandbox local:
cada agente escolhe sua conexão.

## O que você precisa { #what-you-need }

- Uma máquina Linux com Docker e Docker Compose. Para vários projetos compilando
  ao mesmo tempo, 4 núcleos e 8 GB de memória é um começo razoável.
- Um nome DNS apontando para ela, por exemplo `sandbox.example.com`.
- Portas 80 e 443 abertas para a internet, para que o certificado possa ser emitido.
- A URL pública da API da implantação, acessível a partir dessa máquina.
- Os endereços públicos a partir dos quais a API e os workers da implantação se conectam. Somente
  esses podem ter acesso à sandbox.

## Configure a máquina { #set-up-the-machine }

1. Copie `docker-compose.sandbox-host.yml`, `sandbox-host.env.example` e os
   diretórios `docker/browser-egress/` e `docker/sandbox-host/` da
   versão que a implantação executa para a máquina.
2. Crie o diretório do workspace (espaço de trabalho):

    ```bash
    sudo mkdir -p /var/lib/agenticos/sandbox-workspaces
    ```

3. Copie `sandbox-host.env.example` para `.env` e preencha-o:
    - `SANDBOX_DOMAIN`: o nome DNS da máquina.
    - `API_URL`: a URL pública da API da implantação, sem barra no final.
    - `SANDBOX_ALLOWED_IPS`: os endereços da lista acima, separados por
      espaços. IPs e faixas CIDR funcionam.
    - `SANDBOXD_TOKEN`: um novo valor de `openssl rand -hex 32`. Não reutilize
      o token de outra sandbox.
    - `DOCKER_GID`: a saída de `stat -c %g /var/run/docker.sock`.
    - `SANDBOX_MAX_SESSIONS`: o máximo de sessões em execução em todo o host,
      compartilhado por todas as organizações. Permita até 2 GiB cada, depois de deixar espaço
      para o host e seus serviços. O padrão é três.
4. Mantenha as sessões longe do serviço de metadados da nuvem. Em uma VM na nuvem, uma
   sessão pode, de outra forma, pedir a `169.254.169.254` as credenciais da própria VM.
   Para o Docker usando iptables, descarte esse tráfego antes que o Docker o encaminhe:

    ```bash
    sudo iptables -I DOCKER-USER -d 169.254.0.0/16 -j DROP
    ```

    A regra se perde na reinicialização. Persista-a com a ferramenta da sua distribuição, por
    exemplo `iptables-persistent` no Debian e no Ubuntu. Na AWS, exija também
    IMDSv2 com limite de saltos de 1.

    O Docker usando nftables não tem cadeia `DOCKER-USER`. Siga
    [o guia de firewall nftables do Docker](https://docs.docker.com/engine/network/firewall-nftables/)
    para bloquear o mesmo destino em uma cadeia de encaminhamento do host. Desative o
    endpoint de metadados se a VM não precisar dele. Verifique o bloqueio a partir de uma
    sandbox com rede habilitada antes de executar agentes.
5. Inicie:

    ```bash
    docker compose -f docker-compose.sandbox-host.yml up -d
    ```

    A primeira inicialização compila os runtimes, o que pode levar vários minutos.

O `sandboxd` não publica nenhuma porta própria. Somente o Caddy escuta, na 80 e na 443. Ele
obtém o certificado para `SANDBOX_DOMAIN` e recusa todo endereço fora de
`SANDBOX_ALLOWED_IPS` com 403.

!!! warning
    O token executa comandos nesta máquina. Mantenha-o no cofre (vault) da implantação
    e no arquivo `.env` da máquina, e em nenhum outro lugar.

## Registre a conexão { #register-the-connection }

1. No console, abra **Conexões → Sandboxes** e adicione uma conexão.
2. Escolha `docker`, insira `https://` seguido de `SANDBOX_DOMAIN` e armazene
   `SANDBOXD_TOKEN` como sua credencial.
3. O formulário verifica o host antes de salvar. Ele relata um host que não
   responde ou um token recusado, e oferece os runtimes que o host permite em
   **Runtime padrão**.

## Escolha onde cada agente é executado { #choose-where-each-agent-runs }

A sandbox local e a nova máquina podem ser executadas lado a lado:

- **Um agente na nova máquina:** na capacidade Sandbox do agente, selecione a
  nova conexão em **Conexão da sandbox** e depois publique.
- **Todo agente sem uma escolha:** torne a nova conexão o padrão da organização.
  Agentes que referenciam uma conexão a mantêm.
- **Mantenha ambas:** deixe a conexão local como padrão e mova apenas os
  agentes que compilam projetos grandes.

O workspace existente de uma conversa fica no host onde foi aberto. Inicie uma
nova conversa para usar o outro host. Os arquivos antigos permanecem onde estavam.

## Arquivos de projeto ao vivo { #live-project-files }

`docker-compose.sandbox-host.yml` habilita arquivos de projeto ao vivo. A máquina acessa
a API da implantação em `API_URL`, da mesma forma que qualquer cliente. Um chat de projeto nesta
conexão tem seu projeto em `$PROJECT_DIR`.

## Atualize junto com a implantação { #upgrade-with-the-deployment }

O cliente na API e o `sandboxd` são atualizados juntos. Quando a implantação
for atualizada, copie os mesmos arquivos da nova versão para a máquina novamente e
inicie:

```bash
docker compose -f docker-compose.sandbox-host.yml up -d
```

Um host deixado nos arquivos antigos mantém o `sandboxd` e os runtimes antigos. A
verificação de conexão então relata endpoints ausentes, ou suas sessões falham. Veja
[O serviço e o backend são atualizados juntos](../sandbox.md#the-service-and-the-backend-move-together).

Atualize esta máquina antes da implantação; ao reverter, faça o caminho inverso,
começando pela implantação. Um cliente mais novo que o serviço pode chamar rotas que o
serviço ainda não tem, por isso a atualização começa pelo serviço. O atualizador do host não tem acesso a esta
máquina; ele atualiza apenas o próprio host da implantação. Alternar entre o `sandboxd`
0.3.0 e 0.4.0 mantém workspaces retidos e perfis do Browser em ambas as
direções, de modo que qualquer ordem deixa os arquivos no lugar.

## Veja também { #see-also }

- [A sandbox](../sandbox.md) explica sessões, runtimes e isolamento.
- [Configuração](../configuration.md#running-the-service-on-another-host) lista
  o que um host remoto precisa.
- [Escalabilidade](../scaling.md) cobre os outros serviços que podem ser movidos.
