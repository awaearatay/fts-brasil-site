# fts-brasil-site
Cópia estática otimizada do site FTS Brasil — HTML, CSS e JavaScript.

## Scripts de manutenção (rodar na raiz do repositório)
- `python scripts/gerar_busca.py` — recria o índice da lupa de busca (`site/busca/fts-busca-dados.js`) a partir dos catálogos e liga a busca em todas as páginas. Rodar sempre que um catálogo ganhar ou perder produtos.
- `python scripts/aplicar_ajustes_topo_rodape.py` — CSS do menu/topo/celular e correções do rodapé (sem YouTube e LinkedIn, tudo centralizado).
- `python scripts/criar_paginas_bairros.py` — recria as páginas de bairro (`site/areas-atendidas/`) e as linhas delas no sitemap. Os textos ficam em `scripts/bairros_dados.py`.
