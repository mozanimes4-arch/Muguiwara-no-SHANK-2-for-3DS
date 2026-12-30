'use strict';
// Shank 2: interprete das regras originais (estados, eventos, condicoes e acoes). Os numeros o/a sao os de conv/dados2.py.
let GRAFO = null, CEREBRO = null, ATRIB = null, GOLPES = null, EFANIM = null, SOLIDO = null, OSSOS = null, FASE = null;   // da fase aberta (abreFase, em fase.js)
const DT = 1 / 60, GRAV = 2400;
let levado = 0, pess = [], ents = [], jog = null, tempo = 0, nEnt = 0, fichas = {}, velSim = 1, velAlvo = 1, velPasso = 0, simT = 0, agora = null;
const sorte = () => Math.random();
const tem = (L, t) => L.includes(t);
// ---------- etiquetas do estado ----------
function temEt(e, t) {
  if (tem(e.es.g, t)) return true;
  if (e.sub) { if (tem(e.sub.g, t)) return true; const B = e.sub.tt; if (B) for (const x of B) if (e.t >= x[0] && e.t < x[1]) for (let i = 2; i < x.length; i++) if (x[i] == t) return true; }
  const T = e.es.tt; if (T) for (const x of T) if (e.t >= x[0] && e.t < x[1]) for (let i = 2; i < x.length; i++) if (x[i] == t) return true;
  const K = e.es.ct; if (K) for (const x of K) if (e.t >= x.a && e.t < x.b && tem(x.g, t) && val(e, x.c)) return true;
  if (t == 'inair') return !e.chao;
  return false;
}
// ---------- comandos: cada figura tem os seus (o jogador os do console; os inimigos os do cerebro) ----------
const novoCmd = () => ({ p: [], d: [], s: [], b: [], mx: 0, my: 0 });
function poeCmd(k, i, v) { const a = !!k.p[i]; k.b[i] = Math.max(0, (k.b[i] || 0) - DT); if (v && !a) { k.b[i] = .2; k.d[i] = 0; } else if (!v && a) k.s[i] = 0; else if (v) k.d[i] = (k.d[i] || 0) + DT; else k.s[i] = (k.s[i] || 0) + DT; k.p[i] = v; }
function botao(e, c) {
  const k = e.cmd; let i = c.b; if (!k) return false;
  const p = !!k.p[i], d = k.d[i] || 0, s = k.s[i] == undefined ? 9 : k.s[i];
  switch (c.t) {
    case 0: return p;
    case 1: return !p;
    case 2: if ((k.b[i] || 0) > 0) { usou.push(i); return true; } return false;
    case 3: return !p && s < DT * 1.5;
    case 4: return c.l ? p && d < c.h : p && d >= c.h;
    case 5: return !p && s >= c.h;
    case 6: return p && d < DT * 1.5;
  }
  return false;
}
const usou = [];
// ---------- quem e quem ----------
function outro(e, s, t) {
  switch (s) {
    case 4: return jog;
    case 5: return e.preso;
    case 8: return e.autor || e;
    case 9: return e.dono || e.quemBateu;
    case 10: return e.quemBateu;
    case 11: return e.vitima;
    case 14: return e.arma;
    case 15: return e.alvo;
    case 13: return e.lig[t] || null;
    case 16: return e.usa;
    case 1: return mundo;
    case 30: for (const q of ents) if (!q.fora && tem(q.et, t)) return q; for (const q of ents) if (!q.fora && tem(q.A.g, t)) return q; return null;
  }
  return null;
}
// ---------- valores e condicoes ----------
function miraDe(e) { if (e.mira && !temEt(e, 'attacking')) e.mira = null; return e.mira ? e.mira : e.alvo ? [e.alvo.x, e.alvo.y] : null; }
function valor(e, v) {
  switch (v) {
    case 'healthpercent': return e.hp0 ? e.hp / e.hp0 : 1;
    case 'health': return e.hp;
    case 'timeinstatewithlooping': return e.tE;
    case 'yspeed': return e.vy;
    case 'absxspeed': return Math.abs(e.vx);
    case 'supportangle': return e.chao ? Math.atan2(e.chao[3] - e.chao[1], e.chao[2] - e.chao[0]) * e.f : 0;
    case 'consumableweaponstock': return e.gran || 0;
    case 'distancetotopofwall': return e.muro ? Math.max(e.muro[1], e.muro[3]) - e.y : 9999;
    case 'distancetobottomofwall': return e.muro ? e.y - Math.min(e.muro[1], e.muro[3]) : 9999;
    case 'distancetoedge': return e.chao ? borda(e) : 0;
    case 'lasthitgroundspeed': return e.gol ? e.gol.g : 0;
    case 'random': return sorte();
    case 'distancetotarget': return e.alvo ? Math.hypot(e.alvo.x - e.x, e.alvo.y - e.y) : 9999;
    case 'behaviourtime': return e.tC;
    case 'nolineofsighttime': return 0;
    case 'stamina': return e.stam;
    case 'usesleft': return e.usos;
    case 'timesinceattacked': return tempo - e.tBat;
    case 'distancetobackedge': return e.chao ? (e.f < 0 ? Math.max(e.chao[0], e.chao[2]) - e.x : e.x - Math.min(e.chao[0], e.chao[2])) : 0;
    case 'absgroundspeed': return Math.abs(e.vx);
    case 'angletotarget': case 'angletoclosestplayer': { const q = v == 'angletotarget' ? e.alvo : jog; if (!q) return 0; let a = Math.atan2(q.y + q.A.h * .5 - e.y - e.A.h * .3, (q.x - e.x) * e.f); a -= tem(e.es.g, 'freerotate') ? e.rot : 0; while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; }
    case 'numbounces': return e.saltos;
    case 'aimangle': { const m = miraDe(e); return m ? Math.atan2(m[1] - e.y, Math.max(1, Math.abs(m[0] - e.x))) : 0; }
  }
  return conta(e, v) || Number(e.v[v]) || 0;
}
function logico(e, v) {
  switch (v) {
    case 'hastempweapon': return !!e.arma;
    case 'tempweaponshouldbreak': return !!e.arma && e.arma.usos <= 0;
    case 'onground': case 'istouchingground': return !!e.chao;
    case 'inair': return !e.chao && !e.muroPreso;
    case 'onwall': return !!e.muroPreso;
    case 'coinflip': return sorte() < .5;
    case 'hashitother': return !!e.acertou;
    case 'shoulddie': return e.hp <= 0;
    case 'isdead': return !!e.v.isdead || e.hp <= 0;
    case 'ononewayplatform': return !!(e.chao && e.chao[4]);
    case 'washitfromfront': return e.deFrente !== false;
    case 'facingdownhill': return valor(e, 'supportangle') < -.05;
    case 'hasinteract': return !!e.usa;
    case 'isgrappling': return !!e.preso;
    case 'hardmode': return dific == 2;
    case 'playerfemale': return tem(e.A.g, 'corina');
    case 'supportingcharacter': for (const q of ents) if (!q.fora && q.chao && q.A.k != 'prop' && q.chao.length > 6 && q.chao[6] == e) return true; return false;
    case 'targetfacingme': return !!e.alvo && (e.x - e.alvo.x) * e.alvo.f > 0;
    case 'haslivechild': for (const q of ents) if (!q.fora && q.quemFez == e && q.hp > 0) return true; return false;
    case 'aboveladderononeway': if (e.chao && e.chao[4]) for (const b of FASE.bei) if (b[0] == b[2] && Math.abs(b[0] - e.x) < 60 && Math.abs(Math.max(b[1], b[3]) - e.y) < 90) return true; return false;
    case 'facing': return e.f > 0;
    case 'hastarget': return !!e.alvo;
    case 'isshimmying': return !!e.shim;
    case 'onverticalshimmy': return !!e.shim && e.shim[0] == e.shim[2];
    case 'attopofverticalshimmy': return !!e.shim && e.y >= Math.max(e.shim[1], e.shim[3]) - 96;
    case 'canshimmyforward': return !!e.shim && (e.shim[0] == e.shim[2] || (e.f > 0 ? e.x + 60 < Math.max(e.shim[0], e.shim[2]) : e.x - 60 > Math.min(e.shim[0], e.shim[2])));
    case 'facingtarget': return !!e.alvo && (e.alvo.x - e.x) * e.f >= 0;
    case 'inbounds': { const b = limites[limites.length - 1]; return !b || e.x > b[0] && e.x < b[2]; }
    case 'haslineofsighttotarget': return veAlvo(e);
    case 'isontargetplatform': return !!e.alvo && !!e.chao && e.chao == e.alvo.chao;
  }
  return !!e.v[v];
}
function fonteTem(e, s, t) {
  switch (s) {
    case 'state': return temEt(e, t);
    case 'attributes': return tem(e.A.g, t) || tem(e.et, t);
    case 'lasthit': return !!e.gol && tem(e.gol.t, t);
    case 'ground': case 'wall': { const c = e.muroPreso || e.muro || e.chao, d = e.chao; return !!(c && tem(c[5], t)) || !!(d && tem(d[5], t)); }
    case 'shimmytag': return !!e.shim && tem(e.shim[4], t);
    case 'aistatetag': return !!e.ce && tem(e.ce.g, t);
    case 'aibehaviourtag': return tem(e.bt, t);
    case 'hastemporaryweapon': return !!e.arma && (t == e.arma.nome || tem(e.arma.A.g, t));
    case 'haspermanentweapon': return t == e.pesada || t == e.longe || t == e.pesada + 's' || t == e.longe + 's';
    case 'consumableweapon': return e.gran > 0 && t == e.consumo;
    case 'hashitotherwithattacktag': case 'lasthitotheratts': return e.acertou && !!e.vitima && (tem(e.vitima.A.g, t) || !!e.dadoGol && tem(e.dadoGol.t, t));
  }
  return false;
}
function borda(e) {   // ate a ponta do chao; o limite da arena conta como ponta para quem ele trava (a Roselle da meia-volta ali)
  let a = Math.min(e.chao[0], e.chao[2]), z = Math.max(e.chao[0], e.chao[2]); const l = limites[limites.length - 1];
  if (l && e.time == 2 && e.alvo && e.x > l[0] && e.x < l[2]) { a = Math.max(a, l[0]); z = Math.min(z, l[2]); } return e.f > 0 ? z - e.x : e.x - a;
}
function val(e, c) {
  if (!c) return true;
  switch (c.o) {
    case 1: for (const x of c.c) if (!val(e, x)) return false; return true;
    case 2: for (const x of c.c) if (val(e, x)) return true; return false;
    case 3: return !val(e, c.n);
    case 4: return num(e, c.l) == num(e, c.r);
    case 5: return num(e, c.l) > num(e, c.r);
    case 6: return num(e, c.l) >= num(e, c.r);
    case 7: return num(e, c.l) < num(e, c.r);
    case 8: return num(e, c.l) <= num(e, c.r);
    case 10: return !!c.v;
    case 11: return conta(e, c.v) != 0;
    case 13: return logico(e, c.v);
    case 14: return fonteTem(e, c.s, c.t);
    case 15: return botao(e, c);
    case 16: return alavanca(e, c);
    case 17: return sonda(e, c);
    case 18: return geosonda(e, c);
    case 19: return !fichas[c.v] || fichas[c.v] == e;
    case 22: return !!ganhas[c.a];
    case 20: { const q = outro(e, c.s, c.t); return !!q && val(q, c.n); }
  }
  return false;
}
function conta(e, n) { const r = e.rel[n]; if (r) return Math.min(r.h == undefined ? 1e9 : r.h, Math.max(r.l, r.v + (tempo - r.t) * r.r)); return e.ct[n] || 0; }
function num(e, c) { switch (c.o) { case 10: return c.v === true ? 1 : c.v === false ? 0 : c.v; case 11: return conta(e, c.v); case 12: return valor(e, c.v); case 21: { let n = 0; for (const x of ents) if (!x.fora && !x.morta && x.hp > 0 && tem(x.et, c.t)) n++; for (const q of filaT) for (const a of q.q.a) if (a.a == 11 && a.g && tem(a.g, c.t)) n++; return n; } case 23: return c.a + sorte() * (c.b - c.a) | 0; } return val(e, c) ? 1 : 0; }
function alavanca(e, c) {   // angulo da alavanca visto de quem olha para a frente
  const k = e.cmd; if (!k) return false; const m = Math.hypot(k.mx, k.my); if (c.l > 0 && m < .3) return false; if (c.i) return true; if (c.h < 2 && m > .9) return false;
  let a = Math.atan2(k.my, k.mx * e.f), lo = c.a, hi = c.b < c.a ? c.b + 2 * Math.PI : c.b;   // o arco vai do primeiro angulo ao segundo; se o segundo for menor, passa por tras
  if (a >= lo && a <= hi) return true; a += 2 * Math.PI; if (a >= lo && a <= hi) return true; a -= 4 * Math.PI; return a >= lo && a <= hi;
}
function sonda(e, c) {
  const cx = e.x - -(c.x * e.f), cy = e.y - -c.y, w = c.w / 2, h = c.h / 2;
  for (const q of c.j ? ents : pess) {   // pess: so as pessoas, pela mesma ordem
    if (Math.abs(q.x - cx) > w + q.A.r) continue;   // quase todos ficam por aqui
    if (q == e || q.fora || q.dono) continue; const lado = q.time == e.time; if (lado ? !c.m : !c.e) continue; const pers = q.A.k != 'prop'; if (pers ? !c.p : !c.j) continue;
    if (q.y > cy + h || q.y + q.A.h < cy - h) continue; if (c.f && (q.x - e.x) * q.f > 0) continue; if (val(q, c.c)) return true;
  }
  return false;
}
function geosonda(e, c) {
  if (e.muroPreso) { const wx = e.x + e.f * e.A.r, y = e.y + 90; return cruza(wx - e.f * (c.a[1] + 4), y + c.a[0], wx - e.f * Math.max(4, c.b[1]), y + c.b[0], c.t, true); }   // na parede, a frente e para cima
  const x0 = e.x + c.a[0] * e.f, y0 = e.y + c.a[1] + 4, x1 = e.x + c.b[0] * e.f, y1 = e.y + c.b[1]; return cruza(x0, y0, x1, y1, c.t); }
// ---------- transicoes ----------
function trans(e, L, prof = 0) {
  if (!L || prof > 12) return false;
  for (const t of L) {
    if (t.c && !val(e, t.c)) continue;
    if (t.d) { if (!e.G.E[t.d]) continue; if (t.x) acoes(e, t.x); vai(e, t.d); return true; }
    if (t.z) { if (t.x) acoes(e, t.x); return true; }
    if (t.r) { const L = t.r.filter(q => podeAlguma(e, [q], prof + 1)); if (!L.length) continue; let s = 0; for (const q of L) s += q.w == undefined ? 1 : q.w; let r = sorte() * s, m = L[0]; for (const q of L) { r -= q.w == undefined ? 1 : q.w; if (r <= 0) { m = q; break; } } if (t.x) acoes(e, t.x); if (trans(e, [m], prof + 1)) return true; continue; }
    if (t.t) { if (t.x && podeAlguma(e, t.t, prof + 1)) acoes(e, t.x); if (trans(e, t.t, prof + 1)) return true; continue; }
    if (t.s) { if (t.x) acoes(e, t.x); if (trans(e, e.G.T[t.s], prof + 1)) return true; }
  }
  return false;
}
function podeAlguma(e, L, prof) { if (!L || prof > 12) return false; for (const t of L) { if (t.c && !val(e, t.c)) continue; if (t.d) { if (e.G.E[t.d]) return true; continue; } if (podeAlguma(e, t.t || t.r || e.G.T[t.s], prof + 1)) return true; } return false; }
function gastaBotoes(e) { if (e.cmd) for (const i of usou) e.cmd.b[i] = 0; usou.length = 0; }
// ---------- mudar de estado ----------
function animDe(e, n) { return e.tab.n[n] || null; }
function vai(e, nome, forca = false) {
  const n = e.G.E[nome]; if (!n || e.fora) return; if (++e.mud > 12) return; const ant = e.es, novo = ant != n; gastaBotoes(e);
  if (ant && ant.ex) acoes(e, ant.ex); if (ant && e.sub && e.sub.ex) acoes(e, e.sub.ex);
  if (novo) e.ar = null;
  if (novo && (e.livre == 2 || e.livre && tem(n.g, 'hit'))) e.livre = 0;
  e.son = null; e.es = n; e.t = 0; if (novo) e.tE = 0; e.iAt = 0; e.iSb = 0; e.sub = null; e.acertou = false; e.fimE = false;
  if (n.sb) { let tot = 0; const L = []; for (const s of n.sb) if (!s.c || val(e, s.c)) { L.push(s); if (s.w == undefined) break; tot += s.w; } if (L.length) { let r = sorte() * tot; e.sub = L[0]; if (tot > 0) for (const s of L) { r -= s.w || 0; if (r <= 0) { e.sub = s; break; } } } }
  const an = e.sub ? e.sub.an : n.an, a = animDe(e, an); if (a) { e.an = a; e.anN = an; e.semA = false; } else { e.semA = true; if (!e.an) e.an = animDe(e, 'idle'); }
  const du = e.sub && e.sub.du >= 0 ? e.sub.du : n.du; e.dur = du >= 0 ? du : a ? a.dur : e.an && !e.semA ? e.an.dur : .3; e.laco = !!n.lp || !!(e.sub && e.sub.lp);
  if (e.vig.length) vigia(e); if (e.A.k == 'ai' && tem(n.g, 'dead') && !e.dono) { e.hp = Math.min(0, e.hp); morreu(e); soltaFicha(e); }
  if (n.st && trans(e, n.st)) return;
  if (n.en) acoes(e, n.en); if (e.es != n) return;
  if (e.sub && e.sub.en) acoes(e, e.sub.en); if (e.es != n) return;
  if (novo && n.nw) acoes(e, n.nw); if (e.es != n) return;
  if (novo && e.sub && e.sub.nw) acoes(e, e.sub.nw); if (e.es != n) return;
  let f = EFANIM[an]; if (f && f.some(q => q.f)) f = f.filter(q => !q.f || tem(e.A.L, q.f)); e.fxA = f && f.length ? f : null; e.iFx = 0;
}
function vigia(e) { for (let i = e.vig.length - 1; i >= 0; i--) { const v = e.vig[i]; if (v && !temEt(e, v.t)) { e.vig.splice(i, 1); if (e.G.A[v.e]) acoes(e, e.G.A[v.e]); else manda(e, v.e); } } }
// ---------- eventos ----------
function trata(e, H) {   // devolve verdadeiro se este conjunto tratou o evento
  let fez = false;
  for (const h of H) { if (h.c && !val(e, h.c)) continue; const s = e.es; if (h.x && h.x.length) { acoes(e, h.x); if (e.es != s) return true; } if (!h.t || !h.t.length) { fez = true; continue; } if (trans(e, h.t)) return true; }
  return fez;
}
function manda(e, ev) {
  if (e.fora || !e.es) return false; if (++e.prof > 8) { e.prof--; return false; } let r = false; const E = e.es.ev;
  if (E && E[ev]) r = trata(e, E[ev]);
  if (!r && e.es.sh) for (const s of e.es.sh) { const S = e.G.S[s]; if (S && S[ev] && trata(e, S[ev])) { r = true; break; } }
  if (!r && e.G.D[ev]) r = trata(e, e.G.D[ev]);
  if (e.cer) mandaC(e, ev); e.prof--; return r;
}
function mandaC(e, ev) { const H = e.ce && e.ce.ev[ev] || e.cer.D[ev]; if (!H) return; for (const h of H) { if (h.x) acoes(e, h.x); for (const t of h.t || []) if (!t.c || val(e, t.c)) { if (t.d && e.cer.E[t.d]) { e.ce = e.cer.E[t.d]; e.tC = 0; } return; } } }
// ---------- acoes ----------
function acoes(e, L) { if (!L) return; for (const a of L) { acao(e, a); if (e.fora) return; } }
const NADA = [];
function acao(e, a) {
  e.son = null;
  switch (a.a) {
    case 1: som(a, e); break;
    case 2: acoes(e, val(e, a.c) ? a.i : a.e); break;
    case 3: velocidade(e, a); break;
    case 4: contador(e, a); break;
    case 5: acoes(e, e.G.A[a.n]); break;
    case 6: if (a.x == undefined) break; if (a.b && pontaDe(e, a.b, a.x, a.y)) efeito(a.n, PSAI[0], PSAI[1], e.f, a.z, a.f ? e : null, a.t, a.r + PSAI[2], a.m, a); else efeito(a.n, e.x + a.x * e.f, e.y + a.y, e.f, a.z, a.f ? e : null, a.t, a.r, a.m, null); break;
    case 7: paraEfeito(a.n, e); break;
    case 8: e.ar = e.ar && e.ar.t0 == tempo ? e.ar : { t0: tempo, L: [] }; e.ar.L.push({ a, n: 0, m: [], q: [] }); break;
    case 9: e.vig.push({ e: a.e, t: a.t }); break;
    case 10: if (a.q) { if (!tem(e.inv, a.t)) e.inv.push(a.t); } else { const i = e.inv.indexOf(a.t); if (i >= 0) e.inv.splice(i, 1); } break;
    case 11: criaDe(e, a); break;
    case 12: tiro(e, a); break;
    case 13: if (a.n == 'healthpercent') e.hp = e.hp0 * a.v; else if (a.n == 'gravitymodifier') e.gm = a.v; else e.v[a.n] = a.v; break;
    case 14: if (a.n == 'facing') e.f = -e.f; else e.v[a.n] = !e.v[a.n]; break;
    case 15: envia(e, a); break;
    case 16: if (e.cmd) { for (let i = 0; i < e.cmd.b.length; i++) e.cmd.b[i] = 0; } break;
    case 17: apanha(e, a); break;
    case 59: gatilhos = gatilhos.filter(g => !tem(g.a.tg, a.t)); for (const z of zonas.slice()) if (tem(z.a.tg, a.t)) { z.n = 0; if (z.dentro) { z.dentro = false; acoes(mundo, z.a.s); } } zonas = zonas.filter(z => z.n != 0); break;
    case 60: salta = true; break;
    case 61: e.livre = a.k; if (a.k) { e.chao = null; } break;
    case 63: e.v[a.k] = a.v; break;
    case 65: e.mira = a.k == 2 && e.alvo ? [e.alvo.x, e.alvo.y] : null; break;   // 0 segue o alvo, 2 fixa a mira onde ele esta
    case 62: if (e.A.c) e.stam = e.A.c.st; break;
    case 64: { let n = 0; for (const q of ents.slice()) if (!q.fora && q.time == 2 && q.A.k == 'ai' && q.hp > 0 && n < a.m && Math.abs(q.x - e.x) < a.r) { n++; const o = cria(a.n, q.x, q.y, 1, a.s); if (o) { o.time = 1; o.alvo = q; } } break; }
    case 18: e.z = a.d; break;
    case 19: if (e.preso) { const p = e.preso; acerta(e, p, a.d, true); if (p.hp <= 0) p.morreuPreso = true; } break;
    case 20: tira(e); break;
    case 21: larga(e, a); break;
    case 22: { let s = 0; for (const x of a.l) s += x.w; let r = sorte() * s; for (const x of a.l) { r -= x.w; if (r <= 0) { acoes(e, x.a); break; } } break; }
    case 23: contexto(e, a); break;
    case 24: mancha(a, e); break;
    case 25: premio(e); break;
    case 26: for (const x of a.l) if (!x.c || val(e, x.c)) { acoes(e, x.a); break; } break;
    case 27: if (e.chao && e.chao[4]) { e.passa = e.chao; e.passaT = .35; e.chao = null; e.y -= 4; } break;
    case 28: { let i = cams.length - 1; while (i >= 0 && cams[i] !== a.i) i--; if (i >= 0) cams.splice(i, 1); break; }
    case 29: cams.push(a.i); break;
    case 30: { const i = e.tapa.indexOf(a.s); if (a.k == 0) { if (i < 0) e.tapa.push(a.s); } else if (i >= 0) e.tapa.splice(i, 1); break; }
    case 31: treme(a); break;
    case 32: if (a.q) filaT.push({ q: a.q, t: tempo + a.q.k / 60, e }); break;
    case 33: if (a.q) { if (a.r) { for (let i = limites.length - 1; i >= 0; i--) if (!deOnda(limites[i])) limites.splice(i, 1); limites.push(a.r); } else limites.length = 0; } else { let i = limites.length - 1; while (i >= 0 && deOnda(limites[i])) i--; if (i >= 0) limites.splice(i, 1); } break;
    case 34: velAlvo = a.v; velPasso = a.t > 0 ? Math.abs(velSim - a.v) / a.t : 9; if (!(velPasso > 0)) velPasso = 9; break;
    case 35: puxa(e, a); break;
    case 36: assenta(e); break;
    case 37: aviso(a.m, a.t); break;
    case 38: semCmd = a.v; break;
    case 39: fichas[a.t] = e; e.ficha = a.t; e.fichaW = a.w; break;
    case 40: faixas(a.v, a.t); break;
    case 41: filme(a.n); break;
    case 42: ondas.push({ a, i: -1, est: 0, t: 0, fila: [], viv: [] }); if (a.b) limites.push(a.b); break;
    case 43: if (a.f) zonas.push({ a, n: a.n, dentro: false }); break;
    case 44: gatilhos.push({ a, n: a.n, v: false, g: grupoDe(a.c), t: tempo }); break;
    case 45: areas.push(a); break;
    case 46: titulo(a.t, a.d); break;
    case 47: hudV = a.v; break;
    case 48: if (e == jog) levado = 3; { const q = e.fase || a.x > 0 && !e.es ? jog : e; if (q) { q.x = a.x; q.y = a.y; q.vx = q.vy = 0; q.chao = null; q.shim = q.poste = q.muroPreso = null; assenta(q); if (a.e) vai(q, a.e); if (q == jog) salta = true; } break; }
    case 49: bote(e, a); break;
    case 50: e.hp = Math.min(e.hp0, e.hp + (a.p ? a.v * e.hp0 : a.v)); break;
    case 51: vai(e, a.s); break;
    case 52: tinta(a, e); break;
    case 53: ganha(a.n); break;
    case 54: if (jog) empunha(a.n); break;
    case 55: for (const q of ents) if (q != e && !q.fora && Math.hypot(q.x - e.x, q.y - e.y) <= a.r && val(q, a.c)) { e.lig[a.l] = q; if (a.b) q.lig[a.b] = e; break; } break;
    case 56: e.emp = [a.x, a.y]; break;
    case 57: if (a.q == 1) { const x0 = a.x - a.w / 2, x1 = a.x + a.w / 2, y0 = a.y - a.h / 2, y1 = a.y + a.h / 2; e.caixa = [0, [[x0, y0, x0, y1, 0, a.t], [x0, y1, x1, y1, 0, a.t], [x1, y1, x1, y0, 0, a.t], [x1, y0, x0, y0, 0, a.t]]]; } else if (a.q == 2 && e.caixa) { e.caixa = null; if (e.sol) soltaSol(e); tiraChao(e); } else if (a.q == 0) { tiraChao(e); e.br = [e.x + a.x - a.w / 2, e.y + a.y, e.x + a.x + a.w / 2, e.y + a.y, 0, a.t.length ? a.t : ['wood'], e]; CHAO.push(e.br); SOLTO.c.push(e.br); e.brX = e.x; e.brY = e.y; } else tiraChao(e); break;
    case 58: e.y += a.y; break;
  }
}
function contador(e, a) {
  const z = a.z ? sorte() * a.z : 0;
  switch (a.k) {
    case 'set': delete e.rel[a.n]; e.ct[a.n] = a.v + z; break;
    case 'inc': e.ct[a.n] = conta(e, a.n) + (a.v || 1); delete e.rel[a.n]; break;
    case 'dec': e.ct[a.n] = conta(e, a.n) - 1; delete e.rel[a.n]; break;
    case 'add': e.ct[a.n] = conta(e, a.n) + a.v; delete e.rel[a.n]; break;
    case 'setcountdown': e.rel[a.n] = { v: a.v + z, r: a.r || -1, l: a.l, t: tempo }; break;
    case 'setratewithlimit': case 'setrate': e.rel[a.n] = { v: conta(e, a.n), r: a.r, l: a.r < 0 ? a.l : -99999, h: a.k == 'setratewithlimit' && a.r > 0 ? a.l : 1e9, t: tempo }; break;
  }
}
function velocidade(e, a) {
  switch (a.k) {
    case 0: case 5: e.vx = a.x * e.f; e.vy = a.y; e.atr = false; if (a.y > 1) { e.chao = null; e.muroPreso = null; } break;
    case 1: if (e.muroPreso) { e.vx = 0; e.vy = a.x; e.atr = false; break; } e.vx = a.x * e.f; if (!e.chao && a.y) e.vy = a.y; e.atr = false; break;
    case 2: if (e.gol) { const g = e.gol; if (e.chao && g.k * Math.sin(g.a) < 60) e.vx = Math.cos(g.a) * g.k * e.f - (g.g ? g.g * e.f : 0); else { e.vx = Math.cos(g.a) * g.k * e.f; e.vy = Math.sin(g.a) * g.k; if (e.vy > 1) { e.chao = null; } } e.atr = !!e.chao; } break;
    case 3: e.vx *= a.x; e.vy *= a.y; e.atr = false; break;
    case 4: e.atr = true; if (e.muroPreso) e.vy = 0; break;
    case 6: { const q = e.alvo, g = GRAV * e.A.gm; let dx = q ? q.x - e.x : 300 * e.f, dy = q ? q.y - e.y : 0; if (q && dx * e.f < 0) dx = 60 * e.f; dy = Math.max(-300, Math.min(420, dy)); dx = Math.max(-620, Math.min(620, dx)); const vy = Math.sqrt(2 * g * (Math.max(0, dy) + 110)), t = (vy + Math.sqrt(Math.max(0, vy * vy - 2 * g * dy))) / g; e.vx = dx / Math.max(.3, t); e.vy = vy; e.chao = null; e.muroPreso = null; e.atr = false; break; }
    case 8: e.vx = Math.cos(e.rot) * a.x * e.f; e.vy = Math.sin(e.rot) * a.x; e.gira = a.x; e.atr = false; break;
    case 7: if (e.shim && e.shim[0] == e.shim[2]) { e.vx = 0; e.vy = a.x; } else { e.vx = a.x * e.f; e.vy = 0; } e.atr = false; break;
  }
}
function contexto(e, a) {
  if (a.s == 3 || a.s == 2) { for (const q of ents.slice()) if (!q.fora && tem(q.et, a.t)) { q.autor = e; acoes(q, a.x); } return; }
  if (a.s == 30 && a.t) { for (const q of ents.slice()) if (!q.fora && q != (jog && jog.arma) && tem(q.et, a.t)) acoes(q, a.x); }   // chega a todos os que tem a etiqueta
  if (a.s == 30 && jog && jog.arma && tem(jog.arma.et, a.t) && a.x.some(k => k.a == 20)) { jog.arma = null; return; }   // a metralhadora que esta nas maos desaparece
  if (a.s == 30 && a.t) { if (jog && jog.arma && tem(jog.arma.et, a.t)) acoes(jog.arma, a.x); return; } const q = outro(e, a.s, a.t); if (q) acoes(q, a.x);
}
function envia(e, a) {
  switch (a.k) {
    case 0: { const ev = a.e == 'switch_event' && e.v.switch_event ? e.v.switch_event : a.e; for (const q of ents.slice()) { if (q == e || q.fora) continue; if ((a.m || a.o) && (q.time == e.time ? !a.m : !a.o)) continue; if (a.r && Math.hypot(q.x - e.x, q.y - e.y) > a.r) continue; if (a.c && !val(q, a.c)) continue; manda(q, ev); } break; }   // sem filtro de equipa: chega a todos
    case 2: if (e.usa) manda(e.usa, a.e); break;
    case 3: for (const k in e.lig) if (e.lig[k] && !e.lig[k].fora) manda(e.lig[k], a.e); break;
    case 5: if (e.cer) mandaC(e, a.e); break;
    case 1: if (e.chao && e.chao.length > 6 && e.chao[6] && !e.chao[6].fora) manda(e.chao[6], a.e); break;
    case 4: anuncia(a.e); break;
    default: manda(e, a.e);
  }
}
// ---------- criar e tirar ----------
const TABS = {};
let palN = '';   // paleta que a fase da ao objeto que vai nascer (quem nasce dele herda-a)
function tabDe(o, p) { const A = ATRIB[o], T = p ? FASE.tons[o + '|' + p] : null, k = T ? o + '|' + p : o; return TABS[k] ||= N_tabela(T || A.P, A.L, A.L); }
function cria(nome, x, y, f, est, et = NADA) {
  const A = ATRIB[nome], pal = palN; palN = ''; if (!A || !GRAFO[A.sg]) return null; if (ents.length > 110 && jog && morteT == 0 && tempo > tCome + 1) { varre(900); if (ents.length > 170) return null; } const c = A.c;
  const e = { id: ++nEnt, nome, A, G: GRAFO[A.sg], tab: tabDe(nome, pal), pal, x, y, vx: 0, vy: 0, f: f || 1, es: null, sub: null, t: 0, tE: 0, iAt: 0, iSb: 0, an: null, anN: '', dur: 0, laco: false, fimE: false, semA: false, hp: c ? c.hp : 1, hp0: c ? c.hp : 0, stam: c ? c.st : 0, tSt: 0, ct: {}, rel: {}, v: {}, vig: [], inv: [], tapa: [], et: et.slice(), lig: {}, ar: null, chao: null, muro: null, muroPreso: null, shim: null, poste: null, br: null, passa: null, passaT: 0, gm: 1, atr: false, emp: null, cmd: null, cer: null, ce: null, tC: 0, bt: [], alvo: null, preso: null, dono: null, quemBateu: null, gol: null, dadoGol: null, vitima: null, autor: null, mira: null, deFrente: true, acertou: false, usa: null, arma: null, gran: 0, consumo: 'weapon_grenade', pesada: 'machete', longe: 'throwingknives', rot: 0, gira: 0, livre: 0, caixa: null, daFase: false, brX: 0, brY: 0, saltos: 0, sol: null, solK: null, quemFez: null, dRef: 0, time: A.k == 'player' ? 1 : A.k == 'ai' ? 2 : 0, z: 0, fora: false, prof: 0, mud: 0, fxA: null, iFx: 0, puxT: 0, puxX: 0, ficha: '', fichaW: '', morte: null, morta: false, pisca: 0, cor: null, morreuPreso: false, usos: A.pk ? A.pk.maxuses || 1 : 0, tBat: -99, solN: null, solM: null, corN: null, corK: null, golN: null, golM: null, son: null, sonC: null, sonH: 0, sonN: 0, trF: null };
  if (A.k == 'ai') { e.cer = A.ia && CEREBRO[A.ia.b] || null; if (e.cer) e.ce = e.cer.E[e.cer.d]; }
  ents.push(e); if (A.k != 'prop') pess.push(e); assenta(e); vai(e, est && e.G.E[est] ? est : A.s0); manda(e, 'onspawn'); manda(e, 'onfirstupdate'); return e;
}
const PSAI = [0, 0, 0];   // ponto de saida: x, y e angulo da peca
function pontaDe(e, b, ox, oy) {   // onde esta agora a peca b do boneco (a arma, quase sempre), mais o desvio pedido
  const T = OSSOS ? OSSOS[e.anN] : null; if (!T) return false;
  for (const g of T) { if (g.b != b || (g.f && !tem(e.A.L, g.f))) continue; const K = g.k; let i = 0; while (i + 5 < K.length && K[i + 5] <= e.t + .001) i += 5; const r = K[i + 3], c = Math.cos(r), s = Math.sin(r), y = oy * K[i + 4]; PSAI[0] = e.x + (K[i + 1] + c * ox - s * y) * e.f; PSAI[1] = e.y + K[i + 2] + s * ox + c * y; PSAI[2] = r; return true; }
  return false;
}
function rumoDe(e) {   // para onde o jogador atira: o contador do jogo (1 baixo, 2 diagonal baixo, 3 frente, 4 diagonal cima, 5 cima); se ja foi limpo, o nome da animacao
  const s = conta(e, 'shootposition'), n = e.anN; if (s) return (s - 3) * Math.PI / 4; if (n.includes('_air_')) return 0;
  const g = n.includes('angle') ? Math.PI / 4 : Math.PI / 2; return n.includes('_up') ? g : n.includes('_down') || n.includes('_dwn') ? -g : 0;
}
function apontaDe(e, a, q, p, y0) {   // velocidade de saida: rumo do alvo, da arma ou do direcional, com a pequena variacao do original
  let v = Math.hypot(a.vx, a.vy), g = Math.atan2(a.vy, a.vx); if (a.am) { const m = miraDe(e); if (m) g = Math.atan2(m[1] + 60 - y0, Math.max(1, (m[0] - q.x) * e.f)); }
  if (a.ba && p) g += PSAI[2]; if (a.sd) g += rumoDe(e); if (a.an) g -= a.an; if (a.ar) g += (sorte() * 2 - 1) * a.ar; if (a.vr) v = Math.max(0, v + (sorte() * 2 - 1) * a.vr);
  q.rot = g; if (v > 0) { q.vx = Math.cos(g) * v * e.f; q.vy = Math.sin(g) * v; q.chao = null; }
}
function criaDe(e, a) { if (a.d > 0) { filaT.push({ q: { k: 0, a: [Object.assign({}, a, { d: 0 })], s: null }, t: tempo + a.d, e }); return null; } const abs = a.f >= 0; let f = abs ? (a.f == 2 ? (jog && jog.x < a.x ? -1 : 1) : a.f == 1 ? -1 : 1) : e.f; const p = !abs && a.b ? pontaDe(e, a.b, a.x, a.y) : false, x = abs ? a.x : p ? PSAI[0] : e.x + a.x * e.f, y = abs ? a.y : p ? PSAI[1] : e.y + a.y, q = (palN = a.p || e.pal || '', cria(a.n, x, y, f, a.e, a.g)); if (!q) return null; if (p) { q.y = y; q.chao = null; } if (a.am || a.ba || a.sd || a.an || a.ar || a.vr) apontaDe(e, a, q, p, y); else if (a.vx || a.vy) { q.vx = a.vx * e.f; q.vy = a.vy; q.chao = null; } if (a.s.length) acoes(q, a.s); q.morte = a.m; q.autor = e; q.daFase = e == mundo; if (!abs) { if (!q.A.pk) q.time = e.time; q.quemFez = e; } return q; }
function tiraChao(e) { if (!e.br) return; const i = CHAO.indexOf(e.br); if (i >= 0) CHAO.splice(i, 1); tiraDe(SOLTO.c, e.br); for (const q of ents) if (q.chao == e.br) { q.chao = null; q.y -= 2; if (!manda(q, 'onfall') && q.G.E.fall && q.A.k != 'prop') vai(q, 'fall'); } e.br = null; }
function tira(e) { if (e.fora) return; e.fora = true; tiraChao(e); if (e.sol) soltaSol(e); soltaFicha(e); morreu(e); if (e.preso) { e.preso.dono = null; e.preso = null; } if (e.dono) { e.dono.preso = null; e.dono = null; } }
function morreu(e) { if (e.morta) return; e.morta = true; if (e.morte && e.morte.length) acoes(e, e.morte); if (e.time == 2) manda(e, 'onkilled'); }
function soltaFicha(e) { if (e.ficha && fichas[e.ficha] == e) fichas[e.ficha] = null; e.ficha = ''; }
// ---------- golpes ----------
function invulneravel(v, d) { if (v.fora || v.v.isdead || v.v.forceinvincible) return true; if (v.A.k == 'prop' && !v.A.P.length) return true; if (v.A.k != 'prop' && temEt(v, 'invincible')) return true; for (const t of v.inv) if (tem(d.t, t) || t == 'hitinvincible' || t == 'invincible') return true; return v.A.c ? v.A.c.i : true; }
function acerta(e, v, d, certo = false) {   // e bate em v com o golpe d
  if (!v.A.c) return false; if (!certo && invulneravel(v, d)) return false; const lado = (e.x - v.x) * v.f >= 0;
  if (!certo && lado && temEt(v, 'blocking') && !tem(d.t, 'unblockable') && !tem(d.t, 'blockbreak')) { v.gol = d; v.quemBateu = e; v.deFrente = true; manda(v, tem(d.t, 'projectile') ? 'blockedshot' : 'onblockedhit'); if (v.gol == d) manda(e, 'onwasblocked'); return true; }
  let q = d.d * (e.A.c ? e.A.c.am : 1); for (const m of v.A.c.m) if (tem(d.t, m[0])) q *= m[1]; if (v == jog) q *= DIF[dific]; if (d.h) q = 0; if (v == jog && (deus || vidaInf)) q = 0;
  v.son = null; v.hp -= q; v.gol = d; v.quemBateu = e; v.deFrente = lado; v.stam -= d.s; v.tSt = 0; v.tBat = tempo; if (q > 0) v.v.damageaccumulator = (Number(v.v.damageaccumulator) || 0) + q; v.pisca = .12; e.vitima = v; e.dadoGol = d; if (!v.alvo && e.time != v.time) v.alvo = e;
  if (!certo) { if (v.A.c.v && !lado && !v.dono) v.f = -v.f; if (!tem(d.t, 'nofx') && q > 0 && !(v.A.k == 'prop' && v.hp + q <= 0)) { efeito('hits_2', v.x + 20 * v.f, Math.max(e.y, v.y) + 110, e.f, 1, null, false); if (e == jog) conta1(q); } }
  if (d.td >= 0 && !certo && v.A.k != 'prop' && !v.A.fx) { const dd = (v.x - e.x) * e.f; if (!d.po || dd < d.td) { v.puxX = e.x + d.td * e.f; v.puxT = Math.max(.05, d.tt); } }
  if (e.arma && tem(d.t, 'pickup')) e.arma.usos--;
  if (v.hp <= 0) morreu(v);
  const s0 = v.es; manda(v, tem(d.t, 'projectile') && v.A.k == 'prop' ? 'onshot' : 'onhit'); if (v.es == s0 && tem(d.t, 'projectile') && v.A.k != 'prop') manda(v, 'onshot');
  if (v.hp <= 0 && !v.fora && !v.dono && v.A.k == 'ai' && !v.v.isdead && v.es == s0) { if (v.G.E.dead_slash) vai(v, 'dead_slash'); else tira(v); }
  return true;
}
// corpo de quem leva o golpe: as pessoas usam o tamanho padrao; os objetos que nao atacam trazem a area na propria animacao
const CORPO = [0, 0, 0, 0];
function areaDe(v) { v.corN = v.anN; v.corK = null; const M = GOLPES[v.anN]; if (M) for (const g of M) if (g.f && tem(v.A.L, g.f) && !g.g.length) { v.corK = g.k[0]; break; } return v.corK; }   // a area de um objeto so muda com a animacao
function corpo(v) {
  const r = v.A.r, h = temEt(v, 'onground') ? 60 : v.A.h * .85; CORPO[0] = v.x - r; CORPO[1] = v.y; CORPO[2] = v.x + r; CORPO[3] = v.y + h; if (v.A.k != 'prop' || v.ar) return CORPO;
  const k = v.corN == v.anN ? v.corK : areaDe(v); if (k) { CORPO[0] = Math.min(CORPO[0], v.f > 0 ? v.x + k[1] : v.x - k[3]); CORPO[2] = Math.max(CORPO[2], v.f > 0 ? v.x + k[3] : v.x - k[1]); CORPO[1] = Math.min(CORPO[1], v.y + k[2]); CORPO[3] = Math.max(CORPO[3], v.y + k[4]); }
  return CORPO;
}
function passaGolpes(e) {
  if (!e.ar) return; if (e.golN != e.anN) { e.golN = e.anN; const T = GOLPES[e.anN]; e.golM = T ? T.filter(g => !g.f || tem(e.A.L, g.f)) : null; } const M = e.golM; if (!M) return;
  for (const r of e.ar.L) {
    const a = r.a; if (r.n >= a.n) continue;
    for (const g of M) {
      if (e.t < g.a - .001 || e.t > g.b + DT) continue; if (a.r && !tem(g.g, a.r)) continue; let k = g.k[0]; for (const q of g.k) if (q[0] <= e.t) k = q;
      const x0 = e.f > 0 ? e.x + k[1] : e.x - k[3], x1 = e.f > 0 ? e.x + k[3] : e.x - k[1], y0 = e.y + k[2], y1 = e.y + k[4];
      for (const v of ents) {
        const d = v.x - x0, rv = v.A.r + 12; if (v.time != 0 && (d < -rv - 1 || v.x - x1 > rv + 1)) continue;   // longe: nem vale a pena ver o resto
        if (v == e || v.fora || v.dono || !v.A.c || (v.time == e.time && !a.eu)) continue; if (v.time == 0 && v.A.k == 'prop' && a.g) continue; const B = corpo(v);
        if (B[2] + 12 < x0 || B[0] - 12 > x1 || B[3] < y0 || B[1] > y1) continue; const i = r.m.indexOf(v.id); if (i >= 0) { if (r.q[i] >= a.v || tempo - (v.uG || 0) < Math.max(a.hp, .03)) continue; }
        if (a.g && !(v.A.ag && v.A.ag.s) && v.A.k != 'prop') continue; if (r.n >= a.n) break; if (!acerta(e, v, a.d)) continue; v.uG = tempo; if (i < 0) { r.m.push(v.id); r.q.push(1); } else r.q[i]++; r.n++; const s = e.es;
        if (a.g) { if (agarra(e, v)) return; } else { e.acertou = true; manda(e, 'onhitother'); } if (e.es != s || !e.ar) return;
      }
    }
  }
}
function tiro(e, a) {   // linha reta ate ao primeiro alvo ou parede
  const k = e.cmd; let g = a.g; if (a.z && k && Math.hypot(k.mx, k.my) > .4) { g = Math.atan2(k.my, k.mx * e.f); if (temEt(e, 'onground') || e.chao) g = Math.max(-.9, Math.min(1.75, g)); } if (e.cer && e.alvo) { const m = miraDe(e); g = Math.max(-1, Math.min(1, Math.atan2(m[1] - e.y, Math.max(1, Math.abs(m[0] - e.x))))); }
  g += (sorte() - .5) * a.s; const x0 = e.x + 40 * e.f, y0 = e.y + 125, dx = Math.cos(g) * e.f, dy = Math.sin(g); let L = parede(x0, y0, dx, dy, 1800), n = 0; const T = [];
  for (const v of ents) { if (v == e || v.fora || v.dono || !v.A.c || v.time == e.time || v.A.k == 'prop' && v.hp <= 0 && temEt(v, 'invincible')) continue; const B = corpo(v), t = ((B[0] + B[2]) / 2 - x0) * dx + ((B[1] + B[3]) / 2 - y0) * dy; if (t < -20 || t > L) continue; const px = x0 + dx * t, py = y0 + dy * t; if (px > B[0] - 26 && px < B[2] + 26 && py > B[1] - 10 && py < B[3] + 24) T.push([t, v]); }
  T.sort((p, q) => p[0] - q[0]); for (const t of T) { if (n >= a.n) break; if (acerta(e, t[1], a.d)) { n++; L = t[0]; e.acertou = true; } }
  const k1 = tem(a.d.t, 'throwingknife') ? 1 : 0, dv = k1 ? Math.max(.1, Math.min(.2, L / 5000)) : .07; tracos.push({ x: x0, y: y0, x1: x0 + dx * L, y1: y0 + dy * L, t: dv, d: dv, k: k1 }); if (!n && L < 1790) efeito('faisca', x0 + dx * L, y0 + dy * L, e.f, .6, null, false);
}
// ---------- agarrar ----------
function agarra(e, v) {
  if (e.preso || v.dono || v.fora) return false; const s = e.es; e.preso = v; v.dono = e; v.quemBateu = e; e.vitima = v; v.ar = null; v.vx = v.vy = 0; soltaFicha(v); manda(v, 'grappled');
  if (!manda(e, 'grapple') || e.es == s) { e.preso = null; v.dono = null; return false; } return true;
}
function larga(e, a) {
  const v = e.preso; if (!v) return; e.preso = null; v.dono = null; v.x = e.x + 60 * e.f; v.y = e.y; v.f = a.m ? e.f : -e.f; v.chao = e.chao; if (a.v) { v.gol = { d: 0, k: a.v, a: a.g, g: a.gs, t: ['thrown'], s: 0, z: 0, td: -1, tt: 0, po: false, h: true, n: [], na: false }; v.vx = Math.cos(a.g) * a.v * v.f; v.vy = Math.sin(a.g) * a.v; if (v.vy > 1) v.chao = null; }
  if (v.hp <= 0) morreu(v); if (a.s && v.G.E[a.s]) vai(v, a.s); else if (!manda(v, a.e || 'grapplerelease')) vai(v, v.hp <= 0 && v.G.E.dead ? 'dead' : v.A.s0);
}
function bote(e, a) {   // salto para cima do inimigo mais perto na direcao da alavanca
  let m = null, md = 1e9; const k = e.cmd; for (const v of ents) { if (v == e || v.fora || v.dono || v.time != 2 || v.hp <= 0 || !(v.A.ag && v.A.ag.s)) continue; const dx = (v.x - e.x) * e.f, dy = v.y - e.y; if (dx < -60 || dx > 900 || Math.abs(dy) > 700) continue; const d = dx + Math.abs(dy) * 1.5; if (d < md) { md = d; m = v; } }
  e.chao = null; e.muroPreso = null; if (!m) { e.vx = Math.cos(a.g) * a.v * .45 * e.f + 300 * e.f; e.vy = Math.sin(a.g) * a.v * .45; return; }
  manda(m, 'pounce'); const dx = m.x - e.x, dy = m.y - e.y, g = GRAV * e.A.gm, h = Math.max(120, Math.min(a.h, 160 + Math.max(0, dy))), vy = Math.sqrt(2 * g * h), t = (vy + Math.sqrt(Math.max(0, vy * vy - 2 * g * dy))) / g; e.vy = vy; e.vx = dx / Math.max(.2, t);
}
function puxa(e, a) { let m = null, md = a.d; for (const q of ents) if (q != e && !q.fora && (tem(q.A.g, a.t) || tem(q.et, a.t))) { const d = Math.abs(q.x - e.x); if (d < md) { md = d; m = q; } } if (m) { e.puxX = m.x + (e.x < m.x ? -a.g : a.g); e.puxT = Math.max(.05, a.m); } }
// ---------- armas do chao e premios ----------
function apanha(e, a) {
  switch (a.k) {
    case 0: { let m = null, md = a.r; for (const q of ents) if (!q.fora && !q.dono && q.A.pk && (!a.t || tem(q.A.g, a.t))) { const d = Math.hypot(q.x - e.x, q.y - e.y); if (d < md) { md = d; m = q; } } if (m) pega(e, m); break; }
    case 2: e.arma = null; break;
    case 3: if (e.arma) e.arma.usos--; break;
    case 4: e.gran = Math.max(0, e.gran - 1); break;
    case 1: { const q = e.arma; e.arma = null; if (q) { palN = q.pal; const n = cria(q.nome, e.x + a.x * e.f, e.y + a.y, e.f, a.e); if (n) { n.vx = a.vx * e.f; n.vy = a.vy; n.chao = null; n.time = e.time; n.quemFez = e; n.usos = q.usos; n.ct = q.ct; } } break; }
  }
}
const GMAX = 3;
function pega(e, m) {   // garrafa cura logo; granada vai para o bolso; o resto fica na mao
  if (tem(m.A.g, 'health')) { tira(m); manda(e, m.A.pk.event); return; } if (tem(m.A.g, 'consumableweapon')) { if (e.consumo != m.nome) { e.consumo = m.nome; e.gran = 0; } if (e.gran < GMAX) { e.gran = Math.min(GMAX, e.gran + m.usos); tira(m); manda(e, m.A.pk.event); } return; } e.arma = m; m.fora = true;
}
function premio(e) {   // o que cada um deixa cair, com os pesos originais
  const c = e.A.c; if (!c || conta(e, 'spawnnoloot') == 1) return; if (e.A.k == 'ai') pontos += c.dv; if (!c.lt || !c.lt.length || sorte() > c.lp) return; let s = 0; for (const l of c.lt) s += l[1]; s *= sorte();
  for (const l of c.lt) { s -= l[1]; if (s > 0) continue; if (!l[0]) { pontos += 25; return; } const n = cria(l[0], e.x, e.y + 60, e.f, 'drop'); if (n) { n.vx = -96 * e.f; n.vy = 480; n.chao = null; } return; }
}
// ---------- armas ganhas ao longo da campanha ----------
const novasArmas = () => ({ machete: 1, throwingknives: 1, sword: 1, scythe: 1, revolver: 1, uzi: 1 }); let ganhas = novasArmas();
const PESADAS = ['machete', 'saw', 'sledgehammer', 'sword', 'scythe'], LONGE = ['throwingknives', 'pistols', 'shotgun', 'revolver', 'uzi'];
function empunha(n) { if (tem(PESADAS, n)) jog.pesada = n; else if (tem(LONGE, n)) jog.longe = n; }
function ganha(n) { if (n == 'chainsaw') n = 'saw'; const nova = !ganhas[n]; ganhas[n] = 1; empunha(n); if (nova) aviso2(n); }
function anuncia(ev) { for (const g of gatilhos.slice()) if (g.a.ev == ev && g.n != 0 && val(mundo, g.a.c)) { if (g.n > 0) g.n--; acoes(mundo, g.a.e); } }
const deOnda = b => { for (const o of ondas) if (o.a.b == b) return true; return false; };
// "quando o grupo acabar" so vale depois de o grupo ter aparecido (ou passados 5 s sem ele)
function grupoDe(c) { return c && c.o == 8 && c.l && c.l.o == 21 && c.r && c.r.o == 10 && c.r.v === 0 ? c.l.t : ''; }
