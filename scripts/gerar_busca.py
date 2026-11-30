"""Gera o índice da busca do topo (lupa) a partir dos catálogos da cópia estática
e liga os arquivos da busca em todas as páginas.

- lê cada página com cards .fts-card (válvulas, sensores, meio ambiente e catalogo-pecas-aviacao/*)
- grava site/busca/fts-busca-dados.js  (títulos, categorias, endereço e data-index de cada produto)
- coloca CSS/JS da busca na área "Header Widget 1" de todas as páginas (idempotente)
Rode de novo sempre que um catálogo ganhar ou perder produtos:  python scripts/gerar_busca.py
Os arquivos site/busca/fts-busca.css e fts-busca.js são fixos (layout e lógica)."""
import json, os, re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

root = Path('site')
SKIP = ('wp-content', 'wp-includes', 'busca')
NOMES = {  # página -> nome do segmento (as demais usam o título H1 da página)
    'catalogo-valvulas': 'Válvulas',
    'catalogo-sensores': 'Sensores',
    'meio-ambiente': 'Meio Ambiente',
}
ORDEM = ['catalogo-valvulas', 'catalogo-sensores', 'meio-ambiente']


VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'param'}


class Catalogo(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cards, self.chips, self.h1 = [], {}, ''
        self._card = None      # dict do card aberto
        self._card_depth = 0
        self._cap = None       # (alvo, lista de texto)
        self._cap_depth = 0
        self._in_h1 = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get('class') or '').split()
        if tag == 'h1' and not self.h1:
            self._in_h1 = True
        if tag in VOID:
            return
        if self._card is not None:
            self._card_depth += 1
        if tag == 'article' and 'fts-card' in cls:
            self._card = {'index': a.get('data-index'), 'cat': a.get('data-category'), 'title': ''}
            self._card_depth = 1
        elif self._card is not None and 'fts-card__title' in cls:
            self._cap, self._cap_depth = ('title', []), 1
            return
        if tag == 'button' and 'fts-chip' in cls and a.get('data-filter') and a['data-filter'] != 'all':
            self._cap, self._cap_depth = (('chip', a['data-filter']), []), 1
            return
        if self._cap is not None:
            self._cap_depth += 1

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == 'h1':
            self._in_h1 = False
        if self._cap is not None:
            self._cap_depth -= 1
            if self._cap_depth == 0:
                alvo, texto = self._cap
                txt = re.sub(r'\s+', ' ', ''.join(texto)).strip()
                if alvo == 'title' and self._card is not None:
                    self._card['title'] = txt
                elif isinstance(alvo, tuple):
                    self.chips[alvo[1]] = txt
                self._cap = None
        if self._card is not None:
            self._card_depth -= 1
            if self._card_depth == 0:
                self.cards.append(self._card)
                self._card = None

    def handle_data(self, data):
        if self._cap is not None:
            self._cap[1].append(data)
        if self._in_h1:
            self.h1 += data


def le(p):
    c = Catalogo()
    c.feed(p.read_text(encoding='utf-8'))
    c.h1 = re.sub(r'\s+', ' ', c.h1).strip()
    return c


paginas = []
for p in sorted(root.rglob('index.html')):
    rel = p.parent.relative_to(root).as_posix()
    if rel == '.' or rel.split('/')[0] in SKIP:
        continue
    c = le(p)
    if c.cards:
        paginas.append((rel, p, c))

def chave(item):
    rel = item[0]
    return (ORDEM.index(rel), '') if rel in ORDEM else (len(ORDEM), item[2].h1.lower())
paginas.sort(key=chave)

segmentos, dados = [], []
for rel, p, c in paginas:
    pagina = NOMES.get(rel) or c.h1 or rel
    rotulo = pagina if rel in NOMES else 'Aviação · ' + pagina
    segmentos.append([rotulo, rel + '/index.html', pagina])
    s = len(segmentos) - 1
    for card in sorted(c.cards, key=lambda x: int(x['index'])):
        titulo = card['title'] or card['index']
        categoria = c.chips.get(card['cat'], card['cat'] or '')
        dados.append([titulo, categoria, s, int(card['index'])])

(root / 'busca').mkdir(exist_ok=True)
saida = root / 'busca' / 'fts-busca-dados.js'
saida.write_text('window.FTS_BUSCA_D=' + json.dumps({'s': segmentos, 'd': dados}, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print('Produtos indexados:', len(dados), 'em', len(segmentos), 'catálogos →', saida)

# liga a busca em todas as páginas (dentro da área "Header Widget 1", logo após o widget das bandeiras)
alvo = re.compile(r'(data-section="sidebar-widgets-header-widget-1"[^>]*>\s*<section id="block-9".*?</section>)(\s*<section id="fts-busca".*?</section>)?', re.S)
tocadas = 0
for p in root.rglob('*.html'):
    if p.relative_to(root).parts[0] in SKIP:
        continue
    t = p.read_text(encoding='utf-8')
    base = os.path.relpath(root / 'busca', p.parent).replace(os.sep, '/') + '/'
    bloco = ('\n\t\t\t\t\t\t<section id="fts-busca" class="widget widget_block">'
             '<link rel="stylesheet" href="' + base + 'fts-busca.css">'
             '<script src="' + base + 'fts-busca-dados.js" defer></script>'
             '<script src="' + base + 'fts-busca.js" defer></script></section>')
    novo, n = alvo.subn(lambda m: m.group(1) + bloco, t, count=1)
    if n and novo != t:
        p.write_text(novo, encoding='utf-8')
        tocadas += 1
print('Páginas com a lupa:', tocadas)
