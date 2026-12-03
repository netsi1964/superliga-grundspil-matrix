#!/usr/bin/env node
/* Tjekker VEJ-blokkens beregning mod den forudberegnede `var PATHS=`-linje.
 *
 *   node vej-check.js            # alle 8.748 blade (12 hold x 3^6 udfald)
 *
 * Browseren regner kun de blade, brugeren ser. Den skal give præcis samme bedste og
 * dårligste placering som OR-Tools i cells.py, ellers ville træet vise noget andet end
 * matrixen. Scriptet åbner derfor VEJ-blokken fra index.html med et par ekstra
 * referencer (kun her, ikke i siden), kalder `bounds()` for hvert blad og sammenligner
 * med to tegn i PATHS-strengen. Afslutter med fejlkode, hvis noget afviger.
 *
 * Kræver kun Node (ingen pakker) og en index.html med PATHS udfyldt.
 */
'use strict';
const fs = require('fs');
const path = require('path');

const file = path.join(__dirname, 'index.html');
const html = fs.readFileSync(file, 'utf8');
const grab = (re, name) => {
  const m = html.match(re);
  if (!m) throw new Error('kunne ikke finde ' + name + ' i index.html');
  return m[1];
};

const data = JSON.parse(grab(/^  var DATA=(.*);$/m, 'DATA'));
const paths = JSON.parse(grab(/^  var PATHS=(.*);$/m, 'PATHS'));
if (!paths || !paths.lv || !Object.keys(paths.lv).length) throw new Error('PATHS er tom (kør opdater.py)');

const TEAMS = eval('[' + grab(/  var TEAMS=\[([\s\S]*?)\n  \];/, 'TEAMS') + ']');
TEAMS.forEach(t => { if (data.pts[t.n] != null) t.p = data.pts[t.n]; });
TEAMS.sort((a, b) => b.p - a.p);

const TOTAL = 22, PLAYED = data.played, MAXLEFT = TOTAL - PLAYED;
const DONE = (data.done || []).slice().sort(), SIG = PLAYED + '|' + DONE.join(',');
const FIX = eval('({' + grab(/  var FIX=\{([\s\S]*?)\n  \};/, 'FIX') + '})');

if (paths.sig !== SIG) {
  console.error('PATHS.sig (' + paths.sig + ') passer ikke med siden (' + SIG + '). Kør opdater.py først.');
  process.exit(2);
}

let block = grab(/  \/\* === VEJ: start === \*\/([\s\S]*?)  \/\* === VEJ: slut === \*\//, 'VEJ-blokken');
block = block.replace('return {decorate:decorate,takeOver:takeOver,setTab:setTab,ready:ready};',
  'return {bounds:bounds,own:own,seqOf:seqOf};');
if (!/return \{bounds:/.test(block)) throw new Error('kunne ikke åbne VEJ-blokken til test');

const sandbox = {
  TEAMS, PATHS: paths, FIX, DONE, SIG, PLAYED, TOTAL, MAXLEFT,
  state: { left: MAXLEFT, sheet: null },
  render: () => {},
  matchMedia: () => ({ matches: false }),
  window: { innerWidth: 1280 },
  document: { getElementById: () => null, querySelector: () => null },
  performance: { now: () => Date.now() },
  requestAnimationFrame: () => 0,
  cancelAnimationFrame: () => {},
};
const VEJ = new Function(...Object.keys(sandbox), block + '\nreturn VEJ;')(...Object.values(sandbox));

let checked = 0, bad = 0;
for (let i = 0; i < TEAMS.length; i++) {
  const s = paths.lv[TEAMS[i].s];
  const n = VEJ.own(i).length;
  const total = Math.pow(3, n);
  if (!s || s.length !== 2 * total) {
    console.error('PATHS[' + TEAMS[i].s + '] har ' + (s ? s.length : 0) + ' tegn, forventede ' + 2 * total);
    bad++;
    continue;
  }
  for (let idx = 0; idx < total; idx++) {
    const want = [parseInt(s[2 * idx], 36), parseInt(s[2 * idx + 1], 36)];
    const got = VEJ.bounds(i, VEJ.seqOf(i, idx));
    checked++;
    if (want[0] !== got.lo || want[1] !== got.hi) {
      bad++;
      if (bad <= 10) console.error('afviger: ' + TEAMS[i].s + ' blad ' + idx + ': PATHS ' + want.join('-') + ', browseren ' + got.lo + '-' + got.hi);
    }
  }
}
console.log(checked + ' blade tjekket, ' + bad + ' afvigelser');
process.exit(bad ? 1 : 0);
