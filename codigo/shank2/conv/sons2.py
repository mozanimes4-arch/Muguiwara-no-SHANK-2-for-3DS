"""Sons do Shank 2: so os que a fase usa. sons2.py <saida.pak> <saida_sons.json>; le gerado/d1..d8.json   (precisa de ffmpeg no PATH)"""
import subprocess, struct, os, sys, json, re, hashlib, wave, io, concurrent.futures as c, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); RZ = os.path.normpath(AQ + '/../..'); OR = os.environ['JOGO'] + '/data-pc/bootstrap/sound/'; sys.path[:0] = [AQ, AQ + '/../tools']; import fsb
arg = sys.argv[1:]; sys.argv = ['x', OR + 'shank.fev']; exec(open(AQ + '/../tools/fev.py', encoding='utf-8').read())
B = [fsb.abre(OR + x + '.fsb') for x in ('music_bank', 'SFX_bank', 'stream_bank')]; arg = [None, *arg]; usados = {}; MUS = {}; atual = ''
def anda(o):
    if isinstance(o, dict):
        if o.get('a') == 1 and '/' in str(o.get('s')): usados.setdefault(o['s'], set()).add(o.get('q')); 
        if o.get('a') == 1 and o.get('q') in ('playmusic', 'setmusicparam') and (o.get('s') or atual) not in ('', 'shank/music/musicslums16'): MUS.setdefault((o.get('s') or atual).split('/')[-1], set()).add(o.get('v') or 0)
        for v in o.values(): anda(v)
    elif isinstance(o, list): [anda(v) for v in o]
for i in range(1, 9):
    dados = json.load(open(AQ + f'/../gerado/d{i}.json', encoding='utf-8')); atual = 'shank/music/musicslums' if i == 2 else ''; anda(dados)
MUS['musicmenu'] = {0}; print({k: sorted(v) for k, v in MUS.items()})
for x in ('shank/pickups/smashbottle', 'shank/hud/confirm', 'shank/hud/menumove'): usados.setdefault(x, {'playsound'})
nomes = {}; [nomes.setdefault(e[1].lower(), []).append(i) for i, e in enumerate(EV)]
def grupo(g, q):   # ultima vez que o grupo aparece antes do evento
    ids = [i for i, s in enumerate(S) if s.lower() == g]; m = -1
    for i in ids: m = max(m, b.rfind(struct.pack('<I', i), 1800, q))
    return q - m if m >= 0 else 1 << 30
def pcm(k, i, fr, ch, pares=None):
    raw, _, L = B[k]; s = L[i]; T = fsb.tramas(raw[s['a']:s['z']]); r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'mp3', '-i', '-', '-ac', str(ch), '-ar', str(fr), '-f', 's16le', '-'], input=b''.join(T if pares is None else T[pares::s['ch'] // 2]), capture_output=True).stdout
    n = round(s['am'] * fr / s['fr']) * ch; return np.frombuffer(r[:len(r) // 2 * 2], np.int16)[:n]
def adpcm(a, fr, ch):
    f = io.BytesIO(); w = wave.open(f, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(fr); w.writeframes(a.tobytes()); w.close(); r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'wav', '-i', '-', '-c:a', 'adpcm_ima_wav', '-block_size', '1024', '-f', 'wav', '-'], input=f.getvalue(), capture_output=True).stdout; o = 12
    while o + 8 <= len(r):
        k, s = struct.unpack_from('<4sI', r, o)
        if k == b'data': d = r[o + 8:]; d += b'\0' * (-len(d) % 1024); return d, len(a) // ch, ch, fr
        o += 8 + s + (s & 1)
ondas = {}; TAB = {}; falta = []
for s, q in sorted((k, v) for k, v in usados.items() if k != 'INT'):
    if 'music/' in s: continue
    p = s.replace('razorpain', 'razopain').split('/'); C = nomes.get(p[-1])
    if not C: falta.append(s); continue
    i = min(C, key=lambda i: grupo(p[-2], EV[i][0])); vol = struct.unpack_from('<f', b, EV[i][0] + 24)[0]; V = []
    for cam in ev_sons(i):
        for d, _, _ in cam[:1]:
            for w in D[d][2][:5]:
                if w: V.append(ondas.setdefault((w[1], w[2]), len(ondas)))
        break
    if V: TAB[s] = [round(vol, 2), 1 if q & {'pushmusic', 'startlooping'} else 0, V]
    else: falta.append(s)
print('eventos', len(TAB), 'ondas', len(ondas), 'falta', falta, flush=True)
def um(it): (k, i), n = it; s = B[k][2][i]; lo = s['am'] / s['fr'] > 8; return 's%d' % n, adpcm(pcm(k, i, 32000 if lo else 22050, 2 if lo else 1), 32000 if lo else 22050, 2 if lo else 1)
import pickle; CA = AQ + '/../gerado/sons.cache'; feito = pickle.load(open(CA, 'rb')) if os.path.exists(CA) else {}; novo = [(k, n) for k, n in ondas.items() if k not in feito]
with c.ThreadPoolExecutor(3) as e: feito.update(zip([k for k, _ in novo], [v for _, v in e.map(um, novo)]))
pickle.dump(feito, open(CA, 'wb')); R = [('s%d' % n, feito[k]) for k, n in ondas.items()]
# musica: 7 pares de canais; o volume de cada um depende da intensidade (0 a 20)
P = [struct.unpack_from('<ffI', b, b.find(b'EPRP') + 12 + 12 * k) for k in range(131)]
def nivel(v, x):
    A = [(P[k][0] * 20, P[k][1]) for k in v]; A.sort()
    if x <= A[0][0]: return A[0][1]
    for (a, va), (d, vd) in zip(A, A[1:]):
        if a <= x <= d: return va + (vd - va) * (x - a) / max(1e-6, d - a)
    return A[-1][1]
PISTA = {}
def musica(m):
    i = nomes[m][0]; q0 = EV[i][0]; w = next(w for d, _, _ in ev_sons(i)[0] for w in D[d][2] if w); k, n = w[1], w[2]; s = B[k][2][n]
    if s['ch'] <= 2:
        if (k, n) not in PISTA: PISTA[k, n] = [pcm(k, n, 32000, 2).astype(np.float32)]
        return k, n, None
    if (k, n) not in PISTA:
        with c.ThreadPoolExecutor(3) as e: PISTA[k, n] = list(e.map(lambda j: pcm(k, n, 32000, 2, j).astype(np.float32), range(s['ch'] // 2)))
    z = b.find(b'Channel Mix', q0) + 12; o = z; env = {}
    while len(env) < 7:
        mm = 3 << 2 * len(env); q = b.find(struct.pack('<HIH', 4, mm, 0), o, o + 400)
        if q <= 0: break
        kk = U(q + 8); env[mm] = [U(q + 12 + 4 * j) for j in range(kk)]; o = q + 12 + 4 * kk
    return k, n, env
for m in sorted(MUS):
    k, nn, env = musica(m); T = PISTA[k, nn]
    if env is None: R.append((f'm_{m}_0', adpcm(np.clip(T[0], -32768, 32767).astype(np.int16), 32000, 2))); [R.append((f'm_{m}_{x}', R[-1][1])) for x in sorted(MUS[m]) if x != 0]; print(m, 'simples', flush=True); continue
    n = min(len(t) for t in T); ja_ = {}
    for x in sorted(MUS[m]):
        g = tuple(round(nivel(env.get(3 << 2 * j, [0]), x), 2) for j in range(7)); print(m, 'intensidade', x, g, flush=True)
        if g not in ja_: a = sum(t[:n] * v for t, v in zip(T, g)); ja_[g] = adpcm(np.clip(a * min(1, 30000 / max(1, np.abs(a).max())), -32768, 32767).astype(np.int16), 32000, 2)
        R.append((f'm_{m}_{x}', ja_[g]))
import filmes_lista as FL
CENAS = FL.CENAS
def trilha(kf):
    k, f = kf; r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ['JOGO'] + '/data/movies/' + f + '.bik', '-vn', '-ac', '2', '-ar', '32000', '-f', 's16le', '-'], capture_output=True).stdout; return k, adpcm(np.frombuffer(r, np.int16), 32000, 2) if r else None
with c.ThreadPoolExecutor(3) as e:
    for k, v in e.map(trilha, CENAS.items()): R.append(('cena_' + k, v)) if v else print('filme sem som', k)
ja = {}; D2 = []; pos = 0; reg = []
for nm, v in R:
    d, am, ch, fr = v; k = hashlib.md5(d).digest()
    if k not in ja: ja[k] = pos; D2.append(d); pos += len(d)
    reg.append(struct.pack('<44sIIIHHI', nm.encode(), ja[k], len(d) // 1024, am, ch, fr, 0))
ini = 16 + 64 * len(reg); ini += -ini % 1024; h = struct.pack('<4sIII', b'SHS1', len(reg), ini, 0) + b''.join(reg); h += b'\0' * (ini - len(h)); open(arg[1], 'wb').write(h + b''.join(D2)); json.dump(TAB, open(arg[2], 'w')); print('sons', len(reg), 'MB', round((ini + pos) / 1e6, 1))
