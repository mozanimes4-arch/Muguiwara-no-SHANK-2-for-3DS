"""Filmes da campanha: de cada .cinema usado, os .bik que toca e se acaba a fase. filmes_lista.py -> gerado/filmes.json"""
import os, re, json, sys; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import lista
C = os.environ['JOGO'] + '/data-pc/cinematics/'; M = os.environ['JOGO'] + '/data/movies/'; BIK = {f.lower()[:-4]: f[:-4] for f in os.listdir(M) if f.lower().endswith('.bik')}
INTRO = ['01_int_001', 'slums_intro', '03_int_000', '04_int_000', '05_int_000', '06_int_000', '07_int_000', '08_int_001']; ARQ = {f.lower()[:-7]: f for f in os.listdir(C)}
def usa():
    U = list(INTRO); D = json.load(open(AQ + '/../estudo/f0.json'))
    for v in [lista.fase(i)[1] for i in range(1, 9)] + [lista.le('stategraphs', g) for g in D['grafos']]:
        U += [q['Name'].lower().replace('.cinema', '') for q in lista.todos(v) if str(q.get('Type')).lower() == 'playcinematic']
    return list(dict.fromkeys(U))
T = {}; falta = []
for n in usa():
    if n not in ARQ: falta.append(n); continue
    b = open(C + ARQ[n], 'rb').read(); L = [m.decode('latin1').lower() for m in re.findall(rb'([A-Za-z0-9_ ]+)\.bik', b)]; L = [x.strip() for x in L]; T[n] = dict(m=[x for x in L if x in BIK], q=b'QuitLevel' in b); falta += [n + ':' + x for x in L if x not in BIK]
CENAS = {x: BIK[x] for v in T.values() for x in v['m']}; CENAS['shank2_credits'] = BIK['shank2_credits']
if __name__ == '__main__': json.dump(T, open(AQ + '/../gerado/filmes.json', 'w')); print(T); print(len(CENAS), 'filmes, falta', falta, sum(os.path.getsize(M + v + '.bik') for v in CENAS.values()) >> 20, 'MB')
