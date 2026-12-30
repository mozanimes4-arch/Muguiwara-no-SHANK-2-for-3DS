"""Leitor do .vlev do Shank 2 (versao 14): camadas e mosaicos. So aceita se todas as camadas baterem certo."""
import struct
def parse(path):
    b = open(path, 'rb').read(); assert b[:4] == b'LVEL'; ver, n1, n2, nl = struct.unpack_from('<IIII', b, 4); o = 20; L = []
    def cabeca(o):   # w h id z loop | bloco extra | f2 paleta f3 | id outra vez, lados do mosaico
        if o + 40 > len(b): return None
        w, h, lid, z = struct.unpack_from('<IIif', b, o)
        if not (0 < w < 1 << 20 and 0 < h < 1 << 20 and -200 < lid < 200): return None
        for ex in range(0, 40):
            q = o + 17 + ex + 6
            if q + 16 > len(b): return None
            i2, tw, th, n = struct.unpack_from('<iffI', b, q)
            if i2 == lid and 8 <= tw <= 1 << 18 and 8 <= th <= 1 << 18 and n < 1 << 16: return w, h, lid, z, b[o + 16], b[o + 17:o + 17 + ex], q
    for i in range(nl):
        for pula in range(0, 80):   # as camadas deslizantes deixam um bloco depois dos mosaicos
            c = cabeca(o + pula)
            if c: break
        else: raise ValueError('camada %d em %d: %s' % (i, o, b[o:o + 60].hex(' ')))
        if L: L[-1]['depois'] = b[o:o + pula]
        w, h, lid, z, loop, ex, o = c; f2, pal, f3 = struct.unpack_from('<BIB', b, o - 6)
        _, tw, th, n = struct.unpack_from('<iffI', b, o); o += 16; T = []
        for k in range(n):
            q = b[o]; nome = b[o + 1:o + 1 + q].decode('latin1'); o += 1 + q; hs, x, y, c, r = struct.unpack_from('<IIIII', b, o); o += 20; T.append(dict(name=nome.split('/')[-1], x=x, y=y))
        while o + 36 <= len(b):   # camada deslizante: mais grupos de mosaicos com a mesma identificacao
            i2, a2, b2, n = struct.unpack_from('<iffI', b, o + 20)
            if i2 != lid or a2 != tw or b2 != th or not n or n > 1 << 16 or cabeca(o): break
            o += 36; g = len(T)
            for k in range(n):
                q = b[o]; nome = b[o + 1:o + 1 + q].decode('latin1'); o += 1 + q; hs, x, y, c, r = struct.unpack_from('<IIIII', b, o); o += 20; T.append(dict(name=nome.split('/')[-1], x=x, y=y, grupo=g))
        L.append(dict(id=lid, w=w, h=h, z=z, loop=loop, extra=ex, f2=f2, f3=f3, pal=pal, tw=tw, th=th, tiles=T))
    return dict(ver=ver, n1=n1, n2=n2, layers=L, end=o, size=len(b), b=b)
if __name__ == '__main__':
    import sys, glob, os
    for p in sorted(glob.glob(sys.argv[1] + '/data-pc/levels/*/*.vlev')):
        try: r = parse(p); print(os.path.basename(p), 'camadas', len(r['layers']), 'mosaicos', sum(len(l['tiles']) for l in r['layers']), 'fim', r['end'], 'de', r['size'], 'resto', r['b'][r['end']:r['end'] + 24].hex(' ')); 
        except Exception as e: print(os.path.basename(p), 'FALHA', type(e).__name__, str(e)[:260])
