"""Lua 5.1 compilado (32 bits, numeros double): leitor, listagem e uma maquina pequena para abrir as tabelas de dados do Shank 2."""
import struct, sys
OP = 'MOVE LOADK LOADBOOL LOADNIL GETUPVAL GETGLOBAL GETTABLE SETGLOBAL SETUPVAL SETTABLE NEWTABLE SELF ADD SUB MUL DIV MOD POW UNM NOT LEN CONCAT JMP EQ LT LE TEST TESTSET CALL TAILCALL RETURN FORLOOP FORPREP TFORLOOP SETLIST CLOSE CLOSURE VARARG'.split()
class F: pass
def ler(b):
    assert b[:12] == bytes.fromhex('1b4c75615100010404040800'), b[:12].hex(); o = [12]
    def u(f): v = struct.unpack_from('<' + f, b, o[0]); o[0] += struct.calcsize('<' + f); return v[0]
    def t(): n = u('I'); v = b[o[0]:o[0] + n]; o[0] += n; return v[:-1].decode('latin1') if n else None
    def f(pai):
        p = F(); p.fonte = t() or pai; p.l0, p.l1 = u('I'), u('I'); p.nup, p.npar, p.va, p.reg = u('B'), u('B'), u('B'), u('B'); p.c = [u('I') for _ in range(u('I'))]; p.k = []
        for _ in range(u('I')): q = u('B'); p.k.append(None if q == 0 else bool(u('B')) if q == 1 else u('d') if q == 3 else t())
        p.p = [f(p.fonte) for _ in range(u('I'))]; p.lin = [u('I') for _ in range(u('I'))]; p.loc = [(t(), u('I'), u('I')) for _ in range(u('I'))]; p.upn = [t() for _ in range(u('I'))]; return p
    # o tamanho de size_t etc. ja conferido no cabecalho; o byte 11 (inteiros) e 0
    r = f(None); assert o[0] == len(b), (o[0], len(b)); return r
def lista(p, nivel=0, sai=print):
    e = '  ' * nivel; K = lambda x: repr(p.k[x - 256]) if x >= 256 else 'r%d' % x; sai(f'{e}function linhas {p.l0}-{p.l1} params {p.npar} upv {p.upn}')
    for i, c in enumerate(p.c):
        n = OP[c & 63]; A, C, B = c >> 6 & 255, c >> 14 & 511, c >> 23; Bx = c >> 14; s = Bx - 131071
        x = {'LOADK': lambda: repr(p.k[Bx]), 'GETGLOBAL': lambda: p.k[Bx], 'SETGLOBAL': lambda: p.k[Bx], 'JMP': lambda: '-> %d' % (i + 1 + s), 'FORLOOP': lambda: '-> %d' % (i + 1 + s), 'FORPREP': lambda: '-> %d' % (i + 1 + s), 'CLOSURE': lambda: 'f%d' % Bx, 'SELF': lambda: f'r{B} {K(C)}', 'GETTABLE': lambda: f'r{B}[{K(C)}]', 'SETTABLE': lambda: f'[{K(B)}] = {K(C)}'}.get(n, lambda: f'{K(B)} {K(C)}')()
        sai(f'{e}{i:4d} {n:9s} r{A} {x}')
    for i, q in enumerate(p.p): sai(f'{e}-- f{i}'); lista(q, nivel + 1, sai)
class Fun:
    def __init__(s, p): s.p = p
    def __repr__(s): return '<funcao %d-%d>' % (s.p.l0, s.p.l1)
def corre(p, G):   # so o que as tabelas de dados usam; qualquer outra instrucao para com erro
    r = [None] * (p.reg + 2); K = lambda x: p.k[x - 256] if x >= 256 else r[x]; i = 0; topo = 0
    def idx(k): return int(k) if isinstance(k, float) and k == int(k) else k
    while True:
        c = p.c[i]; i += 1; n = OP[c & 63]; A, C, B = c >> 6 & 255, c >> 14 & 511, c >> 23; Bx = c >> 14; sB = Bx - 131071
        if n == 'LOADK': r[A] = p.k[Bx]
        elif n == 'MOVE': r[A] = r[B]
        elif n == 'LOADBOOL': r[A] = bool(B); i += C
        elif n == 'LOADNIL':
            for j in range(A, B + 1): r[j] = None
        elif n == 'NEWTABLE': r[A] = {}
        elif n == 'SETTABLE':
            v = K(C)
            if v is not None: r[A][idx(K(B))] = v
        elif n == 'GETTABLE': t = r[B]; r[A] = t.get(idx(K(C))) if isinstance(t, dict) else None
        elif n == 'GETGLOBAL': r[A] = G.get(p.k[Bx])
        elif n == 'SETGLOBAL': G[p.k[Bx]] = r[A]
        elif n == 'SETLIST':
            if C == 0: C = p.c[i]; i += 1
            q = B or topo - A - 1
            for j in range(1, q + 1): r[A][(C - 1) * 50 + j] = r[A + j]
        elif n == 'CLOSURE': r[A] = Fun(p.p[Bx]); i += p.p[Bx].nup
        elif n == 'UNM': r[A] = -r[B]
        elif n in ('ADD', 'SUB', 'MUL', 'DIV'): a, b = K(B), K(C); r[A] = a + b if n == 'ADD' else a - b if n == 'SUB' else a * b if n == 'MUL' else a / b
        elif n == 'JMP': i += sB
        elif n == 'TEST':
            if bool(r[A] is not None and r[A] is not False) != bool(C): i += 1
        elif n == 'CALL' and callable(r[A]):
            v = r[A](*r[A + 1:A + B]); r[A] = v; topo = A + 1
        elif n == 'RETURN': return r[A:A + B - 1] if B > 1 else []
        else: raise ValueError('%s na instrucao %d (linha %d)' % (n, i - 1, p.lin[i - 1] if p.lin else 0))
def limpa(v):   # tabela 1..n vira lista; tira a informacao de depuracao
    if not isinstance(v, dict): return int(v) if isinstance(v, float) and v == int(v) else v
    v = {k: limpa(x) for k, x in v.items() if k != 'debuginfo'}
    return [v[k] for k in range(1, len(v) + 1)] if v and all(isinstance(k, int) for k in v) and set(v) == set(range(1, len(v) + 1)) else v
def abre(caminho): G = {}; corre(ler(open(caminho, 'rb').read()), G); return {k: limpa(v) for k, v in G.items()}
if __name__ == '__main__': lista(ler(open(sys.argv[1], 'rb').read()))
