"""Texturas .tex (KTEX) do Shank 2: 4 bytes 'KTEX', 2 zeros, mapas, formato, depois por mapa: largura, altura, passo (u16) e tamanho (u32). Formatos: 0/2 DXT, 4 sem compressao, azul primeiro (so as paletas)."""
import struct, io
from PIL import Image
def ler(b):
    assert b[:4] == b'KTEX'; _, n, f = struct.unpack_from('<HBB', b, 4); w, h, passo, tam = struct.unpack_from('<HHHI', b, 8); o = 8 + 10 * n; d = b[o:o + tam]
    if f == 4: return Image.frombuffer('RGBA', (w, h), d, 'raw', 'BGRA', 0, 1)
    k = 'DXT1' if passo <= max(1, w // 4) * 8 else 'DXT5'
    c = struct.pack('<4sIIIIIII44xII4s20xI16x', b'DDS ', 124, 0x81007, h, w, tam, 0, 1, 32, 4, k.encode(), 0x1000); return Image.open(io.BytesIO(c + d)).convert('RGBA')
