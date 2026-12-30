# Imagens, HUD e letras para o 3DS. imagens3ds.py <pasta de assa.js> <saida>
# Letras em LA4; imagens pequenas em RGBA8; fotos em RGB565 com pontilhado; o resto em ETC1A4.
import json, sys, os, math, struct, zlib, numpy as np
from PIL import Image
from texturas import cab3ds, tex3ds
def pot(x, m):
    p = m
    while p < x: p *= 2
    return p
MORT = np.array([(y & 1) << 1 | (x & 1) | (y & 2) << 2 | (x & 2) << 1 | (y & 4) << 3 | (x & 4) << 2 for y in range(8) for x in range(8)]); ORD = np.argsort(MORT)
def blocos(a): h, w = a.shape[:2]; return a.reshape(h//8, 8, w//8, 8, -1).transpose(0, 2, 1, 3, 4).reshape(-1, 64, a.shape[2] if a.ndim > 2 else 1)[:, ORD]
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16-.47
def codifica(pm, fonte, foto):
    h, w = pm.shape[:2]
    if fonte: a = np.rint(blocos(pm[..., 3:])[..., 0]/17).astype(np.uint8); return cab3ds(9)+(a << 4 | a).tobytes()
    if (pm[..., 3] == 255).all():
        d = np.tile(B4, (h//4+1, w//4+1))[:h, :w, None] if foto else 0; q = np.clip(np.rint(pm[..., :3]/255*[31, 63, 31]+d), 0, [31, 63, 31]).astype(np.uint16); q = blocos(q); return cab3ds(3)+(q[..., 0] << 11 | q[..., 1] << 5 | q[..., 2]).astype('<u2').tobytes()
    if w*h <= 16384: return cab3ds(0)+blocos(pm)[..., [3, 2, 1, 0]].tobytes()
    return cab3ds(13)+tex3ds(pm, True)[0]
HTML = os.path.dirname(os.path.abspath(__file__))+'/../../mugiwara_no_shanks/html/'
def original(n, w, h):   # a tela tem 800 colunas: menus e manchas com o dobro dos pontos na horizontal, a partir da imagem original
    p = HTML+(n if n.startswith('menu/') else 'cenas/'+n+'.webp')
    if n in ('tela/bordas', 'tela/fraco') or n.split('/')[0] not in ('menu', 'tela') or not os.path.exists(p): return None
    o = Image.open(p).convert('RGBA'); W = min(o.width, 2*w, 1024); op = np.asarray(o)[..., 3].min() == 255
    if W <= w: return None
    return o.convert('RGB').resize((W, h), Image.LANCZOS).convert('RGBA') if op else o.convert('RGBa').resize((W, h), Image.LANCZOS).convert('RGBA')
def letra14(D, R, n):   # letra pequena com 28 pontos de largura por 14 de altura, tirada da de 30
    g = R[n[:-2]+'30']; m = R[n]; src = np.asarray(Image.open(D+'/'+g['a']).convert('RGBA'))[..., 3]; A = np.zeros((512, 512), np.uint8); L = []; x = y = 1; alt = 0; kx, ky = 28/30, 14/30
    for c, u, v, l, e, ox, oy, av in g['L']:
        if not l: L.append([c, 0, 0, 0, 0, 0, 0, av]); continue
        a = Image.fromarray(np.pad(src[v:v+e, u:u+l], 8)); x0, y0 = math.floor(ox*kx), math.floor(oy*ky); W, H = math.ceil((ox+l)*kx)-x0, math.ceil((oy+e)*ky)-y0; q = np.asarray(a.resize((W, H), Image.HAMMING, box=(x0/kx-ox+8, y0/ky-oy+8, (x0+W)/kx-ox+8, (y0+H)/ky-oy+8)))
        if x+W+2 > 512: x = 1; y += alt+2; alt = 0
        A[y:y+H, x:x+W] = q; L.append([c, x, y, W, H, x0, y0, av]); x += W+2; alt = max(alt, H)
    return Image.fromarray(np.dstack([np.full((512, 512, 3), 255, np.uint8), A])), {**m, 'L': L, 'uso': y+alt+1, 'larg_l': 2.}
if __name__ == '__main__':
    D = sys.argv[1]; R = json.load(open(D+'/lista.json', encoding='utf8')); reg = []; dados = []; pos = 0; ab = {}
    for n, m in sorted(R.items()):
        im = Image.open(D+'/'+m['a']).convert('RGBA')
        if n in ('tela/bordas', 'tela/fraco'): im = im.convert('RGBa').resize((128, 64), Image.LANCZOS).convert('RGBA')   # molduras lisas de tela inteira: pequenas e com todos os tons
        o = original(n, *im.size); im = o or im
        if m.get('fonte') and n.endswith('14'): im, m = letra14(D, R, n)
        w, h = im.size
        if m.get('fonte'): h = min(512, max(8, m['uso'])); im = im.crop((0, 0, 512, h)); v = np.asarray(im).copy(); v[..., :3] = 255; im = Image.fromarray(v)
        tw, th = pot(w, 8), pot(h, 8); f = Image.new('RGBA', (tw, th)); f.paste(im, (0, 0))
        if w < tw: f.paste(im.crop((w-1, 0, w, h)), (w, 0))
        if h < th: f.paste(f.crop((0, h-1, tw, h)), (0, h))
        if not m.get('fonte') and np.asarray(im)[..., 3].min() == 255: f = Image.alpha_composite(Image.new('RGBA', f.size, (0, 0, 0, 255)), f)   # sem transparencia: cor direta, sem compressao
        a = np.asarray(f).astype(np.float32); pm = np.rint(np.concatenate([a[..., :3]*a[..., 3:]/255, a[..., 3:]], 2)).astype(np.uint8); b = codifica(pm, m.get('fonte'), n.endswith('.jpg')); ex = 0; ab[b[4]] = ab.get(b[4], 0)+len(b)
        if m.get('fonte'):
            ex = len(b); T = [(0, 0, 0, 0, 0, 0, 0.)]*256
            for c, x, y, l, e, ox, oy, av in m['L']: T[c] = (x, y, l, e, ox, oy, av)
            for c in range(160, 256):
                if T[c][6] == 0: T[c] = T[63]
            b += struct.pack('<4f', m['px'], m['sobe'], m['desce'], m.get('larg_l', 0))+b''.join(struct.pack('<HHBBbbf', *t) for t in T); m['larg'], m['alt'] = w, h
        z = zlib.compress(b, 9); z += b'\0'*(-len(z) % 16); assert len(n) < 48, n
        reg.append(struct.pack('<48sHHHHffffIIII', n.encode(), tw, th, w, h, m['larg'], m['alt'], m.get('ox', 0), m.get('oy', 0), pos, len(z), len(b), ex)); dados.append(z); pos += len(z)
    ini = 16+88*len(reg); open(sys.argv[2], 'wb').write(struct.pack('<4sIII', b'IMG1', len(reg), ini, 0)+b''.join(reg)+b''.join(dados)); print('imagens', len(reg), 'MB', round((ini+pos)/1e6, 2), 'KB por formato', {k: v//1024 for k, v in ab.items()})
