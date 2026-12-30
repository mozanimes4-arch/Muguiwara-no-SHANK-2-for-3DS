"""Letras dos menus, desenhadas com uma fonte do Windows (Arial Black). letras.py <saida.pak> <psp|3ds>
T: titulos e avisos, so maiusculas; A: texto corrido. Cada sinal vai com as suas medidas no fim da imagem."""
import sys, os, struct, zlib, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
SAI, CON = sys.argv[1:3]; K = 8; TTF = os.environ.get('SystemRoot', 'C:/Windows') + '/Fonts/ariblk.ttf'
if not os.path.exists(TTF): sys.exit('falta a fonte Arial Black (ariblk.ttf), que vem com o Windows')
ESP = {133: '…', 145: '‘', 146: '’', 147: '“', 148: '”', 149: '•', 150: '–', 151: '—'}
FONTES = {'T': dict(sobe=.7744, desce=.2061, z=.79, ap=.947, esp=.35, maiu=True), 'A': dict(sobe=.9, desce=.22, z=1, ap=1, esp=None, maiu=False)}
def pot(x, m):
    p = m
    while p < x: p *= 2
    return p
def folha(F, lx, ly):   # lx, ly: pontos por unidade na horizontal e na vertical
    f = ImageFont.truetype(TTF, 32 * K); u = 32 * K; A = np.zeros((512, 512), np.uint8); L = []; x = y = 1; alt = 0; M = 64 * K
    for c in range(32, 256):
        if 127 <= c < 160 and c not in ESP: continue
        s = ESP.get(c) or chr(c); m = s.upper(); s = m if F['maiu'] and len(m) == 1 and c != 181 else s; av = f.getlength(s) / u * F['z'] * F['ap']
        if c in (32, 160) and F['esp']: av = F['esp']
        im = Image.new('L', (M * 2, M * 2)); ImageDraw.Draw(im).text((M, M), s, font=f, fill=255, anchor='ls'); b = im.getbbox()
        if not b: L.append((c, 0, 0, 0, 0, 0, 0, av)); continue
        kx, ky = lx * F['z'] * F['ap'] / u, ly * F['z'] / u; x0, y0 = math.floor((b[0] - M) * kx), math.floor((b[1] - M) * ky); W, H = math.ceil((b[2] - M) * kx) - x0, math.ceil((b[3] - M) * ky) - y0
        q = np.asarray(im.resize((W, H), Image.BOX if min(kx, ky) < .2 else Image.HAMMING, box=(x0 / kx + M, y0 / ky + M, (x0 + W) / kx + M, (y0 + H) / ky + M)))
        if x + W + 2 > 512: x = 1; y += alt + 2; alt = 0
        A[y:y + H, x:x + W] = q; L.append((c, x, y, W, H, x0, y0, av)); x += W + 2; alt = max(alt, H)
    return A, L, y + alt + 1
if CON == 'psp': from cores256 import t8
else: from imagens3ds import codifica
R = []; D = []; pos = 0
for n in sorted(FONTES):
    F = FONTES[n]
    for px in (14, 30):
        largo = CON == '3ds' and px == 14; A, L, uso = folha(F, 28 if largo else px, px); h = min(512, max(8, uso)); th = pot(h, 8); f = np.zeros((th, 512, 4), np.uint8); f[..., :3] = 255; f[:h, :, 3] = A[:h]; f[h:] = f[h - 1]
        if CON == 'psp': b = t8(Image.fromarray(f), False)
        else: a = f.astype(np.float32); b = codifica(np.rint(np.concatenate([a[..., :3] * a[..., 3:] / 255, a[..., 3:]], 2)).astype(np.uint8), 1, False)
        ex = len(b); T = [(0, 0, 0, 0, 0, 0, 0.)] * 256
        for c, *q in L: T[c] = tuple(q)
        for c in range(160, 256):
            if T[c][6] == 0: T[c] = T[63]
        b += struct.pack('<4f', px, F['sobe'], F['desce'], 2. if largo else 0) + b''.join(struct.pack('<HHBBbbf', *t) for t in T); z = zlib.compress(b, 9); z += b'\0' * (-len(z) % 16)
        R.append(struct.pack('<48sHHHHffffIIII', f'fonte/{n}{px}'.encode(), 512, th, 512, h, 512, h, 0, 0, pos, len(z), len(b), ex)); D.append(z); pos += len(z)
open(SAI, 'wb').write(struct.pack('<4sIII', b'IMG1', len(R), 16 + 88 * len(R), 0) + b''.join(R) + b''.join(D)); print('letras', len(R))
