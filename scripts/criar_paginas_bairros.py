"""Cria as páginas "Áreas Atendidas" em site/areas-atendidas/: uma por bairro e a página índice, todas iguais à página inicial.
Cada uma é a Home (site/index.html) com título, topo e alguns textos próprios. Os dos bairros vêm de scripts/bairros_dados.py.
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
POR_SLUG = {x['slug']: x for x in BAIRROS}

CSS_TOPO = '''<style>
.fts-b{background:#fff;padding:22px 0 26px;text-align:center}
.fts-b h1,.fts-b p,.fts-b a{font-family:'Space Grotesk',system-ui,sans-serif!important;text-transform:none}
.fts-b__in{box-sizing:border-box;max-width:1200px;margin:0 auto;padding:0 24px}
.fts-b h1{margin:0 0 8px;font-size:clamp(27px,3.4vw,42px);line-height:1.15;font-weight:700;color:#0b1a4a;letter-spacing:-.01em}
.fts-b h1 span{color:#1a6fc4}
.fts-b p{margin:0 auto;max-width:760px;font-size:17px;line-height:1.5;color:#334155}
.fts-b .fts-b__trilha{margin:0 auto 10px;font-size:14px}
.fts-b--lista{background:#f1f1f1;padding:44px 0}
.fts-b--lista h2{margin:0 0 6px;font-family:'Space Grotesk',system-ui,sans-serif!important;font-size:22px;line-height:1.3;font-weight:700;color:#0b1a4a;text-transform:none}
.fts-b--lista ul{list-style:none;margin:0 0 26px;padding:0;display:flex;flex-wrap:wrap;justify-content:center;gap:2px 20px}
.fts-b--lista ul a{display:inline-block;padding:6px 0;font-size:16px;font-weight:500}
.fts-b__trilha a,.fts-b__viz a,.fts-b--lista a{color:#1a56db;text-decoration:underline;text-underline-offset:3px}
</style>
'''


def url(slug=''):
    return f'{BASE}{PASTA}/{slug + "/" if slug else ""}'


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


def troca(t, antigo, novo):
    assert t.count(antigo) == 1, f'trecho da Home mudou: {antigo}'
    return t.replace(antigo, novo)


def home_ajustada(raiz):
    """Home com os caminhos a partir de uma subpasta (raiz = '../' ou '../../') e sem o que é só dela."""
    def sobe(u):
        return u if not u or re.match(r'(?:[a-z][a-z+.-]*:|/|#)', u, re.I) else raiz + u.removeprefix('./')
    t = (root / 'index.html').read_text(encoding='utf-8')
    t = re.sub(r'(\s(?:href|src)=")([^"]*)', lambda m: m[1] + sobe(m[2]), t)
    t = re.sub(r'(\ssrcset=")([^"]*)', lambda m: m[1] + ', '.join(sobe(p.strip()) for p in m[2].split(',')), t)
    t = re.sub(r'(url\(["\']?)([^)"\']*)', lambda m: m[1] + sobe(m[2]), t)
    t = t.replace('"./wp-includes', f'"{raiz}wp-includes')  # caminho dentro de JSON
    t = re.sub(r'(<meta property="og:image" content=")\./', lambda m: m[1] + BASE, t)
    t = re.sub(r'\s*(current-menu-item|current_page_item)(?=[\s"])', '', t).replace(' aria-current="page"', '')
    t = re.sub(r'<h1 class="screen-reader-text">.*?</h1>\n?', '', t)
    if PASTA not in t:
        t = re.sub(r'(<h4>MAPA DO SITE</h4>\s*<ul>)', rf'\1\n        <li><a href="{raiz}{PASTA}/index.html">Áreas Atendidas</a></li>', t)
    return t


PAINEIS = '<div class="wp-block-uagb-container uagb-block-5f7501b5'
PRODUTOS = '<div class="wp-block-uagb-container uagb-block-b2f2ef33'


def montar(casa, slug, nome, titulo, desc, zap, trilha, h1, topo):
    """Troca o cabeçalho (title, descrição, canonical, schema) e põe a faixa com o H1 acima dos painéis."""
    d = escape(desc)
    t = re.sub(r'<title>.*?</title>', f'<title>{titulo}</title>', casa, count=1)
    t = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', lambda m: m[1] + titulo, t)
    t = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m[1] + d, t)
    t = troca(t, f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{url(slug)}">')
    t = troca(t, f'<meta property="og:url" content="{BASE}">', f'<meta property="og:url" content="{url(slug)}">')
    t = re.sub(r'(<meta property="article:(?:published|modified)_time" content=")[^"]*', lambda m: m[1] + HOJE, t)
    t = re.sub(r'(<script type="application/ld\+json" id="surerank-schema">).*?(</script>)', lambda m: m[1] + schema(slug, nome, titulo) + m[2], t, flags=re.S)
    t = troca(t, f'informações sobre  {BASE}"', f'informações sobre {zap}."')
    return troca(t, PAINEIS, f'{CSS_TOPO}<section class="fts-b"><div class="fts-b__in"><p class="fts-b__trilha">{trilha}</p><h1>{h1}</h1><p>{topo}</p></div></section>\n{PAINEIS}')


def pagina_bairro(casa, x):
    nome, em, slug = x['nome'], x['em'], x['slug']
    t = montar(casa, slug, nome, titulo_bairro(x), descricao(x), f'produtos {em}',
               f'<a href="../../index.html">Início</a> / <a href="../index.html">Áreas atendidas</a> / {nome}', f'{x["foco"]} <span>{em}</span>', x['topo'])
    texto = x['texto'] + f' Atendemos empresas e pessoa física {em}, inclusive perto destes pontos: {lista(x["pontos"])}.'
    viz = [f'<a href="../{s}/index.html">{POR_SLUG[s]["nome"]}</a>' for s in x['viz'] if s in POR_SLUG]
    if viz:
        texto += f'<br><span class="fts-b__viz">Veja também: {lista(viz)}.</span>'
    t = troca(t, 'Produtos de Qualidade com Suporte Técnico Full Time<br>Explore nosso vasto portfólio de produtos que atendem às suas necessidades tecnológicas diárias.', texto)
    t = troca(t, 'Gostaria%20de%20solicitar%20o%20cat%C3%A1logo%20de%20produtos%20da%20FTS%20Brasil.', quote(f'Estou {em} e gostaria de solicitar o catálogo de produtos da FTS Brasil.', safe=''))
    t = troca(t, 'a sua mercadoria chega rapidinho até você.', f'a sua mercadoria chega rapidinho até você {em}.')
    destino = root / PASTA / slug
    destino.mkdir()
    (destino / 'index.html').write_text(t, encoding='utf-8')


def pagina_indice():
    t = montar(home_ajustada('../'), '', 'Áreas Atendidas', 'Áreas Atendidas no Rio de Janeiro | FTS Brasil',
               'Veja os bairros e cidades do Rio atendidos pela FTS Brasil: válvulas, sensores, produtos para combustíveis, aviação e contenção ambiental. Peça sua cotação.',
               'as áreas atendidas', '<a href="../index.html">Início</a> / Áreas atendidas', 'Válvulas, sensores e produtos para combustíveis <span>no Rio de Janeiro</span>',
               'A FTS Brasil atende empresas, condomínios, órgãos públicos e pessoa física em todas as regiões do Rio, na Baixada Fluminense e em Niterói. Escolha o seu bairro ou cidade logo abaixo.')
    blocos = ''
    for chave, nome in REGIOES.items():
        links = ''.join(f'<li><a href="./{x["slug"]}/index.html">{x["nome"]}</a></li>' for x in BAIRROS if x['regiao'] == chave)
        if links:
            blocos += f'<h2>{nome}</h2><ul>{links}</ul>'
    t = troca(t, PRODUTOS, f'<section class="fts-b fts-b--lista alignfull"><div class="fts-b__in">{blocos}<p>Seu bairro não está na lista? A FTS também atende outras cidades e estados. '
              f'<a href="../contato/index.html">Fale com a gente</a>.</p></div></section>\n{PRODUTOS}')
    (root / PASTA / 'index.html').write_text(t, encoding='utf-8')


shutil.rmtree(root / PASTA, ignore_errors=True)  # a pasta é toda gerada por este script
(root / PASTA).mkdir()
pagina_indice()
casa = home_ajustada('../../')
for x in BAIRROS:
    pagina_bairro(casa, x)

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
