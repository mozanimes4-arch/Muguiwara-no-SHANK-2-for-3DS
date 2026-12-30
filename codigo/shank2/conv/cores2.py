"""Shank 2: cor dos objetos. Muitos vem em cinzento e a fase diz que paleta usam. Para cada fase, objeto e paleta escreve em FASE.tons a lista de folhas
ja pintadas (fonte@N) e em gerado/cores.json como as fazer; o bonecos2.py pinta-as. cores2.py <jogo>   (correr depois do dados2.py e antes do bonecos2.py)"""
import json, os, sys, io, base64, zipfile, hashlib, struct, collections, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import ktex, cenario
from PIL import Image
G = AQ + '/../gerado/'; J = sys.argv[1] if len(sys.argv) > 1 else ''; SOME = {'spawnpoint'}   # placas do editor: nunca aparecem
abre = lambda u: np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA'))
CZ = {}
def cinza(s):   # quais folhas da fonte estao em cinzento
    if s not in CZ:
        CZ[s] = []; p = G + f'personagens/pecas/{s}.js'
        if os.path.exists(p):
            for u in json.load(open(p))['im']: a = abre(u).astype(int); m = a[..., 3] > 200; CZ[s].append(bool(m.any() and np.abs(a[..., 0] - a[..., 2])[m].mean() < 6))
    return CZ[s]
def pinta(s, pal):   # nova fonte com a paleta aplicada
    d = json.load(open(G + f'personagens/pecas/{s}.js')); im = []
    for u, c in zip(d['im'], cinza(s)):
        if c: a = abre(u); b = io.BytesIO(); Image.fromarray(np.dstack([np.array(pal, np.uint8)[a[..., 0]], a[..., 3]])).save(b, 'PNG', compress_level=1); u = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
        im.append(u)
    return dict(im=im, sim=d['sim'])
def cria(o):
    if isinstance(o, dict):
        if o.get('a') == 11 and isinstance(o.get('n'), str): yield o
        for v in o.values(): yield from cria(v)
    elif isinstance(o, list):
        for v in o: yield from cria(v)
if __name__ == '__main__':
    V = json.load(open(G + 'cores.json')) if '--frente' in sys.argv else {}; falta = collections.Counter()
    for n in range(1, 9):
        F = G + f'd{n}.json'; D = json.load(open(F)); A = D['ATRIB']; FN = json.load(open(AQ + f'/../estudo/f{n}.json'))['fase']; z = zipfile.ZipFile(f'{J}/data-pc/levels/{FN}/palettes.zip'); N = {q[:-4].lower(): q for q in z.namelist() if q.endswith('.tex')}; T = {}; PL = {}
        g = open(G + os.environ['CONSOLE'] + f'/dados/{n}.pak', 'rb').read(9000); c0 = struct.calcsize('<4sHHHHIffff') + 4; D['FASE']['frente'] = [struct.unpack_from('<ffffffffffBBHII', g, c0 + 52 * i)[10] for i in range(struct.unpack_from('<H', g, 8)[0])]   # as camadas da frente saem do pacote do cenario
        NV = cenario.N[str(n)]; D['FASE']['salas'] = NV['salas']; D['FASE']['cams'] = [[c['id'] for c in q['c']] for q in cenario.grupos(NV)]
        if len(D['FASE']['cams']) != len(D['FASE']['frente']): print('REFAZER O CENARIO', n, len(D['FASE']['cams']), len(D['FASE']['frente'])); continue
        if '--frente' in sys.argv: json.dump(D, open(F, 'w'), separators=(',', ':')); print(n, D['FASE']['frente']); continue
        for a in A.values(): a['P'] = [s for s in a['P'] if s not in SOME]
        filhos = {g: {(q['n'], q.get('p') or '') for q in cria(v)} for g, v in D['GRAFO'].items()}; fila = [(q['n'], q.get('p') or '') for q in cria(D['FASE'])]; vi = set()
        while fila:
            o, p = k = fila.pop()
            if k in vi or o not in A: continue
            vi.add(k); a = A[o]; fila += [(c, r or p) for c, r in filhos.get(a['sg'], ())]
            if not a.get('pal') or not p: continue
            if p.lower() not in N: falta[n, p] += 1; continue
            if p.lower() not in PL: PL[p.lower()] = np.asarray(ktex.ler(z.read(N[p.lower()])))[0, :, :3].tolist()
            L = []
            for s in a['P']:
                if any(cinza(s)): c = s[:50] + '@' + hashlib.md5(json.dumps(PL[p.lower()]).encode()).hexdigest()[:6]; V[c] = [s, PL[p.lower()]]; L.append(c)
                else: L.append(s)
            if L != a['P']: T[o + '|' + p] = L
        D['FASE']['tons'] = T; json.dump(D, open(F, 'w'), separators=(',', ':')); print('fase', n, 'objetos com cor da fase', len(T))
    json.dump(V, open(G + 'cores.json', 'w')); print('folhas pintadas', len(V), 'de', len({v[0] for v in V.values()}), 'sem paleta', dict(falta)); print('cinza sem paleta:', sorted(s for s in CZ if any(cinza(s)) and s not in {v[0] for v in V.values()}))
