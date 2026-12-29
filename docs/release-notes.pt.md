---
source_sha: "53c45109ee05"
---

# Notas de versão { #release-notes }

Toda alteração notável no AgenticOS, mais recente primeiro. Esta página *é*
[`CHANGELOG.md`](https://github.com/vstorm-co/agenticos/blob/main/CHANGELOG.md)
do repositório — lido no momento da compilação em vez de copiado, então o arquivo e a
página não podem divergir.

O formato segue [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) e
versões seguem [Versionamento Semântico](https://semver.org/spec/v2.0.0.html) com
uma exceção: o AgenticOS permanece na versão major 1, então uma alteração que exige ação na implantação é enviada em uma release MINOR. Leia as notas de uma release minor antes de
atualizar.

Duas coisas são versionadas separadamente da lista abaixo.

!!! info "`SPEC_VERSION`"

    O formato de spec do agente. Tanto um agente publicado quanto o YAML exportado de um cliente
    a carregam, então ele só avança por meio de uma migração que mantém a compatibilidade
    com documentos antigos. Veja [a referência de spec](reference/spec.md).

!!! info "A cadeia de migração"

    `backend/alembic/versions/`, consolidada (squash) em um único `0001_baseline`. Ids de revisão
    nomeados abaixo descrevem *quando* algo mudou, não um arquivo que ainda
    existe — alterações de esquema são listadas pelo que elas fazem.

<div class="agenticos-release-notes" markdown>

<!-- changelog -->

</div>
