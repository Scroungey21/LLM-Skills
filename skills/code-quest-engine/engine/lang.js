/* CODE QUEST ENGINE · lang.js
   Mini compilers + simulators used to judge learner code by behaviour.
   - C subset  -> MPI simulator (P ranks as coroutines, real deadlock detection)
   - C subset  -> CUDA simulator (host/device memory, kernel threads, race detection)
   - Python subset -> number theory + Qiskit statevector simulator
   No DOM here: runs in node for tests. Exposes global QL. */
(function (G) {
'use strict';
class Err extends Error { constructor(m, line, kind) { super(m); this.line = line; this.kind = kind || 'syntax'; } }
const rt = (m, line, kind) => new Err(m, line, kind || 'run');

/* ───────────── lexer (also feeds the highlighter) ───────────── */
const CTYPES = new Set('int long float double char void unsigned signed const short size_t volatile static struct MPI_Status MPI_Request MPI_Comm cudaEvent_t cudaError_t dim3'.split(' '));
const QUAL = new Set('const volatile static unsigned signed struct'.split(' '));
const CKW = new Set('if else for while do return break continue sizeof __global__ __device__ __host__ __shared__'.split(' '));
const PYKW = new Set('def return if elif else while for in import from as pass break continue and or not True False None is'.split(' '));
const OPS = ['<<<', '>>>', '//=', '**', '//', '==', '!=', '<=', '>=', '&&', '||', '++', '--', '+=', '-=', '*=', '/=', '%=', '<<', '>>', '->'];
function lex(src, lang) {
  const py = lang === 'py', T = [], n = src.length; let i = 0, line = 1;
  const push = (k, v, x) => T.push(Object.assign({ k, v, line }, x));
  while (i < n) {
    const c = src[i];
    if (c === '\n') { push('nl', c); i++; line++; continue; }
    if (c === ' ' || c === '\t' || c === '\r') { let j = i; while (j < n && ' \t\r'.includes(src[j])) j++; push('ws', src.slice(i, j)); i = j; continue; }
    if (py ? c === '#' : (c === '/' && src[i + 1] === '/')) { let j = src.indexOf('\n', i); if (j < 0) j = n; push('com', src.slice(i, j)); i = j; continue; }
    if (!py && c === '/' && src[i + 1] === '*') { let j = src.indexOf('*/', i + 2); j = j < 0 ? n : j + 2; const s = src.slice(i, j); push('com', s); line += s.split('\n').length - 1; i = j; continue; }
    if (!py && c === '#') { let j = src.indexOf('\n', i); if (j < 0) j = n; push('pre', src.slice(i, j)); i = j; continue; }
    if (c === '"' || c === "'") {
      let j = i + 1; while (j < n && src[j] !== c && src[j] !== '\n') { if (src[j] === '\\') j++; j++; }
      const bad = src[j] !== c; push('str', src.slice(i, bad ? j : j + 1), { bad }); i = bad ? j : j + 1; continue;
    }
    const rest = src.slice(i, i + 40);
    let m = /^(?:0x[0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)[fFlLuU]*/.exec(rest);
    if (m && /[0-9.]/.test(c) && !(c === '.' && !/\d/.test(src[i + 1] || ''))) {
      const s = m[0], hex = /^0x/.test(s), body = s.replace(/[fFlLuU]+$/, '');
      const f = !hex && (/[.eE]/.test(body) || /[fF]$/.test(s));
      push('num', s, { n: hex ? parseInt(body, 16) : parseFloat(body), f }); i += s.length; continue;
    }
    m = /^[A-Za-z_]\w*/.exec(src.slice(i, i + 80));
    if (m) { push('id', m[0]); i += m[0].length; continue; }
    const op = OPS.find(o => src.startsWith(o, i) && (py || !/^(\*\*|\/\/=?)$/.test(o))) || c;
    push('op', op); i += op.length;
  }
  return T;
}

/* ───────────── expression parser (shared by C and Python) ───────────── */
const BP = { '||': 1, 'or': 1, '&&': 2, 'and': 2, '|': 4, '^': 5, '&': 6, '==': 7, '!=': 7, '<': 7, '>': 7, '<=': 7, '>=': 7, 'in': 7, 'is': 7, '<<': 8, '>>': 8, '+': 9, '-': 9, '*': 10, '/': 10, '%': 10, '//': 10, '**': 12 };
const ASG = new Set(['=', '+=', '-=', '*=', '/=', '%=', '//=']);
const sizeOf = ty => ty.ptr ? 8 : ({ char: 1, long: 8, 'long long': 8, double: 8, size_t: 8, 'long double': 8 })[ty.base] || 4;
const isIntTy = b => !/float|double/.test(b);
const unesc = s => s.replace(/\\(.)/g, (m, c) => ({ n: '\n', t: '\t', '0': '\0' })[c] || c);
class P {
  constructor(toks, py) { this.t = toks; this.p = 0; this.py = py; }
  pk(o = 0) { return this.t[this.p + o] || { k: 'eof', v: 'end of code', line: this.t.length ? this.t[this.t.length - 1].line : 1 }; }
  nx() { const t = this.pk(); this.p++; return t; }
  is(v) { const t = this.pk(); return (t.k === 'op' || t.k === 'id') && t.v === v; }
  eat(v) { if (this.is(v)) { this.p++; return true; } return false; }
  prevLine() { const t = this.t[this.p - 1]; return t ? t.line : this.pk().line; }
  need(v, why) { if (!this.eat(v)) { const t = this.pk(); throw new Err(`expected '${v}' ${why || ''} but found '${t.v}'`.replace('  ', ' '), t.k === 'eof' || t.line > this.prevLine() ? this.prevLine() : t.line); } }
  isType(t) { return t.k === 'id' && CTYPES.has(t.v); }
  typeName() {
    const w = []; while (this.isType(this.pk())) w.push(this.nx().v);
    let ptr = 0; while (this.is('*')) { this.p++; ptr++; }
    return { base: w.filter(x => !QUAL.has(x)).join(' ') || 'int', ptr };
  }
  expr() {
    const l = this.tern();
    if (!this.py) { const t = this.pk(); if (t.k === 'op' && ASG.has(t.v)) { this.p++; return { t: 'asg', op: t.v, l, r: this.expr(), line: t.line }; } }
    return l;
  }
  tern() {
    const c = this.bin(1);
    if (!this.py && this.eat('?')) { const a = this.expr(); this.need(':', 'in the ?: expression'); return { t: 'tern', c, a, b: this.tern(), line: c.line }; }
    if (this.py && this.is('if')) { this.p++; const cc = this.bin(1); this.need('else', 'in the inline if'); return { t: 'tern', c: cc, a: c, b: this.tern(), line: c.line }; }
    return c;
  }
  bin(min) {
    let l = this.unary();
    for (;;) {
      const t = this.pk(); let op = t.v;
      if (!(t.k === 'op' || (this.py && t.k === 'id')) || !(op in BP)) break;
      const bp = BP[op]; if (bp < min) break; this.p++;
      if (op === 'is' && this.eat('not')) op = 'isnot';
      const r = this.bin(op === '**' ? bp : bp + 1);
      if (this.py && bp === 7 && l.t === 'bin' && BP[l.op] === 7 && !l.par) l = { t: 'bin', op: 'and', a: l, b: { t: 'bin', op, a: l.b, b: r, line: t.line }, line: t.line };
      else l = { t: 'bin', op, a: l, b: r, line: t.line };
    }
    return l;
  }
  unary() {
    const t = this.pk();
    if (t.k === 'op') {
      if ('-+!~'.includes(t.v) && t.v.length === 1) { this.p++; return { t: 'un', op: t.v, a: this.unary(), line: t.line }; }
      if (!this.py) {
        if (t.v === '&') { this.p++; return { t: 'addr', a: this.unary(), line: t.line }; }
        if (t.v === '*') { this.p++; return { t: 'deref', a: this.unary(), line: t.line }; }
        if (t.v === '++' || t.v === '--') { this.p++; return { t: 'inc', op: t.v, a: this.unary(), pre: true, line: t.line }; }
        if (t.v === '(' && this.isType(this.pk(1))) { this.p++; const ty = this.typeName(); this.need(')', 'to close the cast'); return { t: 'cast', ty, a: this.unary(), line: t.line }; }
      }
    }
    if (this.py && t.k === 'id' && t.v === 'not') { this.p++; return { t: 'un', op: '!', a: this.bin(7), line: t.line }; }
    if (!this.py && t.k === 'id' && t.v === 'sizeof') {
      this.p++; this.need('(', 'after sizeof'); let v = 4;
      if (this.isType(this.pk())) v = sizeOf(this.typeName()); else this.expr();
      this.need(')', 'to close sizeof'); return { t: 'num', v, int: true, line: t.line, szof: true };
    }
    return this.postfix(this.primary());
  }
  postfix(e) {
    for (;;) {
      const t = this.pk(); if (t.k !== 'op') break;
      if (t.v === '(') { this.p++; const [args, kw] = this.args(')'); e = { t: 'call', f: e, args, kw, line: t.line }; }
      else if (t.v === '[') { this.p++; const i = this.expr(); this.need(']', 'to close the index'); e = { t: 'idx', a: e, i, line: t.line }; }
      else if (t.v === '.') { this.p++; const n = this.nx(); if (n.k !== 'id') throw new Err(`expected a name after '.'`, t.line); e = { t: 'mem', a: e, n: n.v, line: t.line }; }
      else if (!this.py && (t.v === '++' || t.v === '--')) { this.p++; e = { t: 'inc', op: t.v, a: e, line: t.line }; }
      else if (!this.py && t.v === '<<<') { this.p++; const [cfg] = this.args('>>>'); this.need('(', 'after >>> (the kernel arguments)'); const [args] = this.args(')'); e = { t: 'launch', f: e, cfg, args, line: t.line }; }
      else break;
    }
    return e;
  }
  args(close) {
    const a = [], kw = {}; if (this.eat(close)) return [a, kw];
    for (;;) {
      if (this.py && this.pk().k === 'id' && this.pk(1).k === 'op' && this.pk(1).v === '=') { const k = this.nx().v; this.p++; kw[k] = this.expr(); }
      else a.push(this.expr());
      if (this.eat(close)) break;
      this.need(',', `or '${close}' in the argument list`);
    }
    return [a, kw];
  }
  primary() {
    const t = this.nx();
    if (t.k === 'num') return { t: 'num', v: t.n, int: !t.f, line: t.line };
    if (t.k === 'str') { if (t.bad) throw new Err('this string is never closed (missing quote)', t.line); return { t: 'str', v: unesc(t.v.slice(1, -1)), line: t.line }; }
    if (t.k === 'id') {
      if (this.py) { if (t.v === 'True') return { t: 'num', v: true, line: t.line }; if (t.v === 'False') return { t: 'num', v: false, line: t.line }; if (t.v === 'None') return { t: 'num', v: null, line: t.line }; if (PYKW.has(t.v)) throw new Err(`unexpected '${t.v}' here`, t.line); }
      else if (CKW.has(t.v) || CTYPES.has(t.v)) throw new Err(`unexpected '${t.v}' here`, t.line);
      return { t: 'id', n: t.v, line: t.line };
    }
    if (t.k === 'op' && t.v === '(') {
      if (this.py && this.eat(')')) return { t: 'tuple', items: [] };
      const e = this.expr();
      if (this.py && this.is(',')) { const items = [e]; while (this.eat(',')) { if (this.is(')')) break; items.push(this.expr()); } this.need(')', 'to close the tuple'); return { t: 'tuple', items, line: t.line }; }
      this.need(')', "to close this '('"); e.par = true; return e;
    }
    if (t.k === 'op' && t.v === '[' && this.py) { const [items] = this.args(']'); return { t: 'list', items, line: t.line }; }
    if (t.k === 'op' && t.v === '{' && !this.py) { const [items] = this.args('}'); return { t: 'list', items, line: t.line }; }
    throw new Err(t.k === 'eof' ? 'the code ends too early (something is missing)' : `unexpected '${t.v === '\n' ? 'end of line' : t.v}'`, t.k === 'eof' ? this.prevLine() : t.line);
  }
  /* ── C statements ── */
  semi() { if (!this.eat(';')) throw new Err("missing ';' at the end of this statement", this.prevLine()); }
  idTok() { const n = this.nx(); if (n.k !== 'id' || CKW.has(n.v)) throw new Err(`expected a name but found '${n.v}'`, n.line); return n; }
  declTail(base, ptr, n) {
    const dims = []; while (this.eat('[')) { dims.push(this.is(']') ? null : this.expr()); this.need(']', 'to close the array size'); }
    let init = null;
    if (this.eat('=')) init = this.expr();
    else if (this.is('(') && base === 'dim3') { this.p++; const [args] = this.args(')'); init = { t: 'call', f: { t: 'id', n: 'dim3' }, args, kw: {}, line: n.line }; }
    return { n: n.v, ptr, dims, init };
  }
  decl(shared) {
    const ty = this.typeName(), vars = [this.declTail(ty.base, ty.ptr, this.idTok())];
    while (this.eat(',')) { let ptr = 0; while (this.eat('*')) ptr++; vars.push(this.declTail(ty.base, ptr, this.idTok())); }
    return { t: 'decl', base: ty.base, vars, shared };
  }
  block() { const line = this.pk().line; this.need('{'); const body = []; while (!this.is('}')) { if (this.pk().k === 'eof') throw new Err("a '{' is never closed with '}'", line); body.push(this.cStmt()); } this.p++; return { t: 'block', body, line }; }
  cStmt() {
    const t = this.pk(), line = t.line; let s;
    if (t.k === 'op' && t.v === '{') return this.block();
    if (t.k === 'op' && t.v === ';') { this.p++; return { t: 'pass', line }; }
    if (t.k === 'id') switch (t.v) {
      case 'if': { this.p++; this.need('(', "after 'if'"); const c = this.expr(); this.need(')', 'to close the if condition'); const a = this.cStmt(); let b = null; if (this.eat('else')) b = this.cStmt(); return { t: 'if', c, a, b, line }; }
      case 'while': { this.p++; this.need('(', "after 'while'"); const c = this.expr(); this.need(')', 'to close the while condition'); return { t: 'while', c, body: this.cStmt(), line }; }
      case 'for': {
        this.p++; this.need('(', "after 'for'"); let init = null;
        if (!this.is(';')) init = this.isType(this.pk()) ? this.decl() : { t: 'expr', e: this.expr(), line };
        this.need(';', 'in the for header (for (init; test; step))'); const c = this.is(';') ? null : this.expr();
        this.need(';', 'in the for header (for (init; test; step))'); const st = this.is(')') ? null : this.expr();
        this.need(')', 'to close the for header'); return { t: 'for', init, c, st, body: this.cStmt(), line };
      }
      case 'return': { this.p++; const e = this.is(';') ? null : this.expr(); this.semi(); return { t: 'ret', e, line }; }
      case 'break': this.p++; this.semi(); return { t: 'brk', line };
      case 'continue': this.p++; this.semi(); return { t: 'cont', line };
      case '__shared__': this.p++; s = this.decl(true); s.line = line; this.semi(); return s;
    }
    if (this.isType(t)) { s = this.decl(); s.line = line; this.semi(); return s; }
    s = { t: 'expr', e: this.expr(), line }; this.semi(); return s;
  }
  cTop() {
    const quals = [], line = this.pk().line;
    while (this.pk().k === 'id' && /^(__global__|__device__|__host__|extern|inline)$/.test(this.pk().v)) quals.push(this.nx().v);
    if (!this.isType(this.pk())) throw new Err(`expected a type (int, void, float ...) to start a function or declaration, found '${this.pk().v}'`, line);
    const ty = this.typeName(), n = this.idTok();
    if (this.is('(')) {
      this.p++; const params = [];
      if (this.is('void') && this.pk(1).v === ')') this.p++;
      while (!this.eat(')')) {
        if (!this.isType(this.pk())) throw new Err(`each parameter needs a type, found '${this.pk().v}'`, this.pk().line);
        const pt = this.typeName(); let nm = this.pk().k === 'id' ? this.nx().v : '_'; let ptr = pt.ptr;
        while (this.eat('[')) { if (!this.is(']')) this.expr(); this.need(']'); ptr++; }
        params.push({ n: nm, base: pt.base, ptr, int: isIntTy(pt.base), esz: sizeOf({ base: pt.base, ptr: Math.max(0, ptr - 1) }) });
        if (!this.is(')')) this.need(',', 'between parameters');
      }
      if (this.eat(';')) return null;
      return { t: 'fn', n: n.v, params, body: this.block().body, quals, ret: ty, line };
    }
    const vars = [this.declTail(ty.base, ty.ptr, n)];
    while (this.eat(',')) { let ptr = 0; while (this.eat('*')) ptr++; vars.push(this.declTail(ty.base, ptr, this.idTok())); }
    this.semi(); return { t: 'decl', base: ty.base, vars, line };
  }
}
function brackets(toks) {
  const st = [], pair = { ')': '(', ']': '[', '}': '{' };
  for (const t of toks) if (t.k === 'op') {
    if ('([{'.includes(t.v) && t.v.length === 1) st.push(t);
    else if (pair[t.v]) { const o = st.pop(); if (!o) throw new Err(`'${t.v}' has no matching '${pair[t.v]}'`, t.line); if (o.v !== pair[t.v]) throw new Err(`'${o.v}' opened on line ${o.line} is closed by '${t.v}'`, t.line); }
  }
  if (st.length) { const o = st.pop(); throw new Err(`'${o.v}' is never closed`, o.line); }
}
function compileC(src) {
  const all = lex(src, 'c'), toks = all.filter(t => !/^(ws|nl|com|pre)$/.test(t.k)); brackets(toks);
  const prog = { fns: {}, globals: [], defs: [] };
  for (const t of all) if (t.k === 'pre') {
    const m = /^#\s*define\s+(\w+)\s+(.+)$/.exec(t.v.replace(/\/\/.*$/, '').trim());
    if (m) { const e = new P(lex(m[2], 'c').filter(x => x.k !== 'ws').map(x => (x.line = t.line, x)), false).expr(); prog.defs.push([m[1], e]); }
    else if (!/^#\s*(include|define|ifn?def|endif|pragma)/.test(t.v)) throw new Err(`unknown preprocessor line '${t.v.slice(0, 24)}'`, t.line);
  }
  const p = new P(toks, false);
  while (p.pk().k !== 'eof') { const s = p.cTop(); if (!s) continue; if (s.t === 'fn') prog.fns[s.n] = s; else prog.globals.push(s); }
  return prog;
}
/* ── Python statements ── */
function compilePy(src) {
  const all = lex(src, 'py'); brackets(all);
  const lines = []; let cur = null, depth = 0;
  for (const t of all) {
    if (t.k === 'com') continue;
    if (t.k === 'nl') { if (depth === 0) cur = null; continue; }
    if (!cur) { if (t.k === 'ws') { cur = { ind: t.v.replace(/\t/g, '    ').length, toks: [], line: t.line }; lines.push(cur); continue; } cur = { ind: 0, toks: [], line: t.line }; lines.push(cur); }
    if (t.k === 'ws') continue;
    if (t.k === 'op' && '([{'.includes(t.v)) depth++; if (t.k === 'op' && ')]}'.includes(t.v)) depth--;
    cur.toks.push(t);
  }
  const L = lines.filter(l => l.toks.length); let i = 0;
  const exprList = p => { const e = p.tern(); if (!p.is(',')) return e; const items = [e]; while (p.eat(',')) { if (p.pk().k === 'eof' || p.is('=') || p.is(':')) break; items.push(p.tern()); } return { t: 'tuple', items, line: e.line }; };
  function simple(p, line) {
    const out = [];
    do {
      if (p.pk().k === 'eof') break;
      const t = p.pk();
      if (t.k === 'id' && (t.v === 'import' || t.v === 'from')) { while (p.pk().k !== 'eof' && !p.is(';')) p.p++; out.push({ t: 'pass', line }); }
      else if (p.eat('return')) out.push({ t: 'ret', e: p.pk().k === 'eof' || p.is(';') ? null : exprList(p), line });
      else if (p.eat('break')) out.push({ t: 'brk', line });
      else if (p.eat('continue')) out.push({ t: 'cont', line });
      else if (p.eat('pass')) out.push({ t: 'pass', line });
      else {
        const e = exprList(p), o = p.pk();
        if (o.k === 'op' && ASG.has(o.v)) { p.p++; out.push({ t: 'expr', e: { t: 'asg', op: o.v, l: e, r: exprList(p), line }, line }); }
        else out.push({ t: 'expr', e, line });
      }
    } while (p.eat(';'));
    if (p.pk().k !== 'eof') throw new Err(`unexpected '${p.pk().v}' — is an operator, comma or ':' missing?`, line);
    return out.length === 1 ? out[0] : { t: 'block', body: out, line };
  }
  function suite(p, ind, kw, line) {
    if (!p.eat(':')) throw new Err(`missing ':' at the end of this '${kw}' line`, line);
    if (p.pk().k !== 'eof') return [simple(p, line)];
    if (i >= L.length || L[i].ind <= ind) throw new Err(`expected an indented block after this '${kw}' line`, line);
    return block(L[i].ind);
  }
  function stmt(ind) {
    const ln = L[i++], p = new P(ln.toks, true), t = p.pk(), line = ln.line;
    if (t.k === 'id') switch (t.v) {
      case 'def': { p.p++; const n = p.idTok().v; p.need('(', 'after the function name'); const params = []; while (!p.eat(')')) { params.push({ n: p.idTok().v }); if (!p.is(')')) p.need(',', 'between parameters'); } return { t: 'fn', n, params, body: suite(p, ind, 'def', line), quals: [], line }; }
      case 'if': { p.p++; const c = p.tern(), a = { t: 'block', body: suite(p, ind, 'if', line) }; const node = { t: 'if', c, a, b: null, line }; let tail = node;
        while (i < L.length && L[i].ind === ind && L[i].toks[0].k === 'id' && /^(elif|else)$/.test(L[i].toks[0].v)) {
          const l2 = L[i++], q = new P(l2.toks, true), k = q.nx().v;
          if (k === 'elif') { const c2 = q.tern(), nn = { t: 'if', c: c2, a: { t: 'block', body: suite(q, ind, 'elif', l2.line) }, b: null, line: l2.line }; tail.b = nn; tail = nn; }
          else { tail.b = { t: 'block', body: suite(q, ind, 'else', l2.line) }; break; }
        } return node; }
      case 'while': { p.p++; const c = p.tern(); return { t: 'while', c, body: { t: 'block', body: suite(p, ind, 'while', line) }, line }; }
      case 'for': { p.p++; const targ = []; do targ.push(p.idTok().v); while (p.eat(',')); p.need('in', "in the for line (for x in ...)"); const it = exprList(p); return { t: 'forin', v: targ, it, body: { t: 'block', body: suite(p, ind, 'for', line) }, line }; }
      case 'elif': case 'else': throw new Err(`'${t.v}' without a matching 'if' at this indentation`, line);
    }
    return simple(p, line);
  }
  function block(ind) { const out = []; while (i < L.length) { if (L[i].ind < ind) break; if (L[i].ind > ind) throw new Err('unexpected indent: this line is indented more than the lines around it', L[i].line); out.push(stmt(ind)); } return out; }
  return { py: true, body: block(0) };
}

/* ───────────── memory model ───────────── */
let MID = 0;
class Mem {
  constructor(len, ty, o = {}) { this.d = new Array(Math.max(0, len | 0)).fill(0); this.ty = ty || null; this.int = ty ? isIntTy(ty) : true; this.dev = !!o.dev; this.raw = o.raw || 0; this.id = ++MID; }
  get len() { return this.d.length; }
  fit(esz, ty) { if (this.raw) { this.d = new Array(Math.floor(this.raw / esz)).fill(0); this.raw = 0; } if (ty) { this.ty = ty; this.int = isIntTy(ty); } }
  chk(i, c, line) {
    if (this.freed) throw rt('this memory was already freed', line);
    if (c && c.side && (c.side === 'dev') !== this.dev) throw rt(this.dev ? 'the HOST touched device (GPU) memory directly. The CPU cannot dereference a cudaMalloc pointer: copy with cudaMemcpy.' : 'a GPU thread touched HOST memory. Pass the device pointer (the one filled by cudaMalloc) to the kernel.', line, 'side');
    if (!Number.isInteger(i) || i < 0 || i >= this.d.length) throw rt(`index ${i} is outside the array (valid: 0..${this.d.length - 1})` + (c && c.side === 'dev' ? '. A thread went past the data: is the guard if (i < N) there, and was the buffer allocated with enough BYTES (N * sizeof(type))?' : ''), line, 'oob');
  }
  get(i, c, line) { this.chk(i, c, line); return this.d[i]; }
  set(i, v, c, line) {
    this.chk(i, c, line);
    if (c && c.L && !c.atomic) { const k = this.id * 1e7 + i, p = c.L.w.get(k); if (p !== undefined && p !== c.tid && !c.L.race) c.L.race = { a: p, b: c.tid, line }; c.L.w.set(k, c.tid); }
    this.d[i] = this.int && typeof v === 'number' ? Math.trunc(v) : v;
  }
}
class SlotMem { constructor(s) { this.s = s; this.ty = s.ptr ? null : s.ty; this.int = s.int; this.slot = true; this.dev = false; }
  get len() { return 1; }
  get(i, c, line) { if (i !== 0) throw rt(`index ${i} on a single variable (only [0] exists)`, line, 'oob'); return this.s.v; }
  set(i, v, c, line) { if (i !== 0) throw rt(`index ${i} on a single variable (only [0] exists)`, line, 'oob'); this.s.v = this.s.int && !this.s.ptr && typeof v === 'number' ? Math.trunc(v) : v; } }
class Ptr { constructor(m, o, dims) { this.m = m; this.o = o || 0; this.dims = dims || null; } }
const mkEnv = p => ({ v: Object.create(null), p });
const find = (env, n) => { for (let e = env; e; e = e.p) if (n in e.v) return e.v[n]; return null; };
const truth = v => !(v === 0 || v === false || v === null || v === undefined || v === '' || (Array.isArray(v) && !v.length));
const INTFN = new Set('abs llroundl llround lround isqrt random rand atomicAdd atomicCAS'.split(' '));
function ity(n, env) {
  switch (n.t) {
    case 'num': return n.int;
    case 'id': { const s = find(env, n.n); return s ? s.int !== false : true; }
    case 'bin': return /^(==|!=|<|>|<=|>=|&&|\|\||%)$/.test(n.op) || (ity(n.a, env) && ity(n.b, env));
    case 'un': case 'inc': return n.t === 'inc' || ity(n.a, env);
    case 'cast': return !n.ty.ptr && isIntTy(n.ty.base);
    case 'idx': case 'deref': { let b = n; while (b.t === 'idx' || b.t === 'deref') b = b.a; if (b.t === 'id') { const s = find(env, b.n); return s ? s.int !== false : true; } return true; }
    case 'mem': return true;
    case 'call': return n.f.t === 'id' && INTFN.has(n.f.n);
    case 'tern': return ity(n.a, env) && ity(n.b, env);
    case 'asg': return ity(n.l, env);
  }
  return false;
}
const pymod = (a, b) => ((a % b) + b) % b;
function arith(op, a, b, c, int, line) {
  if (a instanceof Ptr && (op === '+' || op === '-')) return new Ptr(a.m, a.o + (op === '+' ? b : -b), a.dims);
  if (typeof a === 'string' && op === '+') return a + b;
  if (Array.isArray(a) && op === '+' && Array.isArray(b)) return a.concat(b);
  switch (op) {
    case '+': return a + b; case '-': return a - b; case '*': return a * b;
    case '/': if (b === 0 && (c.py || int)) throw rt('division by zero', line); return c.py ? a / b : int ? Math.trunc(a / b) : a / b;
    case '//': if (b === 0) throw rt('division by zero', line); return Math.floor(a / b);
    case '%': if (b === 0) throw rt('modulo by zero', line); return c.py ? pymod(a, b) : a % b;
    case '**': return Math.pow(a, b);
    case '<<': return a << b; case '>>': return a >> b; case '&': return a & b; case '|': return a | b; case '^': return a ^ b;
  }
  const r = op === '==' || op === 'is' ? eq(a, b) : op === '!=' || op === 'isnot' ? !eq(a, b) : op === '<' ? a < b : op === '>' ? a > b : op === '<=' ? a <= b : op === '>=' ? a >= b : op === 'in' ? (b instanceof Map ? b.has(a) : b.includes(a)) : undefined;
  if (r === undefined) throw rt(`operator '${op}' is not supported here`, line);
  return c.py ? r : (r ? 1 : 0);
}
function eq(a, b) { if (Array.isArray(a) && Array.isArray(b)) return a.length === b.length && a.every((x, i) => eq(x, b[i])); return a === b || (typeof a === 'number' && typeof b === 'boolean' && a === +b) || (typeof b === 'number' && typeof a === 'boolean' && b === +a); }

/* ───────────── interpreter (generators so ranks/threads can block) ───────────── */
const TICK = { tick: 1 };
function* ev(n, env, c) {
  switch (n.t) {
    case 'num': case 'str': return n.v;
    case 'id': { const s = find(env, n.n); if (s) return s.v; if (n.n in c.B) return c.B[n.n]; if (c.F && c.F[n.n]) return c.F[n.n]; throw rt(c.py ? `name '${n.n}' is not defined` : `'${n.n}' is not declared`, n.line); }
    case 'bin': {
      if (n.op === '&&' || n.op === 'and') { const a = yield* ev(n.a, env, c); if (!truth(a)) return c.py ? a : 0; const b = yield* ev(n.b, env, c); return c.py ? b : (truth(b) ? 1 : 0); }
      if (n.op === '||' || n.op === 'or') { const a = yield* ev(n.a, env, c); if (truth(a)) return c.py ? a : 1; const b = yield* ev(n.b, env, c); return c.py ? b : (truth(b) ? 1 : 0); }
      const a = yield* ev(n.a, env, c), b = yield* ev(n.b, env, c);
      return arith(n.op, a, b, c, n.op === '/' && !c.py && ity(n.a, env) && ity(n.b, env), n.line);
    }
    case 'un': { const a = yield* ev(n.a, env, c); return n.op === '-' ? -a : n.op === '+' ? +a : n.op === '!' ? (c.py ? !truth(a) : (truth(a) ? 0 : 1)) : ~a; }
    case 'asg': {
      const r = yield* ev(n.r, env, c);
      if (n.l.t === 'tuple') { if (!Array.isArray(r) || r.length !== n.l.items.length) throw rt(`cannot unpack: ${n.l.items.length} names on the left but ${Array.isArray(r) ? r.length : 1} value(s) on the right`, n.line); for (let k = 0; k < r.length; k++) (yield* lv(n.l.items[k], env, c, true)).set(r[k]); return r; }
      const ref = yield* lv(n.l, env, c, n.op === '='); let v = r;
      if (n.op !== '=') { const old = ref.get(); if (old === undefined) throw rt(`'${n.l.n}' is used before it has a value`, n.line); v = arith(n.op.slice(0, -1), old, r, c, !c.py && ity(n.l, env) && ity(n.r, env), n.line); }
      ref.set(v); return v;
    }
    case 'inc': { const ref = yield* lv(n.a, env, c), o = ref.get(), d = n.op === '++' ? 1 : -1, nv = o instanceof Ptr ? new Ptr(o.m, o.o + d) : o + d; ref.set(nv); return n.pre ? nv : o; }
    case 'tern': return truth(yield* ev(n.c, env, c)) ? yield* ev(n.a, env, c) : yield* ev(n.b, env, c);
    case 'idx': case 'deref': return (yield* lv(n, env, c)).get();
    case 'mem': { const o = yield* ev(n.a, env, c); if (o == null || typeof o !== 'object' || !(n.n in o)) throw rt(`'.${n.n}' does not exist on this value`, n.line); return o[n.n]; }
    case 'addr': {
      if (n.a.t === 'id') { const s = find(env, n.a.n); if (!s) throw rt(`'${n.a.n}' is not declared`, n.line); return s.arr ? s.v : new Ptr(new SlotMem(s), 0); }
      if (n.a.t === 'idx') { const b = yield* ev(n.a.a, env, c), i = yield* ev(n.a.i, env, c); if (b instanceof Ptr) return new Ptr(b.m, b.o + i * (b.dims && b.dims.length > 1 ? b.dims.slice(1).reduce((x, y) => x * y, 1) : 1), b.dims && b.dims.length > 1 ? b.dims.slice(1) : null); }
      throw rt('& needs a variable or an array element', n.line);
    }
    case 'cast': { const v = yield* ev(n.a, env, c); if (n.ty.ptr) { if (v instanceof Ptr && v.m.raw) v.m.fit(sizeOf({ base: n.ty.base, ptr: n.ty.ptr - 1 }), n.ty.ptr === 1 ? n.ty.base : null); return v; } return isIntTy(n.ty.base) && typeof v === 'number' ? Math.trunc(v) : v; }
    case 'list': case 'tuple': { const a = []; for (const it of n.items) a.push(yield* ev(it, env, c)); if (n.t === 'tuple') a.tup = true; return a; }
    case 'launch': return yield* c.launch(n, env, c);
    case 'call': {
      const args = []; let f, name;
      if (n.f.t === 'mem') {
        const o = yield* ev(n.f.a, env, c); name = n.f.n;
        if (Array.isArray(o) && name === 'append') { o.push(yield* ev(n.args[0], env, c)); return null; }
        f = o == null ? undefined : o[name];
        if (typeof f !== 'function') throw rt(`'.${name}()' is not a known method here` + (o && o.methods ? `. Known: ${o.methods}` : ''), n.line);
        for (const a of n.args) args.push(yield* ev(a, env, c));
        const kw = {}; for (const k in n.kw) kw[k] = yield* ev(n.kw[k], env, c);
        const r = f.call(o, args, kw, n.line, c); return r && typeof r.next === 'function' ? yield* r : r;
      }
      if (n.f.t === 'id') { name = n.f.n; const s = find(env, name); f = s ? s.v : (c.F && c.F[name]) || c.B[name]; } else f = yield* ev(n.f, env, c);
      if (f === undefined) throw rt((c.py ? `name '${name}' is not defined` : `unknown function '${name}'`) + nearest(name, c), n.line);
      for (const a of n.args) args.push(yield* ev(a, env, c));
      const kw = {}; for (const k in n.kw) kw[k] = yield* ev(n.kw[k], env, c);
      if (f && f.fn) return yield* callFn(f, args, kw, c, n.line);
      if (typeof f === 'function') { if (c.sig) c.sig(name, args, n.line); const r = f.call(c, args, kw, n.line, c); return r && typeof r.next === 'function' ? yield* r : r; }
      throw rt(`'${name}' is not a function`, n.line);
    }
  }
  throw rt('cannot evaluate this expression', n.line);
}
function nearest(name, c) { const pool = Object.keys(c.B).concat(Object.keys(c.F || {})); const lo = name.toLowerCase(); const hit = pool.find(k => k.toLowerCase() === lo) || pool.find(k => k.length > 4 && (k.toLowerCase().startsWith(lo.slice(0, Math.max(5, lo.length - 2))) )); return hit && hit !== name ? `. Did you mean ${hit}?` : ''; }
function* lv(n, env, c, decl) {
  switch (n.t) {
    case 'id': {
      let s = c.py && decl ? env.v[n.n] || (env.v[n.n] = { v: undefined }) : find(env, n.n);
      if (!s) throw rt(c.py ? `name '${n.n}' is not defined` : `'${n.n}' is not declared (give it a type first, e.g. int ${n.n};)`, n.line);
      return { get: () => s.v, set: v => { if (s.arr) throw rt(`cannot assign to the whole array '${n.n}'`, n.line); if (v instanceof Ptr && v.m.raw && s.ptr) v.m.fit(s.esz, s.ptr === 1 ? s.ty : null); s.v = !c.py && s.int && !s.ptr && typeof v === 'number' ? Math.trunc(v) : v; } };
    }
    case 'idx': {
      const b = yield* ev(n.a, env, c), i = yield* ev(n.i, env, c);
      if (b instanceof Ptr) {
        if (b.dims && b.dims.length > 1) { if (!(i >= 0 && i < b.dims[0])) throw rt(`row index ${i} is outside 0..${b.dims[0] - 1}`, n.line, 'oob'); const sub = new Ptr(b.m, b.o + i * b.dims.slice(1).reduce((x, y) => x * y, 1), b.dims.slice(1)); return { get: () => sub, set() { throw rt('cannot assign a whole row', n.line); } }; }
        if (b.dims && !(i >= 0 && i < b.dims[0])) throw rt(`index ${i} is outside 0..${b.dims[0] - 1}`, n.line, 'oob');
        return { get: () => b.m.get(b.o + i, c, n.line), set: v => b.m.set(b.o + i, v, c, n.line) };
      }
      if (Array.isArray(b) || typeof b === 'string') { const j = i < 0 ? b.length + i : i; if (!(j >= 0 && j < b.length)) throw rt(`index ${i} is out of range (length ${b.length})`, n.line); return { get: () => b[j], set: v => { b[j] = v; } }; }
      if (b instanceof Map) return { get: () => { if (!b.has(i)) throw rt(`key ${repr(i)} is not in the dict`, n.line); return b.get(i); }, set: v => b.set(i, v) };
      throw rt(b === 0 || b == null ? 'indexing a NULL / empty pointer (was this buffer allocated on this rank?)' : 'this value cannot be indexed with [ ]', n.line);
    }
    case 'deref': { const p = yield* ev(n.a, env, c); if (!(p instanceof Ptr)) throw rt('* needs a pointer', n.line); return { get: () => p.m.get(p.o, c, n.line), set: v => p.m.set(p.o, v, c, n.line) }; }
    case 'mem': { const o = yield* ev(n.a, env, c); return { get: () => o[n.n], set: v => { o[n.n] = v; } }; }
  }
  throw rt('cannot assign to this expression', n.line);
}
function* callFn(f, args, kw, c, line) {
  const d = f.fn; if (c.depth > 150) throw rt('recursion too deep', line);
  if (!c.py && d.quals.includes('__global__') && c.side === 'host') throw rt(`'${d.n}' is a __global__ kernel: launch it with ${d.n}<<<blocks, threads>>>(...) instead of a plain call`, line);
  if (args.length > d.params.length) throw rt(`${d.n}() takes ${d.params.length} argument(s) but got ${args.length}`, line);
  const env = mkEnv(f.env);
  d.params.forEach((p, i) => { let v = i < args.length ? args[i] : kw && p.n in kw ? kw[p.n] : undefined; if (v === undefined) throw rt(`${d.n}() is missing the argument '${p.n}'`, line); env.v[p.n] = c.py ? { v } : { v: p.int && !p.ptr && typeof v === 'number' ? Math.trunc(v) : v, int: p.int, ty: p.base, ptr: p.ptr, esz: p.esz }; });
  c.depth++; const r = yield* exBlock(d.body, env, c); c.depth--; if (d.n === 'main') c.mainEnv = env;
  return r && 'ret' in r ? r.ret : (c.py ? null : 0);
}
function step(c, line) { if (++c.steps > c.max) throw rt('this ran for too long: probably an infinite loop. Check the loop condition and the exit (break / return).', line, 'loop'); }
function* ex(s, env, c) {
  step(c, s.line); c.line = s.line;
  switch (s.t) {
    case 'expr': yield* ev(s.e, env, c); return;
    case 'decl': for (const d of s.vars) {
      const int = isIntTy(s.base), slot = { v: 0, int, ty: s.base, ptr: d.ptr, esz: sizeOf({ base: s.base, ptr: Math.max(0, d.ptr - 1) }) };
      if (d.dims.length) {
        const dims = []; for (const e of d.dims) dims.push(e ? yield* ev(e, env, c) : (d.init && d.init.items ? d.init.items.length : 0));
        const tot = dims.reduce((a, b) => a * b, 1); let m;
        if (s.shared) { if (c.side !== 'dev') throw rt('__shared__ only exists inside a kernel', s.line); m = c.shared[d.n] || (c.shared[d.n] = new Mem(tot, s.base, { dev: true })); }
        else m = new Mem(tot, s.base, { dev: c.side === 'dev' });
        if (d.init && d.init.t === 'list') { let k = 0; for (const it of d.init.items) m.d[k++] = yield* ev(it, env, c); }
        slot.v = new Ptr(m, 0, dims); slot.arr = true;
      } else if (d.init) { const v = yield* ev(d.init, env, c); if (v instanceof Ptr && v.m.raw && d.ptr) v.m.fit(slot.esz, d.ptr === 1 ? s.base : null); slot.v = int && !d.ptr && typeof v === 'number' ? Math.trunc(v) : v; }
      else if (/^(MPI_Status|MPI_Request|cudaEvent_t)$/.test(s.base)) slot.v = { obj: s.base };
      env.v[d.n] = slot;
    } return;
    case 'if': if (truth(yield* ev(s.c, env, c))) return yield* ex(s.a, env, c); else if (s.b) return yield* ex(s.b, env, c); return;
    case 'while': while (truth(yield* ev(s.c, env, c))) { const r = yield* ex(s.body, env, c); if (r) { if (r.brk) break; if ('ret' in r) return r; } if (c.side === 'dev') yield TICK; step(c, s.line); } return;
    case 'for': { const e = mkEnv(env); if (s.init) yield* ex(s.init, e, c); while (!s.c || truth(yield* ev(s.c, e, c))) { const r = yield* ex(s.body, e, c); if (r) { if (r.brk) break; if ('ret' in r) return r; } if (s.st) yield* ev(s.st, e, c); if (c.side === 'dev') yield TICK; step(c, s.line); } return; }
    case 'forin': { const it = yield* ev(s.it, env, c); if (!Array.isArray(it) && typeof it !== 'string') throw rt('for ... in needs a list or range(...)', s.line);
      for (const x of it) { if (s.v.length === 1) (env.v[s.v[0]] || (env.v[s.v[0]] = {})).v = x; else s.v.forEach((nm, k) => { (env.v[nm] || (env.v[nm] = {})).v = x[k]; }); const r = yield* ex(s.body, env, c); if (r) { if (r.brk) break; if ('ret' in r) return r; } step(c, s.line); } return; }
    case 'block': return yield* exBlock(s.body, c.py ? env : mkEnv(env), c);
    case 'ret': return { ret: s.e ? yield* ev(s.e, env, c) : null };
    case 'brk': return { brk: 1 }; case 'cont': return { cont: 1 };
    case 'fn': env.v[s.n] = { v: { fn: s, env } }; return;
    case 'pass': return;
  }
}
function* exBlock(body, env, c) { for (const s of body) { const r = yield* ex(s, env, c); if (r) return r; } }
function drive(g) { for (;;) { const r = g.next(); if (r.done) return r.value; } }

/* ───────────── shared C runtime ───────────── */
function repr(v, top) {
  if (v === null || v === undefined) return 'None'; if (v === true) return 'True'; if (v === false) return 'False';
  if (typeof v === 'string') return top ? v : `'${v}'`;
  if (typeof v === 'number') return Number.isInteger(v) ? String(v) : String(+v.toPrecision(12));
  if (Array.isArray(v)) return (v.tup ? '(' : '[') + v.map(x => repr(x)).join(', ') + (v.tup ? ')' : ']');
  if (v instanceof Map) return '{' + [...v].map(([k, x]) => repr(k) + ': ' + repr(x)).join(', ') + '}';
  if (v instanceof QC) return `<QuantumCircuit ${v.n} qubits>`;
  return '<object>';
}
function fmt(f, a) { let k = 0; return String(f).replace(/%(-?\d*)(?:\.(\d+))?(?:ll|l|h|z)?([dicufegsx%])/g, (m, w, pr, t) => { if (t === '%') return '%'; let v = a[k++]; let s = t === 's' ? String(v) : t === 'c' ? String.fromCharCode(v) : /[fe]/.test(t) ? (+v).toFixed(pr === undefined ? 6 : +pr) : t === 'g' ? String(+(+v).toPrecision(6)) : t === 'x' ? Math.trunc(v).toString(16) : String(Math.trunc(v)); const W = Math.abs(+w || 0); return w && w[0] === '-' ? s.padEnd(W) : s.padStart(W); }); }
function cBase(c) {
  let seed = 12345;
  return {
    NULL: 0, RAND_MAX: 2147483647, EXIT_SUCCESS: 0, EXIT_FAILURE: 1, M_PI: Math.PI,
    printf(a) { c.out(fmt(a[0], a.slice(1))); return 0; },
    malloc(a, k, line) { if (!(a[0] > 0)) throw rt('malloc needs a positive number of BYTES (n * sizeof(type))', line); return new Ptr(new Mem(Math.floor(a[0] / 4), null, { raw: a[0] }), 0); },
    free(a) { if (a[0] instanceof Ptr) a[0].m.hfreed = true; return 0; },
    sqrt: a => Math.sqrt(a[0]), sqrtl: a => Math.sqrt(a[0]), sqrtf: a => Math.sqrt(a[0]), ceil: a => Math.ceil(a[0]), floor: a => Math.floor(a[0]),
    fabs: a => Math.abs(a[0]), abs: a => Math.abs(a[0]), llroundl: a => Math.round(a[0]), llround: a => Math.round(a[0]), lround: a => Math.round(a[0]), round: a => Math.round(a[0]),
    pow: a => Math.pow(a[0], a[1]), random: () => (seed = (seed * 1103515245 + 12345) % 2147483648), rand: () => (seed = (seed * 1103515245 + 12345) % 2147483648), srand: () => 0,
    exit(a, k, line) { throw rt('exit', line, 'exit'); },
  };
}
function cSetup(prog, c) {
  const g = mkEnv(null); c.F = {};
  for (const [n, e] of prog.defs) g.v[n] = { v: drive(ev(e, g, c)), int: ity(e, g) };
  for (const n in prog.fns) c.F[n] = { fn: prog.fns[n], env: g };
  for (const s of prog.globals) drive(ex(s, g, c));
  return g;
}
const ptrVals = v => v instanceof Ptr ? v.m.d ? v.m.d.slice(v.o) : [v.m.get(0)] : v;
/* argument-position validator: turns a wrong call into a lesson */
function mkSig(SIG) {
  const what = { p: 'an address (&x or an array name)', n: 'a number', t: 'an MPI datatype (MPI_INT ...)', c: 'the communicator MPI_COMM_WORLD', o: 'an operation (MPI_SUM, MPI_MAX ...)', k: 'a copy direction (cudaMemcpyHostToDevice ...)' };
  return function (name, args, line) {
    const s = SIG[name]; if (!s) return; const names = s[0] ? s[0].split(',') : [], kinds = s[1], opt = s[2] || 0;
    if (args.length > names.length || args.length < names.length - opt) throw rt(`${name} takes ${names.length} arguments: ${name}(${names.join(', ')}). You gave ${args.length}.`, line, 'args');
    args.forEach((a, i) => {
      const k = kinds[i]; let ok = true;
      if (k === 'p') ok = a instanceof Ptr; else if (k === 'P') ok = a instanceof Ptr || a === 0; else if (k === 'n') ok = typeof a === 'number';
      else if (k === 't') ok = typeof a === 'string' && a in MPIT; else if (k === 'c') ok = a && a.comm; else if (k === 'o') ok = typeof a === 'string' && /^(sum|max|min|prod)$/.test(a); else if (k === 'k') ok = /^(h2d|d2h|d2d)$/.test(a);
      if (!ok) throw rt(`${name}: argument ${i + 1} (${names[i]}) must be ${what[k.toLowerCase()]}. Order: ${name}(${names.join(', ')}).`, line, 'args');
    });
  };
}

/* ───────────── MPI simulator ───────────── */
const MPIT = { int: 1, long: 1, 'long long': 1, float: 1, double: 1, char: 1 };
const MPISIG = {
  MPI_Init: ['&argc,&argv', 'aa'], MPI_Finalize: ['', ''], MPI_Comm_rank: ['comm,&rank', 'cp'], MPI_Comm_size: ['comm,&size', 'cp'],
  MPI_Send: ['buf,count,type,dest,tag,comm', 'pntnnc'], MPI_Recv: ['buf,count,type,source,tag,comm,status', 'pntnnca'],
  MPI_Sendrecv: ['sendbuf,sendcount,sendtype,dest,sendtag,recvbuf,recvcount,recvtype,source,recvtag,comm,status', 'pntnnpntnnca'],
  MPI_Isend: ['buf,count,type,dest,tag,comm,&request', 'pntnncp'], MPI_Irecv: ['buf,count,type,source,tag,comm,&request', 'pntnncp'], MPI_Wait: ['&request,status', 'pa'],
  MPI_Bcast: ['buf,count,type,root,comm', 'pntnc'], MPI_Scatter: ['sendbuf,sendcount,sendtype,recvbuf,recvcount,recvtype,root,comm', 'Pntpntnc'],
  MPI_Gather: ['sendbuf,sendcount,sendtype,recvbuf,recvcount,recvtype,root,comm', 'pntPntnc'],
  MPI_Scatterv: ['sendbuf,sendcounts,displs,sendtype,recvbuf,recvcount,recvtype,root,comm', 'Ppptpntnc'], MPI_Gatherv: ['sendbuf,sendcount,sendtype,recvbuf,recvcounts,displs,recvtype,root,comm', 'pntPpptnc'],
  MPI_Reduce: ['sendbuf,recvbuf,count,type,op,root,comm', 'pPntonc'], MPI_Allreduce: ['sendbuf,recvbuf,count,type,op,comm', 'ppntoc'],
  MPI_Barrier: ['comm', 'c'], MPI_Wtime: ['', ''], MPI_Abort: ['comm,errorcode', 'cn'],
};
function runMPI(prog, o = {}) {
  const np = o.np || 4, W = { np, q: [], colls: [], sends: 0, ver: 0, out: [] }, procs = [];
  if (!prog.fns.main) throw rt('there is no main() function', 1);
  const tchk = (p, ty, name, line) => { if (p instanceof Ptr && p.m.ty && p.m.ty !== ty && !(p.m.ty === 'char' || ty === 'char')) throw rt(`${name}: the buffer holds '${p.m.ty}' values but the datatype says MPI_${ty.toUpperCase().replace(' ', '_')}. They must match.`, line, 'type'); };
  const rd = (p, k, n) => { const a = []; for (let i = 0; i < n; i++) a.push(p.m.get(p.o + k + i)); return a; };
  const wr = (p, k, vals) => vals.forEach((v, i) => p.m.set(p.o + k + i, v));
  const on = (c, name, line) => { if (c.mpi !== 'on') throw rt(c.mpi === 'pre' ? `${name} is called before MPI_Init. MPI_Init must be the first MPI call.` : `${name} is called after MPI_Finalize. Nothing MPI may come after it.`, line, 'state'); };
  const rk = (c, r, name, what, line) => { if (!(r >= 0 && r < np) || !Number.isInteger(r)) throw rt(`${name}: ${what} rank ${r} does not exist (ranks are 0..${np - 1})`, line); };
  function* recvInto(c, buf, count, ty, src, tag, st, line, name) {
    for (;;) {
      const k = W.q.findIndex(m => m.dest === c.rank && !m.taken && (src === -1 || m.src === src) && (tag === -1 || m.tag === tag));
      if (k >= 0) { const m = W.q[k]; if (m.data.length > count) throw rt(`${name}: the message has ${m.data.length} elements but the receive count is ${count}`, line); m.taken = true; W.q.splice(k, 1); W.ver++; wr(buf, 0, m.data); if (st && st.obj) { st.MPI_SOURCE = m.src; st.MPI_TAG = m.tag; } return; }
      yield { wait: `${name}(from rank ${src === -1 ? 'ANY' : src}, tag ${tag === -1 ? 'ANY' : tag})`, line };
    }
  }
  function* send(c, a, line, name, sync) {
    on(c, name, line); const [buf, count, ty, dest, tag] = a; rk(c, dest, name, 'destination', line); tchk(buf, ty, name, line);
    const m = { src: c.rank, dest, tag, data: rd(buf, 0, count), taken: false }; W.q.push(m); W.sends++; W.ver++;
    if (sync) while (!m.taken) yield { wait: `${name}(to rank ${dest}, tag ${tag}): nobody is receiving it`, line };
  }
  function* coll(c, name, a, line) {
    on(c, name, line); const k = c.ck++, e = W.colls[k] || (W.colls[k] = { name, parts: [], n: 0, done: false });
    if (e.name !== name) throw rt(`collective mismatch: rank ${c.rank} calls ${name} while another rank is in ${e.name}. Every rank must call the same collectives in the same order.`, line);
    e.parts[c.rank] = a; e.n++; W.ver++;
    while (e.n < np) yield { wait: `${name}: waiting for ALL ranks to call it (${e.n}/${np} arrived)`, line };
    if (!e.done) { e.done = true; W.ver++; try { perform(name, e.parts, line); } catch (x) { if (x.kind === 'oob') throw rt(`${name}: ${x.message}. ` + (/Scatter$|Gather$/.test(name) ? 'Remember: the count is PER RANK, and the root buffer must hold count x P elements.' : 'Check counts and buffer sizes.'), line, 'oob'); throw x; } }
  }
  function perform(name, parts, line) {
    const P0 = parts[0], rootOf = i => { const r = P0[i]; parts.forEach(p => { if (p[i] !== r) throw rt(`${name}: ranks disagree on the root (${r} vs ${p[i]})`, line); }); rk(null, r, name, 'root', line); return r; };
    const needBuf = (p, what, r) => { if (!(p instanceof Ptr)) throw rt(`${name}: rank ${r} passed NULL as ${what} but that buffer is needed there`, line); return p; };
    if (name === 'MPI_Bcast') { const r = rootOf(3), v = rd(P0 === parts[r] ? P0[0] : parts[r][0], 0, parts[r][1]); parts.forEach((p, i) => { tchk(p[0], p[2], name, line); if (i !== r) wr(p[0], 0, v); }); }
    else if (name === 'MPI_Scatter') { const r = rootOf(6), R = parts[r], sb = needBuf(R[0], 'the send buffer', r); tchk(sb, R[2], name, line); parts.forEach((p, i) => { tchk(p[3], p[5], name, line); if (p[4] < R[1]) throw rt(`${name}: each rank is sent ${R[1]} elements but the receive count is ${p[4]}. The send count is PER RANK (total / P), not the total.`, line); wr(p[3], 0, rd(sb, i * R[1], R[1])); }); }
    else if (name === 'MPI_Gather') { const r = rootOf(6), R = parts[r], rb = needBuf(R[3], 'the receive buffer', r); parts.forEach((p, i) => { tchk(p[0], p[2], name, line); wr(rb, i * R[4], rd(p[0], 0, p[1])); }); }
    else if (name === 'MPI_Scatterv') { const r = rootOf(7), R = parts[r], sb = needBuf(R[0], 'the send buffer', r), cn = rd(R[1], 0, np), ds = rd(R[2], 0, np); parts.forEach((p, i) => { if (p[5] !== cn[i]) throw rt(`${name}: rank ${i} asks for recvcount ${p[5]} but sendcounts[${i}] is ${cn[i]}. Use counts[rank].`, line); wr(p[4], 0, rd(sb, ds[i], cn[i])); }); }
    else if (name === 'MPI_Gatherv') { const r = rootOf(7), R = parts[r], rb = needBuf(R[3], 'the receive buffer', r), cn = rd(R[4], 0, np), ds = rd(R[5], 0, np); parts.forEach((p, i) => wr(rb, ds[i], rd(p[0], 0, cn[i]))); }
    else if (name === 'MPI_Reduce' || name === 'MPI_Allreduce') {
      const all = name === 'MPI_Allreduce', n = P0[2], op = P0[4], f = { sum: (a, b) => a + b, max: Math.max, min: Math.min, prod: (a, b) => a * b }[op];
      parts.forEach(p => { tchk(p[0], p[3], name, line); if (p[0].m === p[1].m && p[0].o === p[1].o) throw rt(`${name}: sendbuf and recvbuf are the same variable. Use two different variables.`, line); });
      const acc = rd(P0[0], 0, n); for (let i = 1; i < np; i++) rd(parts[i][0], 0, n).forEach((v, k) => { acc[k] = f(acc[k], v); });
      if (all) parts.forEach(p => { tchk(p[1], p[3], name, line); wr(p[1], 0, acc); }); else { const r = rootOf(5); tchk(parts[r][1], parts[r][3], name, line); wr(needBuf(parts[r][1], 'the result buffer', r), 0, acc); }
    }
  }
  const sig = mkSig(MPISIG);
  for (let r = 0; r < np; r++) {
    const c = { py: false, side: null, steps: 0, max: o.max || 4e5, depth: 0, rank: r, mpi: 'pre', ck: 0, out: s => W.out.push(s), sig };
    c.B = Object.assign(cBase(c), {
      MPI_COMM_WORLD: { comm: 1 }, MPI_INT: 'int', MPI_LONG: 'long', MPI_LONG_LONG: 'long long', MPI_FLOAT: 'float', MPI_DOUBLE: 'double', MPI_CHAR: 'char',
      MPI_SUM: 'sum', MPI_MAX: 'max', MPI_MIN: 'min', MPI_PROD: 'prod', MPI_STATUS_IGNORE: 0, MPI_ANY_SOURCE: -1, MPI_ANY_TAG: -1,
      MPI_Init(a, k, line) { if (c.mpi !== 'pre') throw rt('MPI_Init is called twice', line); c.mpi = 'on'; return 0; },
      MPI_Finalize(a, k, line) { on(c, 'MPI_Finalize', line); c.mpi = 'fin'; return 0; },
      MPI_Comm_rank(a, k, line) { on(c, 'MPI_Comm_rank', line); wr(a[1], 0, [r]); return 0; },
      MPI_Comm_size(a, k, line) { on(c, 'MPI_Comm_size', line); wr(a[1], 0, [np]); return 0; },
      MPI_Send(a, k, line) { return send(c, a, line, 'MPI_Send', o.sync); },
      MPI_Recv(a, k, line) { on(c, 'MPI_Recv', line); tchk(a[0], a[2], 'MPI_Recv', line); if (a[3] !== -1) rk(c, a[3], 'MPI_Recv', 'source', line); return recvInto(c, a[0], a[1], a[2], a[3], a[4], a[6] instanceof Ptr ? a[6].m.get(a[6].o) : null, line, 'MPI_Recv'); },
      *MPI_Sendrecv(a, k, line) { yield* send(c, a.slice(0, 5), line, 'MPI_Sendrecv', false); yield* recvInto(c, a[5], a[6], a[7], a[8], a[9], a[11], line, 'MPI_Sendrecv'); return 0; },
      *MPI_Isend(a, k, line) { yield* send(c, a, line, 'MPI_Isend', false); wr(a[6], 0, [{ req: 'send', done: true }]); return 0; },
      MPI_Irecv(a, k, line) { on(c, 'MPI_Irecv', line); wr(a[6], 0, [{ req: 'recv', a }]); return 0; },
      *MPI_Wait(a, k, line) { const q = a[0].m.get(a[0].o); if (!q || !q.req) throw rt('MPI_Wait: this request was never started by MPI_Isend / MPI_Irecv', line); if (q.req === 'recv' && !q.done) { yield* recvInto(c, q.a[0], q.a[1], q.a[2], q.a[3], q.a[4], null, line, 'MPI_Wait(Irecv)'); q.done = true; } return 0; },
      MPI_Bcast(a, k, line) { return coll(c, 'MPI_Bcast', a, line); }, MPI_Scatter(a, k, line) { return coll(c, 'MPI_Scatter', a, line); }, MPI_Gather(a, k, line) { return coll(c, 'MPI_Gather', a, line); },
      MPI_Scatterv(a, k, line) { return coll(c, 'MPI_Scatterv', a, line); }, MPI_Gatherv(a, k, line) { return coll(c, 'MPI_Gatherv', a, line); }, MPI_Reduce(a, k, line) { return coll(c, 'MPI_Reduce', a, line); },
      MPI_Allreduce(a, k, line) { if (a.length === 7) a.splice(5, 1); return coll(c, 'MPI_Allreduce', a, line); }, MPI_Barrier(a, k, line) { return coll(c, 'MPI_Barrier', a, line); },
      MPI_Wtime: () => c.steps * 1e-6, MPI_Abort(a, k, line) { throw rt(`MPI_Abort called by rank ${r} (code ${a[1]})`, line, 'abort'); },
    });
    MPISIG.MPI_Allreduce[2] = 0; if (c.B) c.sig = (name, args, line) => { if (name === 'MPI_Allreduce' && args.length === 7) return; sig(name, args, line); };
    const g = cSetup(prog, c);
    procs.push({ c, gen: callFn(c.F.main, [1, 0].slice(0, prog.fns.main.params.length), null, c, 1), done: false, w: null });
  }
  for (;;) {
    const alive = procs.filter(p => !p.done); if (!alive.length) break;
    const v0 = W.ver; let moved = false;
    for (const p of alive) {
      let r; try { r = p.gen.next(); } catch (x) { if (x.kind === 'exit') { p.done = true; continue; } x.message = `rank ${p.c.rank}: ` + x.message; x.out = W.out; throw x; }
      if (r.done) { p.done = true; moved = true; W.ver++; if (p.c.mpi === 'on') { const e = rt(`rank ${p.c.rank} finished without calling MPI_Finalize()`, 0, 'state'); e.out = W.out; throw e; } }
      else p.w = r.value;
    }
    if (!moved && W.ver === v0) {
      const st = procs.filter(p => !p.done), e = rt('DEADLOCK: every remaining rank is waiting and nobody can move.\n' + st.map(p => `  rank ${p.c.rank} is stuck in ${p.w.wait} (line ${p.w.line})`).slice(0, 6).join('\n'), st[0].w.line, 'deadlock'); e.out = W.out; e.raw = true; throw e;
    }
  }
  return { out: W.out, sends: W.sends, envs: procs.map(p => p.c.mainEnv), np, ctxs: procs.map(p => p.c) };
}

/* ───────────── CUDA simulator ───────────── */
const CUDASIG = {
  cudaMalloc: ['(void**)&devPtr,bytes', 'pn'], cudaFree: ['devPtr', 'p'], cudaMemcpy: ['dst,src,bytes,kind', 'ppnk'], cudaMemset: ['devPtr,value,bytes', 'pnn'],
  cudaEventCreate: ['&event', 'p'], cudaEventRecord: ['event,stream', 'an', 1], cudaEventSynchronize: ['event', 'a'], cudaEventElapsedTime: ['&ms,start,stop', 'paa'], cudaEventDestroy: ['event', 'a'],
  cudaDeviceSynchronize: ['', ''], atomicAdd: ['address,val', 'pn'], atomicCAS: ['address,compare,val', 'pnn'], atomicMax: ['address,val', 'pn'], atomicMin: ['address,val', 'pn'], __syncthreads: ['', ''],
};
function runCUDA(prog, o = {}) {
  if (!prog.fns.main) throw rt('there is no main() function', 1);
  const out = [], S = { launches: 0, threads: 0, blocks: 0, allocs: 0, frees: 0, warn: [] }; let tidc = 0;
  const c = { py: false, side: 'host', steps: 0, max: o.max || 6e5, depth: 0, out: s => out.push(s), sig: mkSig(CUDASIG), clock: 0, S };
  const dim = (v, line) => typeof v === 'number' ? { x: v, y: 1, z: 1 } : v && v.dim3 ? v : (() => { throw rt('the launch sizes inside <<< >>> must be numbers or dim3 values', line); })();
  const esz = m => m.ty ? sizeOf({ base: m.ty, ptr: 0 }) : 4;
  const devOnly = (cc, name, line) => { if (cc.side !== 'dev') throw rt(`${name} can only be used inside a kernel (on the GPU)`, line); };
  c.B = Object.assign(cBase(c), {
    cudaMemcpyHostToDevice: 'h2d', cudaMemcpyDeviceToHost: 'd2h', cudaMemcpyDeviceToDevice: 'd2d', cudaSuccess: 0,
    dim3(a) { return { dim3: 1, x: a[0] === undefined ? 1 : a[0], y: a[1] === undefined ? 1 : a[1], z: a[2] === undefined ? 1 : a[2] }; },
    cudaMalloc(a, k, line) { const s = a[0].m; if (!s.slot || !s.s.ptr) throw rt('cudaMalloc: argument 1 must be the ADDRESS of a pointer variable: (void**)&devPtr', line, 'args'); if (!(a[1] > 0)) throw rt('cudaMalloc: argument 2 is the size in BYTES and must be positive', line); const m = new Mem(0, null, { dev: true, raw: a[1] }); m.fit(s.s.esz, s.s.ptr === 1 ? s.s.ty : null); m.bytes = a[1]; s.s.v = new Ptr(m, 0); S.allocs++; return 0; },
    cudaFree(a, k, line) { if (!a[0].m.dev) throw rt('cudaFree: this is a host pointer. Use free() for malloc memory and cudaFree() for cudaMalloc memory.', line); if (a[0].m.freed) throw rt('cudaFree: this memory was already freed', line); a[0].m.freed = true; S.frees++; return 0; },
    cudaMemcpy(a, k, line) {
      const [d, s, bytes, kind] = a, want = { h2d: [true, false], d2h: [false, true], d2d: [true, true] }[kind], nm = { h2d: 'HostToDevice', d2h: 'DeviceToHost', d2d: 'DeviceToDevice' }[kind];
      if (d.m.dev !== want[0] || s.m.dev !== want[1]) throw rt(`cudaMemcpy: the kind says ${nm} but dst is a ${d.m.dev ? 'DEVICE' : 'HOST'} pointer and src is a ${s.m.dev ? 'DEVICE' : 'HOST'} pointer. Order is (dst, src, bytes, kind): destination FIRST.`, line, 'args');
      const n = bytes / esz(d.m); if (!Number.isInteger(n)) throw rt('cudaMemcpy: the size is in BYTES: write N * sizeof(type)', line);
      if (n > d.m.len - d.o || n > s.m.len - s.o) throw rt(`cudaMemcpy: copying ${bytes} bytes overflows a buffer of ${Math.min(d.m.len, s.m.len) * esz(d.m)} bytes`, line, 'oob');
      if (n < Math.min(d.m.len, s.m.len)) S.warn.push(`cudaMemcpy on line ${line} copies only ${n} of ${Math.min(d.m.len, s.m.len)} elements: the size is in BYTES (N * sizeof(type)).`);
      for (let i = 0; i < n; i++) d.m.set(d.o + i, s.m.get(s.o + i)); return 0;
    },
    cudaMemset(a, k, line) { if (!a[0].m.dev) throw rt('cudaMemset works on device memory', line); const n = Math.min(a[0].m.len, Math.floor(a[2] / esz(a[0].m))); for (let i = 0; i < n; i++) a[0].m.set(i, a[1]); return 0; },
    cudaDeviceSynchronize() { S.synced = true; return 0; }, cudaGetLastError: () => c.lastErr || 0, cudaGetErrorString: () => 'invalid configuration argument',
    cudaEventCreate(a) { a[0].m.set(a[0].o, { ev: 1, t: null }); return 0; }, cudaEventDestroy: () => 0,
    cudaEventRecord(a, k, line) { if (!a[0] || !a[0].ev) throw rt('cudaEventRecord: create the event first with cudaEventCreate(&event)', line); a[0].t = c.clock; a[0].sync = false; return 0; },
    cudaEventSynchronize(a, k, line) { if (!a[0] || a[0].t === null) throw rt('cudaEventSynchronize: this event was never recorded', line); a[0].sync = true; return 0; },
    cudaEventElapsedTime(a, k, line) { const [p, s, e] = a; if (!s || !e || s.t === null || e.t === null) throw rt('cudaEventElapsedTime(&ms, start, stop): both events must be recorded first', line); if (!e.sync) S.warn.push('cudaEventElapsedTime was read without cudaEventSynchronize(stop): the launch is asynchronous, so the time is meaningless.'); if (e.t < s.t) throw rt('cudaEventElapsedTime: order is (&ms, start, stop), start comes first', line); p.m.set(p.o, e.t - s.t); S.ms = e.t - s.t; return 0; },
    atomicAdd(a, k, line, cc) { devOnly(cc, 'atomicAdd', line); cc.atomic = true; const o = a[0].m.get(a[0].o, cc, line); a[0].m.set(a[0].o, o + a[1], cc, line); cc.atomic = false; return o; },
    atomicCAS(a, k, line, cc) { devOnly(cc, 'atomicCAS', line); cc.atomic = true; const o = a[0].m.get(a[0].o, cc, line); if (o === a[1]) a[0].m.set(a[0].o, a[2], cc, line); cc.atomic = false; return o; },
    atomicMax(a, k, line, cc) { devOnly(cc, 'atomicMax', line); cc.atomic = true; const o = a[0].m.get(a[0].o, cc, line); a[0].m.set(a[0].o, Math.max(o, a[1]), cc, line); cc.atomic = false; return o; },
    atomicMin(a, k, line, cc) { devOnly(cc, 'atomicMin', line); cc.atomic = true; const o = a[0].m.get(a[0].o, cc, line); a[0].m.set(a[0].o, Math.min(o, a[1]), cc, line); cc.atomic = false; return o; },
    *__syncthreads(a, k, line, cc) { devOnly(cc, '__syncthreads', line); yield { sync: 1 }; return 0; },
  });
  c.launch = function* (n, env, cc) {
    if (cc.side === 'dev') throw rt('a kernel cannot launch another kernel here', n.line);
    const name = n.f.n, f = c.F[name]; if (!f) throw rt(`unknown kernel '${name}'`, n.line);
    if (!f.fn.quals.includes('__global__')) throw rt(`'${name}' is launched with <<< >>> but is not declared __global__`, n.line);
    if (n.cfg.length < 2) throw rt('a launch needs two sizes: kernel<<<blocks, threadsPerBlock>>>(args)', n.line);
    const grid = dim(yield* ev(n.cfg[0], env, c), n.line), blk = dim(yield* ev(n.cfg[1], env, c), n.line), args = [];
    for (const a of n.args) args.push(yield* ev(a, env, c));
    args.forEach((a, i) => { if (a instanceof Ptr && !a.m.dev) throw rt(`argument ${i + 1} of the launch is a HOST pointer. The GPU cannot read CPU memory: pass the device pointer filled by cudaMalloc.`, n.line, 'side'); });
    S.launches++; const tpb = blk.x * blk.y * blk.z, nb = grid.x * grid.y * grid.z;
    if (!(tpb >= 1 && nb >= 1) || [grid.x, grid.y, grid.z, blk.x, blk.y, blk.z].some(v => !Number.isInteger(v))) { c.lastErr = 1; throw rt(`the launch <<<${nb} blocks, ${tpb} threads>>> is empty or fractional: nothing runs. Blocks must be ceil(N / T): (N + T - 1) / T.`, n.line, 'launch'); }
    if (tpb > 1024) { c.lastErr = 1; throw rt(`${tpb} threads in one block: the limit is 1024, so this launch fails silently and the kernel never runs. Use more blocks.`, n.line, 'launch'); }
    if (tpb * nb > 20000) throw rt('this simulator caps a launch at 20000 threads: use the small N of the exercise', n.line);
    S.threads += tpb * nb; S.blocks += nb; S.grid = grid; S.block = blk;
    const L = { w: new Map(), race: null };
    for (let bz = 0; bz < grid.z; bz++) for (let by = 0; by < grid.y; by++) for (let bx = 0; bx < grid.x; bx++) {
      const shared = {}, ths = [];
      for (let tz = 0; tz < blk.z; tz++) for (let ty = 0; ty < blk.y; ty++) for (let tx = 0; tx < blk.x; tx++) {
        const tc = Object.create(c); tc.side = 'dev'; tc.shared = shared; tc.tid = tidc++; tc.L = L; tc.depth = 0; tc.steps = 0; tc.max = 60000; tc.atomic = false;
        tc.B = Object.create(c.B); tc.B.blockIdx = { x: bx, y: by, z: bz }; tc.B.threadIdx = { x: tx, y: ty, z: tz }; tc.B.blockDim = blk; tc.B.gridDim = grid;
        ths.push({ gen: callFn(f, args, null, tc, n.line), tc, done: false, bar: false });
      }
      for (let guard = 0; ; guard++) {
        const alive = ths.filter(t => !t.done); if (!alive.length) break;
        if (alive.every(t => t.bar)) alive.forEach(t => { t.bar = false; });
        for (const t of alive) { if (t.bar) continue; let r; try { r = t.gen.next(); } catch (x) { x.message = `kernel ${name}, block ${bx}${grid.y > 1 ? ',' + by : ''} thread ${t.tc.B.threadIdx.x}: ` + x.message; throw x; } if (r.done) t.done = true; else if (r.value.sync) t.bar = true; c.clock += 0.0005; }
        if (guard > 200000) throw rt('the kernel never finishes', n.line, 'loop');
      }
    }
    if (L.race) throw rt(`RACE CONDITION in kernel ${name}: two different threads wrote the same memory cell with a plain write. Updates get lost. Use atomicAdd / atomicCAS, or make each thread write its own cell.`, L.race.line, 'race');
    return 0;
  };
  const g = cSetup(prog, c); c.g = g;
  try { drive(callFn(c.F.main, [], null, c, 1)); } catch (x) { if (x.kind !== 'exit') { x.out = out; throw x; } }
  S.leaks = S.allocs - S.frees;
  return { out, envs: [c.mainEnv], S, c };
}

/* ───────────── Python + Qiskit simulator ───────────── */
class QC {
  constructor(nq, nc) { this.n = nq; this.nc = nc; const N = 1 << nq; this.re = new Float64Array(N); this.im = new Float64Array(N); this.re[0] = 1; this.meas = new Map(); this.ops = [];
    this.methods = 'h x y z s t cx cz ccx mcx measure barrier';
    const one = (nm, m) => (a, k, line) => { this.need(nm, a, 1, line); for (const q of this.qs(a[0], line)) { this.u(q, m); this.ops.push([nm.toUpperCase(), q]); } return null; };
    const r = Math.SQRT1_2;
    this.h = one('h', [[r, 0], [r, 0], [r, 0], [-r, 0]]); this.x = one('x', [[0, 0], [1, 0], [1, 0], [0, 0]]); this.y = one('y', [[0, 0], [0, -1], [0, 1], [0, 0]]);
    this.z = one('z', [[1, 0], [0, 0], [0, 0], [-1, 0]]); this.s = one('s', [[1, 0], [0, 0], [0, 0], [0, 1]]); this.t = one('t', [[1, 0], [0, 0], [0, 0], [r, r]]);
    this.i = this.id = (a, k, line) => { this.qs(a[0], line); return null; };
    this.cx = this.cnot = (a, k, line) => { this.need('cx', a, 2, line, 'control, target'); this.ctrl([this.q1(a[0], line)], this.q1(a[1], line), false, line); this.ops.push(['cx', a[0], a[1]]); return null; };
    this.cz = (a, k, line) => { this.need('cz', a, 2, line, 'control, target'); this.ctrl([this.q1(a[0], line)], this.q1(a[1], line), true, line); this.ops.push(['cz', a[0], a[1]]); return null; };
    this.ccx = this.toffoli = (a, k, line) => { this.need('ccx', a, 3, line, 'control1, control2, target'); this.ctrl([this.q1(a[0], line), this.q1(a[1], line)], this.q1(a[2], line), false, line); this.ops.push(['ccx', a[0], a[1], a[2]]); return null; };
    this.mcx = (a, k, line) => { this.need('mcx', a, 2, line, '[controls], target'); this.ctrl(this.qs(a[0], line), this.q1(a[1], line), false, line); this.ops.push(['mcx', ...this.qs(a[0], line), a[1]]); return null; };
    this.barrier = () => { this.ops.push(['|']); return null; }; this.draw = () => '<circuit drawing>';
    this.measure = (a, k, line) => { this.need('measure', a, 2, line, 'qubit, classical_bit'); const q = this.qs(a[0], line), cb = this.qs(a[1], line, true); if (q.length !== cb.length) throw rt('measure: give as many classical bits as qubits', line); q.forEach((qq, i) => { this.meas.set(cb[i], qq); this.ops.push(['M', qq]); }); return null; };
    this.measure_all = () => { for (let q = 0; q < this.n; q++) { this.meas.set(q, q); this.ops.push(['M', q]); } this.nc = Math.max(this.nc, this.n); return null; };
  }
  need(nm, a, n, line, names) { if (a.length !== n) throw rt(`qc.${nm}() takes ${n} argument${n > 1 ? 's' : ''}${names ? ' (' + names + ')' : ' (the qubit index)'}, you gave ${a.length}`, line, 'args'); }
  q1(q, line) { if (!Number.isInteger(q) || q < 0 || q >= this.n) throw rt(`qubit ${repr(q)} does not exist: this circuit has qubits 0..${this.n - 1}`, line, 'args'); return q; }
  qs(v, line, cl) { if (v && v.reg) v = [...Array(v.n).keys()]; const a = Array.isArray(v) ? v : [v]; if (cl) { a.forEach(b => { if (!Number.isInteger(b) || b < 0 || b >= this.nc) throw rt(`classical bit ${repr(b)} does not exist: this circuit has ${this.nc} classical bit(s)`, line, 'args'); }); return a; } return a.map(q => this.q1(q, line)); }
  u(q, m) { const b = 1 << q, N = 1 << this.n, { re, im } = this; for (let i = 0; i < N; i++) if (!(i & b)) { const j = i | b, ar = re[i], ai = im[i], br = re[j], bi = im[j]; re[i] = m[0][0] * ar - m[0][1] * ai + m[1][0] * br - m[1][1] * bi; im[i] = m[0][0] * ai + m[0][1] * ar + m[1][0] * bi + m[1][1] * br; re[j] = m[2][0] * ar - m[2][1] * ai + m[3][0] * br - m[3][1] * bi; im[j] = m[2][0] * ai + m[2][1] * ar + m[3][0] * bi + m[3][1] * br; } }
  ctrl(cs, t, phase, line) { if (cs.includes(t)) throw rt('a controlled gate needs different control and target qubits', line, 'args'); let mask = 0; cs.forEach(q => { mask |= 1 << q; }); const b = 1 << t, N = 1 << this.n, { re, im } = this;
    for (let i = 0; i < N; i++) if ((i & mask) === mask && !(i & b)) { const j = i | b; if (phase) { re[j] = -re[j]; im[j] = -im[j]; } else { let x = re[i]; re[i] = re[j]; re[j] = x; x = im[i]; im[i] = im[j]; im[j] = x; } } }
  dist() { const d = {}, N = 1 << this.n, bits = this.meas.size ? [...this.meas.keys()].sort((a, b) => b - a) : null, w = this.meas.size ? Math.max(this.nc, Math.max(...this.meas.keys()) + 1) : this.n;
    for (let i = 0; i < N; i++) { const p = this.re[i] ** 2 + this.im[i] ** 2; if (p < 1e-9) continue; let s = ''; for (let k = w - 1; k >= 0; k--) s += bits ? (this.meas.has(k) ? (i >> this.meas.get(k)) & 1 : 0) : (i >> k) & 1; d[s] = (d[s] || 0) + p; } return d; }
}
function runPy(prog, o = {}) {
  const out = [], c = { py: true, side: null, steps: 0, max: o.max || 8e5, depth: 0, out: s => out.push(s), qcs: [] };
  const num = (v, nm, line) => { if (typeof v !== 'number') throw rt(`${nm}() needs a number`, line); return v; };
  const isq = (a, k, line) => { const v = num(a[0], 'isqrt', line); if (v < 0) throw rt('isqrt() of a negative number', line); let r = Math.floor(Math.sqrt(v)); while (r * r > v) r--; while ((r + 1) * (r + 1) <= v) r++; return r; };
  const gcd = (a) => { let x = Math.abs(a[0]), y = Math.abs(a[1]); while (y) [x, y] = [y, x % y]; return x; };
  const mathm = { pi: Math.PI, sqrt: a => Math.sqrt(a[0]), floor: a => Math.floor(a[0]), ceil: a => Math.ceil(a[0]), isqrt: isq, gcd, asin: a => Math.asin(a[0]), sin: a => Math.sin(a[0]) };
  c.B = Object.assign({}, mathm, {
    math: mathm, print(a) { out.push(a.map(v => repr(v, true)).join(' ')); return null; },
    range(a, k, line) { let [s, e, st] = a.length === 1 ? [0, a[0], 1] : [a[0], a[1], a[2] || 1]; if (!(Math.abs((e - s) / st) < 2e6)) throw rt('range() is too long for this simulator', line); const r = []; for (let i = s; st > 0 ? i < e : i > e; i += st) r.push(i); return r; },
    len: a => a[0] instanceof Map ? a[0].size : a[0].length, int: a => a.length > 1 ? parseInt(a[0], a[1]) : Math.trunc(+a[0]), float: a => +a[0], abs: a => Math.abs(a[0]), str: a => repr(a[0], true), list: a => [...a[0]],
    min: a => Math.min(...(a.length === 1 ? a[0] : a)), max(a, kw) { if (a[0] instanceof Map) { let b = null, bv = -Infinity; for (const [k, v] of a[0]) if (!kw.key || v > bv) { if (!kw.key) { if (b === null || k > b) b = k; } else { b = k; bv = v; } } return b; } return Math.max(...(a.length === 1 ? a[0] : a)); }, sum: a => a[0].reduce((x, y) => x + y, 0), round: a => Math.round(a[0]),
    pow(a) { if (a.length < 3) return Math.pow(a[0], a[1]); let r = 1n, b = BigInt(a[0]) % BigInt(a[2]), e = BigInt(a[1]); const m = BigInt(a[2]); while (e > 0n) { if (e & 1n) r = r * b % m; b = b * b % m; e >>= 1n; } return Number(r); },
    QuantumCircuit(a, k, line) { let nq = a[0], nc = a[1] === undefined ? 0 : a[1]; if (nq && nq.reg) nq = nq.n; if (nc && nc.reg) nc = nc.n; if (!Number.isInteger(nq) || nq < 1 || nq > 10) throw rt('QuantumCircuit(num_qubits, num_classical_bits): the first argument is the number of qubits (1..10 here)', line, 'args'); const q = new QC(nq, nc); c.qcs.push(q); return q; },
    QuantumRegister: a => ({ reg: 'q', n: a[0] }), ClassicalRegister: a => ({ reg: 'c', n: a[0] }),
    AerSimulator: () => ({ methods: 'run', run(a, kw, line) { const qc = a[0]; if (!(qc instanceof QC)) throw rt('simulator.run(qc, shots=...) needs a circuit', line); const shots = kw.shots || a[1] || 1024; return { methods: 'result', result: () => ({ methods: 'get_counts', get_counts() { const m = new Map(); const d = qc.dist(); Object.keys(d).sort().forEach(b => { const n = Math.round(d[b] * shots); if (n) m.set(b, n); }); return m; } }) }; } }),
    transpile: a => a[0], plot_histogram: () => null, plot_bloch_multivector: () => null,
  });
  const g = mkEnv(null); c.g = g;
  try { drive(exBlock(prog.body, g, c)); } catch (x) { x.out = out; throw x; }
  return { out, envs: [g], c, call(name, args) { const s = g.v[name]; if (!s || !s.v || !s.v.fn) throw rt(`the function ${name}() is not defined (keep the required name)`, 1, 'contract'); c.steps = 0; return drive(callFn(s.v, args, null, c, s.v.fn.line)); } };
}

/* ───────────── checker ───────────── */
function walk(n, f) { if (!n || typeof n !== 'object') return; if (Array.isArray(n)) { n.forEach(x => walk(x, f)); return; } if (n.t) f(n); for (const k in n) if (k !== 'line' && typeof n[k] === 'object') walk(n[k], f); }
function callsOf(prog) { const s = new Set(); const f = n => { if (n.t === 'call') s.add(n.f.t === 'id' ? n.f.n : n.f.t === 'mem' ? '.' + n.f.n : '?'); if (n.t === 'launch') s.add('<<<'); if (n.t === 'while' || n.t === 'for' || n.t === 'forin') s.add('loop'); if (n.t === 'fn') n.quals.forEach(q => s.add(q)); if (n.t === 'decl' && n.shared) s.add('__shared__'); }; walk(prog.py ? prog.body : [Object.values(prog.fns), prog.globals], f); return s; }
const near = (a, b) => typeof a === 'number' && typeof b === 'number' ? Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(b)) : a === b;
function same(got, want) { if (Array.isArray(want)) return Array.isArray(got) && got.length >= want.length && want.every((w, i) => same(got[i], w)) && (got.length === want.length || !got.tup); return near(got, want) || (typeof want === 'number' && typeof got === 'boolean' && +got === want); }
const show = v => { const s = repr(v instanceof Ptr ? ptrVals(v) : v); return s.length > 90 ? s.slice(0, 88) + '…' : s; };
function distEq(d, want) { const ks = new Set(Object.keys(d).concat(Object.keys(want))); for (const k of ks) if (Math.abs((d[k] || 0) - (want[k] || 0)) > 0.02) return false; return true; }
const distStr = d => Object.keys(d).sort().map(k => `${k}:${Math.round(d[k] * 100)}%`).join('  ');
function check(lv, code) {
  const log = [], lang = lv.lang, pre = lv.pre || '', off = pre ? pre.split('\n').length - 1 : 0, nUser = code.split('\n').length;
  const full = pre + code + (lv.post ? '\n' + lv.post : ''); let prog, circ = null;
  const adj = l => { if (!l) return null; const u = l - off; return u >= 1 && u <= nUser ? u : null; };
  const fail = (stage, x, pfx) => { const line = adj(x.line); log.push({ k: 'err', stage, t: (pfx || '') + (x.raw ? '' : (line ? `line ${line}: ` : x.line ? (x.line <= off ? '(inside the given code) ' : '(inside the hidden test program) ') : '')) + x.message, line }); };
  try { prog = lang === 'py' ? compilePy(full) : compileC(full); log.push({ k: 'ok', stage: 'SYNTAX', t: 'the code parses: brackets, semicolons and structure are valid' }); }
  catch (x) { if (!(x instanceof Err)) throw x; fail('SYNTAX', x); return { ok: false, log }; }
  const used = callsOf(prog); let ok = true;
  for (const u of lv.uses || []) { const alts = u.split('|'); if (!alts.some(a => used.has(a))) { ok = false; log.push({ k: 'err', stage: 'RULES', t: `this level must use ${alts.join(' or ')}` }); } }
  for (const [u, why] of lv.forbid || []) if (used.has(u)) { ok = false; log.push({ k: 'err', stage: 'RULES', t: `${u} is not allowed here: ${why}` }); }
  if (!ok) return { ok, log };
  if ((lv.uses || []).length) log.push({ k: 'ok', stage: 'RULES', t: 'uses the required instructions: ' + lv.uses.map(u => u.replace('|', ' / ')).join(', ') });
  let term = null;
  for (const T of lv.tests || [{}]) {
    const label = T.label || (lang === 'mpi' ? `mpirun -np ${T.np || 4}` + (T.sync ? ' (large messages: Send waits for its Recv)' : '') : lang === 'cuda' ? 'run on the simulated GPU' : 'python run'); let R;
    try { R = lang === 'mpi' ? runMPI(prog, T) : lang === 'cuda' ? runCUDA(prog, T) : runPy(prog, T); }
    catch (x) { if (!(x instanceof Err)) { log.push({ k: 'err', stage: 'RUN', t: label + ': the simulator hit something it does not support (' + x.message + ')' }); return { ok: false, log, term: x.out }; } fail('RUN', x, label + '\n'); return { ok: false, log, term: x.out }; }
    if (!term) term = R.out; const text = R.out.join(lang === 'py' ? '\n' : ''); R.v = (name, rank) => { const s2 = find(R.envs[rank || 0], name) || (R.c && R.c.g && find(R.c.g, name)); return s2 ? ptrVals(s2.v) : undefined; };
    if (R.S) R.S.warn.forEach(w => log.push({ k: 'warn', stage: 'RUN', t: w }));
    if (lang === 'py' && R.c.qcs.length) circ = R.c.qcs[R.c.qcs.length - 1];
    for (const e of T.expect || []) {
      let pass = false, msg = '', got = '';
      try {
        switch (e[0]) {
          case 'out': pass = new RegExp(e[1], 'm').test(text); msg = e[2] || `output matches /${e[1]}/`; got = pass ? '' : 'printed: ' + (text.trim().split('\n').slice(0, 4).join(' ⏎ ') || '(nothing)'); break;
          case 'lines': { const n = text.split('\n').filter(s => s.trim()).length; pass = n === e[1]; msg = e[2] || `prints ${e[1]} lines`; got = `printed ${n}`; break; }
          case 'sends': pass = R.sends === e[1]; msg = e[2] || `total sends = ${e[1]}`; got = `counted ${R.sends}`; break;
          case 'var': { const env = R.envs[e[3] || 0], s = env && find(env, e[1]) || (R.c && R.c.g && find(R.c.g, e[1])); if (!s) { got = `the variable '${e[1]}' does not exist (keep the required name)`; msg = e[4] || `${e[1]} is correct`; break; } const v = ptrVals(s.v); pass = Array.isArray(e[2]) ? Array.isArray(v) && e[2].every((w, i) => near(v[i], w)) : near(v, e[2]); msg = e[4] || `${e[1]}${lang === 'mpi' ? ' on rank ' + (e[3] || 0) : ''} = ${show(e[2])}`; got = 'got ' + show(Array.isArray(v) && Array.isArray(e[2]) ? v.slice(0, e[2].length) : v); break; }
          case 'ret': { const v = R.call(e[1], e[2]); pass = same(v, e[3]); msg = e[4] || `${e[1]}(${e[2].map(x => repr(x)).join(', ')}) → ${show(e[3])}`; got = 'returned ' + show(v); break; }
          case 'dist': { let q = e[1] ? (find(R.envs[0], e[1]) || {}).v : circ; if (e[1] && e[2] && Array.isArray(e[2])) q = R.call(e[1], e[2]); const want = e[e.length - 1].length === undefined ? e[e.length - 1] : e[e.length - 2]; const lab = typeof e[e.length - 1] === 'string' ? e[e.length - 1] : null;
            if (!(q instanceof QC)) { got = 'no QuantumCircuit found' + (e[1] ? ` (expected ${Array.isArray(e[2]) ? e[1] + '() to return one' : "a variable '" + e[1] + "'"})` : ''); msg = lab || 'measurement distribution'; break; }
            circ = q; const d = q.dist(); pass = distEq(d, want); msg = lab || `measures ${distStr(want)}`; got = 'your circuit gives ' + distStr(d); break; }
          case 'stat': { const v = R.S[e[1]]; pass = near(v, e[2]); msg = e[3] || `${e[1]} = ${e[2]}`; got = `got ${v}`; break; }
          case 'fn': pass = !!e[1](R); msg = e[2]; got = 'not satisfied'; break;
          case 'nowarn': pass = !R.S.warn.length; msg = e[1] || 'no warnings'; got = R.S.warn[0] || ''; break;
        }
      } catch (x) { if (!(x instanceof Err)) throw x; pass = false; msg = msg || e[e.length - 1]; got = (adj(x.line) ? `line ${adj(x.line)}: ` : '') + x.message; }
      log.push({ k: pass ? 'ok' : 'err', stage: 'TEST', t: (T.label || (lang === 'mpi' ? `np=${T.np || 4}` : '')) + (T.label || lang === 'mpi' ? ' · ' : '') + msg + (pass ? '' : '\n   → ' + got) }); if (!pass) ok = false;
    }
  }
  return { ok, log, term, circ: circ ? { n: circ.n, ops: circ.ops } : null };
}

/* ───────────── one-line drill checker (argument by argument) ───────────── */
function pr(n) {
  if (!n) return '';
  switch (n.t) {
    case 'num': return String(n.v); case 'str': return JSON.stringify(n.v); case 'id': return n.n;
    case 'bin': { if (n.op === '+' || n.op === '*') { const fl = x => x.t === 'bin' && x.op === n.op ? fl(x.a).concat(fl(x.b)) : [pr(x)]; return '(' + fl(n).sort().join(n.op) + ')'; } return '(' + pr(n.a) + n.op + pr(n.b) + ')'; }
    case 'un': return n.op + pr(n.a); case 'asg': return pr(n.l) + n.op + pr(n.r); case 'inc': return n.pre ? n.op + pr(n.a) : pr(n.a) + n.op;
    case 'call': return pr(n.f) + '(' + n.args.map(pr).join(',') + Object.keys(n.kw || {}).sort().map(k => ',' + k + '=' + pr(n.kw[k])).join('') + ')';
    case 'launch': return pr(n.f) + '<<<' + n.cfg.map(pr).join(',') + '>>>(' + n.args.map(pr).join(',') + ')';
    case 'idx': return pr(n.a) + '[' + pr(n.i) + ']'; case 'mem': return pr(n.a) + '.' + n.n; case 'addr': return '&' + pr(n.a); case 'deref': return '*' + pr(n.a);
    case 'cast': return '(' + n.ty.base + '*'.repeat(n.ty.ptr) + ')' + pr(n.a); case 'tern': return pr(n.c) + '?' + pr(n.a) + ':' + pr(n.b); case 'list': case 'tuple': return '[' + n.items.map(pr).join(',') + ']';
    case 'decl': return n.base + ' ' + n.vars.map(v => '*'.repeat(v.ptr) + v.n + v.dims.map(d => '[' + pr(d) + ']').join('') + (v.init ? '=' + pr(v.init) : '')).join(',');
    case 'expr': return pr(n.e); case 'ret': return 'return ' + pr(n.e); case 'if': return 'if(' + pr(n.c) + ')' + pr(n.a); case 'block': return n.body.map(pr).join(';');
    case 'fn': return n.quals.join(' ') + ' ' + n.ret.base + ' ' + n.n + '(' + n.params.map(p => p.base + '*'.repeat(p.ptr)).join(',') + ')';
  }
  return n.t;
}
function parseLine(src, py) {
  src = src.trim(); if (py) { const p = compilePy(src); return p.body[0]; }
  const toks = lex(/[;}]$/.test(src) ? src : src + ';', 'c').filter(t => !/^(ws|nl|com)$/.test(t.k)); brackets(toks); const p = new P(toks, false);
  if (/^__global__/.test(src)) { const s = p.cTop(); return s; }
  const s = p.cStmt(); if (p.pk().k !== 'eof') throw new Err(`unexpected '${p.pk().v}' after the statement`, 1); return s;
}
function drill(d, user, py) {
  let u; try { u = parseLine(user, py); } catch (x) { return { ok: false, msg: 'Syntax: ' + x.message }; }
  const us = pr(u); let first = null;
  for (const a of d.a) { const w = parseLine(a, py); if (pr(w) === us) return { ok: true }; if (!first) first = w; }
  const call = n => n && n.t === 'expr' && (n.e.t === 'call' || n.e.t === 'launch') ? n.e : null, cu = call(u), cw = call(first);
  if (cu && cw) {
    if (pr(cu.f) !== pr(cw.f)) return { ok: false, msg: `Wrong instruction: this needs ${pr(cw.f)}, you wrote ${pr(cu.f)}.` };
    if (cw.t === 'launch' && cu.t === 'launch' && pr({ t: 'list', items: cu.cfg }) !== pr({ t: 'list', items: cw.cfg })) return { ok: false, msg: 'The launch sizes inside <<< >>> are not right: <<<blocks, threads per block>>>.' };
    if (cu.args.length !== cw.args.length) return { ok: false, msg: `${pr(cw.f)} takes ${cw.args.length} argument(s) here, you gave ${cu.args.length}.` };
    for (let i = 0; i < cw.args.length; i++) if (pr(cu.args[i]) !== pr(cw.args[i])) return { ok: false, msg: `Argument ${i + 1}${d.n && d.n[i] ? ' (' + d.n[i] + ')' : ''} is not right: you wrote ${user.trim() && pr(cu.args[i]).replace(/^\((.*)\)$/, '$1')}.`, arg: i };
  }
  return { ok: false, msg: 'Valid syntax, but it does not do what was asked. Check each piece against the card.' };
}

/* ───────────── syntax highlighter ───────────── */
const escH = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function hl(src, lang) {
  const py = lang === 'py', T = lex(src, py ? 'py' : 'c'); let o = '';
  for (let i = 0; i < T.length; i++) {
    const t = T[i]; let cls = '';
    if (t.k === 'com') cls = 'com'; else if (t.k === 'str') cls = 'str'; else if (t.k === 'num') cls = 'num'; else if (t.k === 'pre') cls = 'pre';
    else if (t.k === 'id') {
      let j = i + 1; while (T[j] && T[j].k === 'ws') j++; const call = T[j] && T[j].k === 'op' && (T[j].v === '(' || T[j].v === '<<<');
      let b = i - 1; while (T[b] && T[b].k === 'ws') b--; const dot = T[b] && T[b].k === 'op' && T[b].v === '.';
      if (py ? PYKW.has(t.v) : CKW.has(t.v)) cls = /^__/.test(t.v) ? 'qual' : 'kw';
      else if (!py && CTYPES.has(t.v)) cls = 'ty';
      else if (/^(MPI_[A-Z][a-z]\w*|cuda[A-Z]\w*|atomic[A-Z]\w*|__syncthreads|QuantumCircuit|AerSimulator|QuantumRegister|ClassicalRegister|transpile)$/.test(t.v) && (call || /^cudaMemcpy[A-Z]/.test(t.v) === false)) cls = /^cudaMemcpy[A-Z]|^cudaSuccess/.test(t.v) ? 'cst' : 'api';
      else if (/^(blockIdx|threadIdx|blockDim|gridDim)$/.test(t.v)) cls = 'bi';
      else if (/^[A-Z][A-Z0-9_]{2,}$/.test(t.v) || /^cudaMemcpy[A-Z]/.test(t.v)) cls = 'cst';
      else if (dot && call) cls = py ? 'api' : 'fn'; else if (call) cls = 'fn';
    } else if (t.k === 'op' && /<<<|>>>/.test(t.v)) cls = 'qual';
    o += cls ? `<span class="t-${cls}">${escH(t.v)}</span>` : escH(t.v);
  }
  return o;
}
G.QL = { lex, compileC, compilePy, runMPI, runCUDA, runPy, check, drill, hl, Err, escH };
})(typeof window !== 'undefined' ? window : globalThis);
