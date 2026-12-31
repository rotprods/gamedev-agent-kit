// Plural categories from the Intl of this Node, and what a two-form "n == 1" switch gets wrong.
const locales = ['en', 'es', 'fr', 'pt', 'de', 'ru', 'pl', 'cs', 'ar', 'lv', 'cy', 'ja', 'zh', 'th'];
console.log('locale  categories | first integers per category | best two-form error on 0..100 / on 2..1000 / on 0..20');
for (const l of locales) {
  const pr = new Intl.PluralRules(l);
  const cats = pr.resolvedOptions().pluralCategories;
  const first = {};
  for (let n = 0; n <= 200; n++) {
    const c = pr.select(n);
    first[c] ??= [];
    if (first[c].length < 4) first[c].push(n);
  }
  // best case: the translator puts into each of the two slots the form that serves most numbers there
  const err = (a, b) => {
    const slot = [{}, {}];
    for (let n = a; n <= b; n++) {
      const s = n === 1 ? 0 : 1, c = pr.select(n);
      slot[s][c] = (slot[s][c] || 0) + 1;
    }
    const right = slot.reduce((t, o) => t + Math.max(0, ...Object.values(o)), 0);
    return (100 * (1 - right / (b - a + 1))).toFixed(1) + ' %';
  };
  console.log(l.padEnd(4), cats.join(','), '|', Object.entries(first).map(([k, v]) => `${k}:${v}`).join(' '), '|', err(0, 100), '/', err(2, 1000), '/ 0..20:', err(0, 20));
}
console.log('\nedge values');
const sel = (l, n, o) => new Intl.PluralRules(l, o).select(n);
for (const [l, n, o] of [['en', 1], ['en', 1, { minimumFractionDigits: 1 }], ['fr', 0], ['fr', 1.5], ['ru', 21], ['ru', 1.5],
  ['es', 1000000], ['fr', 1000000], ['en', 1000000], ['lv', 0], ['ar', 0]])
  console.log(` ${l} ${n}${o ? ' with one decimal shown' : ''} -> ${sel(l, n, o)}`);
const ord = new Intl.PluralRules('en', { type: 'ordinal' });
console.log(' en ordinals 1,2,3,4,11,21 ->', [1, 2, 3, 4, 11, 21].map((n) => ord.select(n)).join(','));
console.log('\nnumber and date formats');
for (const l of ['en-US', 'es-ES', 'de-DE', 'fr-FR', 'ar-EG', 'th-TH', 'hi-IN'])
  console.log(` ${l.padEnd(6)} ${new Intl.NumberFormat(l).format(1234567.5).padEnd(14)} ${new Intl.NumberFormat(l).format(1234).padEnd(7)} ${new Intl.DateTimeFormat(l, { timeZone: 'UTC' }).format(new Date(Date.UTC(2026, 2, 4)))}`);
