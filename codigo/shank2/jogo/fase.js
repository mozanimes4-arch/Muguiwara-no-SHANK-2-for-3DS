'use strict';
// Shank 2: chao e paredes, cerebros, acontecimentos da fase, camara e o passo do jogo.
let SEG = [], CHAO = [], TETO = [], MURO = [], numF = 0; const DIF = [.5, .8, 1.25];
const poeSeg = s => { const dx = s[2] - s[0], dy = s[3] - s[1]; SEG.push(s); if (Math.abs(dx) >= Math.abs(dy) * .97) (dx > 0 ? CHAO : TETO).push(s); else MURO.push(s); };
// os segmentos fixos da fase ficam repartidos por faixas de 512 pontos: quem se move so olha para os que estao perto. Os dos objetos (poucos) vem sempre depois, na ordem de sempre
let FAIXA = { m: [], c: [], s: [] }, SOLTO = { m: [], c: [], s: [] };
function faixaDe(k, x, folga) { const i = Math.floor(x / 512) + 8, F = FAIXA[k]; if (F[i]) return F[i]; while (F.length < i) F.push(null); const a = (i - 8) * 512 - folga, b = a + 512 + 2 * folga, L = []; for (const s of FASE.seg) { const dx = s[2] - s[0], dy = s[3] - s[1], deita = Math.abs(dx) >= Math.abs(dy) * .97; if (k == 'm' && deita || k == 'c' && !(deita && dx > 0)) continue; if (Math.max(s[0], s[2]) >= a && Math.min(s[0], s[2]) <= b) L.push(s); } F[i] = L; return L; }
const LM = [null, null], LC = [null, null], LS = [null, null], VAZIA = [];
const muros = (x, d) => { if (d > 480 || x < -4000) { LM[0] = MURO; LM[1] = VAZIA; } else { LM[0] = faixaDe('m', x, 512); LM[1] = SOLTO.m; } return LM; };
const chaos = x => { if (x < -4000) { LC[0] = CHAO; LC[1] = VAZIA; } else { LC[0] = faixaDe('c', x, 2); LC[1] = SOLTO.c; } return LC; };
const segs = (x, d) => { if (d > 500 || x < -4000) { LS[0] = SEG; LS[1] = VAZIA; } else { LS[0] = faixaDe('s', x, 512); LS[1] = SOLTO.s; } return LS; };
const poeSolto = s => { const n = MURO.length, c = CHAO.length; poeSeg(s); SOLTO.s.push(s); if (MURO.length > n) SOLTO.m.push(s); if (CHAO.length > c) SOLTO.c.push(s); };
const tiraDe = (L, s) => { const i = L.indexOf(s); if (i >= 0) L.splice(i, 1); };
function abreFase(n) {   // regras, objetos e chao de uma fase; o que era da anterior fica livre
  if (numF == n) return; numF = n; jog = null; ents = []; pess = []; for (const k in TABS) delete TABS[k]; GRAFO = {}; CEREBRO = ATRIB = FASE = null; soltaTela();
  if (!INDG) { INDG = N_dados('INDG'); GOLPES = N_dados('GOLPES'); EFANIM = N_dados('EFANIM'); SOLIDO = N_dados('SOLIDO'); OSSOS = N_dados('OSSOS'); }
  FASE = N_dados('FASE.' + n); ATRIB = N_dados('ATRIB.' + n); CEREBRO = N_dados('CEREBRO.' + n); for (const g of FASE.gr) GRAFO[g] = N_dados('G' + INDG[g]); MARCA = FASE.marca || {};
}
let INDG = null;
function soltaFase() { limpaMundo(); numF = 0; jog = null; SEG = []; CHAO = []; TETO = []; MURO = []; FAIXA = { m: [], c: [], s: [] }; SOLTO = { m: [], c: [], s: [] }; for (const k in TABS) delete TABS[k]; GRAFO = {}; CEREBRO = ATRIB = FASE = null; MARCA = {}; mundo.quemBateu = null; mundo.lig = {}; mundo.v = {}; mundo.alvo = null; soltaTela(); }   // nada da fase antiga fica preso: a limpeza da memoria leva tudo
function poeChao() { SEG = []; CHAO = []; TETO = []; MURO = []; FAIXA = { m: [], c: [], s: [] }; SOLTO = { m: [], c: [], s: [] }; for (const s of FASE.seg) poeSeg(s); }
// ---------- objetos com chao e paredes proprios (contentores, elevadores, barcos): os segmentos acompanham a animacao ----------
function soltaSol(e) { for (const s of e.sol) { tiraDe(SEG, s); tiraDe(CHAO, s); tiraDe(TETO, s); tiraDe(MURO, s); tiraDe(SOLTO.s, s); tiraDe(SOLTO.c, s); tiraDe(SOLTO.m, s); for (const q of ents) { if (q.chao == s) { q.chao = null; } if (q.muroPreso == s) q.muroPreso = null; } } e.sol = null; e.solK = null; }
function levaChao(e) {   // o chao posto por um objeto anda com ele e leva quem esta em cima
  const b = e.br, dx = e.x - e.brX, dy = e.y - e.brY; if (!dx && !dy) return; e.brX = e.x; e.brY = e.y; b[0] += dx; b[2] += dx; b[1] += dy; b[3] += dy;
  for (const q of ents) if (q.chao == b && q != e && !q.fora) { q.x += dx; q.y = b[1]; }
}
function passaSol(e) {
  let k = null; const S = SOLIDO, T = e.an && e.an.dur ? Math.min(e.t, e.an.dur) : e.t; if (e.solN != e.anN) { e.solN = e.anN; const Q = []; for (const f of e.A.L) { const F = S[f], M = F && F[e.anN]; if (M) Q.push(M); } e.solM = Q; } for (const M of e.solM) { for (const m of M) { if (T < m.a - .02 || T > m.b + .07 && m.b < e.dur - .05) continue; k = m.k[0]; for (const q of m.k) if (q[0] <= T + .001) k = q; break; } if (k) break; }
  if (e.caixa) k = e.caixa; if (!k || e.v.nocollision) { if (e.sol) soltaSol(e); return; }
  const P = k[1]; if (e.sol && (e.sol.length != P.length || e.solK != k && !mesmos(e.solK, k))) { const V = []; for (const q of ents) if (q.chao && q.chao.length > 6 && q.chao[6] == e && q != e) V.push(q); soltaSol(e); faSol(e, k); for (const q of V) { const c = chaoEm(q.x, q.y + 40, q.y - 60, null); if (c) q.chao = c; } return; }
  if (!e.sol) { faSol(e, k); return; }
  let R = null; for (let i = 0; i < P.length; i++) { const s = e.sol[i], p = P[i], n = e.f > 0 ? [e.x + p[0], e.y + p[1], e.x + p[2], e.y + p[3]] : [e.x - p[2], e.y + p[3], e.x - p[0], e.y + p[1]], dx = n[0] - s[0], dy = n[1] - s[1]; if (!dx && !dy) continue;
    if (Math.abs(n[2] - n[0]) > Math.abs(n[3] - n[1])) { if (!R) R = ents.filter(q => q.chao && q != e && !q.fora && q.chao[6] == e); for (const q of R) if (q.chao == s) { q.x += dx; q.y += dy; if (dy) q.y = altC(n, Math.max(n[0], Math.min(n[2], q.x))); } }
    s[0] = n[0]; s[1] = n[1]; s[2] = n[2]; s[3] = n[3]; }
}
const mesmos = (a, b) => { if (a[1].length != b[1].length) return false; for (let i = 0; i < a[1].length; i++) { const p = a[1][i], q = b[1][i]; if (Math.sign(p[2] - p[0]) != Math.sign(q[2] - q[0]) || Math.sign(p[3] - p[1]) != Math.sign(q[3] - q[1])) return false; } return true; };
function faSol(e, k) { e.sol = []; e.solK = k; for (const p of k[1]) { const s = e.f > 0 ? [e.x + p[0], e.y + p[1], e.x + p[2], e.y + p[3], p[4], p[5], e] : [e.x - p[2], e.y + p[3], e.x - p[0], e.y + p[1], p[4], p[5], e]; e.sol.push(s); poeSolto(s); } }
let nVar = 0, zonas = [], gatilhos = [], areas = [], ondas = [], filaT = [], limites = [], cams = [], semCmd = false, hudV = true, dific = 1, deus = false, vidaInf = false, pontos = 0, ponto = 0, fxs = [], tracos = [], combo = 0, comboT = 0, morteT = 0, fimFase = false;
const altC = (s, x) => s[1] + (s[3] - s[1]) * (x - s[0]) / (s[2] - s[0]);
function chaoEm(x, y0, y1, passa) {   // chao mais alto entre y1 (em baixo) e y0 (em cima)
  let m = null, h = -1e9; for (const L of chaos(x)) for (const s of L) { if (x < s[0] || x > s[2] || s == passa) continue; const a = altC(s, x); if (a <= y0 + .5 && a >= y1 - .5 && a > h) { h = a; m = s; } } return m;
}
function caiEm(e, xa, ya) { let m = null, h = -1e9; for (const L of chaos(e.x)) for (const s of L) { if (e.x < s[0] || e.x > s[2] || s == e.passa) continue; const a = altC(s, e.x), a0 = altC(s, Math.max(s[0], Math.min(s[2], xa))); if (ya >= a0 - 3 && e.y <= a + .5 && a > h) { h = a; m = s; } } return m; }
function assenta(e) { const s = chaoEm(e.x, e.y + 60, e.y - 70, null); if (s && !tem(e.A.g, 'nograv')) { e.chao = s; e.y = altC(s, e.x); e.vy = 0; } }
function cruza(x0, y0, x1, y1, t, so) {   // so: ignora as plataformas de sentido unico
  for (const L of segs(x0, Math.abs(x1 - x0))) for (const s of L) { if (so && s[4]) continue; if (t && !tem(s[5], t)) continue; const d = (x1 - x0) * (s[3] - s[1]) - (y1 - y0) * (s[2] - s[0]); if (Math.abs(d) < 1e-6) continue; const a = ((s[0] - x0) * (s[3] - s[1]) - (s[1] - y0) * (s[2] - s[0])) / d, b = ((s[0] - x0) * (y1 - y0) - (s[1] - y0) * (x1 - x0)) / d; if (a >= 0 && a <= 1 && b >= 0 && b <= 1) return true; }
  return false;
}
function parede(x, y, dx, dy, L) { let m = L; for (const s of SEG) { if (s[4]) continue; const ex = s[2] - s[0], ey = s[3] - s[1], d = dx * ey - dy * ex; if (Math.abs(d) < 1e-6) continue; const a = ((s[0] - x) * ey - (s[1] - y) * ex) / d, b = ((s[0] - x) * dy - (s[1] - y) * dx) / d; if (a > 0 && a < m && b >= 0 && b <= 1) m = a; } return m; }
// ---------- pendurado: postes, beirais, escadas e paredes ----------
let MARCA = {}; const naParede = e => { const g = e.es.g; return tem(g, 'wallup') || tem(g, 'walldown') || tem(g, 'wallclimbing') || tem(g, 'wallsliding') || (e.A.k == 'ai' || e.muroPreso && e.vy > 0) && e.es.n == 'vault' || e.es.n == 'wall_vault'; };
function pendura(e) {   // devolve verdadeiro se a figura esta presa a alguma coisa (e ja foi movida)
  if (e.poste) { if (!tem(e.es.g, 'onpole')) { e.poste = null; e.semP = .25; } else { const m = MARCA[e.anN] || [0, 215]; e.x = e.poste[0] - m[0] * e.f; e.y = e.poste[1] - m[1]; e.vx = e.vy = 0; e.chao = null; return true; } }
  if (e.shim) {
    const s = e.shim; if (!tem(e.es.g, 'onshimmy')) { e.shim = null; e.semP = .3; } else if (s[0] == s[2]) { const y0 = Math.min(s[1], s[3]), y1 = Math.max(s[1], s[3]); if (tem(e.es.g, 'shimmydown')) e.vy = -520; else if (!tem(e.es.g, 'climbing')) e.vy = 0; e.x = s[0] - 32 * e.f; e.y = Math.min(y1 - 60, e.y + e.vy * DT); if (e.y <= y0) { const c = chaoEm(e.x, y0 + 60, y0 - 90, null); e.y = c ? altC(c, e.x) : y0; if (tem(e.es.g, 'shimmydown')) { e.shim = null; if (c) { e.chao = c; e.vy = 0; manda(e, 'onland'); } else vai(e, 'fall'); } } return true; }
    else if (s[1] != s[3]) { const c = s[1] > s[3] ? 1 : -1, x0 = c > 0 ? s[0] : s[2], y0 = c > 0 ? s[1] : s[3], x1 = c > 0 ? s[2] : s[0], y1 = c > 0 ? s[3] : s[1], L = Math.sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0)), v = (e.A.ac ? e.A.ac.ziplinespeed : 0) || 1728;   // tirolesa: desce sempre para a ponta mais baixa
      e.vx = v * (x1 - x0) / L; e.vy = v * (y1 - y0) / L; e.f = x1 > x0 ? 1 : -1; e.x += e.vx * DT; const t = Math.max(0, Math.min(1, (e.x - x0) / (x1 - x0))); e.x = x0 + (x1 - x0) * t; e.y = y0 + (y1 - y0) * t - 205; return true; }
    else { if (!tem(e.es.g, 'moving')) e.vx = 0; e.x = Math.max(Math.min(s[0], s[2]) + 20, Math.min(Math.max(s[0], s[2]) - 20, e.x + e.vx * DT)); e.y = s[1] - 205; e.vy = 0; return true; }
  }
  if (e.muroPreso) {
    if (!naParede(e)) { e.muroPreso = null; return false; } const s = e.muroPreso, y1 = Math.max(s[1], s[3]), y0 = Math.min(s[1], s[3]); if (tem(e.es.g, 'wallsliding')) e.vy = Math.max(-420, e.vy - 1400 * DT); e.vx = 0; const ya = e.y; e.y += e.vy * DT; e.muro = s;
    if (e.vy > 0) for (const t of TETO) if (e.x > t[2] && e.x < t[0]) { const a = altC(t, e.x), h = e.A.h * .8; if (ya + h <= a + 1 && e.y + h > a) { e.y = a - h; e.vy = 0; if (e.G.E.wall_slide_land && !tem(e.es.g, 'wallsliding')) vai(e, 'wall_slide_land'); e.vy = -60; return true; } }
    if (e.y + 60 > y1 || e.y + 60 < y0) for (const q of MURO) if (q != s && Math.abs(q[0] - s[0]) < 6 && Math.abs(q[2] - s[2]) < 6 && (q[3] > q[1]) == (s[3] > s[1]) && e.y + 60 <= Math.max(q[1], q[3]) && e.y + 60 >= Math.min(q[1], q[3])) { e.muroPreso = q; return true; }
    if (e.y >= y1 - 8 && e.vy > 0) { const x = e.x + e.f * (e.A.r + 14), c = chaoEm(x, y1 + 40, y1 - 40, null); e.muroPreso = null; if (c) { e.x = x; e.y = altC(c, x); e.chao = c; e.vy = 0; const st = e.es; manda(e, 'onland'); if (e.es == st) vai(e, 'vault'); e.vx = 336 * e.f; } else vai(e, 'fall'); return true; }
    if (e.vy < 0) { const c = chaoEm(e.x, ya, e.y, null); if (c) { e.y = altC(c, e.x); e.chao = c; e.muroPreso = null; e.vy = 0; manda(e, 'onland'); return true; } if (e.y + 100 < y0) { e.muroPreso = null; vai(e, 'fall'); } }
    return true;
  }
  if (e.semP > 0) { e.semP -= DT; return false; } if (e.A.k != 'player') return false;
  if (!e.chao && !temEt(e, 'nopole') && e.G.E.pole_hang) for (const b of FASE.bal) if (Math.abs(b[0] - e.x - 30 * e.f) < 95 && Math.abs(b[1] - e.y - 190) < 105) { e.poste = b; if (manda(e, 'onpolegrab') && tem(e.es.g, 'onpole')) return pendura(e); e.poste = null; }
  if (temEt(e, 'canattachtoshimmy') || e.chao && e.cmd.my > .5 && tem(e.es.g, 'branch')) for (const s of FASE.bei) {
    if (s[0] == s[2]) { if (Math.abs(s[0] - e.x) > 60 || e.y < Math.min(s[1], s[3]) - 70 || e.y > Math.max(s[1], s[3]) - 70 || e.chao && !(e.cmd.my > .5)) continue; } else if (s[1] != s[3]) { if (e.chao || e.x < Math.min(s[0], s[2]) || e.x > Math.max(s[0], s[2])) continue; const d = e.y + 205 - (s[1] + (s[3] - s[1]) * (e.x - s[0]) / (s[2] - s[0])); if (Math.abs(d) > 34 + Math.abs(e.vy) * DT + Math.abs(e.vx) * DT) continue; } else if (e.chao || e.vy > 200 || e.x < Math.min(s[0], s[2]) || e.x > Math.max(s[0], s[2]) || Math.abs(e.y + 205 - s[1]) > 46) continue;
    e.shim = s; const c = e.chao; e.chao = null; if (manda(e, 'onshimmystart') && tem(e.es.g, 'onshimmy')) { e.vx = e.vy = 0; return pendura(e); } e.shim = null; e.chao = c;
  }
  return false;
}
// ---------- fisica de uma figura ----------
function move(e) {
  if (e.dono) { const d = e.dono; e.x = d.x + 40 * d.f; e.y = d.y; e.vx = e.vy = 0; e.chao = d.chao; return; } if (tem(e.es.g, 'freerotate')) { const g = Number(e.v.turnrate) || 0; if (g) e.rot += g * DT; if (e.gira) { e.vx = Math.cos(e.rot) * e.gira * e.f; e.vy = Math.sin(e.rot) * e.gira; } } if (e.A.fx) return; if (e.livre) { e.x += e.vx * DT; e.y += e.vy * DT; return; } if (e.emp) { e.vx += e.emp[0] * e.f * DT; e.vy += e.emp[1] * DT; } if (pendura(e)) return;
  const sg = !!e.v.ignoregravity || !!e.muroPreso || tem(e.A.g, 'nograv');
  if (e.passaT > 0) { e.passaT -= DT; if (e.passaT <= 0) e.passa = null; }
  if (e.puxT > 0) { const p = Math.min(1, DT / e.puxT); anda(e, (e.puxX - e.x) * p); e.puxT -= DT; }
  if (e.chao) {
    if (e.atr || e.A.pk) { const f = e.A.at * 480 * DT; if (Math.abs(e.vx) <= f) e.vx = 0; else e.vx -= Math.sign(e.vx) * f; }
    const x0 = e.x, s = e.chao; anda(e, e.vx * DT); if (e.chao != s) return;
    if (e.x < s[0] || e.x > s[2]) { const n = chaoEm(e.x, altC(s, Math.max(s[0], Math.min(s[2], e.x))) + 24, altC(s, Math.max(s[0], Math.min(s[2], e.x))) - 26, e.passa); if (n) { e.chao = n; } else if (temEt(e, 'stayonledge') || e == jog && s[6] && temEt(e, 'rolling')) { e.x = Math.max(s[0], Math.min(s[2], x0)); e.vx = 0; } else { e.chao = null; e.y = altC(s, Math.max(s[0], Math.min(s[2], e.x))); e.vy = 0; if (!manda(e, 'onfall') && e.G.E.fall && e.A.k != 'prop') vai(e, 'fall'); return; } }
    e.y = altC(e.chao, e.x); e.vy = 0;
  } else {
    if (!sg) { let g = GRAV * e.A.gm * e.gm; if (e == jog && e.vy > 0 && temEt(e, 'varjump')) g *= .62; e.vy = Math.max(-2200, e.vy - g * DT); }
    if (e == jog && temEt(e, 'aircontrol') && !semCmd) { const q = e.cmd.mx; if (Math.abs(q) > .3) { const alvo = 480 * Math.sign(q), v = 2600 * DT; if (Math.sign(q) != Math.sign(e.vx) || Math.abs(e.vx) < 480) e.vx += Math.max(-v, Math.min(v, alvo - e.vx)); } }
    const y0 = e.y, xa = e.x; anda(e, e.vx * DT); if (e.muroPreso || e.chao) return; e.y += e.vy * DT;
    if (e.vy > 0) { for (const s of TETO) if (e.x > s[2] && e.x < s[0]) { const a = altC(s, e.x); if (y0 + e.A.h * .8 <= a && e.y + e.A.h * .8 > a) { e.y = a - e.A.h * .8; e.vy = 0; manda(e, 'bounceceiling'); break; } } }
    else if (!sg || e.vy < 0) { const s = caiEm(e, xa, y0); if (s && !temEt(e, 'noland')) pousa(e, s); }
    if (e.y < -900 - (e == jog ? 0 : 400)) { if (e == jog) { e.hp = 0; morteT ||= tempo; } else tira(e); }
  }
}
function pousa(e, s) {
  const v = e.vy; e.saltos++; e.y = altC(s, e.x); if (-v > e.A.bt && e.A.bo > 0 && e.A.k != 'player' && (e.A.k != 'ai' || temEt(e, 'canbounce'))) { e.vy = -v * e.A.bo; e.vx *= e.A.bl; e.chao = null; if (manda(e, 'bounceground')) return; if (e.A.be) manda(e, e.A.be); return; }
  e.chao = s; e.vy = 0; e.muroPreso = null; e.v.ignoregravity = false; if (!manda(e, 'onland') && e.A.k == 'prop') e.vx = 0;
}
function anda(e, dx) {   // para nas paredes viradas contra o movimento
  if (!dx) { return; } const r = e.A.r, x1 = e.x + dx, h0 = e.y + 40, h1 = e.y + e.A.h * .75; e.muro = null;
  for (const L of muros(e.x, Math.abs(dx) + r + 6)) for (const s of L) { const cima = s[3] > s[1], y0 = Math.min(s[1], s[3]), y1 = Math.max(s[1], s[3]); if (h1 < y0 || h0 > y1) continue; const X = s[0] + (s[2] - s[0]) * ((e.y + 40 - s[1]) / ((s[3] - s[1]) || 1)), xx = Math.max(Math.min(s[0], s[2]), Math.min(Math.max(s[0], s[2]), X));
    if (dx > 0 && cima && e.x + r <= xx + 6 && x1 + r > xx || dx < 0 && !cima && e.x - r >= xx - 6 && x1 - r < xx) { e.x = dx > 0 ? xx - r : xx + r; e.muro = s; const v = e.vx; if (temEt(e, 'canattachtowall') && (e.f > 0) == (dx > 0) && y1 > e.y + 90) { const c0 = e.chao; e.muroPreso = s; const st = e.es; if (!manda(e, 'onattachtowall') || e.es == st) { e.muroPreso = null; e.vx = 0; } else if (naParede(e)) { e.chao = null; if (c0) e.y += 6; } else e.muroPreso = null; } else if (Math.abs(v) > 500 && e.A.k != 'player') { if (!manda(e, 'bouncewall')) e.vx = 0; } else e.vx = 0; return; } }
  e.x = x1; if (e == jog || e.time == 2 && e.alvo) { const b = limites[limites.length - 1]; if (b) { if (e == jog || e.x > b[0] && e.x < b[2]) e.x = Math.max(b[0] + r, Math.min(b[2] - r, e.x)); } }
}
function empurra(e) { if (e.A.pk) return; if (e.A.k == 'prop' || e.dono || e.preso || !e.chao || e.hp <= 0) return; for (const q of pess) if (q.id > e.id && !q.fora && !q.dono && !q.preso && q.chao && q.hp > 0 && q.time != e.time) { const d = q.x - e.x, m = 58; if (Math.abs(d) < m && Math.abs(q.y - e.y) < 60 && !temEt(e, 'nopush') && !temEt(q, 'nopush')) { const p = (m - Math.abs(d)) * .2 * (d < 0 ? -1 : 1); if (e != jog && !tem(e.A.g, 'cantbepushed')) anda(e, -p); if (q != jog && !tem(q.A.g, 'cantbepushed')) anda(q, p); } } }
// ---------- cerebro: as intencoes do inimigo (avancar, virar, saltar...), que as regras dele transformam em estados ----------
const veAlvo = e => !!e.alvo && !cruza(e.x, e.y + 130, e.alvo.x, e.alvo.y + 110, '');
function pensa(e) {
  const c = e.ce, B = e.bt; B.length = 0; e.tC += DT; if (!e.cer || !jog || e.hp <= 0 || e.dono) return;
  const a = e.A.ia, d = Math.hypot(jog.x - e.x, jog.y - e.y);
  if (!e.alvo && jog.hp > 0 && !tem(e.es.g, 'inactive') && (d < a.pr || e.ct.agro || d < 1500 && (jog.x - e.x) * e.f > 0 && Math.abs(jog.y - e.y) < Math.max(400, Math.min(900, d * .75)) && !cruza(e.x, e.y + 130, jog.x, jog.y + 110, ''))) { e.alvo = jog; mandaC(e, 'onnewtarget'); manda(e, 'spotshank'); }
  if (e.alvo && e.alvo.hp <= 0) { e.alvo = null; mandaC(e, 'onlosttarget'); } if (e.alvo && c && !c.b && c.ev.onnewtarget) mandaC(e, 'onnewtarget');
  if (c && c.tr) for (const t of c.tr) if (t.d && e.cer.E[t.d] && val(e, t.c)) { e.ce = e.cer.E[t.d]; e.tC = 0; break; }
  if (!e.alvo || !e.ce) return; const C = e.ce, P = C.p, dx = e.alvo.x - e.x, dy = e.alvo.y - e.y, ad = Math.abs(dx), vira = dx * e.f < -10; let q = P.approachdistance || 160;
  if (C.b == 'approachtarget' || C.b == 'defend' || C.b == 'interactwithobject') {
    if (fichas.melee_token && fichas.melee_token != e && e.A.k == 'ai' && !tem(e.A.g, 'boss')) q = 250 + e.id % 4 * 60;
    if (vira) B.push('turn'); else if (ad > q || dy > 200 && ad > 60) B.push('goforward');
    if (e.chao) { if (dy < -120 && e.chao[4] && ad < 600) B.push('jumpdown'); if (dy > 110 && e.tC % 1.4 < DT && ad < 500 && chaoEm(e.x + 60 * e.f, e.y + 330, e.y + 60, null)) B.push('jump'); }
  } else if (C.b == 'shooter' || C.b == 'findshootspot') {
    if (vira) B.push('turn'); else if (ad > (P.optimalshootrange || 640) + 200 || !veAlvo(e)) B.push('goforward'); else if (ad < (P.retreatthresh || 0) && e.id % 2) B.push('shuffleback'); if (vira || !veAlvo(e) || Math.abs(dy) > 420) B.push('noshoot');
  }
}
// ---------- passo de uma figura ----------
// um objeto parado que nada tem para fazer fica a dormir: so conta o tempo, ate a hora marcada ou ate alguma coisa lhe tocar (golpe, acao, mudanca de estado, chao que sai)
function nunca(e, c) { if (!c) return false; if (c.o == 1) { for (const x of c.c) if (nunca(e, x)) return true; return false; } return c.o == 14 && c.s == 'attributes' && !tem(e.A.g, c.t) && !tem(e.et, c.t); }   // regra que este objeto nunca pode cumprir
function adormece(e) {
  const s = e.es, c = e.chao; e.sonN = nVar + 20; if (!e.livre && (e.vx || e.vy) || e.ar || e.dono || e.preso || e.muroPreso || e.shim || e.poste || e.br || e.sol || e.caixa || e.emp || e.puxT > 0 || e.passaT > 0 || e.pisca > 0 || e.vig.length || e.cer || e.fichaW) return;
  if (e.solN != e.anN || !e.solM || e.solM.length || e.A.c && e.stam < e.A.c.st || tem(s.g, 'freerotate')) return;
  if (!e.livre && (c ? c[6] && c[6].id : !e.A.fx && !tem(e.A.g, 'nograv') && !e.v.ignoregravity)) return;
  if (e.sub && (e.sub.tr || e.sub.tt || e.sub.at && e.iSb < e.sub.at.length)) return;
  if (s.tr && e.trF != s) { for (const t of s.tr) if (!nunca(e, t.c)) return; e.trF = s; }
  let h = 1e9; if (s.at && e.iAt < s.at.length) { const t = s.at[e.iAt].t; h = t < 0 ? e.dur + t : t; } if (e.fxA && e.iFx < e.fxA.length) h = Math.min(h, e.fxA[e.iFx].t); if (!e.laco && !e.fimE) h = Math.min(h, e.dur); e.sonN = 0; e.son = s; e.sonC = c; e.sonH = h;
}
function passo(e) {
  if (e.son) { if (e.son == e.es && e.chao == e.sonC && !e.dono && (e.livre || !e.vx && !e.vy)) { const t = e.t + DT; if (t < e.sonH) { e.t = t; e.tE += DT; if (t >= e.dur && !e.fimE) e.t -= e.dur > 0 ? e.dur : 1; if (e.livre && !e.A.fx) { e.x += e.vx * DT; e.y += e.vy * DT; } return; } } e.son = null; }
  if (e.preso && !temEt(e, 'grapple')) larga(e, { m: false, v: 0, g: 0, gs: 0, s: '', e: '' });   // quem segurava morreu ou foi atingido: a presa fica livre
  e.mud = 0; e.prof = 0; if (e == jog) comandos(e); else if (e.cer) pensa(e); if (e.pisca > 0) e.pisca -= DT;
  if (e.A.c && e.stam < e.A.c.st) { e.tSt += DT; if (e.tSt > e.A.c.sd) e.stam = Math.min(e.A.c.st, e.stam + e.A.c.sr * DT); }
  if (e.vig.length) vigia(e); if (e.fichaW && e.ficha && !temEt(e, e.fichaW)) soltaFicha(e);
  const s = e.es; e.t += DT; e.tE += DT;
  if (s.at) for (let i = e.iAt; i < s.at.length; i++) { const q = s.at[i], t = q.t < 0 ? e.dur + q.t : q.t; if (e.t >= t) { if (i == e.iAt) e.iAt = i + 1; else continue; acoes(e, q.x); if (e.es != s || e.fora) return fim(e); } else break; }
  const B = e.sub; if (B && B.at) for (let i = e.iSb; i < B.at.length; i++) { const q = B.at[i], t = q.t < 0 ? e.dur + q.t : q.t; if (e.t < t) break; e.iSb = i + 1; acoes(e, q.x); if (e.es != s || e.sub != B || e.fora) return fim(e); }   // tempos da variante: os disparos no chao, na parede e pendurado
  if (e.fxA) while (e.iFx < e.fxA.length && e.fxA[e.iFx].t <= e.t) acoes(e, e.fxA[e.iFx++].x);
  usou.length = 0; if (B && B.tr) { if (trans(e, B.tr)) { gastaBotoes(e); return fim(e); } usou.length = 0; } if (s.tr) { if (trans(e, s.tr)) { gastaBotoes(e); return fim(e); } usou.length = 0; }
  if (e.A.k == 'ai' && s.n == 'vault' && e.chao && !e.muroPreso) { const bx = e.x + e.f * e.A.r; for (const m of MURO) if (Math.abs(m[0] - bx) < 40 && Math.min(m[1], m[3]) < e.y + 40 && Math.max(m[1], m[3]) > e.y + 40 && (m[3] > m[1]) == (e.f > 0)) { e.chao = null; e.muroPreso = m; e.vy = 560; e.vx = 0; break; } }
  if (e.muroPreso && e.A.k == 'ai' && s.n == 'vault' && e.vy < 500) e.vy = 560;
  if (e.t >= e.dur && !e.fimE) { if (e.laco) { e.t -= e.dur > 0 ? e.dur : 1; e.iSb = 0; } else { if (s.nd && trans(e, s.nd)) return fim(e); if (s.n == 'vault' && e.chao && e.A.k == 'ai') { manda(e, 'onland'); if (e.es == s) vai(e, e.A.s0); return fim(e); } if (!s.nd) e.fimE = true; else if (e.t > e.dur + .1) { e.fimE = !!e.semA; } } }
  passaGolpes(e); fim(e); if (nVar >= e.sonN && e.A.k == 'prop' && !e.fora) adormece(e);
}
function fim(e) { usou.length = 0; if (e.fora) return; move(e); }
// ---------- comandos do jogador ----------
let CR = { x: 0, y: 0, b: 0, d: 0 };   // d: esquiva, -1 esquerda, 1 direita, 2 para a frente
// alavanca e botoes: 1 saltar, 2 faca, 4 pesada, 8 tiro, 16 agarrar, 32 esquivar, 64 granada, 128 usar
function comandos(e) {
  const k = e.cmd, m = !semCmd && e.hp > 0, x = m ? CR.x : 0, y = m ? CR.y : 0, b = m ? CR.b : 0; k.mx = x; k.my = y;
  poeCmd(k, 0, !!(b & 1)); poeCmd(k, 14, !!(b & 2)); poeCmd(k, 15, !!(b & 4)); poeCmd(k, 16, !!(b & 8)); poeCmd(k, 21, !!(b & 16) && !e.usa); poeCmd(k, 1, !!(b & 32)); poeCmd(k, 18, !!(b & 64)); poeCmd(k, 17, !!(b & 128));
  poeCmd(k, 2, x * e.f > .35); poeCmd(k, 3, x * e.f < -.35); poeCmd(k, 4, y > .5); poeCmd(k, 5, y < -.5); const es = m ? CR.d == 2 ? e.f : CR.d : 0; poeCmd(k, 6, es * e.f > 0); poeCmd(k, 7, es * e.f < 0); poeCmd(k, 8, false);
  e.usa = null; let d = 170; for (const q of ents) if (!q.fora && (q.A.pk && q.es.n != 'break' || temEt(q, 'interactable'))) { const z = Math.hypot(q.x - e.x, q.y - e.y); if (z < d) { d = z; e.usa = q; } }
}
// ---------- acontecimentos da fase ----------
const mundo = { fase: true, pal: '', x: 0, y: 0, f: 1, v: {}, ct: {}, rel: {}, lig: {}, et: [], vig: [], inv: [], tapa: [], A: { g: [], k: 'mundo', r: 0, h: 0 }, G: { E: {}, A: {}, T: {}, S: {}, D: {} }, es: { g: [] }, t: 0, hp: 1, hp0: 1, time: 0, fora: false, prof: 0, mud: 0 };
const dentroR = (r, x, y) => x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3];
function passaFase() {
  for (let i = filaT.length - 1; i >= 0; i--) { const q = filaT[i]; if (q && tempo >= q.t) { filaT.splice(i, 1); acoes(q.e.fora ? mundo : q.e, q.q.a); if (q.q.s) filaT.push({ q: q.q.s, t: tempo + q.q.s.k / 60, e: q.e }); } }
  if (jog && jog.hp > 0) {
    let jx = jog.x - 0, jy = jog.y - -90; for (const z of zonas.slice()) { if (z.n == 0) continue; let d = false; if (z.a.g) { for (const q of ents) if (!q.fora && (tem(q.et, z.a.g) || tem(q.A.g, z.a.g)) && dentroR(z.a.f.r, q.x, q.y + Math.min(90, q.A.h / 2))) { d = true; mundo.quemBateu = q; break; } } else { const r = z.a.f.r; d = jx >= r[0] && jx <= r[2] && jy >= r[1] && jy <= r[3]; if (d) mundo.quemBateu = jog; } if (d != z.dentro) { z.dentro = d; if (d) { acoes(mundo, z.a.e); } else acoes(mundo, z.a.s); if (z.n > 0) z.n--; jx = jog.x - 0; jy = jog.y - -90; } }
    if (nVar % 2 == 0) passaAreas();
  }
  for (const g of gatilhos.slice()) { if (g.n == 0 || g.a.ev) continue; const v = val(mundo, g.a.c); if (g.g) { if (!v) g.g = ''; else if (tempo - g.t < 5) continue; } if (v && !g.v) { if (g.n > 0) g.n--; g.v = v; acoes(mundo, g.a.e); } else g.v = v; }
  for (const o of ondas.slice()) passaOnda(o); zonas = zonas.filter(z => z.n != 0); gatilhos = gatilhos.filter(g => g.n != 0); ondas = ondas.filter(o => o.est < 9);
}
function passaAreas() {   // zonas que matam, ferem ou mandam um evento a quem entra: valem para o jogador, os inimigos e os objetos que se movem
  for (const a of areas) {
    const D = a.den || (a.den = []), r = a.r;
    for (const e of ents) {
      if ((e.x < r[0] || e.x > r[2]) && !D.length) continue;
      if (e.fora || e.dono) continue; const i = D.indexOf(e.id); const h = e.br ? 0 : a.f && (e.chao ? e.chao[6] : r[3] - r[1] > 150) ? 96 : e.A.k == 'prop' ? Math.min(90, e.A.h / 2) : 40;
      if (e.x < r[0] || e.x > r[2] || e.y + h < r[1] || e.y + h > r[3]) { if (i >= 0) D.splice(i, 1); continue; }
      if (i >= 0) { if (a.h < 0 && !a.f && e.A.k != 'prop' && e.hp > 0 && !e.v.isdead && !(e == jog && (deus || vidaInf && e.chao))) { e.hp += a.h * DT * 2 * (e == jog ? DIF[dific] : 1); if (e.hp <= 0) { e.hp = 0; manda(e, a.e || 'ondeathfall'); if (e.time == 2) finda(e); } } continue; }
      D.push(e.id);
      if (!a.f || e.A.k == 'prop') { if (a.e && !(e.time == 2 && a.h < 0 && e.hp <= 0)) manda(e, a.e); continue; }
      if (e == jog) { if (!deus) { e.hp = 0; if (a.e) manda(e, a.e); morteT ||= tempo; } else D.pop(); continue; }
      if (e.hp > 0 && e.A.c && !tem(e.A.g, 'boss')) { e.hp = 0; if (a.e) manda(e, a.e); finda(e); }
    }
  }
}
function finda(e) { if (e.fora) return; morreu(e); if (!tem(e.es.g, 'dead') && !e.es.n.startsWith('dea')) { if (e.G.E.dead) vai(e, 'dead'); else tira(e); } }
function passaOnda(o) {
  o.t += DT; const w = o.a.w[o.i];
  if (o.est == 0) { o.i++; const n = o.a.w[o.i]; if (!n) { o.est = 9; if (o.a.b) { const i = limites.indexOf(o.a.b); if (i >= 0) limites.splice(i, 1); } return; } acoes(mundo, n.s); o.fila = n.l.slice(); o.viv = []; o.t = 0; o.est = 1; o.pr = n.i; return; }
  o.viv = o.viv.filter(e => !e.fora && !e.morta);
  if (nVar % 30 == 0) for (const e of o.viv) resgata(e, o.a.b || limites[limites.length - 1]);
  if (o.est == 1) { if (o.fila.length && o.t >= o.pr && o.viv.length < w.m) { const a = o.fila.shift(); if (a.a == 11) { const e = criaDe(mundo, Object.assign({}, a, { d: 0 })); if (e && e.A.k == 'ai') { o.viv.push(e); e.ct.agro = 1; } } else acoes(mundo, [a]); const p = o.fila[0]; o.pr = o.t + (p && p.d ? p.d : w.d) + .05; } if (!o.fila.length && !o.viv.length && o.t > .5) { o.est = 2; o.t = 0; } }
  else if (o.est == 2 && o.t >= w.t) { o.est = 0; if (o.a.b && !o.a.w[o.i + 1]) { const i = limites.indexOf(o.a.b); if (i >= 0) limites.splice(i, 1); } acoes(mundo, w.e); }
}
// ---------- camara ----------
let camX = 0, camY = 0, camZ = .7, treT = 0, treH = 0, treV = 0, salta = true;
const treme = a => { treT = a.t; treH = a.h; treV = a.v; };
function camara() {
  if (!jog) return; let x = jog.x + 60 * jog.f, y = jog.y + 170, z = .7, c = null; for (let i = cams.length - 1; i >= 0 && !c; i--) c = FASE.cam.find(q => q.i == cams[i]) || null;
  if (c) { if (c.k == 'P') { x = c.p[0]; y = c.p[1]; z = c.z; } else if (c.k == 'F') z = c.z; else if (c.k == 'R') { let md = 1e18; for (const e of c.e) { const dx = e[2] - e[0], dy = e[3] - e[1], t = Math.max(0, Math.min(1, ((jog.x - e[0]) * dx + (jog.y + 90 - e[1]) * dy) / ((dx * dx + dy * dy) || 1))), px = e[0] + dx * t, py = e[1] + dy * t, d = (px - jog.x) * (px - jog.x) + (py - jog.y - 90) * (py - jog.y - 90); if (d < md) { md = d; x = px + e[5] + 60 * jog.f; y = py + e[6]; z = e[4]; } } } else if (c.k == 'B') { const b = ents.find(q => !q.fora && tem(q.A.g, c.g)); if (b) { x = (jog.x + b.x) / 2; y = Math.min(jog.y, b.y) + 220; z = Math.max(c.z0, Math.min(c.z1, 1280 / (Math.abs(jog.x - b.x) + 900))); } } }
  z = Math.max(.55, Math.min(.95, z)); const w = 640 / z, h = 360 / z, l = limites[limites.length - 1]; if (l && l[2] - l[0] > 2 * w) x = Math.max(l[0] + w, Math.min(l[2] - w, x)); x = Math.max(w, Math.min(FASE.larg - w, x)); y = Math.max(h, Math.min(FASE.alto - h, y));
  if (salta || Math.abs(x - camX) > 2600) { camX = x; camY = y; camZ = z; salta = false; } const k = .09; camX += (x - camX) * k; camY += (y - camY) * k; camZ += (z - camZ) * .05; if (treT > 0) treT -= DT;
}
// ---------- comecar num ponto, e o passo de tudo ----------
function limpaMundo() { for (const e of ents) e.fora = true; ents = []; pess = []; zonas = []; gatilhos = []; areas = []; ondas = []; filaT = []; limites = []; cams = []; fxs = []; tracos = []; fichas = {}; semCmd = false; velSim = velAlvo = 1; morteT = 0; hudV = true; combo = 0; salta = true; faixas(false, 0); }
let armaP = 'machete', armaL = 'throwingknives', armaC = 'weapon_grenade', arma6 = ['sword', 'revolver'];
let tCome = 0;   // no arranque da fase nada e cortado: os ultimos objetos criados podem ser os que importam
function comeca(i) {
  tCome = tempo;
  ponto = i; if (i == 0) pontos = 0; limpaMundo(); const p = FASE.pontos[i]; jog = null; poeChao(); jog = cria(FASE.jog, p.s[0], p.s[1], p.d ? 1 : -1, 'idle'); jog.cmd = novoCmd(); jog.gran = 3; if (FASE.jog == 'corina') { jog.pesada = arma6[0]; jog.longe = arma6[1]; } else { jog.pesada = armaP; jog.longe = armaL; } jog.consumo = armaC; acoes(mundo, FASE.acoes); acoes(mundo, p.a); camara();
}
function varre(perto) {   // tira o que ja acabou e ficou fora do ecra: corpos, caixas partidas e o que ficou caido muito para tras
  for (const e of ents) {
    if (e == jog || e.fora || e.dono || e.preso || e.br || e == jog.arma || tem(e.A.g, 'boss') || e.sol || e.livre) continue; const d = Math.abs(e.x - jog.x); if (d < perto) continue;
    if (e.A.k == 'prop' && (e.et.length || tem(e.A.g, 'switchable') || tem(e.A.g, 'openlock') || tem(e.A.g, 'linkable') || tem(e.A.g, 'switch'))) continue;   // a fase ainda pode precisar dele, mesmo depois de levar golpes
    if (e.A.c && !e.A.c.i && (e.hp <= 0 || e.v.isdead) || e.A.pk && !e.daFase && d > perto * 2) tira(e);
  }
}
function passaTudo() {
  if (velSim != velAlvo) { const p = velPasso * DT; velSim = Math.abs(velAlvo - velSim) <= p ? velAlvo : velSim + Math.sign(velAlvo - velSim) * p; }
  simT += velSim; if (simT < 1) { camara(); return; } simT -= 1; tempo += DT; if (++nVar % 40 == 0) varre(ents.length > 55 ? 950 : 1700);
  for (const e of ents.slice()) if (!e.fora) passo(e); for (const e of ents) if (!e.fora) { if (e.son && e.son == e.es) continue; if (e.br) levaChao(e); if (e.sol || e.caixa || e.A.k == 'prop' && e.an) passaSol(e); empurra(e); } passaFase(); { const n = ents.length; ents = ents.filter(e => !e.fora); if (ents.length != n) pess = pess.filter(e => !e.fora); }
  for (const f of fxs) f.t += DT; fxs = fxs.filter(f => f.t < f.d && !(f.e && f.e.fora)); for (const t of tracos) t.t -= DT; tracos = tracos.filter(t => t.t > 0); if (comboT > 0) { comboT -= DT; if (comboT <= 0) combo = 0; }
  if (levado > 0) levado--; if (jog.hp <= 0) morteT ||= tempo; if (!fimFase && FASE.pontos[ponto + 1]) { const s = FASE.pontos[ponto + 1].s; if ((jog.chao || levado > 0) && jog.hp > 0 && jog.x > s[0] - 120 && jog.x < s[0] + 1500 && Math.abs(jog.y - s[1]) < 900) passouPonto(ponto + 1); } camara();
}
function passouPonto(i) { ponto = i; acoes(mundo, FASE.pontos[i].a); guardaPonto(i); }
const conta1 = q => { combo++; comboT = 2; };
// inimigo de uma onda que ficou onde o jogador nao chega: ao fim de 8 s volta a entrar pela borda da arena
function resgata(e, b) {
  if (e.dono || e.preso || tem(e.A.g, 'boss')) { e.longe8 = 0; return; } const longe = b ? e.x < b[0] - 90 || e.x > b[2] + 90 || e.y < b[1] - 120 || e.y < jog.y - 700 : Math.abs(e.x - jog.x) > 2600 || e.y < jog.y - 1100;
  if (!longe) { e.longe8 = 0; return; } e.longe8 = (e.longe8 || 0) + .5; if (e.longe8 < 8) return; e.longe8 = 0;
  const l = b ? [b[0] + 120, b[2] - 120] : [jog.x - 900, jog.x + 900], X = jog.x - l[0] > l[1] - jog.x ? [l[0], l[1]] : [l[1], l[0]];
  for (const x of X) for (let k = 0; k < 5; k++) { const xx = x + (jog.x - x) * k * .2, c = chaoEm(xx, jog.y + 260, jog.y - 500, null); if (c) { e.x = xx; e.y = altC(c, xx); e.chao = c; e.vx = e.vy = 0; e.muroPreso = null; e.livre = 0; e.v.ignoregravity = false; e.f = jog.x > xx ? 1 : -1; e.alvo = jog; vai(e, 'idle'); return; } }
}
