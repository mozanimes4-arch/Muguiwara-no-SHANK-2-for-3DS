"""Shank 2: tela de baixo (320x240, pt e en), icones e imagem do banner, da arte original. baixo2.py <dados> <pasta do motor>"""
import sys, os, numpy as np; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../tools']; import ktex
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = os.environ['JOGO'] + '/data-pc/textures/ui/'; le = lambda n: ktex.ler(open(T + n + '.tex', 'rb').read()).convert('RGBA'); E = 4
fundo, logo, quem = le('titlescreen'), le('logo1'), le('skin/portraits_shank'); logo = logo.crop(logo.getbbox())
def fonte(n, t): return ImageFont.truetype(os.environ.get('SystemRoot', 'C:/Windows') + '/Fonts/' + n, t * E)
def cabe(im, l, a): f = min(l / im.width, a / im.height); return im.convert('RGBa').resize((round(im.width * f), round(im.height * f)), Image.LANCZOS).convert('RGBA')
TX = {'pt': [('B', 'Pular'), ('Y', 'Faca (cima + Y lança ao ar)'), ('X', 'Arma pesada'), ('A', 'Agarrar; com ! contra-ataque'), ('R', 'Facas de arremesso'), ('L', 'Apanhar, usar, saltar em cima'), ('ZR', 'Esquivar (ou alavanca C)'), ('ZL', 'Granada (ou SELECT)')],
      'en': [('B', 'Jump'), ('Y', 'Knife (up + Y launches)'), ('X', 'Heavy weapon'), ('A', 'Grab; on ! counter'), ('R', 'Throwing knives'), ('L', 'Pick up, use, pounce'), ('ZR', 'Dodge (or C-stick)'), ('ZL', 'Grenade (or SELECT)')]}
PE = {'pt': 'START: pausa     Toque nesta tela: imagem nítida ou normal', 'en': 'START: pause     Touch this screen: sharp or normal image'}
for l in TX:
    b = fundo.crop((150, 0, 1110, 720)).resize((320 * E, 240 * E), Image.LANCZOS).convert('RGBA'); d = ImageDraw.Draw(b); d.rectangle((40 * E, 40 * E, 280 * E, 232 * E), fill=(16, 15, 13, 255)); b = Image.blend(b.filter(ImageFilter.GaussianBlur(14 * E)), Image.new('RGBA', b.size, (10, 8, 7, 255)), .25); d = ImageDraw.Draw(b)
    q = cabe(quem, 190 * E, 214 * E); s = Image.new('RGBA', q.size, (0, 0, 0, 0)); q = Image.blend(s, q, .5); b.alpha_composite(q, (320 * E - q.width + 34 * E if 0 else 320 * E - q.width, 240 * E - q.height)); lg = cabe(logo, 118 * E, 42 * E); b.alpha_composite(lg, (12 * E, 7 * E)); d = ImageDraw.Draw(b)
    for i, (k, t) in enumerate(TX[l]):
        y = (64 + i * 20) * E; w = (26 if len(k) > 1 else 18) * E; x = 26 * E - w // 2; d.rounded_rectangle((x, y - 8 * E, x + w, y + 8 * E), 8 * E, fill=(200, 62, 34), outline=(16, 6, 4), width=E); d.text((26 * E, y), k, font=fonte('ariblk.ttf', 10), fill='white', anchor='mm'); d.text((46 * E, y), t, font=fonte('arialbd.ttf', 13), fill=(246, 234, 208), anchor='lm', stroke_width=E, stroke_fill=(12, 6, 4))
    d.text((160 * E, 226 * E), PE[l], font=fonte('arialbd.ttf', 10), fill=(240, 196, 130), anchor='mm', stroke_width=E, stroke_fill=(12, 6, 4)); b = b.convert('RGB').resize((320, 240), Image.LANCZOS); b.save(sys.argv[2] + '/baixo_' + l + '.png'); np.asarray(b)[::-1, :, ::-1].transpose(1, 0, 2).tofile(sys.argv[1] + '/baixo_' + l + '.bin')
# icone: rosto sobre fundo escuro, com o 2 vermelho; banner transparente
c = Image.new('RGBA', (288, 288), (58, 20, 16, 255)); g = fundo.crop((0, 300, 420, 720)).resize((288, 288), Image.LANCZOS); c = Image.blend(c, g, .35); r = quem.crop((285, 25, 540, 300)); r = cabe(r, 262, 276); c.alpha_composite(r, (0, 288 - r.height)); dois = logo.crop((int(logo.width * .79), 0, logo.width, logo.height)); dois = cabe(dois, 130, 132); c.alpha_composite(dois, (288 - dois.width - 4, 288 - dois.height - 4))
c = c.convert('RGB'); c.resize((48, 48), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6, 70, 0)).save(sys.argv[2] + '/icone48.png'); c.resize((24, 24), Image.LANCZOS).save(sys.argv[2] + '/icone24.png')
b = Image.new('RGBA', (1024, 512), (0, 0, 0, 0)); q = cabe(quem, 470, 500); b.alpha_composite(q, (18, 512 - q.height)); lg = cabe(logo, 600, 260); b.alpha_composite(lg, (1024 - lg.width - 14, 250)); b.convert('RGBa').resize((256, 128), Image.LANCZOS).convert('RGBA').save(sys.argv[2] + '/banner.png')
