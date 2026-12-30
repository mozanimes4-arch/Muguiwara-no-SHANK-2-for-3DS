"""Efeitos (.fx, SHFX) usados pela fase -> gerado/efeitos.json: animacoes [fonte, pecas, nome, x, y, rot, ex, ey, dur, cor] e particulas (tipo). fx2.py"""
import json, os, re, struct
AQ = os.path.dirname(os.path.abspath(__file__)); G = AQ + '/../gerado/'; J = os.environ['JOGO'] + '/data-pc/'; U = set()
def an(o):
    if isinstance(o, dict):
        if o.get('a') == 6 and isinstance(o.get('n'), str): U.add(o['n'])
        for v in o.values(): an(v)
    elif isinstance(o, list): [an(v) for v in o]

for i in range(1, 9): an(json.load(open(G + f'd{i}.json', encoding='utf-8')))
U |= {'counter_indicator', 'land_dust', 'bullets_hit_metal', 'explosion_orange', 'explosion_new', 'ui_pickup'}; Z = {f[:-4].lower() for f in os.listdir(J + 'canims')}; S = {}; mau = []
def ps(b, o): n = b[o]; s = b[o + 1:o + 1 + n]; return (s.decode('latin1'), o + 1 + n) if all(32 <= c < 127 for c in s) and len(s) == n else (None, o)
TROCA = {('explosion_ground_1', 'bang'): ['grenadeexplosion', 'grenadeexplosion', 'grenadeexplosion'], ('explosion_bigfire', 'bigbang'): ['explosions_source', 'explosions_source', 'bigbang'],
    ('explosion_propane_big', 'propane_explosion'): ['explosions_source', 'explosions_source', 'bigbang'], ('gibs_eyeball_2', 'corpse_blood'): ['gibs_eyeball_2', 'blood_hits_all', 'corpse_blood'], ('blood_50cal', 'blood_50cal'): ['blood_50cal', 'blood_shankpounce', 'blood_50cal']}
for n in sorted(U):
    p = J + 'fx/' + n.lower().replace('.fx', '') + '.fx'
    if not os.path.exists(p): mau.append(n); continue
    b = open(p, 'rb').read(); A = []; tr = [0, 0, 0]
    for m in re.finditer(rb'TRN2|ANIM', b):
        o = m.start() + 4
        if m.group() == b'TRN2':
            o += 12; v = []
            for _ in range(3):
                k = struct.unpack_from('<I', b, o)[0]
                if k > 40: break
                v.append(struct.unpack_from('<f', b, o + 8)[0] if k else 0); o += 4 + 8 * k
            tr = v if len(v) == 3 else [0, 0, 0]; continue
        ini, _, dur = struct.unpack_from('<fff', b, o); sh, q = ps(b, o + 12); cor = b[q + 4:q + 8]; ok = None
        for k in range(q + 40, min(len(b) - 3, q + 400)):
            s, e = ps(b, k)
            if s and s.lower() in Z:
                a, e2 = ps(b, e)
                if a: bu, _ = ps(b, e2); ok = (k, s, a, bu if bu and bu.lower() in Z else ''); break
        if not ok: mau.append((n, 'ANIM')); continue
        k = ok[0]; e = []
        for back in (40, 20):
            t = struct.unpack_from('<Iffff', b, k - back); e.append(t[2] if t[0] == 2 and .01 < abs(t[2]) < 50 else 1)
        A.append([ok[1].lower(), (ok[3] or ok[1]).lower(), ok[2].lower(), round(tr[0], 1), round(tr[1], 1), round(tr[2], 3), round(e[0], 3), round(e[1], 3), round(dur, 3), round(ini, 3), cor.hex()]); 
    l = n.lower(); t = 'fogo' if re.search('fire|imolation|torch|flame', l) else 'sangue' if 'blood' in l or 'gib' in l else 'faisca' if re.search('spark|bullets|metal|lamp|shell|flash', l) else 'po'
    A = [a for a in A if a[0] not in ('dust_run', 'skid_stop_dust')]   # no original estes dois vem sem quadros
    if not A and 'dust' in l: S[n] = dict(a=[], p='po'); continue
    for a in A:      # fontes que so trazem o movimento: as pecas estao noutra folha do jogo (mesma animacao ou a mais parecida)
        if (a[0], a[2]) in TROCA: a[:3] = TROCA[a[0], a[2]]
    S[n] = dict(a=A, p=t if b.count(b'PTCL') else '')
json.dump(S, open(G + 'efeitos.json', 'w')); F = sorted({a[0] for v in S.values() for a in v['a']} | {a[1] for v in S.values() for a in v['a']}); print('efeitos', len(S), 'com animacao', sum(bool(v['a']) for v in S.values()), 'fontes', len(F), 'problemas', mau); print({k: S[k] for k in ('blood_crate_smash', 'hits_ultra', 'counter_indicator', 'blood_7', 'pistol_fire')})
