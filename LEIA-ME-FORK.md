# Fork não oficial — AgenticOS em português brasileiro

> **Este fork não é o projeto oficial.** O AgenticOS é da
> [Vstorm](https://vstorm.co): código-fonte oficial em
> <https://github.com/vstorm-co/agenticos> e documentação oficial em
> <https://vstorm-co.github.io/agenticos/>. Nada aqui implica endosso da
> Vstorm. Em caso de divergência entre esta tradução e o original em
> inglês, **vale o original**.

Este fork, mantido pela **CASE Tecnologia** (Vitória/ES, Brasil), existe
para propor e demonstrar a tradução integral da documentação do AgenticOS
para português brasileiro — 148/148 páginas publicadas mais o changelog
completo — enquanto a proposta é avaliada pelos mantenedores do projeto.

- **Site (só pt-BR, não oficial):** <https://roneyatcase.github.io/agenticos/>
  — mesma estrutura e URLs do site oficial, já em pt-BR na raiz, com
  banner de "tradução não oficial" e `noindex` para não competir com o
  site oficial nos buscadores.
- **Tradução:** `docs/**/*.pt.md` (locale `pt`, conteúdo pt-BR — como o
  console do produto, cujo catálogo `pt` já é brasileiro), `CHANGELOG.pt.md`
  e `llms.pt.txt`. Cada página carrega o `source_sha` da fonte em inglês.
- **Licença:** Apache-2.0, como o original. `LICENSE`, `NOTICE` e
  `THIRD_PARTY_NOTICES.md` do upstream são mantidos sem alteração e
  publicados também no site. Arquivos modificados em relação ao upstream
  são os de tradução listados acima e os exclusivos deste fork abaixo.

## O que é exclusivo deste fork (branch de publicação)

Estes arquivos **não** fazem parte da proposta ao upstream e nunca vão
para branches de PR — lá a tradução segue o processo oficial do projeto
(`docs/howto/translate.md`):

| Arquivo | Papel |
|---|---|
| `mkdocs.pt.yml` | Build só-pt (o `mkdocs.yml` upstream fica intocado) |
| `overrides/main.html` | Banner "não oficial" + meta `noindex` em toda página |
| `scripts/pt/preparar_site_pt.py` | Monta `_pt_src/` a partir dos `.pt.md` |
| `scripts/pt/hook_pt.py` | Changelog, conteúdo gerado, `llms.txt`, `robots.txt` |
| `pt-br/` | Overlays traduzidos (arcade/assets/examples/gerado) |
| `requirements-pt.txt` | Dependências pinadas do build pt |
| `.github/workflows/pages-pt.yml` | Único workflow ligado: build + Pages |
| `LEIA-ME-FORK.md` | Este arquivo |

Todos os demais workflows herdados do upstream ficam **desligados** neste
fork (CI e releases são do projeto oficial e rodam lá).

## Como atualizar

1. **Nunca** usar o botão "Sync fork" às cegas: a `main` daqui é a branch
   de publicação (tradução + arquivos exclusivos acima).
2. A cada release do upstream (cadência de ~4 dias), fazer merge revisado
   de `upstream/main` nesta branch, resolver conflitos e rodar o gate de
   `source_sha` do projeto para listar as páginas cuja fonte mudou.
3. Retraduzir as páginas alteradas (meta proposta: até 10 dias úteis por
   release; correções pontuais em até 5 dias úteis).
4. Build local de conferência antes do push:

   ```bash
   pip install -r requirements-pt.txt
   python scripts/pt/preparar_site_pt.py
   mkdocs build --strict -f mkdocs.pt.yml
   ```

5. Push na `main` dispara o workflow `pages-pt.yml`, que republica o site.

## Se a proposta for aceita

O locale pt-BR passa a viver no repositório oficial (site oficial ganha a
versão em português) e este fork vira apenas espelho/área de trabalho da
manutenção — ou é arquivado, conforme os mantenedores preferirem.
