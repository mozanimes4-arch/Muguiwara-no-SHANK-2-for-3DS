"""Leitor do .slev do Shank 2 (versao 12): segmentos de chao e parede. Segmento: 4 float, u8, u32 n, n x u32 (etiquetas)."""
import struct
def parse(p):
    b = open(p, 'rb').read(); assert b[:4] == b'LVEL'; ver, n1, n2, ns = struct.unpack_from('<IIII', b, 4); o = 20; S = []
    for _ in range(ns):
        x1, y1, x2, y2, f, n = struct.unpack_from('<4fBI', b, o); o += 21; assert n < 50, (o, n); S.append(dict(p=(x1, y1, x2, y2), f=f, t=struct.unpack_from('<%dI' % n, b, o))); o += 4 * n
    return dict(ver=ver, n1=n1, n2=n2, segs=S, o=o, b=b)
