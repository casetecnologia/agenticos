"""Hook do build só-pt (mkdocs.pt.yml) do fork não oficial.

- Injeta o CHANGELOG.pt.md na página de notas de versão (mesmo papel do
  scripts/mkdocs_hooks.py upstream, sobre a tradução).
- Substitui as diretivas `::: ...` das páginas de referência pelo conteúdo
  gerado traduzido em pt-br/gerado/ (staged em _pt_src/gerado/).
- Publica na raiz do site: llms.txt (traduzido), LICENSE, NOTICE e
  THIRD_PARTY_NOTICES.md (atribuição Apache-2.0) e robots.txt com
  Disallow total (complemento do meta noindex de overrides/main.html;
  em Pages de projeto o robots.txt fica sob /agenticos/, então quem
  manda para os buscadores é o meta — o arquivo é cinto e suspensório).
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "_pt_src"
GENERATED = {
    "reference/spec.md": "reference__spec.gerado.pt.md",
    "reference/permissions.md": "reference__permissions.gerado.pt.md",
    "reference/workflow-nodes.md": "reference__workflow-nodes.gerado.pt.md",
}


def _changelog():
    text = (STAGE / "CHANGELOG.pt.md").read_text(encoding="utf-8")
    text = re.sub(r"^<!-- source_sha: [0-9a-f]+ -->\n", "", text)
    text = re.sub(r"\A#\s.*?\n", "", text, count=1, flags=re.DOTALL)
    text = re.sub(r"\]\(docs/(?=[\w./#-]+\))", "](", text)
    return text


def _generated(page_file):
    name = GENERATED.get(page_file)
    if not name:
        return {}
    path = STAGE / "gerado" / name
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    chunks = {}
    for m in re.finditer(r"<!-- diretiva: ([\w.]+) -->\n(.*?)(?=\n<!-- diretiva: |\Z)", text, re.S):
        chunks[m.group(1)] = m.group(2).strip()
    return chunks


def on_page_markdown(markdown, *, page, config, files):
    src = page.file.src_path
    if src == "release-notes.md":
        markdown = markdown.replace("<!-- changelog -->", _changelog())
    chunks = _generated(src)
    if chunks:
        def repl(m):
            return chunks.get(m.group(1), m.group(0))
        markdown = re.sub(r"^:::\s+([\w.]+)\s*$(?:\n[ \t]+.*$)*", repl, markdown, flags=re.M)
    return markdown


def on_post_build(*, config):
    site = Path(config.site_dir)
    llms = STAGE / "llms.txt"
    if llms.exists():
        shutil.copyfile(llms, site / "llms.txt")
    for nome in ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md"):
        origem = ROOT / nome
        if origem.exists():
            shutil.copyfile(origem, site / nome)
    # HTML estáticos (arcade, demos em assets/) não passam pelo template:
    # injeta o mesmo meta noindex na saída, sem tocar nos fontes.
    for html in site.rglob("*.html"):
        texto = html.read_text(encoding="utf-8", errors="ignore")
        if 'name="robots"' in texto:
            continue
        novo, n = re.subn(
            r"(<head[^>]*>)",
            r'\1\n<meta name="robots" content="noindex, nofollow">',
            texto, count=1, flags=re.I,
        )
        if n:
            html.write_text(novo, encoding="utf-8")
    (site / "robots.txt").write_text(
        "# Tradução pt-BR não oficial (fork CASE Tecnologia) — não indexar.\n"
        "# Site oficial: https://vstorm-co.github.io/agenticos/\n"
        "User-agent: *\nDisallow: /\n",
        encoding="utf-8",
    )
