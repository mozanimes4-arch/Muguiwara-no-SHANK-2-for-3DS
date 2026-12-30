"""Abre todas as regras (attributes, stategraphs, behaviourgraphs, gamemodeparams) para JSON. regras.py <jogo> <saida>"""
import sys, os, glob, json, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import luac
J, O = sys.argv[1:3]; ok = 0; E = collections.Counter(); ex = {}; funs = 0
for d in ('attributes', 'stategraphs', 'behaviourgraphs', 'gamemodeparams', 'bossui'):
    os.makedirs(f'{O}/{d}', exist_ok=True)
    for f in glob.glob(f'{J}/data/{d}/*.lua'):
        b = open(f, 'rb').read(); n = os.path.basename(f)[:-4]
        if b[:1] != b'\x1b': E['texto'] += 1; continue
        try:
            g = luac.abre(f); s = json.dumps(g, ensure_ascii=False, indent=1, default=repr); funs += s.count('<funcao'); open(f'{O}/{d}/{n}.json', 'w', encoding='utf-8').write(s); ok += 1
        except Exception as e: k = f'{type(e).__name__} {str(e)[:40]}'; E[k] += 1; ex.setdefault(k, d + '/' + n)
print('abertas', ok, 'funcoes dentro', funs); [print(v, k, ex.get(k)) for k, v in E.most_common(12)]
