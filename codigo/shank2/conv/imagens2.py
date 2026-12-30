"""Imagens do Shank 2 para o 3DS: letras ja feitas (do pacote do Shank 1) + HUD, titulo e retratos originais. imagens2.py <imagens.pak do Shank 1> <saida>"""
import sys, os, struct, zlib, numpy as np; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import ktex; from PIL import Image; from imagens3ds import codifica, pot
T = os.environ['JOGO'] + '/data-pc/textures/ui/'; b = open(sys.argv[1], 'rb').read(); _, n, ini, _ = struct.unpack_from('<4sIII', b); E = []
for i in range(n):
    r = b[16 + 88 * i:104 + 88 * i]; nm = r[:48].split(b'\0')[0].decode(); pos, z, a, ex = struct.unpack_from('<4I', r, 72)
    if ex: E.append((nm, r[48:72], b[ini + pos:ini + pos + z], a, ex))
print('letras', [e[0] for e in E])
def semlogo(im):
    """tira o logotipo do fundo (o menu desenha-o noutro sitio): enche a mancha a partir das bordas"""
    from PIL import ImageFilter
    a = np.asarray(im.convert('RGB')).astype(np.float32); m = np.zeros(a.shape[:2], bool); m[225:435, 370:915] = True; r = (a[..., 0] > a[..., 2] + 28) & m; r = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(23))) > 0; w = (~r).astype(np.float32); o = a.copy()
    L8 = lambda v, R: np.asarray(Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(R))).astype(np.float32)
    for R in (60, 30, 14):
        d = L8(w * 255, R) / 255; q = r & (d > .06)
        for k in range(3): o[..., k][q] = (L8(a[..., k] * w, R) / np.maximum(d, .01))[q]
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert('RGBA')
# nome: ficheiro, recorte, largura e altura na textura, medida logica (480x270 = 1280x720 / 2.667)
L = {'s2/vida': ('progress', None, 128, 16), 's2/vidaf': ('progressbg', None, 256, 52), 's2/perfil': ('profilebg', None, 96, 80), 's2/shank': ('skin/portraits_shank', (290, 30, 530, 300), 96, 108), 's2/granada': ('hud_ammo_grenade_on', None, 32, 32), 's2/granada0': ('hud_ammo_grenade_off', None, 32, 32), 's2/razor': ('boss_mug_razor', None, 108, 108), 's2/bperfil': ('boss_profile_bg', None, 96, 80), 's2/bvida': ('boss_progress', None, 128, 16), 's2/bvidaf': ('boss_progressbg', None, 256, 52),
     's2/machete': ('weapon_machete', None, 128, 52), 's2/saw': ('weapon_chainsaw', None, 128, 52), 's2/facas': ('weapon_throwingknives', None, 128, 52), 's2/logo': ('logo1', None, 512, 128), 's2/titulo': ('titlescreen', None, 512, 256), 's2/morte': ('death', None, 256, 212), 's2/pausa': ('pausescreen', None, 256, 144), 's2/barra': ('ui_titlebar', None, 512, 46), 's2/retrato': ('skin/portraits_shank', None, 256, 288), 's2/fumo': ('../fx/smoke' if os.path.exists(T + '../fx/smoke.tex') else '../fx/cloud_white', None, 64, 64)}
for k, f in dict(boss_flamethrower='inferno', crane_cab='crane', boss_roselle='roselle', cannibal_fat_charger='fatty', boss_cyclops='cyclops', boss_doctor='doctor', boss_magnus='magnus', construction_cab='truck', construction_rocket_launcher='rocket').items(): L['s2/c_' + k] = ('boss_mug_' + f, None, 108, 108)
for k, f in dict(sledgehammer='weapon_sledgehammer', pistols='weapon_pistols').items(): L['s2/' + k] = (f, None, 128, 52)
for k, f in dict(weapon_molotov='molitov', weapon_mine='mine').items(): L['s2/' + k] = (f'hud_ammo_{f}_on', None, 32, 32); L['s2/' + k + '0'] = (f'hud_ammo_{f}_off', None, 32, 32)
L['s2/corina'] = ('skin/portraits_corina', (290, 30, 530, 300), 96, 108)
for k in range(1, 9): L[f's2/fase{k}'] = (f'levelimages/levelselect_720_{k:04d}', None, 256, 144)
for nm, (f, c, w, h) in sorted(L.items()):
    im = ktex.ler(open(T + f + '.tex', 'rb').read()).convert('RGBA'); im = im.crop(c) if c else im; im = semlogo(im) if nm == 's2/titulo' else im; W, H = im.size; im = im.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA'); tw, th = pot(w, 8), pot(h, 8); q = Image.new('RGBA', (tw, th)); q.paste(im, (0, 0))
    if w < tw: q.paste(im.crop((w - 1, 0, w, h)), (w, 0))
    if h < th: q.paste(q.crop((0, h - 1, tw, h)), (0, h))
    if np.asarray(im)[..., 3].min() == 255: q = Image.alpha_composite(Image.new('RGBA', q.size, (0, 0, 0, 255)), q)
    a = np.asarray(q).astype(np.float32); pm = np.rint(np.concatenate([a[..., :3] * a[..., 3:] / 255, a[..., 3:]], 2)).astype(np.uint8); d = codifica(pm, False, nm == 's2/titulo'); z = zlib.compress(d, 9); z += b'\0' * (-len(z) % 16); E.append((nm, struct.pack('<HHHHffff', tw, th, w, h, W, H, 0, 0), z, len(d), 0))
E.sort(key=lambda e: e[0].encode()); pos = 0; R = []
for nm, m, z, a, ex in E: R.append(struct.pack('<48s', nm.encode()) + m + struct.pack('<4I', pos, len(z), a, ex)); pos += len(z)
open(sys.argv[2], 'wb').write(struct.pack('<4sIII', b'IMG1', len(E), 16 + 88 * len(E), 0) + b''.join(R) + b''.join(e[2] for e in E)); print('imagens', len(E), 'MB', round(pos / 1e6, 2))
