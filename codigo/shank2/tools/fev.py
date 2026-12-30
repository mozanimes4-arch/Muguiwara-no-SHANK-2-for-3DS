"""shank.fev (Shank 2, versao 0x45): textos, definicoes de som e eventos."""
import os, struct, sys, re
b = open(sys.argv[1] if len(sys.argv) > 1 else os.environ['JOGO'] + '/data-pc/bootstrap/sound/shank.fev', 'rb').read(); U = lambda o: struct.unpack_from('<I', b, o)[0]
i = b.find(b'STRR') + 8; n = U(i); off = [U(i + 4 + 4 * k) for k in range(n)]; base = i + 4 + 4 * n; S = [b[base + x:b.index(b'\0', base + x)].decode('latin1') for x in off]
def defs(o, m):   # definicoes: nome, propriedades, ondas (caminho, banco, indice, ms, peso)
    R = []
    for _ in range(m):
        nm, pr, c = U(o), U(o + 4), U(o + 8); o += 12; W = []
        for _ in range(c):
            t = U(o)
            if t: W.append(None); o += 8; continue
            w, l = U(o + 4), U(o + 8); s = b[o + 12:o + 12 + l - 1].decode('latin1'); o += 12 + l; W.append((s, U(o), U(o + 4), U(o + 8), w)); o += 12
        R.append((S[nm], pr, W))
    return R, o
o = b.find(b'effects/attacks/pistol/ATK_PistolShoot_V3.wav') - 24; assert U(o - 4) == 824, U(o - 4); D, fimD = defs(o, 824)
# eventos: tipo 8/16, nome, guid; o grupo e o registo de nome mais proximo antes dele
EV = []
for q in range(1800, o - 60):
    if U(q) in (8, 16) and 0 < U(q + 4) < n and 0 <= struct.unpack_from('<f', b, q + 24)[0] <= 2 and U(q + 8) > 65536 and U(q + 16) > 65536 and U(q + 40) in (128, 0, 64, 200, 100, 256, 1, 50, 10) or 0: EV.append((q, S[U(q + 4)], U(q)))
def sons(a, z, F=set()):   # camadas: flags u16, prioridade -1, parametro u16, n sons u16, n envelopes u16, sons de 58 bytes
    out = []; q = a + 100
    while q < z - 12:
        fl, pr, pa, ns, ne = struct.unpack_from('<HhHHH', b, q)
        if pr == -1 and fl < 64 and 0 < ns < 40 and ne < 20 and q + 10 + 58 * ns <= z + 60:
            L = [struct.unpack_from('<Hff', b, q + 10 + 58 * i) for i in range(ns)]
            if all(d < len(D) and -.01 <= s <= 1.01 and 0 <= l <= 1.01 for d, s, l in L): out.append(L); q += 10 + 58 * ns; continue
        q += 2 if (q - a) % 2 == 0 else 1
    return out
def ev_sons(i):
    a = EV[i][0]
    if EV[i][2] == 16: q = struct.unpack_from('<H', b, a + 172)[0]; return [[(q, 0, 1)]] if q < len(D) else []
    z = EV[i + 1][0] if i + 1 < len(EV) else o; return sons(a, z) or sons(a + 1, z)
