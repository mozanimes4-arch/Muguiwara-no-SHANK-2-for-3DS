"""Leitor de tabelas Lua em texto (fases, armas, camaras): so atribuicoes de tabelas, textos, numeros e booleanos."""
import re
T = re.compile(r'\s*(?:--\[\[.*?\]\]|--[^\n]*|(\[\[.*?\]\])|"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'|(-?(?:0x[0-9a-fA-F]+|\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+))|([A-Za-z_][\w.]*)|(.))', re.S)
def abre(s):
    L = []
    for m in T.finditer(s):
        a, b, c, n, i, p = m.groups()
        if a: L.append(('s', a[2:-2]))
        elif b is not None or c is not None: L.append(('s', b if b is not None else c))
        elif n: L.append(('n', float(int(n, 16)) if 'x' in n else float(n) if '.' in n or 'e' in n.lower() else int(n)))
        elif i: L.append(('i', i))
        elif p and not p.isspace(): L.append(('p', p))
    k = 0
    def val():
        nonlocal k; t, v = L[k]; k += 1
        if t in 'sn': return v
        if t == 'i': return {'true': True, 'false': False, 'nil': None}.get(v, ('$', v))
        if v == '-': return -val()
        assert v == '{', (v, L[k - 4:k + 4]); D = {}; A = []
        while L[k] != ('p', '}'):
            if L[k][0] == 'i' and L[k + 1] == ('p', '='): q = L[k][1]; k += 2; D[q] = val()
            elif L[k] == ('p', '['): k += 1; q = val(); assert L[k] == ('p', ']'); k += 2; D[q] = val()
            else: A.append(val())
            if L[k] in (('p', ','), ('p', ';')): k += 1
        k += 1
        if A and D: D['_'] = A
        return D if D else A
    G = {}
    while k < len(L):
        if L[k][0] == 'i' and k + 1 < len(L) and L[k + 1] == ('p', '='): q = L[k][1]; k += 2; G[q] = val()
        else: k += 1
    return G
