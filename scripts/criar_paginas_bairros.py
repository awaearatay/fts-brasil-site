"""Cria as páginas "Áreas Atendidas" em site/areas-atendidas/: uma por bairro, igual à página inicial, e a página índice.
Cada página de bairro é a Home (site/index.html) com título, topo e alguns textos próprios, vindos de scripts/bairros_dados.py.
O índice usa a página Serviços como molde e o visual das páginas de setor.
Também põe o link "Áreas Atendidas" no rodapé da Home e de A Empresa, e inclui as páginas no sitemap.
Rodar de novo sempre que a Home mudar. Idempotente. Uso: python scripts/criar_paginas_bairros.py"""
import json, re, shutil
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote
from bairros_dados import BAIRROS, REGIOES

root = Path('site')
BASE = 'https://www.ftsbrasil.com.br/'
PASTA = 'areas-atendidas'
WA = 'https://wa.me/5521965457929?text='
RAIZ = '../../'  # caminho de uma página de bairro até a raiz do site
POR_SLUG = {x['slug']: x for x in BAIRROS}

css_setor = re.search(r"CSS = '''(.*?)'''", Path('scripts/criar_paginas_setores.py').read_text(encoding='utf-8'), re.S).group(1)
CSS = css_setor + '''/* ===== ÁREAS ATENDIDAS (páginas de bairro) ===== */
.fts-setor__card .fts-area__trilha{margin:0 0 14px;font-size:14.5px}
.fts-setor__card .fts-area__trilha a,.fts-area__bairros a{color:#1a56db;text-decoration:underline;text-underline-offset:3px}
.fts-setor__card h2{font-family:'Space Grotesk',system-ui,sans-serif!important;color:var(--navy);font-weight:700;text-transform:none;letter-spacing:normal;margin:34px 0 14px;font-size:clamp(20px,2.4vw,26px);line-height:1.25}
.fts-setor__card ul.fts-area__bairros{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:4px 20px}
.fts-area__bairros li{margin:0;padding:0;font-size:16px;font-weight:500}
.fts-area__bairros a{display:inline-block;padding:6px 0}
.fts-setor__card .fts-area__contato{margin-top:22px;font-size:16px}
'''

CSS_TOPO = '''<style>
.fts-b{background:#fff;padding:22px 0 26px;text-align:center}
.fts-b h1,.fts-b p,.fts-b a{font-family:'Space Grotesk',system-ui,sans-serif!important;text-transform:none}
.fts-b__in{box-sizing:border-box;max-width:1200px;margin:0 auto;padding:0 24px}
.fts-b h1{margin:0 0 8px;font-size:clamp(27px,3.4vw,42px);line-height:1.15;font-weight:700;color:#0b1a4a;letter-spacing:-.01em}
.fts-b h1 span{color:#1a6fc4}
.fts-b p{margin:0 auto;max-width:760px;font-size:17px;line-height:1.5;color:#334155}
.fts-b .fts-b__trilha{margin:0 auto 10px;font-size:14px}
.fts-b__trilha a,.fts-b__viz a{color:#1a56db;text-decoration:underline;text-underline-offset:3px}
</style>
'''


def url(slug=''):
    return f'{BASE}{PASTA}/{slug + "/" if slug else ""}'


def whats(texto, msg):
    return f'<a class="fts-setor__btn" href="{WA}{quote(msg, safe="")}" target="_blank" rel="noopener">{texto}</a>'


def contato(raiz):
    return ('<p class="fts-area__contato">Atendemos empresas e pessoa física. Telefones: <a href="tel:+552130132721">(21) 3013-2721</a> e '
            '<a href="tel:+552121376361">(21) 2137-6361</a>. E-mail: <a href="mailto:comercial@ftsbrasil.com.br">comercial@ftsbrasil.com.br</a>. '
            f'Sede: Avenida Meriti, 38, Vila Kosmos, Rio de Janeiro. <a href="{raiz}contato/index.html">Formulário de contato</a>.</p>')


def moldura(raiz, img, miolo):
    return '\n'.join(['<div class="entry-content clear" itemprop="text">',
        '<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">',
        f'<link rel="stylesheet" href="{raiz}{PASTA}/areas.css">',
        f'<section class="fts-setor" style="background-image:linear-gradient(rgba(11,26,74,.12),rgba(11,26,74,.12)),url({raiz}img/setores/{img}.jpg)">',
        '<div class="fts-setor__card">', *miolo, '</div>', '</section>', '</div>'])


def corpo_indice():
    raiz = '../'
    h = [f'<p class="fts-area__trilha"><a href="{raiz}index.html">Início</a> › Áreas atendidas</p>',
         '<h1>Válvulas, sensores e produtos para combustíveis no Rio de Janeiro</h1>',
         '<p>A <strong>FTS Brasil</strong> atende empresas, condomínios, órgãos públicos e pessoa física em todas as regiões do Rio, na Baixada Fluminense e em Niterói. Escolha o seu bairro ou cidade.</p>',
         whats('Falar com o consultor', 'Olá! Gostaria de uma cotação de produtos da FTS Brasil.')]
    for chave, nome in REGIOES.items():
        da_regiao = [x for x in BAIRROS if x['regiao'] == chave]
        if da_regiao:
            h += [f'<h2>{nome}</h2>', '<ul class="fts-area__bairros">'
                  + ''.join(f'<li><a href="./{x["slug"]}/index.html">{x["nome"]}</a></li>' for x in da_regiao) + '</ul>']
    h += ['<h2>Seu bairro não está na lista?</h2>', '<p>A FTS também atende outras cidades e estados. Informe o endereço e o produto na cotação, e o consultor confirma prazo e frete.</p>', contato(raiz)]
    return moldura(raiz, 'industrias', h)


def schema(slug, nome, titulo):
    itens = [('Início', BASE), ('Áreas atendidas', url())] + ([(nome, url(slug))] if slug else [])
    org = {'@type': 'Organization', '@id': BASE + '#organization', 'name': 'FTS Brasil', 'url': BASE, 'telephone': '+55 21 3013-2721',
           'email': 'comercial@ftsbrasil.com.br', 'address': {'@type': 'PostalAddress', 'streetAddress': 'Avenida Meriti, 38 - Vila Kosmos',
           'addressLocality': 'Rio de Janeiro', 'addressRegion': 'RJ', 'postalCode': '21220-203', 'addressCountry': 'BR'}}
    pag = {'@type': 'WebPage', '@id': url(slug) + '#webpage', 'url': url(slug), 'name': titulo, 'inLanguage': 'pt-BR', 'publisher': {'@id': org['@id']}}
    tri = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(itens, 1)]}
    return json.dumps({'@context': 'https://schema.org', '@graph': [org, pag, tri]}, ensure_ascii=False)


HOJE = date.today().isoformat()


def lista(itens):
    return ', '.join(itens[:-1]) + ' e ' + itens[-1] if len(itens) > 1 else itens[0]


def titulo_bairro(x):
    t = f'{x["foco"]} {x["em"]}'
    if len(t) > 62:  # o Google corta títulos longos, e o bairro fica no fim
        t = f'{x["foco"].split(" para ")[0]} {x["em"]}'
    return t + ' | FTS Brasil' if len(t) <= 52 else t


def descricao(x):
    if x['desc']:
        return x['desc']
    d = f'{x["foco"]} {x["em"]}. ' + re.split(r'(?<=[.!?]) ', x['texto'])[0]
    return d if len(d) <= 160 else f'{x["foco"]} {x["em"]}. Fale com a FTS Brasil e peça sua cotação pelo WhatsApp.'


def sobe(u):  # caminho relativo da Home -> caminho a partir da página de bairro
    return u if not u or re.match(r'(?:[a-z][a-z+.-]*:|/|#)', u, re.I) else RAIZ + u.removeprefix('./')


def troca(t, antigo, novo):
    assert t.count(antigo) == 1, f'trecho da Home mudou: {antigo}'
    return t.replace(antigo, novo)


# Home com os caminhos ajustados e sem o que é só dela
casa = (root / 'index.html').read_text(encoding='utf-8')
casa = re.sub(r'(\s(?:href|src)=")([^"]*)', lambda m: m[1] + sobe(m[2]), casa)
casa = re.sub(r'(\ssrcset=")([^"]*)', lambda m: m[1] + ', '.join(sobe(p.strip()) for p in m[2].split(',')), casa)
casa = re.sub(r'(url\(["\']?)([^)"\']*)', lambda m: m[1] + sobe(m[2]), casa)
casa = casa.replace('"./wp-includes', f'"{RAIZ}wp-includes')  # caminho dentro de JSON
casa = re.sub(r'(<meta property="og:image" content=")\./', lambda m: m[1] + BASE, casa)
casa = re.sub(r'\s*(current-menu-item|current_page_item)(?=[\s"])', '', casa).replace(' aria-current="page"', '')
casa = re.sub(r'<h1 class="screen-reader-text">.*?</h1>\n?', '', casa)
if PASTA not in casa:
    casa = re.sub(r'(<h4>MAPA DO SITE</h4>\s*<ul>)', rf'\1\n        <li><a href="{RAIZ}{PASTA}/index.html">Áreas Atendidas</a></li>', casa)


def pagina_bairro(x):
    nome, em, slug = x['nome'], x['em'], x['slug']
    titulo, d = titulo_bairro(x), escape(descricao(x))
    t = re.sub(r'<title>.*?</title>', f'<title>{titulo}</title>', casa, count=1)
    t = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', lambda m: m[1] + titulo, t)
    t = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m[1] + d, t)
    t = troca(t, f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{url(slug)}">')
    t = troca(t, f'<meta property="og:url" content="{BASE}">', f'<meta property="og:url" content="{url(slug)}">')
    t = re.sub(r'(<meta property="article:(?:published|modified)_time" content=")[^"]*', lambda m: m[1] + HOJE, t)
    t = re.sub(r'(<script type="application/ld\+json" id="surerank-schema">).*?(</script>)', lambda m: m[1] + schema(slug, nome, titulo) + m[2], t, flags=re.S)
    t = troca(t, f'informações sobre  {BASE}"', f'informações sobre produtos {em}."')
    paineis = '<div class="wp-block-uagb-container uagb-block-5f7501b5'
    t = troca(t, paineis, CSS_TOPO + f'<section class="fts-b"><div class="fts-b__in"><p class="fts-b__trilha"><a href="{RAIZ}index.html">Início</a> / '
              f'<a href="../index.html">Áreas atendidas</a> / {nome}</p><h1>{x["foco"]} <span>{em}</span></h1><p>{x["topo"]}</p></div></section>\n' + paineis)
    texto = x['texto'] + f' Atendemos empresas e pessoa física {em}, inclusive perto destes pontos: {lista(x["pontos"])}.'
    viz = [f'<a href="../{s}/index.html">{POR_SLUG[s]["nome"]}</a>' for s in x['viz'] if s in POR_SLUG]
    if viz:
        texto += f'<br><span class="fts-b__viz">Veja também: {lista(viz)}.</span>'
    t = troca(t, 'Produtos de Qualidade com Suporte Técnico Full Time<br>Explore nosso vasto portfólio de produtos que atendem às suas necessidades tecnológicas diárias.', texto)
    t = troca(t, 'Gostaria%20de%20solicitar%20o%20cat%C3%A1logo%20de%20produtos%20da%20FTS%20Brasil.', quote(f'Estou {em} e gostaria de solicitar o catálogo de produtos da FTS Brasil.', safe=''))
    t = troca(t, 'a sua mercadoria chega rapidinho até você.', f'a sua mercadoria chega rapidinho até você {em}.')
    destino = root / PASTA / slug
    destino.mkdir(parents=True, exist_ok=True)
    (destino / 'index.html').write_text(t, encoding='utf-8')


def pagina_indice():
    molde = (root / 'servicos/index.html').read_text(encoding='utf-8')
    titulo = 'Áreas Atendidas no Rio de Janeiro | FTS Brasil'
    d = 'Veja os bairros e cidades do Rio atendidos pela FTS Brasil: válvulas, sensores, produtos para combustíveis, aviação e contenção ambiental. Peça sua cotação.'
    t = molde[:molde.index('<div class="entry-content clear" itemprop="text">')] + corpo_indice() + '\n' + molde[molde.index('</article>'):]
    t = t.replace('Serviços | FTS Brasil', titulo).replace(BASE + 'servicos/', url()).replace('sobre Serviços', 'sobre Áreas Atendidas')
    t = t.replace('page-id-1114', 'page-id-fts-area-indice').replace('post-1114', 'post-fts-area-indice')
    t = re.sub(r'\n?<meta (?:name="description"|property="og:description"|name="twitter:description")[^>]*>', '', t)
    t = t.replace('</title>', f'</title>\n<meta name="description" content="{d}">\n<meta property="og:description" content="{d}">\n<meta name="twitter:description" content="{d}">', 1)
    t = re.sub(r'(<meta property="article:(?:published|modified)_time" content=")[^"]*', lambda m: m[1] + HOJE, t)
    t = re.sub(r'(<script type="application/ld\+json" id="surerank-schema">).*?(</script>)', lambda m: m[1] + schema('', 'Áreas Atendidas', titulo) + m[2], t, flags=re.S)
    t = re.sub(r'\s*(current-menu-item|current_page_item|current-menu-ancestor|current-menu-parent)(?=[\s"])', '', t).replace(' aria-current="page"', '')
    (root / PASTA / 'index.html').write_text(t, encoding='utf-8')


shutil.rmtree(root / PASTA, ignore_errors=True)  # a pasta é toda gerada por este script
(root / PASTA).mkdir()
(root / PASTA / 'areas.css').write_text(CSS, encoding='utf-8')
pagina_indice()
for x in BAIRROS:
    pagina_bairro(x)

# link no "Mapa do site" do rodapé (Home e A Empresa)
for rel, raiz in (('index.html', './'), ('about/index.html', './../')):
    p = root / rel
    t = p.read_text(encoding='utf-8')
    if PASTA not in t:
        t, n = re.subn(r'(<h4>MAPA DO SITE</h4>\s*<ul>)', rf'\1\n        <li><a href="{raiz}{PASTA}/index.html">Áreas Atendidas</a></li>', t)
        assert n == 1, rel
        p.write_text(t, encoding='utf-8')

# sitemap: troca só as linhas de áreas atendidas, sem mexer nas datas das outras páginas
sm = root / 'sitemap.xml'
t = re.sub(rf'  <url><loc>{re.escape(url())}.*?</url>\n', '', sm.read_text(encoding='utf-8'))
novas = ''.join(f'  <url><loc>{url(s)}</loc><lastmod>{HOJE}</lastmod><priority>0.6</priority></url>\n' for s in [''] + sorted(POR_SLUG))
sm.write_text(t.replace('</urlset>', novas + '</urlset>'), encoding='utf-8')
print('páginas criadas:', len(BAIRROS) + 1)
