"""dados2.py <jogo> <numero da fase>. Shank 2: regras, atributos, areas de golpe, chao, camaras e acontecimentos da fase num so JSON compacto (gerado/dados2.json). dados2.py <jogo> <fase1.json> <fase>"""
import sys, os, json, struct, glob, zipfile, collections
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../tools']; import lua_texto, slev2, canim3
J, NF = sys.argv[1:3]; FJ = AQ + f'/../estudo/f{NF}.json'; FN = json.load(open(FJ))['fase']; R = AQ + '/../estudo/regras/'; G = AQ + '/../gerado/'; D = json.load(open(FJ)); BO = json.load(open(G + 'bonecos.json')); le = lambda t, o: json.load(open(R + t + '/' + o + '.json', encoding='utf-8')); lo = lambda s: (s or '').lower(); fora = collections.Counter()
def tg(s): return [t for t in lo(s).split() if t] if isinstance(s, str) else [lo(t) for t in s or []]
H = canim3_h = lambda s: __import__('functools').reduce(lambda h, c: (c + (h << 6) + (h << 16) - h) & 0xffffffff, s.lower().encode('latin1', 'replace'), 0)
CMP = {'EQ': 4, 4: 4, 6: 4, 'GT': 5, 'GTEQ': 6, 9: 6, 'LT': 7, 11: 7, 'LTEQ': 8, 13: 8, 'NEQ': 9}; n6 = lambda v: round(v, 5) if isinstance(v, float) else v
def saida(a):   # de onde sai (peca do boneco) e para onde vai; so o que nao e o normal
    b = lo(a.get('bodypart')) + ('#1' if a.get('bodypart') and a.get('skipbone') else ''); r = dict(b=b, am=bool(a.get('aimattarget')), ba=bool(a.get('useboneangle')), sd=bool(a.get('usestickdir')), an=n6(a.get('angle') or 0), ar=n6(a.get('anglenoise') or 0), vr=n6(a.get('speednoise') or 0)); return {k: v for k, v in r.items() if v}
def C(c):
    if not c: return None
    t = c.get('type')
    if t in ('and', 'or'): return dict(o=1 if t == 'and' else 2, c=[C(x) for x in c.get('children') or []])
    if t in ('not', 3): return dict(o=3, n=C(c['node']))
    if t in CMP: return dict(o=CMP[t], l=C(c['lnode']), r=C(c['rnode']))
    if t in ('Constant', 16, 18): return dict(o=10, v=n6(c['val']))
    if t == 'CounterValue': return dict(o=11, v=lo(c['name']))
    if t == 'GetValue': return dict(o=12, v=lo(c['ValueName']))
    if t == 'bool': return dict(o=13, v=lo(c['val']))
    if t == 'hastag': return dict(o=14, s=lo(c['source']), t=lo(c['tag']))
    if t == 'checkcontrol': return dict(o=15, b=c['controlval'], t=c['checktype'], h=n6(c.get('thresh', 0)), l=bool(c.get('lessthan')))
    if t == 'checkstick': return dict(o=16, a=n6(c.get('angle1', 9)), b=n6(c.get('angle2', -9)), l=c.get('lowmag', 0), h=c.get('highmag', 3), i=bool(c.get('ignoreangle')))
    if t == 'probe': return dict(o=17, x=c['offset'][0], y=c['offset'][1], w=c['size'][0], h=c['size'][1], e=bool(c.get('otherteam')), m=bool(c.get('ownteam')), p=bool(c.get('characters')), j=bool(c.get('props')), f=bool(c.get('facingme')), c=C(c.get('condition')))
    if t == 'geoprobe': return dict(o=18, a=c['pt1'], b=c['pt2'], t=lo(c.get('tag')) if c.get('musthavetag') else '')
    if t == 'cangrabtoken': return dict(o=19, v=lo(c['token']))
    if t == 30: return dict(o=20, s=30 if c['Selector'] == 5 and c.get('Tag') else c['Selector'], t=lo(c.get('Tag')), n=C(c['node']))
    if t == 27: return dict(o=21, t=lo(c['Tag']))
    if t == 35: return dict(o=22, a=ARMAS.get(c['weaponhash'], '?%d' % c['weaponhash']))
    if t == 21: return dict(o=23, a=c['minval'], b=c['maxval'])
    fora['cond %s' % t] += 1; return dict(o=10, v=False)
ARMAS = {**{H(x): x for x in ('saw', 'pistols', 'sledgehammer', 'shotgun', 'machete', 'throwingknives')}, H('chainsaw'): 'saw'}
def dano(d): w = d.get('warp'); return dict(d=d['damage'], k=n6(d['knockbackspeed']), a=n6(d['knockbackangle']), g=n6(d['knockbackgroundspeed']), t=tg(d['tags']), s=d.get('staminadrain', 0), z=n6(d.get('freezetime', 0)), td=d.get('targetdistance', 0) if d.get('setdistance') else -1, tt=n6(d.get('targetdistancetime', 0)), po=bool(d.get('targetdistancepushonly')), h=bool(d.get('harmless')), n=tg(d.get('nullifies')), na=bool(d.get('nullall')))
IGN = {'setrumble', 'addspawnpoint', 'looplayer', 'reparent', 'telemetryposaction', 'trackedaction', 'addaimer', 'clearaimers', 'DynamicParallax', 'unlockcollectible', 'revive'}
def evn(h): return '' if not h else nomes.get(h & 0xffffffff, '#%d' % h)
def AS(L): return [x for x in (A(a) for a in (L if isinstance(L, list) else [L]) if a) if x]
def forma(r):
    if not r: return None
    if r.get('Type') == 2: return dict(r=[r['Position'][0], r['Position'][1], r['Position'][0] + r['Size'][0], r['Position'][1] + r['Size'][1]])
    V = r.get('Vertices') or []; xs = [v[0] for v in V]; ys = [v[1] for v in V]; return dict(r=[min(xs), min(ys), max(xs), max(ys)], v=[n6(float(q)) for v in V for q in v]) if V else None
SEQ = lambda q: None if not q else dict(k=q.get('Ticks', 0), a=AS(q.get('Actions')), s=SEQ(q.get('Next')))
def A(a):
    t = a.get('Type'); l = lo(t if isinstance(t, str) else '')
    if t in IGN: return None
    if l == 'playsound':
        q = lo(a.get('action')); return dict(a=1, s=lo(a.get('sound')), q=q, **(dict(p=lo(a.get('paramname')), v=a.get('param')) if a.get('paramname') else {}))
    if l == 'ifthenelse': return dict(a=2, c=C(a['condition']), i=AS(a.get('ifactions')), e=AS(a.get('elseactions')))
    if l == 'setspeed': s = a.get('speed') or [0, 0]; return dict(a=3, k=a['action'], x=n6(float(s[0])), y=n6(float(s[1])))
    if l == 'counteraction': return dict(a=4, k=lo(a['action']), n=lo(a['name']), v=n6(a.get('value', 0)), r=n6(a.get('rate', 0)), l=n6(a.get('limit', 0)), z=n6(a.get('random', 0) or 0))
    if l == 'docommonaction': return dict(a=5, n=lo(a['name']))
    if l == 'spawnfx': o = a.get('offset') or [0, 0]; return dict(a=6, n=lo(a['fx']), x=n6(o[0]), y=n6(o[1]), b=lo(a.get('bone')) + ('#1' if a.get('bone') and a.get('skipbone') else ''), f=bool(a.get('follow')), z=n6(a.get('scale', 1)), r=n6(a.get('rotation', 0) or 0), t=bool(a.get('behind')), m=bool(a.get('flipx')))
    if l in ('stopfx', 'killfollowfx', 'despawnfx'): return dict(a=7, n=lo(a.get('FX') or a.get('name')))
    if l == 'spawnar': return dict(a=8, d=dano(a['fulldamage']), n=a.get('fullhits', 1), v=a.get('maxhitspervictim', 1), g=bool(a.get('grapple')), r=H(a['regiontag']) if a.get('regiontag') else 0, nf=bool(a.get('nofacing')), hp=n6(a.get('hitperiod', 0)), eu=bool(a.get('canhitownteam')))
    if l == 'addtagwatch': return dict(a=9, e=lo(a['event']), t=lo(a['tag']))
    if l == 'vulnerabilityaction': return dict(a=10, q=a['action'] == 'add', t=lo(a['tag']))
    if l == 'spawngameobject':
        o = a.get('offset') or [0, 0]; v = a.get('velocity') or [0, 0]; return dict(a=11, n=lo(a['name']), x=n6(o[0]), y=n6(o[1]), e=lo(a.get('state')), f=a.get('facing') if not isinstance(a.get('facing'), bool) else -1, d=n6(a.get('spawndelay', 0) or 0), g=tg(a.get('Tags')), p=a.get('PaletteName') or '', s=AS(a.get('SpawnActions')), m=AS(a.get('DeathActions')), c=bool(a.get('placeonground')), vx=n6(v[0]), vy=n6(v[1]), l=a.get('depth', -1), **saida(a))
    if l == 'shoot': return dict(a=12, d=dano(a['damage']), n=a.get('totalhits', 1), b=lo(a.get('bone')), g=n6(a.get('angle', 0)), s=n6(a.get('spread', 0)), z=bool(a.get('stick')))
    if l in ('setbool', 'setfloat'): return dict(a=13, n=lo(a['var']), v=a['val'])
    if l == 'togglebool': return dict(a=14, n=lo(a['var']))
    if l in ('sendevent', 'sendeventtosupport', 'sendeventotinteract', 'sendeventtolinked', 'sendsimevent', 'sendbehaviourevent', 'sendstategraphevent'): return dict(a=15, k=['sendevent', 'sendeventtosupport', 'sendeventotinteract', 'sendeventtolinked', 'sendsimevent', 'sendbehaviourevent', 'sendstategraphevent'].index(l), e=lo(a['event']), r=a.get('range', 0) or 0, m=bool(a.get('sameteam')), o=bool(a.get('otherteam')), c=C(a.get('condition')))
    if l == 'clearcontrolbuffer': return dict(a=16)
    if l == 'pickup': o = a.get('offset') or [0, 0]; v = a.get('speed') or [0, 0]; return dict(a=17, k=a['action'], e=lo(a.get('state')), x=n6(o[0]), y=n6(o[1]), vx=n6(float(v[0])), vy=n6(float(v[1])), r=a.get('radius', 192), t=lo(a.get('tag')))
    if l == 'depthaction': return dict(a=18, d=a.get('depth', 0))
    if l == 'hitgrapplepartner': return dict(a=19, d=dano(a['damage']))
    if l == 'retire': return dict(a=20)
    if l == 'releasegrapplee': return dict(a=21, e=lo(a.get('event')), s=lo(a.get('state')), v=n6(a.get('knockbackspeed', 0)), g=n6(a.get('knockbackangle', 0)), gs=n6(a.get('knockbackgroundspeed', 0)), m=bool(a.get('matchfacing')))
    if l == 'randomaction': return dict(a=22, l=[dict(w=x.get('randomweight', x.get('weight', 1)), a=AS(x.get('action'))) for x in a['actions']])
    if l == 'selectcontext': return dict(a=23, s=30 if a['Selector'] == 5 and a.get('Tag') else a['Selector'], t=lo(a.get('Tag')), x=AS(a.get('Actions')))
    if l == 'spawnsplat': return dict(a=24, n=[lo(x) for x in a['names']], x=n6((a.get('offset') or [0, 0])[0]), z=n6((a.get('scale') or [1])[0]))
    if l == 'spawnloot': return dict(a=25)
    if l == 'conditionblock': return dict(a=26, l=[dict(c=C(x.get('condition')), a=AS(x.get('actions'))) for x in a['elements']])
    if l == 'jumpdown': return dict(a=27)
    if l == 'popcamera': return dict(a=28, i=a['id'])
    if l == 'pushcamera': return dict(a=29, i=a['id'])
    if l == 'symboloverrideaction': return dict(a=30, k=a['action'], s=lo(a['symbol']))
    if l == 'camerashake': return dict(a=31, t=n6(max(a.get('htime', 0), a.get('vtime', 0))), h=n6(a.get('hmag', 0)), v=n6(a.get('vmag', 0)))
    if l == 'timedseq': return dict(a=32, q=SEQ(a.get('Sequence')))
    if l == 'setbounds': return dict(a=33, q=a.get('action') != 'pop', r=[*a['p1'], *a['p2']] if a.get('p1') else None)
    if l == 'adjustsimspeed': return dict(a=34, v=n6(a['targetspeed']), t=n6(a.get('timetotake', 0)))
    if l == 'groundwarp': return dict(a=35, t=lo(a.get('tag')), d=a.get('maxdist', 200), g=a.get('targetdist', 0), m=n6(a.get('maxtime', .2)))
    if l == 'setonground': return dict(a=36)
    if l == 'tutorialmessage': return dict(a=37, m=a['message'], t=a.get('time', 5))
    if l == 'disablecontrol': return dict(a=38, v=bool(a['disable']))
    if l == 'grabtoken': return dict(a=39, t=lo(a['token']), w=lo(a.get('watchtag')))
    if l == 'letterboxaction': return dict(a=40, v=bool(a['activate']), t=n6(a.get('timetotake', .5)))
    if l == 'playcinematic': return dict(a=41, n=lo(a['Name']).replace('.cinema', ''))
    if l == 'enemygeneratoraction':
        p = a['params']; b = p.get('setbounds'); return dict(a=42, b=[*b['min_bounds'], *b['max_bounds']] if b else None, w=[dict(g=w.get('spawntag', 0), m=w.get('maxenemies', 9) or 9, i=n6(w.get('initialdelay', 0)), d=n6(w.get('spawndelay', 0)), t=n6(w.get('deathinterval', 0)), s=AS(w.get('StartActions')), l=AS(w.get('SpawnActions')), e=AS(w.get('EndActions'))) for w in p['Waves']])
    if l == 'spawnregiontrigger': return dict(a=43, f=forma(a.get('Region')), e=AS(a.get('EnterActions')), s=AS(a.get('ExitActions')), n=a.get('TriggerCount', 1), g=lo(a.get('TriggerTag')), t=a.get('TriggerText', ''), tg=tg(a.get('Tags')))
    if l == 'spawntrigger': return dict(a=44, c=C(a.get('Condition')), e=AS(a.get('Actions')), n=a.get('TriggerCount', 1), ev=evn(a.get('TriggerEvent')), tg=tg(a.get('Tags')))
    if l == 'despawntrigger': return dict(a=59, t=lo(a['Tag']))
    if l == 'warpcamera': return dict(a=60)
    if l == 'changepositioning': return dict(a=61, k=a['action'])
    if l == 'resetstamina': return dict(a=62)
    if l == 'setnamedpair': return dict(a=63, k=lo(a['key']), v=lo(a['val']))
    if l == 'spawntargetedobjects': return dict(a=64, n=lo(a['object']), s=lo(a['state']), r=a['maxrange'], m=a['maxnum'])
    if l == 'setaimtarget': return dict(a=65, k=a['action'])
    if l == 'addareaeffect': return dict(a=45, r=[*a['lower'], *a['upper']], f=bool(a.get('fatal')), e=lo(a.get('enterevent')), h=n6(a.get('healthrate', 0)))
    if l == 'uititleaction': return dict(a=46, t=[a.get('text1', ''), a.get('text2', ''), a.get('text3', '')], d=a.get('duration', 3))
    if l == 'showhudaction': return dict(a=47, v=bool(a['show']))
    if l == 'teleport': return dict(a=48, x=a['target'][0], y=a['target'][1], e=lo(a.get('state')))
    if l == 'pounce': return dict(a=49, v=a['speed'], g=n6(a['angle']), h=a['maxheight'])
    if l == 'healthdelta': return dict(a=50, v=n6(a['amount']), p=bool(a.get('aspercent')))
    if l == 'gotostate': return dict(a=51, s=lo(a['state']))
    if l == 'pegeffectaction': return dict(a=52, n=lo(a['filename']).replace('.peg', ''), s=bool(a.get('stop')), c=lo(a.get('category')), i=a.get('id', 0))
    if l == 'unlockitem': return dict(a=53, n=lo(a['name']))
    if l == 'switchweapon': return dict(a=54, n=lo(a['name']))
    if l == 'linkobjects': return dict(a=55, l=lo(a['link']), b=lo(a.get('backlink')), r=a.get('radius', 0), c=C(a.get('condition')))
    if l == 'setthrust': return dict(a=56, x=n6(a['thrust'][0]), y=n6(a['thrust'][1]))
    if l == 'setbrush': o = a.get('offset') or [0, 0]; z = a.get('scale') or [0, 0]; return dict(a=57, q=a.get('action', 0), x=n6(o[0]), y=n6(o[1]), w=n6(z[0]), h=n6(z[1]), t=tg(a.get('tags')))
    if l == 'shimmyreposition': o = a['offset']; return dict(a=58, x=o[0], y=o[1])
    fora[l or t] += 1; return None
def TR(L):
    o = []
    for t in (L if isinstance(L, list) else [L] if L else []):
        k = t.get('transitiontype'); r = {}
        if t.get('condition'): r['c'] = C(t['condition'])
        if t.get('actions'): r['x'] = AS(t['actions'])
        if t.get('weight', 1) != 1: r['w'] = t['weight']
        if k == 'shared': r['s'] = lo(t['sharedset'])
        elif k == 'compound': r['t'] = TR(t.get('transitions'))
        elif k == 'random': r['r'] = TR(t.get('transitions'))
        elif k == 'null': r['z'] = True
        else: r['d'] = lo(t.get('dest'))
        o.append(r)
    return o
def EV(L):
    o = {}; s = []
    for e in (L if isinstance(L, list) else []):
        if e.get('handlertype') == 'shared' or 'shared' in e: s.append(lo(e['shared'])); continue
        o.setdefault(lo(e['event']), []).append(dict(x=AS(e.get('actions')), t=TR(e.get('transitions')), **({'c': C(e['condition'])} if e.get('condition') else {})))
    return o, s
def AT(L):   # pela ordem do tempo; os contados a partir do fim (negativos) ficam como estao no original
    o = [dict(t=n6(float(t['attime'])), x=AS(t['action'])) for t in L]; return sorted(o, key=lambda q: q['t']) if all(q['t'] >= 0 for q in o) else o
def SUB(t):   # variante de um estado: alem da animacao pode trazer os seus tempos (os disparos no chao estao aqui), etiquetas e saidas
    r = dict(an=lo(t.get('anim')), du=n6(t.get('duration', -1)), g=tg(t.get('tags')))
    if t.get('condition'): r['c'] = C(t['condition'])
    if t.get('weight', 1) != 1: r['w'] = t['weight']
    for a, b, f in (('en', 'on_enter', AS), ('nw', 'on_new_enter', AS), ('ex', 'on_exit', AS), ('at', 'at_time', AT), ('tr', 'transitions', TR)):
        v = f(t[b]) if t.get(b) else None
        if v: r[a] = v
    if t.get('time_tags'): r['tt'] = [[n6(x['starttime']), n6(x['endtime']), *tg(x['tag'])] for x in t['time_tags']]
    if t.get('playmode') == 'loop': r['lp'] = True
    return r
def grafo(n):
    g = le('stategraphs', n)['StateGraph']; L = lambda k: g.get(k) if isinstance(g.get(k), list) else []; E = {}
    for s in L('States'):
        ev, sh = EV(s.get('events')); u = lo(s['name']); q = dict(n=u, an=lo(s.get('anim')) or u, du=n6(s.get('duration', -1)), g=tg(s.get('tags')))
        for a, b, f in (('en', 'on_enter', AS), ('nw', 'on_new_enter', AS), ('ex', 'on_exit', AS), ('st', 'start_transitions', TR), ('tr', 'transitions', TR), ('nd', 'end_transitions', TR)):
            v = f(s.get(b)) if s.get(b) else None
            if v: q[a] = v
        if ev: q['ev'] = ev
        if sh: q['sh'] = sh
        if s.get('playmode') == 'loop': q['lp'] = True
        if s.get('time_tags'): q['tt'] = [[n6(t['starttime']), n6(t['endtime']), *tg(t['tag'])] for t in s['time_tags']]
        if s.get('condition_tags'): q['ct'] = [dict(a=n6(t['starttime']), b=n6(t['endtime']), c=C(t['condition']), g=tg(t['tag'])) for t in s['condition_tags']]
        if s.get('at_time'): q['at'] = AT(s['at_time'])
        if s.get('substates'): q['sb'] = [SUB(t) for t in s['substates']]
        E[u] = q
    de, _ = EV(L('DefaultEvents')); ce = {}
    for c in L('CommonEvents'): a, b = EV(c['events']); ce[lo(c['name'])] = a
    return dict(E=E, D=de, S=ce, A={lo(c['name']): AS(c.get('actions')) for c in L('CommonActions')}, T={lo(c['name']): TR(c.get('transitions')) for c in L('CommonTransitions')})
def cerebro(n):
    g = le('behaviourgraphs', n)['BehaviourGraph']; de, _ = EV(g.get('events')); return dict(d=lo(g['defaultstate']), D=de, E={lo(s['name']): dict(n=lo(s['name']), g=tg(s.get('tags')), ev=EV(s.get('events'))[0], tr=TR(s.get('transitions')), b=(s.get('behaviour') or {}).get('type', ''), p=(s.get('behaviour') or {}).get('params') or {}) for s in g['states']})
def atrib(o):
    a = le('attributes', o)['Attributes']; K = {c['componenttype']: c for c in a['components']}; f = K.get('physics', {}); c = K.get('combat'); i = K.get('ai'); g = K.get('grapple'); s = K.get('stategraph', {}); q = K.get('acrobatics', {}); r = dict(n=o, k=a['type'], g=tg(a['tags']), r=f.get('radius', 32), h=f.get('height', 192), pr=f.get('pushradius', 0), gm=n6(f.get('gravitymultiplier', 1)), at=f.get('groundfriction', 6), fx=bool(f.get('fixed')), bo=n6(f.get('groundbouncepercent', 0)), bl=n6(f.get('groundbouncelateralpercent', 1)), bt=f.get('bouncespeedthresh', 999), be=lo(f.get('bounceevent')), io=bool(f.get('ignoreonewayplatforms')), P=BO[o]['p'], L=BO[o]['a'], no=lo(BO[o]['no']), sg=lo(s.get('statefile')), s0=lo(s.get('defaultstate')), pal=bool(K['viz'].get('inheritPalette')))
    if c: r['c'] = dict(hp=c['maxhealth'], v=bool(c.get('turnsonhit')), st=c.get('maxstamina', 0), sr=c.get('staminaregenrate', 0), sd=n6(c.get('staminaregendelay', 0)), m=[[lo(m['tag']), n6(m['multiplier'])] for m in c.get('damagemultipliers') or []], i=bool(c.get('invincible')), dn=c.get('numcashobjects', 0), dv=c.get('basecashvalue', 0), am=n6(c.get('baseattackmod', 1)), ch=bool(c.get('consumeshit')), lp=n6(c.get('lootdroppercent', 0)), lt=[[lo(l['attrib']) if lo(l['attrib']) in D['objetos'] else '', n6(l.get('weight', 1))] for l in c.get('loottable') or []])
    if i: r['ia'] = dict(b=lo(i.get('bgraph')), v=i.get('visionrange', 2000), pr=i.get('proxrange', 200), o=i.get('hearingrange', 1000))
    if g: r['ag'] = dict(b=lo(g.get('buildname')), n=lo(g.get('grapplenode')), s=bool(g.get('canbegrappled')))
    if K.get('pickup'): r['pk'] = {k: v for k, v in K['pickup'].items() if isinstance(v, (int, float, str, bool))}
    if q: r['ac'] = {k: q[k] for k in ('shimmyoffset', 'laddergraboffset', 'swingoffset', 'swinggrabradius', 'ziplinespeed', 'shimmygraboffset', 'swinghangdist') if k in q}
    return r
def golpes():   # areas de cada golpe por animacao, e a poeira/efeitos marcados na propria animacao
    nome = {}; O = {}; fx = {}
    for s in sorted({s for b in BO.values() for s in b['a']}):
        z = zipfile.ZipFile(next(p for p in glob.glob(J + '/data-pc/canims/*.zip') if os.path.basename(p)[:-4].lower() == s)); A_, _ = canim3.ler(z.read(next(n for n in z.namelist() if n.endswith('.canim'))))
        for a in A_.values(): nome.update({H(e[0]): e[0].lower() for e in a['etiquetas']})
        p = [p for p in glob.glob(J + '/data-pc/canim-meta/*') if os.path.basename(p).lower() == s + '.canim-meta']
        if not p: continue
        b = open(p[0], 'rb').read(); o = 0; _, = struct.unpack_from('<I', b, 0); o = 4
        while o + 8 <= len(b):
            no, n = struct.unpack_from('<II', b, o); o += 8
            for _ in range(n):
                m = b[o:o + 4]; no2, an, t0, t1, i = struct.unpack_from('<IIffI', b, o + 4); o += 24
                if m == b'MHIT':
                    k, = struct.unpack_from('<I', b, o); o += 4; K = []
                    for _ in range(k): t, q = struct.unpack_from('<fI', b, o); o += 8; P = struct.unpack_from('<%df' % (2 * q), b, o); o += 8 * q; K.append([n6(t), round(min(P[::2])), round(min(P[1::2])), round(max(P[::2])), round(max(P[1::2]))])
                    e, = struct.unpack_from('<I', b, o); o += 4; T = list(struct.unpack_from('<%dI' % e, b, o)); o += 4 * e
                    if an in nome: O.setdefault(nome[an], []).append(dict(a=n6(t0), b=n6(t1), k=K, g=T, f=s))
                    else: fora['golpe sem animacao'] += 1
                elif m == b'MACT':
                    c = sh = 0
                    while True:
                        x = b[o]; o += 1; c |= (x & 127) << sh; sh += 7
                        if x < 128: break
                    L = lua_texto.abre(b[o:o + c].decode('latin1')); o += c; a = A(L.get('Action') or {})
                    if a and an in nome: fx.setdefault(nome[an], []).append(dict(t=n6(t0), x=[a], f=s))
                elif m == b'MCOL':
                    k, = struct.unpack_from('<I', b, o); o += 4; K = []
                    for _ in range(k):
                        t, q = struct.unpack_from('<fI', b, o); o += 8; P_ = []
                        for _ in range(q): v = struct.unpack_from('<4fBI', b, o); o += 21 + 4 * v[5]; P_.append([*[round(x) for x in v[:4]], v[4], [nomes.get(h, '%08x' % h) for h in struct.unpack_from('<%dI' % v[5], b, o - 4 * v[5])]])
                        K.append([n6(t), P_])
                    e, = struct.unpack_from('<I', b, o); o += 4 + 4 * e
                    COL.setdefault(s, {}).setdefault(nome.get(an, '%08x' % an), []).append(dict(a=n6(t0), b=n6(t1), k=K))
                else: raise ValueError((s, o, m))
    return O, fx
COL = {}; P = f'{J}/data-pc/levels/{FN}/'; F = lua_texto.abre(open(P + FN + '.lua', encoding='utf8', errors='replace').read()); CM = lua_texto.abre(open(P + 'cameras.lua', encoding='utf8', errors='replace').read())['Cameras']
nomes = {}   # nomes das etiquetas do chao, procurados em todos os textos das regras
import re
for f in glob.glob(R + '*/*.json'):
    for w in set(re.findall(r'[A-Za-z_0-9]+', open(f, encoding='utf-8').read())): nomes[H(w)] = w.lower()
for w in set(re.findall(r'[A-Za-z_0-9]+', open(P + FN + '.lua', encoding='utf8', errors='replace').read())): nomes.setdefault(H(w), w.lower())
SL = slev2.parse(P + FN + '.slev'); S = SL['segs']; semn = collections.Counter(); SG = []
for s in S:
    t = [nomes.get(h) or semn.update(['%08x' % h]) or '%08x' % h for h in s['t']]; SG.append([*[n6(x) for x in s['p']], s['f'], t])
def pendura():   # pontos de balanco; depois beirais (escadas na vertical) com etiquetas
    b, o = SL['b'], SL['o'] + 17; n, = struct.unpack_from('<I', b, o); o += 4; B = [[n6(v) for v in struct.unpack_from('<2f', b, o + 8 * i)] for i in range(n)]; o += 8 * n + 4; n, = struct.unpack_from('<I', b, o); o += 4; E = []
    for _ in range(n): x = struct.unpack_from('<4f', b, o); k, = struct.unpack_from('<I', b, o + 16); E.append([*[n6(v) for v in x], [nomes.get(h, '?') for h in struct.unpack_from('<%dI' % k, b, o + 20)]]); o += 20 + 4 * k
    n, = struct.unpack_from('<I', b, o); o += 4   # tirolesas: cabos inclinados
    for _ in range(n): x = struct.unpack_from('<4f', b, o); k, = struct.unpack_from('<I', b, o + 16); E.append([*[n6(v) for v in x], ['zipline']]); o += 20 + 4 * k
    return B, E
BAL, BEI = pendura(); print('balancos', BAL, 'beirais', BEI)
def camara(c):
    p = c['Parameters']; r = dict(i=p['id'], d=n6(p.get('ease_duration', 1)), k=c['Type'][0], z=n6(c.get('zoom', .7)))
    if c['Type'].startswith('Rail'):
        N_ = {int(k[4:]): v['position'] for k, v in c.items() if k.startswith('node')}; r['e'] = [[*N_[v['node1']], *N_[v['node2']], n6(v.get('zoom', .7)), *(v.get('worldoffset') or [0, 0])] for k, v in c.items() if k.startswith('edge') and v['node1'] in N_ and v['node2'] in N_]
    if c.get('target'): r['p'] = c['target']
    if c['Type'].startswith('Boss'): r.update(z0=c['minzoom'], z1=c['maxzoom'], g=lo(c['tag']))
    return r
import vlev2; L0 = next(l for l in vlev2.parse(P + FN + '.vlev')['layers'] if l['id'] == 1); NV = dict(larg=L0['w'], alto=L0['h']); gp = open(G + os.environ['CONSOLE'] + f'/dados/{NF}.pak', 'rb').read(8000) if os.path.exists(G + os.environ['CONSOLE'] + f'/dados/{NF}.pak') else b'\0' * 8000; ng, = struct.unpack_from('<H', gp, 8); cab = struct.calcsize('<4sHHHHIffff') + 4; GR = [struct.unpack_from('<ffffffffffBBHII', gp, cab + 52 * i)[10] for i in range(ng)]
ck = [F['Checkpoints']['Initial'], *F['Checkpoints']['Checkpoints']]; O, fx = golpes(); r5 = lambda v: [n6(float(x)) for x in v]
import importlib; sys.argv = [sys.argv[0], J, FJ, '3ds']; JG = D['objetos'][0]; b2 = importlib.import_module('bonecos2'); MC = {}
for f in BO[JG]['a']:   # onde a mao segura o poste em cada animacao
    _, _, A_, _ = b2.abre(f)
    for a in A_.values():
        et = sorted(a['etiquetas'], key=lambda e: e[1])
        for n_, i_ in et:
            if n_.startswith(('pole_', 'side_')):
                for c in a['camadas']:
                    for e in c[3]:
                        if a['nomes'][e[2]].lower() == 'pole_marker' and e[0] <= i_ < e[0] + e[1]: MC[n_.lower()] = [round(e[4][4]), round(e[4][5])]
print('marcas', MC)
for t_ in (O, fx):      # o mesmo nome de animacao em varias fontes: guarda de qual e cada area; sozinho, nao precisa
    for L_ in t_.values():
        if len({q_['f'] for q_ in L_}) == 1: [q_.pop('f') for q_ in L_]
X = dict(GRAFO={g: grafo(g) for g in D['grafos']}, CEREBRO={c: cerebro(c) for c in D['cerebros']}, ATRIB={o: atrib(o) for o in D['objetos']}, GOLPES=O, EFANIM=fx, SOLIDO=COL, FASE=dict(marca=MC, bal=BAL, bei=BEI, jog=JG, larg=NV['larg'], alto=NV['alto'], seg=SG, cam=[camara(c) for c in CM], acoes=AS(F['Actions']), pontos=[dict(n=c['Name'], s=r5(c['SpawnLocation0']), e=lo(c.get('StartAnim')), d=bool(c.get('FaceRight', True)), a=AS(c['Actions'])) for c in ck], frente=GR, tons={}, salas=[], cams=[]))
for k_, f_ in (('FX', 'efeitos'), ('SONS', 'sons'), ('OSSOS', 'ossos')): X[k_] = json.load(open(G + f_ + '.json')) if os.path.exists(G + f_ + '.json') else {}
json.dump(X, open(os.environ.get('SAIDA_D', G) + f'd{NF}.json', 'w'), separators=(',', ':')); print({k: len(json.dumps(v, separators=(',', ':'))) // 1024 for k, v in X.items()}, 'KB'); print('fora', dict(fora)); print('etiquetas do chao', collections.Counter(t for s in SG for t in s[5]).most_common(20), 'frente', GR); print('maiores', sorted(((len(json.dumps(v)) // 1024, k) for k, v in X['GRAFO'].items()), reverse=True)[:8])
