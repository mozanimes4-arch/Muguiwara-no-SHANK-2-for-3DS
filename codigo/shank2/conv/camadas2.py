"""Shank 2: cola os mosaicos de cada camada em blocos de 2048 pontos, ja com as cores da paleta, e escreve niveis.json para o cenario.py. camadas2.py <jogo> <sigla=fase>..."""
import sys, os, json, zipfile, collections, numpy as np; from concurrent.futures import ProcessPoolExecutor
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../tools'); import vlev2, ktex, lua_texto
from PIL import Image
BL = 2048; O = AQ + '/../gerado/camadas/'
def hs(s):
    h = 0
    for c in s.lower().encode('latin1'): h = (c + (h << 6) + (h << 16) - h) & 0xffffffff
    return h
def paleta(q, l, z, nm):   # a camada diz qual paleta usa (a numeracao nem sempre coincide); mosaicos ja com cor nao levam paleta
    N = {hs(n[:-4]): n for n in q.namelist() if n.endswith('.tex')}; pn = N.get(l['pal']) or f"layer{l['id']}_palette.tex"
    if pn not in q.namelist(): return None
    T = [t['name'] for t in l['tiles'] if t['name'] in nm]; d = n = 0
    for t in T[::max(1, len(T) // 16)]: im = np.asarray(ktex.ler(z.read(t))).astype(int); m = im[..., 3] > 200; d += np.abs(im[..., 0] - im[..., 2])[m].sum(); n += m.sum()
    return None if n and d / n > 12 else np.asarray(ktex.ler(q.read(pn)))[0, :, :3]
def um(a):
    J, f, n, k = a; P = f'{J}/data-pc/levels/{n}/'; r = vlev2.parse(P + n + '.vlev'); l = r['layers'][k]; z = zipfile.ZipFile(P + 'tiles.zip'); q = zipfile.ZipFile(P + 'palettes.zip'); nm = set(z.namelist()); pal = paleta(q, l, z, nm)
    B = collections.defaultdict(lambda: np.zeros((BL, BL, 4), np.uint8)); W, H = round(l['w'] / l['tw'] * 256), round(l['h'] / l['th'] * 256); x1 = 0
    for t in l['tiles']:
        if t['name'] not in nm: continue
        im = np.asarray(ktex.ler(z.read(t['name']))); im = np.dstack([pal[im[..., 0]], im[..., 3]]) if pal is not None else im; x, y = round(t['x'] / l['tw'] * 256), H - round(t['y'] / l['th'] * 256) - 256
        for j in range(y // BL, (y + 255) // BL + 1):
            for i in range(x // BL, (x + 255) // BL + 1):
                if i < 0 or j < 0: continue
                a, b = max(x, i * BL), max(y, j * BL); c, d = min(x + 256, (i + 1) * BL), min(y + 256, (j + 1) * BL); B[i, j][b - j * BL:d - j * BL, a - i * BL:c - i * BL] = im[b - y:d - y, a - x:c - x]
        x1 = max(x1, x + 256)
    b = []
    for (i, j), m in sorted(B.items()):
        if m[..., 3].any(): os.makedirs(O + f + '/blocos', exist_ok=True); w, h = min(BL, max(W, x1) - i * BL), min(BL, H - j * BL); Image.fromarray(m[:h, :w]).save(O + f'{f}/blocos/L{k}_{i}_{j}.webp', lossless=True, exact=True, method=0); b.append([i, j])
    return k, dict(id=l['id'], nome='L%d' % k, prof=[l['w'] / l['tw'] * 512, l['h'] / l['th'] * 512, 0], x0=0, topo=H * 2, ex=2, ey=2, w=max(W, x1), h=H, b=b, z=l['z'], x1=x1, laco=l['loop'])
if __name__ == '__main__':
    J = sys.argv[1]; NV = json.load(open(AQ + '/niveis.json'))
    for s in sys.argv[2:]:
        f, n = s.split('='); r = vlev2.parse(f'{J}/data-pc/levels/{n}/{n}.vlev'); L0 = next(l for l in r['layers'] if l['id'] == 1)
        with ProcessPoolExecutor(2) as e: R = dict(e.map(um, [(J, f, n, k) for k in range(len(r['layers']))]))
        F = lua_texto.abre(open(f'{J}/data-pc/levels/{n}/{n}.lua', encoding='utf8', errors='replace').read()); LP = {}
        def anda(v):
            if isinstance(v, dict):
                if v.get('Type') == 'LoopLayer': LP[v['depth']] = v
                for x in v.values(): anda(x)
            elif isinstance(v, list):
                for x in v: anda(x)
        anda(F); C = [R[k] for k in range(len(r['layers'])) if R[k]['b']]
        for c in C:
            if c.pop('laco') or c['id'] in LP: c['w'] = c['x1']; c['periodo'] = c['x1'] * c['ex']
            del c['x1']
            if c['id'] in LP: c['vel'] = LP[c['id']]['velocity'][0]; print('camada que desliza', c['id'], LP[c['id']], c['w'])
        cp = F['Checkpoints']; sp = [[int(x) for x in v['SpawnLocation0']] for v in cp.values() if 'SpawnLocation0' in v] if isinstance(cp, dict) else []
        NV[f] = dict(nome=f, larg=L0['w'], alto=L0['h'], camadas=C, tons=[], acoes=True, spawns=sorted(sp) + [[L0['w'] - 1600, 900]]); print(f, len(C), 'camadas', L0['w'], L0['h'], sp)
    json.dump(NV, open(AQ + '/niveis.json', 'w'))
