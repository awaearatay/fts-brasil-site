"""Catálogos (18/12/2026). Idempotente. Uso: python scripts/ajustes_catalogos_dez26.py
- Em todas as telas de catálogo: remove as caixas de logo vazias do topo e centraliza as que sobram
- Sensores e Meio Ambiente: títulos "Sensores" e "Meio Ambiente"
- Produtos para Aviação (20 categorias): remove o título repetido sobre fundo branco e padroniza o título do topo azul
  (linha grande "Produtos para Aviação" + subtítulo com o nome da categoria, igual a Amostragem e Qualidade do Combustível)"""
import re
from pathlib import Path

root = Path('site')
AV = root / 'catalogo-pecas-aviacao'

SUBTITULOS = {
    'amostragem-qualidade-combustivel': 'Amostragem e Qualidade do Combustível',
    'abracadeiras': 'Abraçadeiras e Juntas de Expansão',
    'manometros': 'Manômetros',
    'filtros-acessorios': 'Filtros e Acessórios',
    'engates-rapidos-adaptadores': 'Engates Rápidos e Adaptadores',
    'bicos-abastecimento': 'Bicos de Abastecimento',
    'bombas-transferencia': 'Bombas de Transferência',
    'aterramento': 'Aterramento',
    'instrumentos-ferramentas-epi': 'Instrumentos, Ferramentas e EPIs',
    'junta-giratoria': 'Juntas Giratórias',
    'mangueiras': 'Mangueiras',
    'medidores': 'Medidores',
    'sistema-deadman': 'Sistema Deadman',
    'sistema-eletrico': 'Sistema Elétrico',
    'sistema-pneumatico': 'Sistema Pneumático',
    'sistema-hidraulico': 'Sistema Hidráulico',
    'tanques': 'Tanques',
    'escadas': 'Escadas',
    'tintas': 'Tintas',
    'servidor-hidrante': 'Servidor de Hidrante',
}

# CSS do subtítulo = o mesmo já aprovado na página Amostragem
ref = (AV / 'amostragem-qualidade-combustivel/index.html').read_text(encoding='utf-8')
a = ref.index('/* ===== AJUSTE: subtitulo do hero + CTA sem corte ===== */')
SUB_CSS = ref[a:ref.index('</style>', a)].strip()

MARC_INI = '/* >>> FTS dez26 topo do catalogo */'
CSS_TOPO = MARC_INI + '''
/* caixas de logo vazias foram removidas: as que sobram ficam centralizadas, com a largura de 1/4 */
.fts-topo-catalogo__logos{ display:flex !important; flex-wrap:wrap; justify-content:center; }
.fts-topo-catalogo__logos .fts-logo-box{ flex:0 0 calc((100% - 36px) / 4) !important; max-width:calc((100% - 36px) / 4); }
@media(max-width:699px){ .fts-topo-catalogo__logos .fts-logo-box{ flex:0 0 calc((100% - 10px) / 2) !important; max-width:calc((100% - 10px) / 2); } }
'''
STYLE_ID = '<style id="fts-dez26-topo">'

vazias = re.compile(r'<div class="fts-logo-box"\s*(?:/>|>\s*(?:<span[^>]*>\s*</span>\s*)*</div>)')
logos_vazio = re.compile(r'<div aria-label="[^"]*" class="fts-topo-catalogo__logos">\s*</div>\s*')
entry_header = re.compile(r'\s*<header class="entry-header[^"]*">\s*<h1 class="entry-title"[^>]*>.*?</h1>\s*</header>[^\n]*\n?', re.S)
h1_hero = re.compile(r'<h1 id="fts-titulo-catalogo">.*?</h1>', re.S)

paginas = [p for p in sorted(AV.glob('*/index.html'))] + [root / 'catalogo-valvulas/index.html', root / 'catalogo-sensores/index.html', root / 'meio-ambiente/index.html']
n = 0
for p in paginas:
    slug = p.parent.name
    old = t = p.read_text(encoding='utf-8')

    # 1) caixas de logo vazias
    t = vazias.sub('', t)
    t = logos_vazio.sub('', t)

    # 2) títulos
    css = CSS_TOPO
    if slug == 'catalogo-sensores':
        t = h1_hero.sub('<h1 id="fts-titulo-catalogo">Sensores</h1>', t, count=1)
    elif slug == 'meio-ambiente':
        t = h1_hero.sub('<h1 id="fts-titulo-catalogo">Meio Ambiente</h1>', t, count=1)
    elif p.parent.parent == AV and slug in SUBTITULOS:
        t = entry_header.sub('\n', t, count=1)
        precisa_css = '.fts-topo-catalogo__subtitulo{' not in re.sub(r'\s+', '', t.split(STYLE_ID)[0])
        if 'fts-topo-catalogo__titulo-wrap' not in t:
            t = h1_hero.sub('<div class="fts-topo-catalogo__titulo-wrap">\n<h1 id="fts-titulo-catalogo">Produtos para Aviação</h1>\n'
                            f'<p class="fts-topo-catalogo__subtitulo">{SUBTITULOS[slug]}</p>\n</div>', t, count=1)
        if precisa_css:
            css = CSS_TOPO + '\n' + SUB_CSS + '\n'

    # 3) CSS (um bloco por página, substituído a cada execução)
    t = re.sub(re.escape(STYLE_ID) + r'.*?</style>\s*', '', t, flags=re.S)
    ancora = '<section aria-labelledby="fts-titulo-catalogo"'
    i = t.find(ancora)
    if i >= 0:
        t = t[:i] + STYLE_ID + css + '</style>\n' + t[i:]
    if t != old:
        p.write_text(t, encoding='utf-8'); n += 1
print('páginas ajustadas:', n)

# --- Sensores: caixa branca com texto branco "FTS BRASIL" (aparecia como retângulo vazio) ---
import pathlib as _pl
_p=_pl.Path(__file__).resolve().parent.parent/'site/catalogo-sensores/index.html'
_s=_p.read_text(encoding='utf-8')
_old='<div class="fts-logo-box"><span style="color:#fff;font-weight:700;font-size:15px;letter-spacing:.03em">FTS BRASIL</span></div>'
if _old in _s:
    _p.write_text(_s.replace(_old,''),encoding='utf-8'); print('sensores: caixa vazia removida')
