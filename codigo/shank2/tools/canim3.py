"""Leitor do .canim do Shank 2 (versao 12) e do .tex.bank. Animacao: etiquetas, camadas e quadros-chave; simbolo: quadros com um recorte da folha.
ler(bytes) -> (animacoes, simbolos); so aceita se acabar no ultimo byte."""
import struct
class L:
    def __init__(s, b): s.b = b; s.o = 0
    def u(s, f): v = struct.unpack_from('<' + f, s.b, s.o); s.o += struct.calcsize('<' + f); return v if len(v) > 1 else v[0]
    def t(s):
        n = s.u('I')
        if n > 300 or s.o + n > len(s.b): raise ValueError('texto em %d' % s.o)
        v = s.b[s.o:s.o + n]; s.o += n; return v.decode('latin1')
def ler(b):
    r = L(b); assert b[:4] == b'ANIM'; r.o = 4; ver, na, ns = r.u('IHH'); A = {}; S = {}
    for _ in range(na):
        nome = r.t(); fps = r.u('B'); ne, nc, nt, nn = r.u('HHIH'); nomes = [r.t() for _ in range(nn)]; et = [(r.t(), r.u('H')) for _ in range(ne)]; C = []; tot = 0
        for _ in range(nc):
            cn = r.t(); f = (r.t(), r.u('B')); dur, k = r.u('HH'); E = []; tot += k
            for _ in range(k):
                ini, d, sy, q = r.u('HHHH'); m = r.u('6f'); fl = r.u('3B'); cor = r.u('4B'); cor2 = r.u('4B'); E.append((ini, d, sy, q, m, fl, cor, cor2))
            C.append((cn, f, dur, E))
        if tot != nt: raise ValueError('quadros-chave %d de %d' % (tot, nt))
        A[nome] = dict(fps=fps, nomes=nomes, etiquetas=et, camadas=C)
    for _ in range(ns):
        nome = r.t(); fps = r.u('B'); n = r.u('H'); S[nome] = dict(fps=fps, q=[(*r.u('HH'), r.t(), *r.u('4f')) for _ in range(n)])
    if r.o != len(b): raise ValueError('sobram %d de %d' % (len(b) - r.o, len(b)))
    return A, S
def banco(b):   # nome do recorte -> (folha, x, y, l, a)
    r = L(b); r.u('II'); R = {}
    for _ in range(r.u('I')): r.t(); r.t(); r.u('2f')
    for _ in range(r.u('I')):
        r.t()
        for _ in range(r.u('I')): n = r.t(); R[n] = (r.t(), *r.u('4f'))
    if r.o != len(b): raise ValueError('banco: sobram %d' % (len(b) - r.o))
    return R
if __name__ == '__main__':
    import sys, glob, os, zipfile, collections
    ok = 0; F = []; na = ns = 0; V = collections.Counter()
    for p in sorted(glob.glob(sys.argv[1] + '/data-pc/canims/*.zip')):
        z = zipfile.ZipFile(p)
        for n in z.namelist():
            if n.endswith('.canim'):
                b = z.read(n); V[b[4]] += 1
                try: A, S = ler(b); ok += 1; na += sum(len(a['etiquetas']) for a in A.values()); ns += len(S)
                except Exception as e: F.append((os.path.basename(p), len(b), str(e)[:80]))
    print('lidos', ok, 'falhas', len(F), 'animacoes', na, 'simbolos', ns, 'versoes', dict(V)); print(F[:12])
