/* CODE QUEST ENGINE · ui.js  — router, pixel scenes, watch / fill / code phases, drills, progress.
   Content comes from course packs calling QUEST.world({...}); see references/schema.md. */
(function () {
'use strict';
const esc = QL.escH, W = [], KEY = 'codequest-v1';
const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => [...(r || document).querySelectorAll(s)];
let store = { done: {}, draft: {}, gap: {}, fails: {} };
try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.done) store = Object.assign(store, s); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
const XP = { watch: 10, fill: 20, code: 40, sys: 5, drill: 5 };
const xp = () => Object.keys(store.done).reduce((n, k) => n + (XP[k.split(':')[1]] || 0), 0);
const isDone = (id, ph) => !!store.done[id + ':' + ph];
const mark = (id, ph) => { if (!store.done[id + ':' + ph]) { store.done[id + ':' + ph] = 1; save(); hud(); } };

/* ───────── pixel scenes (SVG, 320 logical px wide) ───────── */
const col = c => `var(--${c || 'a'})`;
const R = (x, y, w, h, c, on, o) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:color-mix(in srgb,${col(c)} ${on ? 70 : 10}%,transparent);stroke:${col(c)}" stroke-width="2"${o ? ` opacity="${o}"` : ''}/>`;
const T = (x, y, s, c, z, anchor, bold) => `<text x="${x}" y="${y}" font-size="${z || 10}" text-anchor="${anchor || 'middle'}" style="fill:${c ? col(c) : 'var(--ink)'}"${bold ? ' font-weight="700"' : ''}>${esc(String(s))}</text>`;
const arrow = (x1, y, x2, c) => { const d = x2 > x1 ? 1 : -1; return `<path d="M${x1} ${y}H${x2 - 6 * d}" style="stroke:${col(c)}" stroke-width="3" fill="none"/><path d="M${x2 - 8 * d} ${y - 6}h${4 * d}v4h${4 * d}v4h${-4 * d}v4h${-4 * d}z" style="fill:${col(c)}"/>`; };
const SC = {
  procs(s) { const n = s.n, bw = (320 - 8 * (n + 1)) / n; let o = '';
    for (let i = 0; i < n; i++) { const x = 8 + i * (bw + 8), bad = (s.bad || []).includes(i), hi = (s.hi || []).includes(i), c = bad ? 'e' : hi ? 'c' : i === 0 ? 'a' : 'b', [l1, l2] = (s.lab[i] || '').split('|');
      o += `<g${(s.dim || []).includes(i) ? ' opacity=".35"' : ''}>` + R(x, 8, bw, 50, c, hi || bad) + T(x + bw / 2, 28, l1, null, 10, null, 1) + T(x + bw / 2, 46, l2 || '', null, n > 2 ? 9 : 10) + '</g>'; }
    let hgt = 66; if (s.msg) { const cx = i => 8 + i * (bw + 8) + bw / 2; o += arrow(cx(s.msg[0]), 74, cx(s.msg[1]), 'c') + T((cx(s.msg[0]) + cx(s.msg[1])) / 2, 92, s.msg[2], 'c', 10); hgt = 98; } return [o, hgt]; },
  ring(s) { const n = s.n, cx = 160, cy = 74, r = 38; let o = ''; const P = i => [cx + r * Math.sin(2 * Math.PI * i / n) * 2.4, cy - r * Math.cos(2 * Math.PI * i / n)];
    for (let i = 0; i < n; i++) { const [x1, y1] = P(i), [x2, y2] = P((i + 1) % n); o += `<path d="M${x1} ${y1}L${x2} ${y2}" style="stroke:var(--line)" stroke-width="3" stroke-dasharray="6 4"/>`; }
    for (let i = 0; i < n; i++) { const [x, y] = P(i), on = i === s.at; o += R(x - 30, y - 15, 60, 30, on ? 'c' : i === 0 ? 'a' : 'b', on) + T(x, y + 4, 'rank ' + i, null, 10, null, 1); if (on && s.val !== undefined) o += `<rect x="${x - 13}" y="${y - 36}" width="26" height="18" style="fill:var(--c)"/>` + `<text x="${x}" y="${y - 23}" font-size="11" text-anchor="middle" font-weight="700" style="fill:var(--black)">${s.val}</text>`; }
    return [o, 134]; },
  cells(s) { let o = '', y = 4; for (const r of s.rows) { const n = r.v.length, cuts = r.cut || [], cw = Math.min(34, Math.floor((304 - cuts.length * 6) / n)); let x = 8; o += T(8, y + 10, r.l, 'muted', 9, 'start');
      r.v.forEach((v, i) => { if (cuts.includes(i)) x += 6; const hi = (r.hi || []).includes(i), dim = (r.dim || []).includes(i); o += R(x, y + 15, cw - 2, 20, hi ? 'c' : r.c, hi, dim ? .3 : 0) + `<g${dim ? ' opacity=".4"' : ''}>` + T(x + (cw - 2) / 2, y + 29, v, null, cw < 22 ? 8 : 10) + '</g>'; x += cw; }); y += 42; } return [o, y + 2]; },
  mat(s) { const k = s.m.length, n = s.m[0].n, cs = Math.min(24, Math.floor((304 - (k - 1) * 14) / (k * n))), tot = k * n * cs + (k - 1) * 14; let x0 = (320 - tot) / 2, o = '';
    for (const m of s.m) { o += T(x0 + n * cs / 2, 12, m.l, m.c, 9, null, 1); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const cell = m.cell && m.cell[0] === i && m.cell[1] === j, on = cell || (m.hr || []).includes(i) || (m.hc || []).includes(j); o += R(x0 + j * cs, 18 + i * cs, cs - 2, cs - 2, cell ? 'c' : m.c, on); if (m.idx) o += T(x0 + j * cs + (cs - 2) / 2, 18 + i * cs + cs / 2 + 2, j + n * i, null, 8); } x0 += n * cs + 14; }
    return [o, 22 + n * cs]; },
  hd(s) { let o = R(6, 6, 144, 78, 'a') + T(78, 22, 'HOST · CPU', 'a', 9, null, 1) + R(170, 6, 144, 78, 'b') + T(242, 22, 'DEVICE · GPU', 'b', 9, null, 1);
    const items = (arr, x0, c, on) => arr.forEach((t, i) => { const w = (128 - (arr.length - 1) * 4) / arr.length, x = x0 + i * (w + 4), lit = !on || on.includes(i); o += R(x, 34, w, 34, lit && on ? 'c' : c, lit && !!on, t === '-' || t === '?' ? .45 : 0) + T(x + w / 2, 55, t, null, arr.length > 3 ? 8 : 10); });
    items(s.host, 14, 'a', null); items(s.dev, 178, 'b', s.on || null);
    if (s.arrow === 'h2d' || s.arrow === 'run') o += arrow(146, 51, 176, 'c'); if (s.arrow === 'd2h') o += arrow(176, 51, 146, 'c');
    if (s.arrow) o += T(160, 100, s.arrow === 'run' ? 'launch <<< >>>' : s.arrow === 'h2d' ? 'cudaMemcpy HostToDevice' : 'cudaMemcpy DeviceToHost', 'c', 9);
    return [o, s.arrow ? 106 : 90]; },
  circ(s) { const q = s.q, next = new Array(q).fill(0), Y = i => 22 + i * 32, X = c => 46 + c * 23; let o = '', maxc = 0;
    const g = []; for (const op of s.ops) { let qs = op.slice(1); if (op[0] === '|') { const c = Math.max(...next); g.push({ op, c }); next.fill(c + 1); continue; } const lo = Math.min(...qs), hi = Math.max(...qs); let c = 0; for (let i = lo; i <= hi; i++) c = Math.max(c, next[i]); for (let i = lo; i <= hi; i++) next[i] = c + 1; g.push({ op, c }); maxc = Math.max(maxc, c); }
    const wdt = Math.max(320, X(Math.max(maxc, ...next)) + 16);
    for (let i = 0; i < q; i++) o += T(6, Y(i) + 4, 'q' + i, 'a', 10, 'start', 1) + `<path d="M30 ${Y(i)}H${wdt - 6}" style="stroke:var(--line)" stroke-width="2"/>`;
    for (const { op, c } of g) { const x = X(c), nm = op[0];
      if (nm === '|') { o += `<path d="M${x - 2} 8V${Y(q - 1) + 14}" style="stroke:var(--muted)" stroke-width="2" stroke-dasharray="3 3"/>`; continue; }
      if (nm === 'cx' || nm === 'cz' || nm === 'ccx' || nm === 'mcx') { const t = op[op.length - 1], cs = op.slice(1, -1), all = op.slice(1); o += `<path d="M${x} ${Y(Math.min(...all))}V${Y(Math.max(...all))}" style="stroke:var(--d)" stroke-width="2"/>`; cs.forEach(k => { o += `<rect x="${x - 4}" y="${Y(k) - 4}" width="8" height="8" style="fill:var(--d)"/>`; }); if (nm === 'cz') o += `<rect x="${x - 4}" y="${Y(t) - 4}" width="8" height="8" style="fill:var(--d)"/>`; else o += `<rect x="${x - 8}" y="${Y(t) - 8}" width="16" height="16" style="fill:var(--code);stroke:var(--d)" stroke-width="2"/>` + T(x, Y(t) + 4, '+', 'd', 12, null, 1); continue; }
      const c2 = nm === 'M' ? 'muted' : nm === 'H' ? 'b' : nm === 'X' ? 'e' : nm === 'Z' ? 'f' : 'o'; o += `<rect x="${x - 9}" y="${Y(op[1]) - 9}" width="18" height="18" style="fill:var(--code);stroke:${col(c2)}" stroke-width="2"/>` + T(x, Y(op[1]) + 4, nm, c2, 10, null, 1); }
    return [o, Y(q - 1) + 22, wdt]; },
  bars(s) { const n = s.v.length, neg = s.v.some(v => v < 0), base = neg ? 62 : 96, sc = neg ? 44 : 78, bw = Math.min(56, 280 / n - 10); let o = `<path d="M10 ${base}H310" style="stroke:var(--line)" stroke-width="2"/>`;
    s.v.forEach((v, i) => { const x = 20 + i * (280 / n) + (280 / n - bw) / 2 - 10, hgt = Math.abs(v) * sc, c = v < 0 ? 'e' : i === s.hi ? 'c' : 'a'; if (hgt) o += R(x, v < 0 ? base : base - hgt, bw, hgt, c, 1); o += T(x + bw / 2, v < 0 ? base + hgt + 12 : base - hgt - 5, v, c, 10, null, 1) + T(x + bw / 2, neg ? 122 : 112, s.lab[i], null, 10); }); return [o, neg ? 128 : 118]; },
  trace(s) { const cols = s.head.length, wd = s.head.map((h, j) => Math.max(String(h).length, ...s.rows.map(r => String(r[j] || '').length)) + 2), sum = wd.reduce((a, b) => a + b, 0), xs = []; let x = 8; wd.forEach(w => { xs.push(x); x += 304 * w / sum; });
    let o = ''; s.head.forEach((h, j) => { o += T(xs[j] + 4, 14, h, 'muted', 9, 'start', 1); }); o += `<path d="M8 20H312" style="stroke:var(--line)" stroke-width="2"/>`;
    s.rows.forEach((r, i) => { const y = 24 + i * 20; if (i === s.win) o += R(8, y, 304, 18, 'b', 1); else if (i === s.hi) o += R(8, y, 304, 18, 'c', 0); r.forEach((v, j) => { o += T(xs[j] + 4, y + 13, v, null, Math.max(6.5, Math.min(10, 304 / (sum * 0.62))), 'start', i === s.win); }); });
    return [o, 28 + s.rows.length * 20]; },
};
function scene(s) { if (!s || !SC[s.k]) return ''; let [o, hgt, wdt] = SC[s.k](s); if (s.note) { o += T((wdt || 320) / 2, hgt + 12, s.note, 'muted', 9.5); hgt += 18; } return `<svg viewBox="0 0 ${wdt || 320} ${hgt}" role="img" aria-label="${esc(s.note || s.k + ' diagram')}"><style>.x{}</style>${o.replace(/var\(--muted\)/g, 'var(--muted)')}</svg>`; }

/* 8x8 pixel-art sprites drawn from bitmaps */
const SPR = { star: ['...11...', '...11...', '11111111', '.111111.', '..1111..', '.111111.', '.11..11.', '11....11'], gem: ['..1111..', '.111111.', '11111111', '11111111', '.111111.', '..1111..', '...11...', '........'] };
const sprite = (n, c, z) => `<svg class="spr" width="${z || 24}" height="${z || 24}" viewBox="0 0 8 8" aria-hidden="true" shape-rendering="crispEdges">${SPR[n].map((r, y) => [...r].map((p, x) => p === '1' ? `<rect x="${x}" y="${y}" width="1" height="1" style="fill:${col(c)}"/>` : '').join('')).join('')}</svg>`;
/* ───────── helpers ───────── */
const allLv = () => W.flatMap(w => w.levels);
const lvOf = id => allLv().find(l => l.id === id);
function routes() { const r = []; for (const w of W) { r.push(w.id + '-sys', w.id + '-cmd'); for (const l of w.levels) r.push(l.id + '-watch', l.id + '-fill', l.id + '-code'); } return r; }
const routeDone = r => { const m = /^(.*)-(watch|fill|code|sys|cmd)$/.exec(r); return m[2] === 'cmd' ? true : isDone(m[1], m[2]); };
const nextRoute = r => { const a = routes(), i = a.indexOf(r); return a[i + 1] || 'home'; };
const go = r => { if (location.hash.slice(1) === r) render(); else location.hash = r; };
function codeLines(html, cls) { return html.split('\n').map((l, i) => `<span class="${cls}" data-n="${i + 1}">${l || ' '}</span>`).join(''); }
function linesFor(sol, l) { const set = new Set(); for (const s of l) { if (typeof s === 'number') { set.add(s); continue; } const last = s[0] === '$', t = last ? s.slice(1) : s, i = last ? sol.lastIndexOf(t) : sol.indexOf(t); if (i < 0) continue; const a = sol.slice(0, i).split('\n').length, b = a + t.replace(/\s+$/, '').split('\n').length - 1; for (let k = a; k <= b; k++) set.add(k); } return set; }
function hud() { const x = xp(), el = $('#hud'); if (el) el.innerHTML = `<span class="read">LV <i>${Math.floor(x / 100) + 1}</i></span><div class="xp" role="img" aria-label="${x % 100} of 100 XP to next level"><div style="transform:scaleX(${(x % 100) / 100})"></div></div><span class="read"><i>${x}</i> XP</span>`; }
function logHtml(res) { return '<div class="log" role="status">' + res.log.map(l => `<div class="lg ${l.k}"><span class="k">${l.k === 'ok' ? '[ OK ]' : l.k === 'warn' ? '[WARN]' : '[FAIL]'}</span><span><span class="muted">${l.stage}</span> ${esc(l.t)}</span></div>`).join('') + '</div>' + (res.term && res.term.length ? `<div class="label">Program output</div><div class="term">${esc(res.term.join(res.py ? '\n' : '').slice(0, 900))}</div>` : '') + (res.circ && res.circ.ops.length ? `<div class="label">Your circuit, as the simulator saw it</div><div class="stage">${scene({ k: 'circ', q: res.circ.n, ops: res.circ.ops.map(o => typeof o[1] === 'object' ? [o[0]] : o) })}</div>` : ''); }
function winHtml(text, r, label) { return `<div class="win">${sprite('star', 'c', 32)}<h3>STAGE CLEAR</h3><span>${text}</span><a class="btn pri sp" href="#${r}" id="nextbtn">${label}</a></div>`; }
function lvHead(lv, ph) { const w = lv.world, i = w.levels.indexOf(lv) + 1; return `<div class="lvh c-${w.color}"><div class="row"><span class="tag">${w.tag} · ${i}</span><h2>${esc(lv.name)}</h2></div>
  <div class="tabs" role="tablist">${[['watch', '1 WATCH'], ['fill', '2 FILL GAPS'], ['code', '3 WRITE IT']].map(([p, t]) => `<a role="tab" aria-selected="${p === ph}" class="btn sm ${p === ph ? 'on' : ''} ${isDone(lv.id, p) ? 'done' : ''}" href="#${lv.id}-${p}">${t}${isDone(lv.id, p) ? ' ✓' : ''}</a>`).join('')}</div>
  <p class="goal small">${esc(lv.goal)}</p></div>`; }

/* ───────── pages ───────── */
const app = () => $('#app');
function home() {
  const tot = allLv().length * 3, dn = allLv().reduce((n, l) => n + ['watch', 'fill', 'code'].filter(p => isDone(l.id, p)).length, 0), nxt = routes().find(r => !routeDone(r)) || routes()[0];
  app().innerHTML = `<div class="box hero"><h1>${esc(QUEST.title)}</h1><p>${esc(QUEST.tagline)}</p>
    <div class="row"><a class="btn pri" href="#${nxt}">${dn ? 'CONTINUE' : 'START'}</a><span class="read">stages cleared <i>${dn}</i> / ${tot}</span><span class="row sp" aria-label="world gems: lit when every stage of a world is cleared" role="img">${W.map(w => sprite('gem', w.levels.every(l => isDone(l.id, 'code')) ? w.color : 'line', 28)).join('')}</span></div></div>` +
    W.map(w => `<section class="box world c-${w.color}" aria-labelledby="w-${w.id}"><div class="whead"><span class="tag">${w.tag}</span><h2 id="w-${w.id}">${esc(w.name)}</h2><span class="muted small">${esc(w.blurb)}</span></div>
      <div class="row" style="margin-bottom:10px"><a class="btn sm ${isDone(w.id, 'sys') ? 'done' : ''}" href="#${w.id}-sys">HOW IT WORKS</a><a class="btn sm" href="#${w.id}-cmd">INSTRUCTIONS + DRILLS</a></div>
      ${w.levels.map((l, i) => `<div class="lv"><span class="n">${i + 1}</span><span>${esc(l.name)}</span><span class="ph">${[['watch', 'WATCH'], ['fill', 'FILL'], ['code', 'WRITE']].map(([p, t]) => `<a class="btn sm ${isDone(l.id, p) ? 'done' : ''}" href="#${l.id}-${p}" aria-label="${esc(l.name)}: ${t}${isDone(l.id, p) ? ' (done)' : ''}">${t}${isDone(l.id, p) ? ' ✓' : ''}</a>`).join('')}</span></div>`).join('')}</section>`).join('');
}
const mem = {};
function sys(w) {
  const k = w.id + '-sys', n = w.sys.length, i = Math.min(mem[k] || 0, n - 1), p = w.sys[i], last = i === n - 1; if (last) mark(w.id, 'sys');
  app().innerHTML = `<div class="box c-${w.color}"><div class="lvh"><div class="row"><span class="tag">${w.tag}</span><h2>How ${esc(w.name)} works</h2></div></div>
    <div class="watch"><div><div class="stage">${scene(p.s)}</div></div><div><div class="explain" aria-live="polite"><h3>${esc(p.t)}</h3><p>${p.x}</p></div>
    <div class="ctl"><button class="btn" data-act="pg" data-d="-1" ${i ? '' : 'disabled'}>PREV</button><span class="read">${i + 1} / ${n}</span>${last ? `<a class="btn pri" href="#${w.id}-cmd">INSTRUCTIONS</a>` : `<button class="btn pri" data-act="pg" data-d="1">NEXT</button>`}</div>
    <p class="hint">${esc(w.sim)}</p></div></div></div>`;
  app().onclick = e => { const b = e.target.closest('[data-act=pg]'); if (b) { mem[k] = i + +b.dataset.d; sys(w); } };
}
function synHtml(it) { let pos = 0, o = ''; const pal = ['a', 'c', 'b', 'd', 'o', 'f', 'g', 'e']; it.a.forEach((a, j) => { const k = it.ex.indexOf(a[0], pos); if (k < 0) return; o += esc(it.ex.slice(pos, k)) + `<span class="arg" style="--ac:var(--${pal[j % 8]})">${esc(a[0])}</span>`; pos = k + a[0].length; }); return o + esc(it.ex.slice(pos)); }
function cmd(w) {
  const k = w.id + '-cmd', gi = Math.min(mem[k] || 0, w.cmds.length - 1), g = w.cmds[gi], pal = ['a', 'c', 'b', 'd', 'o', 'f', 'g', 'e'], py = w.lang === 'py';
  app().innerHTML = `<div class="box c-${w.color}"><div class="lvh"><div class="row"><span class="tag">${w.tag}</span><h2>${esc(w.name)} instructions</h2></div>
    <div class="tabs">${w.cmds.map((x, j) => `<button class="btn sm ${j === gi ? 'on' : ''}" data-act="grp" data-j="${j}">${esc(x.g)}</button>`).join('')}</div></div>
    ${g.items.map(it => `<div class="card"><h3>${esc(it.n)}</h3><div class="syn">${synHtml(it)}</div><ul class="args">${it.a.map((a, j) => `<li style="--ac:var(--${pal[j % 8]})"><code>${esc(a[0])}</code><span>${esc(a[1])}</span></li>`).join('')}</ul><p class="small muted" style="margin-top:6px">${esc(it.x || '')}</p></div>`).join('')}</div>
    <div class="box c-${w.color}"><h2>Drills: write the instruction</h2><p class="small muted" style="margin-top:6px">Type one line. It is parsed, then compared argument by argument.</p>
    ${(g.drills || []).map((d, j) => { const id = `${w.id}.${gi}.${j}`; return `<div class="drill" data-id="${id}"><label for="d${j}">${j + 1}. ${esc(d.q)} ${isDone(id, 'drill') ? '<span class="fb ok">✓</span>' : ''}</label><input id="d${j}" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" value="${esc(store.draft['d:' + id] || '')}"><div class="row"><button class="btn sm pri" data-act="drill" data-j="${j}">CHECK</button><button class="btn sm" data-act="show" data-j="${j}">SHOW ANSWER</button><span class="fb" role="status"></span></div></div>`; }).join('')}
    <div class="row" style="margin-top:12px">${gi < w.cmds.length - 1 ? `<button class="btn pri sp" data-act="grp" data-j="${gi + 1}">NEXT GROUP</button>` : `<a class="btn pri sp" href="#${w.levels[0].id}-watch">FIRST LEVEL</a>`}</div></div>`;
  const run = j => { const box = $$('.drill')[j], inp = $('input', box), fb = $('.fb:last-child', box), d = g.drills[j], id = box.dataset.id; store.draft['d:' + id] = inp.value; let r; try { r = QL.drill(d, inp.value, py); } catch (x) { r = { ok: false, msg: x.message }; }
    fb.className = 'fb ' + (r.ok ? 'ok' : 'no'); fb.textContent = r.ok ? 'Correct. +5 XP' : r.msg; if (r.ok) mark(id, 'drill'); save(); };
  app().onclick = e => { const b = e.target.closest('[data-act]'); if (!b) return; const a = b.dataset.act, j = +b.dataset.j; if (a === 'grp') { mem[k] = j; cmd(w); window.scrollTo(0, 0); } if (a === 'drill') run(j); if (a === 'show') { const box = $$('.drill')[j]; $('.fb:last-child', box).className = 'fb'; $('.fb:last-child', box).textContent = g.drills[j].a[0]; } };
  app().onkeydown = e => { if (e.key === 'Enter' && e.target.matches('.drill input')) run($$('.drill input').indexOf(e.target)); };
}
function watch(lv) {
  const k = lv.id, n = lv.steps.length, i = Math.min(mem[k] || 0, n - 1), st = lv.steps[i], last = i === n - 1, act = linesFor(lv.sol, st.l || []);
  if (last) mark(lv.id, 'watch');
  app().innerHTML = `<div class="box">${lvHead(lv, 'watch')}<p class="small muted" style="margin-bottom:10px">${esc(lv.analogy || '')}</p>
    <div class="watch"><div><div class="stage">${scene(st.s)}</div><div class="explain" aria-live="polite"><h3>${esc(st.t)}</h3><p>${st.x}</p>${st.v ? `<div class="vars">${st.v.map(v => `<span>${esc(v)}</span>`).join('')}</div>` : ''}</div>
    <div class="ctl"><button class="btn" data-act="st" data-d="-1" ${i ? '' : 'disabled'}>PREV</button><span class="read">${i + 1} / ${n}</span>${last ? `<a class="btn pri" href="#${lv.id}-fill">FILL THE GAPS</a>` : `<button class="btn pri" data-act="st" data-d="1">NEXT</button>`}</div></div>
    <div class="codecol">${lv.pre ? `<div class="label">Given code</div><pre class="code given">${codeLines(QL.hl(lv.pre.replace(/\n$/, ''), lv.lang), 'ln')}</pre><div class="label">The part you will write</div>` : ''}<pre class="code" id="wcode" tabindex="0" aria-label="Reference code, active lines highlighted">${QL.hl(lv.sol, lv.lang).split('\n').map((l, j) => `<span class="ln ${act.has(j + 1) ? 'act' : ''}" data-n="${j + 1}">${l || ' '}</span>`).join('')}</pre></div></div></div>`;
  const a = $('.ln.act'), c = $('#wcode'); if (a && c) c.scrollTop = Math.max(0, a.offsetTop - c.offsetTop - c.clientHeight / 3);
  app().onclick = e => { const b = e.target.closest('[data-act=st]'); if (b) { mem[k] = i + +b.dataset.d; watch(lv); } };
  app().onkeydown = null;
}
function fill(lv) {
  const parts = lv.code.split(/«[^»]*»/), answers = (lv.code.match(/«[^»]*»/g) || []).map(s => s.slice(1, -1)), saved = store.gap[lv.id] || [];
  let html = ''; parts.forEach((p, j) => { html += QL.hl(p, lv.lang); if (j < answers.length) html += `<input class="gap" data-g="${j}" aria-label="gap ${j + 1}" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" style="width:${Math.max(answers[j].length, (saved[j] || '').length, 2) + 2}ch" value="${esc(saved[j] || '')}">`; });
  app().innerHTML = `<div class="box">${lvHead(lv, 'fill')}<p class="small muted" style="margin-bottom:10px">Read the whole program, then fill each yellow gap. Any answer that makes the program behave correctly is accepted.</p>
    <pre class="code gaps" style="max-height:none">${codeLines(html, 'ln')}</pre>
    <div class="row" style="margin-top:12px"><button class="btn pri" data-act="chk">CHECK</button><button class="btn" data-act="rev">REVEAL ONE GAP</button><a class="btn" href="#${lv.id}-watch">WATCH AGAIN</a></div><div id="out"></div></div>`;
  const inputs = () => $$('.gap');
  app().oninput = e => { if (e.target.matches('.gap')) { e.target.style.width = Math.max(e.target.value.length, 2) + 2 + 'ch'; e.target.classList.remove('bad', 'good'); store.gap[lv.id] = inputs().map(x => x.value); save(); } };
  app().onkeydown = e => { if (e.key === 'Enter' && e.target.matches('.gap')) { const a = inputs(), n = a[a.indexOf(e.target) + 1]; if (n) n.focus(); else check(); } };
  const norm = s => s.replace(/\s+/g, '');
  function check() { const a = inputs(), empty = a.find(x => !x.value.trim()); if (empty) { empty.classList.add('bad'); empty.focus(); $('#out').innerHTML = `<div class="log"><div class="lg err"><span class="k">[FAIL]</span><span>gap ${+empty.dataset.g + 1} is empty</span></div></div>`; return; }
    let code = ''; parts.forEach((p, j) => { code += p + (j < a.length ? a[j].value : ''); }); const res = QL.check(lv, code); res.py = lv.lang === 'py';
    if (res.ok) { mark(lv.id, 'fill'); a.forEach(x => x.classList.add('good')); $('#out').innerHTML = logHtml(res) + winHtml('Now write it yourself. +20 XP', lv.id + '-code', 'WRITE IT'); $('#nextbtn').focus(); }
    else { store.fails[lv.id] = (store.fails[lv.id] || 0) + 1; save(); $('#out').innerHTML = logHtml(res) + hintHtml(lv); } }
  app().onclick = e => { const b = e.target.closest('[data-act]'); if (!b) return; if (b.dataset.act === 'chk') check(); if (b.dataset.act === 'rev') { const x = inputs().find((x, j) => norm(x.value) !== norm(answers[j])); if (x) { x.value = answers[+x.dataset.g]; x.dispatchEvent(new Event('input', { bubbles: true })); x.focus(); } } };
}
const hintHtml = lv => { const n = Math.min(store.fails[lv.id] || 0, (lv.hints || []).length); return n ? `<div class="hint">${lv.hints.slice(0, n).map(h => 'Hint: ' + esc(h)).join('<br>')}</div>` : ''; };
function editor(lang, value, onchange) {
  const ed = document.createElement('div'); ed.className = 'ed'; ed.innerHTML = '<pre aria-hidden="true"></pre><textarea spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" aria-label="Your code. Press Escape then Tab to leave the editor."></textarea>';
  const pre = ed.firstChild, ta = ed.lastChild; let errLine = 0, esc2 = false; ta.value = value;
  const paint = () => { pre.innerHTML = QL.hl(ta.value, lang).split('\n').map((l, i) => `<span class="el ${i + 1 === errLine ? 'err' : ''}" data-n="${i + 1}">${l || ' '}</span>`).join('') ; };
  ta.addEventListener('input', () => { errLine = 0; paint(); onchange(ta.value); });
  ta.addEventListener('scroll', () => { pre.scrollLeft = ta.scrollLeft; });
  ta.addEventListener('keydown', e => {
    const s = ta.selectionStart, v = ta.value, ins = t => { ta.setRangeText(t, ta.selectionStart, ta.selectionEnd, 'end'); ta.dispatchEvent(new Event('input')); };
    if (e.key === 'Escape') { esc2 = true; return; }
    if (e.key === 'Tab' && !esc2 && !e.shiftKey) { e.preventDefault(); ins('    '); }
    else if (e.key === 'Enter') { e.preventDefault(); const ls = v.lastIndexOf('\n', s - 1) + 1, line = v.slice(ls, s), ind = /^\s*/.exec(line)[0] + (/[{:]\s*$/.test(line) ? '    ' : ''); ins('\n' + ind); }
    else if (e.key === '}' && /^\s{4,}$/.test(v.slice(v.lastIndexOf('\n', s - 1) + 1, s))) { e.preventDefault(); ta.setRangeText('}', s - 4, s, 'end'); ta.dispatchEvent(new Event('input')); }
    esc2 = false;
  });
  paint(); return { el: ed, get: () => ta.value, set: v => { ta.value = v; ta.dispatchEvent(new Event('input')); }, err: n => { errLine = n; paint(); }, focus: () => ta.focus() };
}
function code(lv) {
  const stub = lv.lang === 'py' ? '' : '';
  app().innerHTML = `<div class="box">${lvHead(lv, 'code')}<h3>Rules of this stage</h3><ul class="rules">${(lv.contract || []).map(c => `<li>${esc(c)}</li>`).join('')}<li>Everything else is free: order, spacing, extra variables, another valid method.</li></ul>
    ${lv.pre ? `<div class="label">Given code (already there, do not retype)</div><pre class="code given" style="max-height:14em">${codeLines(QL.hl(lv.pre.replace(/\n$/, ''), lv.lang), 'ln')}</pre>` : ''}
    <div class="label">${esc(lv.world.file)} · write the program from memory</div><div id="edslot"></div>
    <div class="row" style="margin-top:12px"><button class="btn pri" data-act="run">RUN CHECKS</button><button class="btn" data-act="peek" aria-expanded="false">PEEK AT REFERENCE</button><button class="btn" data-act="clr">CLEAR</button></div>
    <div id="peek" hidden><div class="label">Reference (one valid solution)</div><pre class="code">${codeLines(QL.hl(lv.sol, lv.lang), 'ln')}</pre></div><div id="out"></div></div>`;
  const ed = editor(lv.lang, store.draft[lv.id] || stub, v => { store.draft[lv.id] = v; save(); }); $('#edslot').appendChild(ed.el);
  app().oninput = null; app().onkeydown = e => { if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') run(); };
  function run() { if (!ed.get().trim()) { $('#out').innerHTML = `<div class="log"><div class="lg err"><span class="k">[FAIL]</span><span>the editor is empty</span></div></div>`; ed.focus(); return; }
    let res; try { res = QL.check(lv, ed.get()); } catch (x) { res = { ok: false, log: [{ k: 'err', stage: 'ENGINE', t: 'the simulator could not handle this code: ' + x.message }] }; } res.py = lv.lang === 'py';
    const bad = res.log.find(l => l.k === 'err' && l.line); ed.err(bad ? bad.line : 0);
    if (res.ok) { mark(lv.id, 'code'); const nr = nextRoute(lv.id + '-code'); $('#out').innerHTML = logHtml(res) + winHtml('Written from memory. +40 XP', nr, nr === 'home' ? 'BACK TO MAP' : 'NEXT STAGE'); $('#nextbtn').focus(); }
    else { store.fails[lv.id] = (store.fails[lv.id] || 0) + 1; save(); $('#out').innerHTML = logHtml(res) + hintHtml(lv); } }
  app().onclick = e => { const b = e.target.closest('[data-act]'); if (!b) return; const a = b.dataset.act; if (a === 'run') run(); if (a === 'peek') { const p = $('#peek'); p.hidden = !p.hidden; b.setAttribute('aria-expanded', String(!p.hidden)); b.textContent = p.hidden ? 'PEEK AT REFERENCE' : 'HIDE REFERENCE'; } if (a === 'clr') { ed.set(''); $('#out').innerHTML = ''; ed.focus(); } };
}
function render() {
  const r = location.hash.slice(1) || 'home', a = app(); a.onclick = a.oninput = a.onkeydown = null;
  const m = /^(.*)-(watch|fill|code|sys|cmd)$/.exec(r), w = m && W.find(x => x.id === m[1]), lv = m && lvOf(m[1]);
  if (m && w && m[2] === 'sys') sys(w); else if (m && w && m[2] === 'cmd') cmd(w); else if (m && lv) ({ watch, fill, code })[m[2]](lv); else home();
  hud(); if (r !== render.last) window.scrollTo(0, 0); render.last = r;
}
document.addEventListener('keydown', e => { if (/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) return; const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return; const b = $(`[data-act=st][data-d="${d}"]:not([disabled]),[data-act=pg][data-d="${d}"]:not([disabled])`); if (b) b.click(); });
window.QUEST = {
  title: 'CODE QUEST', tagline: '',
  world(w) { w.levels.forEach(l => { l.lang = l.lang || w.lang; l.world = w; l.sol = l.code.replace(/[«»]/g, ''); }); W.push(w); },
  start(o) { Object.assign(QUEST, o || {}); window.addEventListener('hashchange', render); render(); },
  worlds: W, scene,
};
})();
