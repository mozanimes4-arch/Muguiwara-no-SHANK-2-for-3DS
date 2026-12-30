"""FSB5 (MPEG) e FSB4: indice -> tramas MP3."""
import struct
FQ = {1: 8000, 2: 11000, 3: 11025, 4: 16000, 5: 22050, 6: 24000, 7: 32000, 8: 44100, 9: 48000}
def abre(p):
    b = open(p, 'rb').read(); assert b[:4] == b'FSB5'; ver, n, sh, nm, ds, mo = struct.unpack_from('<6I', b, 4); h = 64 if ver == 0 else 60; o = h; R = []
    for _ in range(n):
        v = struct.unpack_from('<Q', b, o)[0]; o += 8; mais = v & 1; fr = FQ.get(v >> 1 & 15, 44100); ch = (v >> 5 & 1) + 1; pos = (v >> 6 & 0xfffffff) * 16; am = v >> 34; laco = None
        while mais:
            c = struct.unpack_from('<I', b, o)[0]; o += 4; mais = c & 1; t = c >> 1 & 0xffffff; k = c >> 25 & 127; t = c >> 1 & 0xffffff
            if k == 1: ch = b[o]
            if k == 2: fr = struct.unpack_from('<I', b, o)[0]
            if k == 3: laco = struct.unpack_from('<2I', b, o)
            o += t
        R.append([pos, fr, ch, am, laco])
    D = h + sh + nm; P = [r[0] for r in R] + [ds]
    return b, D, [dict(a=D + r[0], z=D + P[i + 1], fr=r[1], ch=r[2], am=r[3], laco=r[4]) for i, r in enumerate(R)]
BR = {1: [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320], 2: [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]}; FR = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}
def tramas(d):
    L = []; i = 0
    while i + 4 <= len(d):
        if d[i] != 0xFF or (d[i + 1] & 0xE0) != 0xE0: i += 1; continue
        ver = (d[i + 1] >> 3) & 3; lay = (d[i + 1] >> 1) & 3; bri = d[i + 2] >> 4; fri = (d[i + 2] >> 2) & 3; pad = (d[i + 2] >> 1) & 1
        if lay != 1 or bri in (0, 15) or fri == 3 or ver == 1: i += 1; continue
        m = (144 if ver == 3 else 72) * BR[1 if ver == 3 else 2][bri] * 1000 // FR[ver][fri] + pad; L.append(d[i:i + m]); i += m
    return L
