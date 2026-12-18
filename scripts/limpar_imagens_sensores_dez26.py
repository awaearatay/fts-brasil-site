"""Catálogo de Sensores / Meio Ambiente (18/12/2026). Idempotente.
- Sensores 1-15: as fotos traziam um risco/texto avermelhado embaixo da imagem -> removido (a foto fica centralizada)
- Sensores 16-27: as fotos traziam o nome do produto escrito embaixo (repetia o título do card) -> removido
- Meio Ambiente: linha preta no topo da imagem do logo MantasBrasil -> removida
Uso: python scripts/limpar_imagens_sensores_dez26.py"""
import base64, io, re
import numpy as np
from PIL import Image
from pathlib import Path

root = Path('site')


def decode(payload):
    return Image.open(io.BytesIO(base64.b64decode(payload))).convert('RGBA')


def encode(im, lossless=False):
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=88, method=6, lossless=lossless)
    return base64.b64encode(b.getvalue()).decode()


def limpar_foto(im):
    """Mantém só o produto: remove faixas de texto/risco (acima ou abaixo) e centraliza na mesma tela branca."""
    rgba = np.array(im)
    rgb = rgba[..., :3].astype(int)
    conteudo = (rgb.sum(2) < 735) & (rgba[..., 3] > 20)
    prof = conteudo.sum(1)
    h = len(prof)
    # blocos de linhas com conteúdo (funde vãos <=12 linhas)
    blocos, ini = [], None
    for y in range(h):
        if prof[y] > 0 and ini is None:
            ini = y
        if prof[y] == 0 and ini is not None:
            if blocos and ini - blocos[-1][1] <= 13:
                blocos[-1] = (blocos[-1][0], y - 1)
            else:
                blocos.append((ini, y - 1))
            ini = None
    if ini is not None:
        if blocos and ini - blocos[-1][1] <= 13:
            blocos[-1] = (blocos[-1][0], h - 1)
        else:
            blocos.append((ini, h - 1))
    principal = max(blocos, key=lambda b: int(prof[b[0]:b[1] + 1].sum()))
    # separa o que está além de um vão >=60 linhas (nome do produto) ou é faixa fina (<=45 linhas) nas pontas
    manter = [principal]
    for b in blocos:
        if b is principal:
            continue
        vao = (b[0] - principal[1]) if b[0] > principal[1] else (principal[0] - b[1])
        altura = b[1] - b[0] + 1
        if vao < 60 and altura > 45:      # parte do próprio produto (ex.: cabo solto)
            manter.append(b)
    topo = min(b[0] for b in manter)
    fim = max(b[1] for b in manter)
    sub = conteudo[topo:fim + 1]
    cols = np.where(sub.any(0))[0]
    x0, x1 = int(cols.min()), int(cols.max())
    prod = im.crop((x0, topo, x1 + 1, fim + 1))
    W, H = im.size
    esc = min(1.0, (W * .92) / prod.width, (H * .92) / prod.height)
    if esc < 1.0:
        prod = prod.resize((round(prod.width * esc), round(prod.height * esc)), Image.LANCZOS)
    tela = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    tela.paste(prod, ((W - prod.width) // 2, (H - prod.height) // 2), prod)
    return tela


# ---- Sensores ----
p = root / 'catalogo-sensores/index.html'
t = p.read_text(encoding='utf-8')
n = 0
def troca(m):
    global n
    antes = m.group(0)
    payload = m.group(2)
    im = decode(payload)
    novo = limpar_foto(im)
    n += 1
    return m.group(1) + encode(novo) + m.group(3)

# só as imagens dos cards (dentro de fts-card__image-inner)
t2 = re.sub(r'(<div class="fts-card__image-inner">\s*<img[^>]*?src="data:image/webp;base64,)([^"]+)(")', troca, t)
p.write_text(t2, encoding='utf-8')
print('imagens de sensores limpas:', n)

# ---- Meio Ambiente: linha preta no topo do logo ----
p = root / 'meio-ambiente/index.html'
t = p.read_text(encoding='utf-8')
i = t.find('fts-topo-catalogo__logos">')
m = re.search(r'(src="data:image/webp;base64,)([^"]+)(")', t[i:])
im = decode(m.group(2))
a = np.array(im)
rgb = a[..., :3].astype(int)
H = a.shape[0]
for y in range(0, int(H * .15)):
    if (rgb[y].sum(1) < 200).mean() > .5:      # linha escura cobrindo a maior parte da largura
        a[y, :, :3] = 255
im2 = Image.fromarray(a)
novo = m.group(1) + encode(im2) + m.group(3)
t = t[:i + m.start()] + novo + t[i + m.end():]
p.write_text(t, encoding='utf-8')
print('logo MantasBrasil ajustado')
