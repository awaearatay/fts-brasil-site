"""Cria as páginas "Áreas Atendidas" (uma por bairro + a página índice) em site/areas-atendidas/.
Textos em scripts/bairros_dados.py. Usa a página Serviços como molde (topo, menu, rodapé) e o visual das páginas de setor.
Também põe o link "Áreas Atendidas" no rodapé da Home e de A Empresa, e inclui as páginas no sitemap.
Idempotente. Uso: python scripts/criar_paginas_bairros.py"""
import json, re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote
from bairros_dados import BAIRROS, PONTOS, REGIOES

root = Path('site')
BASE = 'https://www.ftsbrasil.com.br/'
PASTA = 'areas-atendidas'
WA = 'https://wa.me/5521965457929?text='
AV = 'catalogo-pecas-aviacao/'
PRODUTOS = {
    'valvulas': ('Válvulas industriais', 'catalogo-valvulas'), 'sensores': ('Sensores Sense', 'catalogo-sensores'),
    'meio-ambiente': ('Mantas, cordões e kits absorventes', 'meio-ambiente'), 'servicos': ('Calibração e manutenção', 'servicos'),
    'governo': ('Vendas a governo', 'vendas-governo'), 'aviacao': ('Produtos para aviação', 'catalogo-pecas-aviacao'),
    'mangueiras': ('Mangueiras', AV + 'mangueiras'), 'manometros': ('Manômetros', AV + 'manometros'),
    'instrumentos': ('Instrumentos, ferramentas e EPI', AV + 'instrumentos-ferramentas-epi'),
    'engates': ('Engates rápidos', AV + 'engates-rapidos-adaptadores'), 'bombas': ('Bombas de transferência', AV + 'bombas-transferencia'),
    'filtros': ('Filtros', AV + 'filtros-acessorios'), 'medidores': ('Medidores', AV + 'medidores'),
    'bicos': ('Bicos de abastecimento', AV + 'bicos-abastecimento'), 'aterramento': ('Aterramento', AV + 'aterramento'),
    'amostragem': ('Qualidade do combustível', AV + 'amostragem-qualidade-combustivel'), 'escadas': ('Escadas', AV + 'escadas'),
    'deadman': ('Sistema Deadman', AV + 'sistema-deadman'), 'hidrante': ('Servidor de hidrante', AV + 'servidor-hidrante'),
    'junta': ('Juntas giratórias', AV + 'junta-giratoria'), 'eletrico': ('Sistema elétrico', AV + 'sistema-eletrico'),
    'pneumatico': ('Sistema pneumático', AV + 'sistema-pneumatico'), 'hidraulico': ('Sistema hidráulico', AV + 'sistema-hidraulico'),
    'abracadeiras': ('Abraçadeiras', AV + 'abracadeiras'), 'aerodromos': ('Acessórios para aeródromos', AV + 'acessorios-aerodromos'),
}
POR_SLUG = {x['slug']: x for x in BAIRROS}

css_setor = re.search(r"CSS = '''(.*?)'''", Path('scripts/criar_paginas_setores.py').read_text(encoding='utf-8'), re.S).group(1)
CSS = css_setor + '''/* ===== ÁREAS ATENDIDAS (páginas de bairro) ===== */
.fts-setor__card .fts-area__trilha{margin:0 0 14px;font-size:14.5px}
.fts-setor__card .fts-area__trilha a,.fts-area__links a,.fts-area__bairros a{color:#1a56db;text-decoration:underline;text-underline-offset:3px}
.fts-setor__card h2,.fts-setor__card h3{font-family:'Space Grotesk',system-ui,sans-serif!important;color:var(--navy);font-weight:700;text-transform:none;letter-spacing:normal}
.fts-setor__card h2{margin:34px 0 14px;font-size:clamp(20px,2.4vw,26px);line-height:1.25}
.fts-setor__card h3{margin:0 0 6px;font-size:18.5px;line-height:1.3}
.fts-area__uso{padding:18px 0;border-top:1px solid #d5ddec}
.fts-setor__card .fts-area__uso p{margin:0 0 8px}
.fts-setor__card ul.fts-area__links,.fts-setor__card ul.fts-area__bairros{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:4px 20px}
.fts-area__links li,.fts-area__bairros li{margin:0;padding:0;font-size:16px;font-weight:500}
.fts-area__links a,.fts-area__bairros a{display:inline-block;padding:6px 0}
.fts-setor__card .fts-area__contato{margin-top:22px;font-size:16px}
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


def corpo_bairro(x):
    raiz = '../../'
    h = [f'<p class="fts-area__trilha"><a href="{raiz}index.html">Início</a> › <a href="../index.html">Áreas atendidas</a> › {x["nome"]}</p>',
         f'<h1>{x["foco"]} {x["em"]}</h1>', *(f'<p>{p}</p>' for p in x['intro']),
         whats('Pedir cotação no WhatsApp', f'Olá! Estou {x["em"]} e gostaria de uma cotação.'),
         f'<h2>Onde nossos produtos são usados {x["em"]}</h2>']
    for titulo, texto, prods in x['usos']:
        links = ''.join(f'<li><a href="{raiz}{PRODUTOS[p][1]}/index.html">{PRODUTOS[p][0]}</a></li>' for p in prods)
        h.append(f'<div class="fts-area__uso"><h3>{titulo}</h3><p>{texto}</p><ul class="fts-area__links">{links}</ul></div>')
    h.append('<h2>Dúvidas comuns</h2>')
    h += [f'<div class="fts-area__uso"><h3>{q}</h3><p>{a}</p></div>' for q, a in x['faq']]
    h += ['<h2>Praças e pontos conhecidos</h2>', '<p>Diga ao consultor qual destas referências fica mais perto do endereço de entrega:</p>',
          '<ul class="fts-setor__list">' + ''.join(f'<li>{p}</li>' for p in PONTOS[x['slug']]) + '</ul>']
    h.append('<h2>Bairros relacionados</h2>')
    h.append('<ul class="fts-area__bairros">' + ''.join(f'<li><a href="../{s}/index.html">{POR_SLUG[s]["nome"]}</a></li>' for s in x['viz'])
             + '<li><a href="../index.html">Ver todas as áreas</a></li></ul>')
    h.append(contato(raiz))
    return moldura(raiz, x['img'], h)


def corpo_indice():
    raiz = '../'
    h = [f'<p class="fts-area__trilha"><a href="{raiz}index.html">Início</a> › Áreas atendidas</p>',
         '<h1>Válvulas, sensores e produtos para combustíveis no Rio de Janeiro</h1>',
         '<p>A <strong>FTS Brasil</strong> atende empresas, condomínios, órgãos públicos e pessoa física em todas as regiões do Rio. Escolha o seu bairro para ver exemplos de uso dos produtos e respostas para dúvidas de compra.</p>',
         whats('Falar com o consultor', 'Olá! Gostaria de uma cotação de produtos da FTS Brasil.')]
    for chave, nome, texto in REGIOES:
        h += [f'<h2>{nome}</h2>', f'<p>{texto}</p>', '<ul class="fts-area__bairros">'
              + ''.join(f'<li><a href="./{x["slug"]}/index.html">{x["nome"]}</a></li>' for x in BAIRROS if x['regiao'] == chave) + '</ul>']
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


molde = (root / 'servicos/index.html').read_text(encoding='utf-8')
i0 = molde.index('<div class="entry-content clear" itemprop="text">')
i1 = molde.index('</article>')
HOJE = date.today().isoformat()


def gravar(slug, nome, titulo, desc, corpo):
    destino = root / PASTA / slug
    destino.mkdir(parents=True, exist_ok=True)
    t = molde[:i0] + '@@CORPO@@\n' + molde[i1:]
    t = t.replace('Serviços | FTS Brasil', titulo).replace(BASE + 'servicos/', url(slug))
    t = t.replace('sobre Serviços', 'sobre ' + nome)
    ident = 'fts-area-' + (slug or 'indice')
    t = t.replace('page-id-1114', 'page-id-' + ident).replace('post-1114', 'post-' + ident)
    t = re.sub(r'\n?<meta (?:name="description"|property="og:description"|name="twitter:description")[^>]*>', '', t)
    d = escape(desc)
    t = t.replace('</title>', f'</title>\n<meta name="description" content="{d}">\n<meta property="og:description" content="{d}">\n<meta name="twitter:description" content="{d}">', 1)
    t = re.sub(r'(<meta property="article:(?:published|modified)_time" content=")[^"]*', lambda m: m.group(1) + HOJE, t)
    t, n = re.subn(r'(<script type="application/ld\+json" id="surerank-schema">).*?(</script>)', lambda m: m.group(1) + schema(slug, nome, titulo) + m.group(2), t, flags=re.S)
    assert n == 1, 'schema do molde não encontrado'
    t = re.sub(r'\s*(current-menu-item|current_page_item|current-menu-ancestor|current-menu-parent)(?=[\s"])', '', t)
    t = t.replace(' aria-current="page"', '')
    if slug:  # página um nível mais funda que o molde
        t = t.replace('./../', '../').replace('../', '../../')
    (destino / 'index.html').write_text(t.replace('@@CORPO@@', corpo), encoding='utf-8')


def titulo_bairro(x):
    t = f'{x["foco"]} {x["em"]}'
    return t + ' | FTS Brasil' if len(t) <= 52 else t


gravar('', 'Áreas Atendidas', 'Áreas Atendidas no Rio de Janeiro | FTS Brasil',
       'Veja os bairros do Rio atendidos pela FTS Brasil: válvulas, sensores, produtos para combustíveis, aviação e contenção ambiental. Peça sua cotação.', corpo_indice())
(root / PASTA / 'areas.css').write_text(CSS, encoding='utf-8')
for x in BAIRROS:
    gravar(x['slug'], x['nome'], titulo_bairro(x), x['desc'], corpo_bairro(x))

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
