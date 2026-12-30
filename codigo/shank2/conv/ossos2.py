"""ossos2.py <jogo> <pasta com d1..d8.json>: gerado/ossos.json, a posicao das pecas de onde saem balas e clarões, so nas animacoes que as usam.
{animacao: [{b: peca, f: fonte, k: [t, x, y, angulo, 1 ou -1 (peca virada), ...]}]}   (correr depois do dados2.py; o bin2.js junta-o ao dados.bin)"""
import sys, os, json, math, collections
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; J, DD = sys.argv[1:3]; G = AQ + '/../gerado/'; BO = json.load(open(G + 'bonecos.json')); sys.argv = ['x', J, AQ + '/../estudo/f1.json', '3ds']; import bonecos2 as b2
quer = collections.defaultdict(set); NAO = {'swap_melee_lrg', 'shiv', 'cst', 'med_hed'}   # tochas, faiscas e quedas: ja seguem o boneco
def pecas(o, G_, visto):   # pecas usadas a partir daqui, seguindo as acoes comuns
    r = set()
    if isinstance(o, dict):
        if o.get('a') in (6, 11) and o.get('b') and o['b'] not in NAO: r.add(o['b'])
        if o.get('a') == 5 and o['n'] not in visto: visto.add(o['n']); r |= pecas(G_['A'].get(o['n']), G_, visto)
        for v in o.values(): r |= pecas(v, G_, visto)
    elif isinstance(o, list):
        for v in o: r |= pecas(v, G_, visto)
    return r
FG = collections.defaultdict(set)
for n in range(1, 9):
    d = json.load(open(f'{DD}/d{n}.json'))
    for o, A in d['ATRIB'].items():
        for f in BO.get(o, {}).get('a', []): FG[A['sg']].add(f)
    for g, G_ in d['GRAFO'].items():
        segue = {p for p in ('swap_range_sml', 'whole', 'gun', 'flamethrower') if f'"b": "{p}", "f": true' in json.dumps(G_)}
        for s in G_['E'].values():
            P = pecas(s, G_, set()) | (segue if {'aiming', 'aimer', 'ranged'} & set(s.get('g') or []) else set())
            if P:
                for a in {s.get('an'), *[x.get('an') for x in s.get('sb') or []]}:
                    if a: quer[a] |= {(g, p) for p in P}
O = {}; falta = collections.Counter()
for f in sorted({f for v in FG.values() for f in v}):
    try: _, _, A, _ = b2.abre(f)
    except Exception as e: falta['fonte ' + f] += 1; continue
    for a in A.values():
        et = sorted(a['etiquetas'], key=lambda e: e[1]); fim = max([c[2] for c in a['camadas']] + [1]); nm = [x.lower() for x in a['nomes']]
        for j, (n, i) in enumerate(et):
            n = n.lower(); P = {p for g, p in quer.get(n, ()) if f in FG[g]}; z = et[j + 1][1] if j + 1 < len(et) else fim
            for p in sorted(P):
                b, k = p.split('#')[0], int(p[-1]) if '#' in p else 0; K = []
                for q in range(i, max(z, i + 1)):
                    H = [(e, c[3][x + 1] if x + 1 < len(c[3]) else None) for c in a['camadas'] for x, e in enumerate(c[3]) if e[0] <= q < e[0] + max(1, e[1]) and nm[e[2]] == b]
                    if len(H) <= k: continue
                    e, nx = H[k]; m = e[4]
                    if e[5][1] and nx and nx[0] == e[0] + e[1] and e[1]: m = b2.interp(m, nx[4], (q - e[0]) / e[1])
                    kx, ky, sx, sy, x, y = m; v = [round(x), round(y), round(math.atan2(math.sin(ky), math.cos(ky)), 2), -1 if math.cos(kx - ky) * sy * sx < 0 else 1]
                    if not K or abs(K[-1][1] - v[0]) > 5 or abs(K[-1][2] - v[1]) > 5 or abs(K[-1][3] - v[2]) > .06 or K[-1][4] != v[3]: K.append([round((q - i) / a['fps'], 3), *v])
                if K: O.setdefault(n, []).append(dict(b=p, f=f, k=[w for v in K for w in v]))
                else: falta[p] += 1
for L in O.values():
    if len({q['f'] for q in L}) == 1: [q.pop('f') for q in L]
json.dump(O, open(G + 'ossos.json', 'w'), separators=(',', ':')); print('animacoes', len(O), 'pecas', collections.Counter(q['b'] for L in O.values() for q in L).most_common(), 'KB', os.path.getsize(G + 'ossos.json') >> 10); print('sem peca na animacao', dict(falta))
