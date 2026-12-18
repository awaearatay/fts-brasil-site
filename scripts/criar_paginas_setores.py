"""Cria as 4 páginas dos botões "SAIBA MAIS" da Home (18/12/2026) e liga os botões a elas:
Distribuidoras, Indústrias, Aviação e Vendas a Governo. Usa o corpo da página Serviços como molde (topo, menu, rodapé).
Idempotente. Uso: python scripts/criar_paginas_setores.py"""
import re
from pathlib import Path

root = Path('site')
WA = 'https://wa.me/5521965457929?text='

SETORES = [
    dict(slug='distribuidoras', menu='Distribuidoras', img='distribuidoras.jpg',
         titulo='FTS BRASIL – SUA PARCEIRA NO MERCADO DE DISTRIBUIÇÃO COMBUSTÍVEIS E SEUS DERIVADOS',
         desc='Materiais, equipamentos e acessórios para empresas distribuidoras de combustíveis e derivados.',
         blocos=[
             ('p', 'A <strong>FTS Brasil</strong> oferece uma ampla linha de materiais, equipamentos e acessórios destinados às empresas distribuidoras de combustíveis e derivados, atendendo às necessidades operacionais, de manutenção, segurança e controle da qualidade.'),
             ('p', 'Nosso portfólio conta com produtos de marcas reconhecidas no mercado, proporcionando confiabilidade, segurança e eficiência para suas operações.'),
             ('label', 'Conheça nossa linha de produtos:'),
             ('ul', ['Mangueiras para transferência e abastecimento de combustíveis;',
                     'Bicos de abastecimento e engates rápidos;',
                     'Válvulas e conexões industriais;',
                     'Sensores, manômetros e instrumentos de medição;',
                     'Materiais para controle overfill para bases de distribuição;',
                     'Elementos filtrantes e acessórios;',
                     'Materiais para manutenção de bases de distribuição e caminhões-tanque;',
                     'EPI´s.']),
             ('p', 'Nosso compromisso é oferecer <strong>qualidade, preços competitivos, agilidade no atendimento e excelentes condições comerciais</strong>, facilitando o processo de aquisição de materiais e concentrando suas necessidades de compra em um único fornecedor.'),
             ('p', 'Queremos ser mais do que um fornecedor: queremos ser um parceiro comercial da sua empresa, contribuindo para a eficiência e a continuidade de suas operações.'),
             ('strong', 'Consulte-nos antes de realizar suas próximas compras. Teremos grande satisfação em atendê-los!'),
         ]),
    dict(slug='industrias', menu='Indústrias', img='industrias.jpg',
         titulo='FTS BRASIL – SOLUÇÕES E SUPRIMENTOS PARA O SETOR INDUSTRIAL',
         desc='Materiais, equipamentos e acessórios para o setor industrial.',
         blocos=[
             ('p', 'A <strong>FTS Brasil</strong> oferece uma ampla linha de materiais, equipamentos e acessórios destinados ao setor industrial, atendendo às necessidades de manutenção, operação, segurança e controle da qualidade.'),
             ('p', 'Trabalhamos com produtos de marcas reconhecidas no mercado, buscando proporcionar maior confiabilidade, produtividade e eficiência às operações industriais.'),
             ('label', 'Conheça nossa linha de fornecimento:'),
             ('ul', ['Válvulas, conexões e engates rápidos;',
                     'Sensores indutivos e fotoelétricos;',
                     'Manômetros, termômetros e instrumentos de medição;',
                     'Materiais para sistemas hidráulicos e pneumáticos;',
                     'Equipamentos e acessórios para movimentação de fluidos;',
                     'Materiais para proteção ambiental (Mantas e cordões absorventes para contenção de derramamentos);',
                     'Materiais para manutenção industrial.']),
             ('p', 'Nosso objetivo é oferecer soluções que atendam às necessidades específicas de cada cliente, reunindo <strong>qualidade, preços competitivos, agilidade no atendimento e excelentes condições comerciais.</strong>'),
             ('p', 'Com a FTS Brasil, sua empresa tem a facilidade de adquirir diferentes materiais em um único fornecedor, otimizando o processo de compras e reduzindo custos operacionais.'),
             ('p', 'Queremos construir parcerias comerciais duradouras, contribuindo para a produtividade e a continuidade das operações da sua indústria.'),
             ('strong', 'Inclua a FTS Brasil em seu cadastro de fornecedores e nos envie suas solicitações de cotação.'),
             ('p', 'Estamos à disposição para atender sua empresa!'),
         ]),
    dict(slug='aviacao', menu='Aviação', img='aviacao.jpg',
         titulo='FTS BRASIL – SOLUÇÕES E SUPRIMENTOS PARA O SETOR DE AVIAÇÃO',
         desc='Materiais, equipamentos e acessórios para o setor de aviação e abastecimento de aeronaves.',
         cta='Faça uma cotação conosco!', cta_msg='Olá! Gostaria de fazer uma cotação de produtos para o setor de aviação.',
         blocos=[
             ('p', 'A <strong>FTS Brasil</strong> oferece uma ampla linha de materiais, equipamentos e acessórios destinados ao setor de aviação, atendendo às necessidades das empresas de abastecimento de aeronaves, distribuidoras de combustíveis de aviação, operadores aeroportuários e empresas de manutenção de equipamentos de abastecimento.'),
             ('p', 'Trabalhamos com produtos nacionais e importados de marcas reconhecidas internacionalmente, buscando atender aos elevados padrões de qualidade, segurança e confiabilidade exigidos pelo mercado aeronáutico.'),
             ('label', 'Conheça nossa linha de fornecimento:'),
             ('ul', ['Mangueiras para abastecimento de aeronaves;',
                     'Bicos de abastecimento por gravidade e sob pressão;',
                     'Engates rápidos, adaptadores e juntas giratórias;',
                     'Equipamentos para controle da qualidade de QAV e AVGAS;',
                     'Densímetros, termômetros, provetas e frascos testemunha;',
                     'Detectores químicos de água em combustíveis;',
                     'Elementos filtrantes e acessórios para sistemas de filtragem;',
                     'Sensores, manômetros e válvulas;',
                     'Cabos, garras e acessórios para aterramento;',
                     'Componentes para sistemas Deadman e Interlock;',
                     'Materiais para manutenção de caminhões-tanque abastecedores e servidores de hidrantes;',
                     'Equipamentos e acessórios para segurança operacional.']),
             ('p', 'Nosso compromisso é oferecer <strong>qualidade, preços competitivos, agilidade no atendimento e excelentes condições comerciais</strong>, proporcionando aos nossos clientes a facilidade de adquirir diferentes materiais em um único fornecedor.'),
             ('p', 'Buscamos estabelecer parcerias comerciais duradouras, contribuindo para a segurança, a eficiência e a continuidade das operações de abastecimento de aeronaves em todo o território nacional.'),
             ('strong', 'Inclua a FTS Brasil em seu cadastro de fornecedores e nos envie suas solicitações de cotação.'),
             ('p', 'Estamos preparados para atender às necessidades da sua empresa!'),
             ('strong', 'Qualidade e segurança em cada abastecimento.'),
         ]),
    dict(slug='vendas-governo', menu='Vendas a Governo', img='vendas-governo.jpg',
         titulo='FTS BRASIL – SOLUÇÕES E SUPRIMENTOS PARA O SETOR GOVERNAMENTAL',
         desc='Materiais, equipamentos e acessórios para órgãos públicos federais, estaduais e municipais.',
         cta='Faça uma cotação conosco!', cta_msg='Olá! Gostaria de fazer uma cotação para o setor público.',
         blocos=[
             ('p', 'A <strong>FTS Brasil</strong> oferece uma ampla linha de materiais, equipamentos e acessórios destinados aos órgãos públicos das esferas federal, estadual e municipal, atendendo às necessidades de manutenção, infraestrutura, segurança operacional e controle da qualidade.'),
             ('p', 'Nosso portfólio é direcionado ao atendimento de instituições como Forças Armadas, órgãos de segurança pública, Corpo de Bombeiros, prefeituras, autarquias, empresas públicas e demais entidades governamentais.'),
             ('label', 'Conheça nossa linha de fornecimento:'),
             ('ul', ['Mangueiras para transferência e abastecimento de combustíveis;',
                     'Bicos de abastecimento, engates rápidos e conexões;',
                     'Válvulas e acessórios para instalações de combustíveis;',
                     'Equipamentos para controle da qualidade de combustíveis;',
                     'Sensores, manômetros e instrumentos de medição;',
                     'Materiais para sistemas hidráulicos e pneumáticos;',
                     'Equipamentos e acessórios para aterramento;',
                     'Elementos filtrantes e componentes para sistemas de filtragem;',
                     'Materiais para manutenção de instalações, frotas e equipamentos de abastecimento.']),
             ('p', 'Trabalhamos com produtos nacionais e importados de marcas reconhecidas no mercado, buscando atender às especificações técnicas e aos requisitos estabelecidos nos processos de aquisição do setor público.'),
             ('p', 'Nosso compromisso é oferecer <strong>qualidade, preços competitivos, transparência, agilidade no atendimento e responsabilidade no fornecimento</strong>, contribuindo para a eficiência das operações e a melhor aplicação dos recursos públicos.'),
             ('p', 'A FTS Brasil coloca-se à disposição para atender às demandas de compras públicas, pesquisas de preços, licitações e contratações diretas, observando os requisitos legais e técnicos aplicáveis a cada processo.'),
             ('strong', 'Inclua a FTS Brasil em suas consultas de preços e solicitações de cotação.'),
             ('p', 'Estamos à disposição para atender às necessidades da sua instituição em todo o território nacional.'),
             ('strong', 'Qualidade, responsabilidade e compromisso com o setor público.'),
         ]),
]

CSS = '''/* ===== FTS BRASIL — PÁGINAS DOS SETORES (Distribuidoras, Indústrias, Aviação, Vendas a Governo) ===== */
.fts-setor{--navy:#0b1a4a;--blue:#1a56db;--whats:#22c55e;--whats-hover:#16a34a;position:relative;width:100vw;margin-left:calc(50% - 50vw);padding:56px 20px;background-size:cover;background-position:center;background-repeat:no-repeat;font-family:'Space Grotesk',system-ui,sans-serif;box-sizing:border-box}
.fts-setor *,.fts-setor *::before,.fts-setor *::after{box-sizing:border-box}
.fts-setor__card{max-width:960px;margin:0 auto;background:rgba(255,255,255,.93);border-radius:22px;box-shadow:0 18px 44px rgba(11,26,74,.28);padding:44px 48px;color:#1f2a44}
.fts-setor__card h1,.fts-setor__card p,.fts-setor__card ul,.fts-setor__card li,.fts-setor__card a{font-family:'Space Grotesk',system-ui,sans-serif!important;text-transform:none;letter-spacing:normal}
.fts-setor__card h1{margin:0 0 22px;color:var(--navy);font-weight:700;font-size:clamp(24px,3.4vw,36px);line-height:1.15;letter-spacing:-.01em}
.fts-setor__card p{margin:0 0 16px;font-size:17px;line-height:1.6;color:#334155}
.fts-setor__label{margin:22px 0 10px!important;font-weight:700;color:var(--navy)!important}
.fts-setor__list{list-style:none!important;margin:0 0 22px!important;padding:0!important;display:grid;gap:9px}
.fts-setor__list li{position:relative;margin:0!important;padding:0 0 0 32px!important;font-size:16.5px;line-height:1.45;color:#334155;font-weight:500}
.fts-setor__list li::before{content:"";position:absolute;left:0;top:1px;width:22px;height:22px;border-radius:50%;background:var(--blue) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='none' stroke='%23fff' stroke-width='3' stroke-linecap='round' stroke-linejoin='round' d='M6 12.5l4 4 7.5-9'/%3E%3C/svg%3E") center/14px no-repeat}
.fts-setor__destaque{color:var(--navy)!important;font-weight:700}
.fts-setor__btn,.fts-setor__btn:link,.fts-setor__btn:visited{display:inline-block;margin-top:8px;padding:14px 28px;border-radius:12px;background:var(--whats);color:#fff!important;font-weight:700;font-size:17px;text-decoration:none!important;box-shadow:0 8px 20px rgba(34,197,94,.32);transition:background .2s,transform .2s}
.fts-setor__btn:hover{background:var(--whats-hover);transform:translateY(-2px)}
@media(max-width:700px){.fts-setor{padding:28px 12px}.fts-setor__card{padding:28px 20px;border-radius:16px}.fts-setor__card p{font-size:16px}}
'''


def corpo(s):
    h = ['<div class="entry-content clear" itemprop="text">',
         '<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">',
         '<style>' + CSS + '</style>',
         f'<section class="fts-setor" style="background-image:linear-gradient(rgba(11,26,74,.12),rgba(11,26,74,.12)),url(../img/setores/{s["img"]})">',
         '<div class="fts-setor__card">', f'<h1>{s["titulo"]}</h1>']
    for tipo, v in s['blocos']:
        if tipo == 'p': h.append(f'<p>{v}</p>')
        elif tipo == 'label': h.append(f'<p class="fts-setor__label">{v}</p>')
        elif tipo == 'strong': h.append(f'<p class="fts-setor__destaque">{v}</p>')
        elif tipo == 'ul':
            h.append('<ul class="fts-setor__list">' + ''.join(f'<li>{i}</li>' for i in v) + '</ul>')
    if s.get('cta'):
        from urllib.parse import quote
        h.append(f'<a class="fts-setor__btn" href="{WA}{quote(s["cta_msg"], safe="")}" target="_blank" rel="noopener">{s["cta"]}</a>')
    h += ['</div>', '</section>', '</div>']
    return '\n'.join(h)


molde = (root / 'servicos/index.html').read_text(encoding='utf-8')
i0 = molde.index('<div class="entry-content clear" itemprop="text">')
i1 = molde.index('</article>')
for s in SETORES:
    t = molde[:i0] + '@@CORPO@@\n' + molde[i1:]
    nome = s['menu']
    t = t.replace('Serviços | FTS Brasil', f'{nome} | FTS Brasil')
    t = t.replace('https://www.ftsbrasil.com.br/servicos/', f'https://www.ftsbrasil.com.br/{s["slug"]}/')
    t = t.replace('page-id-1114', 'page-id-fts-' + s['slug']).replace('post-1114', 'post-fts-' + s['slug'])
    t = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*(")', lambda m: m.group(1) + s['desc'] + m.group(2), t)
    t = re.sub(r'\s*(current-menu-item|current_page_item|current-menu-ancestor|current-menu-parent)(?=[\s"])', '', t)
    t = t.replace(' aria-current="page"', '')
    t = t.replace('@@CORPO@@', corpo(s))
    d = root / s['slug']
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(t, encoding='utf-8')

# liga os 4 botões SAIBA MAIS da Home (na ordem: Distribuidoras, Indústrias, Aviação, Vendas a Governo)
home = root / 'index.html'
t = home.read_text(encoding='utf-8')
partes = re.split(r'(<a class="wp-block-button__link[^>]*?wp-element-button")( style="border-width:5px[^>]*>SAIBA MAIS</a>)', t)
# partes: [antes, a1, b1, meio, a2, b2, ...]
n = 0
out = [partes[0]]
for k in range(1, len(partes), 3):
    slug = SETORES[n]['slug'] if n < 4 else None
    a = partes[k]
    if slug and 'href=' not in a:
        a = a.replace('<a class="wp-block-button__link', f'<a href="./{slug}/index.html" class="wp-block-button__link', 1)
    out += [a, partes[k + 1], partes[k + 2]]
    n += 1
home.write_text(''.join(out), encoding='utf-8')
print('páginas criadas:', len(SETORES), '| botões da Home ligados:', n)
