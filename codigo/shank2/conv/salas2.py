"""Shank 2: as salas de cada fase (parte final do .slev). Dentro de um retangulo, uma camada muda de transparencia e de cor; as bordas fazem a passagem.
salas(caminho .slev) -> [[camada, x0, y0, x1, y1, ix0, iy0, ix1, iy1, alfa, r, g, b], ...]; geometrias(...) -> zonas com efeito de imagem"""
import os, sys, struct
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import slev2
CAM, ALF, VM, VD, AZ = 0x337ab3a7, 0xad5948e2, 0xc666b37a, 0xc6e443ec, 0xa1d69031; ORD = {}
def ler(p):
    r = slev2.parse(p); b = r['b']; o = r['o'] + 17; n, = struct.unpack_from('<I', b, o); o += 8 + 8 * n; G = []; S = []
    for _ in range(2):
        n, = struct.unpack_from('<I', b, o); o += 4
        for _ in range(n): m, = struct.unpack_from('<I', b, o + 16); o += 20 + 4 * m
    n, = struct.unpack_from('<I', b, o); o += 4
    for _ in range(n):
        q = b[o]; nm = b[o + 1:o + 1 + q].decode(); o += 1 + q; q = b[o]; f = b[o + 1:o + 1 + q].decode(); o += 1 + q; nv, = struct.unpack_from('<I', b, o + 8); o += 12
        V = struct.unpack_from('<%df' % (2 * nv), b, o); o += 8 * nv + 8; G.append([nm, f, [[*V[i:i + 6]] for i in range(0, 2 * nv, 6)]])
    o += 12
    def par(o):
        n, = struct.unpack_from('<I', b, o); assert 0 < n < 20, (o, n); L = {}; o += 4
        for i in range(n):
            h, t, f = struct.unpack_from('<IIf', b, o); assert t == 2, (o, t, hex(h)); L[h] = f; o += 12; ORD[h] = ORD.get(h, 0) + 1
        g = lambda h, d: L.get(h, d); return (int(g(CAM, 0)), g(0x86407a56, 0), g(ALF, 1), g(VM, 1), g(VD, 1), g(AZ, 1)), o
    while o + 24 <= len(b):
        t0, t = struct.unpack_from('<II', b, o)
        if t0 != 1 or t not in (1, 2): break
        y0, x0, x1, y1 = struct.unpack_from('<4i', b, o + 8); o += 24
        if t == 1: v, o = par(o); S.append(dict(r=[x0, y0, x1, y1], i=[x0, y0, x1, y1], v=v, borda=None)); continue
        n, = struct.unpack_from('<I', b, o); o += 4; C = None; E = []
        for _ in range(n):
            k, a, c, d, e = struct.unpack_from('<I4i', b, o); o += 20
            if k == 1: v, o = par(o); C = ([c, a, d, e], v)
            else:
                for _ in range(4): w, o = par(o); E.append(w)
        if C is None: C = ([x0, y0, x1, y1], E[-1])
        S.append(dict(r=[x0, y0, x1, y1], i=C[0], v=C[1], borda=sorted(set(E))))
    return G, S, len(b) - o
def salas(p):   # no formato dos tons do motor; a camada 0 sao as figuras, e vem repetida por tipo de figura
    T = []; vi = set()
    for q in ler(p)[1]:
        v = q['v']; k = (v[0], *q['r']) if v[0] == 0 else None
        if k in vi or all(abs(x - 1) < .01 for x in v[2:]): continue
        if k: vi.add(k)
        T.append(dict(c=v[0], f=q['r'], d=q['i'], v=[1, 1, 1, *[round(x, 3) for x in v[2:]], 0]))
    return T
def grava(J):   # niveis.json: marca as camadas que somem ou escurecem, para o cenario.py as separar em grupos
    import json, lista; N = json.load(open(AQ + '/niveis.json'))
    for n in range(1, 9):
        FN, F = lista.fase(n); S = salas(f'{J}/data-pc/levels/{FN}/{FN}.slev'); so = {q['id'] for q in lista.todos(F) if str(q.get('Type')).lower() == 'pegeffectaction' and q.get('category') == 'levellayer' and str(q.get('filename')).lower().startswith('fadeout')}; T = {}
        for c in N[str(n)]['camadas']:
            m = [[*t['f'], *t['v'][3:7]] for t in S if t['c'] == c['id'] and (t['v'][3] < .99 or min(t['v'][4:7]) < .6 or max(t['v'][4:7]) > 1.8)]; c['muda'] = json.dumps([m, c['id'] if c['id'] in so else 0]) if m or c['id'] in so else ''; T.setdefault(c['muda'], []).append(c['id'])
        N[str(n)]['salas'] = S; print(n, 'salas', len(S), 'somem por aviso', sorted(so), 'conjuntos', [v for k, v in T.items() if k])
    json.dump(N, open(AQ + '/niveis.json', 'w'))
if __name__ == '__main__' and '--ver' not in sys.argv: grava(sys.argv[1])
elif __name__ == '__main__':
    import json, collections
    for n in range(1, 9):
        FN = json.load(open(os.path.dirname(os.path.abspath(__file__)) + f'/../estudo/f{n}.json'))['fase']; G, S, resto = ler(f'{sys.argv[1]}/data-pc/levels/{FN}/{FN}.slev'); print(n, 'salas', len(S), 'resto', resto, 'zonas', [(g[0], g[1]) for g in G])
        C = collections.defaultdict(list); [C[s['v'][0]].append((round(s['v'][2], 2), *[round(q, 2) for q in s['v'][3:]])) for s in S]
        for c in sorted(C): print('   ', c, len(C[c]), collections.Counter(C[c]).most_common(5))
    print({hex(h): n for h, n in ORD.items()})
