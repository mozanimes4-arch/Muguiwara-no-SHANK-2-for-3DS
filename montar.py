#!/usr/bin/env python3
"""Monta o jogo para a consola a partir da SUA copia do original.
  python montar.py [--jogo "pasta do original"] [--processos N] [--do-zero]
O original so e lido. Tudo o que sai dele fica em trabalho/ e na pasta PARA_..., que nao devem ser partilhadas.
Se parar a meio, corra outra vez: continua de onde ficou."""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); COD = os.path.join(AQUI, 'codigo'); TR = os.path.join(AQUI, 'trabalho'); BAI = os.path.join(AQUI, 'baixados'); FEITO = os.path.join(TR, 'feito'); REG = os.path.join(TR, 'registros')
WIN = os.name == 'nt'; DISTRO = 'shank-psp'; DKP = None; AMB = dict(os.environ); JOGO = ''; PY = [sys.executable, '-X', 'utf8']; NODE = ['node', '--no-warnings']
sair = lambda t: sys.exit('\nERRO / ERROR: ' + t)
T = lambda *p: os.path.join(TR, *'/'.join(p).split('/'))
import jogo as G

# ---------- a copia do jogo ----------
def bibliotecas():
    R = []
    if WIN:
        import winreg
        for k, s, v in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam', 'SteamPath'), (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath')):
            try: R.append(winreg.QueryValueEx(winreg.OpenKey(k, s), v)[0])
            except OSError: pass
    for r in list(R):
        v = os.path.join(r, 'steamapps', 'libraryfolders.vdf')
        if os.path.exists(v): R += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s+"([^"]+)"', open(v, encoding='utf8', errors='replace').read())]
    return list(dict.fromkeys(R))
def faltam(p): return [f for f in G.SINAIS if not os.path.exists(os.path.join(p, *f.split('/')))]
def acha_jogo(p):
    if p:
        p = os.path.abspath(p.strip().strip('"'))
        if not os.path.exists(p): sair(f'"{p}" nao existe / does not exist.\n{G.ONDE}')
        if hasattr(G, 'abre_copia'): p = G.abre_copia(sys.modules[__name__], p)
        for q in (p, os.path.dirname(p), *[os.path.join(p, d) for d in G.SUBPASTAS]):      # aceita tambem uma pasta de dentro ou a de cima
            if not faltam(q): return q
        sair(f'a pasta "{p}" nao tem todos os arquivos do jogo.\nThis folder is missing files of the game:\n  ' + '\n  '.join(faltam(p)) + '\nO que ha na pasta / what is in it: ' + (', '.join(sorted(os.listdir(p))[:20]) or 'nada / nothing') + '\n' + G.ONDE)
    if G.STEAM:
        for b in bibliotecas():
            for d in sorted(glob.glob(os.path.join(glob.escape(b), 'steamapps', 'common', G.STEAM))):
                if not faltam(d): return d
    sair(f'nao achei o jogo. Diga onde esta: 2_montar.ps1 -Jogo "C:\\pasta\\do\\jogo"\nGame not found. {G.ONDE}')
def soma(p):
    h = hashlib.sha1()
    with open(p, 'rb') as g:
        while b := g.read(1 << 22): h.update(b)
    return h.hexdigest()
def confere(j):   # original.json so tem nomes, tamanhos e somas de controlo
    O = json.load(open(os.path.join(AQUI, 'original.json'), encoding='utf8')); falta = []; outro = []
    def ve(f):
        p = os.path.join(j, *f.split('/')); tam, s = O[f]
        return 0 if not os.path.exists(p) else 1 if os.path.getsize(p) != tam or s and soma(p) != s else 2
    with ThreadPoolExecutor(4) as e:
        for f, r in zip(O, e.map(ve, O)): (falta if r == 0 else outro if r == 1 else []).append(f)
    if falta: sair(f'a copia do jogo esta incompleta: faltam {len(falta)} arquivos / the copy is incomplete: ' + ', '.join(falta[:8]) + '\n' + G.ONDE)
    if outro: print(f'AVISO / WARNING: {len(outro)} arquivos sao diferentes da edicao usada nos testes ({", ".join(outro[:4])}). Vou tentar, mas pode falhar.')
    else: print(f'copia do jogo conferida ({len(O)} arquivos)')

# ---------- as ferramentas ----------
def no_wsl(p): p = os.path.abspath(p); return '/mnt/' + p[0].lower() + p[2:].replace('\\', '/')
def compilador(): return ['wsl.exe', '-d', DISTRO, '-u', 'root', '-e', 'sh'] if WIN else ['sh']
def acha_dkp(p):   # no Windows a variavel DEVKITPRO costuma ser /opt/devkitpro, que so existe dentro do msys2
    L = [p, os.environ.get('SHANK_DEVKITPRO'), os.environ.get('DEVKITPRO')] + ([d + ':\\devkitPro' for d in 'CDEFG'] if WIN else ['/opt/devkitpro'])
    return next((os.path.abspath(q) for q in L if q and glob.glob(os.path.join(glob.escape(q), 'devkitARM', 'bin', 'arm-none-eabi-gcc*'))), None)
def acha_f(n): return shutil.which(n, path=BAI) or shutil.which(n)
def ferramentas(dkp):
    falta = []
    if sys.version_info < (3, 9): falta.append('Python 3.9 ou mais novo')
    for m, n in G.BIBLIOTECAS:
        try: __import__(m)
        except ImportError: falta.append(f'{n} (python -m pip install {n})')
    falta += [n for n in G.PROGRAMAS if not acha_f(n)] + (G.falta() if hasattr(G, 'falta') else []); d = None
    if G.CONSOLE == 'psp':
        try: ok = subprocess.run(compilador() + ['-c', 'PATH="$PATH:${PSPDEV:-/usr/local/pspdev}/bin"; command -v psp-gcc && command -v make'], capture_output=True).returncode == 0
        except OSError: ok = False
        if not ok: falta.append('compilador da PSP (pspdev)')
    else:
        d = acha_dkp(dkp)
        if not d: falta.append('devkitPro com o devkitARM')
        else:
            for f, n in (('libctru/lib/libctru.a', 'libctru'), ('libctru/lib/libcitro3d.a', 'citro3d'), ('portlibs/3ds/lib/libz.a', '3ds-zlib'), ('portlibs/3ds/lib/libjpeg.a', '3ds-libjpeg-turbo')):
                if not os.path.exists(os.path.join(d, *f.split('/'))): falta.append(n)
            falta += [n for n in ('tex3ds', 'picasso', 'bin2s', '3dsxtool', 'smdhtool') if not shutil.which(n, path=os.path.join(d, 'tools', 'bin'))]
        falta += [n for n in ('makerom', 'bannertool') if not acha_f(n)]
    if falta: sair('faltam ferramentas / missing tools: ' + '; '.join(falta) + '.\nCorra primeiro / run first: 1_preparar.ps1')
    return d

# ---------- passos ----------
def corre(nome, *C, em=None, mais=None):
    with open(os.path.join(REG, nome + '.txt'), 'a', encoding='utf8') as g:
        for c in C:
            g.write('> ' + ' '.join(map(str, c)) + '\n'); g.flush()
            r = subprocess.run(list(map(str, c)), cwd=em or TR, env={**AMB, **(mais or {})}, stdout=g, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            if r.returncode: raise RuntimeError(f'codigo {r.returncode}')
def existe(*F):
    for f in F:
        if not os.path.exists(f) or not os.path.getsize(f): raise RuntimeError('nao saiu ' + os.path.relpath(f, TR))
def compila_psp(pastas, nome='compila'):
    B = T('fonte_psp'); shutil.rmtree(B, ignore_errors=True); os.makedirs(B)
    for p in pastas:
        for f in glob.glob(os.path.join(glob.escape(p), '*')):
            if f.endswith(('.c', '.h', '.inc', '.PNG', 'Makefile')): shutil.copy(f, B)
    s = T('compila_psp.sh'); corre(nome, compilador() + ([no_wsl(s), no_wsl(B)] if WIN else [s, B])); existe(os.path.join(B, 'EBOOT.PBP')); return os.path.join(B, 'EBOOT.PBP')
def arte_3ds(pasta, curto, longo, nome='arte'):   # icone e banner, a partir das imagens feitas com a arte da sua copia
    a = lambda n: os.path.join(pasta, n); t = os.path.join(DKP, 'tools', 'bin')
    corre(nome, [shutil.which('smdhtool', path=t), '--create', curto, longo, 'Nameless99_Afro, Malolo', a('icone48.png'), a('jogo.smdh'), a('icone24.png')], [acha_f('bannertool'), 'makebanner', '-i', a('banner.png'), '-a', a('banner.wav'), '-o', a('jogo.bnr')]); existe(a('jogo.smdh'), a('jogo.bnr'))
def copia(a, b): existe(a); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copyfile(a, b)

def marca(jogo):   # se o codigo ou a copia do jogo mudar, refaz tudo
    h = hashlib.sha1(jogo.encode('utf8')); h.update(open(os.path.join(AQUI, 'jogo.py'), 'rb').read())
    for r, ds, fs in os.walk(COD):
        ds[:] = sorted(d for d in ds if d != '__pycache__')
        for f in sorted(fs): h.update(os.path.relpath(os.path.join(r, f), COD).replace('\\', '/').encode()); h.update(open(os.path.join(r, f), 'rb').read())
    return h.hexdigest()
def main():
    global AMB, DKP, JOGO
    a = argparse.ArgumentParser(description=f'Monta {G.NOME} para {G.PARA} a partir da sua copia do jogo.'); a.add_argument('--jogo'); a.add_argument('--devkitpro'); a.add_argument('--processos', type=int, default=min(8, max(2, (os.cpu_count() or 2)))); a.add_argument('--do-zero', action='store_true'); a = a.parse_args()
    JOGO = acha_jogo(a.jogo); print('jogo:', JOGO); confere(JOGO); DKP = ferramentas(a.devkitpro); N = max(1, a.processos)
    if shutil.disk_usage(AQUI).free < G.DISCO * 1e9: sair(f'sao precisos {G.DISCO} GB livres neste disco / {G.DISCO} GB of free space needed.')
    m = marca(JOGO); antes = T('marca.txt')
    if os.path.exists(TR) and (a.do_zero or not os.path.exists(antes) or open(antes).read() != m): print('a comecar do zero'); shutil.rmtree(TR)
    if not os.path.exists(TR): shutil.copytree(COD, TR, ignore=shutil.ignore_patterns('__pycache__')); open(antes, 'w').write(m)
    for d in (FEITO, REG): os.makedirs(d, exist_ok=True)
    caminho = [BAI] + ([os.path.join(DKP, 'tools', 'bin')] if DKP else [])
    AMB = {**os.environ, 'JOGO': JOGO.replace('\\', '/'), 'CONSOLE': G.CONSOLE, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUTF8': '1', 'PYTHONHASHSEED': '0', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PATH': os.pathsep.join(caminho + [os.environ['PATH']])}
    P = G.passos(sys.modules[__name__], N); feito = {n for n in P if os.path.exists(os.path.join(FEITO, n))}; cv = threading.Condition(); indo = set(); livre = [N]; erro = []; t0 = time.time()
    print(f'{len(P)} passos, {len(feito)} ja prontos, {N} de cada vez. {G.DEMORA}', flush=True)
    def faz(n):
        t = time.time()
        try: P[n][2](); open(os.path.join(FEITO, n), 'w').close(); ok = True
        except Exception as e: ok = False; erro.append(f'{n}: {e}. Veja / see trabalho/registros/{n}.txt')
        with cv:
            indo.discard(n); livre[0] += P[n][0]
            if ok: feito.add(n); print(f'[{len(feito)}/{len(P)}] {n}: {time.time() - t:.0f} s', flush=True)
            cv.notify()
    with cv:
        while len(feito) < len(P):
            if not erro:
                for n, (peso, dep, _) in P.items():
                    if n not in feito and n not in indo and peso <= livre[0] and all(d in feito for d in dep): indo.add(n); livre[0] -= peso; threading.Thread(target=faz, args=(n,), daemon=True).start()
            if erro and not indo: sair('\n'.join(erro))
            cv.wait()
    try: S = G.junta(sys.modules[__name__])
    except RuntimeError as e: sair(f'{e}. Veja / see trabalho/registros/junta.txt')
    shutil.copyfile(os.path.join(AQUI, 'COMO_JOGAR.txt'), os.path.join(S, 'LEIA-ME.txt')); print(f'\nPRONTO / DONE: {S}, {sum(os.path.getsize(os.path.join(r, f)) for r, _, q in os.walk(S) for f in q) / 1e6:.0f} MB\nVeja o LEIA-ME.txt que esta la dentro.\nEsta versao foi feita da sua copia do jogo: e so para si, nao a partilhe.\ntempo: {(time.time() - t0) / 60:.0f} minutos')
if __name__ == '__main__': sys.modules['montar'] = sys.modules[__name__]; main()
