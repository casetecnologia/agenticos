# pt-br/ — overlays traduzidos do build só-pt

Arquivos com texto visível que não são páginas `docs/**/*.pt.md`, aplicados
por cima dos estáticos do upstream por `scripts/pt/preparar_site_pt.py`:

- `arcade/` — páginas/JS do arcade traduzidos (sobre `docs/arcade/`)
- `assets/` — assets com texto traduzido (sobre `docs/assets/`)
- `examples/` — exemplos traduzidos (sobre `docs/examples/`)
- `gerado/` — conteúdo gerado traduzido das páginas de referência
  (`reference__*.gerado.pt.md`), injetado por `scripts/pt/hook_pt.py`

Só existe na branch de publicação do fork não oficial. Não levar para
branches de PR ao upstream (lá a tradução vai na forma canônica do projeto).
