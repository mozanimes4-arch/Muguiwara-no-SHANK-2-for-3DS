'use strict';
// Shank 2: desenho, comandos e o quadro do console. N_... sao funcoes em C do motor de 3DS.
const cx = { globalAlpha: 1, globalCompositeOperation: 'source-over', fillStyle: '#000', strokeStyle: '#000', lineWidth: 1, textAlign: 'start', font: '' }; N_cx(cx);
let BR = true, vidaV = 1, maxCombo = 0, viuInicio = false, filmeT = 0, guardado = null, nQua = 0, est2 = 'titulo', cartaz = null, cartazT = 0, msg = '', msgT = 0, faixa = 0, faixaV = 0, negro = 1, negroV = 0, manchas = [], fimT = 0, menuI = 0, antB = 0, qFilme = -1, filmeN = '', depois = null; const EIXO = [0, 0]; let NF = 0;
// ---------- comandos do 3DS ----------
// bits do motor: 1 B, 2 A, 4 Y, 8 X, 16 L, 32 R, 64 ZL ou SELECT, 128 ZR, 256 e 65536 alavanca C, 512 START, 4096 cima, 8192 baixo, 16384 esquerda, 32768 direita
function leComandos() {
  const b = N_botoes(EIXO, est2 != 'jogo'); let x = EIXO[0], y = -EIXO[1]; if (b & 32768) x = 1; if (b & 16384) x = -1; if (b & 4096) y = 1; if (b & 8192) y = -1; if (Math.abs(x) < .25) x = 0; if (Math.abs(y) < .3) y = 0;
  let r = 0; if (b & 1) r |= 1; if (b & 4) r |= 2; if (b & 8) r |= 4; if (b & 32) r |= 8; if (b & 16) r |= 16 | 128; if (b & 2) r |= 32; if (b & 64) r |= 64; CR.x = x; CR.y = y; CR.b = r; CR.d = b & 128 ? (x < 0 ? -1 : x > 0 ? 1 : 2) : b & 256 ? -1 : b & 65536 ? 1 : 0; return y > .5 ? b | 4096 : y < -.5 ? b | 8192 : b;
}
// ---------- efeitos: animacoes originais (FX) e particulas simples ----------
const FX = N_dados('FX'), SONS = N_dados('SONS'), TFX = {}, IMG = {}; const img = n => IMG[n] ||= N_imagem('s2/' + n);
const DUR = { fogo: 1.6, sangue: .5, faisca: .22, po: .6 };
function efeito(n, x, y, f, z, e, atras, r, m, b) {
  const F = FX[n]; if (!F || fxs.length > 48 || Math.abs(x - camX) > 1500) return; if (e) for (const q of fxs) if (q.e == e && q.n == n && F.p == 'fogo') { q.t = 0; return; }
  const A = []; let d = F.p ? DUR[F.p] : 0; for (const a of F.a) { const c = a[0] + '+' + a[1], t = TFX[c] ||= N_tabela([a[1]], [a[0]], [a[0]]), an = t.n[a[2]]; if (!an) continue; const u = an.nq / an.fps; A.push({ t, an, a }); if (a[9] + u > d) d = a[9] + u; } if (!A.length && !F.p) return;
  fxs.push({ n, x, y, dx: e ? (x - e.x) * e.f : 0, dy: e ? y - e.y : 0, f: m ? -f : f, z: z || 1, e, t: 0, d: Math.min(4, d), s: (nSem = (nSem + 37) % 9973), a: !!atras, A, p: F.p, r: r || 0, b: e && b ? b : null });
}
let nSem = 1; function paraEfeito(n, e) { for (const f of fxs) if (f.e == e && (f.n == n || !n)) f.t = 99; }
const mancha = (a, e) => { if (manchas.length > 24) manchas.shift(); manchas.push([e.x + (a.x || 0) * e.f, e.y, nEnt % 4]); };
const RUI = i => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); }, M6 = [0, 0, 0, 0, 0, 0];
function pintaFx(f, vx, vy, K) {
  if (f.b && f.e && pontaDe(f.e, f.b.b, f.b.x, f.b.y)) { f.dx = (PSAI[0] - f.e.x) * f.e.f; f.dy = PSAI[1] - f.e.y; f.r = f.b.r + PSAI[2]; }   // o clarao e a mira laser acompanham a arma
  const wx = f.e ? f.e.x + f.dx * f.e.f : f.x, wy = f.e ? f.e.y + f.dy : f.y, X = (wx - vx) * K, Y = 270 - (wy - vy) * K; if (X < -140 || X > 620 || Y < -160 || Y > 430) return;
  for (const q of f.A) { const a = q.a, t = f.t - a[9]; if (t < 0) continue; const k = Math.floor(t * q.an.fps); if (k >= q.an.nq) continue; const r = a[5] + f.r, c = Math.cos(r) * f.z, s = Math.sin(r) * f.z, ex = a[6], ey = a[7]; M6[0] = f.f * K * c * ex; M6[1] = -f.f * K * s * ey; M6[2] = X + f.f * a[3] * f.z * K; M6[3] = -K * s * ex; M6[4] = -K * c * ey; M6[5] = Y - a[4] * f.z * K; N_anim(q.t, q.an, k, M6, null, null); }
  if (!f.p) return; const p = f.t / f.d; if (p >= 1) return; const fogo = f.p == 'fogo', po = f.p == 'po', n = fogo ? 8 : po ? 5 : 7;
  for (let i = 0; i < n; i++) { const u = fogo ? (p * 3 + RUI(f.s + i)) % 1 : p, a = RUI(f.s + i * 5) * 6.28, v = (40 + 110 * RUI(f.s + i * 3 + 1)) * f.z * K; let px = X + Math.cos(a) * v * (fogo ? .35 : u), py = fogo ? Y - u * 150 * f.z * K - 10 * K : Y + Math.sin(a) * v * u + (f.p == 'sangue' ? 160 * u * u * K : 0), r = (fogo ? 30 * (1 - u) : po ? 20 + 26 * u : f.p == 'sangue' ? 11 * (1 - u) : 7 * (1 - u)) * f.z * K;
    if (r < .3) continue; cx.globalAlpha = po ? .3 * (1 - u) : fogo ? .75 * (1 - u * .6) : 1; cx.fillStyle = fogo ? (u < .35 ? '#ffe49a' : u < .7 ? '#ff9a2a' : '#c8401a') : po ? '#8fa6ad' : f.p == 'sangue' ? '#a30c12' : '#ffe9a8'; N_beginPath(); N_arc(px, py, r, r, 0, 6.29); N_fill(); } cx.globalAlpha = 1;
}
// ---------- sons ----------
let mus = -1, musN = '', musE = '', musV = 0, musA = -1, musAV = 0, amb = -1, ambN = [], ambT = '', vozes = []; let VOLM = .75, VOLE = 1;
const falaDe = s => s.includes('goon') || s.includes('/shank/') || s.includes('razor');
function toca(s, laco, vol) { const L = SONS[s]; if (!L || !L[2].length) return -1; return N_som_toca('s' + L[2][Math.floor(sorte() * L[2].length)], Math.min(1, L[0] * (vol == undefined ? 1 : vol)) * VOLE, laco); }
function som(a, e) {
  const q = a.q, s = a.s;
  if (q == 'playmusic' || q == 'setmusicparam') { if (s && s != 'shank/music/musicslums16') musE = s.split('/').pop(); if (!musE) return; const n = 'm_' + musE + '_' + (a.v || 0); if (n != musN) { if (musA >= 0) N_som_para(musA); musA = mus; musAV = musV; musN = n; musV = 0; mus = N_som_toca(n, 0, true); } return; }
  if (q == 'pushmusic') { ambN.push(s); return; } if (q == 'popmusic') { const i = ambN.indexOf(s); if (i >= 0) ambN.splice(i, 1); return; }
  if (q == 'stopowned' || q == 'stopownedbytag') { for (const v of vozes) if (v.e == e && (v.s == s || q == 'stopownedbytag' && (!s || v.s.includes(s)))) { N_som_para(v.c); v.c = -1; } return; }
  if (q != 'playsound' && q != 'startowned' && q != 'startlooping' && q != undefined) return;
  const d = e && e.x != undefined ? Math.abs(e.x - camX) : 0; if (d > 1500) return; const v = d < 700 ? 1 : 1 - (d - 700) / 900; for (const o of vozes) if (o.s == s && o.t > tempo - .05) return; let n = 0; for (const o of vozes) if (o.c >= 0) n++; if (n > 14) return;
  const c = toca(s, q == 'startlooping', v); if (c >= 0) vozes.push({ c, s, e, t: tempo, v: (SONS[s][0]) * v, l: q == 'startlooping' });
}
function passaSom() {
  for (let i = vozes.length - 1; i >= 0; i--) { const v = vozes[i]; if (v.c < 0 || !N_som_estado(v.c, v.v * VOLE, v.l)) vozes.splice(i, 1); }
  if (mus >= 0) { musV = Math.min(1, musV + .02); if (!N_som_estado(mus, musV * VOLM, true)) mus = N_som_toca(musN, musV * VOLM, true); } if (musA >= 0) { musAV -= .02; if (musAV <= 0) { N_som_para(musA); musA = -1; } else N_som_estado(musA, musAV * VOLM, true); }
  const t = ambN.length ? ambN[ambN.length - 1] : ''; if (t != ambT) { if (amb >= 0) N_som_para(amb); ambT = t; amb = t ? toca(t, true, 1) : -1; } if (amb >= 0) N_som_estado(amb, (SONS[ambT] ? SONS[ambT][0] : .5) * VOLE, true);
}
function calaSons(tudo) { for (const v of vozes) N_som_para(v.c); vozes = []; if (tudo) { if (mus >= 0) N_som_para(mus); if (musA >= 0) N_som_para(musA); if (amb >= 0) N_som_para(amb); mus = musA = amb = -1; musN = ambT = musE = ''; ambN = []; } }
function pausaSons(p) { for (const v of vozes) N_som_pausa(v.c, p); if (mus >= 0) N_som_pausa(mus, p); if (musA >= 0) N_som_pausa(musA, p); if (amb >= 0) N_som_pausa(amb, p); }
// ---------- filmes ----------
const FILMES = N_dados('FILMES'); FILMES.creditos = { m: ['shank2_credits'], q: false }; let restam = [], volta = 'jogo';   // cada cena do original toca um ou mais filmes; as que tem q acabam a fase
function filme(n) { const F = FILMES[n]; if (!F || est2 == 'filme') return; if (!F.m.length) { if (F.q) acabou(); return; } volta = est2; pausaSons(true); filmeN = n; restam = F.m.slice(); if (!proximo()) fimFilme(); }
function proximo() { while (restam.length) { const v = N_filme_abre(restam.shift()); if (v >= 0) { qFilme = v; est2 = 'filme'; filmeT = 0; return true; } } return false; }
function fimFilme() { est2 = volta; pausaSons(est2 == 'creditos' && opV == 'pausa'); negro = 1; negroV = 0; if (FILMES[filmeN].q) acabou(); }
function passaFilme(n) { filmeT += DT; const e = N_filme_estado(qFilme); if (e == 2 || filmeT > .6 && (n & 513) || filmeT > 4 && !e) { N_filme_fecha(qFilme); qFilme = -1; if (!proximo()) fimFilme(); return; } N_filme_tela(qFilme); if (filmeT > 1 && filmeT < 4) N_texto('T', BR ? 'START: passar' : 'START: skip', 424, 256, 9, '#8a8a8a', .5, 2); }
function acabou() { calaSons(true); est2 = 'fim'; fimT = 0; armaP = faseN == 6 ? armaP : jog.pesada; armaL = faseN == 6 ? armaL : jog.longe; if (faseN < 8) { aberta = Math.max(aberta, faseN + 1); const f = faseN; faseN = f + 1; ponto = 0; grava(); faseN = f; } else grava(); }
// ---------- figuras ----------
const PARES = {}, SEMP = {}; function tabela(e) { let t = e.tab, k = e.nome + e.pal; if (e.tapa.length) { k += '-' + e.tapa.join(','); t = SEMP[k] ||= N_sem(e.tab, e.tapa, e.tab.n); } const w = e.arma; if (w) { const a = k + '*' + w.nome + w.pal; t = PARES[a] ||= N_junta(t, w.tab, t.n); k = a; } const p = e.preso; if (!p) return t; return PARES[k + '+' + p.nome + p.pal] ||= N_junta(t, p.tab, t.n); }
function figura(e, vx, vy, K) {
  if (e.dono || !e.an) return; const X = (e.x - vx) * K, Y = 270 - (e.y - vy) * K; if (X < -170 || X > 650 || Y < -190 || Y > 520) return; const n = e.an.nq; let q = Math.floor(e.t * e.an.fps + .001); q = e.laco ? q % n : Math.min(n - 1, q);
  if (e.pisca > 0 && e.time) N_escurece(1, 1, 1, .45); N_anim(tabela(e), e.an, q, [e.f * K, 0, X, 0, -K, Y], null, null); if (e.pisca > 0 && e.time) N_escurece(0, 0, 0, 0);
}
function faca(t, vx, vy, K) {   // faca lancada: lamina e cabo a voar ate ao alvo, com o rasto branco do original
  const C = Math.max(1, Math.hypot(t.x1 - t.x, t.y1 - t.y)), a = (t.x1 - t.x) / C, b = (t.y1 - t.y) / C, p = Math.min(C, 70 + C * (1 - t.t / t.d)), r = Math.max(0, p - 300), X = (t.x + a * p - vx) * K, Y = 270 - (t.y + b * p - vy) * K, u = a * K, w = -b * K;
  cx.globalAlpha = .75; cx.strokeStyle = '#ffffff'; cx.lineWidth = 1.4; N_beginPath(); N_moveTo((t.x + a * r - vx) * K, 270 - (t.y + b * r - vy) * K); N_lineTo(X, Y); N_stroke(); cx.globalAlpha = 1;
  cx.strokeStyle = '#5a4630'; cx.lineWidth = 9 * K; N_beginPath(); N_moveTo(X - 64 * u, Y - 64 * w); N_lineTo(X - 38 * u, Y - 38 * w); N_stroke();
  cx.fillStyle = '#e8ecec'; N_beginPath(); N_moveTo(X, Y); N_lineTo(X - 20 * u - 8 * w, Y - 20 * w + 8 * u); N_lineTo(X - 38 * u - 6 * w, Y - 38 * w + 6 * u); N_lineTo(X - 38 * u + 6 * w, Y - 38 * w - 6 * u); N_lineTo(X - 20 * u + 8 * w, Y - 20 * w - 8 * u); N_fill();
  cx.globalAlpha = .9; cx.strokeStyle = '#fff3c0'; cx.lineWidth = 1.6;
}
function sombra(e, vx, vy, K) { if (e.time == 0 || e.dono || !e.chao) return; const X = (e.x - vx) * K; if (X < -60 || X > 540) return; cx.globalAlpha = .32; cx.fillStyle = '#000'; N_beginPath(); N_ellipse(X, 270 - (e.y - vy) * K + 1, 62 * K, 9 * K, 0, 0, 6.29); N_fill(); cx.globalAlpha = 1; }
function cena() {
  const z = camZ, tr = treT > 0 ? treT : 0, vx = camX - 640 / z + (tr ? Math.sin(tr * 70) * treH * .5 : 0), vy = camY - 360 / z + (tr ? Math.sin(tr * 90) * treV * .4 : 0), K = z * .375; cx.fillStyle = '#05070c'; N_fillRect(0, 0, 480, 270); N_vista(vx, vy, z, tempo);
  tonsJa(); for (let i = 0; i < NF; i++) if (!FASE.frente[i] && TOM[i][3] > .01) N_grupo(i, TOM[i][3], TOM[i]); N_tom(TOMF);
  for (const m of manchas) { const X = (m[0] - vx) * K; if (X > -40 && X < 520) { cx.globalAlpha = .55; cx.fillStyle = '#5a0508'; N_beginPath(); N_ellipse(X, 270 - (m[1] - vy) * K + 1, (30 + m[2] * 9) * K, 6 * K, 0, 0, 6.29); N_fill(); } } cx.globalAlpha = 1;
  for (const e of ents) if (e.time == 0) figura(e, vx, vy, K); for (const e of ents) sombra(e, vx, vy, K); for (const f of fxs) if (f.a) pintaFx(f, vx, vy, K); for (const e of ents) if (e.time && e != jog && !(e.time == 1 && e.A.k == 'player')) figura(e, vx, vy, K); if (jog) figura(jog, vx, vy, K); N_tom(null);
  cx.globalAlpha = .9; cx.strokeStyle = '#fff3c0'; cx.lineWidth = 1.6; for (const t of tracos) if (t.k) faca(t, vx, vy, K); else { N_beginPath(); N_moveTo((t.x - vx) * K, 270 - (t.y - vy) * K); N_lineTo((t.x1 - vx) * K, 270 - (t.y1 - vy) * K); N_stroke(); } cx.globalAlpha = 1; for (const f of fxs) if (!f.a) pintaFx(f, vx, vy, K);
  for (let i = 0; i < NF; i++) if (FASE.frente[i] && TOM[i][3] > .01) N_grupo(i, TOM[i][3], TOM[i]); N_tom(null);
}
// ---------- textos ----------
const BOT = { '|X': 'Y', '|Y': 'X', '|A': 'B', '|B': 'R', '|RB': 'L', '|LB': 'ZL', '|RT': 'A', '|LT': 'L', '|LD': 'Up', '|LH': 'direction', '|RH': 'ZR', '|COUNTER': '!' };
const PT = {/*TRADUCOES*/};
function aviso(m, t) { let s = BR ? PT[m.trim()] || PT[m] : ''; if (!s) { s = m; for (const k in BOT) s = s.split(k).join(BOT[k]); } msg = s; msgT = t || 4; }
const ARMA = { saw: ['Motosserra', 'Chainsaw'], pistols: ['Pistolas', 'Pistols'], shotgun: ['Caçadeira', 'Shotgun'], sledgehammer: ['Marreta', 'Sledgehammer'], machete: ['Machetes', 'Machetes'], throwingknives: ['Facas de arremesso', 'Throwing knives'], sword: ['Espada', 'Sword'], scythe: ['Foice', 'Scythe'], revolver: ['Revólver', 'Revolver'], uzi: ['Uzi', 'Uzi'] }, nomeArma = n => ARMA[n] ? ARMA[n][BR ? 0 : 1] : n;
const aviso2 = n => { msg = (BR ? 'Nova arma: ' : 'New weapon: ') + nomeArma(n) + (BR ? '  (troque na pausa)' : '  (change in the pause menu)'); msgT = 5; }, titulo = (t, d) => { cartaz = BR ? t.map(q => PT[q] || q) : t; cartazT = (d || 3) + 1; }, faixas = (v, t) => { faixaV = v ? 1 : 0; }, guardaPonto = i => { ponto = i; if (jog && faseN != 6) { armaP = jog.pesada; armaL = jog.longe; } grava(); };
let SOME = [], TOM = [], TOMF = null;   // camadas que o original faz sumir por aviso; cor atual de cada grupo do cenario e das figuras
function tomDe(id, v) { const t = N_tomDa(id, jog.x, jog.y + 90), k = salaTom ? 1 : .14; if (SOME[id + 20]) t[3] = 0; if (!v) return t; for (let i = 3; i < 7; i++) v[i] += (t[i] - v[i]) * k; return v; }
let salaTom = true; function tonsJa() { if (!jog) return; for (let i = 0; i < NF; i++) TOM[i] = tomDe(FASE.cams[i][0], TOM[i]); TOMF = tomDe(0, TOMF); salaTom = false; }
const tinta = (a, e) => { if (a.s) return; if (a.c == 'levellayer' && a.n.slice(0, 7) == 'fadeout') SOME[a.i + 20] = 1; else if (a.c == 'levellayer' && a.n.slice(0, 6) == 'fadein') SOME[a.i + 20] = 0; if (a.n == 'fadetoblack' || a.n == 'fadeout' && a.c == '') { negroV = 1; } else if (a.n == 'fadefromblack') { negroV = 0; } };
function hud() {
  if (faixa > .01) { cx.fillStyle = '#000'; N_fillRect(0, 0, 480, 30 * faixa); N_fillRect(0, 270 - 30 * faixa, 480, 30 * faixa); }
  if (hudV && jog && faixa < .5) {
    const p = Math.max(0, Math.min(1, jog.hp / jog.hp0)); vidaV += (p - vidaV) * .15; N_drawImage(img('perfil'), 20, 12, 52, 43); N_drawImage(img(faseN == 6 ? 'corina' : 'shank'), 25, 11, 38, 42); N_drawImage(img('vidaf'), 64, 15, 128, 26); if (vidaV > .005) N_drawImage(img('vida'), 79, 22, 97 * vidaV, 9);
    if (p < .3 && tempo % .5 < .25) { cx.globalAlpha = .5; cx.fillStyle = '#ff2a1a'; N_fillRect(79, 22, 97, 9); cx.globalAlpha = 1; } for (let i = 0; i < 3; i++) N_drawImage(img((jog.consumo == 'weapon_molotov' || jog.consumo == 'weapon_mine' ? jog.consumo : 'granada') + (i < jog.gran ? '' : '0')), 80 + i * 13, 7, 12, 12); N_texto('T', 'SCORE:' + pontos, 80, 41, 10, '#f3e6bf', 0, 2); if (jog.pesada == 'saw' || jog.pesada == 'machete' || jog.pesada == 'sledgehammer') N_drawImage(img(jog.pesada), 22, 56, 44, 18); else N_texto('T', nomeArma(jog.pesada), 24, 57, 9, '#d8c49a', 0, 2);
    if (combo > 1) { const g = Math.min(1, combo / 30); N_texto('T', String(combo), 456, 34, 24 + 8 * g, combo > 24 ? '#ff5a2a' : '#ffd24a', 1, 3); N_texto('T', 'HITS', 458, 60, 11, '#fff', 1, 2); }
    const b = ents.find(q => tem(q.A.g, 'bosshealthbar') && q.hp > 0 && !q.v.isdead && Math.abs(q.x - jog.x) < 2200); if (b) { N_drawImage(img('bperfil'), 406, 217, 50, 42); N_drawImage(img(b.nome == 'boss_militia' ? 'razor' : 'c_' + b.nome), 406, 212, 48, 48); N_drawImage(img('bvidaf'), 240, 227, 168, 28); N_drawImage(img('bvida'), 249, 234, 150 * Math.max(0, b.hp / b.hp0), 11); } }
  if (msgT > 0) { cx.globalAlpha = Math.min(1, msgT * 2); N_drawImage(img('barra'), 40, 199, 400, 24); N_texto('T', msg, 240, 204, 12, '#fff', .5, 2); cx.globalAlpha = 1; }
  if (cartazT > 0 && cartaz) { cx.globalAlpha = Math.min(1, cartazT); N_texto('T', cartaz[1], 240, 50, 21, '#d8321c', .5, 4); N_texto('T', cartaz[2], 240, 76, 12, '#fff', .5, 3); cx.globalAlpha = 1; }
  if (negro > .01) { cx.globalAlpha = negro; cx.fillStyle = '#000'; N_fillRect(0, 0, 480, 270); cx.globalAlpha = 1; }
}
// ---------- quadro ----------
const DIFN = ['Fácil', 'Normal', 'Difícil'], DIFE = ['Easy', 'Normal', 'Hard']; let carregou = false;
const NOMES = ['The Dark Road Home', 'Through the Fire', 'Dirty Docks', 'Lost in Ruins', 'Rumble in the Jungle', 'Human Cargo', 'The Last Resort', 'Deconstruction'];
const INTRO = ['01_int_001', 'slums_intro', '03_int_000', '04_int_000', '05_int_000', '06_int_000', '07_int_000', '08_int_001'];
let faseN = 1, aberta = 1, naTela = 0, escolha = 1;   // fase em jogo, ultima fase aberta, cenario carregado
function soltaTela() { for (const k in TFX) delete TFX[k]; for (const k in PARES) delete PARES[k]; for (const k in SEMP) delete SEMP[k]; fxs = []; manchas = []; }
function abreJogo(i) {
  calaSons(true); if (naTela != faseN) { soltaFase(); NF = 0; naTela = 0; N_solta(); est2 = 'carrega'; cargaT = 0; cargaI = i; return; }
  manchas = []; cartazT = msgT = 0; est2 = 'jogo'; SOME = []; for (let g = 0; g < 40; g++) SOME.push(0); salaTom = true; comeca(i); vidaV = 1; negro = 1; negroV = 0; faixa = faixaV = 0; N_vista(camX - 640 / camZ, camY - 360 / camZ, camZ, 0); for (let g = 0; g < NF; g++) N_grupo(g, 1, null);
  if (i == 0) { guardaPonto(0); if (!viuInicio) { viuInicio = true; filme(INTRO[faseN - 1]); } }
}
let cargaT = 0, cargaI = 0;
function telaCarga() {   // um quadro para largar a fase antiga, outro para mostrar a imagem, e so depois le a nova
  cx.fillStyle = '#000'; N_fillRect(0, 0, 480, 270); N_drawImage(img('fase' + faseN), 112, 40, 256, 144); N_texto('T', faseN + ' - ' + NOMES[faseN - 1], 240, 194, 17, '#fff', .5, 3); N_texto('T', BR ? 'A carregar...' : 'Loading...', 240, 226, 11, '#9aa4a8', .5, 2);
  if (++cargaT < 4) return; abreFase(faseN); NF = FASE.frente.length; N_tons(FASE.salas); TOM = []; TOMF = null; N_cenario(String(faseN)); N_espera(); naTela = faseN; abreJogo(cargaI);
}
function novaFase(n) { faseN = n; viuInicio = false; maxCombo = 0; abreJogo(0); }
// ---------- menu de testes: CIMA CIMA BAIXO BAIXO ESQUERDA DIREITA ESQUERDA DIREITA no titulo ou na pausa; a partir dai nada e gravado ate voltar ao titulo ----------
const ULT = [9, 9, 12, 14, 15, 10, 17, 13], CONS = ['weapon_grenade', 'weapon_molotov', 'weapon_mine'], CONSP = ['Granadas', 'Molotovs', 'Minas'], CONSE = ['Grenades', 'Molotovs', 'Mines'];
let modoT = false, granInf = false, seqT = 65535, tVolta = 'titulo', tI = 0, tF = 1, tP = 0, tA = 0, tL = 0, tC = 0, tD = 1, antA = null, ant6 = null, antN = 0, antAb = 1, antD = 1, antPt = 0, antP = '', antL = '', antC = '';
const pesT = () => tF == 6 ? ['sword', 'scythe'] : ['machete', 'saw', 'sledgehammer'], lonT = () => tF == 6 ? ['revolver', 'uzi'] : ['throwingknives', 'pistols', 'shotgun'];
function codigoT(n) {
  for (const k of [4096, 8192, 16384, 32768]) if (n & k) seqT = (seqT * 4 + (k == 4096 ? 0 : k == 8192 ? 1 : k == 16384 ? 2 : 3)) % 65536; if (seqT != 1467) return false;
  seqT = 65535; tVolta = est2; tI = 0; tF = faseN; tP = ponto; tD = dific; tA = Math.max(0, pesT().indexOf(tVolta == 'pausa' ? jog.pesada : tF == 6 ? arma6[0] : armaP)); tL = Math.max(0, lonT().indexOf(tVolta == 'pausa' ? jog.longe : tF == 6 ? arma6[1] : armaL)); tC = Math.max(0, CONS.indexOf(tVolta == 'pausa' ? jog.consumo : armaC)); est2 = 'teste'; toca('shank/hud/confirm', false, 1); return true;
}
function entraT() {   // guarda o que a campanha tinha, para o repor no fim
  if (modoT) return; if (tVolta == 'pausa') { guardaArmas(); grava(); } antN = faseN; antAb = aberta; antD = dific; antPt = ponto; antP = armaP; antL = armaL; antC = armaC; ant6 = arma6; antA = ganhas; ganhas = novasArmas(); for (const k in antA) ganhas[k] = antA[k]; modoT = true;
}
function saiT() { vidaInf = granInf = false; if (!modoT) return; modoT = false; faseN = antN; aberta = antAb; dific = antD; ponto = antPt; armaP = antP; armaL = antL; armaC = antC; arma6 = ant6; ganhas = antA; }
function armasT() { for (const k of ['saw', 'sledgehammer', 'pistols', 'shotgun']) ganhas[k] = 1; if (tVolta == 'pausa' && (faseN == 6) == (tF == 6)) { jog.pesada = pesT()[tA]; jog.longe = lonT()[tL]; if (jog.consumo != CONS[tC]) { jog.consumo = CONS[tC]; jog.gran = 3; } } }
const giraT = (v, d, n) => (v + d + n) % n;
function telaTeste(n) {
  fundo(.85); cx.globalAlpha = .75; cx.fillStyle = '#000'; N_fillRect(40, 6, 400, 258); cx.globalAlpha = 1; N_texto('T', BR ? 'MENU DE TESTES' : 'TEST MENU', 240, 12, 18, '#d8231c', .5, 3); N_texto('T', BR ? 'Nada é gravado: a campanha salva fica como está' : 'Nothing is saved: your campaign stays as it is', 240, 34, 9, '#9aa4a8', .5, 2);
  const sim = BR ? 'Ligada' : 'On', nao = BR ? 'Desligada' : 'Off', N = BR ? ['Vida infinita', 'Granadas infinitas', 'Fase', 'Ponto', 'Arma pesada', 'Arma de longe', 'Granada', 'Dificuldade', 'Jogar esta fase', 'Voltar'] : ['Infinite health', 'Infinite grenades', 'Level', 'Checkpoint', 'Heavy weapon', 'Ranged weapon', 'Grenade', 'Difficulty', 'Play this level', 'Back'];
  const V = [vidaInf ? sim : nao, granInf ? sim : nao, tF + ' - ' + NOMES[tF - 1], (tP + 1) + (BR ? ' de ' : ' of ') + (ULT[tF - 1] + 1), nomeArma(pesT()[tA]), nomeArma(lonT()[tL]), (BR ? CONSP : CONSE)[tC], (BR ? DIFN : DIFE)[tD], '', ''];
  for (let i = 0; i < 10; i++) { const y = 52 + i * 21, c = i == tI ? '#ffcf5a' : '#c8d0d3'; if (i == tI) { cx.globalAlpha = .16; cx.fillStyle = '#fff'; N_fillRect(48, y - 4, 384, 20); cx.globalAlpha = 1; } if (i > 7) N_texto('T', N[i], 240, y, 13, c, .5, 2); else { N_texto('T', N[i], 58, y, 12, c, 0, 2); N_texto('T', '<', 214, y, 12, c, .5, 2); N_texto('T', '>', 422, y, 12, c, .5, 2); N_texto('T', V[i], 318, y, 12, c, .5, 2); } }
  if (n & 8192) { tI = (tI + 1) % 10; toca('shank/hud/menumove', false, 1); } if (n & 4096) { tI = (tI + 9) % 10; toca('shank/hud/menumove', false, 1); }
  if (n & 2 || n & 1 && tI == 9) { est2 = tVolta; menuI = 0; seqT = 65535; return; }
  const d = n & 16384 ? -1 : n & (32768 | 1) ? 1 : 0; if (!d || tI == 9) return;
  if (tI == 8) { if (n & 1) { toca('shank/hud/confirm', false, 1); jogaT(); } return; } toca('shank/hud/menumove', false, 1);
  if (tI == 0) vidaInf = !vidaInf; else if (tI == 1) granInf = !granInf; else if (tI == 2) { const c = tF == 6; tF = giraT(tF - 1, d, 8) + 1; tP = 0; if (c != (tF == 6)) tA = tL = 0; } else if (tI == 3) tP = giraT(tP, d, ULT[tF - 1] + 1); else if (tI == 4) tA = giraT(tA, d, pesT().length); else if (tI == 5) tL = giraT(tL, d, lonT().length); else if (tI == 6) tC = giraT(tC, d, 3); else tD = giraT(tD, d, 3);
  if (tVolta == 'pausa' && tI != 2 && tI != 3 && tI != 7) { entraT(); if (tI > 3) armasT(); }
}
function jogaT() { entraT(); armasT(); faseN = tF; dific = tD; armaC = CONS[tC]; if (tF == 6) arma6 = [pesT()[tA], lonT()[tL]]; else { armaP = pesT()[tA]; armaL = lonT()[tL]; } viuInicio = tP > 0; maxCombo = 0; abreJogo(tP); }
// gravado: fase, ponto, dificuldade, ultima fase aberta, armas ganhas, pesada, de longe
function grava() { if (modoT) return; let a = ''; for (const k of ['saw', 'pistols', 'shotgun', 'sledgehammer']) a += ganhas[k] ? '1' : '0'; guardado = [faseN, ponto, dific, aberta, a, armaP, armaL].join(','); N_guarda('shank2', guardado); }
function leGravado() {
  const v = (N_guardado('shank2') || '').split(','); if (v.length < 7) { guardado = ''; return; } guardado = v.join(','); faseN = Number(v[0]) || 1; ponto = Number(v[1]) || 0; dific = Number(v[2]) || 0; aberta = Number(v[3]) || 1; const L = ['saw', 'pistols', 'shotgun', 'sledgehammer']; for (let i = 0; i < 4; i++) if (v[4][i] == '1') ganhas[L[i]] = 1; armaP = v[5]; armaL = v[6];
}
// ---------- opcoes: no titulo e na pausa ----------
const VERSAO = '2.7', CONSOLE = 'Nintendo 3DS';
const CMD = [['Direcional', 'D-pad', 'mover, subir, deslizar', 'move, climb, slide'], ['B', 'B', 'pular', 'jump'], ['Y', 'Y', 'faca (cima: lança ao ar)', 'knife (up: launcher)'], ['X', 'X', 'arma pesada ou apanhada', 'heavy or picked up weapon'], ['R', 'R', 'arma de longe', 'ranged weapon'], ['A', 'A', 'agarrar, contra-atacar', 'grapple, counter'], ['L', 'L', 'apanhar, usar, dar o bote', 'pick up, use, pounce'], ['ZR', 'ZR', 'esquivar', 'dodge'], ['ZL', 'ZL', 'granada', 'grenade'], ['START', 'START', 'pausa, passar filme', 'pause, skip movie']];
let opV = 'titulo', opI = 0, opM = 10, opE = 10;
function poeVol() { VOLM = .075 * opM; VOLE = .1 * opE; }
function leOpcoes() { const v = (N_guardado('shank2op') || '').split(','); if (v.length < 3) return; opM = Math.max(0, Math.min(10, Number(v[0]) || 0)); opE = Math.max(0, Math.min(10, Number(v[1]) || 0)); if (!guardado) dific = Math.max(0, Math.min(2, Number(v[2]) || 0)); poeVol(); }
function gravaOpcoes() {
  if (!modoT && guardado) { const v = guardado.split(','); v[2] = String(dific); guardado = v.join(','); N_guarda('shank2', guardado); } N_guarda('shank2op', [opM, opE, modoT ? antD : dific].join(',')); N_guarda('shankIdioma', BR ? 'pt' : 'en');
}
function abreOpcoes() { opV = est2; opI = 0; est2 = 'opcoes'; }
function painel(t) { fundo(.85); cx.globalAlpha = .75; cx.fillStyle = '#000'; N_fillRect(40, 6, 400, 258); cx.globalAlpha = 1; N_texto('T', t, 240, 14, 20, '#d8231c', .5, 3); }
function telaOpcoes(n) {
  painel(BR ? 'OPÇÕES' : 'OPTIONS'); const N = BR ? ['Idioma', 'Dificuldade', 'Música', 'Efeitos', 'Comandos', 'Créditos', 'Voltar'] : ['Language', 'Difficulty', 'Music', 'Effects', 'Controls', 'Credits', 'Back'], V = [BR ? 'Português' : 'English', (BR ? DIFN : DIFE)[dific], String(opM), String(opE)];
  for (let i = 0; i < 7; i++) { const y = 56 + i * 26, c = i == opI ? '#ffcf5a' : '#c8d0d3'; if (i == opI) { cx.globalAlpha = .16; cx.fillStyle = '#fff'; N_fillRect(48, y - 5, 384, 24); cx.globalAlpha = 1; } if (i > 3) N_texto('T', N[i], 240, y, 14, c, .5, 2); else { N_texto('T', N[i], 62, y, 14, c, 0, 2); N_texto('T', '<', 234, y, 14, c, .5, 2); N_texto('T', '>', 418, y, 14, c, .5, 2); N_texto('T', V[i], 326, y, 14, c, .5, 2); } }
  N_texto('T', BR ? 'A: escolher    B: voltar' : 'A: select    B: back', 240, 244, 10, '#9aa4a8', .5, 2);
  if (n & 8192) { opI = (opI + 1) % 7; toca('shank/hud/menumove', false, 1); } if (n & 4096) { opI = (opI + 6) % 7; toca('shank/hud/menumove', false, 1); }
  if (n & 514 || n & 1 && opI == 6) { toca('shank/hud/confirm', false, 1); est2 = opV; seqT = 65535; return; }
  if (opI > 3) { if (n & 1) { toca('shank/hud/confirm', false, 1); est2 = opI == 4 ? 'comandos' : 'creditos'; } return; }
  const d = n & 16384 ? -1 : n & (32768 | 1) ? 1 : 0; if (!d) return;
  if (opI == 0) BR = !BR; else if (opI == 1) dific = giraT(dific, d, 3); else if (opI == 2) opM = n & 1 ? giraT(opM, 1, 11) : Math.max(0, Math.min(10, opM + d)); else opE = n & 1 ? giraT(opE, 1, 11) : Math.max(0, Math.min(10, opE + d));
  poeVol(); gravaOpcoes(); toca('shank/hud/menumove', false, 1);
}
function telaComandos(n) {
  painel(BR ? 'COMANDOS' : 'CONTROLS'); for (let i = 0; i < CMD.length; i++) { const y = 46 + i * 19; N_texto('T', CMD[i][BR ? 0 : 1], 62, y, 12, '#ffcf5a', 0, 2); N_texto('T', CMD[i][BR ? 2 : 3], 200, y, 12, '#e6eaec', 0, 2); }
  N_texto('T', BR ? 'B: sair' : 'B: close', 240, 244, 10, '#9aa4a8', .5, 2); if (n & 515) { toca('shank/hud/confirm', false, 1); est2 = 'opcoes'; }
}
function telaCreditos(n) {
  painel(BR ? 'CRÉDITOS' : 'CREDITS'); N_texto('T', 'Shank 2', 240, 54, 24, '#fff', .5, 3); N_texto('T', (BR ? 'Versão ' : 'Version ') + VERSAO + ' - ' + CONSOLE, 240, 84, 11, '#9aa4a8', .5, 2);
  N_texto('T', BR ? 'Adaptação para portáteis' : 'Handheld port by', 240, 116, 12, '#c8d0d3', .5, 2); N_texto('T', 'Nameless99_Afro, Malolo', 240, 134, 18, '#ffcf5a', .5, 3);
  N_texto('T', BR ? 'Jogo original' : 'Original game', 240, 174, 12, '#c8d0d3', .5, 2); N_texto('T', 'Klei Entertainment', 240, 192, 16, '#fff', .5, 3); N_texto('T', BR ? 'A: filme dos créditos    B: fechar' : 'A: credits movie    B: go back', 240, 244, 10, '#9aa4a8', .5, 2);
  if (n & 2) { toca('shank/hud/confirm', false, 1); est2 = 'opcoes'; } else if (n & 513) filme('creditos');
}
function lista(O, y, n) { for (let i = 0; i < O.length; i++) { if (i == menuI) { cx.globalAlpha = .8; N_drawImage(img('barra'), 140, y + i * 22 - 4, 200, 24); cx.globalAlpha = 1; } N_texto('T', O[i], 240, y + i * 22, 14, i == menuI ? '#ffcf5a' : '#9aa4a8', .5, 2); } if (n & 8192) { menuI = (menuI + 1) % O.length; toca('shank/hud/menumove', false, 1); } if (n & 4096) { menuI = (menuI + O.length - 1) % O.length; toca('shank/hud/menumove', false, 1); } }
function fundo(op) { N_drawImage(img('titulo'), 0, 0, 480, 270); cx.globalAlpha = op; cx.fillStyle = '#000'; N_fillRect(0, 82, 480, 188); cx.globalAlpha = 1; }
function telaTitulo(b) {
  const n = b & ~antB; fundo(.55); N_drawImage(img('retrato'), 330, 60, 187, 210); N_drawImage(img('logo'), 120, 22, 240, 84);
  if (guardado === null) { leGravado(); BR = N_guardado('shankIdioma') != 'en'; leOpcoes(); } const g = guardado, O = []; if (g) O.push((BR ? 'Continuar: ' : 'Continue: ') + faseN + ' - ' + NOMES[faseN - 1]); O.push(BR ? 'Novo jogo' : 'New game'); if (g) O.push(BR ? 'Escolher fase' : 'Level select'); O.push(BR ? 'Opções' : 'Options'); if (menuI >= O.length) menuI = 0; lista(O, 130, n);
  N_texto('T', 'Nameless99_Afro, Malolo', 240, 252, 8, '#77858c', .5, 0); if (!(n & 513)) return; toca('shank/hud/confirm', false, 1); const k = g ? menuI : menuI == 0 ? 1 : 3;
  saiT(); if (k == 0) { viuInicio = true; abreJogo(ponto); } else if (k == 1) { ganhas = novasArmas(); armaP = 'machete'; armaL = 'throwingknives'; armaC = 'weapon_grenade'; aberta = 1; novaFase(1); } else if (k == 2) { est2 = 'fases'; escolha = faseN; } else abreOpcoes();
}
function telaFases(n) {   // escolha de fase: so as que ja foram abertas
  fundo(.7); if (n & (32768 | 8192)) { escolha = escolha % 8 + 1; toca('shank/hud/menumove', false, 1); } if (n & (16384 | 4096)) { escolha = (escolha + 6) % 8 + 1; toca('shank/hud/menumove', false, 1); }
  const ok = escolha <= aberta; N_texto('T', BR ? 'ESCOLHER FASE' : 'LEVEL SELECT', 240, 14, 20, '#d8231c', .5, 3); if (ok) N_drawImage(img('fase' + escolha), 112, 44, 256, 144); else { cx.fillStyle = '#0a0d10'; N_fillRect(112, 44, 256, 144); N_texto('T', '?', 240, 90, 40, '#4a555a', .5, 3); }
  N_texto('T', escolha + ' - ' + (ok ? NOMES[escolha - 1] : BR ? 'Ainda fechada' : 'Locked'), 240, 196, 16, ok ? '#fff' : '#77858c', .5, 3); N_texto('T', BR ? '< direcional >    A: jogar    B: voltar' : '< d-pad >    A: play    B: back', 240, 232, 11, '#9aa4a8', .5, 2);
  if (n & 2) { est2 = 'titulo'; return; } if (n & 513 && ok) { toca('shank/hud/confirm', false, 1); novaFase(escolha); }
}
function telaPausa(n) { cx.globalAlpha = .55; cx.fillStyle = '#000'; N_fillRect(0, 0, 480, 270); cx.globalAlpha = 1; N_drawImage(img('pausa'), 0, 0, 480, 270); N_texto('T', BR ? 'PAUSA' : 'PAUSED', 240, 76, 28, '#d8231c', .5, 3); const P = minhas(PESADAS, faseN == 6), Q = minhas(LONGE, faseN == 6);
  lista(BR ? ['Continuar', 'Arma pesada: ' + nomeArma(jog.pesada), 'De longe: ' + nomeArma(jog.longe), 'Voltar ao último ponto', 'Opções', 'Sair para o título'] : ['Resume', 'Heavy weapon: ' + nomeArma(jog.pesada), 'Ranged: ' + nomeArma(jog.longe), 'Restart from checkpoint', 'Options', 'Quit to title'], 112, n);
  if (!(n & 1)) return; toca('shank/hud/confirm', false, 1); if (menuI == 0) { est2 = 'jogo'; pausaSons(false); } else if (menuI == 1) jog.pesada = roda(P, jog.pesada); else if (menuI == 2) jog.longe = roda(Q, jog.longe); else if (menuI == 3) { guardaArmas(); abreJogo(ponto); } else if (menuI == 4) abreOpcoes(); else { guardaArmas(); grava(); calaSons(true); saiT(); est2 = 'titulo'; menuI = 0; }
}
const roda = (L, a) => L[(L.indexOf(a) + 1) % L.length], minhas = (L, c) => L.filter(n => ganhas[n] && c == tem(['sword', 'scythe', 'revolver', 'uzi'], n));
function guardaArmas() { if (faseN == 6) arma6 = [jog.pesada, jog.longe]; else { armaP = jog.pesada; armaL = jog.longe; } }
function telaFim(n) {
  fimT += DT; N_drawImage(img('titulo'), 0, 0, 480, 270); cx.globalAlpha = .6; cx.fillStyle = '#000'; N_fillRect(0, 0, 480, 270); cx.globalAlpha = 1; N_drawImage(img('fase' + faseN), 262, 76, 200, 112); N_texto('T', BR ? 'FASE CONCLUÍDA' : 'LEVEL COMPLETE', 24, 40, 24, '#d8231c', 0, 4); N_texto('T', faseN + ' - ' + NOMES[faseN - 1], 24, 74, 13, '#d8c49a', 0, 2);
  N_texto('T', (BR ? 'Maior sequência: ' : 'Best combo: ') + maxCombo, 24, 110, 13, '#fff', 0, 2); const s = Math.floor(tempo), m = Math.floor(s / 60); N_texto('T', (BR ? 'Tempo: ' : 'Time: ') + m + ':' + (s % 60 < 10 ? '0' : '') + s % 60, 24, 132, 13, '#fff', 0, 2);
  if (fimT < 1.5) return; N_texto('T', BR ? 'A: continuar' : 'A: continue', 24, 190, 13, '#ffcf5a', 0, 2); if (!(n & 513)) return; if (faseN < 8) novaFase(faseN + 1); else { const m = modoT; est2 = 'titulo'; menuI = 0; if (m) saiT(); else { faseN = 1; ponto = 0; } filme('creditos'); }
}
function quadroConsole() {
  nQua++; const b = leComandos(), n = b & ~antB; if (est2 == 'titulo') { telaTitulo(b); if (est2 == 'titulo') codigoT(n); antB = b; return; } antB = b; if (est2 == 'teste') return telaTeste(n); if (est2 == 'opcoes') return telaOpcoes(n); if (est2 == 'comandos') return telaComandos(n); if (est2 == 'creditos') return telaCreditos(n); if (est2 == 'filme') return passaFilme(n); if (est2 == 'fim') return telaFim(n); if (est2 == 'fases') return telaFases(n); if (est2 == 'carrega') return telaCarga();
  if (n & 512) { if (est2 == 'pausa') { est2 = 'jogo'; pausaSons(false); } else { est2 = 'pausa'; menuI = 0; pausaSons(true); } } if (est2 == 'pausa') { if (codigoT(n)) return; cena(); hud(); telaPausa(n); if (modoT) N_texto('T', BR ? 'Modo de teste: nada é gravado' : 'Test mode: nothing is saved', 240, 244, 10, '#ffcf5a', .5, 2); return; }
  if (modoT && jog && jog.hp > 0) { if (vidaInf && jog.chao) jog.hp = jog.hp0; if (granInf) jog.gran = 3; }
  passaTudo(); passaSom(); if (combo > maxCombo) maxCombo = combo; if (est2 == 'filme') { cx.fillStyle = '#000'; N_fillRect(0, 0, 480, 270); return; } faixa += (faixaV - faixa) * .12; negro += (negroV > negro ? .04 : negroV < negro ? -.04 : 0); negro = Math.max(0, Math.min(1, negro)); if (msgT > 0) msgT -= DT; if (cartazT > 0) cartazT -= DT;
  if (morteT && tempo - morteT > 1.6) negroV = 1; if (morteT && tempo - morteT > 3) { abreJogo(ponto); }
  N_crono(0, 1); cena(); N_crono(0, 0); hud(); if (morteT && negro > .5) { cx.globalAlpha = (negro - .5) * 2; N_drawImage(img('morte'), 170, 50, 140, 116); cx.globalAlpha = 1; }
}
function testa(s) { const a = s.split(' '); if (a[0] == 'ponto') { viuInicio = true; if (a[2]) faseN = Number(a[2]); abreJogo(Number(a[1])); } else if (a[0] == 'deus') deus = true; else if (a[0] == 'fim') acabou(); else if (a[0] == 'filme') filme(a[1]); else if (a[0] == 'hp') jog.hp = Number(a[1]); else if (a[0] == 'cria') cria(a[1], jog.x + Number(a[2]), jog.y + 5, 1); else if (a[0] == 'poe') { jog.x = Number(a[1]); jog.y = Number(a[2]); jog.chao = null; salta = true; } return undefined; }
const estado = () => jog ? jog.es.n + ' x ' + Math.round(jog.x) + ' y ' + Math.round(jog.y) + ' ents ' + ents.length : '-';
N_inicio(quadroConsole); N_teste(testa);
