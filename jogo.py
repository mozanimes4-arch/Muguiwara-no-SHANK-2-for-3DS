"""Shank 2: o que e preciso, os passos da conversao e a pasta final."""
import json, os, shutil, sys
CONSOLE = '3ds'; PSP = CONSOLE == 'psp'; NOME = 'Shank 2'; PARA = 'a PSP' if PSP else 'o New 3DS'; DISCO = 8
STEAM = '*hank 2*'; SUBPASTAS = ('Shank 2',); ONDE = 'Na Steam / in Steam: Shank 2 > Gerir / Manage > Procurar arquivos locais / Browse local files.'
SINAIS = ('data/attributes', 'data/movies', 'data-pc/levels/shank2_campaign_01_dark_road', 'data-pc/canims', 'data-pc/bootstrap/sound/shank.fev')
BIBLIOTECAS = (('numpy', 'numpy'), ('PIL', 'pillow')); PROGRAMAS = ('node', 'ffmpeg', 'ffprobe'); DEMORA = 'Demora cerca de 30 a 90 minutos, conforme o PC. / Takes about 30 to 90 minutes.'
F8 = ['01_dark_road', 'slums', 'docs', '07_ruins', '06_jungle_v3', 'tanker', 'resort_v2', 'constructionsite']; F = range(1, 9)
def passos(m, N):
    W = lambda *p: m.T('shank2', *p); C = lambda f: W('conv', f + ('' if '.' in f else '.py')); D = lambda f: W('gerado', CONSOLE, 'dados', f); py, node, J = m.PY, m.NODE, m.JOGO; P = {}
    for d in (D('cenas'), W('gerado/c'), W('gerado/js'), W('arte'), W('estudo')): os.makedirs(d, exist_ok=True)
    def p(nome, peso, dep, f): P[nome] = (min(peso, N), dep.split(), f)
    def vazio(f, t):
        if not os.path.exists(f): open(f, 'w').write(t)
    def lista():
        vazio(C('niveis.json'), '{}'); vazio(C('elenco.json'), '{"1": {"p": [], "a": []}, "fixo": {"p": [], "a": []}, "dupla": {"p": [], "a": []}}'); vazio(W('gerado/efeitos.json'), '{}')
        m.corre('lista', py + [W('tools/regras.py'), J, W('estudo/regras')], py + [C('lista')]); L = [json.load(open(W(f'estudo/f{n}.json'))) for n in F]
        json.dump({k: list(dict.fromkeys(x for q in L for x in q[k])) for k in ('objetos', 'grafos', 'cerebros')}, open(W('estudo/f0.json'), 'w'))   # a campanha toda
    p('lista', 1, '', lista)
    p('camadas', 3, 'lista', lambda: m.corre('camadas', py + [C('camadas2'), J, *[f'{i + 1}=shank2_campaign_{n}' for i, n in enumerate(F8)]], py + [C('salas2'), J]))
    b = lambda nome, so: m.corre(nome, py + [C('bonecos2'), J, W('estudo/f0.json'), CONSOLE], mais={'SO_LISTA': '1'} if so else None)
    p('bonecos_1', 3, 'lista', lambda: b('bonecos_1', True))
    for n in F: p(f'regras_{n}', 1, 'bonecos_1 camadas', lambda n=n: m.corre(f'regras_{n}', py + [C('dados2'), J, n]))
    p('efeitos', 1, ' '.join(f'regras_{n}' for n in F), lambda: m.corre('efeitos', py + [C('fx2')]))
    p('bonecos_2', 3, 'efeitos', lambda: b('bonecos_2', True))
    for n in F: p(f'cenario_{n}', 1, 'camadas', lambda n=n: (m.corre(f'cenario_{n}', py + [C('cenario'), n, CONSOLE]), m.existe(D(f'{n}.pak'))))
    for n in F: p(f'dados_{n}', 1, f'bonecos_2 cenario_{n}', lambda n=n: m.corre(f'dados_{n}', py + [C('dados2'), J, n]))
    p('pecas', 1, ' '.join(f'dados_{n}' for n in F), lambda: m.corre('pecas', py + [C('ossos2'), J, W('gerado')], py + [C('cores2'), J]))
    p('bonecos', 3, 'pecas', lambda: (b('bonecos', False), m.corre('bonecos', py + [C('anims2'), W('gerado/comum/anims_le.pak'), D('anims.pak')]), m.existe(D('anims.pak'), D('personagens.pak'))))
    p('filmes', 1, 'lista', lambda: m.corre('filmes', py + [C('filmes_lista')]))
    for i in range(3): p(f'filmes_{i}', 1, 'filmes', lambda i=i: m.corre(f'filmes_{i}', py + [C('filmes2'), D('cenas'), i, 3]))
    p('sons', 2, 'pecas filmes', lambda: (m.corre('sons', py + [C('sons2'), D('sons.pak'), W('gerado/sons.json')]), m.existe(D('sons.pak'))))
    p('imagens', 1, '', lambda: (m.corre('imagens', py + [C('letras'), W('gerado/letras.pak'), CONSOLE], py + [C('imagens2psp' if PSP else 'imagens2'), W('gerado/letras.pak'), D('imagens.pak')]), m.existe(D('imagens.pak'))))
    def dados():   # junta os sons, os efeitos e os pontos de saida as regras de cada fase
        X = {k: json.load(open(W(f'gerado/{f}.json'))) for k, f in (('SONS', 'sons'), ('FX', 'efeitos'), ('OSSOS', 'ossos'))}
        for n in F: q = json.load(open(W(f'gerado/d{n}.json'))); q.update(X); json.dump(q, open(W(f'gerado/d{n}.json'), 'w'), separators=(',', ':'))
        m.corre('dados', node + [C('bin2.js'), W('gerado'), D('dados.bin')]); m.existe(D('dados.bin'))
    p('dados', 1, 'sons bonecos', dados)
    def codigo():
        t = W('gerado/js/tela.js'); m.corre('codigo', py + [C('textos_pt'), W('jogo/tela.js'), t, W('gerado/d*.json'), W('estudo/regras/**/*.json')])
        if PSP: m.corre('codigo', node + [C('psp2.js'), t, t])
        m.corre('codigo', node + ['--expose-internals', C('js2c.js'), W('gerado/c'), W('jogo/regras.js'), W('jogo/fase.js'), t])
    p('codigo', 1, 'dados', codigo)
    if PSP:
        p('arte', 1, '', lambda: (m.corre('arte', py + [C('capa2'), W('arte')]), m.existe(W('arte/ICON0.PNG'), W('arte/PIC1.PNG'))))
        p('compila', 3, 'codigo arte', lambda: m.compila_psp([m.T('portateis/motor'), W('gerado/c'), W('psp/motor'), W('arte')]))
    else:
        p('arte', 1, 'sons', lambda: (m.corre('arte', py + [C('baixo2'), W('gerado/3ds/dados'), W('arte')], py + [C('banner_som'), D('sons.pak'), 'm_musicmenu_0', W('arte/banner.wav')]), m.arte_3ds(W('arte'), 'Shank 2', 'Shank 2')))
        p('compila', 3, 'codigo arte', lambda: (m.corre('compila', py + [m.T('compila3ds.py'), m.T('fonte_3ds'), W('arte/jogo.smdh'), m.DKP, N, m.T('portateis/motor'), W('3ds/motor'), W('gerado/c')]), m.existe(m.T('fonte_3ds/jogo.elf'), m.T('fonte_3ds/jogo.3dsx'))))
    return P
def junta(m):
    S = os.path.join(m.AQUI, 'PARA_A_PSP' if PSP else 'PARA_O_3DS'); A = m.T(f'shank2/gerado/{CONSOLE}/dados'); L = [f'{n}.pak' for n in F] + ['anims.pak', 'dados.bin', 'imagens.pak', 'personagens.pak', 'sons.pak'] + ([] if PSP else ['baixo_pt.bin', 'baixo_en.bin']); C = sorted(os.listdir(A + '/cenas'))
    X = json.load(open(m.T('shank2/gerado/filmes.json'))); quer = {x for v in X.values() for x in v['m']} | {'shank2_credits'}
    if not quer <= {c[:-4] for c in C}: raise RuntimeError('faltam filmes: ' + ', '.join(sorted(quer - {c[:-4] for c in C})))
    shutil.rmtree(S, ignore_errors=True); d = os.path.join(S, 'PSP', 'GAME', 'SHANK2') if PSP else os.path.join(S, 'PASTA_so_se_nao_usar_o_CIA', '3ds', 'Shank2')
    for f in L + ['cenas/' + c for c in C]: m.copia(os.path.join(A, f), os.path.join(d, 'dados', *f.split('/')))
    if PSP: m.copia(m.T('fonte_psp/EBOOT.PBP'), os.path.join(d, 'EBOOT.PBP'))
    else:
        m.copia(m.T('fonte_3ds/jogo.3dsx'), os.path.join(d, 'Shank2.3dsx')); os.makedirs(os.path.join(S, 'cias')); os.makedirs(m.T('cia'), exist_ok=True)
        m.corre('junta', m.PY + [m.T('shank2/conv/monta2.py'), m.T('fonte_3ds/jogo.elf'), os.path.join(S, 'cias', 'Shank2.cia'), m.acha_f('makerom'), m.T('cia')])
    return S
