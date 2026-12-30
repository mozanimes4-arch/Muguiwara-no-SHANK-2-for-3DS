"""Poe no codigo as frases do original, lidas da copia do jogo, ao lado das traducoes (conv/traducoes.json so tem a soma de cada frase). textos_pt.py <tela.js> <saida.js> <pastas ou arquivos json>..."""
import glob, hashlib, json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(AQ + '/traducoes.json', encoding='utf8')); quer = {k for k, _ in R}; T = {}
soma = lambda s: hashlib.sha1(re.sub(r'\s+', ' ', s).strip().encode('utf8', 'replace')).hexdigest()[:12]
def anda(o):
    if isinstance(o, str):
        k = soma(o)
        if k in quer: T.setdefault(k, {})[o.strip()] = 1
    elif isinstance(o, dict): [(anda(k), anda(v)) for k, v in o.items()]
    elif isinstance(o, list): [anda(v) for v in o]
for p in sys.argv[3:]:
    for f in sorted(glob.glob(p, recursive=True)): anda(json.load(open(f, encoding='utf8')))
s = open(sys.argv[1], encoding='utf8').read(); assert '{/*TRADUCOES*/}' in s
D = {q: v for k, v in R for q in T.get(k, {})}; falta = [v for k, v in R if k not in T]
open(sys.argv[2], 'w', encoding='utf8', newline='\n').write(s.replace('{/*TRADUCOES*/}', json.dumps(D, ensure_ascii=False))); print('frases', len(D), 'sem original', len(falta), falta)
