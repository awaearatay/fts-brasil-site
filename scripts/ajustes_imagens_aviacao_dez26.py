"""Imagens dos catálogos de Aviação (18/12/2026). Uso: python scripts/ajustes_imagens_aviacao_dez26.py
- Amostragem: foto do "Envelope para Frasco Testemunha" -> remove a palavra "ENVELOPE PARA" escrita na foto e a faixa cinza do topo
- Manômetros: logo Temper União -> fundo cinza vira branco
- Sistema Deadman (produto-01) e Sistema Elétrico (produto-05 e produto-06): fotos ampliadas (recorta a folga branca e centraliza em tela maior)"""
import base64, io, re
import numpy as np
from PIL import Image, ImageFilter
from pathlib import Path

AV = Path('site/catalogo-pecas-aviacao')


def decode(payload):
    return Image.open(io.BytesIO(base64.b64decode(payload))).convert('RGBA')


def encode(im, q=90):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6)
    return base64.b64encode(b.getvalue()).decode()


# 1) Envelope (Amostragem)
p = AV / 'amostragem-qualidade-combustivel/index.html'
t = p.read_text(encoding='utf-8')
i = t.find('data-title="envelope para frasco testemunha')
j = t.find('</article>', i)
art = t[i:j]
m = re.search(r'(src="data:image/webp;base64,)([^"]+)(")', art)
im = decode(m.group(2))
a = np.array(im)
H = a.shape[0]
if H > 240:
    a[:8, :, :3] = 255; a[:8, :, 3] = 255                # faixa cinza do topo
    a[240:, :, :3] = 255; a[240:, :, 3] = 255            # texto "ENVELOPE PARA"
    novo = m.group(1) + encode(Image.fromarray(a)) + m.group(3)
    art = art[:m.start()] + novo + art[m.end():]
    t = t[:i] + art + t[j:]
    p.write_text(t, encoding='utf-8')
    print('envelope limpo')

# 2) Temper União (Manômetros)
p = AV / 'manometros/index.html'
t = p.read_text(encoding='utf-8')
k = t.find('fts-topo-catalogo__logos">')
fim = t.find('fts-topo-catalogo__tools', k)
for m in re.finditer(r'src="data:image/\w+;base64,([^"]+)"', t[k:fim]):
    im = decode(m.group(1))
    if im.size == (224, 225):
        a = np.array(im)
        rgb = a[..., :3].astype(int)
        cinza = (np.abs(rgb - np.array([211, 211, 211])).max(2) < 16)
        a[cinza, :3] = 255
        a[:, -6:, :3] = 255; a[:, :3, :3] = 255      # fio cinza da borda
        novo = encode(Image.fromarray(a), 95)
        ini = k + m.start(1)
        t = t[:ini] + novo + t[ini + len(m.group(1)):]
        p.write_text(t, encoding='utf-8')
        print('logo Temper União com fundo branco')
        break

# 3) fotos ampliadas
def ampliar(path, lado=600, ocupa=.84):
    im = Image.open(path).convert('RGB')
    a = np.array(im).astype(int)
    conteudo = a.sum(2) < 735
    ys, xs = np.where(conteudo)
    # ignora a moldura/linha clara da borda ao medir
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    prod = im.crop(box)
    esc = min(lado * ocupa / prod.width, lado * ocupa / prod.height)
    prod = prod.resize((round(prod.width * esc), round(prod.height * esc)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    tela = Image.new('RGB', (lado, lado), 'white')
    tela.paste(prod, ((lado - prod.width) // 2, (lado - prod.height) // 2))
    tela.save(path, 'WEBP', quality=92, method=6)

for rel in ['sistema-deadman/img/produto-01.webp', 'sistema-eletrico/img/produto-05.webp', 'sistema-eletrico/img/produto-06.webp']:
    f = AV / rel
    if Image.open(f).size[0] < 400:          # só amplia uma vez
        ampliar(f); print('ampliada', rel)
