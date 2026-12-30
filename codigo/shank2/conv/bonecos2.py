"""Shank 2: folhas de pecas e animacoes dos objetos da fase, no formato do nosso motor. bonecos2.py <jogo> <fase1.json> <console>"""
import sys, os, json, zipfile, math, io, base64, struct, collections, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import canim3, ktex
from PIL import Image
J, FJ, CONS = sys.argv[1:4] if len(sys.argv) > 3 else os.environ['BON2'].split('|'); R = AQ + '/../estudo/regras/attributes/'; G = AQ + '/../gerado/'; os.environ['BON2'] = '|'.join((J, FJ, CONS)); os.makedirs(G + 'personagens/pecas', exist_ok=True); D = json.load(open(FJ)); Z = {f[:-4].lower(): f for f in os.listdir(J + '/data-pc/canims')}
MAIS = {'shank': ['shank_build_new', 'shank_weapon_source'], 'corina': ['corina_build', 'corina_weapon_source']}; falta = collections.Counter(); INFO = {}
def fontes(o):
    a = json.load(open(R + o + '.json', encoding='utf-8'))['Attributes']; v = next(c for c in a['components'] if c['componenttype'] == 'viz'); L = []
    for s in MAIS.get(o, []) + list(v.get('sources', [])) + list(v.get('noloadsources', []) if o != 'shank' else []):
        s = s.lower()
        if s not in Z: falta[s] += 1
        elif s not in L: L.append(s)
    return v['animnode'], L
def interp(a, b, t): return [u + ((v - u + math.pi) % (2 * math.pi) - math.pi if j < 2 else v - u) * t for j, (u, v) in enumerate(zip(a, b))]
COMP = {}   # quadros de cada simbolo ou animacao interna, por nome (o da propria fonte ganha)
def quadro_de(e, q, nome):   # modo da peca: 0 em ciclo, 1 toca uma vez, 2 quadro fixo
    if e[5][2] == 2: return e[3]
    n = COMP.get(nome.lower(), 1); f = e[3] + q - e[0]; return f % n if e[5][2] == 0 else min(f, max(n - 1, e[3]))
def quadros(a, ini, fim, no):
    M, F, Y, C, K, S, ix = [], [], [], [], {}, [], {}
    H = [sorted(c[3], key=lambda e: e[0]) for c in reversed(a['camadas'])]; P = [0] * len(H)
    for q in range(ini, fim):
        n0 = len(M)
        for ci, E in enumerate(H):
            while P[ci] < len(E) and E[P[ci]][0] + E[P[ci]][1] <= q: P[ci] += 1
            if P[ci] >= len(E): continue
            e = E[P[ci]]
            if not e[0] <= q: continue
            m = e[4]; n = E[P[ci] + 1] if P[ci] + 1 < len(E) else None; al = e[6][0]
            if e[5][1] and n and n[0] == e[0] + e[1] and e[1]: t = (q - e[0]) / e[1]; m = interp(m, n[4], t); al = al + (n[6][0] - al) * t
            kx, ky, sx, sy, x, y = m; s = canim3_h(a['nomes'][e[2]])
            if al != 127: K[str(len(M))] = bytes([100, 100, 100, max(0, min(100, round(al / 1.27))), 0, 0, 0, 0]).hex()
            if s not in ix: ix[s] = len(S); S.append(s)
            M.append((math.cos(ky) * sx, -math.sin(kx) * sy, x, math.sin(ky) * sx, math.cos(kx) * sy, y)); F.append(quadro_de(e, q, a['nomes'][e[2]])); Y.append(ix[s])
        C.append(len(M) - n0)
    return dict(c=C, s=S, M=np.array(M, '<f4').reshape(-1, 6), f=np.array(F, '<u2'), y=np.array(Y, '<u2'), k=K)
def canim3_h(s):
    h = 0
    for c in s.lower().encode('latin1', 'replace'): h = (c + (h << 6) + (h << 16) - h) & 0xffffffff
    return h
def abre(s):
    z = zipfile.ZipFile(f'{J}/data-pc/canims/{Z[s]}'); N = z.namelist(); A, S = canim3.ler(z.read(next(n for n in N if n.endswith('.canim')))); return z, N, A, S
comp = lambda A, S: {**{n.lower(): max([c[2] for c in a['camadas']] + [1]) for n, a in A.items()}, **{n.lower(): max([q[0] + q[1] for q in v['q']] + [1]) for n, v in S.items()}}
def fonte(a):   # uma fonte: animacoes e pecas
    s, nos, FQ, TC = a; PE = []
    z, N, A, S = abre(s); L = []; COMP.clear(); COMP.update(TC); COMP.update(comp(A, S)); A_ = {k.lower(): v for k, v in A.items()}
    quer = set(FQ.get(s, ())); pilha = list(quer)      # as animacoes pedidas e as que estao dentro delas
    while pilha:
        for x in (A_[pilha.pop()]['nomes'] if pilha[-1] in A_ else (pilha.pop(), [])[1]):
            if x.lower() in A_ and x.lower() not in quer: quer.add(x.lower()); pilha.append(x.lower())
    for n, a in A.items():
        if s in FQ and not nos.get(s) and n.lower() not in quer and FQ.get(s, set()) & {k.lower() for k in A}: continue
        dur = max([c[2] for c in a['camadas']] + [1]); et = sorted(a['etiquetas'], key=lambda e: e[1]) or [('', 0)]; princ = n.lower() in nos.get(s, ()) or len(A) == 1
        for i, (nome, ini) in enumerate(et):
            fim = et[i + 1][1] if i + 1 < len(et) else dur; q = quadros(a, ini, max(fim, ini + 1), n); L.append(dict(n=(nome if princ and nome else n + ('/' + nome if nome else '')).lower(), fps=float(a['fps'] or 30), **q))
        if n not in S and not princ: L.append(dict(n=n.lower(), fps=float(a['fps'] or 30), **quadros(a, 0, dur, n)))
    for n, v in S.items():      # efeitos guardados so como simbolo animado: um quadro da peca por quadro
        if n.lower() in FQ.get(s, ()) and n.lower() not in {k.lower() for k in A} and v['q']:
            nq = max(q[0] + max(1, q[1]) for q in v['q']); L.append(dict(n=n.lower(), fps=float(v['fps'] or 30), c=[1] * nq, s=[canim3_h(n)], M=np.tile(np.array([1, 0, 0, 0, 1, 0], '<f4'), (nq, 1)), f=np.arange(nq, dtype='<u2'), y=np.zeros(nq, '<u2'), k={}))
    if S:
        B = canim3.banco(z.read(next(n for n in N if n.endswith('.bank')))); T = {n.split('/')[-1]: n for n in N if n.endswith('.tex')}; fo = sorted({B[q[2]][0] for v in S.values() for q in v['q'] if q[2] in B}); im = []
        for f in fo: b = io.BytesIO(); ktex.ler(z.read(T[f])).save(b, 'PNG', compress_level=1); im.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
        sim = []
        for n, v in S.items():
            Q = []; ult = max([q[0] + q[1] for q in v['q']] + [0]); por = {}
            for q in v['q']:
                if q[2] not in B: continue
                f, x, y, w, h = B[q[2]]; r = [[fo.index(f), round(x), round(y), max(1, round(w)), max(1, round(h))], w, 0, q[5], 0, h, q[6]]
                for k in range(q[0], q[0] + max(1, q[1])): por[k] = r
            sim.append([n, canim3_h(n), [por.get(k) for k in range(ult)]])
        json.dump(dict(im=im, sim=sim), open(G + f'personagens/pecas/{s}.js', 'w')); PE.append(s)
    return s, L, bool(PE)
if __name__ == '__main__':
    OB = {o: fontes(o) for o in D['objetos'] + D.get('mais', [])}; nos = collections.defaultdict(set); [nos[s].add(n.lower()) for n, L in OB.values() for s in L]; AN = {}; PE = []
    FX = json.load(open(G + 'efeitos.json')); FQ = {}
    for v in FX.values():
        for a in v['a']: FQ.setdefault(a[0], set()).add(a[2]); nos[a[1]]
    for s in FQ: nos[s]
    TC = {}
    for s in sorted(nos):
        _, _, _, S = abre(s)
        for n, k in comp({}, S).items(): TC[n] = max(TC.get(n, 1), k)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex:
        for s, L, tem in ex.map(fonte, [(s, nos, FQ, TC) for s in sorted(nos)], chunksize=4):
            if L: AN[s] = L
            if tem: PE.append(s)
    if os.path.exists(G + 'cores.json'):      # as mesmas folhas com a paleta de cada fase
        import cores2
        for c, (s, pal) in json.load(open(G + 'cores.json')).items():
            if s in PE: json.dump(cores2.pinta(s, pal), open(G + f'personagens/pecas/{c}.js', 'w')); PE.append(c)
    json.dump({'1': dict(p=PE, a=sorted(AN)), 'fixo': dict(p=[], a=[]), 'dupla': dict(p=[], a=[])}, open(AQ + '/elenco.json', 'w'))
    json.dump({o: dict(no=n, p=[s for s in L if s in PE], a=[s for s in L if s in AN]) for o, (n, L) in OB.items()}, open(G + 'bonecos.json', 'w'))
    if os.environ.get('SO_LISTA'): sys.exit()      # primeiras voltas: so as listas
    nos = dict(nos); import personagens as P; P.P0 = G + 'personagens/'; P.SAI = G; i = P.grava_anims(AN); S = P.escalas(AN); v, _ = P.pecas(CONS, S)
    print('fontes', len(nos), 'folhas', len(PE), 'animacoes', sum(len(l) for l in AN.values()), 'MB abertas', round(sum(i.values()) / 1e6, 1), '| pecas MB', round(sum(v.values()) / 1e6, 1), sorted(((round(b / 1e6, 2), a) for a, b in v.items()), reverse=True)[:8]); print('sem ficheiro', dict(falta))
