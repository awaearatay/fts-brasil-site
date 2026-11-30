"""Aplica nas páginas da cópia estática os ajustes feitos no WordPress em 30/11/2026:
- menu: clicar na palavra "Produtos" / "Produtos para Aviação" abre o submenu (celular) ou não navega (PC)
- topo da Home e da A Empresa no celular: logo + nome centralizados e divisória branca entre os 4 cards
- Home no celular: título "Produto em destaque" logo acima do vídeo e grade de marcas que nunca passa da tela (Safari/iPhone)
- Home no celular: seção "Por que comprar conosco?" com espaçamento igual e itens centralizados
- A Empresa no celular: margem lateral de 20px no texto institucional
- rodapé: sem ícones de YouTube e LinkedIn; "FTS Brasil Ltda" centralizado; ícones sociais juntos e centralizados;
  listas "Mapa do site" e "Nossas linhas" centralizadas
Idempotente: o CSS fica entre marcadores e é substituído a cada execução. Uso: python scripts/aplicar_ajustes_topo_rodape.py"""
import os, re
from pathlib import Path

root = Path('site')
INI = '/* >>> FTS ajustes 2026-11-30 (scripts/aplicar_ajustes_topo_rodape.py) */'
FIM = '/* <<< FTS ajustes 2026-11-30 */'

CSS = r'''
/* FTS — Menu PC: clicar na palavra do item com submenu nao navega; o submenu continua abrindo ao lado */
.ast-desktop .main-header-menu .menu-item-has-children > a.menu-link{ pointer-events:none; cursor:default; }

/* FTS — Menu mobile: clicar na palavra do item com submenu abre o submenu (igual a seta) */
.ast-header-break-point .main-header-menu .menu-item-has-children > .ast-menu-toggle{ left:0 !important; right:0 !important; top:0 !important; bottom:auto !important; width:100% !important; height:53px !important; display:flex !important; align-items:center; justify-content:flex-end; padding-right:25px !important; z-index:2; }

/* ===== FTS — Pagina A Empresa (About) mobile: margem lateral de 20px no texto institucional ===== */
@media (max-width: 767px) {
  .wp-block-uagb-container.uagb-block-cac47991 { padding-left:20px !important; padding-right:20px !important; box-sizing:border-box !important; }
}

/* FTS — Topo mobile: logo e nome centralizados + divisoria branca entre os 4 cards */
@media (max-width: 767px) {
  .wp-block-uagb-container.uagb-block-e87db645,
  .wp-block-uagb-container.uagb-block-17897685,
  .wp-block-uagb-container.uagb-block-488e4856 { border-top: 2px solid #fff !important; }

  .uagb-block-0ffbc490 .wp-block-uagb-image__figure img,
  .uagb-block-1ade3d02 .wp-block-uagb-image__figure img,
  .uagb-block-d09f4c7f .wp-block-uagb-image__figure img,
  .uagb-block-ef999784 .wp-block-uagb-image__figure img { clip-path: inset(0 0 26% 0); }

  .uagb-block-0ffbc490 .wp-block-uagb-image__figure::after,
  .uagb-block-1ade3d02 .wp-block-uagb-image__figure::after,
  .uagb-block-d09f4c7f .wp-block-uagb-image__figure::after,
  .uagb-block-ef999784 .wp-block-uagb-image__figure::after { content:""; position:absolute; left:49.6%; transform:translateX(-50%); background-repeat:no-repeat; pointer-events:none; }

  .uagb-block-0ffbc490 .wp-block-uagb-image__figure::after { background-image:url(__R__wp-content/uploads/2026/06/DISTRIBUIDORAS.png); top:76%; width:57.6%; height:13%; background-size:173.611% 769.231%; background-position:10.3774% 87.3563%; }
  .uagb-block-1ade3d02 .wp-block-uagb-image__figure::after { background-image:url(__R__wp-content/uploads/2026/06/DISTRIBUIDORAS-2.png); top:74%; width:41.2%; height:15%; background-size:242.718% 666.667%; background-position:7.483% 87.0588%; }
  .uagb-block-d09f4c7f .wp-block-uagb-image__figure::after { background-image:url(__R__wp-content/uploads/2026/06/DISTRIBUIDORAS-3.png); top:74%; width:30.4%; height:19%; background-size:328.947% 526.316%; background-position:5.7471% 91.358%; }
  .uagb-block-ef999784 .wp-block-uagb-image__figure::after { background-image:url(__R__wp-content/uploads/2026/06/DISTRIBUIDORAS-4.png); top:76%; width:63.2%; height:13%; background-size:158.228% 769.231%; background-position:11.9565% 87.3563%; }
}

/* FTS — Home mobile: o titulo "Produto em destaque" fica logo acima do video; no PC continua como estava */
.fts-destaque-mobile{ display:none; }
@media (max-width:781px){
  .wp-block-uagb-advanced-heading.uagb-block-9666664e{ display:none !important; }
  .entry-content p.fts-destaque-mobile, .fts-destaque-mobile{ display:block; margin:24px 0 8px !important; padding:0; font-family:Arial,Helvetica,sans-serif; font-size:20px; font-weight:700; line-height:1.3; color:#000; text-align:center; }
  .fts-destaque-mobile + figure.wp-block-embed{ margin-top:0 !important; }
}

/* FTS — Marcas parceiras (celular): colunas nunca passam da tela, inclusive no Safari/iPhone */
@media (max-width:800px){
  .fts-marcas-section .fts-marcas-container .fts-marcas-grid{ grid-template-columns:repeat(3,minmax(0,1fr)); }
  .fts-marcas-section .fts-marcas-container .fts-marcas-grid .fts-marca-card{ min-width:0; max-width:100%; overflow:hidden; box-sizing:border-box; }
  .fts-marcas-section .fts-marcas-container .fts-marcas-grid .fts-marca-card img,
  .fts-marcas-section .fts-marcas-container .fts-marcas-grid .fts-marca-card svg{ min-width:0; max-width:100%; }
}
@media (max-width:560px){
  .fts-marcas-section .fts-marcas-container .fts-marcas-grid{ grid-template-columns:repeat(2,minmax(0,1fr)); }
}

__PORQUE__
'''

RODAPE_CSS = '''
  /* FTS rodape — "FTS Brasil Ltda" centralizado no mobile */
  @media (max-width: 768px) {
    .filmach-copy-coluna { margin-left: auto !important; margin-right: auto !important; }
  }

  /* FTS rodape — icones das redes sociais juntos e centralizados no PC (igual ao mobile) */
  @media (min-width: 769px) {
    .filmach-midias { max-width: 185px; margin: 0 auto; justify-content: center; gap: 8px; }
  }

  /* FTS rodape — centraliza as listas "Mapa do site" e "Nossas linhas" removendo o recuo de 20px (PC e mobile) */
  .filmach-mapa-site ul, .filmach-linhas ul { padding-left: 0 !important; margin-left: 0 !important; }
'''
RODAPE_MARCA = '/* FTS rodape — "FTS Brasil Ltda" centralizado no mobile */'

porque = Path('scripts/css/porque-comprar-mobile.css').read_text(encoding='utf-8').strip()
anchor_social = re.compile(r'[ \t]*<a href="#" aria-label="(?:YouTube|LinkedIn) FTS Brasil">\s*<img[^>]*>\s*</a>[ \t]*\n?', re.I)
style_custom = re.compile(r'(<style id="wp-custom-css">)(.*?)(</style>)', re.S)
bloco_css = re.compile(re.escape(INI) + r'.*?' + re.escape(FIM) + r'\n?', re.S)

alteradas = 0
for p in root.rglob('*.html'):
    if p.relative_to(root).parts[0] in ('wp-content', 'wp-includes', 'busca'):
        continue
    old = t = p.read_text(encoding='utf-8')
    base = os.path.relpath(root, p.parent).replace(os.sep, '/')
    base = './' if base == '.' else base + '/'

    # 1) CSS adicional (no início, como no WordPress)
    m = style_custom.search(t)
    if m:
        miolo = bloco_css.sub('', m.group(2)).lstrip('\n')
        novo = INI + CSS.replace('__R__', base).replace('__PORQUE__', porque) + FIM + '\n\n'
        t = t[:m.start()] + m.group(1) + '\n' + novo + miolo + m.group(3) + t[m.end():]

    # 1b) Home: titulo "Produto em destaque" extra (so celular) logo acima do video
    if 'fts-destaque-mobile">' not in t:
        t = re.sub(r'(<div class="wp-block-column[^"]*">\s*)(<figure class="wp-block-embed)',
                   r'\1<p class="fts-destaque-mobile">PRODUTO EM DESTAQUE<br>CLIQUE AQUI E ASSISTA O VÍDEO</p>\2', t, count=1)

    # 2) Rodapé
    if 'filmach-copy-coluna' in t:
        t = anchor_social.sub('', t)
        t = t.replace('left: -35px; /* Puxa o bloco inteiro para a esquerda, quase esbarrando na margem */',
                      'left: 0; /* centralizado na coluna */')
        if RODAPE_MARCA not in t:
            i = t.find('.filmach-copy-coluna')
            fim = t.find('</style>', i)
            t = t[:fim].rstrip() + '\n' + RODAPE_CSS + '\n' + t[fim:]

    if t != old:
        p.write_text(t, encoding='utf-8')
        alteradas += 1
print('Páginas ajustadas:', alteradas)
