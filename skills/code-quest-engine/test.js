// Headless check: every level's reference solution must pass, and a blank-gap version must fail.
const fs = require('fs'), path = require('path');
require('./engine/lang.js');
const worlds = []; global.QUEST = { world: w => worlds.push(w) };
const dir = process.argv[2] || path.join(__dirname, 'course');
for (const f of JSON.parse(fs.readFileSync(path.join(dir, 'course.json'))).order) require(path.resolve(dir, f));
let bad = 0;
for (const w of worlds) {
  for (const lv of w.levels) {
    lv.lang = lv.lang || w.lang;
    const sol = lv.code.replace(/[«»]/g, ''), r = QL.check(lv, sol);
    const gaps = (lv.code.match(/«[^»]*»/g) || []).length;
    for (const st of lv.steps) for (const l of st.l) if (typeof l === 'string' && sol.indexOf(l.replace(/^\$/, '')) < 0) { bad++; console.log('  !! step line not found in', lv.id, JSON.stringify(l)); }
    let broke = 0; // each gap replaced by a wrong token must fail
    for (let g = 0; g < gaps; g++) { let k = 0; const code = lv.code.replace(/«([^»]*)»/g, (m, a) => k++ === g ? 'WRONG' : a); if (!QL.check(lv, code).ok) broke++; }
    console.log((r.ok ? 'PASS' : 'FAIL') + '  ' + lv.id.padEnd(14) + ` gaps ${broke}/${gaps} detected`);
    if (!r.ok) { bad++; r.log.filter(l => l.k !== 'ok').forEach(l => console.log('     ' + l.stage + ': ' + l.t)); }
    if (broke !== gaps) bad++;
  }
  for (const g of w.cmds) for (const d of g.drills || []) for (const a of d.a) { const r = QL.drill(d, a, w.lang === 'py'); if (!r.ok) { bad++; console.log('  !! drill answer rejected:', a, r.msg); } }
}
console.log(bad ? `\n${bad} problem(s)` : '\nall levels and drills verified');
process.exit(bad ? 1 : 0);
