#!/usr/bin/env python3
"""Monta `_pt_src/` para o build só-pt do fork não oficial.

O fork guarda a tradução na forma canônica do projeto (`docs/**/*.pt.md`,
ao lado do inglês), mas o site publicado na raiz do Pages é só português,
com a mesma experiência/URLs do site oficial. Este script (só stdlib)
prepara a árvore de staging que o `mkdocs.pt.yml` consome:

- `docs/**/*.pt.md`            -> `_pt_src/docs/**/*.md`
- `docs/assets|arcade|examples` (upstream) -> `_pt_src/docs/...`
  com overlay traduzido de `pt-br/assets|arcade|examples` por cima
- `CHANGELOG.pt.md`            -> `_pt_src/CHANGELOG.pt.md` (hook injeta
  nas notas de versão)
- `llms.pt.txt`                -> `_pt_src/llms.txt` (hook publica na raiz)
- `pt-br/gerado/*.md`          -> `_pt_src/gerado/` (conteúdo gerado
  traduzido das páginas de referência, injetado pelo hook)

`_pt_src/` e `_pt_site/` são gerados: ficam no .gitignore, nunca commitar.
Uso:  python3 scripts/pt/preparar_site_pt.py   (da raiz do repositório)
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "_pt_src"
DOCS_OUT = STAGE / "docs"


def copiar_arvore(origem: Path, destino: Path) -> int:
    if not origem.exists():
        return 0
    n = 0
    for f in origem.rglob("*"):
        if f.is_file():
            alvo = destino / f.relative_to(origem)
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, alvo)
            n += 1
    return n


def main() -> int:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    DOCS_OUT.mkdir(parents=True)

    # Páginas traduzidas: .pt.md -> .md (URLs iguais às do site oficial)
    paginas = sorted((ROOT / "docs").rglob("*.pt.md"))
    if not paginas:
        print("ERRO: nenhum docs/**/*.pt.md encontrado", file=sys.stderr)
        return 1
    for pt in paginas:
        rel = pt.relative_to(ROOT / "docs")
        alvo = DOCS_OUT / str(rel).replace(".pt.md", ".md")
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pt, alvo)
    if not (DOCS_OUT / "index.md").exists():
        print("ERRO: docs/index.pt.md ausente", file=sys.stderr)
        return 1

    # Estáticos do upstream + overlay traduzido (arcade/assets/examples)
    estaticos = 0
    for nome in ("assets", "arcade", "examples"):
        estaticos += copiar_arvore(ROOT / "docs" / nome, DOCS_OUT / nome)
        estaticos += copiar_arvore(ROOT / "pt-br" / nome, DOCS_OUT / nome)

    # Changelog e llms traduzidos, ao lado do staging (hook consome)
    for origem, destino in (
        (ROOT / "CHANGELOG.pt.md", STAGE / "CHANGELOG.pt.md"),
        (ROOT / "llms.pt.txt", STAGE / "llms.txt"),
    ):
        if not origem.exists():
            print(f"ERRO: {origem.name} ausente na raiz", file=sys.stderr)
            return 1
        shutil.copyfile(origem, destino)

    gerados = copiar_arvore(ROOT / "pt-br" / "gerado", STAGE / "gerado")

    print(
        f"_pt_src pronto: {len(paginas)} páginas pt, "
        f"{estaticos} arquivos estáticos/overlay, {gerados} gerados"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
