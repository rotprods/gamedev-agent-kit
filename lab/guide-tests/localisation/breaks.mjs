// What per-character cutting and wrapping do to Japanese, Chinese and Thai game strings. Usage: breaks.mjs DIR
import { readFileSync } from 'node:fs';
const dir = process.argv[2];
const values = (f) => readFileSync(`${dir}/${f}.properties`, 'utf8').split('\n')
  .filter((l) => !l.startsWith('#') && l.includes(' = ')).map((l) => l.slice(l.indexOf(' = ') + 3).trim()).filter(Boolean)
  .map((v) => v.replace(/\[[^\]]*\]|<[^>]*>|[{}]/g, ''));
const graph = new Intl.Segmenter('und', { granularity: 'grapheme' });
const bounds = (seg, s) => new Set([...seg.segment(s)].map((x) => x.index));
const scripts = { Japanese: /[\u3040-\u30ff\u4e00-\u9fff]/, Simplified_Chinese: /[\u4e00-\u9fff]/, Thai: /[\u0e00-\u0e7f]/, English: /[a-z]/i };
// a small part of the line-start / line-end ban lists, not the whole of UAX 14
const noStart = new Set('、。，．）」』】！？：；ぁぃぅぇぉっゃゅょァィゥェォッャュョー々');
const noEnd = new Set('（「『【');
// small kana and the long mark are banned only by strict line breaking (W3C: CSS line-break strict/loose)
const strictOnly = new Set('ぁぃぅぇぉっゃゅょァィゥェォッャュョー');
for (const [f, re] of Object.entries(scripts)) {
  const strs = values(f).filter((s) => re.test(s));
  let units = 0, insideGraph = 0, cuts = 0, banned = 0, bannedLoose = 0, inner = 0, midWord = 0, midWordEn = 0;
  const word = new Intl.Segmenter(f === 'Thai' ? 'th' : 'ja', { granularity: 'word' });
  const wordEn = new Intl.Segmenter('en', { granularity: 'word' });
  for (const s of strs) {
    const g = bounds(graph, s);
    for (let i = 1; i < s.length; i++) { units++; if (!g.has(i)) insideGraph++; }
    const w = bounds(word, s), w2 = bounds(wordEn, s);
    for (const i of g) {
      if (!i) continue;
      cuts++;
      if (noStart.has(s[i]) || noEnd.has(s[i - 1])) banned++;
      if ((noStart.has(s[i]) && !strictOnly.has(s[i])) || noEnd.has(s[i - 1])) bannedLoose++;
      inner++; if (!w.has(i)) midWord++; if (!w2.has(i)) midWordEn++;
    }
  }
  const p = (a, b) => (100 * a / b).toFixed(1).padStart(5) + ' %';
  console.log(`${f.padEnd(19)} strings ${String(strs.length).padStart(5)} | cut by UTF-16 unit splits a character: ${p(insideGraph, units)}` +
    ` | break at any character hits a banned place: ${p(banned, cuts)} (without small kana and long mark: ${p(bannedLoose, cuts)}) | falls inside a word: ${p(midWord, inner)} (locale en: ${p(midWordEn, inner)})`);
}
const t = 'ยินดีต้อนรับสู่เมืองของเรา';
console.log('\nThai sample, no spaces:', t.includes(' ') ? 'has spaces' : 'none', '->', [...new Intl.Segmenter('th', { granularity: 'word' }).segment(t)].map((x) => x.segment).join(' | '));
console.log('\nbidi: level name inside an Arabic sentence is stored in logical order; isolate it with U+2068 ... U+2069');
console.log([...'\u2068Level 3\u2069'].map((c) => c.codePointAt(0).toString(16)).join(' '));
