"""Ajustes da Home e do topo pedidos em 18/12/2026 (versão desktop). Idempotente.
- bandeiras BR/EUA alinhadas (todas as páginas)
- botão "Solicite seu catálogo agora" abre o WhatsApp
- vídeo do YouTube: rel=0 (limita as sugestões ao próprio canal)
- logo Jetfly sem fundo escuro (logo branca recolorida em verde) e logo Air BP colorida
Uso: python scripts/ajustes_home_dez26.py"""
import re
from pathlib import Path

root = Path('site')
INI = '/* >>> FTS ajustes 2026-12-18 topo (scripts/ajustes_home_dez26.py) */'
FIM = '/* <<< FTS ajustes 2026-12-18 topo */'
CSS = '''
/* FTS — Topo: bandeiras BR/EUA com a mesma altura e alinhadas ao centro do cabeçalho */
.site-header-primary-section-right .header-widget-area .widget{ margin-bottom:0 !important; }
.site-header-primary-section-right .header-widget-area img.uag-image-1107,
.site-header-primary-section-right .header-widget-area img.uag-image-1108{ width:62px !important; height:44px !important; max-width:none !important; display:block; object-fit:cover; object-position:center; }
.site-header-primary-section-right .header-widget-area img.uag-image-1107{ object-position:left center; }
'''
bloco = re.compile(re.escape(INI) + r'.*?' + re.escape(FIM) + r'\n?', re.S)
style_custom = re.compile(r'(<style id="wp-custom-css">)(.*?)(</style>)', re.S)

n = 0
for p in root.rglob('*.html'):
    if p.relative_to(root).parts[0] in ('wp-content', 'wp-includes', 'busca'):
        continue
    old = t = p.read_text(encoding='utf-8')
    m = style_custom.search(t)
    if m:
        miolo = bloco.sub('', m.group(2)).lstrip('\n')
        t = t[:m.start()] + m.group(1) + '\n' + INI + CSS + FIM + '\n\n' + miolo + m.group(3) + t[m.end():]
    if t != old:
        p.write_text(t, encoding='utf-8'); n += 1
print('páginas com CSS do topo:', n)

# ---- Home ----
home = root / 'index.html'
t = home.read_text(encoding='utf-8')

# botão do catálogo -> WhatsApp
wa = 'https://wa.me/5521965457929?text=Ol%C3%A1%21%20Gostaria%20de%20solicitar%20o%20cat%C3%A1logo%20de%20produtos%20da%20FTS%20Brasil.'
t = t.replace('<a class="uagb-buttons-repeater wp-block-button__link" aria-label="" href="#" rel="follow noopener" target="_self" role="button"><div class="uagb-button__link">solicite seu Catálogo agora</div></a>',
              f'<a class="uagb-buttons-repeater wp-block-button__link" aria-label="Solicite seu catálogo agora pelo WhatsApp" href="{wa}" rel="noopener" target="_blank" role="button"><div class="uagb-button__link">solicite seu Catálogo agora</div></a>')

# vídeo: sem sugestões de outros canais
t = t.replace('embed/X41fRAz3NMs?feature=oembed"', 'embed/X41fRAz3NMs?feature=oembed&rel=0&modestbranding=1"')

# Air BP colorida (arquivo local) e Jetfly em verde sobre cartão branco
t = t.replace('https://images.seeklogo.com/logo-png/0/1/air-bp-logo-png_seeklogo-5045.png', './wp-content/uploads/2026/12/air-bp-colorido.png')
t = t.replace('<div class="cliente-logo jetfly-logo">', '<div class="cliente-logo">')
t = t.replace('<img decoding="async" src="https://jetfly.com.br/wp-content/uploads/2021/08/jetfly_logo-sem-air-bp-branco.svg" alt="Jetfly Combustíveis"',
              '<img decoding="async" class="jetfly-verde" src="https://jetfly.com.br/wp-content/uploads/2021/08/jetfly_logo-sem-air-bp-branco.svg" alt="Jetfly Combustíveis"')
antigo = '''  /* Fundo escuro porque a logo oficial da Jetfly é branca */
  .cliente-logo.jetfly-logo {
    background: #07112f !important;
    border-color: #07112f !important;
  }'''
novo = '''  /* Jetfly: a logo oficial é branca; recolorida em verde para aparecer no cartão branco */
  .cliente-logo img.jetfly-verde {
    filter: brightness(0) saturate(100%) invert(27%) sepia(63%) saturate(1200%) hue-rotate(112deg) brightness(92%);
  }'''
t = t.replace(antigo, novo)
home.write_text(t, encoding='utf-8')
print('home atualizada')
