"""Campanha: para cada fase, os objetos, grafos e cerebros que ela usa. lista.py -> estudo/f1..f8.json"""
import json, sys, os, glob, collections; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import lua_texto
R = AQ + '/../estudo/regras/'; J = os.environ['JOGO'] + '/'; F8 = ['01_dark_road', 'slums', 'docs', '07_ruins', '06_jungle_v3', 'tanker', 'resort_v2', 'constructionsite']
ha = lambda t, n: os.path.exists(R + t + '/' + n + '.json'); le = lambda t, n: json.load(open(R + t + '/' + n + '.json', encoding='utf-8'))
def fase(i): n = 'shank2_campaign_' + F8[i - 1]; return n, lua_texto.abre(open(J + f'data-pc/levels/{n}/{n}.lua', encoding='utf8', errors='replace').read())
def todos(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from todos(v)
    elif isinstance(o, list):
        for v in o: yield from todos(v)
def nasce(o): return {q['name'].lower() for q in todos(o) if str(q.get('Type', '')).lower() == 'spawngameobject' and isinstance(q.get('name'), str)}
if __name__ == '__main__':
    for i in range(1, 9):
        n, F = fase(i); O = ['corina' if i == 6 else 'shank'] + sorted(nasce(F)); falta = []; GR = []; CE = []; k = 0
        while k < len(O):
            o = O[k]; k += 1
            if not ha('attributes', o): falta.append(o); continue
            q = set()
            for c in le('attributes', o)['Attributes']['components']:
                if c['componenttype'] == 'combat': q |= {l['attrib'].lower() for l in c.get('loottable') or []}
                if c['componenttype'] == 'ai' and c.get('bgraph'):
                    b = c['bgraph'].lower(); CE += [b] if b not in CE else []
                if c['componenttype'] == 'stategraph':
                    g = c['statefile'].lower()
                    if not ha('stategraphs', g): falta.append('G ' + g)
                    elif g not in GR: GR.append(g); q |= nasce(le('stategraphs', g))
            O += [x for x in sorted(q) if x not in O]
        O = [o for o in O if ha('attributes', o)]; json.dump(dict(fase=n, objetos=O, grafos=GR, cerebros=CE), open(AQ + f'/../estudo/f{i}.json', 'w'))
        T = collections.Counter(str(q.get('Type')) for q in todos(F) if 'Type' in q)
        print(i, n, 'objetos', len(O), 'grafos', len(GR), 'cerebros', CE, 'falta', falta); print('   da', [q['name'] for q in todos(F) if q.get('Type') == 'unlockitem'], 'filmes', [q['Name'] for q in todos(F) if str(q.get('Type')).lower() == 'playcinematic'], 'pontos', [c['Name'] for c in F['Checkpoints']['Checkpoints']])
        print('   nascem', sorted(nasce(F)))
